"""
Choose Boop-1.7's released weights from the merged global checkpoints, without the test probes.

    python training/boop-1.7/select_checkpoint.py runs/boop-1.7/exchange/global-v*.pt \
        --probes-dir DATA/v6 --dialogue-val DATA/v6/val.txt --out runs/boop-1.7/selection

The rule was fixed before any candidate was scored:

1. the highest sampled pass rate on the development probes (the 28 hand-written development probes
   plus dataset v6's 145 generated ones; three replies each at temperature 0.7 and top-k 15, the
   web app's settings), because the app samples;
2. then the greedy pass rate on the same probes;
3. then the lower bits per byte on dataset v6's validation dialogue.

Development probes use names, words, sums and facts reserved for the development split, which occur
in neither the training data nor the test probes. The test probes are not read by this script.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("checkpoints", nargs="+")
    ap.add_argument("--probes-dir", required=True)
    ap.add_argument("--dialogue-val", required=True)
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for path in args.checkpoints:
        name = Path(path).stem
        dest = out / name
        if not (dest / "results.json").exists():
            subprocess.run([sys.executable, str(ROOT / "evaluations/boop-1.7/evaluate.py"), "--set", "dev",
                            "--probes-dir", args.probes_dir, "--model", f"{name}={path}",
                            "--bpb", f"dialogue={args.dialogue_val}", "--threads", str(args.threads),
                            "--out", str(dest)], check=True)
        res = json.loads((dest / "results.json").read_text())
        s = next(x for x in res["summaries"] if x["model"] == name)
        row = dict(checkpoint=str(path), sampled=s["sampled"], greedy=s["greedy"],
                   dialogue_bpb=res["bits_per_byte"][name]["dialogue"])
        rows.append(row)
        print(f"{name}: sampled {row['sampled']:.3f} greedy {row['greedy']:.3f} bpb {row['dialogue_bpb']:.4f}",
              flush=True)
    best = max(rows, key=lambda r: (r["sampled"], r["greedy"], -r["dialogue_bpb"]))
    rule = __doc__.split("The rule")[1].split("Development probes")[0].strip()
    (out / "selection.json").write_text(json.dumps(dict(rule=rule, candidates=rows, selected=best["checkpoint"]),
                                                   indent=1) + "\n")
    print("selected", best["checkpoint"])


if __name__ == "__main__":
    main()
