# Boop-1.8 size pilot: grow to 12 layers or keep 8?

Rule: [RULES.md](../RULES.md), "Size: grow or not", with its amendment of 17 December 2026. Everything here uses development data only.

## What ran

On Kaggle's GPU T4 x2 (two NVIDIA T4s, PyTorch 2.11, DistributedDataParallel, float16 with loss scaling, `torch.compile`), 32 windows of 1,024 tokens per GPU per step. Both shapes started from Boop-1.7's weights, used the same data windows in the same order and the same schedule (peak learning rate 5 × 10⁻⁴, 2M-token warm-up, linear decay over the last 30% to a tenth), and trained for 20 minutes each. Script: [training/boop-1.8/kaggle/pilot.py](../../../training/boop-1.8/kaggle/pilot.py); report: [kaggle_pilot.json](kaggle_pilot.json).

| | 8 layers (Boop-1.7's size) | 12 layers (grown) |
|---|---|---|
| Parameters | 10,942,209 | 15,900,929 |
| Measured speed, compiled, both T4s | 185,550 tokens/s | 126,822 tokens/s |
| Token budget (20 minutes) | 222,625,792 | 152,174,592 |
| Steps / training time | 3,380 / 20.8 min | 2,320 / 20.5 min |
| Peak memory per T4 (allocated) | 5.03 GB | 6.66 GB |

## Results on the final weights

[validation.json](validation.json) (40 fixed 1,024-token windows per source, dev items only) and [dev_summary.md](dev_summary.md) (the Boop-1.8 development probes: 71 hand-written, 202 generated; greedy and 3 sampled replies each).

| | Boop-1.7 | 8 layers | 12 layers |
|---|---|---|---|
| Validation dialogue loss | 2.3972 | 1.6634 | **1.6380** |
| Development probes, sampled | 60.8% | **74.97%** | 74.73% |
| Development probes, greedy | 62.3% | 76.2% | 78.0% |

Boop-1.7 is scored on the first 512 tokens of each window, its context length.

## Decision

The grown model has the lower validation dialogue loss (condition 1 holds), but its sampled pass rate is 0.24 points lower (612 of 819 sampled replies passed against 614), so condition 2 fails. **Boop-1.8 keeps Boop-1.7's size: 8 layers, 10,942,209 parameters.** Greedy decoding favoured the grown model; the rule was fixed on sampled replies before the pilot and is applied as written.

## Also seen

During both runs the validation loss rose after its first measurement (8 layers, dialogue: 1.551 at 52M tokens, 1.644 at 218M; logs [train-8.log](train-8.log), [train-12.log](train-12.log)) while the training loss kept falling. The main run therefore saves the weights every 20M tokens, and the checkpoint is chosen by the fixed rule on development probes.

The Kaggle smoke test before the pilot ([kaggle_smoke.json](kaggle_smoke.json)): both GPUs scale to 2.0× one GPU (85,346 against 42,779 tokens/s, 12 layers, uncompiled); the GPUs ran at 95–100% utilisation; and a run stopped at step 30 and resumed from its rolling checkpoint logged the same losses as a run straight to step 60.
