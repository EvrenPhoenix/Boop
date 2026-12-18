"""Blind side-by-side rating sheets for the owner (complementary measure A, round two).

make: builds a sheet from saved DEV/DEV2 replies of two systems. For each probe the first seeded sample
of each system is shown as 'Reply 1' and 'Reply 2' in a random order; which system is which is written
only to a key file kept outside the repository.

    python evaluations/boop-2/human_sheet.py make --report R.json --a FILE:DECODING --b boop-1.7 \\
        --set dev2 --sheet sheet.md --answers answers.csv --key ~/boop2-private/key.json [--seed N]

score: reads the filled answers (item, choice 1/2/=, both_bad y/n) and the key, and reports wins,
ties and a two-sided sign test.

    python evaluations/boop-2/human_sheet.py score --answers answers.csv --key key.json

Nothing here generates text: every reply shown was produced by the models during evaluation.
"""

import argparse
import csv
import json
import math
import random
import sys
from pathlib import Path


def pick(rep, spec):
    if spec == "boop-1.7":
        return rep["baseline_boop17"]
    f, dec = spec.rsplit(":", 1)
    hits = [c for c in rep["candidates"] if c["file"].endswith(f) and c["decoding"]["name"] == dec]
    if len(hits) != 1:
        sys.exit(f"{spec}: {len(hits)} matches")
    return hits[0]


def make(a):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from diagnostic import probe_specs
    spec = probe_specs()
    rep = json.loads(Path(a.report).read_text())
    A, B = pick(rep, a.a), pick(rep, a.b)
    key_rows = f"rows_{a.set}"
    rng = random.Random(a.seed)
    lines = [f"# Blind comparison ({a.set.upper()}, {len(A[key_rows])} items)", "",
             "For each item, read the conversation and choose the better reply for a friendly assistant called Boop: "
             "correct, relevant, natural, kind where it matters, remembering what was said, and not making things up. "
             "Write 1, 2 or = in answers.csv, and y in both_bad when neither reply is acceptable.", ""]
    key, rows = {}, []
    for i, (ra, rb) in enumerate(zip(A[key_rows], B[key_rows]), 1):
        assert ra["id"] == rb["id"]
        p = spec[ra["id"]]
        swap = rng.random() < 0.5
        r1, r2 = (rb, ra) if swap else (ra, rb)
        key[str(i)] = {"probe": ra["id"], "1": a.b if swap else a.a, "2": a.a if swap else a.b}
        lines += [f"## Item {i}", ""]
        for u, b in p.get("history", []):
            lines += [f"> **Person:** {u}", ">", f"> **Boop:** {b}", ">"]
        lines += [f"> **Person:** {p['user']}", "", f"**Reply 1:** {r1['sampled_replies'][0] or '(empty)'}", "",
                  f"**Reply 2:** {r2['sampled_replies'][0] or '(empty)'}", ""]
        rows.append([i, "", ""])
    Path(a.sheet).write_text("\n".join(lines) + "\n", encoding="utf-8")
    with open(a.answers, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "choice", "both_bad"])
        w.writerows(rows)
    Path(a.key).write_text(json.dumps({"a": a.a, "b": a.b, "report": a.report, "set": a.set, "seed": a.seed, "items": key}, indent=1))
    print("sheet", a.sheet, "answers", a.answers, "key", a.key)


def sign_test_p(wins, losses):
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def score(a):
    key = json.loads(Path(a.key).read_text())
    res = {key["a"]: 0, key["b"]: 0, "=": 0, "both_bad": 0, "unanswered": 0}
    for r in csv.DictReader(open(a.answers)):
        k = key["items"][str(int(r["item"]))]
        c = (r.get("choice") or "").strip()
        if c in ("1", "2"):
            res[k[c]] += 1
        elif c == "=":
            res["="] += 1
        else:
            res["unanswered"] += 1
        res["both_bad"] += (r.get("both_bad") or "").strip().lower().startswith("y")
    res["sign_test_p"] = round(sign_test_p(res[key["a"]], res[key["b"]]), 4)
    print(json.dumps(res, indent=1))
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("--report", required=True)
    m.add_argument("--a", required=True)
    m.add_argument("--b", required=True)
    m.add_argument("--set", choices=["dev", "dev2"], default="dev2")
    m.add_argument("--sheet", required=True)
    m.add_argument("--answers", required=True)
    m.add_argument("--key", required=True)
    m.add_argument("--seed", type=int, default=20261218)
    s = sub.add_parser("score")
    s.add_argument("--answers", required=True)
    s.add_argument("--key", required=True)
    a = ap.parse_args(argv)
    return make(a) if a.cmd == "make" else score(a)


if __name__ == "__main__":
    main()
