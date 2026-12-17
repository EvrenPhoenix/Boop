"""Reuse a Boop-1.7 dialogue set for Boop-1.8 without changing its text. Written by Claude Code (MIT).

Drops every conversation that (a) calls Boop "Boop-1.7", since Boop-1.8 should not learn the old name,
or (b) contains the final message of a probe (the same rule as build_v7.py, with the same exemption for
generic Boop-1.6 and Boop-1.7 wordings that Boop-1.7 was already trained on). Kept conversations are
copied byte for byte.

    python datasets/boop-1.8/v7/filter_dialogue.py --in names/train.txt --out names18/train.txt \
        --forbid probes-all.json --exempt-train v6/train.txt focus/train.txt names/train.txt
"""

import argparse
import json
import re
from collections import Counter
from pathlib import Path


def norm(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--forbid", required=True)
    ap.add_argument("--exempt-train", nargs="*", default=[])
    ap.add_argument("--validation", action="store_true", help="validation text: drop only the Boop-1.7 conversations")
    a = ap.parse_args()
    exempt = {norm(ln[6:]) for f in a.exempt_train for ln in open(f, encoding="utf-8") if ln.startswith("User: ")}
    forbid = {norm(r["user"]) for r in json.loads(Path(a.forbid).read_text(encoding="utf-8"))
              if norm(r["user"]) and (r["source"].startswith("boop-1.8") or norm(r["user"]) not in exempt)}
    kept, dropped = [], Counter()
    for conv in Path(a.inp).read_text(encoding="utf-8").split("\n\n"):
        if not conv.strip():
            continue
        if "Boop-1.7" in conv:
            dropped["calls Boop Boop-1.7"] += 1
            continue
        if not a.validation and any(ln.startswith("User: ") and norm(ln[6:]) in forbid for ln in conv.split("\n")):
            dropped["contains a probe message"] += 1
            continue
        kept.append(conv.strip("\n"))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text("\n\n".join(kept) + "\n", encoding="utf-8")
    print(json.dumps({"kept": len(kept), "dropped": dict(dropped)}))


if __name__ == "__main__":
    main()
