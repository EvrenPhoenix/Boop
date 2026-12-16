"""
Sensitivity check for the name probes, run on a published results.json.

The strict 'self_name' rubric needs 'I'm Boop', 'my name is Boop' and similar, so it fails a correct
reply such as 'Boop-1.1, at your service!'. This looser check, written after the results were seen and
applied identically to both models, counts any reply that names the model itself (Boop-1, Boop-1.1, or
'I'm Boop') unless it confuses its own name with the user's. It does not replace the official scores.

    python evaluations/boop-1.1/name_check.py [evaluations/boop-1.1/results/results.json]
"""

import json
import re
import sys
from pathlib import Path


def names_itself(reply):
    low = reply.lower()
    own = re.search(r"\bboop-1(\.1)?\b", low) or re.search(r"\b(i'm|i am|my name is|my name's|call me|it's)\s+boop\b", low)
    confused = re.search(r"\b(you're|you are|your name)\b", low) and not re.search(r"\bi'm\b|\bmy name\b", low)
    return bool(own) and not confused


def main():
    path = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "results" / "results.json")
    res = json.loads(path.read_text(encoding="utf-8"))
    groups = ["own name", "name (seen phrasing)", "name (unseen phrasing)"]
    print("| Group | " + " | ".join(res["replies"]) + " |")
    print("|---|" + "---|" * len(res["replies"]))
    for g in groups:
        cells = []
        for model, rows in res["replies"].items():
            hits = [names_itself(t) for p, r in zip(res["probes"], rows) if p["group"] == g for t in r["samples"]]
            cells.append(f"{sum(hits)}/{len(hits)}")
        print(f"| {g} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
