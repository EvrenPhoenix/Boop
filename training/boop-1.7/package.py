"""
Package the selected Boop-1.7 weights as a model folder, like every earlier generation's.

    python training/boop-1.7/package.py --selected runs/boop-1.7/exchange/global-v20.pt \
        --checkpoint runs/boop-1.7/coordinator/checkpoint.pt [--int8]

Writes, under models/boop-1.7/:
  boop-1.7.pt                          weights (float32) and configuration, as load_boop expects
  browser/boop-1.7.manifest.json       format version 3 manifest, the weights the web app loads:
  browser/boop-1.7.weights.bin         int8 with --int8 (adopted by evaluations/boop-1.7/quantisation.py),
                                       otherwise float32
  FP32_DIR/...                         also a float32 export, with --also-fp32 FP32_DIR (for benchmarks)
  checkpoints/boop-1.7-{checkpoint,optimiser}-step*.pt  the complete training state (release assets)
and prints the SHA-256 of each file. config.json, the model card and SHA256SUMS.txt are written by
hand from these values and the evaluation, then checked by tests/test_boop_1_7.py.
"""

import argparse
import hashlib
import json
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
    ap.add_argument("--int8", action="store_true", help="export int8 browser weights instead of float32")
    ap.add_argument("--also-fp32", help="a folder for a float32 browser export as well")
    ap.add_argument("--context", type=int, default=512, help="released context window: the training sequence length")
    a = ap.parse_args()
    d = ROOT / "models" / MID
    sel = torch.load(a.selected, map_location="cpu", weights_only=False)
    # Training used 512-token sequences only, so positions beyond 512 were never trained (the loss
    # there rises from about 1 to over 5 nats per token). The released context is what was trained.
    cfg = dict(sel["config"], architecture="rotary-swiglu-pointer", block_size=a.context)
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
    outs += export(weights, d / "tokenizer.json", d / "browser", MID, man_meta, int8=a.int8)
    if a.also_fp32:
        outs += export(weights, d / "tokenizer.json", Path(a.also_fp32), MID, man_meta)
    (d / "checkpoints").mkdir(exist_ok=True)
    # The complete training state, in two files under GitHub's 100 MB limit for the asset branch. The
    # merge bookkeeping (prev_bases, worker_prev) only serves worker files made before the last merge,
    # so it is left out; train.py resumes without it (tested: see training/boop-1.7/README.md).
    ck = torch.load(a.checkpoint, map_location="cpu", weights_only=False)
    step = ck["state"]["step"]
    opt = ck.pop("opt")
    ck.pop("prev_bases", None)
    ck.pop("worker_prev", None)
    ck["note"] = (f"Boop-1.7 training state at step {step}. The optimiser moments are in {MID}-optimiser-step{step}.pt: "
                  "load both, set state['opt'] = optimiser['opt'], save as checkpoint.pt with a SHA-256 sidecar "
                  "(checkpoint.pt.sha256) and run train.py with that folder as --run.")
    ck_out = d / "checkpoints" / f"{MID}-checkpoint-step{step}.pt"
    opt_out = d / "checkpoints" / f"{MID}-optimiser-step{step}.pt"
    torch.save(ck, ck_out)
    torch.save({"opt": opt, "step": step}, opt_out)
    outs += [ck_out, opt_out]
    print(f"parameters {model.num_params():,}; selected {Path(a.selected).name}; checkpoint step {step}")
    for p in outs:
        rel = Path(p).relative_to(d) if Path(p).is_relative_to(d) else p
        print(f"{sha(p)}  {rel}  ({Path(p).stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
