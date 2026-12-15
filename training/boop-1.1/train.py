"""
Train Boop-1.1: continue Boop-1 from its released step-7,499 checkpoint on dataset v3.

    python training/boop-1.1/train.py --init-from models/boop-1/checkpoints/boop-1-checkpoint-step7499.pt
    python training/boop-1.1/train.py --resume                    # carry on after a stop or time limit

What differs from the Boop-1 recipe (training/boop-1/train.py):

* --init-from starts a new run from a checkpoint: its weights and AdamW moments are
  loaded, and this run's own step count, warm-up and cosine schedule start at 0.
* --loss-on boop (the default) scores only the characters Boop writes: the text
  after each 'Boop:' up to and including the line break that ends the reply. User
  lines are still read as context but are not predicted. --loss-on all is Boop-1's way.
* Evaluation logs three numbers: masked and full loss on the v3 validation split,
  and full loss on Boop-1's own (v2) validation split, to watch for forgetting.

The architecture is unchanged: Boop-1.1 has exactly Boop-1's 1,036,672 parameters.
Nothing is ever written inside models/. Checkpoints go to <out-dir>/ckpt_latest.pt
every --ckpt-every steps and when a --max-minutes budget runs out.
"""

import argparse
import csv
import math
import os
import sys
import time
from pathlib import Path

import torch
import torch.nn.functional as F

try:
    import boop  # noqa: F401
except ImportError:  # allow running from a checkout without `pip install -e .`
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from boop.model import Boop, BoopConfig  # noqa: E402
from boop.paths import guard_not_in_models, repo_root  # noqa: E402
from boop.tokeniser import CharTokeniser  # noqa: E402

REPO = repo_root()


def get_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--init-from", default=None, metavar="CHECKPOINT",
                    help="start a new run from this checkpoint's weights and optimiser state")
    ap.add_argument("--resume", nargs="?", const="latest", default=None, metavar="CHECKPOINT",
                    help="resume this run from <out-dir>/ckpt_latest.pt, or from the checkpoint given")
    ap.add_argument("--max-iters", type=int, default=12000, help="total steps in this run")
    ap.add_argument("--max-minutes", type=float, default=0, help="stop (and checkpoint) after this long; 0 = no limit")
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--min-lr", type=float, default=5e-5)
    ap.add_argument("--warmup", type=int, default=200)
    ap.add_argument("--weight-decay", type=float, default=0.05)
    ap.add_argument("--grad-clip", type=float, default=1.0)
    ap.add_argument("--loss-on", choices=["boop", "all"], default="boop")
    ap.add_argument("--eval-every", type=int, default=250)
    ap.add_argument("--eval-batches", type=int, default=20)
    ap.add_argument("--ckpt-every", type=int, default=250)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--seed", type=int, default=1111)
    ap.add_argument("--data-dir", default=str(REPO / "datasets" / "boop-1.1" / "v3"))
    ap.add_argument("--retention-val", default=str(REPO / "datasets" / "boop-1" / "v2" / "val.txt"),
                    help="Boop-1's validation split, to measure forgetting ('' to skip)")
    ap.add_argument("--retention-renamed", default=str(REPO / "datasets" / "boop-1.1" / "v3" / "retention_val.txt"),
                    help="the same split with Boop-1.1's rename applied (written by the v3 builder); "
                         "Boop's lines in it are the like-for-like forgetting measure ('' to skip)")
    ap.add_argument("--out-dir", default=str(REPO / "runs" / "boop-1.1"))
    args = ap.parse_args()
    if not args.init_from and not args.resume:
        ap.error("Boop-1.1 continues Boop-1: pass --init-from CHECKPOINT (or --resume).")
    return args


def lr_at(it, args):
    if it < args.warmup:
        return args.lr * (it + 1) / args.warmup
    ratio = min(1.0, (it - args.warmup) / max(1, args.max_iters - args.warmup))
    return args.min_lr + 0.5 * (1 + math.cos(math.pi * ratio)) * (args.lr - args.min_lr)


def load_text(path):
    if not os.path.exists(path):
        raise SystemExit(f"{path} not found. Generate it first, e.g. python datasets/boop-1.1/v3/build_dataset.py")
    with open(path, encoding="utf-8") as f:
        return f.read()


def boop_mask(text):
    """1 for every character Boop writes (after 'Boop:' through the closing line break), else 0."""
    mask = bytearray(len(text))
    pos = 0
    for line in text.split("\n"):
        end = pos + len(line)
        if line.startswith("Boop:"):
            mask[pos + 5:end + 1] = b"\x01" * (end + 1 - (pos + 5))
        pos = end + 1
    return torch.tensor(list(mask[:len(text)]), dtype=torch.bool)


def make_split(tok, text):
    return torch.tensor(tok.encode(text), dtype=torch.long), boop_mask(text)


def get_batch(split, batch_size, block_size, gen):
    data, mask = split
    ix = torch.randint(len(data) - block_size - 1, (batch_size,), generator=gen)
    x = torch.stack([data[i:i + block_size] for i in ix])
    y = torch.stack([data[i + 1:i + 1 + block_size] for i in ix])
    m = torch.stack([mask[i + 1:i + 1 + block_size] for i in ix])
    return x, y, m


def masked_loss(logits, y, m):
    losses = F.cross_entropy(logits.reshape(-1, logits.size(-1)), y.reshape(-1), reduction="none")
    m = m.reshape(-1).float()
    return (losses * m).sum() / m.sum().clamp(min=1.0)


@torch.no_grad()
def estimate(model, splits, args, block_size):
    model.eval()
    out = {}
    for name, split in splits.items():
        gen = torch.Generator().manual_seed(0)  # the same batches every time
        full, boop_only = [], []
        for _ in range(args.eval_batches):
            x, y, m = get_batch(split, args.batch_size, block_size, gen)
            logits, loss = model(x, y)
            full.append(loss.item())
            boop_only.append(masked_loss(logits, y, m).item())
        out[name] = (sum(full) / len(full), sum(boop_only) / len(boop_only))
    model.train()
    return out


def model_optimiser(model, args):
    decay, no_decay = [], []
    for n, p in model.named_parameters():
        (decay if p.dim() >= 2 and "emb" not in n else no_decay).append(p)
    return torch.optim.AdamW([{"params": decay, "weight_decay": args.weight_decay},
                              {"params": no_decay, "weight_decay": 0.0}], lr=args.lr, betas=(0.9, 0.98))


def save_ckpt(path, model, opt, it, args, cfg, gen, best_val, init_info):
    tmp = path + ".tmp"
    torch.save({"model": model.state_dict(), "optimiser": opt.state_dict(), "iter": it, "config": cfg.to_dict(),
                "args": vars(args), "best_val": best_val, "torch_rng": torch.get_rng_state(),
                "batch_rng": gen.get_state(), "init": init_info}, tmp)
    os.replace(tmp, path)


LOG_HEADER = ["iter", "train_loss", "val_boop_loss", "val_full_loss", "retention_val_loss", "lr", "elapsed_s", "kind",
              "retention_boop_loss"]


def prepare_log_for_resume(path, last_iter):
    """Drop rows logged after the checkpoint (they will be trained again) and bring the header up to date
    (logs from before retention_boop_loss was added get the new column, empty for old rows)."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        rows = [r for r in f.read().split("\n") if r]
    kept = [",".join(LOG_HEADER)] + [r for r in rows[1:] if int(r.split(",")[0]) <= last_iter]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(kept) + "\n")


def main():
    args = get_args()
    torch.set_num_threads(args.threads)
    out_dir = str(guard_not_in_models(args.out_dir))
    os.makedirs(out_dir, exist_ok=True)
    log_path = os.path.join(out_dir, "train_log.csv")
    latest = os.path.join(out_dir, "ckpt_latest.pt")

    tok = CharTokeniser.default()
    tok.save(os.path.join(out_dir, "tokenizer.json"))
    splits = {"train": make_split(tok, load_text(os.path.join(args.data_dir, "train.txt"))),
              "val": make_split(tok, load_text(os.path.join(args.data_dir, "val.txt")))}
    if args.retention_val:
        splits["retention"] = make_split(tok, load_text(args.retention_val))
    if args.retention_renamed and os.path.exists(args.retention_renamed):
        splits["retention_renamed"] = make_split(tok, load_text(args.retention_renamed))
    print(f"train chars: {len(splits['train'][0]):,} (Boop's share {splits['train'][1].float().mean():.1%})  "
          f"val chars: {len(splits['val'][0]):,}", flush=True)

    gen = torch.Generator()
    if args.resume:
        path = latest if args.resume == "latest" else args.resume
        if not os.path.exists(path):
            raise SystemExit(f"cannot resume: {path} does not exist")
        ck = torch.load(path, weights_only=False)
        cfg = BoopConfig(**ck["config"])
        model = Boop(cfg)
        model.load_state_dict(ck["model"])
        opt = model_optimiser(model, args)
        opt.load_state_dict(ck["optimiser"])
        start, best_val, init_info = ck["iter"] + 1, ck["best_val"], ck["init"]
        torch.set_rng_state(ck["torch_rng"])
        gen.set_state(ck["batch_rng"])
        prepare_log_for_resume(log_path, ck["iter"])
        print(f"resumed from step {ck['iter']} ({path})")
    elif args.init_from:
        ck = torch.load(args.init_from, weights_only=False)
        cfg = BoopConfig(**ck["config"])
        model = Boop(cfg)
        model.load_state_dict(ck["model"])
        opt = model_optimiser(model, args)
        if "optimiser" in ck:
            opt.load_state_dict(ck["optimiser"])
        torch.manual_seed(args.seed)
        gen.manual_seed(args.seed)
        start, best_val = 0, float("inf")
        init_info = {"file": os.path.basename(args.init_from), "iter": ck.get("iter")}
        print(f"initialised from {args.init_from} (step {ck.get('iter')})")
        with open(log_path, "w", newline="") as f:
            csv.writer(f).writerow(LOG_HEADER)
    else:
        raise SystemExit("Boop-1.1 continues Boop-1: pass --init-from CHECKPOINT (or --resume).")
    print(f"parameters: {model.num_params():,}  training to step {args.max_iters}  loss on: {args.loss_on}", flush=True)

    model.train()
    t_start = t_prev = time.time()
    running = None
    log_f = open(log_path, "a", newline="")
    log = csv.writer(log_f)
    it = start
    while it < args.max_iters:
        lr = lr_at(it, args)
        for g in opt.param_groups:
            g["lr"] = lr

        if it % args.eval_every == 0 or it == args.max_iters - 1:
            e = estimate(model, splits, args, cfg.block_size)
            ret = e["retention"][0] if "retention" in e else float("nan")
            ret_boop = e["retention_renamed"][1] if "retention_renamed" in e else float("nan")
            log.writerow([it, "", f"{e['val'][1]:.4f}", f"{e['val'][0]:.4f}", f"{ret:.4f}", f"{lr:.6f}",
                          f"{time.time() - t_start:.1f}", "eval", f"{ret_boop:.4f}"])
            log_f.flush()
            print(f"step {it:5d} | val boop {e['val'][1]:.4f} full {e['val'][0]:.4f} | "
                  f"boop-1 val {ret:.4f} (boop {ret_boop:.4f}) | lr {lr:.2e}", flush=True)
            best_val = min(best_val, e["val"][1])

        x, y, m = get_batch(splits["train"], args.batch_size, cfg.block_size, gen)
        logits, full = model(x, y)
        loss = masked_loss(logits, y, m) if args.loss_on == "boop" else full
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), args.grad_clip)
        opt.step()

        running = loss.item() if running is None else 0.95 * running + 0.05 * loss.item()
        if it % 25 == 0:
            now = time.time()
            log.writerow([it, f"{loss.item():.4f}", "", "", "", f"{lr:.6f}", f"{now - t_start:.1f}", "step", ""])
            log_f.flush()
            if it % 100 == 0:
                print(f"step {it:5d} | loss {loss.item():.4f} (smoothed {running:.4f}) | "
                      f"{(now - t_prev):.1f}s", flush=True)
                t_prev = now

        out_of_time = args.max_minutes and (time.time() - t_start) > args.max_minutes * 60
        if (it > 0 and it % args.ckpt_every == 0) or out_of_time:
            save_ckpt(latest, model, opt, it, args, cfg, gen, best_val, init_info)
        if out_of_time:
            print(f"time budget reached at step {it}; checkpoint saved. Resume with --resume", flush=True)
            log_f.close()
            return
        it += 1

    save_ckpt(latest, model, opt, it - 1, args, cfg, gen, best_val, init_info)
    final = os.path.join(out_dir, "final.pt")
    torch.save({"model": model.state_dict(), "config": cfg.to_dict(), "iter": it - 1}, final)
    log_f.close()
    print(f"training complete: step {it - 1}; weights at {final}", flush=True)


if __name__ == "__main__":
    main()
