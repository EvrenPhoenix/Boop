"""
Quick CPU benchmark: time real forward + backward + optimiser steps for the
Boop-1 model at a few batch sizes and thread counts, then suggest a budget.

    python benchmarks/cpu_training.py --minutes 35     # -> runs/benchmark.json
"""

import argparse
import json
import os
import time

import torch

import sys
from pathlib import Path

try:
    import boop  # noqa: F401
except ImportError:  # allow running from a checkout without `pip install -e .`
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from boop.model import Boop, BoopConfig  # noqa: E402


def time_steps(batch, threads, steps=8, warmup=2):
    torch.set_num_threads(threads)
    torch.manual_seed(0)
    cfg = BoopConfig()
    model = Boop(cfg)
    model.train()
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3)
    x = torch.randint(0, cfg.vocab_size, (batch, cfg.block_size))
    y = torch.randint(0, cfg.vocab_size, (batch, cfg.block_size))
    for i in range(warmup + steps):
        if i == warmup:
            t0 = time.perf_counter()
        _, loss = model(x, y)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
    dt = (time.perf_counter() - t0) / steps
    return dt, batch * cfg.block_size / dt, model.num_params()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=float, default=35, help="wall-clock training budget to plan for")
    args = ap.parse_args()

    results = []
    n_params = None
    for threads in (2, 4):
        for batch in (16, 32, 64):
            dt, tps, n_params = time_steps(batch, threads)
            results.append({"threads": threads, "batch": batch, "sec_per_step": round(dt, 4),
                            "tokens_per_sec": round(tps)})
            print(f"threads={threads} batch={batch:3d}  {dt*1000:7.1f} ms/step  {tps:9,.0f} chars/s")

    best = max(results, key=lambda r: r["tokens_per_sec"])
    # Assume ~15% overhead for evaluation, logging and checkpointing
    budget_s = args.minutes * 60 * 0.85
    iters = int(budget_s / best["sec_per_step"])
    plan = {"params": n_params, "cpu_threads_available": os.cpu_count(), "results": results,
            "best": best, "budget_minutes": args.minutes, "suggested_max_iters": iters,
            "suggested_tokens": iters * best["batch"] * BoopConfig().block_size}
    print(f"\nModel parameters: {n_params:,}")
    print(f"Fastest: {best}")
    print(f"For a {args.minutes:.0f}-minute budget: about {iters:,} steps at batch {best['batch']} "
          f"(~{plan['suggested_tokens']/1e6:.1f}M characters seen)")
    out = Path(__file__).resolve().parents[1] / "runs" / "benchmark.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"saved {out}")
    with open(out, "w") as f:
        json.dump(plan, f, indent=2)


if __name__ == "__main__":
    main()
