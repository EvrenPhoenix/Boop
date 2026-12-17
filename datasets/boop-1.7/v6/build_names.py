"""
A names set for Boop-1.7's phase D: the same generator as dataset v6, weighted towards conversations
that need a name repeated exactly (introductions, recall after other turns, corrections, spelling,
pets), with most names made up afresh and used only once.

Why: on the development probes after phase C, Boop-1.7 cut new names short or turned them into
names it had memorised ("Darragh" -> "Darra", "Darren"). Dataset v6 draws names from a fixed pool of
about 1,700 training names, each seen thousands of times, so the model could learn them as whole
units instead of learning to copy. A name used only once can only be repeated by copying it.

    python datasets/boop-1.7/v6/build_names.py --out NAMES --probes-dir V6 [--conversations 150000]

Fresh names are invented syllable names, splices of two training names, and training names with a
letter changed, doubled or dropped. Every fresh name is checked against the development and test
name pools (real and invented names and pet names) and against every word a development or test
probe expects, case-insensitively, and is rejected if it matches. The other names come from the
training pools only. Codes and strings that a development or test probe expects are dropped as in
build_focus.py. Writes NAMES/train.txt, NAMES/val.txt (val uses development-split items and its
own fresh names, for loss monitoring only) and NAMES/stats.json.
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
from content import names as nm  # noqa: E402

SEED = "17062026-names"
NAMES = {
    "intro": 18, "recall_name": 18, "correct_name": 8, "spell_name": 5, "intro_feeling": 5, "rename_boop": 1,
    "pet": 5, "ask_pet": 5, "copy": 5, "code": 2, "ask_code": 2,
    "arith": 6, "feeling": 4, "social": 2, "identity": 1,
}

ONSETS = ("b c d f g h j k l m n p r s t v w y z br bl ch cl cr dr dw fl fr gl gr gw kh kn ll ph pr rh "
          "sh sk sl sn st sw th tr tw wr zh qu").split()
VOWELS = "a e i o u y a e i o ae ai ao au ea ee ei eo ia ie io oa oi oo ou ua ui aa".split()
CODAS = [""] * 6 + "n r s l m x z th gh dd ll nn rr ck ng nd rt lm sh ch ff ss ph wyn ith".split()


class NamesBuilder(bd.Builder):
    EPISODES = NAMES

    def __init__(self, P, split, rng, excluded, fresh_share=0.75, pet_fresh_share=0.5):
        super().__init__(P, split, rng)
        self.excluded = excluded
        self.used = set()
        self.fresh_share, self.pet_fresh_share = fresh_share, pet_fresh_share
        self.real = bd.pool(P, "name_real", split)
        self.fresh_count = 0

    def candidate(self):
        r = self.rng.random()
        if r < 0.4:  # invented syllables
            syl = self.rng.choice([1, 2, 2, 2, 3, 3, 4])
            s = "".join(self.rng.choice(ONSETS if i == 0 or self.rng.random() < 0.75 else [""]) +
                        self.rng.choice(VOWELS) for i in range(syl)) + self.rng.choice(CODAS)
        elif r < 0.75:  # splice of two training names
            a, b = self.rng.choice(self.real), self.rng.choice(self.real)
            s = a[:self.rng.randint(2, max(2, min(5, len(a))))] + b[-self.rng.randint(2, max(2, min(5, len(b)))):]
        else:  # a training name with one letter changed, doubled or dropped
            s = self.rng.choice(self.real)
            i = self.rng.randrange(1, max(2, len(s)))
            op = self.rng.random()
            if op < 0.4:
                s = s[:i] + self.rng.choice("abcdefghiklmnoprstuvwyz") + s[i + 1:]
            elif op < 0.75:
                s = s[:i] + s[i - 1] * self.rng.choice([1, 1, 2]) + s[i:]
            else:
                s = s[:i] + s[i + 1:]
        return s[:1].upper() + s[1:].lower() if s.isascii() else s[:1].upper() + s[1:]

    def fresh(self):
        while True:
            s = self.candidate()
            if 3 <= len(s) <= 12 and s.replace("-", "").isalpha() and s.casefold() not in self.excluded \
                    and s not in self.used:
                self.used.add(s)
                self.fresh_count += 1
                return s

    def pick(self, ns):
        if ns == "name" and self.rng.random() < self.fresh_share:
            return self.fresh()
        if ns == "pet_name" and self.rng.random() < self.pet_fresh_share:
            return self.fresh()
        return super().pick(ns)


def excluded_words(P, probes_dir):
    """Every development and test name, and every word a development or test probe expects."""
    out = {n.casefold() for n in nm.RESERVED}
    for ns in ("name_real", "name_inv", "pet_name"):
        for split in (bd.DEV, bd.TEST):
            out.update(n.casefold() for n in P[ns][split])
    answers = set()
    for f in ("dev_probes.jsonl", "test_probes.jsonl"):
        for line in open(Path(probes_dir) / f, encoding="utf-8"):
            p = json.loads(line)
            for x in p["all"] + p["any"]:
                out.update(w.casefold() for w in x.replace("-", " ").split())
                if len(x) >= 5 and any(c.isdigit() for c in x):
                    answers.add(x)
    return out, answers


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--probes-dir", required=True, help="folder with dev_probes.jsonl and test_probes.jsonl")
    ap.add_argument("--conversations", type=int, default=150_000)
    ap.add_argument("--val-conversations", type=int, default=2000)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    P = bd.build_pools()
    excluded, answers = excluded_words(P, a.probes_dir)
    res = {"episode_weights": NAMES, "excluded_words": len(excluded), "dropped_for_probe_answers": {},
           "fresh_names": {}}
    val_used = set()
    for split, n, fname in ((bd.DEV, a.val_conversations, "val.txt"), (bd.TRAIN, a.conversations, "train.txt")):
        # Validation fresh names are generated first and kept out of training too.
        b = NamesBuilder(P, split, random.Random(f"{SEED}-{split}"), excluded | val_used)
        texts = [bd.render(b.conversation()) for _ in range(n)]
        kept = [t for t in texts if not any(x in t for x in answers)]
        res["dropped_for_probe_answers"][split] = len(texts) - len(kept)
        res["fresh_names"][split] = len(b.used)
        if split == bd.DEV:
            val_used = {s.casefold() for s in b.used}
        (out / fname).write_text("\n\n".join(kept) + "\n", encoding="utf-8")
        res[split] = bd.stats(kept)
    res["sha256"] = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.glob("*.txt"))}
    (out / "stats.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k in ("sha256", "dropped_for_probe_answers", "fresh_names",
                                                            "excluded_words")}, indent=1))
    print({s: {k: res[s][k] for k in ("conversations", "exchanges", "characters")} for s in (bd.TRAIN, bd.DEV)})


if __name__ == "__main__":
    main()
