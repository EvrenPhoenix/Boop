"""
A focus set for Boop-1.7's consolidation phase: the same generator as dataset v6, with episode
weights shifted towards the skills that were weakest on the development probes during phase B:
repeating names exactly (introductions, recall, corrections, spelling), copying codes and strings,
and arithmetic.

    python datasets/boop-1.7/v6/build_focus.py --out FOCUS --probes-dir V6 [--conversations 100000]

Only training-split items are used (names, number pairs, codes, words), with a seed of its own, so
the development and test probes stay unseen. Random codes and strings are not split by item, so any
conversation containing a code or string (with a digit) that a development or test probe expects is
dropped as well (the
number dropped is recorded). check_split.py is then run on training + focus together.
Writes FOCUS/train.txt and FOCUS/val.txt (the val file uses development-split items, for loss
monitoring only).
"""

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_dataset as bd  # noqa: E402

SEED = "17062026-focus"
FOCUS = {
    "intro": 12, "recall_name": 12, "correct_name": 5, "spell_name": 4, "rename_boop": 1, "intro_feeling": 3,
    "copy": 6, "code": 4, "ask_code": 4, "spell_word": 2,
    "arith": 14, "compare": 2,
    "feeling": 4, "social": 2, "identity": 1, "pet": 2, "ask_pet": 2,
}


class FocusBuilder(bd.Builder):
    EPISODES = FOCUS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--probes-dir", required=True, help="folder with dev_probes.jsonl and test_probes.jsonl")
    ap.add_argument("--conversations", type=int, default=100_000)
    ap.add_argument("--val-conversations", type=int, default=2000)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    P = bd.build_pools()
    res = {"episode_weights": FOCUS, "dropped_for_probe_answers": {}}
    answers = set()
    for f in ("dev_probes.jsonl", "test_probes.jsonl"):
        for line in open(Path(a.probes_dir) / f, encoding="utf-8"):
            p = json.loads(line)
            # Generated codes and strings (they contain a digit); names, words and sums are split by item.
            answers.update(x for x in p["all"] if len(x) >= 5 and any(c.isdigit() for c in x))
    for split, n, fname in ((bd.TRAIN, a.conversations, "train.txt"), (bd.DEV, a.val_conversations, "val.txt")):
        b = FocusBuilder(P, split, random.Random(f"{SEED}-{split}"))
        texts = [bd.render(b.conversation()) for _ in range(n)]
        kept = [t for t in texts if not any(x in t for x in answers)]
        res["dropped_for_probe_answers"][split] = len(texts) - len(kept)
        texts = kept
        (out / fname).write_text("\n\n".join(texts) + "\n", encoding="utf-8")
        res[split] = bd.stats(texts)
    res["sha256"] = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.glob("*.txt"))}
    (out / "stats.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k in ("sha256", "dropped_for_probe_answers")}, indent=1))
    print({s: {k: res[s][k] for k in ("conversations", "exchanges", "characters")} for s in (bd.TRAIN, bd.DEV)})


if __name__ == "__main__":
    main()
