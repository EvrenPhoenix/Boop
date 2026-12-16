"""Record the frozen 71-prompt suite, with no training or scoring side effects."""

import argparse, json, time, re, math, statistics, resource
from pathlib import Path
import torch
from boop.inference import load_boop, chat_prompt
from boop.reference import generate
from boop.paths import guard_not_in_models, model_config
from check_split import DATA, check, cases

MODELS = ["boop-1", "boop-1.1", "boop-1.5"]


@torch.no_grad()
def validation(model, tok):
    total = ntokens = nbytes = 0
    for conversation in (DATA / "val.txt").read_text().strip().split("\n\n"):
        ids, labels = [], []
        for line in conversation.splitlines():
            row = tok.encode(line + "\n")
            bot = line.startswith("Boop:")
            n = len(tok.encode("Boop:")) if bot else len(row)
            ids.extend(row)
            labels.extend([-100] * n + row[n:])
            if bot:
                nbytes += len((line[5:] + "\n").encode())
        assert len(ids) - 1 <= model.cfg.block_size
        count = sum(y != -100 for y in labels)
        logits, _ = model(torch.tensor([ids[:-1]]))
        total += torch.nn.functional.cross_entropy(
            logits[0], torch.tensor(labels[1:]), reduction="sum"
        ).item()
        ntokens += count
    return dict(
        target_bytes=nbytes,
        target_tokens=ntokens,
        nats_per_token=total / ntokens,
        bits_per_byte=total / nbytes / math.log(2),
    )


@torch.no_grad()
def measure(model, tok):
    prompt = chat_prompt([], "who made you?")
    timings = []
    for _ in range(6):
        start = time.perf_counter()
        text = generate(model, tok, prompt, temperature=0, max_new_chars=96, stop_at_newline=False)
        timings.append(time.perf_counter() - start)
    return dict(
        chars_per_second=len(text) / statistics.median(timings[1:]),
        seconds=timings[1:],
        peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model", choices=MODELS)
    p.add_argument("--out", default="runs/compare")
    p.add_argument("--bench", action="store_true")
    args = p.parse_args()
    out = guard_not_in_models(args.out)
    out.mkdir(parents=True, exist_ok=True)
    m, t = load_boop(args.model, threads=1)
    if args.bench:
        print(json.dumps(measure(m, t)))
        return
    check()
    scores = validation(m, t)
    print(args.model, scores, flush=True)
    results = []
    for i, (category, history, user, target) in enumerate(cases()):
        prompt = chat_prompt(history, user)
        samples = []
        for j in range(4):
            temp = 0 if j == 0 else 0.7
            seed = 15000 + 10 * i + j
            text = generate(m, t, prompt, temperature=temp, top_k=15, seed=seed, max_new_chars=240)
            samples.append(dict(temperature=temp, seed=seed, text=text))
        results.append(dict(category=category, prompt=prompt, target=target, samples=samples))
    data = dict(
        model=args.model,
        sha256=model_config(args.model)["weights"]["sha256"],
        validation=scores,
        results=results,
    )
    (out / f"{args.model}.json").write_text(json.dumps(data, indent=1) + "\n")


if __name__ == "__main__":
    main()
