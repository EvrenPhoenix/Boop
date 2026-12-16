"""
Compare Boop models on the held-out probes in probes.py, generating exactly as the web app does.

    python evaluations/boop-1.6/evaluate.py --model boop-1 --model boop-1.1 --model boop-1.5 --model boop-1.6 \\
        --out runs/eval/boop-1.6

A model is a registry id, or NAME=PATH for a weights file or training checkpoint (for candidates
during training). Every model gets the same prompts and seeds:

* one greedy reply (temperature 0), generated one sequence at a time with boop.reference.generate,
  the Python twin of the browser engine;
* SAMPLES sampled replies at the website's defaults (temperature 0.7, top-k 15, at most 300 characters),
  with mulberry32 seeds BASE_SEED + 1000 × probe number + sample number. Samples for one probe run
  as a batch. All rows share the prompt and grow one token per step, so the batch applies the same
  window rule as the reference; batched matrix products can differ from single-row ones in the last
  floating-point bits.

Writes results.json (every reply with its verdict and reasons), summary.md and samples.md.
"""

import argparse
import json
import random
import re
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from probes import CATEGORIES, passes, probes as ALL_PROBES  # noqa: E402

from boop.inference import chat_prompt, load_boop  # noqa: E402
from boop.paths import repo_root  # noqa: E402
from boop.reference import Mulberry32, generate, sample  # noqa: E402

ROOT = repo_root()
SAMPLES = 5
BASE_SEED = 16160000
TEMPERATURE, TOP_K, MAX_CHARS = 0.7, 15, 300

# Training text of each lineage, for the 'exact training line' diagnostic.
LINEAGE = {
    "boop-1": ["datasets/boop-1/v2/train.txt"],
    "boop-1.1": ["datasets/boop-1.1/v3/train.txt"],
    "boop-1.5": ["datasets/boop-1.5/v4/boop_dataset.txt", "datasets/boop-1.5/v4/refine.txt"],
    "boop-1.6": ["datasets/boop-1.6/v5/train.txt"],
}
# Every word in any Boop training text counts as a real word for the nonsense diagnostic.
LEXICON_SOURCES = [f for files in LINEAGE.values() for f in files]
PERSONALITY = re.compile(r"\bboop!|\bhehe|\*[a-z][a-z ]+\*|:3|\^_\^|\byay\b|\bwiggle|\bbounce|\bboop-tastic|\bteehee|~", re.I)


@torch.no_grad()
def sample_batch(model, tok, prompt, seeds):
    """Sampled replies for one prompt, one row per seed (same algorithm as reference.generate)."""
    block = model.cfg.block_size
    keep = (block * 3) // 4
    rngs = [Mulberry32(s) for s in seeds]
    ids = tok.encode(prompt)[-block:]
    rows = [list(ids) for _ in seeds]
    out = [[] for _ in seeds]
    remaining = [MAX_CHARS] * len(seeds)
    alive = list(range(len(seeds)))
    newline = tok.stoi["\n"]
    while alive:
        x = torch.tensor([rows[i] for i in alive], dtype=torch.long)
        logits = model(x)[0][:, -1].tolist()
        still = []
        for r, i in enumerate(alive):
            nxt = sample(logits[r], TEMPERATURE, TOP_K, rngs[i])
            if nxt == newline:
                continue
            out[i].append(nxt)
            remaining[i] -= len(tok.chars[nxt])
            rows[i].append(nxt)
            if len(rows[i]) > block:
                rows[i] = rows[i][-keep:]
            if remaining[i] > 0:
                still.append(i)
        # Keep every live row the same length: rows are cut by the window rule together, because
        # they all start from the same prompt and grow one token per step.
        alive = still
    return [tok.decode(o)[:MAX_CHARS] for o in out]


def load(spec):
    if "=" in spec:
        name, path = spec.split("=", 1)
        tokpath = None
        for cand in [Path(path).parent / "tokenizer.json", ROOT / "models/boop-1.5/tokenizer.json"]:
            if cand.exists():
                tokpath = cand
                break
        m, tok = load_boop(weights=path, tokeniser=tokpath)
        return name, m, tok
    m, tok = load_boop(spec)
    return spec, m, tok


def lexicon():
    words = set()
    for f in LEXICON_SOURCES:
        p = ROOT / f
        if p.exists():
            words |= set(re.findall(r"[a-z]+", p.read_text(encoding="utf-8").lower()))
    return words


def training_lines(name):
    lines = set()
    for f in LINEAGE.get(name, []):
        p = ROOT / f
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.startswith("Boop:"):
                    lines.add(line[5:].strip())
    return lines


def nonsense_words(reply, probe, lex):
    context = set(re.findall(r"[a-z]+", " ".join([probe["user"]] + [x for h in probe["history"] for x in h]).lower()))
    return [w for w in re.findall(r"[a-z]+", reply.lower()) if len(w) > 1 and w not in lex and w not in context]


def repeated_sentence(reply):
    parts = [s.strip().lower() for s in re.split(r"(?<=[.!?~])\s+", reply) if len(s.strip()) > 3]
    return len(parts) != len(set(parts))


def bootstrap(diffs, n=10000, seed=7):
    rng = random.Random(seed)
    means = sorted(statistics.fmean(rng.choices(diffs, k=len(diffs))) for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n)]


def evaluate(name, model, tok, probes, samples, lex):
    rows = []
    t0 = time.perf_counter()
    for idx, probe in enumerate(probes):
        prompt = chat_prompt(probe["history"], probe["user"])
        number = ALL_PROBES.index(probe)
        greedy = generate(model, tok, prompt, MAX_CHARS, 0, TOP_K, 1).strip()
        seeds = [BASE_SEED + 1000 * number + j for j in range(1, samples + 1)]
        sampled = [r.strip() for r in sample_batch(model, tok, prompt, seeds)]
        g_ok, g_why = passes(greedy, probe)
        s_res = [passes(r, probe) for r in sampled]
        rows.append(dict(id=probe["id"], category=probe["category"], group=probe["group"], related=probe["related"],
                         greedy=greedy, greedy_pass=g_ok, greedy_reasons=g_why,
                         samples=sampled, sample_pass=[ok for ok, _ in s_res], sample_reasons=[w for _, w in s_res],
                         nonsense=[nonsense_words(r, probe, lex) for r in [greedy] + sampled]))
        if (idx + 1) % 25 == 0:
            print(f"  {name}: {idx + 1}/{len(probes)} probes, {time.perf_counter() - t0:.0f}s", flush=True)
    return rows, time.perf_counter() - t0


def summarise(name, rows, train_lines):
    replies = [r for row in rows for r in [row["greedy"]] + row["samples"]]
    voice_rows = [row for row in rows if row["category"] in ("relevance", "emotion", "open", "creative", "identity")]
    voice = [r for row in voice_rows for r in [row["greedy"]] + row["samples"]]
    words = [w for r in replies for w in re.findall(r"[a-z]+", r.lower())]
    nonsense = [w for row in rows for ws in row["nonsense"] for w in ws]
    by_cat = {}
    for cat in CATEGORIES:
        rs = [row for row in rows if row["category"] == cat]
        if rs:
            by_cat[cat] = dict(probes=len(rs), sampled=statistics.fmean(statistics.fmean(r["sample_pass"]) for r in rs),
                               greedy=statistics.fmean(r["greedy_pass"] for r in rs))
    return dict(
        model=name,
        probes=len(rows),
        sampled=statistics.fmean(statistics.fmean(r["sample_pass"]) for r in rows),
        greedy=statistics.fmean(r["greedy_pass"] for r in rows),
        held_out_only=statistics.fmean(statistics.fmean(r["sample_pass"]) for r in rows if not r["related"]),
        categories=by_cat,
        style=dict(
            replies=len(replies),
            mean_chars=statistics.fmean(len(r) for r in replies),
            repeated_sentence=statistics.fmean(repeated_sentence(r) for r in replies),
            letter_runs=statistics.fmean(any("letter run" in x for x in why)
                                         for row in rows for why in [row["greedy_reasons"]] + row["sample_reasons"]),
            nonsense_word_rate=len(nonsense) / max(1, len(words)),
            replies_with_nonsense=statistics.fmean(bool(ws) for row in rows for ws in row["nonsense"]),
            distinct_replies=len(set(replies)) / len(replies),
            exact_training_line=statistics.fmean(r in train_lines for r in replies) if train_lines else None,
            personality_marker=statistics.fmean(bool(PERSONALITY.search(r)) for r in voice),
            says_boop=statistics.fmean(bool(re.search(r"\bboop!", r, re.I)) for r in voice),
            top_nonsense=Counter(nonsense).most_common(12),
        ),
    )


def pct(x):
    return f"{100 * x:.1f}%"


def write_reports(out, summaries, all_rows, probes):
    names = [s["model"] for s in summaries]
    lines = ["# Boop-1.6 evaluation summary", "",
             f"{len(probes)} held-out probes; one greedy reply and {SAMPLES} sampled replies (temperature {TEMPERATURE}, "
             f"top-k {TOP_K}) per probe and model, with identical seeds. Pass rates are means of per-probe rates.", "",
             "| Category | Probes | " + " | ".join(names) + " |", "|---|---:|" + "---:|" * len(names)]
    for cat in CATEGORIES:
        if cat in summaries[0]["categories"]:
            n = summaries[0]["categories"][cat]["probes"]
            lines.append(f"| {cat} | {n} | " + " | ".join(pct(s["categories"][cat]["sampled"]) for s in summaries) + " |")
    lines.append(f"| **all (sampled)** | {len(probes)} | " + " | ".join(f"**{pct(s['sampled'])}**" for s in summaries) + " |")
    lines.append(f"| all (greedy) | {len(probes)} | " + " | ".join(pct(s["greedy"]) for s in summaries) + " |")
    lines.append(f"| held-out only (sampled) | {sum(not p['related'] for p in probes)} | " + " | ".join(pct(s["held_out_only"]) for s in summaries) + " |")
    if len(summaries) > 1:
        base = names[-1]
        lines += ["", f"## Differences: {base} minus each other model (per-probe sampled pass rate, 95% bootstrap interval)", "",
                  "| Versus | Difference | 95% interval |", "|---|---:|---|"]
        b = {r["id"]: statistics.fmean(r["sample_pass"]) for r in all_rows[base]}
        for other in names[:-1]:
            o = {r["id"]: statistics.fmean(r["sample_pass"]) for r in all_rows[other]}
            d = [b[k] - o[k] for k in b]
            lo, hi = bootstrap(d)
            lines.append(f"| {other} | {100 * statistics.fmean(d):+.1f} pts | {100 * lo:+.1f} to {100 * hi:+.1f} |")
    lines += ["", "## Style diagnostics (all replies)", "", "| Diagnostic | " + " | ".join(names) + " |", "|---|" + "---:|" * len(names)]
    for key, label in [("mean_chars", "Mean reply length (characters)"), ("repeated_sentence", "Replies repeating a sentence"),
                       ("letter_runs", "Replies with a garbage letter run"), ("replies_with_nonsense", "Replies with a word found in no Boop training text"),
                       ("nonsense_word_rate", "Such words, share of all words"), ("distinct_replies", "Distinct replies"),
                       ("exact_training_line", "Exact line from own training data"), ("personality_marker", "Playful marker (conversational probes)"),
                       ("says_boop", "Says 'Boop!' (conversational probes)")]:
        vals = []
        for s in summaries:
            v = s["style"][key]
            vals.append("n/a" if v is None else (f"{v:.0f}" if key == "mean_chars" else pct(v)))
        lines.append(f"| {label} | " + " | ".join(vals) + " |")
    lines += ["", "Groups (sampled pass rate):", "", "| Group | " + " | ".join(names) + " |", "|---|" + "---:|" * len(names)]
    groups = defaultdict(lambda: defaultdict(list))
    for n in names:
        for r in all_rows[n]:
            groups[(r["category"], r["group"])][n].append(statistics.fmean(r["sample_pass"]))
    for (cat, g), per in groups.items():
        lines.append(f"| {cat} / {g} | " + " | ".join(pct(statistics.fmean(per[n])) for n in names) + " |")
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    s = ["# Every reply", "", "✓ passes, ✗ fails (with the first reason). G is the greedy reply, 1–5 are samples.", ""]
    for i, p in enumerate(probes):
        hist = " / ".join(f"User: {u} · Boop: {b}" for u, b in p["history"])
        s += [f"## {p['id']} ({p['category']}, {p['group']}{', related to training' if p['related'] else ''})", ""]
        if hist:
            s.append(f"History: {hist}  ")
        s += [f"**User:** {p['user']}", ""]
        for n in names:
            r = all_rows[n][i]
            s.append(f"- **{n}**")
            for label, text, ok, why in [("G", r["greedy"], r["greedy_pass"], r["greedy_reasons"])] + \
                    [(str(j + 1), t, o, w) for j, (t, o, w) in enumerate(zip(r["samples"], r["sample_pass"], r["sample_reasons"]))]:
                s.append(f"  - {label} {'✓' if ok else '✗'} {text!r}" + ("" if ok else f" — {why[0]}"))
        s.append("")
    (out / "samples.md").write_text("\n".join(s) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", action="append", required=True, help="registry id, or NAME=PATH")
    ap.add_argument("--out", default="runs/eval/boop-1.6")
    ap.add_argument("--samples", type=int, default=SAMPLES)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--only", help="comma-separated categories")
    args = ap.parse_args()
    torch.set_num_threads(args.threads)
    probes = [p for p in ALL_PROBES if not args.only or p["category"] in args.only.split(",")]
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    lex = lexicon()
    summaries, all_rows, timings = [], {}, {}
    for spec in args.model:
        name, model, tok = load(spec)
        print(f"{name}: {sum(p.numel() for p in model.parameters()):,} parameters", flush=True)
        rows, seconds = evaluate(name, model, tok, probes, args.samples, lex)
        all_rows[name] = rows
        timings[name] = seconds
        summary = summarise(name, rows, training_lines(name.split("@")[0]))
        summary["seconds"] = seconds
        summaries.append(summary)
        print(f"{name}: sampled {pct(summary['sampled'])}, greedy {pct(summary['greedy'])} in {seconds:.0f}s", flush=True)
    (out / "results.json").write_text(json.dumps(dict(samples=args.samples, base_seed=BASE_SEED, temperature=TEMPERATURE, top_k=TOP_K,
                                                      max_chars=MAX_CHARS, summaries=summaries, rows=all_rows), indent=1) + "\n")
    write_reports(out, summaries, all_rows, probes)
    print((out / "summary.md").read_text())


if __name__ == "__main__":
    main()
