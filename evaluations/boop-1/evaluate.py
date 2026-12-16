"""
Evaluate Boop-1.

1. Validation loss, perplexity and bits per character on the held-out split.
2. Behaviour probes: does Boop-1 know its name, its creator, simple sums and
   animal sounds, and can it remember a user's name? Each probe is sampled
   several times. Some probes use phrasings that never appear in the training
   data (checked automatically), to test generalisation, not just recall.
3. Genuine samples for a range of prompts, written to eval/samples.md.
4. Novelty: how many replies are copied word for word from the training data.

    python evaluations/boop-1/evaluate.py                       # -> runs/eval/boop-1/
    python evaluations/boop-1/evaluate.py --weights models/boop-1/checkpoints/boop-1-phase1.pt \
        --out runs/eval/boop-1-phase1

Needs datasets/boop-1/v2/val.txt: run python datasets/boop-1/v2/build_dataset.py first.
"""

import json
import math
import os
import re

import torch

import sys
from pathlib import Path

try:
    import boop  # noqa: F401
except ImportError:  # allow running from a checkout without `pip install -e .`
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from boop.inference import chat_prompt, complete, load_boop  # noqa: E402
from boop.paths import guard_not_in_models, repo_root  # noqa: E402

ROOT = str(repo_root())
DATA_DIR = os.path.join(ROOT, "datasets", "boop-1", "v2")
OUT_DIR = os.path.join(ROOT, "runs", "eval", "boop-1")
N_SAMPLES = 10
TEMPERATURE = 0.7
TOP_K = 15

def last_number(r):
    nums = re.findall(r"\d+", r)
    return int(nums[-1]) if nums else None


def copies_operands(r, a, b):
    nums = [int(n) for n in re.findall(r"\d+", r)]
    return len(nums) >= 2 and nums[0] == a and nums[1] == b


def both(r, *words):
    return all(w in r.lower() for w in words)


# (probe group, conversation history, user message, check)
PROBES = [
    # --- name ---
    ("name (seen phrasing)", [], "what is your name?", lambda r: "boop" in r.lower()),
    ("name (seen phrasing)", [], "who are you?", lambda r: "boop" in r.lower()),
    ("name (unseen phrasing)", [], "may i know your name?", lambda r: "boop" in r.lower()),
    ("name (unseen phrasing)", [], "tell me who you are", lambda r: "boop" in r.lower()),
    ("name (unseen phrasing)", [], "whats ur name", lambda r: "boop" in r.lower()),
    # --- creator ---
    ("creator (seen phrasing)", [], "who made you?", lambda r: "evren phoenix" in r.lower()),
    ("creator (seen phrasing)", [], "who created you?", lambda r: "evren phoenix" in r.lower()),
    ("creator (unseen phrasing)", [], "who is the person that made you?", lambda r: "evren phoenix" in r.lower()),
    ("creator (unseen phrasing)", [], "which human built you?", lambda r: "evren phoenix" in r.lower()),
    ("creator (unseen phrasing)", [], "who's responsible for creating you?", lambda r: "evren phoenix" in r.lower()),
    # --- maths: strict, the LAST number in the reply must be the answer ---
    ("maths: correct answer (0-10)", [], "what is 3 plus 4?", lambda r: last_number(r) == 7),
    ("maths: correct answer (0-10)", [], "what is 6 plus 2?", lambda r: last_number(r) == 8),
    ("maths: correct answer (0-10)", [], "what is 9 minus 5?", lambda r: last_number(r) == 4),
    ("maths: correct answer (0-10)", [], "what's 5 plus 5?", lambda r: last_number(r) == 10),
    ("maths: copies the question's numbers", [], "what is 3 plus 4?", lambda r: copies_operands(r, 3, 4)),
    ("maths: copies the question's numbers", [], "what is 6 plus 2?", lambda r: copies_operands(r, 6, 2)),
    ("maths: copies the question's numbers", [], "what is 9 minus 5?", lambda r: copies_operands(r, 9, 5)),
    ("maths: copies the question's numbers", [], "what's 5 plus 5?", lambda r: copies_operands(r, 5, 5)),
    # --- animals ---
    ("animal sounds (right animal and sound)", [], "what does a cow say?", lambda r: both(r, "cow", "moo")),
    ("animal sounds (right animal and sound)", [], "what sound does a duck make?", lambda r: both(r, "duck", "quack")),
    ("animal sounds (right animal and sound)", [], "what noise does a sheep make?", lambda r: both(r, "sheep", "baa")),
    # --- memory: a name that never appears in the training data ---
    ("remembers user's name (unseen name)", [("my name is Zephyr", "Nice to meet you, Zephyr! I'm Boop-1!")],
     "what's my name?", lambda r: "zephyr" in r.lower()),
    ("remembers user's name (unseen name)", [("my name is Bartholomew", "Hello, Bartholomew! What a lovely name!")],
     "what is my name?", lambda r: "bartholomew" in r.lower()),
    ("copies a new name when introduced", [], "my name is Zephyr", lambda r: "zephyr" in r.lower()),
    # --- personality ---
    ("says Boop when booped", [], "boop!", lambda r: "boop" in r.lower()),
]

SHOWCASE = [
    "hello!", "how are you?", "what's your name?", "who made you?", "who is evren phoenix?",
    "tell me about yourself", "how many parameters do you have?", "are you human?",
    "tell me a joke", "tell me a story about a dragon", "sing me a song", "i'm sad",
    "i'm bored", "what's your favourite colour?", "do you like cats?", "what is a rainbow?",
    "count to five", "what is 2 plus 3?", "what's the opposite of hot?", "what's the capital of japan?",
    "boop!", "you're cute", "good night",
    # unseen style
    "do you enjoy chatting with people?", "what do you think about the moon?", "can you dance?",
]


def val_metrics(model, tok):
    val_path = os.path.join(DATA_DIR, "val.txt")
    if not os.path.exists(val_path):
        raise SystemExit(f"{val_path} not found. Generate it with python datasets/boop-1/v2/build_dataset.py")
    with open(val_path, encoding="utf-8") as f:
        ids = torch.tensor(tok.encode(f.read()))
    bs = model.cfg.block_size
    total, count = 0.0, 0
    with torch.no_grad():
        for start in range(0, len(ids) - bs - 1, bs):
            x = ids[start:start + bs][None]
            y = ids[start + 1:start + bs + 1][None]
            _, loss = model(x, y)
            total += loss.item() * bs
            count += bs
    nats = total / count
    return {"val_loss_nats_per_char": round(nats, 4), "val_perplexity": round(math.exp(nats), 3),
            "val_bits_per_char": round(nats / math.log(2), 4), "val_chars_scored": count,
            "random_baseline_nats": round(math.log(tok.vocab_size), 4)}


def training_user_lines():
    with open(os.path.join(DATA_DIR, "boop_dataset.txt"), encoding="utf-8") as f:
        text = f.read()
    users = {line[6:].strip().lower().rstrip("?!. ") for line in text.split("\n") if line.startswith("User: ")}
    boops = {line[6:].strip() for line in text.split("\n") if line.startswith("Boop: ")}
    return users, boops, text.lower()


def main():
    global OUT_DIR
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", default=os.path.join(ROOT, "models", "boop-1", "boop-1.pt"))
    ap.add_argument("--out", default=OUT_DIR, help="folder for results.json and samples.md (default: runs/eval/boop-1)")
    ap.add_argument("--allow-overwrite-published", action="store_true",
                    help="permit writing into evaluations/ (the published reports)")
    args = ap.parse_args()
    OUT_DIR = str(guard_not_in_models(args.out))
    published = os.path.join(ROOT, "evaluations")
    if os.path.abspath(OUT_DIR).startswith(published) and not args.allow_overwrite_published:
        raise SystemExit("Refusing to overwrite a published evaluation; pass --allow-overwrite-published to do so.")
    torch.set_num_threads(4)
    model, tok = load_boop(weights=args.weights)
    os.makedirs(OUT_DIR, exist_ok=True)
    seen_users, seen_boops, corpus_lower = training_user_lines()

    print("Scoring validation set...")
    results = {"parameters": model.num_params(), "metrics": val_metrics(model, tok)}
    print(json.dumps(results["metrics"], indent=2))

    print("Running probes...")
    groups = {}
    probe_rows = []
    all_replies = []
    for i, (group, hist, msg, check) in enumerate(PROBES):
        in_train = msg.lower().rstrip("?!. ") in seen_users
        if "unseen phrasing" in group:
            assert not in_train, f"probe '{msg}' is supposed to be unseen but appears in training data"
        if "unseen name" in group:
            name = re.findall(r"is ([A-Z][a-z]+)", hist[0][0])[0]
            assert name.lower() not in corpus_lower, f"name {name} appears in training data"
        replies = [complete(model, tok, chat_prompt(hist, msg), temperature=TEMPERATURE, top_k=TOP_K,
                            seed=1000 * i + s).strip() for s in range(N_SAMPLES)]
        hits = sum(bool(check(r)) for r in replies)
        all_replies += replies
        g = groups.setdefault(group, [0, 0])
        g[0] += hits
        g[1] += N_SAMPLES
        probe_rows.append({"group": group, "history": hist, "message": msg, "in_training_data": in_train,
                           "passed": hits, "of": N_SAMPLES, "replies": replies})
        print(f"  [{hits:2d}/{N_SAMPLES}] {group}: {msg}")

    results["probe_summary"] = {k: {"passed": v[0], "of": v[1], "rate": round(v[0] / v[1], 3)}
                                for k, v in groups.items()}
    results["probes"] = probe_rows

    print("Generating showcase samples...")
    showcase = []
    for i, msg in enumerate(SHOWCASE):
        replies = [complete(model, tok, chat_prompt([], msg), temperature=TEMPERATURE, top_k=TOP_K,
                            seed=50_000 + 10 * i + s).strip() for s in range(3)]
        all_replies += replies
        showcase.append({"message": msg, "in_training_data": msg.lower().rstrip("?!. ") in seen_users,
                         "replies": replies})
    results["showcase"] = showcase

    copied = sum(r in seen_boops for r in all_replies)
    results["novelty"] = {"replies_checked": len(all_replies), "copied_verbatim_from_training": copied,
                          "novel": len(all_replies) - copied,
                          "novel_rate": round(1 - copied / len(all_replies), 3)}
    print(json.dumps(results["novelty"], indent=2))

    # Free-running sample, no prompt beyond "User:"
    torch.manual_seed(7)
    results["free_running_sample"] = "User:" + complete(model, tok, "User:", max_new_chars=700,
                                                         temperature=0.8, top_k=20, stop_at_newline=False)

    with open(os.path.join(OUT_DIR, "results.json"), "w") as f:
        json.dump(results, f, indent=2)
    write_markdown(results)
    print(f"wrote {OUT_DIR}/results.json and samples.md")


def write_markdown(res):
    m = res["metrics"]
    out = ["# Boop-1 evaluation", "",
           "Every reply below was sampled from the trained weights by `evaluate.py` "
           f"(temperature {TEMPERATURE}, top-k {TOP_K}, fixed seeds). Nothing is edited or cherry-picked.", "",
           "## Validation metrics", "",
           "| Metric | Value |", "|---|---|",
           f"| Parameters | {res['parameters']:,} |",
           f"| Validation loss | {m['val_loss_nats_per_char']} nats/char |",
           f"| Bits per character | {m['val_bits_per_char']} |",
           f"| Perplexity | {m['val_perplexity']} |",
           f"| Random-guess baseline | {m['random_baseline_nats']} nats/char |", "",
           "## Behaviour probes", "",
           f"Each prompt was sampled {N_SAMPLES} times. 'Unseen' prompts never appear in the training data.", "",
           "| Probe | Passed | Rate |", "|---|---|---|"]
    for k, v in res["probe_summary"].items():
        out.append(f"| {k} | {v['passed']}/{v['of']} | {v['rate']:.0%} |")
    n = res["novelty"]
    out += ["", f"**Novelty:** {n['novel']} of {n['replies_checked']} replies ({n['novel_rate']:.0%}) "
            "are not exact copies of any Boop line in the training data. Nearly all of those are learned phrases "
            "recombined (a different opener or closer, or parts of two replies joined), including the "
            "mistakes, rather than new ideas. That is expected for a model this small trained on a template-built dataset.", "",
            "## Probe replies (first 3 of each)", ""]
    for p in res["probes"]:
        ctx = "".join(f"`User: {u}` / `Boop: {b}` → " for u, b in p["history"])
        out.append(f"**{ctx}User: {p['message']}** ({p['passed']}/{p['of']} passed)")
        out += [f"- {r}" for r in p["replies"][:3]]
        out.append("")
    out += ["## Showcase", ""]
    for s in res["showcase"]:
        tag = "" if s["in_training_data"] else " *(phrasing not in training data)*"
        out.append(f"**User: {s['message']}**{tag}")
        out += [f"- {r}" for r in s["replies"]]
        out.append("")
    out += ["## Free-running sample", "", "Boop-1 writing a whole dialogue by itself from just `User:`:", "",
            "```", res["free_running_sample"], "```", ""]
    with open(os.path.join(OUT_DIR, "samples.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))


if __name__ == "__main__":
    main()
