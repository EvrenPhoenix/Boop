# Training Boop-1.6

Boop-1.6 is Boop-1.5's released weights (SHA-256 `c5514bca…593c`) trained further on [dataset v5](../../datasets/boop-1.6/README.md), with the same architecture, tokeniser and 5,034,369 parameters. Training ran 18,000 updates in four phases. The released model is the state after update 15,300, the end of phase 3. The [selection rule](#checkpoint-selection) fixed before training ended chose it over the end of phase 4 by one development reply in 350.

![Loss and development checks over all four phases](logs/loss.png)

| Phase | Updates | What changes | v5 validation (end) | Boop-1.5 validation (end) | Dev checks (end) |
|---|---|---|---:|---:|---:|
| Start (Boop-1.5) | 0 | — | 3.400 | 0.212 | 61.4% |
| 1. Comprehension | 1–4,500 | Social talk, emotion, negation, identity, facts and missing details weighted ×2, creative ×1.5 | 0.198 | 0.542 | 90.0% |
| 2. Context and copying | 4,501–9,900 | Names, details, corrections, copying, reasoning and sums ×2, counting ×1.5 | 0.170 | 0.712 | 90.0% |
| 3. General refinement | 9,901–15,300 | Every skill at its natural share | **0.163** | 0.730 | **92.9%** |
| 4. Personality and consolidation | 15,301–18,000 | Boop-1.5's kept conversations ×2; social talk, creativity and self ×1.5 | 0.165 | 0.697 | 92.9% |

Losses are nats per token of Boop's replies. "v5 validation" is 2,400 conversations with names, words and sums reserved from training. "Boop-1.5 validation" is Boop-1.5's own 86 validation conversations, kept as a forgetting check. Its rise reflects Boop-1.6 dropping Boop-1.5's exact stock wording; behaviour is compared in the [evaluation](../../evaluations/boop-1.6/README.md#forgetting). The development score is the share of 70 greedy behaviour checks passed. The checks use reserved names and sums and are written to `dev.json` by the dataset builder. Every evaluation is in [logs/log.json](logs/log.json).

The jump in v5 validation loss at the start (3.40 to 0.41 in 500 updates) is the new conversation style, not new knowledge. Boop-1.5 had never seen most v5 phrasings.

## Hardware, time and cost

- **Machine.** A Claude Code cloud container with four cores of an Intel Xeon @ 2.30 GHz, 15 GiB RAM and no GPU. Python 3.13, PyTorch 2.15.0+cpu, float32, four threads.
- **Compute used.** Only the existing cloud session. No Camber, paid or purchased compute.
- **Benchmark before training** ([benchmark.txt](benchmark.txt), [bench.py](bench.py)): 8,300–9,600 positions per second at about 4,096 positions per update, about 0.45 s per update. That put 18,000 updates at about two and a quarter hours including evaluations.
- **Actual run.** 18,000 updates in 7,797 s (2 h 10 min), including 39 evaluations. Peak memory was 1.27 GiB.
  - 72,565,952 positions including padding;
  - 63,178,892 non-padding tokens;
  - 32,717,569 supervised reply tokens.
- **To the released step.** 15,300 updates in 6,664 s (1 h 51 min), with 53,722,718 tokens seen and 27,759,838 supervised.

For scale, Boop-1.5 itself was trained on 1.38 million tokens. Boop-1.6 saw about 39 times as much.

## Recipe

- **Start.** `--init-from models/boop-1.5/boop-1.5.pt`. The trainer records the SHA-256 of the starting weights in every checkpoint and refuses to write inside `models/`.
- **Optimiser.** Seed 1616. AdamW with betas (0.9, 0.98) and weight decay 0.05 on matrices only. Global gradient norm clipped at 1.0.
- **Learning rate.** One schedule across all phases: 300 updates of linear warm-up to 6 × 10⁻⁴, then cosine decay to 3 × 10⁻⁵ at update 18,000. The phases change only what is sampled, not the schedule.
- **Batches.** About 4,096 positions per update. Each update first picks a length bucket (32, 48, 64 … 512 positions), weighted by the padded tokens it holds under the phase's mixture. It then samples conversations from that bucket with replacement, each weighted by the largest weight among its skill tags.
- **Loss.** Cross-entropy on Boop's replies only. User lines and the "Boop:" prefix are context.
- **Evaluation.** Every 500 updates and at each phase end: the full v5 validation loss, Boop-1.5's validation loss and the 70 development checks. The final probes in `evaluations/boop-1.6` are never read by the trainer.

### What did not work, or is still missing

- **Arithmetic.** Even with 5.5% of conversations on single-digit sums, Boop-1.6 states the sum correctly and then gives a wrong answer. It got all five development sums wrong at every phase end. A 5-million-parameter word/character model may need a different representation of numbers, or much more data per fact.
- **Phase 4 did not restore playfulness measurably.** Development scores and validation loss stayed flat, and on the final probes phase 4's state was within noise of phase 3's.
- **Boop-1.5's validation loss stayed high.** It finished near 0.70 even with Boop-1.5's conversations doubled. Boop-1.6 does not go back to Boop-1.5's exact sentences, which is acceptable for a newer model, but it means "loss on old data" says little here.

## Checkpoint selection

The rule was written into [select_checkpoint.py](select_checkpoint.py) before the last phase finished, and the probes play no part:

1. highest pass rate on the 70 development checks over five sampled replies each, at the web app's settings (seeds 16,990,000–16,990,004);
2. then the greedy development pass rate;
3. then the lower v5 validation loss.

| Candidate | Sampled dev | Greedy dev | v5 validation | Boop-1.5 validation |
|---|---:|---:|---:|---:|
| Phase 1, step 4,500 | 86.0% | 90.0% | 0.1982 | 0.5416 |
| Phase 2, step 9,900 | 86.6% | 90.0% | 0.1697 | 0.7120 |
| **Phase 3, step 15,300** | **90.6%** | **92.9%** | **0.1628** | 0.7304 |
| Phase 4, step 18,000 | 90.3% | 92.9% | 0.1645 | 0.6969 |

[logs/selection.json](logs/selection.json) records every failed development reply for each candidate. Both of the last two states are kept: on the final probes they score 70.5% and 70.8%, a difference well inside the noise.

## Reproduction

From the repository root on Linux, in a fresh virtual environment. Results can differ slightly with other CPUs, kernels or library versions.

```bash
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -e '.[dev]'
python datasets/boop-1.6/v5/build_dataset.py
(cd datasets/boop-1.6 && sha256sum -c SHA256SUMS.txt)
python training/boop-1.6/bench.py
python training/boop-1.6/train.py --init-from models/boop-1.5/boop-1.5.pt --out runs/boop-1.6 --steps 18000
python training/boop-1.6/select_checkpoint.py runs/boop-1.6/phase*-step*.pt --out runs/boop-1.6/selection.json
python training/boop-1.6/plot_loss.py runs/boop-1.6/log.json runs/boop-1.6/loss.png 15300
```

`latest.pt` is rewritten after every evaluation, through a temporary file, and a copy is kept at each phase end. Each holds weights, AdamW state, configuration, the step, the planned length, both random states, the data hashes, the starting weights' hash and the history. After an interruption, run `python training/boop-1.6/train.py --resume runs/boop-1.6/latest.pt --out runs/boop-1.6`. The resume path was tested on a short run before training began.

To continue from the released checkpoint, first rebuild dataset v5 (the trainer refuses data whose checksums differ from the checkpoint's):

```bash
python scripts/download_assets.py boop-1.6 --only boop-1.6-checkpoint-step15300.pt
python training/boop-1.6/train.py --resume models/boop-1.6/checkpoints/boop-1.6-checkpoint-step15300.pt --out runs/continued
```

This resumes phase 4 exactly where the released model left it. The phase 1, 2, 3 and 4 states are archived on the [asset branch](https://github.com/EvrenPhoenix/Boop/tree/assets/boop-1.6/progress).
