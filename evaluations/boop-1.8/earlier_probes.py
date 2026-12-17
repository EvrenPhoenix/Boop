"""Collect every development and test probe of Boop-1.6, Boop-1.7 and Boop-1.8 as one JSON list.

Written by Claude Code (MIT). Dataset v7's builder reads this list and drops any training conversation
that contains one of these final messages, so no earlier or current probe can be learnt by heart.

    python evaluations/boop-1.8/earlier_probes.py --out probes-all.json [--v7 DIR_WITH_V7_PROBES]
"""

import argparse
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--v7", default=None)
    a = ap.parse_args()
    rows = []
    p16 = module(ROOT / "evaluations/boop-1.6/probes.py", "probes16")
    for name in dir(p16):
        v = getattr(p16, name)
        if isinstance(v, list) and v and isinstance(v[0], dict) and "user" in v[0]:
            rows += [{"source": f"boop-1.6:{name}", "user": p["user"]} for p in v]
    rows += [{"source": "boop-1.6:v5-dev", "user": p["user"]} for p in json.load(open(ROOT / "datasets/boop-1.6/v5/dev.json"))]
    for gen, path in (("boop-1.7", "evaluations/boop-1.7/handwritten.py"), ("boop-1.8", "evaluations/boop-1.8/handwritten.py")):
        m = module(ROOT / path, gen.replace("-", "").replace(".", ""))
        for split in ("DEV", "TEST"):
            rows += [{"source": f"{gen}:handwritten-{split.lower()}", "user": p["user"]} for p in getattr(m, split)]
    for split in ("dev", "test"):
        for line in open(ROOT / f"datasets/boop-1.7/v6/{split}_probes.jsonl", encoding="utf-8"):
            rows.append({"source": f"boop-1.7:v6-{split}", "user": json.loads(line)["user"]})
        if a.v7:
            for line in open(Path(a.v7) / f"{split}_probes.jsonl", encoding="utf-8"):
                rows.append({"source": f"boop-1.8:v7-{split}", "user": json.loads(line)["user"]})
    Path(a.out).write_text(json.dumps(rows, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    from collections import Counter
    print(len(rows), dict(Counter(r["source"] for r in rows)))


if __name__ == "__main__":
    main()
