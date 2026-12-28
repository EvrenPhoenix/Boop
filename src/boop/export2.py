"""Export Boop 2 for the browser: versioned, checksummed shards from one weights file.

    python -m boop.export2 --weights boop-2.pt --tokenizer tokenizer.json --format int4 --out models/boop-2/browser

Writes (format version 4):
  boop-2.<fmt>.manifest.json   config, tokeniser identity, tensor table and shard list
  boop-2.<fmt>.NNN.bin         shards of at most --shard-mb MB, each with its SHA-256
  boop-2.tokenizer.json        browser tokeniser (byte ids and merges with result ids)

Tensor entries give name, shape, encoding, and the byte offset and length of the data (and scales)
within the concatenated shard stream, so the reader can fetch shards independently and verify each.
"""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import torch

from . import bpe2, quant2
from .model2 import Config, EXPECTED_PARAMETERS

FORMAT_VERSION = 4


def browser_tokenizer(tok_json_text, system_prompt=None):
    from tokenizers import pre_tokenizers

    tj = json.loads(tok_json_text)
    vocab = tj["model"]["vocab"]
    alphabet = pre_tokenizers.ByteLevel.alphabet()
    # ByteLevel's byte -> printable character table (GPT-2 style)
    bs = (
        list(range(ord("!"), ord("~") + 1))
        + list(range(ord("¡"), ord("¬") + 1))
        + list(range(ord("®"), ord("ÿ") + 1))
    )
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    byte_char = {b: chr(c) for b, c in zip(bs, cs)}
    assert set(byte_char.values()) == set(alphabet)
    byte_ids = [vocab[byte_char[b]] for b in range(256)]
    merges = []
    for m in tj["model"]["merges"]:
        a, b = m.split(" ") if isinstance(m, str) else m
        merges.append([vocab[a], vocab[b], vocab[a + b]])
    for i, name in enumerate(bpe2.SPECIALS):
        assert vocab[name] == i, name
    return {
        "format": "boop-bpe2",
        "vocab_size": len(vocab),
        "sha256": hashlib.sha256(tok_json_text.encode()).hexdigest(),
        "byte_ids": byte_ids,
        "merges": merges,
        "specials": bpe2.SPECIALS,
        "pattern": bpe2.PATTERN,
        "system_prompt": bpe2.SYSTEM_PROMPT if system_prompt is None else system_prompt,
    }


def encode_tensors(state, fmt):
    """Yield (entry, list of byte blobs) for each tensor, in a fixed order."""
    for name in sorted(state):
        t = state[name].detach().float().cpu()
        enc = quant2.plan_for(name, t, fmt)
        e = {"name": name, "shape": list(t.shape), "encoding": enc}
        if enc == "f32":
            blobs = [t.numpy().astype("<f4").tobytes()]
        elif enc == "int8r":
            q, s = quant2.int8_rows(t)
            blobs = [q.numpy().astype(np.int8).tobytes(), s.numpy().astype("<f4").tobytes()]
        else:
            q, s = quant2.int4_groups(t)
            blobs = [quant2.pack_int4(q).tobytes(), s.numpy().astype("<f2").tobytes()]
            e["group"] = quant2.GROUP
        yield e, blobs


def export(
    weights_path,
    tokenizer_path,
    fmt,
    out_dir,
    model_id="boop-2",
    shard_mb=8,
    config=None,
    system_prompt="v1",
    decoding=None,
):
    """decoding: the evaluated sampler settings to ship, e.g. {"temperature": 0.7, "top_k": 15, "rep_penalty": 1.3,
    "rep_exempt": True}; with rep_exempt the exempt token ids are written into the manifest."""
    config = config or Config()
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    raw = Path(weights_path).read_bytes()
    state = torch.load(weights_path, map_location="cpu", weights_only=True)
    state = state.get("model", state)
    n = sum(v.numel() for v in state.values())
    assert n == (EXPECTED_PARAMETERS if config == Config() else n), n
    stream = bytearray()
    tensors = []
    for e, blobs in encode_tensors(state, fmt):
        e["offset"] = len(stream)
        e["data_bytes"] = len(blobs[0])
        stream += blobs[0]
        if len(blobs) > 1:
            e["scale_offset"] = len(stream)
            e["scale_bytes"] = len(blobs[1])
            stream += blobs[1]
        while len(stream) % 16:
            stream.append(0)  # keep every tensor 16-byte aligned for typed-array views
        tensors.append(e)
    size = shard_mb * 1024 * 1024
    shards = []
    for i in range(0, len(stream), size):
        part = bytes(stream[i : i + size])
        fname = f"{model_id}.{fmt}.{len(shards):03d}.bin"
        (out / fname).write_bytes(part)
        shards.append(
            {
                "file": fname,
                "offset": i,
                "bytes": len(part),
                "sha256": hashlib.sha256(part).hexdigest(),
            }
        )
    tok_text = Path(tokenizer_path).read_text()
    prompt_text = bpe2.SYSTEM_PROMPTS[system_prompt]
    btok = browser_tokenizer(tok_text, prompt_text)
    tname = f"{model_id}.tokenizer.json"
    tbytes = json.dumps(btok, separators=(",", ":")).encode()
    (out / tname).write_bytes(tbytes)
    manifest = {
        "format_version": FORMAT_VERSION,
        "model": model_id,
        "encoding": fmt,
        "config": config.to_dict(),
        "parameters": n,
        "source_weights_sha256": hashlib.sha256(raw).hexdigest(),
        "tokenizer": {
            "file": tname,
            "bytes": len(tbytes),
            "sha256": hashlib.sha256(tbytes).hexdigest(),
            "source_sha256": btok["sha256"],
        },
        "chat": {
            "system": bpe2.SPECIALS[2],
            "user": bpe2.SPECIALS[3],
            "assistant": bpe2.SPECIALS[4],
            "end": bpe2.SPECIALS[5],
            "stop_ids": [bpe2.END, bpe2.EOT],
            "system_prompt": prompt_text,
            "system_prompt_version": system_prompt,
            "context": config.context,
        },
        "total_bytes": len(stream),
        "shards": shards,
        "tensors": tensors,
    }
    if decoding:
        d = {k: v for k, v in decoding.items() if k != "rep_exempt"}
        if decoding.get("rep_exempt"):
            d["rep_exempt_ids"] = bpe2.rep_exempt_ids(
                bpe2.Bpe2(str(tokenizer_path), expect_vocab=None)
            )
        manifest["chat"]["decoding"] = d
    mname = f"{model_id}.{fmt}.manifest.json"
    (out / mname).write_text(json.dumps(manifest, indent=1))
    return manifest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", required=True)
    ap.add_argument("--tokenizer", required=True)
    ap.add_argument("--format", choices=["f32", "int8", "mixed8", "int4"], default="int4")
    ap.add_argument("--out", required=True)
    ap.add_argument("--model-id", default="boop-2")
    ap.add_argument("--shard-mb", type=int, default=8)
    ap.add_argument(
        "--system-prompt",
        default="v1",
        choices=sorted(bpe2.SYSTEM_PROMPTS),
        help="the prompt version the weights were trained with",
    )
    ap.add_argument(
        "--decoding",
        help='JSON, e.g. {"temperature": 0.7, "top_k": 15, "rep_penalty": 1.3, "rep_exempt": true}',
    )
    a = ap.parse_args()
    m = export(
        a.weights,
        a.tokenizer,
        a.format,
        a.out,
        a.model_id,
        a.shard_mb,
        system_prompt=a.system_prompt,
        decoding=json.loads(a.decoding) if a.decoding else None,
    )
    print(json.dumps({"total_bytes": m["total_bytes"], "shards": len(m["shards"])}))


if __name__ == "__main__":
    main()
