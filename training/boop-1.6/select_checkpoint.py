"""
Choose Boop-1.6's released checkpoint from the phase-end states, without the final probes.

    python training/boop-1.6/select_checkpoint.py runs/boop-1.6/phase*-step*.pt --out runs/boop-1.6/selection.json

The rule was fixed before any candidate was scored:

1. the highest pass rate on dataset v5's 70 development checks over five sampled replies each
   (temperature 0.7, top-k 15, the web app's settings), because the app samples;
2. then the greedy pass rate on the same checks;
3. then the lower validation loss on dataset v5's validation split.

The development checks use reserved names, words and sums that occur in neither training nor the
final probes. Boop-1.5's validation loss is reported as a forgetting signal but is not part of the
rule: it rises as Boop-1.6 stops repeating Boop-1.5's stock wording, which is intended.
"""

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "evaluations/boop-1.6"))


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


trainer = module("boop16_train", HERE / "train.py")
evaluate = module("boop16_evaluate", ROOT / "evaluations/boop-1.6/evaluate.py")
SEEDS = [16_990_000 + j for j in range(5)]  # not the final evaluation's seeds


def check(reply, c):
    low = reply.lower()
    ok = all(e.lower() in low for e in c["expect"]) and not any(f.lower() in low for f in c["forbid"])
    for e in c["expect"]:
        i = low.find(e.lower())
        if i >= 0 and i + len(e) < len(reply) and reply[i + len(e)].isalnum() and e.isalnum():
            ok = False
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("checkpoints", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--threads", type=int, default=4)
    args = ap.parse_args()
    torch.set_num_threads(args.threads)
    checks = json.loads((ROOT / "datasets/boop-1.6/v5/dev.json").read_text())
    rows = []
    for path in args.checkpoints:
        state = torch.load(path, map_location="cpu", weights_only=False)
        last = state["history"][-1]
        _, model, tok = evaluate.load(f"candidate={path}")
        greedy, _ = trainer.dev_score(model, tok, checks)
        sampled, failures = 0, []
        for c in checks:
            prompt = trainer.chat_prompt(c["history"], c["user"])
            for seed, reply in zip(SEEDS, evaluate.sample_batch(model, tok, prompt, SEEDS)):
                ok = check(reply.strip(), c)
                sampled += ok
                if not ok:
                    failures.append(dict(user=c["user"], seed=seed, reply=reply.strip()))
        row = dict(checkpoint=str(path), step=state["step"], val=last["val"], v4_val=last["v4_val"],
                   dev_greedy=greedy, dev_sampled=sampled / (len(checks) * len(SEEDS)), sampled_failures=failures)
        rows.append(row)
        print(f"{path}: step {row['step']} sampled {row['dev_sampled']:.3f} greedy {greedy:.3f} "
              f"val {row['val']:.4f} v4 {row['v4_val']:.4f}", flush=True)
    best = max(rows, key=lambda r: (r["dev_sampled"], r["dev_greedy"], -r["val"]))
    Path(args.out).write_text(json.dumps(dict(rule=__doc__.split("The rule")[1].split("The development")[0].strip(),
                                              seeds=SEEDS, candidates=rows, selected=best["checkpoint"]), indent=1) + "\n")
    print("selected", best["checkpoint"])


if __name__ == "__main__":
    main()
