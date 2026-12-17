"""Check Boop-1.8's probes against every text Boop-1.8 is trained on. Written by Claude Code (MIT).

For each development and test probe (hand-written and generated) this reports:

- exact: the final message, ignoring case, spaces and punctuation, is a training user line;
- equation: for a sum, an equation with the probe's two numbers and its answer ("a op b = c", either
  order) is written out in training text;
- near: the final message shares a run of 6 or more words with a training user line;
- answer: a name, code or string the reply must contain occurs in a training reply.

`exact` and `equation` must be zero for the test probes. `near` and `answer` are reported, not
enforced: common names and short wordings occur in training by chance.

    python datasets/boop-1.8/v7/check_leakage.py --train FILE... --v7 V7_DIR --out split_check.json
"""

import argparse
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def norm(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


def words(t):
    return re.findall(r"[a-z0-9']+", t.lower())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", nargs="+", required=True)
    ap.add_argument("--v7", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=6)
    a = ap.parse_args()
    spec = importlib.util.spec_from_file_location("hw18", ROOT / "evaluations/boop-1.8/handwritten.py")
    hw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hw)
    probes = []
    for split in ("dev", "test"):
        probes += [dict(p, set=split, source="handwritten") for p in getattr(hw, split.upper())]
        probes += [dict(json.loads(x), set=split, source="generated") for x in open(Path(a.v7) / f"{split}_probes.jsonl", encoding="utf-8")]

    users, grams = set(), set()
    boop_text = []
    eqs = set()
    for f in a.train:
        for ln in open(f, encoding="utf-8"):
            if ln.startswith("User: "):
                u = ln[6:].rstrip("\n")
                users.add(norm(u))
                w = words(u)
                for i in range(len(w) - a.n + 1):
                    grams.add(" ".join(w[i:i + a.n]))
            elif ln.startswith("Boop: "):
                boop_text.append(ln)
            eqs.update(re.findall(r"\b\d+ [-+x] \d+ = \d+\b", ln))
    boop_text = "".join(boop_text)

    report = {"sets": {}, "flagged": []}
    for p in probes:
        key = f"{p['set']}/{p['source']}"
        r = report["sets"].setdefault(key, Counter(probes=0))
        r["probes"] += 1
        flags = []
        if norm(p["user"]) in users:
            flags.append("exact")
        if p["category"].startswith("arith"):
            nums = re.findall(r"\d+", p["user"])
            if len(nums) >= 2 and p["all"]:
                x, y, c = nums[0], nums[1], p["all"][0]
                ops = {"arith-+": "+", "arith--": "-", "arith-x": "x"}.get(p["category"], "+-x")  # word problems: any operation
                if any(f"{x} {op} {y} = {c}" in eqs or f"{y} {op} {x} = {c}" in eqs for op in ops):
                    flags.append("equation")
        w = words(p["user"])
        if any(" ".join(w[i:i + a.n]) in grams for i in range(len(w) - a.n + 1)):
            flags.append("near")
        if p["category"].split("-")[0] in ("name", "pet", "code", "copy", "long", "relationship", "multi") and any(
                len(x) > 2 and not x.isdigit() and x in boop_text and re.search(rf"(?<![A-Za-z0-9]){re.escape(x)}(?![A-Za-z0-9])", boop_text) for x in p["all"]):
            flags.append("answer")
        for f in flags:
            r[f] += 1
        if flags:
            report["flagged"].append({"set": key, "category": p["category"], "user": p["user"], "flags": flags})
    report["sets"] = {k: dict(v) for k, v in report["sets"].items()}
    report["train_files"] = [Path(f).name for f in a.train]
    Path(a.out).write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report["sets"], indent=1))
    bad = [f for f in report["flagged"] if f["set"].startswith("test") and ({"exact", "equation"} & set(f["flags"]))]
    for f in bad:
        print("TEST LEAK:", f)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
