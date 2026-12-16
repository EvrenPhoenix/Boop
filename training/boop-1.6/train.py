"""
Boop-1.6 trainer: continued training of Boop-1.5's released weights on dataset v5, in phases.

    python training/boop-1.6/train.py --init-from models/boop-1.5/boop-1.5.pt --out runs/boop-1.6
    python training/boop-1.6/train.py --resume runs/boop-1.6/latest.pt          # after an interruption

The architecture, tokeniser and parameter count are Boop-1.5's, unchanged. One cosine learning-rate
schedule runs across four phases that differ only in how often each kind of conversation is drawn
(dataset v5 tags every conversation with the skills it practises):

1. comprehension: intent, emotion, negation, identity and everyday questions weighted up;
2. context and copying: names, details, corrections, copying, reasoning and sums weighted up;
3. general refinement: every skill at its natural share;
4. personality and consolidation: natural shares with Boop-1.5's retained conversations doubled,
   at the low end of the learning rate.

Loss covers Boop's replies only (user lines and the "Boop:" prefix are context). Every EVAL_EVERY
steps the trainer measures validation loss on dataset v5's validation split (reserved names, words
and sums), Boop-1.5's own validation split as a forgetting check, and dev.json's behaviour checks
with greedy replies. It writes latest.pt (fully resumable: weights, optimiser, random states, data
position and history) and keeps a copy of the state at the end of each phase. The final probes in
evaluations/boop-1.6 are never read here.
"""

import argparse
import hashlib
import json
import math
import random
import resource
import time
from collections import defaultdict
from pathlib import Path

import torch

from boop.paths import guard_not_in_models, repo_root
from boop.reference import generate
from boop.rotary import RotaryBoop, RotaryConfig
from boop.inference import chat_prompt
from boop.tokeniser import CharTokeniser

ROOT = repo_root()
DATA = ROOT / "datasets/boop-1.6/v5"
TOKENISER = ROOT / "models/boop-1.5/tokenizer.json"
V4_VAL = ROOT / "datasets/boop-1.5/v4/boop_dataset.txt"
SEED = 1616
TOKENS_PER_BATCH = 4096
EVAL_EVERY = 500
PHASES = [  # (name, share of all steps, mixture weights by tag; unlisted tags weigh 1)
    ("comprehension", 0.25, dict(social=2, emotion=2, negation=2, self=2, fact=2, creative=1.5, missing=2, retained_v4=1)),
    ("context and copying", 0.30, dict(name=2, name_unknown=2, user_called_boop=2, user_is_evren=2, detail=2, copy=2, reasoning=2, arith=2, count=1.5)),
    ("general refinement", 0.30, dict()),
    ("personality and consolidation", 0.15, dict(retained_v4=2, social=1.5, creative=1.5, self=1.5)),
]


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def encode(dialogue, tok):
    """Input ids and targets for one conversation; only Boop's replies (after 'Boop:') are targets."""
    ids, labels = [], []
    prefix = len(tok.encode("Boop:"))
    for line in dialogue.splitlines():
        row = tok.encode(line + "\n")
        skip = prefix if line.startswith("Boop:") else len(row)
        ids.extend(row)
        labels.extend([-100] * skip + row[skip:])
    return ids[:-1], labels[1:]


def bucket_width(n):
    for w in (32, 48, 64, 96, 128, 160, 192, 256, 320, 384, 448, 512):
        if n <= w:
            return w
    raise ValueError(n)


class Data:
    """Conversations grouped by padded length, sampled with per-phase weights."""

    def __init__(self, tok, path, tags_path=None):
        convs = path.read_text(encoding="utf-8").strip().split("\n\n")
        tags = tags_path.read_text().strip().split("\n") if tags_path else ["all"] * len(convs)
        assert len(tags) == len(convs)
        self.x, self.y, self.width, self.tags = [], [], [], []
        for c, t in zip(convs, tags):
            x, y = encode(c, tok)
            assert len(x) <= 512, len(x)
            self.x.append(x)
            self.y.append(y)
            self.width.append(bucket_width(len(x)))
            self.tags.append(t.split(","))
        self.by_width = defaultdict(list)
        for i, w in enumerate(self.width):
            self.by_width[w].append(i)

    def weights(self, mixture):
        return [max(mixture.get(t, 1.0) for t in tags) for tags in self.tags]

    def batch(self, rng, weights_by_width, widths, width_weights):
        w = rng.choices(widths, width_weights)[0]
        n = max(1, TOKENS_PER_BATCH // w)
        pool, pw = weights_by_width[w]
        idx = rng.choices(pool, pw, k=n)
        x = torch.zeros((n, w), dtype=torch.long)
        y = torch.full((n, w), -100, dtype=torch.long)
        for r, i in enumerate(idx):
            x[r, :len(self.x[i])] = torch.tensor(self.x[i])
            y[r, :len(self.y[i])] = torch.tensor(self.y[i])
        return x, y, sum(len(self.x[i]) for i in idx)

    def plan(self, mixture):
        """Per width: (indices, weights), and the probability of drawing each width (by weighted tokens)."""
        wts = self.weights(mixture)
        by, widths, ww = {}, [], []
        for w, pool in sorted(self.by_width.items()):
            pw = [wts[i] for i in pool]
            by[w] = (pool, pw)
            widths.append(w)
            # Draw widths in proportion to the weighted number of padded tokens they hold, divided by batch tokens.
            ww.append(sum(pw) * w / TOKENS_PER_BATCH)
        return by, widths, ww


@torch.no_grad()
def val_loss(model, data, limit=None):
    model.eval()
    total = n = 0
    order = sorted(range(len(data.x)), key=lambda i: data.width[i])[:limit] if limit else range(len(data.x))
    groups = defaultdict(list)
    for i in order:
        groups[data.width[i]].append(i)
    for w, idx in groups.items():
        for k in range(0, len(idx), max(1, 8192 // w)):
            chunk = idx[k:k + max(1, 8192 // w)]
            x = torch.zeros((len(chunk), w), dtype=torch.long)
            y = torch.full((len(chunk), w), -100, dtype=torch.long)
            for r, i in enumerate(chunk):
                x[r, :len(data.x[i])] = torch.tensor(data.x[i])
                y[r, :len(data.y[i])] = torch.tensor(data.y[i])
            logits, _ = model(x)
            total += torch.nn.functional.cross_entropy(logits.flatten(0, 1), y.flatten(), reduction="sum", ignore_index=-100).item()
            n += int((y != -100).sum())
    model.train()
    return total / n


@torch.no_grad()
def dev_score(model, tok, checks):
    model.eval()
    passed, replies = 0, []
    for c in checks:
        reply = generate(model, tok, chat_prompt(c["history"], c["user"]), 200, 0, 15, 1).strip()
        ok = all(e.lower() in reply.lower() for e in c["expect"]) and not any(f.lower() in reply.lower() for f in c["forbid"])
        # Exact copies: the expected value must not run on into extra letters or digits.
        for e in c["expect"]:
            i = reply.lower().find(e.lower())
            if i >= 0 and i + len(e) < len(reply) and reply[i + len(e)].isalnum() and e.isalnum():
                ok = False
        passed += ok
        replies.append(reply)
    model.train()
    return passed / len(checks), replies


def save(path, state):
    tmp = path.with_suffix(".tmp")
    torch.save(state, tmp)
    loaded = torch.load(tmp, weights_only=False)
    assert loaded["step"] == state["step"]
    tmp.replace(path)
    path.with_suffix(".sha256").write_text(digest(path) + "  " + path.name + "\n")


def lr_at(step, total, peak, floor, warmup):
    if step < warmup:
        return peak * (step + 1) / warmup
    progress = (step - warmup) / max(1, total - warmup)
    return floor + 0.5 * (peak - floor) * (1 + math.cos(math.pi * progress))


def phase_of(step, total):
    edge = 0
    for i, (name, share, mix) in enumerate(PHASES):
        edge += share * total
        if step < round(edge) or i == len(PHASES) - 1:
            return i
    return len(PHASES) - 1


def phase_end(i, total):
    return round(sum(s for _, s, _ in PHASES[:i + 1]) * total)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--init-from", type=Path, help="Boop-1.5 weights or checkpoint to start from")
    ap.add_argument("--resume", type=Path)
    ap.add_argument("--out", default="runs/boop-1.6")
    ap.add_argument("--steps", type=int, default=16000)
    ap.add_argument("--peak-lr", type=float, default=6e-4)
    ap.add_argument("--floor-lr", type=float, default=3e-5)
    ap.add_argument("--warmup", type=int, default=300)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--stop-after", type=int, help="stop (resumably) after this step")
    args = ap.parse_args()
    if bool(args.init_from) == bool(args.resume):
        ap.error("Boop-1.6 continues Boop-1.5: pass exactly one of --init-from or --resume.")
    out = guard_not_in_models(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if args.init_from and (out / "latest.pt").exists():
        ap.error(f"{out}/latest.pt exists: use --resume, or choose another --out")
    torch.set_num_threads(args.threads)
    tok = CharTokeniser.load(TOKENISER)
    files = {f: digest(DATA / f) for f in ["train.txt", "train_tags.txt", "val.txt", "dev.json"]}
    files["tokenizer.json"] = digest(TOKENISER)
    train = Data(tok, DATA / "train.txt", DATA / "train_tags.txt")
    val = Data(tok, DATA / "val.txt")
    v4_convs = V4_VAL.read_text(encoding="utf-8").strip().split("\n\n")[17421:]
    v4_path = out / "v4_val.txt"
    v4_path.write_text("\n\n".join(v4_convs) + "\n", encoding="utf-8")
    v4val = Data(tok, v4_path)
    checks = json.loads((DATA / "dev.json").read_text())

    cfg = RotaryConfig()
    model = RotaryBoop(cfg)
    decay = [p for p in model.parameters() if p.dim() == 2]
    no_decay = [p for p in model.parameters() if p.dim() != 2]
    opt = torch.optim.AdamW([dict(params=decay, weight_decay=0.05), dict(params=no_decay, weight_decay=0.0)],
                            lr=args.peak_lr, betas=(0.9, 0.98), fused=True)
    rng = random.Random(SEED)
    torch.manual_seed(SEED)
    state = dict(step=0, history=[], tokens=0, targets=0, positions=0, seconds=0.0, phase_states={})
    if args.resume:
        ck = torch.load(args.resume, weights_only=False)
        assert ck["data"] == files, "training data changed since this checkpoint"
        model.load_state_dict(ck["model"])
        opt.load_state_dict(ck["optimizer"])
        rng.setstate(ck["python_rng"])
        torch.set_rng_state(ck["torch_rng"])
        for k in state:
            state[k] = ck[k]
        steps = ck["steps"]
        init = ck["init"]
        hp = ck["hyper"]
        if args.steps != steps:
            print(f"resuming with the original schedule of {steps} steps")
    else:
        src = torch.load(args.init_from, weights_only=False)
        assert src["config"].get("architecture") == "rotary-pointer" and src["config"] == cfg.to_dict(), "not Boop-1.5's architecture"
        model.load_state_dict(src["model"])
        steps = args.steps
        init = dict(file=str(args.init_from), sha256=digest(args.init_from))
        hp = dict(peak_lr=args.peak_lr, floor_lr=args.floor_lr, warmup=args.warmup, tokens_per_batch=TOKENS_PER_BATCH, seed=SEED)
    print(f"{model.num_params():,} parameters; init {init}; {len(train.x):,} training conversations; {steps} steps", flush=True)

    plans = {}
    t0, base = time.monotonic(), state["seconds"]
    losses = []

    def elapsed():
        return base + time.monotonic() - t0

    def evaluate_and_save(final_of_phase=None):
        v = val_loss(model, val)
        v4 = val_loss(model, v4val)
        dev, replies = dev_score(model, tok, checks)
        row = dict(step=state["step"], phase=PHASES[phase_of(max(0, state["step"] - 1), steps)][0],
                   train=sum(losses) / len(losses) if losses else None, val=v, v4_val=v4, dev=dev,
                   lr=lr_at(state["step"], steps, hp["peak_lr"], hp["floor_lr"], hp["warmup"]),
                   tokens=state["tokens"], targets=state["targets"], positions=state["positions"],
                   seconds=elapsed(), peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        state["history"].append(row)
        print(json.dumps(row), flush=True)
        (out / "log.json").write_text(json.dumps(state["history"], indent=1) + "\n")
        (out / f"dev-{state['step']:05d}.json").write_text(json.dumps(replies, indent=0) + "\n")
        ck = dict(model=model.state_dict(), config=cfg.to_dict(), optimizer=opt.state_dict(), python_rng=rng.getstate(),
                  torch_rng=torch.get_rng_state(), data=files, steps=steps, init=init, hyper=hp, **state)
        ck["seconds"] = state["seconds"] = row["seconds"]
        save(out / "latest.pt", ck)
        if final_of_phase is not None:
            save(out / f"phase{final_of_phase + 1}-step{state['step']}.pt", ck)

    if state["step"] == 0:
        evaluate_and_save()
    while state["step"] < steps:
        p = phase_of(state["step"], steps)
        if p not in plans:
            plans = {p: train.plan(PHASES[p][2])}
            print(f"phase {p + 1}: {PHASES[p][0]} (until step {phase_end(p, steps)})", flush=True)
        by, widths, ww = plans[p]
        lr = lr_at(state["step"], steps, hp["peak_lr"], hp["floor_lr"], hp["warmup"])
        for g in opt.param_groups:
            g["lr"] = lr
        x, y, real = train.batch(rng, by, widths, ww)
        opt.zero_grad(set_to_none=True)
        _, loss = model(x, y)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
        opt.step()
        losses.append(loss.item())
        state["step"] += 1
        state["positions"] += x.numel()
        state["targets"] += int((y != -100).sum())
        state["tokens"] += real
        end_of_phase = state["step"] == phase_end(p, steps)
        if state["step"] % EVAL_EVERY == 0 or end_of_phase or state["step"] == steps or state["step"] == args.stop_after:
            evaluate_and_save(final_of_phase=p if end_of_phase else None)
            losses = []
            if state["step"] == args.stop_after:
                print("stopped after step", state["step"], "(resume with --resume)", flush=True)
                return
    print("done", flush=True)


if __name__ == "__main__":
    main()
