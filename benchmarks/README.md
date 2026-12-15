# Benchmarks

| Benchmark | Command | Result |
|---|---|---|
| CPU training throughput (used to plan Boop-1's training budget) | `python benchmarks/cpu_training.py` | [`results/boop-1-cpu-training.json`](results/boop-1-cpu-training.json) |
| Browser inference speed (Chromium, Boop's TypeScript engine) | `cd web && npm run bench -- --out ../benchmarks/results/boop-1-browser-inference.json` | [`results/boop-1-browser-inference.json`](results/boop-1-browser-inference.json) |

Both were measured on the machine that trained Boop-1: a 4-core Intel Xeon at 2.30 GHz with no GPU.

**Training.** About 12,500 to 13,300 characters a second on 4 threads, at 32 sequences × 256
characters per step.

**Browser inference** (headless Chromium, one core, float32, 15 December 2026):

| | Time | Speed |
|---|---|---|
| One new character with the key/value cache | 2.3 ms | about 430 characters a second |
| Reading a full 256-character prompt | 0.58 s | |
| One new character by recomputing the whole window (no cache) | about 0.58 s | about 1.7 characters a second (estimate) |

The cache makes generation about 250 times faster than recomputing the window, which is why the web
app uses its own engine rather than a plain ONNX export ([details](../docs/browser-inference.md)).
Phone speed has not been measured yet; expect it to be slower than this desktop CPU.
Results vary with the machine, browser and load.
