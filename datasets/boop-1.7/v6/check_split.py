"""Leakage audit for dataset v6: test and dev probes against the training text.

Checks, for every probe's final user message:
* exact match with any training user line, after lower-casing and removing punctuation and spaces;
* near-duplicates: word 3-gram Jaccard similarity of 0.8 or more with any training user line;
* test names, codes and number answers that appear anywhere in a training Boop line
  (a test probe must not be answerable from memorised training text).
Common short lines that every split shares by design ("What's my name?") are reported separately:
they test memory of the conversation, not the wording.

    python datasets/boop-1.7/v6/check_split.py --data OUT
"""

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

SHARED_BY_DESIGN = {"whatsmyname", "doyourememberwhatimfeeling"}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def grams(s):
    w = re.findall(r"[a-z0-9']+", s.lower())
    return {" ".join(w[i:i + 3]) for i in range(max(1, len(w) - 2))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    a = ap.parse_args()
    d = Path(a.data)
    users, boop_text = set(), []
    for line in open(d / "train.txt", encoding="utf-8"):
        if line.startswith("User: "):
            users.add(line[6:].strip())
        elif line.startswith("Boop: "):
            boop_text.append(line[6:])
    norm_users = {norm(u) for u in users}
    index = defaultdict(list)
    for u in users:
        for g in grams(u):
            index[g].append(u)
    boop_blob = "\n".join(boop_text)
    report = {}
    for split in ("dev", "test"):
        probes = [json.loads(x) for x in open(d / f"{split}_probes.jsonl", encoding="utf-8")]
        exact, near, answers, shared = [], [], [], []
        for p in probes:
            u = p["user"]
            if norm(u) in norm_users:
                (shared if norm(u) in SHARED_BY_DESIGN or len(norm(u)) < 16 else exact).append(u)
            g = grams(u)
            cands = {c for x in g for c in index.get(x, [])[:200]}
            best = max((len(g & grams(c)) / len(g | grams(c)) for c in cands), default=0)
            if best >= 0.8 and norm(u) not in norm_users:
                near.append((u, round(best, 2)))
            for ans in p["all"]:
                if len(ans) >= 4 and p["category"] in ("name-intro", "name-recall", "name-correction", "code-recall", "copy", "pet-recall") \
                        and re.search(rf"\b{re.escape(ans)}\b", boop_blob):
                    answers.append((p["category"], ans))
        report[split] = {"probes": len(probes), "exact_user_line_in_train": exact, "short_shared_lines": len(shared),
                         "near_duplicates": near, "answers_seen_in_train_replies": answers}
    print(json.dumps(report, indent=1))
    (d / "split_check.json").write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main()
