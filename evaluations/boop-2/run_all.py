"""Run the whole Boop 2 evaluation in one Kaggle T4 x2 session: dev (choose the checkpoint by the
RULES.md rule), quant (browser formats on the chosen weights) and test (the frozen candidate against
Boop-1.7). Each stage is its own torchrun job and writes its JSON report before the next starts, so a
failure keeps the earlier results.

    python evaluations/boop-2/run_all.py --data D --baselines B --out /kaggle/working
"""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
GLOBS = "/kaggle/input/**/snapshots/*.pt,/kaggle/input/**/boop-2-*-end.pt"


def stage(mode, a, extra):
    cmd = [sys.executable, "-m", "torch.distributed.run", "--standalone", "--nproc_per_node", "2",
           str(HERE / "eval2.py"), "--backend", "gpu", "--mode", mode, "--data", a.data, "--out", a.out,
           "--baselines", a.baselines] + extra
    print(f"[{time.strftime('%H:%M:%S')}] stage {mode}: {' '.join(cmd)}", flush=True)
    t0 = time.time()
    rc = subprocess.run(cmd).returncode
    print(f"[{time.strftime('%H:%M:%S')}] stage {mode} exit {rc} after {time.time() - t0:.0f} s", flush=True)
    if rc:
        sys.exit(f"stage {mode} failed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--baselines", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--weights-glob", default=GLOBS)
    ap.add_argument("--only", choices=["dev", "quant", "test"], action="append")
    ap.add_argument("--weights", help="skip dev and use these weights")
    a = ap.parse_args()
    todo = a.only or ["dev", "quant", "test"]
    if "dev" in todo and not a.weights:
        stage("dev", a, ["--weights-glob", a.weights_glob])
    weights = a.weights or json.loads((Path(a.out) / "eval_dev.json").read_text())["selected"]["file"]
    print("selected weights:", weights, flush=True)
    for mode in ("quant", "test"):
        if mode in todo:
            stage(mode, a, ["--weights", weights])


if __name__ == "__main__":
    main()
