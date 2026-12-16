"""
Package the selected Boop-1.7 weights as a model folder, like every earlier generation's.

    python training/boop-1.7/package.py --selected runs/boop-1.7/exchange/global-v20.pt \
        --checkpoint runs/boop-1.7/coordinator/checkpoint.pt [--int8]

Writes, under models/boop-1.7/:
  boop-1.7.pt                          weights (float32) and configuration, as load_boop expects
  browser/boop-1.7.manifest.json       format version 3 manifest (float32 weights)
  browser/boop-1.7.weights.bin
  browser-int8/...                     the same with int8 weights, only with --int8
  checkpoints/boop-1.7-checkpoint-*.pt the complete training state (release asset, not committed)
and prints the SHA-256 of each file. config.json, the model card and SHA256SUMS.txt are written by
hand from these values and the evaluation, then checked by tests/test_boop_1_7.py.
"""

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from boop.export import export  # noqa: E402
from boop.swiglu import SwiGLUBoop, SwiGLUConfig  # noqa: E402

MID = "boop-1.7"


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selected", required=True, help="the global-vN.pt chosen by select_checkpoint.py")
    ap.add_argument("--checkpoint", required=True, help="the coordinator's complete training checkpoint")
    ap.add_argument("--int8", action="store_true", help="also export int8 browser weights")
    a = ap.parse_args()
    d = ROOT / "models" / MID
    sel = torch.load(a.selected, map_location="cpu", weights_only=False)
    cfg = dict(sel["config"], architecture="rotary-swiglu-pointer")
    model = SwiGLUBoop(SwiGLUConfig(**cfg))
    model.load_state_dict(sel["model"])  # strict: every tensor present, shapes right
    state = {k: v.detach().to(torch.float32).clone() for k, v in model.state_dict().items()}
    weights = d / f"{MID}.pt"
    torch.save({"model": state, "config": cfg, "selected_from": Path(a.selected).name,
                "global_version": sel.get("version"), "tokens": sel.get("tokens")}, weights)
    meta = json.loads((d / "config.json").read_text()) if (d / "config.json").exists() else {}
    man_meta = {"id": MID, "name": "Boop-1.7", "version": meta.get("version", "1.7.0"), "creator": "Evren Phoenix",
                "parameters": model.num_params(), "samplingDefaults": meta.get("sampling_defaults", {
                    "temperature": 0.7, "top_k": 15, "max_new_chars": 300, "memory_turns": 6})}
    outs = [weights]
    outs += export(weights, d / "tokenizer.json", d / "browser", MID, man_meta)
    if a.int8:
        outs += export(weights, d / "tokenizer.json", d / "browser-int8", MID, man_meta, int8=True)
    (d / "checkpoints").mkdir(exist_ok=True)
    ck = torch.load(a.checkpoint, map_location="cpu", weights_only=False)
    step = ck["state"]["step"]
    ck_out = d / "checkpoints" / f"{MID}-checkpoint-step{step}.pt"
    shutil.copyfile(a.checkpoint, ck_out)
    outs.append(ck_out)
    print(f"parameters {model.num_params():,}; selected {Path(a.selected).name}; checkpoint step {step}")
    for p in outs:
        print(f"{sha(p)}  {Path(p).relative_to(d)}  ({Path(p).stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
