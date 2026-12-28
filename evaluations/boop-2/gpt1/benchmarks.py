"""Zero-shot language benchmarks: Boop 2 against GPT-1, scored the same way.

Public test questions, used only for evaluation. Nothing here is ever training data.
Each model picks the answer it gives the highest log-likelihood (per character, so that the two
tokenisers are compared fairly); LAMBADA asks for the exact last word of a passage.
Run on free GPU compute (Colab or Kaggle), never in CI:

    python evaluations/boop-2/gpt1/benchmarks.py --weights boop-2.pt --out results.json
"""

import argparse
import json
import random
import re
import time

import torch
import torch.nn.functional as F

SEED = 2026
LIMIT = 1500  # the same seeded sample of at most this many questions per benchmark, for every model


def sample_rows(ds):
    idx = list(range(len(ds)))
    random.Random(SEED).shuffle(idx)
    return [ds[i] for i in sorted(idx[:LIMIT])]


def load_benchmarks():
    from datasets import load_dataset

    out = {}

    def add(name, items):
        out[name] = items
        print(name, len(items), flush=True)

    def clean(t):
        t = re.sub(r"\[.*?\]", "", t.replace(" [title]", ". ")).replace("  ", " ")
        return t.strip()

    rows = sample_rows(load_dataset("Rowan/hellaswag", split="validation"))
    add(
        "hellaswag",
        [
            {
                "ctx": clean(f"{r['activity_label']}: {r['ctx_a']} {r['ctx_b'].capitalize()}"),
                "choices": [" " + clean(e) for e in r["endings"]],
                "gold": int(r["label"]),
            }
            for r in rows
        ],
    )
    for name, repo, config, split, stem in (
        ("arc_easy", "allenai/ai2_arc", "ARC-Easy", "test", "question"),
        ("openbookqa", "allenai/openbookqa", "main", "test", "question_stem"),
    ):
        rows = sample_rows(load_dataset(repo, config, split=split))
        add(
            name,
            [
                {
                    "ctx": f"Question: {r[stem]}\nAnswer:",
                    "choices": [" " + c for c in r["choices"]["text"]],
                    "gold": r["choices"]["label"].index(r["answerKey"]),
                }
                for r in rows
            ],
        )
    piqa = None
    for repo in ("gimmaru/piqa", "lighteval/piqa", "ybisk/piqa"):
        try:
            piqa = load_dataset(repo, split="validation")
            break
        except Exception as e:  # try the next copy of the same test set
            print("piqa:", repo, type(e).__name__, flush=True)
    if piqa is not None:
        add(
            "piqa",
            [
                {
                    "ctx": f"Question: {r['goal']}\nAnswer:",
                    "choices": [" " + r["sol1"], " " + r["sol2"]],
                    "gold": int(r["label"]),
                }
                for r in sample_rows(piqa)
            ],
        )
    rows = sample_rows(load_dataset("allenai/winogrande", "winogrande_debiased", split="validation"))
    items = []
    for r in rows:
        before, after = r["sentence"].split("_", 1)
        # the same words follow either option: score only those words ("partial evaluation")
        items.append(
            {
                "ctxs": [before + r["option1"], before + r["option2"]],
                "choices": [after, after],
                "gold": int(r["answer"]) - 1,
            }
        )
    add("winogrande", items)
    rows = sample_rows(load_dataset("EleutherAI/lambada_openai", split="test"))
    items = []
    for r in rows:
        ctx, word = r["text"].rstrip().rsplit(" ", 1)
        items.append({"ctx": ctx, "target": " " + word})
    add("lambada", items)
    return out


class Boop:
    name = "Boop 2"

    def __init__(self, weights, tokeniser, device):
        from boop.inference2 import from_checkpoint

        ck = torch.load(weights, map_location="cpu", weights_only=True)
        self.model, self.tok = from_checkpoint(ck, tokeniser)
        self.model.to(device).float()
        self.context, self.device = self.model.c.context, device

    def encode(self, text):
        return self.tok.encode(text)

    def logits(self, batch):
        ids = batch
        pos = torch.arange(ids.shape[1], device=ids.device).expand_as(ids)
        seg = torch.ones_like(ids)
        return self.model(ids, pos, seg)

    def last_logits(self, batch, ends):
        """Next-token logits at each row's last real position only, to save memory."""
        pos = torch.arange(batch.shape[1], device=batch.device).expand_as(batch)
        h, _ = self.model.hidden(batch, pos, torch.ones_like(batch))
        return self.model.logits(h[torch.arange(len(ends), device=ends.device), ends])


class Gpt1:
    name = "GPT-1"

    def __init__(self, device):
        from transformers import OpenAIGPTLMHeadModel, OpenAIGPTTokenizer

        repo = "openai-community/openai-gpt"
        self.tok = OpenAIGPTTokenizer.from_pretrained(repo)
        self.model = OpenAIGPTLMHeadModel.from_pretrained(repo).to(device).eval()
        self.context, self.device = 512, device

    def encode(self, text):
        return self.tok.encode(text, add_special_tokens=False)

    def logits(self, batch):
        return self.model(batch).logits

    def last_logits(self, batch, ends):
        h = self.model.transformer(batch)[0]
        return self.model.lm_head(h[torch.arange(len(ends), device=ends.device), ends])


@torch.no_grad()
def token_scores(m, pairs, batch_tokens=12000):
    """For each (context ids, continuation ids): (summed log-likelihood, every token was the top one)."""
    jobs = []
    for i, (ctx, cont) in enumerate(pairs):
        ctx = ctx[-(m.context - len(cont)) :] or ctx[-1:]
        jobs.append((len(ctx) + len(cont) - 1, i, ctx, cont))
    jobs.sort(key=lambda j: j[0])
    out = [None] * len(pairs)
    start = 0
    while start < len(jobs):
        end = start + 1
        while end < len(jobs) and (end - start + 1) * jobs[end][0] <= batch_tokens:
            end += 1
        group = jobs[start:end]
        width = group[-1][0]
        x = torch.zeros(len(group), width, dtype=torch.long)
        for row, (_, _, ctx, cont) in enumerate(group):
            seq = (ctx + cont)[:-1]
            x[row, : len(seq)] = torch.tensor(seq)  # causal: padding on the right is never seen
        logp = F.log_softmax(m.logits(x.to(m.device)).float(), dim=-1)
        for row, (_, i, ctx, cont) in enumerate(group):
            first = len(ctx) - 1
            part = logp[row, first : first + len(cont)]
            target = torch.tensor(cont, device=part.device)
            out[i] = (
                part.gather(1, target[:, None]).sum().item(),
                bool((part.argmax(-1) == target).all()),
            )
        start = end
    return out


def evaluate(m, name, items):
    if name == "lambada":
        scores = token_scores(m, [(m.encode(it["ctx"]), m.encode(it["target"])) for it in items])
        hits = [s[1] for s in scores]
    else:
        pairs, spans = [], []
        for it in items:
            ctxs = it.get("ctxs") or [it["ctx"]] * len(it["choices"])
            spans.append((len(pairs), len(it["choices"])))
            pairs += [(m.encode(c), m.encode(t)) for c, t in zip(ctxs, it["choices"])]
        scores = token_scores(m, pairs)
        hits, plain = [], []
        for it, (start, n) in zip(items, spans):
            total = [scores[start + k][0] for k in range(n)]
            per_char = [total[k] / max(1, len(it["choices"][k])) for k in range(n)]
            hits.append(per_char.index(max(per_char)) == it["gold"])
            plain.append(total.index(max(total)) == it["gold"])
    out = {"accuracy": sum(hits) / len(hits), "n": len(hits), "hits": [int(h) for h in hits]}
    if name != "lambada":
        # the same choice by total log-likelihood, without the length normalisation
        out["accuracy_unnormalised"] = sum(plain) / len(plain)
    return out


def interval(a, b, reps=10000):
    """95% paired bootstrap interval for accuracy(a) - accuracy(b)."""
    rng = random.Random(SEED)
    d = [x - y for x, y in zip(a, b)]
    n = len(d)
    means = sorted(sum(rng.choices(d, k=n)) / n for _ in range(reps))
    return [means[int(0.025 * reps)], means[int(0.975 * reps)]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", action="append", required=True, help="label=path of Boop 2 weights")
    ap.add_argument("--tokeniser", default="models/boop-2/tokenizer.json")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    data = load_benchmarks()
    results = {}
    models = [("GPT-1", lambda: Gpt1(device))]
    for w in a.weights:
        label, path = w.split("=", 1)
        models.append((label, lambda path=path: Boop(path, a.tokeniser, device)))
    for label, make in models:
        m = make()
        results[label] = {}
        for name, items in data.items():
            t = time.time()
            results[label][name] = evaluate(m, name, items)
            print(
                f"{label:12} {name:11} {results[label][name]['accuracy']:.4f}  {time.time() - t:.0f}s",
                flush=True,
            )
        del m
        torch.cuda.empty_cache()
        for name in data:
            if label != "GPT-1":
                r, g = results[label][name], results["GPT-1"][name]
                r["minus_gpt1"] = r["accuracy"] - g["accuracy"]
                r["minus_gpt1_interval"] = interval(r["hits"], g["hits"])
        with open(a.out, "w") as f:
            json.dump(results, f, indent=1)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
