"""Freeze Boop 2's evaluation probes and write the hashes the data build uses to remove overlap.

    python evaluations/boop-2/freeze.py          # writes FROZEN.json and probe_ngrams.json
    python evaluations/boop-2/freeze.py --check  # fails if any frozen file changed

probe_ngrams.json holds only hashes of user messages (whole-message keys and 8-word shingles) from
every probe set that will be run, Boop 2's and Boop-1.7's. No expected answers leave this folder.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "datasets/boop-2"))
sys.path.insert(0, str(HERE))
import filters as F  # noqa: E402
import probes  # noqa: E402

FROZEN_FILES = ["evaluations/boop-2/probes.py", "evaluations/boop-1.7/handwritten.py",
                "datasets/boop-1.7/v6/test_probes.jsonl", "datasets/boop-1.7/v6/dev_probes.jsonl",
                "evaluations/boop-2/probes_extra.py"]  # supplementary set, frozen 18 December 2026


def user_messages():
    sys.path.insert(0, str(ROOT / "evaluations/boop-1.7"))
    import handwritten as hw17
    sets = [probes.DEV, probes.TEST, hw17.DEV, hw17.TEST]
    for f in ("test_probes.jsonl", "dev_probes.jsonl"):
        sets.append([json.loads(l) for l in open(ROOT / "datasets/boop-1.7/v6" / f, encoding="utf-8")])
    for s in sets:
        for p in s:
            yield p["user"]
            for h in p.get("history", []):
                yield h[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    hashes = {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in FROZEN_FILES}
    frozen = HERE / "FROZEN.json"
    if a.check:
        want = json.loads(frozen.read_text())["sha256"]
        bad = [f for f in want if hashes.get(f) != want[f]]
        print("frozen files unchanged" if not bad else f"CHANGED: {bad}")
        return 1 if bad else 0
    msgs = sorted(set(user_messages()))
    sh = set()
    for m in msgs:
        sh |= F.shingles(m, 8)
    ng = {"note": "Hashes of probe user messages; build.py drops training text that overlaps them.",
          "messages": sorted(F.norm_key(m).hex() for m in msgs), "shingles8": sorted(sh)}
    (HERE / "probe_ngrams.json").write_text(json.dumps(ng))
    frozen.write_text(json.dumps({"frozen_on": "2026-12-17", "sha256": hashes,
                                  "counts": {"boop2_dev": len(probes.DEV), "boop2_test": len(probes.TEST)},
                                  "rule": "TEST probes are scored once, on the frozen candidate and baselines; never used for tuning."},
                                 indent=1))
    print(len(msgs), "user messages,", len(sh), "shingles;", len(probes.DEV), "dev and", len(probes.TEST), "test probes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
