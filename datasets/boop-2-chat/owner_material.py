"""Convert and check owner-written Boop material (identity, personality, empathy, recall).

    python datasets/boop-2-chat/owner_material.py check   boop-owner.txt
    python datasets/boop-2-chat/owner_material.py convert boop-owner.txt --out boop-owner.jsonl

The text format is described in datasets/boop-2-chat/OWNER_TEMPLATE.md. In short:

    === identity                    <- section tag for the conversations below it
    U: (what a person says)
    B: (what Boop says)
                                    <- a blank line ends one conversation
    # a line starting with '#' is a comment

`convert` writes the JSON Lines that build_chat.py --identity reads ({"turns": [[role, text], ...],
"tag": ...}). `check` reports problems without writing anything. Both apply exactly the screening that
the data build applies, so a conversation that passes here is not cut later. Overlap with the frozen
evaluation probes is detected from hashes only: the checker never shows probe text, and it says only
that a line is too close to an evaluation item, not which one.

This tool never writes, suggests or completes conversation text. Everything in the file must be the
owner's own writing.
"""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "datasets/boop-2"))
import filters as F  # noqa: E402

TAGS = ("identity", "personality", "empathy", "recall", "everyday")
# Spellings and words that read as American; a warning only, since quoted speech may use them.
AMERICAN = re.compile(r"\b(?:color|favorite|favor|realize|organize|apologize|recognize|center|theater|"
                      r"mom|candy|cookie|vacation|apartment|sidewalk|gotten|math|fall season|zip code|cell phone|"
                      r"gas station|trash|soccer|airplane|elevator|faucet|diaper|pants)\b", re.I)


def parse(text):
    """Returns ([{"tag", "line", "turns"}], [errors])."""
    convs, errors = [], []
    tag, cur, start = None, [], 0

    def flush():
        nonlocal cur
        if cur:
            convs.append({"tag": tag, "line": start, "turns": cur})
        cur = []

    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if line.startswith("#"):
            continue
        if not line:
            flush()
            continue
        if line.startswith("==="):
            flush()
            tag = line.strip("= ").lower() or None
            if tag not in TAGS:
                errors.append((n, f"unknown section '{tag}' (use one of {', '.join(TAGS)})"))
            continue
        m = re.match(r"^([UB]):\s*(.*)$", line)
        if not m:
            if cur:  # a continuation of the previous turn
                cur[-1][1] += " " + line
                continue
            errors.append((n, "a turn must start with 'U:' or 'B:'"))
            continue
        role = "user" if m.group(1) == "U" else "assistant"
        if not cur:
            start = n
        if cur and cur[-1][0] == role:
            errors.append((n, "two turns in a row from the same speaker"))
        cur.append([role, m.group(2).strip()])
    flush()
    return convs, errors


def check(convs, probe):
    """Returns (errors, warnings, stats). Errors are lines the data build would cut or that must change."""
    import build_chat as B
    errors, warnings = [], []
    replies = Counter()
    stats = defaultdict(Counter)
    for c in convs:
        n, turns, tag = c["line"], c["turns"], c["tag"] or "untagged"
        if not turns or turns[0][0] != "user":
            errors.append((n, "a conversation must start with U:"))
        if turns and turns[-1][0] != "assistant":
            errors.append((n, "a conversation must end with B:"))
        for role, t in turns:
            why = B.user_problem(t, probe) if role == "user" else B.reply_problem(t, owner=True)
            if why == "evaluation-overlap":
                errors.append((n, "a user line is too close to an evaluation item; please rephrase it in your own words"))
            elif why:
                errors.append((n, f"{'user' if role == 'user' else 'Boop'} line rejected by the data build: {why}"))
            if F.copies_illustration(t):
                errors.append((n, "this line copies Claude's illustrative conversation (docs/boop-2/PERSONALITY.md); "
                                  "owner material must be your own words"))
            if role == "assistant":
                w = len(t.split())
                if w > 80:
                    warnings.append((n, f"long Boop reply ({w} words); 1 to 3 sentences usually teach more"))
                replies[F.norm_key(t)] += 1
                stats[tag]["boop_words"] += w
            if AMERICAN.search(t):
                warnings.append((n, f"possible American spelling or word: '{AMERICAN.search(t).group(0)}'"))
        stats[tag]["conversations"] += 1
        stats[tag]["turns"] += len(turns)
    for c in convs:
        for role, t in c["turns"]:
            if role == "assistant" and replies[F.norm_key(t)] > 2:
                errors.append((c["line"], "the same Boop reply appears more than twice; vary the wording"))
                break
    dup = Counter(json.dumps(c["turns"]) for c in convs)
    for c in convs:
        if dup[json.dumps(c["turns"])] > 1:
            warnings.append((c["line"], "this conversation appears more than once (only one copy is kept)"))
    return errors, warnings, {k: dict(v) for k, v in stats.items()}


def load_probe():
    pj = json.loads((ROOT / "evaluations/boop-2/probe_ngrams.json").read_text())
    return {"shingles": set(pj["shingles8"]), "messages": set(pj["messages"])}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("action", choices=["check", "convert"])
    ap.add_argument("file")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    convs, perr = parse(Path(a.file).read_text(encoding="utf-8"))
    errors, warnings, stats = check(convs, load_probe())
    errors = perr + errors
    for n, msg in sorted(set(errors)):
        print(f"ERROR   line {n}: {msg}")
    for n, msg in sorted(set(warnings)):
        print(f"warning line {n}: {msg}")
    print(json.dumps({"conversations": len(convs), "by_section": stats}, indent=1))
    if errors:
        print(f"{len(set(errors))} error(s): nothing written.")
        return 1
    if a.action == "convert":
        if not a.out:
            ap.error("convert needs --out")
        with open(a.out, "w", encoding="utf-8") as f:
            for c in convs:
                f.write(json.dumps({"turns": c["turns"], "tag": c["tag"]}, ensure_ascii=False) + "\n")
        print("written", a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
