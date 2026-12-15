"""
Compare Boop-1 and Boop-1.1 on identical, held-out prompts.

Every model sees exactly the same prompts, sampling settings and random seeds:
for each probe, 10 sampled replies (temperature 0.7, top-k 15, seeds fixed per
probe and sample) plus one greedy reply. Generation follows the browser
engine's algorithm exactly (seeded mulberry32 sampler and context-window rule,
see src/boop/reference.py), batched for speed.

What is measured
----------------
1. Behaviour probes from prompts.py, written before training and never seen in
   training (checked here again against the training text):
   copying, arithmetic, emotion, relevance and context. Strict rubrics.
2. Boop-1's original probes, for continuity, with Boop-1's lenient name rubric
   and the stricter one side by side.
3. Personality and repetition: personality-marker rate, replies with a
   repeated sentence, distinct word bigrams, runaway replies (no line break
   within 300 characters) and replies copied word for word from training.
4. Losses: Boop-1.1's held-out validation split (Boop's lines only, and all
   text) and Boop-1's own v2 validation split (which neither model trained on),
   to measure forgetting.

    python evaluations/boop-1.1/evaluate.py \
        --model boop-1=models/boop-1/boop-1.pt --model boop-1.1=runs/boop-1.1/final.pt \
        --out runs/eval/boop-1.1

Needs datasets/boop-1.1/v3 and datasets/boop-1/v2 splits: run both build_dataset.py scripts first.
"""

import argparse
import importlib.util
import json
import math
import random
import re
import sys
import time
from pathlib import Path

import torch

try:
    import boop  # noqa: F401
except ImportError:  # allow running from a checkout without `pip install -e .`
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from boop.inference import chat_prompt, load_boop  # noqa: E402
from boop.paths import guard_not_in_models, repo_root  # noqa: E402
from boop.reference import Mulberry32, sample  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = repo_root()


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


prompts = _load("boop11_prompts", HERE / "prompts.py")
old_eval = _load("boop1_evaluate", ROOT / "evaluations" / "boop-1" / "evaluate.py")

N_SAMPLES = 10
TEMPERATURE = 0.7
TOP_K = 15
MAX_NEW = 300
BASE_SEED = 20261215

PERSONALITY = re.compile(r"\b(boop\w*|hehe+|yay+|aww+|whee+|hooray|teehee|eep)\b|\*[^*]{2,40}\*", re.I)


# --------------------------------------------------------------------------
# Probe list: new held-out probes + Boop-1's original probes for continuity
# --------------------------------------------------------------------------

def all_probes():
    out = []
    for p in prompts.PROBES:
        rub = prompts.RUBRICS[p["rubric"]]
        out.append({**p, "suite": "boop-1.1 held-out",
                    "check": (lambda r, rub=rub, arg=p["arg"]: rub(r, arg))})
    for group, hist, msg, check in old_eval.PROBES:
        out.append({"suite": "boop-1 original", "category": "boop-1 original", "group": group,
                    "history": [list(h) for h in hist], "prompt": msg, "rubric": "boop-1 original", "arg": None,
                    "check": check})
        if group.startswith("name"):  # Boop-1's name check accepted any reply containing 'boop'
            out.append({"suite": "boop-1 original", "category": "boop-1 original", "group": group + " [strict]",
                        "history": [list(h) for h in hist], "prompt": msg, "rubric": "self_name", "arg": None,
                        "check": lambda r: prompts.rubric_self_name(r, None)})
    for i, p in enumerate(out):
        p["id"] = i
    return out


# --------------------------------------------------------------------------
# Batched generation, identical to the browser engine for every row
# --------------------------------------------------------------------------

@torch.no_grad()
def generate_rows(model, tok, prompt, seeds, temperatures):
    """One reply per (seed, temperature), all from the same prompt. Returns (texts, hit_limit flags)."""
    block = model.cfg.block_size
    keep = (block * 3) // 4
    newline = tok.stoi["\n"]
    rngs = [Mulberry32(s) for s in seeds]
    ids = tok.encode(prompt)[-block:]
    seqs = [list(ids) for _ in seeds]
    outs = [[] for _ in seeds]
    active = list(range(len(seeds)))
    for _ in range(MAX_NEW):
        if not active:
            break
        x = torch.tensor([seqs[i] for i in active], dtype=torch.long)  # all active rows share a length
        logits, _ = model(x)
        last = logits[:, -1].tolist()
        still = []
        for row, i in enumerate(active):
            nxt = sample(last[row], temperatures[i], TOP_K, rngs[i])
            if nxt == newline:
                continue
            outs[i].append(nxt)
            seqs[i].append(nxt)
            if len(seqs[i]) > block:
                seqs[i] = seqs[i][-keep:]
            still.append(i)
        active = still
    hit = [i in active for i in range(len(seeds))]
    return [tok.decode(o).strip() for o in outs], hit


# --------------------------------------------------------------------------
# Metrics
# --------------------------------------------------------------------------

def sentences(r):
    return [s.strip().lower() for s in re.split(r"(?<=[.!?])\s+", r) if len(s.strip()) > 3]


def repeated_sentence(r):
    s = sentences(r)
    return len(s) != len(set(s))


def distinct2(r):
    w = re.findall(r"[a-z']+", r.lower())
    pairs = list(zip(w, w[1:]))
    return len(set(pairs)) / len(pairs) if pairs else 1.0


def norm_prompt(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()


def load_text(path):
    if not path.exists():
        raise SystemExit(f"{path} not found: run the dataset's build_dataset.py first.")
    return path.read_text(encoding="utf-8")


@torch.no_grad()
def losses(model, tok, text, boop_only):
    """Mean loss over consecutive full windows; boop_only scores only Boop's characters."""
    ids = torch.tensor(tok.encode(text), dtype=torch.long)
    mask = boop_mask(text)
    bs = model.cfg.block_size
    total, count = 0.0, 0
    starts = list(range(0, len(ids) - bs - 1, bs))
    for k in range(0, len(starts), 32):
        chunk = starts[k:k + 32]
        x = torch.stack([ids[s:s + bs] for s in chunk])
        y = torch.stack([ids[s + 1:s + bs + 1] for s in chunk])
        logits, _ = model(x)
        nll = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.size(-1)), y.reshape(-1), reduction="none")
        if boop_only:
            m = torch.stack([mask[s + 1:s + bs + 1] for s in chunk]).reshape(-1).float()
            total += (nll * m).sum().item()
            count += m.sum().item()
        else:
            total += nll.sum().item()
            count += nll.numel()
    return total / count


def boop_mask(text):
    mask = bytearray(len(text))
    pos = 0
    for line in text.split("\n"):
        end = pos + len(line)
        if line.startswith("Boop:"):
            mask[pos + 5:min(end + 1, len(text))] = b"\x01" * (min(end + 1, len(text)) - (pos + 5))
        pos = end + 1
    return torch.tensor(list(mask), dtype=torch.bool)


def bootstrap_ci(diffs, n=4000, seed=7):
    """95% interval for the mean per-probe difference, resampling probes."""
    if not diffs:
        return [0.0, 0.0]
    r = random.Random(seed)
    means = sorted(sum(r.choice(diffs) for _ in diffs) / len(diffs) for _ in range(n))
    return [round(means[int(0.025 * n)], 4), round(means[int(0.975 * n)], 4)]


# --------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", action="append", required=True, metavar="NAME=WEIGHTS",
                    help="a model to evaluate; the first is the baseline (give at least two)")
    ap.add_argument("--tokenizer", default=str(ROOT / "models" / "boop-1" / "tokenizer.json"))
    ap.add_argument("--out", default=str(ROOT / "runs" / "eval" / "boop-1.1"))
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--quick", action="store_true", help="2 samples per probe, no losses (for checks during training)")
    args = ap.parse_args()

    out = Path(args.out)
    guard_not_in_models(out)
    out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(args.threads)
    n_samples = 2 if args.quick else N_SAMPLES

    # ---- Held-out checks against the training text -------------------------
    v3 = ROOT / "datasets" / "boop-1.1" / "v3"
    train_text = load_text(v3 / "train.txt")
    val_text = load_text(v3 / "val.txt")
    retention_text = load_text(ROOT / "datasets" / "boop-1" / "v2" / "val.txt")
    train_low = train_text.lower()
    train_users = {norm_prompt(l[6:]) for l in train_text.split("\n") if l.startswith("User: ")}
    train_boops = {l[5:].strip() for l in train_text.split("\n") if l.startswith("Boop:")}
    probes = all_probes()
    for p in probes:
        p["prompt_in_training"] = norm_prompt(p["prompt"]) in train_users
    leaks = {f: train_low.count(f) for f in prompts.FORBIDDEN_SUBSTRINGS if f in train_low}
    heldout_check = {
        "held_out_probe_prompts_found_in_training": sorted({p["prompt"] for p in probes
                                                            if p["suite"] == "boop-1.1 held-out"
                                                            and p["prompt_in_training"]}),
        "boop1_original_prompts_found_in_training": sorted({p["prompt"] for p in probes
                                                            if p["suite"] == "boop-1 original"
                                                            and p["prompt_in_training"]}),
        "forbidden_substrings_found_in_training": leaks,
    }
    print("held-out check:", json.dumps(heldout_check))

    # ---- Run every model ----------------------------------------------------
    names, results = [], {}
    for spec in args.model:
        name, weights = spec.split("=", 1)
        names.append(name)
        model, tok = load_boop(weights=weights, tokeniser=args.tokenizer)
        t0 = time.time()
        res = {"weights": weights, "probes": []}
        if not args.quick:
            res["losses"] = {
                "boop1.1_val_boop_only": round(losses(model, tok, val_text, True), 4),
                "boop1.1_val_all_text": round(losses(model, tok, val_text, False), 4),
                "boop1_v2_val_all_text": round(losses(model, tok, retention_text, False), 4),
            }
            print(name, res["losses"])
        for p in probes:
            prompt = chat_prompt(p["history"], p["prompt"])
            seeds = [BASE_SEED + 1000 * p["id"] + j for j in range(n_samples)] + [BASE_SEED + 1000 * p["id"] + 999]
            temps = [TEMPERATURE] * n_samples + [0.0]
            texts, hit = generate_rows(model, tok, prompt, seeds, temps)
            sampled, greedy = texts[:-1], texts[-1]
            res["probes"].append({
                "id": p["id"],
                "samples": sampled,
                "greedy": greedy,
                "passes": [bool(p["check"](t)) for t in sampled],
                "greedy_pass": bool(p["check"](greedy)),
                "runaway": hit[:-1],
            })
        res["generation_seconds"] = round(time.time() - t0, 1)
        print(f"{name}: probes done in {res['generation_seconds']} s")
        results[name] = res

    # ---- Aggregate -----------------------------------------------------------
    def rate(xs):
        return round(sum(xs) / len(xs), 4) if xs else None

    summary = {}
    for name in names:
        rows = results[name]["probes"]
        by_cat, by_group = {}, {}
        all_replies, flags = [], []
        for p, r in zip(probes, rows):
            key_c = p["category"] if p["suite"] != "boop-1 original" else "boop-1 original"
            by_cat.setdefault(key_c, []).extend(r["passes"])
            g = by_group.setdefault(f"{key_c} / {p['group']}", {"sampled": [], "greedy": []})
            g["sampled"].extend(r["passes"])
            g["greedy"].append(r["greedy_pass"])
            if "[strict]" not in p["group"]:
                all_replies.extend(r["samples"])
                flags.extend(r["runaway"])
        summary[name] = {
            "categories": {c: {"pass_rate": rate(v), "passed": sum(v), "of": len(v)} for c, v in by_cat.items()},
            "groups": {g: {"sampled": rate(v["sampled"]), "greedy": rate(v["greedy"]),
                           "sampled_n": len(v["sampled"])} for g, v in by_group.items()},
            "style": {
                "replies": len(all_replies),
                "personality_marker_rate": rate([bool(PERSONALITY.search(t)) for t in all_replies]),
                "says_boop_rate": rate(["boop" in t.lower() for t in all_replies]),
                "exclamation_rate": rate(["!" in t for t in all_replies]),
                "repeated_sentence_rate": rate([repeated_sentence(t) for t in all_replies]),
                "mean_distinct_2": round(sum(distinct2(t) for t in all_replies) / len(all_replies), 4),
                "runaway_rate": rate(flags),
                "empty_rate": rate([not t for t in all_replies]),
                "copied_from_training_rate": rate([t in train_boops for t in all_replies]),
                "mean_reply_chars": round(sum(map(len, all_replies)) / len(all_replies), 1),
                "distinct_replies_per_probe": round(sum(len(set(r["samples"])) for p, r in zip(probes, rows)
                                                        if "[strict]" not in p["group"])
                                                    / sum(1 for p in probes if "[strict]" not in p["group"]), 2),
            },
            "losses": results[name].get("losses"),
        }

    comparisons = {}
    base = names[0]
    for name in names[1:]:
        comp = {}
        cats = sorted({p["category"] if p["suite"] != "boop-1 original" else "boop-1 original" for p in probes})
        for c in cats + ["all held-out"]:
            diffs = []
            for p, rb, rn in zip(probes, results[base]["probes"], results[name]["probes"]):
                cat = p["category"] if p["suite"] != "boop-1 original" else "boop-1 original"
                if (c == "all held-out" and p["suite"] == "boop-1.1 held-out") or cat == c:
                    diffs.append(sum(rn["passes"]) / len(rn["passes"]) - sum(rb["passes"]) / len(rb["passes"]))
            comp[c] = {"mean_difference": round(sum(diffs) / len(diffs), 4), "ci95": bootstrap_ci(diffs),
                       "probes": len(diffs)}
        comparisons[f"{name} - {base}"] = comp

    settings = {"samples_per_probe": n_samples, "temperature": TEMPERATURE, "top_k": TOP_K,
                "max_new_chars": MAX_NEW, "base_seed": BASE_SEED,
                "seed_rule": "seed = base_seed + 1000 * probe_id + sample_index (greedy: + 999)",
                "algorithm": "src/boop/reference.py (browser engine: mulberry32, top-k, window rule)"}
    report = {"settings": settings, "models": {n: results[n]["weights"] for n in names},
              "heldout_check": heldout_check, "summary": summary, "comparisons": comparisons,
              "probes": [{k: v for k, v in p.items() if k != "check"} for p in probes],
              "replies": {n: results[n]["probes"] for n in names}}
    (out / "results.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    (out / "summary.md").write_text(summary_markdown(report, names), encoding="utf-8")
    (out / "samples.md").write_text(samples_markdown(report, names, probes), encoding="utf-8")
    print((out / "summary.md").read_text(encoding="utf-8"))


def pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def summary_markdown(rep, names):
    s = rep["summary"]
    lines = ["# Boop-1 vs Boop-1.1: evaluation summary", "",
             f"{rep['settings']['samples_per_probe']} sampled replies per probe (temperature "
             f"{TEMPERATURE}, top-k {TOP_K}) with identical seeds for every model, plus one greedy reply.",
             "Pass rates count sampled replies; 'greedy' is the share of probes whose greedy reply passes.", "",
             "## Categories (sampled replies)", "",
             "| Category | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    cats = list(s[names[0]]["categories"])
    for c in cats:
        lines.append(f"| {c} | " + " | ".join(
            f"{pct(s[n]['categories'][c]['pass_rate'])} ({s[n]['categories'][c]['passed']}/{s[n]['categories'][c]['of']})"
            for n in names) + " |")
    for key, comp in rep["comparisons"].items():
        lines += ["", f"## Difference ({key}), per-probe mean with 95% bootstrap interval", "",
                  "| Category | Difference | 95% interval | Probes |", "|---|---|---|---|"]
        for c, v in comp.items():
            lines.append(f"| {c} | {100 * v['mean_difference']:+.1f} pts | "
                         f"{100 * v['ci95'][0]:+.1f} to {100 * v['ci95'][1]:+.1f} | {v['probes']} |")
    lines += ["", "## Groups", "", "| Group | " + " | ".join(f"{n} sampled | {n} greedy" for n in names) + " |",
              "|---|" + "---|---|" * len(names)]
    for g in s[names[0]]["groups"]:
        lines.append(f"| {g} | " + " | ".join(
            f"{pct(s[n]['groups'][g]['sampled'])} | {pct(s[n]['groups'][g]['greedy'])}" for n in names) + " |")
    lines += ["", "## Style, personality and repetition (all probe replies)", "",
              "| Measure | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for k in s[names[0]]["style"]:
        lines.append(f"| {k} | " + " | ".join(str(s[n]["style"][k]) for n in names) + " |")
    if s[names[0]]["losses"]:
        lines += ["", "## Losses (nats per character, lower is better)", "",
                  "| Split | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
        for k in s[names[0]]["losses"]:
            lines.append(f"| {k} | " + " | ".join(str(s[n]["losses"][k]) for n in names) + " |")
    hc = rep["heldout_check"]
    lines += ["", "## Held-out check", "",
              f"- Held-out probe prompts found word for word in the training data: "
              f"{len(hc['held_out_probe_prompts_found_in_training'])}",
              f"- Held-out names, words, pets and situations found in the training data: "
              f"{len(hc['forbidden_substrings_found_in_training'])}",
              f"- Boop-1's original probe prompts found in Boop-1.1's training data: "
              f"{', '.join(hc['boop1_original_prompts_found_in_training']) or 'none'}", ""]
    return "\n".join(lines)


def samples_markdown(rep, names, probes):
    lines = ["# Boop-1 vs Boop-1.1: replies", "",
             "Every reply below was generated by the model's own weights. For each probe: the greedy reply and "
             "the first three seeded samples (identical seeds for both models). PASS/FAIL is the strict rubric.", ""]
    for p in probes:
        if "[strict]" in p["group"]:
            continue
        lines.append(f"### [{p['category']}] {p['group']}")
        for u, b in p["history"]:
            lines += [f"    User: {u}", f"    Boop: {b}"]
        lines.append(f"    User: {p['prompt']}")
        for n in names:
            r = rep["replies"][n][p["id"]]
            lines.append(f"- **{n}** ({sum(r['passes'])}/{len(r['passes'])} sampled pass)")
            lines.append(f"  - greedy {'PASS' if r['greedy_pass'] else 'FAIL'}: {r['greedy']!r}")
            for t, ok in list(zip(r["samples"], r["passes"]))[:3]:
                lines.append(f"  - {'PASS' if ok else 'FAIL'}: {t!r}")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
