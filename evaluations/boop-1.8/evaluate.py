"""Compare Boop generations on Boop-1.8's probes, generating exactly as the web app does.

    python evaluations/boop-1.8/evaluate.py --set test --model boop-1 --model boop-1.1 --model boop-1.5 \\
        --model boop-1.6 --model boop-1.7 --model boop-1.8 --probes-dir DATA --out runs/eval/boop-1.8-test

This is Boop-1.7's evaluator (evaluations/boop-1.7/evaluate.py) with Boop-1.8's probes and two
additions: the families of the new probe kinds, and a "core" score that leaves out the long-memory
probes. Those need more than 512 tokens of context, which only Boop-1.8 has, so the core score is
the one used to decide whether Boop-1.8 becomes the default.

A model is a registry id, or NAME=PATH for a weights file, global version or checkpoint (the
tokeniser defaults to models/boop-1.7/tokenizer.json for paths, which Boop-1.8 shares). Every model gets identical prompts
and seeds:

* one greedy reply (temperature 0) from boop.reference.generate, the Python twin of the browser engine;
* SAMPLES sampled replies at the website's defaults (temperature 0.7, top-k 15, at most 300
  characters) with mulberry32 seeds BASE_SEED + 1000 x probe number + sample number.

Probe sets: the hand-written probes (handwritten.py) plus the generated probes built from the same
split by datasets/boop-1.8/v7/probes_v7.py (DATA/<set>_probes.jsonl). Scoring is strict and
case-insensitive: every `all` string must appear, at least one `any` string if any are given, and no
`none` string; an empty reply or a run of six or more identical letters fails.

Also measures bits per byte on shared held-out text (--bpb), so models with different tokenisers
can be compared on the same bytes.
"""

import argparse
import json
import math
import re
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import handwritten  # noqa: E402

from boop.inference import chat_prompt, load_boop  # noqa: E402
from boop.paths import repo_root  # noqa: E402
from boop.reference import Mulberry32, generate, sample  # noqa: E402

ROOT = repo_root()
SAMPLES = 3
BASE_SEED = 17170000
TEMPERATURE, TOP_K, MAX_CHARS = 0.7, 15, 300
PERSONALITY = re.compile(r"\bboop!|\bhehe|\*[a-z][a-z ]+\*|\byay\b|\bboop boop\b|\bboop-tastic|\baww", re.I)


def passes(reply, probe):
    why = []
    low = reply.lower()
    if not reply.strip():
        why.append("empty reply")
    if re.search(r"([A-Za-z])\1{5,}", reply):
        why.append("letter run")
    for s in probe["all"]:
        if s.lower() not in low:
            why.append(f"missing '{s}'")
    if probe["any"] and not any(s.lower() in low for s in probe["any"]):
        why.append("none of the expected words")
    for s in probe["none"]:
        if s.lower() in low:
            why.append(f"contains '{s}'")
    return not why, why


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
        logits = model(x)[0][:, -1].float().tolist()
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
        alive = still
    return [tok.decode(o)[:MAX_CHARS] for o in out]


def load(spec):
    if "=" in spec:
        name, path = spec.split("=", 1)
        m, tok = load_boop(weights=path, tokeniser=ROOT / "models/boop-1.7/tokenizer.json")
        return name, m, tok
    m, tok = load_boop(spec)
    return spec, m, tok


def probe_set(which, probes_dir):
    probes = [dict(p, source="handwritten") for p in (handwritten.TEST if which == "test" else handwritten.DEV)]
    if probes_dir:
        f = Path(probes_dir) / f"{which}_probes.jsonl"
        if f.exists():
            probes += [dict(json.loads(line), source="generated") for line in open(f, encoding="utf-8")]
    for i, p in enumerate(probes):
        p["number"] = i
        p["id"] = p.get("id") or f"{which}-hw-{i:03d}"
    return probes


def repeated_sentence(reply):
    parts = [s.strip().lower() for s in re.split(r"(?<=[.!?])\s+", reply) if len(s.strip()) > 3]
    return len(parts) != len(set(parts))


def evaluate(name, model, tok, probes, samples):
    rows = []
    t0 = time.perf_counter()
    for idx, probe in enumerate(probes):
        prompt = chat_prompt([tuple(h) for h in probe["history"]], probe["user"])
        greedy = generate(model, tok, prompt, MAX_CHARS, 0, TOP_K, 1).strip()
        seeds = [BASE_SEED + 1000 * probe["number"] + j for j in range(1, samples + 1)]
        sampled = [r.strip() for r in sample_batch(model, tok, prompt, seeds)] if samples else []
        g_ok, g_why = passes(greedy, probe)
        s_res = [passes(r, probe) for r in sampled]
        rows.append(dict(id=probe["id"], category=probe["category"], source=probe["source"], user=probe["user"],
                         history=probe["history"], greedy=greedy, greedy_pass=g_ok, greedy_reasons=g_why,
                         samples=sampled, sample_pass=[ok for ok, _ in s_res], sample_reasons=[w for _, w in s_res]))
        if (idx + 1) % 25 == 0:
            print(f"  {name}: {idx + 1}/{len(probes)} probes, {time.perf_counter() - t0:.0f}s", flush=True)
    return rows, time.perf_counter() - t0


def family(cat):
    """Group fine categories into the families reported in the summary."""
    for pre, fam in (("long", "long memory"), ("fav", "context memory"), ("multi", "context memory"), ("social", "social"),
                     ("name", "names"), ("user-vs-boop", "names"), ("spell-name", "names"), ("feeling-not-name", "feelings vs names"),
                     ("emotion", "emotion"), ("criticism", "social"), ("compliment", "social"), ("apology", "social"),
                     ("affection", "social"), ("teasing", "social"), ("goodbye", "social"), ("sarcasm", "emotion"),
                     ("preference", "context memory"), ("contradiction", "context memory"), ("pet", "context memory"),
                     ("relationship", "context memory"), ("pronoun", "context memory"), ("place", "context memory"),
                     ("code", "context memory"), ("age", "context memory"), ("job", "context memory"),
                     ("insufficient", "uncertainty and clarification"), ("clarify", "uncertainty and clarification"),
                     ("uncertainty", "uncertainty and clarification"), ("follow-up", "context memory"),
                     ("arith", "arithmetic"), ("comparison", "reasoning"), ("logic", "reasoning"), ("inconsistency", "reasoning"),
                     ("copy", "copying"), ("spell", "copying"), ("knowledge", "knowledge"), ("fact", "knowledge"),
                     ("identity", "identity"), ("joke", "creativity"), ("song", "creativity"), ("story", "creativity"),
                     ("poem", "creativity")):
        if cat.startswith(pre):
            return fam
    return "other"


def summarise(name, rows, seconds):
    replies = [r for row in rows for r in [row["greedy"]] + row["samples"]]
    fams = defaultdict(list)
    for row in rows:
        fams[family(row["category"])].append(row)
    mean = lambda xs: statistics.fmean(xs) if xs else float("nan")  # noqa: E731
    sp = lambda r: mean(r["sample_pass"]) if r["sample_pass"] else float(r["greedy_pass"])  # noqa: E731
    core = [r for r in rows if family(r["category"]) != "long memory"]
    return dict(
        model=name, probes=len(rows), seconds=round(seconds),
        core_probes=len(core), core_greedy=mean([r["greedy_pass"] for r in core]), core_sampled=mean([sp(r) for r in core]),
        greedy=mean([r["greedy_pass"] for r in rows]), sampled=mean([sp(r) for r in rows]),
        handwritten_greedy=mean([r["greedy_pass"] for r in rows if r["source"] == "handwritten"]),
        handwritten_sampled=mean([sp(r) for r in rows if r["source"] == "handwritten"]),
        generated_greedy=mean([r["greedy_pass"] for r in rows if r["source"] == "generated"]),
        families={f: dict(probes=len(rs), greedy=mean([r["greedy_pass"] for r in rs]), sampled=mean([sp(r) for r in rs]))
                  for f, rs in sorted(fams.items())},
        style=dict(replies=len(replies), mean_chars=mean([len(r) for r in replies]),
                   repeated_sentence=mean([repeated_sentence(r) for r in replies]),
                   distinct_replies=len(set(replies)) / max(1, len(replies)),
                   personality_marker=mean([bool(PERSONALITY.search(r)) for r in replies]),
                   greeting_after_bad_news=mean([bool(re.match(r"\s*(hello|hi|hiya|hey)\b", r, re.I))
                                                 for row in rows if row["category"].startswith(("emotion-sad", "emotion-angry", "emotion-bad",
                                                                                                 "emotion-worried", "emotion-lonely", "feeling-not-name"))
                                                 for r in [row["greedy"]] + row["samples"]])))


@torch.no_grad()
@torch.no_grad()
def bits_per_byte(model, tok, text):
    """Negative log-likelihood of `text` in bits per byte of the original UTF-8 text.

    Every model reads the same text, so the byte count (the denominator) is identical whatever the
    tokeniser. Windows of the model's block size overlap by half, and each token is scored once,
    with at least half a window of context (except in the first window). The first token has no
    prediction and is not scored.
    """
    ids = tok.encode(text)
    T = model.cfg.block_size
    nll, done, start = 0.0, 1, 0  # targets ids[1:done] already scored
    while done < len(ids):
        end = min(start + T + 1, len(ids))
        chunk = ids[start:end]
        logits, _ = model(torch.tensor([chunk[:-1]]))
        per = torch.nn.functional.cross_entropy(logits[0].float(), torch.tensor(chunk[1:]), reduction="none")
        nll += per[done - (start + 1):].sum().item()
        done = end
        start += T // 2
    return nll / math.log(2) / len(text.encode("utf-8"))


def pct(x):
    return "n/a" if x != x else f"{100 * x:.1f}%"


def write_reports(out, summaries, rows_by_model, bpb):
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps({"summaries": summaries, "bits_per_byte": bpb, "rows": rows_by_model}, indent=1) + "\n")
    names = [s["model"] for s in summaries]
    lines = ["# Boop comparison", "", f"Strict scoring; greedy and {SAMPLES} sampled replies per probe at temperature {TEMPERATURE}, top-k {TOP_K}.", "",
             "| | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for key, label in (("core_sampled", "Core (all but long memory), sampled"), ("core_greedy", "Core, greedy"),
                       ("sampled", "All probes, sampled"), ("greedy", "All probes, greedy"),
                       ("handwritten_sampled", "Hand-written, sampled"), ("handwritten_greedy", "Hand-written, greedy"),
                       ("generated_greedy", "Generated, greedy")):
        lines.append(f"| {label} | " + " | ".join(pct(s[key]) for s in summaries) + " |")
    fams = sorted({f for s in summaries for f in s["families"]})
    lines += ["", "## By family (sampled pass rate; greedy in brackets)", "", "| Family | probes | " + " | ".join(names) + " |",
              "|---|---|" + "---|" * len(names)]
    for f in fams:
        n = next(s["families"][f]["probes"] for s in summaries if f in s["families"])
        lines.append(f"| {f} | {n} | " + " | ".join(
            f"{pct(s['families'][f]['sampled'])} ({pct(s['families'][f]['greedy'])})" if f in s["families"] else "" for s in summaries) + " |")
    lines += ["", "## Style", "", "| | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for k in ("mean_chars", "repeated_sentence", "distinct_replies", "personality_marker", "greeting_after_bad_news"):
        lines.append(f"| {k} | " + " | ".join(f"{s['style'][k]:.2f}" if k == "mean_chars" else pct(s["style"][k]) for s in summaries) + " |")
    if bpb:
        lines += ["", "## Bits per byte on shared held-out text (lower is better)", "", "| Text | " + " | ".join(names) + " |",
                  "|---|" + "---|" * len(names)]
        for text in sorted({t for v in bpb.values() for t in v}):
            lines.append(f"| {text} | " + " | ".join(f"{bpb[n][text]:.3f}" for n in names) + " |")
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    s = ["# Every reply", ""]
    first = rows_by_model[names[0]]
    for i, row in enumerate(first):
        s += [f"## {row['id']} ({row['category']}, {row['source']})", ""]
        for h in row["history"]:
            s += [f"> User: {h[0]}", f"> Boop: {h[1]}"]
        s += [f"> **User: {row['user']}**", ""]
        for n in names:
            r = rows_by_model[n][i]
            s.append(f"- **{n}** greedy {'PASS' if r['greedy_pass'] else 'FAIL'}: {r['greedy']}")
            for t, ok in zip(r["samples"], r["sample_pass"]):
                s.append(f"  - sampled {'PASS' if ok else 'FAIL'}: {t}")
        s.append("")
    (out / "samples.md").write_text("\n".join(s) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", action="append", required=True)
    ap.add_argument("--set", choices=["dev", "test"], default="dev")
    ap.add_argument("--probes-dir", default=None, help="folder with <set>_probes.jsonl from build_dataset.py")
    ap.add_argument("--samples", type=int, default=SAMPLES)
    ap.add_argument("--bpb", action="append", default=[], help="NAME=PATH of held-out text for bits per byte")
    ap.add_argument("--bpb-chars", type=int, default=60000)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--no-probes", action="store_true", help="bits per byte only")
    ap.add_argument("--only", default=None, help="comma-separated category prefixes")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    probes = probe_set(a.set, a.probes_dir)
    if a.only:
        probes = [p for p in probes if p["category"].startswith(tuple(a.only.split(",")))]
    summaries, rows_by_model, bpb = [], {}, {}
    texts = {}
    for spec in a.bpb:
        n, p = spec.split("=", 1)
        texts[n] = Path(p).read_text(encoding="utf-8")[: a.bpb_chars]
    for spec in a.model:
        name, model, tok = load(spec)
        model.eval()
        if a.no_probes:
            bpb[name] = {t: bits_per_byte(model, tok, x) for t, x in texts.items()}
            print(name, json.dumps(bpb[name]), flush=True)
            continue
        rows, secs = evaluate(name, model, tok, probes, a.samples)
        summaries.append(summarise(name, rows, secs))
        rows_by_model[name] = rows
        bpb[name] = {t: bits_per_byte(model, tok, x) for t, x in texts.items()}
        print(json.dumps({k: v for k, v in summaries[-1].items() if k != "families"}), flush=True)
    if a.no_probes:
        Path(a.out).mkdir(parents=True, exist_ok=True)
        (Path(a.out) / "bits_per_byte.json").write_text(json.dumps(bpb, indent=1) + "\n")
        return
    write_reports(Path(a.out), summaries, rows_by_model, bpb)


if __name__ == "__main__":
    main()
