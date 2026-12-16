# Training Boop-1.5

The released checkpoint descends from 1,700 base updates and 500 refinement updates. The trainers executed 3,900 updates including the discarded tails. The selected model had 1,383,496 non-padding input tokens, 761,514 supervised reply tokens and 1,589,928 positions including padding.

![Selected training path, cross-entropy over updates](logs/loss.png)

| Run | Updates executed | Best validation step | Best nats per reply token | Elapsed |
|---|---:|---:|---:|---:|
| [Base, random start](logs/base.json) | 1–2,400 | 1,700 | 0.39717 | 1,003.09 s |
| [Refinement, restart from 1,700](logs/refine.json) | 1,701–3,200 | 2,200 | 0.21205 | 473.20 s |
| [Selected path](logs/selected.json) | 1–2,200 | 2,200 | 0.21205 | 954.73 s |

The second log includes the shared prefix. Wall time across the two main runs was 1,476.28 s (24 min 36 s), excluding setup, benchmarks and separate verification runs. It includes validation, background CPU contention, a short pause during the resume check and previous checkpoint writes. Times end at validation before the last write. The complete experiment processed 2,467,840 non-padding input tokens (about 1,672/s). The selected path took 15 min 55 s by the same convention.

## Hardware and benchmark

Codex Cloud, AMD EPYC 7763 under KVM, three visible vCPUs with a two-CPU quota, 8 GiB memory limit and about 7.5 GiB disk free initially. No GPU, Camber or purchased compute. Python 3.12.14, PyTorch 2.8.0+cpu, float32 and two Torch threads. Peak RSS across the main runs was 613,660 KiB. Some of the first run overlapped the baseline evaluation. Simultaneous replay caused contention and individual threads were pinned to distinct vCPUs during recovery. The refinement run used default scheduling.

[Benchmark](benchmark.txt) before training, two warm-up and seven measured AdamW updates per shape with random inputs and 1,024 positions per batch. Lengths 64, 128 and 512 reached 2,903, 2,375 and 1,710 tokens/s. Peak benchmark RSS was 572,388 KiB. This supported a 512-token limit and a planning estimate around 25 minutes for 3.2M positions before validation. Actual throughput includes shorter variable-size batches, validation and interruptions.

## Recipe and checkpoint selection

Seed 1515, AdamW (0.9, 0.98), fused CPU implementation, 0.05 weight decay on matrices, global gradient norm clipped at 1.0. Each batch draws a length bucket proportional to its number of examples divided by batch size, then samples with replacement. Sequences up to 128 tokens round up to multiples of eight, then to 192 or 512. Batch size is floor(768 / bucket width). The model sees complete dialogues. Padding, user lines and bot prefixes are masked. Loss covers the text following each bot prefix through the newline. Training loss is an unweighted mean of update losses over the preceding 100 steps. Validation uses the token-weighted mean on all 86 validation dialogues.

The base schedule warms up over 160 steps to 0.0013, then decays by cosine towards 0.00007 over a planned 4,800 updates. Seven successive validations without improvement stopped it at 2,400. On development examples the early model substituted names, and even the best base checkpoint often ignored intent when a user included distracting detail. For example, “Hi from the seaside!” got “I'm not sure. That's more than this little AI knows.”

Refinement restored the best base model, optimiser and random states, mixed contextual prompts with the original buckets, and restarted cosine decay from 0.0005 towards 0.00004 over 1,800 planned updates. Validation every 100 steps, patience ten. The last checkpoint at 3,200 had a lower recent training loss (0.24633) and a worse validation loss (0.30591) than the selected checkpoint (0.33572 training, 0.21205 validation).

Because slot tasks dominate validation, we also compared the base best, refinement best and refinement last using 60% conversational, 30% slot and 10% arithmetic cross-entropy. We chose these weights during development before the final test. [Selection results](logs/selection.json) favoured step 2,200 on both measures. Step 3,200 did better on conversational loss alone. None of the loss measures establishes real-world understanding.

## Reproduction

From the repository root on Linux with Python 3.12, use a fresh virtual environment. Results may differ with hardware, kernels or versions.

```bash
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -e '.[dev]'
python datasets/boop-1.5/v4/build_dataset.py
python datasets/boop-1.5/v4/refine.py
(cd datasets/boop-1.5 && sha256sum -c SHA256SUMS.txt)
python training/boop-1.5/bench.py
python training/boop-1.5/train.py
python training/boop-1.5/train.py --refine-from runs/boop-1.5/best.pt --steps 3500 --out runs/refine
python training/boop-1.5/select_checkpoint.py runs/boop-1.5/best.pt runs/refine/best.pt runs/refine/latest.pt
python training/boop-1.5/plot_loss.py runs/refine/log.json runs/loss.png
```

A run writes best and latest checkpoints through a temporary file and reloads each before replacement. Each contains weights, optimiser state, configuration, random states, step, schedule length and phase boundary, validation and patience state, input hashes and history. Check the adjacent SHA-256 before resuming. Use the original planned step count. For a local interruption add `--resume runs/boop-1.5/latest.pt` to the base run, or replace `--refine-from runs/boop-1.5/best.pt` with `--resume runs/refine/latest.pt` during refinement.

To continue from the published checkpoint in a new directory, run

```bash
python scripts/download_assets.py boop-1.5
python training/boop-1.5/train.py --resume models/boop-1.5/checkpoints/boop-1.5-checkpoint-step2200.pt --steps 3500 --out runs/continued
```

Add `--stop-after 2201` for one update. Replaying base updates 1,001–1,100 from the saved state reproduced all model and optimiser tensors and both random states exactly on this CPU. The [base checkpoint](https://github.com/EvrenPhoenix/Boop/tree/assets/boop-1.5/progress) is archived separately.
