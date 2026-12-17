"""
Combine results.json files from separate evaluate.py runs into one report, and add paired bootstrap
intervals for the difference between one model and each other model.

    python evaluations/boop-1.7/combine.py --result runs/eval/boop-1.7-test-baselines/results.json \
        --result runs/eval/boop-1.7-test/results.json --bpb runs/eval/boop-1.7-bpb-baselines/bits_per_byte.json \
        --bpb runs/eval/boop-1.7-bpb/bits_per_byte.json --versus boop-1.7 --out evaluations/boop-1.7/results

Separate runs are comparable because every reply's seed depends only on the probe (see evaluate.py),
never on which other models were run; the script checks that every run used the same probes.
"""

import argparse
import json
import random
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from evaluate import write_reports  # noqa: E402


def bootstrap(diffs, n=10000, seed=7):
    rng = random.Random(seed)
    means = sorted(statistics.fmean(rng.choices(diffs, k=len(diffs))) for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--result", action="append", required=True)
    ap.add_argument("--bpb", action="append", default=[])
    ap.add_argument("--versus", required=True, help="the model compared with every other one")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    summaries, rows, bpb = [], {}, {}
    for p in a.result:
        r = json.loads(Path(p).read_text())
        summaries += r["summaries"]
        rows.update(r["rows"])
        bpb.update(r.get("bits_per_byte") or {})
    for p in a.bpb:
        bpb.update(json.loads(Path(p).read_text()))
    ids = {m: [x["id"] for x in rs] for m, rs in rows.items()}
    first = next(iter(ids.values()))
    if any(v != first for v in ids.values()):
        sys.exit("the runs used different probes")
    out = Path(a.out)
    write_reports(out, summaries, rows, bpb)
    base = {x["id"]: x for x in rows[a.versus]}
    diffs = {"versus": a.versus, "rows": []}
    lines = ["", f"## Differences: {a.versus} minus each other model (paired by probe, 95% bootstrap interval)", "",
             "| Versus | Sampled difference | 95% interval | Greedy difference | 95% interval |",
             "|---|---:|---|---:|---|"]
    for m, rs in rows.items():
        if m == a.versus:
            continue
        ds = [statistics.fmean(base[x["id"]]["sample_pass"]) - statistics.fmean(x["sample_pass"]) for x in rs]
        dg = [float(base[x["id"]]["greedy_pass"]) - float(x["greedy_pass"]) for x in rs]
        (sl, sh), (gl, gh) = bootstrap(ds), bootstrap(dg)
        diffs["rows"].append(dict(model=m, sampled=statistics.fmean(ds), sampled_ci=[sl, sh],
                                  greedy=statistics.fmean(dg), greedy_ci=[gl, gh]))
        lines.append(f"| {m} | {100 * statistics.fmean(ds):+.1f} pts | {100 * sl:+.1f} to {100 * sh:+.1f} | "
                     f"{100 * statistics.fmean(dg):+.1f} pts | {100 * gl:+.1f} to {100 * gh:+.1f} |")
    with open(out / "summary.md", "a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    (out / "differences.json").write_text(json.dumps(diffs, indent=1) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
