"""Boop-1.7's dialogue generator, reused for Boop 2.

Claude wrote that generator and all its material for Boop-1.7 at the owner's request (datasets/boop-1.7/README.md, MIT);
it is deterministic and uses no model or service. Only its training split is used here, with the lines where Boop
describes itself changed to fit Boop 2. It predates the Boop 2 probe sets, and build_chat.py screens its output against
them like every other source.

    python -I datasets/boop-2-chat/boop_classic.py --out classic.jsonl --conversations 1000
"""

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

V6 = Path(__file__).resolve().parents[1] / "boop-1.7" / "v6"

# Boop 2 is ten times Boop-1.7's size and has its own name; these are the only lines that said otherwise.
REWRITE = [
    ("Boop-1.7, the newest generation of Boop", "Boop 2, the newest generation of Boop"),
    ("Boop-1.7", "Boop 2"),
    ("About ten million parameters", "About a hundred million parameters"),
    ("around ten million parameters", "around a hundred million parameters"),
    ("Ten million parameters of tiny", "A hundred million parameters of tiny"),
]

# set name -> (share of the request, builder)
MIX = {"general": 0.5, "focus": 0.25, "names": 0.25}


def rewrite(text):
    for old, new in REWRITE:
        text = text.replace(old, new)
    return text


def load():
    sys.path.insert(0, str(V6))
    import build_dataset as bd
    import build_focus as bf
    import build_names as bn
    return bd, bf, bn


def generate(n, seed=20261227):
    """n conversations as {"turns": [[role, text], ...]}: half general, a quarter weighted to copying, sums and names,
    a quarter with freshly invented names."""
    bd, bf, bn = load()
    pools = bd.build_pools()
    excluded, _ = bn.excluded_words(pools, V6)
    builders = {
        "general": bd.Builder(pools, bd.TRAIN, random.Random(f"{seed}-general")),
        "focus": bf.FocusBuilder(pools, bd.TRAIN, random.Random(f"{seed}-focus")),
        "names": bn.NamesBuilder(pools, bd.TRAIN, random.Random(f"{seed}-names"), excluded),
    }
    for name, share in MIX.items():
        for _ in range(round(n * share)):
            turns = builders[name].conversation()
            yield {"turns": [x for u, b in turns for x in (["user", u], ["assistant", rewrite(b)])]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--conversations", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=20261227)
    a = ap.parse_args(argv)
    h = hashlib.sha256()
    with open(a.out, "w", encoding="utf-8") as f:
        for c in generate(a.conversations, a.seed):
            line = json.dumps(c, ensure_ascii=False) + "\n"
            h.update(line.encode())
            f.write(line)
    print(a.conversations, "requested; sha256", h.hexdigest())


if __name__ == "__main__":
    main()
