"""
Export a Boop model's PyTorch weights to the browser format used by the web app.

    python -m boop.export --model boop-1
    python -m boop.export --weights path/to/weights.pt --out some/folder --name my-boop

The format is deliberately simple (see docs/exporting-weights.md):

* <name>.weights.bin: every tensor as little-endian float32, concatenated (format version 3 may
  instead store 2-D weights as int8 with one float32 scale per output row, see --int8);
* <name>.manifest.json: architecture, tokeniser, chat format, sampling defaults,
  each tensor's name, shape and byte offset, and SHA-256 checksums of both the
  binary file and the source PyTorch file.

The output is deterministic: exporting the same weights twice gives identical bytes.
The tied output layer (lm_head.weight) is the token embedding and is stored once.
"""

import argparse
import hashlib
import json
import struct
from pathlib import Path

import torch

from .paths import model_config, model_dir

FORMAT = "boop-browser-weights"
FORMAT_VERSION = 1


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def quantise_rows(t):
    """Symmetric int8 per output row: q = round(w / s) with s = max|w| / 127 for each row."""
    w = t.detach().to(torch.float32)
    scale = (w.abs().amax(dim=1) / 127.0).clamp(min=1e-12)
    q = torch.round(w / scale[:, None]).clamp(-127, 127).to(torch.int8)
    return q, scale


def dequantise_rows(q, scale):
    return q.to(torch.float32) * scale[:, None]


def export(weights_path, tokenizer_path, out_dir, name, meta=None, int8=False):
    ck = torch.load(weights_path, map_location="cpu", weights_only=False)
    state, config = ck["model"], ck["config"]
    with open(tokenizer_path, encoding="utf-8") as f:
        tokenizer = json.load(f)
    v3 = config.get("architecture") == "rotary-swiglu-pointer"
    if int8 and not v3:
        raise ValueError("int8 export is only defined for format version 3 (Boop-1.7 and later)")

    tensors, blobs, offset = [], [], 0
    for key, t in state.items():
        if key == "lm_head.weight":
            assert torch.equal(t, state["tok_emb.weight"]), (
                "lm_head is expected to be tied to tok_emb"
            )
            continue
        if int8 and t.dim() == 2:
            q, scale = quantise_rows(t)
            qb = q.contiguous().view(-1).numpy().tobytes()
            pad = (-len(qb)) % 4
            sb = struct.pack(f"<{scale.numel()}f", *scale.tolist())
            tensors.append(
                {
                    "name": key,
                    "shape": list(t.shape),
                    "offset": offset,
                    "length": t.numel(),
                    "dtype": "int8",
                    "scaleOffset": offset + len(qb) + pad,
                }
            )
            blobs += [qb, b"\0" * pad, sb]
            offset += len(qb) + pad + len(sb)
            continue
        flat = t.detach().to(torch.float32).contiguous().view(-1).tolist()
        blob = struct.pack(f"<{len(flat)}f", *flat)
        entry = {"name": key, "shape": list(t.shape), "offset": offset, "length": len(flat)}
        if v3:
            entry["dtype"] = "float32"
        tensors.append(entry)
        blobs.append(blob)
        offset += len(blob)
    data = b"".join(blobs)
    version = 3 if v3 else 2 if config.get("architecture") == "rotary-pointer" else FORMAT_VERSION

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    bin_name = f"{name}.weights.bin"
    (out_dir / bin_name).write_bytes(data)
    manifest = {
        "format": FORMAT,
        "formatVersion": version,
        "model": meta or {},
        "config": config,
        "tokenizer": tokenizer,
        "chat": {
            "userPrefix": "User: ",
            "botPrefix": "Boop:",
            "lineBreak": "\n",
            "stopAtNewline": True,
        },
        "weights": {
            "file": bin_name,
            "dtype": "int8+float32" if int8 else "float32",
            "byteOrder": "little",
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "tiedOutput": "tok_emb.weight",
        },
        "source": {"file": Path(weights_path).name, "sha256": sha256_file(weights_path)},
        "tensors": tensors,
    }
    man_path = out_dir / f"{name}.manifest.json"
    man_path.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    return man_path, out_dir / bin_name


def main():
    ap = argparse.ArgumentParser(description="Export Boop weights for the browser.")
    ap.add_argument("--model", default="boop-1")
    ap.add_argument(
        "--weights", default=None, help="weights file (default: the model's released weights)"
    )
    ap.add_argument("--out", default=None, help="output folder (default: models/<id>/browser)")
    ap.add_argument("--name", default=None, help="file name stem (default: the model id)")
    ap.add_argument(
        "--int8", action="store_true", help="store 2-D weights as int8 with per-row scales"
    )
    args = ap.parse_args()

    cfg = model_config(args.model)
    d = model_dir(args.model)
    weights = args.weights or d / cfg["weights"]["file"]
    meta = {
        "id": cfg["id"],
        "name": cfg["name"],
        "version": cfg["version"],
        "creator": cfg["creator"],
        "parameters": cfg["parameters"],
        "samplingDefaults": cfg.get("sampling_defaults", {}),
    }
    man, binf = export(
        weights,
        d / cfg["tokenizer"],
        args.out or d / "browser",
        args.name or cfg["id"],
        meta,
        int8=args.int8,
    )
    print(f"wrote {man}\nwrote {binf} ({binf.stat().st_size:,} bytes, sha256 {sha256_file(binf)})")


if __name__ == "__main__":
    main()
