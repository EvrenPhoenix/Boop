"""Freeze the GPT-1 comparison probes before any training, and hash them for the overlap screen.

python evaluations/boop-2/gpt1/freeze.py          # writes FROZEN.json and probe_ngrams.json
python evaluations/boop-2/gpt1/freeze.py --check  # fails if the frozen probes changed
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "datasets/boop-2"))
sys.path.insert(0, str(HERE))
import filters as F  # noqa: E402
import probes_v3  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    sha = hashlib.sha256((HERE / "probes_v3.py").read_bytes()).hexdigest()
    frozen = HERE / "FROZEN.json"
    if a.check:
        same = json.loads(frozen.read_text())["sha256"] == sha
        print("frozen probes unchanged" if same else "CHANGED: probes_v3.py")
        return 0 if same else 1
    msgs = set()
    for p in probes_v3.DEV + probes_v3.TEST:
        msgs.add(p["user"])
        msgs.update(h[0] for h in p["history"])
    shingles = set()
    for m in msgs:
        shingles |= F.shingles(m, 8)
    (HERE / "probe_ngrams.json").write_text(
        json.dumps(
            {
                "note": "Hashes of probes_v3 user messages; training text that overlaps them is dropped.",
                "messages": sorted(F.norm_key(m).hex() for m in msgs),
                "shingles8": sorted(shingles),
            }
        )
    )
    frozen.write_text(
        json.dumps(
            {
                "frozen_on": "2026-12-28",
                "file": "probes_v3.py",
                "sha256": sha,
                "dev": len(probes_v3.DEV),
                "test": len(probes_v3.TEST),
                "rule": "DEV guides choices. TEST is run once, on the final candidate, Boop 2.0.0 and GPT-1, "
                "and is never used to choose anything.",
            },
            indent=1,
        )
        + "\n"
    )
    print(len(msgs), "user messages;", len(probes_v3.DEV), "dev and", len(probes_v3.TEST), "test probes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
