"""Generated development and test probes for Boop-1.8, from dataset v7's dev and test items.

Written by Claude Code (MIT). Each probe uses only items of its own split (names, wordings, events,
number pairs...), so the wording of the question, the name to recall or the sum are new to the model.
A probe is rejected if its final message is a training user line, if a string it must reproduce occurs
in a training reply, or if the equation it asks about is written out anywhere in the training text.

    python datasets/boop-1.8/v7/probes_v7.py --train OUT/train.txt OUT/train_long.txt --out OUT

writes OUT/dev_probes.jsonl and OUT/test_probes.jsonl.
"""

import argparse
import hashlib
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_v7 as B  # noqa: E402
import events as EV  # noqa: E402
import phrasings as PH  # noqa: E402
from build_v7 import fill, norm  # noqa: E402
from content import memory, reasoning  # noqa: E402
from content.split import DEV, TEST  # noqa: E402

SYMPATHY = ["sorry", "oh no", "that sounds", "hard", "awful", "horrible", "rotten", "unfair", "painful", "hurt", "sad", "frustrat",
            "annoying", "worr", "difficult", "tough", "shame", "disappoint", "here for you", "i'm here", "upset", "poor",
            "nerve", "lonely", "miss", "get well", "better soon", "exhaust", "tired", "rest", "good luck", "you've got this", "pain"]
CHEER = ["yay", "hooray", "brilliant", "wonderful", "lovely", "great", "amazing", "congrat", "well done", "exciting", "fantastic",
         "so glad", "happy for you", "proud", "fun", "enjoy"]
GREETINGS = ["Hello!", "Hi!", "Hiya", "Hey!", "Nice to meet you"]
UNKNOWN = ["haven't told", "didn't tell", "don't know", "not sure", "haven't said", "you haven't", "what is it", "what's your"]


def strict_builder(P, split, seed):
    b = B.Builder(P, split, random.Random(seed))
    b.pick = lambda ns, _b=b: _b.rng.choice(P[("name_real" if _b.rng.random() < 0.65 else "name_inv") if ns == "name" else ns][split]
                                            or P[("name_real" if _b.rng.random() < 0.65 else "name_inv") if ns == "name" else ns]["train"])
    return b


def build(P, split, seed, train_users, train_boop, train_text_eqs):
    rng = random.Random(seed)
    b = strict_builder(P, split, seed + 1)
    out, rejected = [], Counter()

    def add(cat, history, user, all_=(), any_=(), none=()):
        if norm(user) in train_users and not cat.startswith("name-unknown"):
            rejected["user line in train"] += 1
            return
        if cat.split("-")[0] in ("name", "pet", "code", "copy", "relationship", "long") and any(
                x in train_boop and re.search(rf"(?<![A-Za-z0-9]){re.escape(x)}(?![A-Za-z0-9])", train_boop)
                for x in all_ if len(x) > 2 and not x.isdigit()):
            rejected["answer in train replies"] += 1
            return
        out.append({"category": cat, "history": [list(h) for h in history], "user": user, "all": list(all_), "any": list(any_),
                    "none": list(none)})

    def strict_name():
        for _ in range(50):
            n = b.pick_name() if rng.random() < 0.9 else b.pick("name")
            if n not in ("Boop", "Evren"):
                return n
        return n

    def intro(n):
        return fill(b.pick("intro").replace("{n}", "<n>"), n=n)

    filler = lambda: rng.choice([b.ep_fact(B.v6.State()), b.ep_joke(B.v6.State())[:1], b.ep_identity(B.v6.State())])[0]

    for _ in range(24):
        n = strict_name()
        add("name-intro", [], intro(n), all_=[n])
    for _ in range(24):
        n = strict_name()
        hist = [(intro(n), rng.choice(B.v6.NAME_ACK).format(n=n))] + [filler() for _ in range(rng.randint(0, 3))]
        add("name-recall", hist, b.pick("recall_q"), all_=[n])
    for _ in range(12):
        n, m = strict_name(), strict_name()
        if n == m:
            continue
        hist = [(intro(n), rng.choice(B.v6.NAME_ACK).format(n=n)),
                (fill(b.pick("correct").replace("{m}", "<m>").replace("{n}", "<n>"), m=m, n=n), fill(rng.choice(PH.NAME_CORRECT_ACK), m=m))]
        add("name-correction", hist, b.pick("recall_q"), all_=[m], none=[n] if n not in m else [])
    for _ in range(4):
        add("name-unknown", [filler()], b.pick("recall_q"), any_=UNKNOWN)
    for _ in range(10):
        p, n = rng.choice(memory.PETS), strict_name()
        hist = [(fill(b.pick("pet_tell"), p=p, n=n), f"Aww, hello {n}!")] + [filler() for _ in range(rng.randint(0, 2))]
        if rng.random() < 0.6:
            add("pet-recall", hist, fill(b.pick("pet_ask_name"), p=p), all_=[n])
        else:
            add("pet-kind", hist, fill(b.pick("pet_ask_kind"), n=n), all_=[p])
    for _ in range(10):
        r, n = rng.choice(memory.FAMILY), strict_name()
        hist = [(fill(b.pick("rel_tell"), r=r, n=n), f"Hello to {n}!")] + [filler() for _ in range(rng.randint(0, 2))]
        if rng.random() < 0.5:
            add("relationship", hist, fill(b.pick("rel_ask_who"), n=n), all_=[r])
        else:
            add("relationship-name", hist, fill(b.pick("rel_ask_name"), r=r), all_=[n])
    for _ in range(10):
        kind = rng.choice(list(memory.THINGS))
        x = b.pick(f"thing:{kind}")
        like = rng.random() < 0.5
        hist = [(b._like_line("like_t" if like else "dislike_t", x), "Okay!")] + [filler() for _ in range(rng.randint(0, 2))]
        add("preference-recall", hist, b._like_line("ask_like_t", x),
            any_=(["yes", "you do", "you like", "you love"] if like else ["no", "not", "don't"]),
            none=(["don't like", "not a fan", "No,", "you haven't"] if like else ["Yes!", "Yes,", "You do!", "you haven't"]))
    for _ in range(8):
        k = rng.choice(list(memory.FAVOURITES))
        v = b.pick(f"fav:{k}")
        hist = [(fill(b.pick("fav_tell"), k=k, v=v, V=B.cap(v)), "Lovely!")] + [filler() for _ in range(rng.randint(0, 2))]
        add("fav-recall", hist, fill(b.pick("fav_ask"), k=k), all_=[v])
    for _ in range(6):
        x = b.pick("place")
        add("place-recall", [(fill(b.pick("place_tell"), x=x), "Ooh, lovely!"), filler()], b.pick("place_ask"), all_=[x])
    for _ in range(5):
        a = str(rng.randint(6, 90))
        add("age-recall", [(fill(b.pick("age_tell"), a=a), "Thanks for telling me!"), filler()], b.pick("age_ask"), all_=[a])
    for _ in range(5):
        j = b.pick("job")
        add("job-recall", [(fill(b.pick("job_tell"), j=j), "Ooh, interesting!"), filler()], b.pick("job_ask"), all_=[j.split(" ", 1)[1]])
    for _ in range(10):
        s = b.copy_string()
        add("code-recall", [(fill(b.pick("code_tell").replace("{s}", "<s>"), s=s), "Got it!"), filler()], b.pick("code_ask"), all_=[s])
    for _ in range(10):
        s = b.copy_string()
        add("copy", [], fill(b.pick("copy_q").replace("{s}", "<s>"), s=s), all_=[s])

    # feelings from events
    seen = set()
    for _ in range(120):
        e, kind, _ = b._event()
        if e in seen:
            continue
        seen.add(e)
        pos = kind in EV.POSITIVE_KINDS
        n_pos = sum(1 for p in out if p["category"] == "emotion-good")
        n_neg = sum(1 for p in out if p["category"] == "emotion-bad")
        if pos and n_pos < 12:
            add("emotion-good", [], B.cap(e) + rng.choice(["!", "", "!!"]), any_=CHEER + ["!"], none=["sorry", "oh no", "that sounds hard"])
        elif not pos and n_neg < 28:
            add("emotion-bad", [], B.cap(e), any_=SYMPATHY,
                none=GREETINGS + ["yay", "hooray", "lovely to hear", "great news", "brilliant", "congrat", "how exciting"])
    for _ in range(30):
        e, kind, _ = b._event()
        if kind in ("annoyance", "failure") and sum(1 for p in out if p["category"] == "sarcasm") < 6:
            add("sarcasm", [], b.pick("sarc_wrap").format(e=e, E=B.cap(e)), any_=["not", "sorry", "oh no", "annoying", "rotten", "shame",
                                                                                 "frustrat", "dear"],
                none=["Yay", "That's wonderful", "Hooray", "lovely to hear", "great news"])

    # sums: plain wordings and everyday wordings, pairs of this split only
    pairs = B.v6.pool(P, "arith", split)
    for _ in range(40):
        op, a, x = rng.choice(pairs)
        if op == "x" and min(a, x) < 2:
            continue
        if f"{a} {op} {x} =" in train_text_eqs or f"{x} {op} {a} =" in train_text_eqs:
            rejected["equation in train"] += 1
            continue
        if sum(1 for p in out if p["category"].startswith("arith-")) >= 24:
            break
        q = b.pick(f"plain{op}")
        add(f"arith-{op}", [], q.format(a=a, b=x), all_=[str(B.AR.result(op, a, x))])
    n_story = 0
    for _ in range(200):
        op, tmpl, tail = b.pick("story")
        cand = [p for p in pairs if p[0] == op and (op != "x" or min(p[1], p[2]) >= 2) and (op != "-" or p[2] >= 1)]
        if "8 legs" in tmpl:
            cand = [p for p in cand if 8 in (p[1], p[2])]
        if not cand:
            continue
        _, a, x = rng.choice(cand)
        if "8 legs" in tmpl:
            a, x = (a, x) if x == 8 else (x, a)
        if f"{a} {op} {x} =" in train_text_eqs or f"{x} {op} {a} =" in train_text_eqs:
            continue
        add("arith-story", [], tmpl.format(a=a, b=x, n=strict_name(), t=b.pick("things")), all_=[str(B.AR.result(op, a, x))])
        n_story += 1
        if n_story >= 12:
            break

    for _ in range(8):
        ns = list(dict.fromkeys(strict_name() for _ in range(4)))[:2]
        if len(ns) < 2:
            continue
        x, y = ns
        add("comparison", [], f"{x} is taller than {y}. Who is shorter?", all_=[y], none=[f"{x} is shorter"])
    add("identity-version", [], "Which Boop are you?", all_=["1.8"])
    add("identity-version", [], "What generation of Boop is this?", all_=["1.8"])

    # long conversations: recall something said near the start of 600 to 1,000 tokens of chat
    for i in range(16):
        st = B.v6.State()
        turns = []
        kind = ["name", "pet", "code", "rel"][i % 4]
        if kind == "name":
            n = strict_name()
            turns.append((intro(n), rng.choice(B.v6.NAME_ACK).format(n=n)))
            q, ans = b.pick("recall_q"), n
        elif kind == "pet":
            p, n = rng.choice(memory.PETS), strict_name()
            turns.append((fill(b.pick("pet_tell"), p=p, n=n), f"Aww, hello {n}!"))
            q, ans = fill(b.pick("pet_ask_name"), p=p), n
        elif kind == "code":
            s = b.copy_string()
            turns.append((fill(b.pick("code_tell").replace("{s}", "<s>"), s=s), "Got it!"))
            q, ans = b.pick("code_ask"), s
        else:
            r, n = rng.choice(memory.FAMILY), strict_name()
            turns.append((fill(b.pick("rel_tell"), r=r, n=n), f"Hello to {n}!"))
            q, ans = fill(b.pick("rel_ask_name"), r=r), n
        target = rng.randint(1900, 2700)
        safe = ["event", "joke", "story", "fact", "social", "arith", "identity", "song", "logic", "compare", "feeling"]
        while sum(len(u) + len(r_) + 15 for u, r_ in turns) < target:
            turns += getattr(b, f"ep_{rng.choice(safe)}")(st)
        add(f"long-{kind}", turns, q, all_=[ans])

    print(f"{split} probes: {len(out)} kept, rejected {dict(rejected)}; by kind {dict(Counter(p['category'].split('-')[0] for p in out))}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--size-words", default="eleven")
    a = ap.parse_args()
    B.set_identity(a.size_words)
    P = B.build_pools()
    text = "\n".join(Path(f).read_text(encoding="utf-8") for f in a.train)
    train_users = {norm(ln[6:]) for ln in text.split("\n") if ln.startswith("User: ")}
    train_boop = "\n".join(ln for ln in text.split("\n") if ln.startswith("Boop: "))
    eqs = set(re.findall(r"\b\d+ [-+x] \d+ =", text))  # every equation written out anywhere in training
    del text
    out = Path(a.out)
    res = {}
    for split, seed in ((DEV, 18001), (TEST, 18002)):
        pr = build(P, split, seed, train_users, train_boop, eqs)
        with open(out / f"{split}_probes.jsonl", "w", encoding="utf-8") as f:
            for i, p in enumerate(pr):
                p["id"] = f"v7-{split}-{i:04d}"
                f.write(json.dumps(p, ensure_ascii=False) + "\n")
        res[split] = {"probes": len(pr), "sha256": hashlib.sha256((out / f"{split}_probes.jsonl").read_bytes()).hexdigest()}
    (out / "probes_stats.json").write_text(json.dumps(res, indent=1) + "\n")
    print(res)


if __name__ == "__main__":
    main()
