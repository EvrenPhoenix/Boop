"""Tokenise Boop-1.7's training sources into flat uint16 token files.

For each source and split this writes <name>.<split>.bin (token ids), <name>.<split>.starts
(int64 offsets where documents begin, so training windows start at a paragraph or a conversation)
and, for dialogue, <name>.<split>.weights (uint8 loss weight per token: 255 on Boop's replies and
on the line breaks that end them, a lower weight on the user's lines). It also writes
token_bytes.json (UTF-8 length of every token, for bits per byte) and meta.json (checksums).

    python training/boop-1.7/prepare_data.py --tokeniser models/boop-1.7/tokenizer.json --out DATA \
        --text books=books.txt --dialogue dialogue=v6/train.txt ...

A text source is one document per line. A dialogue source has conversations separated by a blank
line, with turns written "User: ..." and "Boop: ...".
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from boop.bpe import BPETokeniser  # noqa: E402

USER_WEIGHT = 77  # 0.3 of a Boop token: the user's words are context, Boop's replies are the skill


def split_of(text, val_percent):
    return "val" if int(hashlib.sha256(text.encode()).hexdigest()[:8], 16) % 1000 < val_percent * 10 else "train"


def write(out, name, split, ids, starts, weights=None):
    np.asarray(ids, dtype=np.uint16).tofile(out / f"{name}.{split}.bin")
    np.asarray(starts, dtype=np.int64).tofile(out / f"{name}.{split}.starts")
    if weights is not None:
        np.asarray(weights, dtype=np.uint8).tofile(out / f"{name}.{split}.weights")


def encode_text(tok, path, val_percent):
    parts = {"train": ([], []), "val": ([], [])}
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line:
            continue
        ids, starts = parts[split_of(line, val_percent)]
        starts.append(len(ids))
        ids.extend(tok.encode(line + "\n"))
    return parts


def encode_dialogue(tok, path):
    """A dialogue file is already one split. Returns ids, starts and per-token weights."""
    ids, starts, weights = [], [], []
    text = open(path, encoding="utf-8").read()
    for conv in text.split("\n\n"):
        conv = conv.strip("\n")
        if not conv:
            continue
        starts.append(len(ids))
        for line in conv.split("\n"):
            if line.startswith("Boop:"):
                head = tok.encode("Boop:")
                body = tok.encode(line[len("Boop:"):] + "\n")
                ids.extend(head)
                weights.extend([USER_WEIGHT] * len(head))
                ids.extend(body)
                weights.extend([255] * len(body))
            else:
                t = tok.encode(line + "\n")
                ids.extend(t)
                weights.extend([USER_WEIGHT] * len(t))
        t = tok.encode("\n")  # blank line between conversations
        ids.extend(t)
        weights.extend([255] * len(t))
    return ids, starts, weights


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tokeniser", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--text", action="append", default=[], help="name=path, one document per line; 1%% held out as val")
    ap.add_argument("--dialogue", action="append", default=[], help="name=train_path,val_path")
    ap.add_argument("--val-percent", type=float, default=1.0)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    tok = BPETokeniser.load(a.tokeniser)
    meta = {"tokeniser_sha256": hashlib.sha256(Path(a.tokeniser).read_bytes()).hexdigest(), "sources": {}}
    for spec in a.text:
        name, path = spec.split("=", 1)
        parts = encode_text(tok, path, a.val_percent)
        for split, (ids, starts) in parts.items():
            write(out, name, split, ids, starts)
        meta["sources"][name] = {"kind": "text", "file": Path(path).name,
                                 "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest(),
                                 "train_tokens": len(parts["train"][0]), "val_tokens": len(parts["val"][0]),
                                 "train_docs": len(parts["train"][1]), "val_docs": len(parts["val"][1])}
        print(name, {k: len(v[0]) for k, v in parts.items()})
    for spec in a.dialogue:
        name, paths = spec.split("=", 1)
        tr, va = paths.split(",")
        info = {"kind": "dialogue"}
        for split, path in (("train", tr), ("val", va)):
            ids, starts, weights = encode_dialogue(tok, path)
            write(out, name, split, ids, starts, weights)
            info[f"{split}_tokens"], info[f"{split}_docs"] = len(ids), len(starts)
            info[f"{split}_sha256"] = hashlib.sha256(Path(path).read_bytes()).hexdigest()
        meta["sources"][name] = info
        print(name, info)
    (out / "token_bytes.json").write_text(json.dumps([len(b) for b in tok.vocab]))
    (out / "meta.json").write_text(json.dumps(meta, indent=1) + "\n")


if __name__ == "__main__":
    main()
