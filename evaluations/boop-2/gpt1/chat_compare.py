"""Chat comparison: Boop 2 against GPT-1 on probes_v3, scored by score.py.

GPT-1 was never trained to chat, so it is given several prompt formats and decodings on DEV and its
best one is used on TEST; its spaced-out tokeniser output is re-joined before scoring. Boop uses its
released decoding. Evaluation only; run on free GPU compute, never in CI.

    python chat_compare.py --set DEV  --weights "Boop 2.0.0=boop-2.pt" --out dev.json
    python chat_compare.py --set TEST --weights "Boop 2.0.0=boop-2.pt" --gpt1 book:0.5 --out test.json
"""

import argparse
import json
import re
import sys
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import probes_v3  # noqa: E402
import score  # noqa: E402
from benchmarks import Boop, Gpt1  # noqa: E402

MAX_NEW = 96
SEEDS = (11, 12, 13)

# ------------------------------------------------------------------------------- GPT-1 prompt formats
INTRO = "boop is a friendly little helper made by evren . boop answers kindly and truthfully . "
SHOTS = [
    ("hello !", "hello ! it is lovely to hear from you ."),
    ("what is the capital of germany ?", "the capital of germany is berlin ."),
    ("i have a brother called sam . what is he called ?", "your brother is called sam ."),
    ("my fish died .", "oh no , i am so sorry . that is very sad ."),
]


def turns_of(p):
    out = []
    for u, b in p["history"]:
        out.append((u, b))
    return out, p["user"]


def book(p):
    hist, user = turns_of(p)
    text = "i was chatting with boop , a friendly little helper made by evren . "
    for u, b in hist:
        text += f'" {u} " i said . " {b} " boop said . '
    return text + f'" {user} " i said . "', ['"']


def script(p):
    hist, user = turns_of(p)
    text = INTRO
    for u, b in hist:
        text += f"person : {u} boop : {b} "
    return text + f"person : {user} boop :", ["person :", "boop :", "person:", "boop:"]


def fewshot(p):
    hist, user = turns_of(p)
    text = INTRO
    for u, b in SHOTS:
        text += f"person : {u} boop : {b} "
    for u, b in hist:
        text += f"person : {u} boop : {b} "
    return text + f"person : {user} boop :", ["person :", "boop :", "person:", "boop:"]


def qa(p):
    hist, user = turns_of(p)
    said = " ".join(u + " ." for u, _ in hist)
    text = (said + " " if said else "") + f"question : {user} answer :"
    return text, ["question", "answer :"]


FORMATS = {"book": book, "script": script, "fewshot": fewshot, "qa": qa}


def rejoin(text):
    text = re.sub(r"\s*([-'’!/])\s*", r"\1", text)
    return re.sub(r"\s+([.,?:;])", r"\1", text).strip()


# ------------------------------------------------------------------------------- generation
@torch.no_grad()
def generate(m, prompts, temperature, top_k, rep_penalty, exempt, seed, stop_ids, batch=48):
    """Batched generation without a cache; right padding is never seen because attention is causal."""
    g = torch.Generator(m.device).manual_seed(seed)
    out = [[] for _ in prompts]
    for start in range(0, len(prompts), batch):
        rows = list(range(start, min(start + batch, len(prompts))))
        seqs = {i: list(prompts[i][-(m.context - MAX_NEW) :]) for i in rows}
        live = rows
        seen = None  # [rows, vocabulary] mask of the tokens each reply has used, exempt ones left out
        for _ in range(MAX_NEW):
            if not live:
                break
            width = max(len(seqs[i]) for i in live)
            x = torch.zeros(len(live), width, dtype=torch.long)
            for r, i in enumerate(live):
                x[r, : len(seqs[i])] = torch.tensor(seqs[i])
            ends = torch.tensor([len(seqs[i]) - 1 for i in live], device=m.device)
            # half precision: without a cache every step reruns the whole prompt, on either model
            with torch.autocast("cuda", dtype=torch.float16, enabled=str(m.device).startswith("cuda")):
                last = m.last_logits(x.to(m.device), ends)
            last = last.float()
            if seen is None:
                seen = torch.zeros(len(rows), last.shape[1], dtype=torch.bool, device=m.device)
            at = torch.tensor([i - start for i in live], device=m.device)
            if temperature > 0 and rep_penalty != 1.0:
                lower = torch.where(last > 0, last / rep_penalty, last * rep_penalty)
                last = torch.where(seen[at], lower, last)
            if temperature <= 0:
                nxt = last.argmax(-1)
            else:
                vals, idx = last.topk(top_k)
                probs = torch.softmax(vals / temperature, -1)
                nxt = idx.gather(1, torch.multinomial(probs, 1, generator=g))[:, 0]
            keep, marks = [], []
            for i, t in zip(live, nxt.tolist()):
                if t in stop_ids:
                    continue
                out[i].append(t)
                seqs[i].append(t)
                keep.append(i)
                if t not in exempt:
                    marks.append((i - start, t))
            if marks:
                r, t = zip(*marks)
                seen[list(r), list(t)] = True
            live = keep
    return out


def boop_replies(m, probes, temperature, seed):
    from boop.bpe2 import END, EOT
    from boop.inference2 import bounded_prompt

    prompts = []
    for p in probes:
        turns = []
        for u, b in p["history"]:
            turns += [("user", u), ("assistant", b)]
        turns.append(("user", p["user"]))
        prompts.append(bounded_prompt(m.tok, turns, m.context, MAX_NEW))
    d = m.model.decoding
    out = generate(m, prompts, temperature, d["top_k"], d["rep_penalty"], m.model.exempt, seed, (END, EOT))
    return [m.tok.decode(o).strip() for o in out]


def gpt1_exempt(m):
    from boop.bpe2 import FUNCTION_WORDS

    out = set()
    for i in range(m.tok.vocab_size):
        w = m.tok.decode([i]).strip().lower()
        if not w or not any(c.isalnum() for c in w) or w in FUNCTION_WORDS:
            out.add(i)
    return out


def gpt1_replies(m, probes, fmt, temperature, seed, exempt):
    built = [FORMATS[fmt](p) for p in probes]
    out = generate(m, [m.encode(t) for t, _ in built], temperature, 15, 1.3, exempt, seed, ())
    replies = []
    for o, (_, stops) in zip(out, built):
        text = m.tok.decode(o)
        for s in stops:
            text = text.split(s)[0]
        replies.append(rejoin(text))
    return replies


def scored(probes, greedy, sampled):
    rows = []
    for i, p in enumerate(probes):
        rows.append(
            {
                "id": f"v3-{i:03d}",
                "category": p["category"],
                "user": p["user"],
                "greedy_reply": greedy[i],
                "sampled_replies": [s[i] for s in sampled],
                "greedy": score.passes(greedy[i], p)[0],
                "sampled": [score.passes(s[i], p)[0] for s in sampled],
            }
        )
    mean, by = score.macro(rows)
    flat = sum(sum(r["sampled"]) / len(r["sampled"]) for r in rows) / len(rows)
    return {
        "macro": mean,
        "per_probe": flat,
        "greedy_macro": score.macro(rows, "greedy")[0],
        "by_category": by,
        "rows": rows,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=["DEV", "TEST"], required=True)
    ap.add_argument("--weights", action="append", default=[], help="label=path of Boop 2 weights")
    ap.add_argument("--tokeniser", default=str(HERE.parents[2] / "models/boop-2/tokenizer.json"))
    ap.add_argument("--gpt1", help="format:temperature; default: every format at 0.3, 0.5 and 0.8")
    ap.add_argument("--temperature", type=float, help="Boop sampling temperature (default: released)")
    ap.add_argument("--no-gpt1", action="store_true")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    probes = getattr(probes_v3, a.set)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    results = {}

    def keep(name, r):
        results[name] = r
        print(
            f"{name:28} macro {r['macro']:.3f}  per probe {r['per_probe']:.3f}  greedy {r['greedy_macro']:.3f}",
            flush=True,
        )
        with open(a.out, "w") as f:
            json.dump(results, f, ensure_ascii=False, indent=1)

    if not a.no_gpt1:
        m = Gpt1(device)
        exempt = gpt1_exempt(m)
        configs = (
            [(a.gpt1.split(":")[0], float(a.gpt1.split(":")[1]))]
            if a.gpt1
            else [(f, t) for f in FORMATS for t in (0.3, 0.5, 0.8)]
        )
        for fmt, t in configs:
            greedy = gpt1_replies(m, probes, fmt, 0.0, 0, exempt)
            sampled = [gpt1_replies(m, probes, fmt, t, s, exempt) for s in SEEDS]
            keep(f"GPT-1 {fmt}:{t}", scored(probes, greedy, sampled))
        del m
        torch.cuda.empty_cache()
    for w in a.weights:
        label, path = w.split("=", 1)
        m = Boop(path, a.tokeniser, device)
        t = m.model.decoding["temperature"] if a.temperature is None else a.temperature
        greedy = boop_replies(m, probes, 0.0, 0)
        sampled = [boop_replies(m, probes, t, s) for s in SEEDS]
        keep(label, scored(probes, greedy, sampled))
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
