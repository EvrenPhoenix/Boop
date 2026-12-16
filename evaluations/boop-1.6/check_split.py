"""
Audit the separation between dataset v5 and the held-out probes.

    python evaluations/boop-1.6/check_split.py

Fails if training text contains a held-out name (as a name), word, number or arithmetic pair, any
probe conversation, or a validation-reserved value. Reports, without failing, which probe final
messages also occur as a user line in training: those probes test a familiar wording in a new
situation, and the report lists them so results can be read with that in mind.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import probes as P  # noqa: E402

DATA = ROOT / "datasets/boop-1.6/v5"


def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()


def main():
    train = (DATA / "train.txt").read_text(encoding="utf-8")
    convs = train.strip().split("\n\n")
    users = [l[6:] for c in convs for l in c.split("\n") if l.startswith("User: ")]
    user_norm = {norm(u) for u in users}
    problems = []
    common = {"sunny", "pickle", "clover", "ember", "pebble", "kit", "bo", "al", "jo", "wen", "flo", "quince"}
    tokens = re.findall(r"[A-Za-z][A-Za-z'-]*", train)
    seen = set()
    for t in tokens:
        lw = t.lower().split("'")[0]
        if lw in {n.lower() for n in P.HOLDOUT_NAMES} and (lw not in common or t[0].isupper()):
            seen.add(t)
    if seen:
        problems.append(f"held-out names in training: {sorted(seen)[:20]}")
    low = train.lower()
    for w in P.HOLDOUT_WORDS:
        if re.search(r"\b" + re.escape(w.lower()) + r"(s|es)?\b", low):
            problems.append(f"held-out word in training: {w}")
    numbers = set(re.findall(r"\d+", train))
    for n in P.HOLDOUT_NUMBERS:
        if n in numbers:
            problems.append(f"held-out number in training: {n}")
    for a, b, op in P.HOLDOUT_PAIRS:
        for x, y in ([(a, b), (b, a)] if op == "+" else [(a, b)]):
            if re.search(rf"(?<!\d){x} ?\{op} ?{y}(?!\d)", train):
                problems.append(f"held-out sum in training: {x} {op} {y}")
    conv_users = [tuple(norm(l[6:]) for l in c.split("\n") if l.startswith("User: ")) for c in convs]
    probe_convs = {tuple(norm(u) for u, _ in p["history"]) + (norm(p["user"]),) for p in P.probes}
    for cu in conv_users:
        for k in range(1, len(cu) + 1):
            if cu[:k] in probe_convs or cu[-k:] in probe_convs:
                problems.append(f"probe conversation in training: {cu}")
    familiar = [p["id"] for p in P.probes if norm(p["user"]) in user_norm]
    print(f"{len(convs):,} training conversations, {len(users):,} user lines checked against {len(P.probes)} probes")
    print(f"probes whose final message also occurs as a training user line ({len(familiar)}): {', '.join(familiar)}")
    if problems:
        print("\n".join(problems[:50]))
        sys.exit(1)
    print("no held-out names, words, numbers, sums or conversations in training")


if __name__ == "__main__":
    main()
