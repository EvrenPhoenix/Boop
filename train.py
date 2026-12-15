"""
Train Boop-1 from randomly initialised weights.

    python train.py                       # fresh run with defaults
    python train.py --resume              # carry on from checkpoints/ckpt_latest.pt
    python train.py --max-iters 6000 --resume   # extend a finished run

Checkpoints are written every --ckpt-every steps (and when training stops) to
checkpoints/ckpt_latest.pt, which holds the model, optimiser, step and RNG state
so that training can resume exactly where it stopped. The final weights alone
are saved to checkpoints/boop1.pt.
"""

import argparse
import csv
import math
import os
import time

import torch

from boop.model import Boop, BoopConfig
from boop.tokeniser import CharTokeniser

ROOT = os.path.dirname(os.path.abspath(__file__))
CKPT_DIR = os.path.join(ROOT, "checkpoints")
LOG_PATH = os.path.join(ROOT, "logs", "train_log.csv")


def get_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-iters", type=int, default=None,
                    help="total steps to train to (default 4500; with --resume, the checkpoint's own target)")
    ap.add_argument("--max-minutes", type=float, default=0, help="stop (and checkpoint) after this long; 0 = no limit")
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--lr", type=float, default=2e-3)
    ap.add_argument("--min-lr", type=float, default=1e-4)
    ap.add_argument("--warmup", type=int, default=150)
    ap.add_argument("--weight-decay", type=float, default=0.05)
    ap.add_argument("--grad-clip", type=float, default=1.0)
    ap.add_argument("--eval-every", type=int, default=150)
    ap.add_argument("--eval-batches", type=int, default=20)
    ap.add_argument("--ckpt-every", type=int, default=250)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--seed", type=int, default=1337)
    ap.add_argument("--resume", action="store_true")
    return ap.parse_args()


def lr_at(it, args):
    """Linear warm-up followed by cosine decay to min_lr."""
    if it < args.warmup:
        return args.lr * (it + 1) / args.warmup
    if it >= args.max_iters:
        return args.min_lr
    ratio = (it - args.warmup) / max(1, args.max_iters - args.warmup)
    return args.min_lr + 0.5 * (1 + math.cos(math.pi * ratio)) * (args.lr - args.min_lr)


def load_split(tok, name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return torch.tensor(tok.encode(f.read()), dtype=torch.long)


def get_batch(data, batch_size, block_size, gen):
    ix = torch.randint(len(data) - block_size - 1, (batch_size,), generator=gen)
    x = torch.stack([data[i:i + block_size] for i in ix])
    y = torch.stack([data[i + 1:i + 1 + block_size] for i in ix])
    return x, y


@torch.no_grad()
def estimate_loss(model, splits, args, block_size):
    model.eval()
    gen = torch.Generator().manual_seed(0)  # same batches every time so curves are comparable
    out = {}
    for name, data in splits.items():
        losses = [model(*get_batch(data, args.batch_size, block_size, gen))[1].item()
                  for _ in range(args.eval_batches)]
        out[name] = sum(losses) / len(losses)
    model.train()
    return out


def save_ckpt(path, model, opt, it, args, cfg, gen, best_val):
    tmp = path + ".tmp"
    torch.save({
        "model": model.state_dict(), "optimiser": opt.state_dict(), "iter": it,
        "config": cfg.to_dict(), "args": vars(args), "best_val": best_val,
        "torch_rng": torch.get_rng_state(), "batch_rng": gen.get_state(),
    }, tmp)
    os.replace(tmp, path)  # atomic, so an interrupted save never corrupts the checkpoint


def main():
    args = get_args()
    torch.set_num_threads(args.threads)
    os.makedirs(CKPT_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

    tok = CharTokeniser.default()
    tok.save(os.path.join(ROOT, "tokeniser.json"))
    train_data, val_data = load_split(tok, "train.txt"), load_split(tok, "val.txt")
    print(f"train chars: {len(train_data):,}  val chars: {len(val_data):,}  vocab: {tok.vocab_size}")

    latest = os.path.join(CKPT_DIR, "ckpt_latest.pt")
    gen = torch.Generator()
    if args.resume and os.path.exists(latest):
        ck = torch.load(latest, weights_only=False)
        if args.max_iters is None:
            args.max_iters = ck["args"]["max_iters"]
        cfg = BoopConfig(**ck["config"])
        model = Boop(cfg)
        model.load_state_dict(ck["model"])
        opt = model_optimiser(model, args)
        opt.load_state_dict(ck["optimiser"])
        start_iter = ck["iter"] + 1
        best_val = ck.get("best_val", float("inf"))
        torch.set_rng_state(ck["torch_rng"])
        gen.set_state(ck["batch_rng"])
        print(f"resumed from step {ck['iter']}")
    else:
        if args.max_iters is None:
            args.max_iters = 4500
        torch.manual_seed(args.seed)
        gen.manual_seed(args.seed)
        cfg = BoopConfig(vocab_size=tok.vocab_size)
        model = Boop(cfg)
        opt = model_optimiser(model, args)
        start_iter, best_val = 0, float("inf")
        with open(LOG_PATH, "w", newline="") as f:
            csv.writer(f).writerow(["iter", "train_loss", "val_loss", "lr", "elapsed_s", "kind"])
    print(f"parameters: {model.num_params():,}  training to step {args.max_iters}")
    if start_iter >= args.max_iters:
        print(f"already trained to step {start_iter - 1}; pass a larger --max-iters to keep going")
        return

    model.train()
    t_start = time.time()
    t_prev = t_start
    running = None
    log_f = open(LOG_PATH, "a", newline="")
    log = csv.writer(log_f)
    it = start_iter
    while it < args.max_iters:
        lr = lr_at(it, args)
        for g in opt.param_groups:
            g["lr"] = lr

        if it % args.eval_every == 0 or it == args.max_iters - 1:
            losses = estimate_loss(model, {"train": train_data, "val": val_data}, args, cfg.block_size)
            log.writerow([it, f"{losses['train']:.4f}", f"{losses['val']:.4f}", f"{lr:.6f}",
                          f"{time.time() - t_start:.1f}", "eval"])
            log_f.flush()
            print(f"step {it:5d} | eval train {losses['train']:.4f} val {losses['val']:.4f} | lr {lr:.2e}", flush=True)
            if losses["val"] < best_val:
                best_val = losses["val"]

        x, y = get_batch(train_data, args.batch_size, cfg.block_size, gen)
        _, loss = model(x, y)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), args.grad_clip)
        opt.step()

        running = loss.item() if running is None else 0.95 * running + 0.05 * loss.item()
        if it % 25 == 0:
            now = time.time()
            log.writerow([it, f"{loss.item():.4f}", "", f"{lr:.6f}", f"{now - t_start:.1f}", "step"])
            log_f.flush()
            if it % 50 == 0:
                print(f"step {it:5d} | loss {loss.item():.4f} (smoothed {running:.4f}) | "
                      f"{(now - t_prev):.1f}s since last print", flush=True)
                t_prev = now

        out_of_time = args.max_minutes and (time.time() - t_start) > args.max_minutes * 60
        if (it > 0 and it % args.ckpt_every == 0) or out_of_time:
            save_ckpt(latest, model, opt, it, args, cfg, gen, best_val)
            print(f"checkpoint saved at step {it}", flush=True)
        if out_of_time:
            print("time budget reached; resume later with --resume")
            log_f.close()
            return
        it += 1

    save_ckpt(latest, model, opt, it - 1, args, cfg, gen, best_val)
    torch.save({"model": model.state_dict(), "config": cfg.to_dict(), "iter": it - 1},
               os.path.join(CKPT_DIR, "boop1.pt"))
    log_f.close()
    print(f"training complete: {it} steps in {(time.time() - t_start)/60:.1f} min; weights at checkpoints/boop1.pt")


def model_optimiser(model, args):
    # No weight decay on biases, LayerNorm weights or embeddings
    decay, no_decay = [], []
    for n, p in model.named_parameters():
        (decay if p.dim() >= 2 and "emb" not in n else no_decay).append(p)
    return torch.optim.AdamW([{"params": decay, "weight_decay": args.weight_decay},
                              {"params": no_decay, "weight_decay": 0.0}],
                             lr=args.lr, betas=(0.9, 0.98))


if __name__ == "__main__":
    main()
