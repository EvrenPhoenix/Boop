"""Complementary, diagnostic-only scoring for Boop 2 development reports (owner-approved, round two).

The frozen rules in score.py and RULES.md are unchanged and remain the only basis for promotion.
This module re-reads saved DEV/DEV2 replies and reports what the keyword rules over-credit:

- strict pass: as score.passes, except that an 'any' list is satisfied only by a cue that the user did
  not already say (in this message or the history) and that is not one of a few weak cues ('sorry',
  'understand', '?', 'what', 'which', 'who', 'invented', 'future', 'tell me'), and the 'chat' category
  (passed by any three words) is left out of the strict macro score;
- hallucination rate: share of sampled replies to unknowable or made-up questions ('unknown' and
  'uncertain' categories) that give no strict hedge;
- loops: share of replies repeating a 4-word sequence (score.self_repetition_rate).

    python evaluations/boop-2/diagnostic.py results/round2/<...>/dev2_<name>.json [...]
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score  # noqa: E402

WEAK = {"sorry", "understand", "?", "what", "which", "who", "invented", "future", "tell me"}
UNKNOWABLE = {"unknown", "uncertain"}


def probe_specs():
    import probes as P
    import probes_v2 as P2
    spec = {f"b2-dev-{i:03d}": p for i, p in enumerate(P.DEV)}
    spec.update({f"b2-dev2-{i:03d}": p for i, p in enumerate(P2.DEV2)})
    return spec


def _context(p):
    return " ".join([p["user"]] + [u + " " + b for u, b in p.get("history", [])]).lower()


def strict_passes(reply, p):
    ok, why = score.passes(reply, p)
    if not ok or not p.get("any"):
        return ok
    low, ctx = reply.lower(), _context(p)
    hits = [s for s in p["any"] if score._has(low, s)]
    return any(s.lower() not in WEAK and not score._has(ctx, s) for s in hits)


def diagnose(rows, spec):
    by = defaultdict(list)
    unk_total = unk_bad = 0
    for r in rows:
        p = spec[r["id"]]
        s = [strict_passes(x, p) for x in r["sampled_replies"]]
        if r["category"] != "chat":
            by[r["category"]].append(sum(s) / len(s))
        if r["category"] in UNKNOWABLE:
            unk_total += len(s)
            unk_bad += len(s) - sum(s)
    cats = {k: round(sum(v) / len(v), 3) for k, v in sorted(by.items())}
    allrep = [x for r in rows for x in r["sampled_replies"]]
    return {"strict_macro_sampled": round(sum(cats.values()) / max(1, len(cats)), 4), "strict_categories": cats,
            "hallucination_rate_unknowable": round(unk_bad / unk_total, 3) if unk_total else None,
            "loops": round(score.self_repetition_rate(allrep), 3)}


def report(path, spec):
    rep = json.loads(Path(path).read_text())
    out = []
    entries = [(c["file"], c["decoding"]["name"], c) for c in rep.get("candidates", [])]
    if rep.get("baseline_boop17"):
        entries.append(("boop-1.7", "own format", rep["baseline_boop17"]))
    for f, dec, c in entries:
        d1, d2 = diagnose(c["rows_dev"], spec), diagnose(c["rows_dev2"], spec)
        out.append({"file": f, "decoding": dec, "official_dev_score": c["dev_score"],
                    "strict_dev_score": round((d1["strict_macro_sampled"] + d2["strict_macro_sampled"]) / 2, 4),
                    "dev": d1, "dev2": d2,
                    "reference_nll": [c["dev"].get("reference_nll_mean"), c["dev2"].get("reference_nll_mean")],
                    "self_nll": [c["dev"].get("reply_nll_mean"), c["dev2"].get("reply_nll_mean")]})
    return out


def main(argv):
    spec = probe_specs()
    for path in argv:
        for r in report(path, spec):
            print(json.dumps({k: r[k] for k in ("file", "decoding", "official_dev_score", "strict_dev_score", "reference_nll")}
                             | {"halluc": [r["dev"]["hallucination_rate_unknowable"], r["dev2"]["hallucination_rate_unknowable"]],
                                "loops": [r["dev"]["loops"], r["dev2"]["loops"]]}))


if __name__ == "__main__":
    main(sys.argv[1:])
