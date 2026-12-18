"""One table per development report set (round two): official score, strict diagnostic score, category
groups, hallucination on unknowable questions, loops and naturalness, for every candidate and decoding
and for the Boop-1.7 baseline. DEV and DEV2 only.

    python evaluations/boop-2/phase_summary.py results/round2/phaseB/evals/dev2_*.json
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import diagnostic as D  # noqa: E402
import score  # noqa: E402

GROUPS = {
    "fact": [("dev", "knowledge"), ("dev2", "fact")],
    "maths": [("dev", "maths"), ("dev2", "maths")],
    "recall": [("dev2", "recall5"), ("dev2", "correction"), ("dev", "correction"), ("dev", "copy-name"),
               ("dev", "copy-code"), ("dev", "relationship"), ("dev", "negation")],
    "emotion": [("dev", "emotion"), ("dev2", "emotion")],
    "identity": [("dev", "identity"), ("dev2", "identity")],
}


def group(c, cats_key="categories_sampled", strict=None):
    out = {}
    for g, parts in GROUPS.items():
        vals = []
        for s, cat in parts:
            src = (strict[s]["strict_categories"] if strict else c[s][cats_key])
            if cat in src:
                vals.append(src[cat])
        out[g] = round(sum(vals) / len(vals), 3) if vals else None
    return out


def rows_for(path):
    rep = json.loads(Path(path).read_text())
    spec = D.probe_specs()
    entries = [(c["file"].split("/runs/")[-1] if "/runs/" in c["file"] else c["file"], c["decoding"]["name"], c)
               for c in rep.get("candidates", [])]
    if rep.get("baseline_boop17"):
        entries.append(("boop-1.7", "own", rep["baseline_boop17"]))
    out = []
    for name, dec, c in entries:
        strict = {"dev": D.diagnose(c["rows_dev"], spec), "dev2": D.diagnose(c["rows_dev2"], spec)}
        allrep = [x for k in ("rows_dev", "rows_dev2") for r in c[k] for x in r["sampled_replies"]]
        ref = [c[s].get("reference_nll_mean") for s in ("dev", "dev2")]
        own = [c[s].get("reply_nll_mean") for s in ("dev", "dev2")]
        hal = [strict[s]["hallucination_rate_unknowable"] for s in ("dev", "dev2")]
        out.append({
            "system": name, "decoding": dec, "official": c["dev_score"],
            "dev": c["dev"]["macro_sampled"], "dev2": c["dev2"]["macro_sampled"],
            "strict": round((strict["dev"]["strict_macro_sampled"] + strict["dev2"]["strict_macro_sampled"]) / 2, 4),
            "official_groups": group(c), "strict_groups": group(c, strict=strict),
            "hallucination": round(sum(h for h in hal if h is not None) / max(1, sum(h is not None for h in hal)), 3),
            "loops": round(score.self_repetition_rate(allrep), 3),
            "reference_nll": round(sum(ref) / 2, 3) if None not in ref else None,
            "self_nll": round(sum(own) / 2, 3) if None not in own else None,
            "mean_words": round((c["dev"]["mean_reply_words"] + c["dev2"]["mean_reply_words"]) / 2, 1),
            "sft_dev_loss": (c.get("likelihood") or {}).get("sft.dev", {}).get("loss"),
        })
    return rep, out


def main(paths):
    allrows = []
    for p in paths:
        _, rows = rows_for(p)
        allrows += rows
    hdr = ["system", "decoding", "official", "dev", "dev2", "strict", "hallucination", "loops", "reference_nll", "self_nll",
           "mean_words"]
    print(" | ".join(hdr + ["fact", "maths", "recall", "emotion", "identity", "strict fact/recall/emotion"]))
    for r in allrows:
        g, sg = r["official_groups"], r["strict_groups"]
        print(" | ".join(str(r[k]) for k in hdr) + " | " + " | ".join(str(g[k]) for k in GROUPS) +
              f" | {sg['fact']}/{sg['recall']}/{sg['emotion']}")
    return allrows


if __name__ == "__main__":
    main(sys.argv[1:])
