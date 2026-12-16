"""
Measure training throughput for Boop-1.6's architecture on this machine before committing to a plan.

    python training/boop-1.6/bench.py > training/boop-1.6/benchmark.txt

Random inputs and targets; two warm-up and five timed AdamW updates per batch shape (width x rows),
covering the length buckets the trainer uses at about 4,096 positions per update.
"""

import os
import platform
import time

import torch

from boop.rotary import RotaryBoop, RotaryConfig

torch.manual_seed(0)
threads = int(os.environ.get("BOOP_THREADS", torch.get_num_threads()))
torch.set_num_threads(threads)
print(f"python {platform.python_version()}, torch {torch.__version__}, {threads} threads, {platform.processor() or platform.machine()}")
m = RotaryBoop(RotaryConfig())
m.train()
opt = torch.optim.AdamW(m.parameters(), lr=1e-4, fused=True)
for T, B in [(64, 64), (128, 32), (192, 21), (256, 16), (512, 8)]:
    x = torch.randint(1, 1024, (B, T))
    y = torch.randint(0, 1024, (B, T))
    for _ in range(2):
        opt.zero_grad()
        m(x, y)[1].backward()
        opt.step()
    n = 5
    t = time.perf_counter()
    for _ in range(n):
        opt.zero_grad()
        m(x, y)[1].backward()
        opt.step()
    dt = (time.perf_counter() - t) / n
    print(f"width {T:3d} x {B:2d} rows: {dt:.3f} s per update, {B * T / dt:,.0f} positions/s", flush=True)
