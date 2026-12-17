"""Score Boop-1.8 candidates on development data only: validation loss and loss by position.

Written by Claude Code (MIT). Used for the size pilot (same size against grown, for the same compute)
and for checkpoint selection. It reads only validation text (dev items); the test probes are never read.

    python training/boop-1.8/pilot_eval.py --data DATA --model NAME=PATH [--model ...] --out FILE

For each model: loss and bits per byte on 40 fixed 1,024-token windows of each validation source,
and the loss by position bucket (0-256, 256-512, 512-768, 768-1,024), which shows whether the far half
of the context is being used. A model with a 512-token context (Boop-1.7) is scored on the first 512
tokens of the same windows.
"""

import argparse
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from boop.inference import load_boop  # noqa: E402


def windows(data, name, n, T, seed=4321):
    toks = np.fromfile(Path(data) / f"{name}.val.bin", dtype=np.uint16)
    starts = np.fromfile(Path(data) / f"{name}.val.starts", dtype=np.int64)
    rng = random.Random(seed)
    out = []
    while len(out) < n:
        s = int(starts[rng.randrange(len(starts))])
        if s + T + 1 <= len(toks):
            out.append(toks[s:s + T + 1].astype(np.int64))
    return out


@torch.no_grad()
def score(model, data, names, tok_bytes, n=40, T=1024):
    res = {}
    T = min(T, model.cfg.block_size)
    for name in names:
        nll_sum, tok_sum, byte_sum = 0.0, 0, 0
        buckets = np.zeros(4)
        counts = np.zeros(4)
        for x in windows(data, name, n, 1024):
            x = x[: T + 1]
            logits, _ = model(torch.from_numpy(x[None, :-1]))
            per = torch.nn.functional.cross_entropy(logits[0].float(), torch.from_numpy(x[1:]), reduction="none").numpy()
            nll_sum += per.sum()
            tok_sum += len(per)
            byte_sum += int(tok_bytes[x[1:]].sum())
            for b in range(4):
                seg = per[b * 256:(b + 1) * 256]
                buckets[b] += seg.sum()
                counts[b] += len(seg)
        res[name] = {"loss": round(float(nll_sum) / tok_sum, 4), "bpb": round(float(nll_sum) / math.log(2) / byte_sum, 4),
                     "loss_by_position": [round(float(buckets[b] / counts[b]), 4) if counts[b] else None for b in range(4)]}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--model", action="append", required=True)
    ap.add_argument("--names", default="dialogue,long,names,books")
    ap.add_argument("--windows", type=int, default=40)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    tok_bytes = np.array(json.loads((Path(a.data) / "token_bytes.json").read_text()), dtype=np.int64)
    out = {}
    for spec in a.model:
        name, path = spec.split("=", 1)
        m, _ = load_boop(weights=path, tokeniser=HERE.parents[1] / "models/boop-1.7/tokenizer.json")
        out[name] = score(m, a.data, a.names.split(","), tok_bytes, a.windows)
        print(name, json.dumps(out[name]), flush=True)
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
