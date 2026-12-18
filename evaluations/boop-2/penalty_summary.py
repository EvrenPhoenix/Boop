"""Summarise the round-two repetition-penalty study (DEV and DEV2 only) from eval2 dev2 reports."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402

rows = []
for f in sys.argv[1:]:
    rep = json.loads(Path(f).read_text())
    cands = rep["candidates"]
    base = {c["file"]: c for c in cands if c["decoding"]["name"] == "baseline"}
    for c in cands:
        b = base[c["file"]]
        d1, d2 = c["dev"], c["dev2"]
        cats = {**{"dev:" + k: v for k, v in d1["categories_sampled"].items()},
                **{"dev2:" + k: v for k, v in d2["categories_sampled"].items()}}
        both_a = b["rows_dev"] + b["rows_dev2"]
        both_b = c["rows_dev"] + c["rows_dev2"]
        lo1, hi1 = score.paired_bootstrap(b["rows_dev"], c["rows_dev"], n=2000) if c is not b else (0, 0)
        lo2, hi2 = score.paired_bootstrap(b["rows_dev2"], c["rows_dev2"], n=2000) if c is not b else (0, 0)
        allrep = [r for row in both_b for r in row["sampled_replies"]]
        rows.append({
            "cand": Path(f).stem.replace("dev2_", ""), "dec": c["decoding"]["name"], "score": c["dev_score"],
            "dev": d1["macro_sampled"], "dev2": d2["macro_sampled"],
            "ci_dev": f"[{lo1:+.3f},{hi1:+.3f}]", "ci_dev2": f"[{lo2:+.3f},{hi2:+.3f}]",
            "loops": round(score.self_repetition_rate(allrep), 3),
            "distinct2": round((d1["distinct_2"] + d2["distinct_2"]) / 2, 3),
            "nll": round((d1.get("reply_nll_mean", 0) + d2.get("reply_nll_mean", 0)) / 2, 3),
            "words": round((d1["mean_reply_words"] + d2["mean_reply_words"]) / 2, 1),
            "empty": max(d1["empty_reply_rate"], d2["empty_reply_rate"]),
            "fact": round((cats.get("dev:knowledge", 0) + cats.get("dev2:fact", 0)) / 2, 3),
            "maths": round((cats.get("dev:maths", 0) + cats.get("dev2:maths", 0)) / 2, 3),
            "recall": round((cats.get("dev2:recall5", 0) + cats.get("dev2:correction", 0) + cats.get("dev:correction", 0)
                             + cats.get("dev:copy-name", 0) + cats.get("dev:copy-code", 0)) / 5, 3),
            "emotion": round((cats.get("dev:emotion", 0) + cats.get("dev2:emotion", 0)) / 2, 3),
            "identity": round((cats.get("dev:identity", 0) + cats.get("dev2:identity", 0)) / 2, 3),
        })
keys = ["cand", "dec", "score", "dev", "dev2", "ci_dev", "ci_dev2", "loops", "distinct2", "nll", "words", "empty",
        "fact", "maths", "recall", "emotion", "identity"]
print(" | ".join(keys))
for r in rows:
    print(" | ".join(str(r[k]) for k in keys))

