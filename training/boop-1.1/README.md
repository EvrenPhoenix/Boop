# Training Boop-1.1

Boop-1.1 is Boop-1 trained further: the same architecture and the same 1,036,672 parameters,
starting from Boop-1's released final checkpoint (step 7,499: weights and AdamW optimiser state),
not from random weights. Boop-1's files are only read. The training script refuses to write
anywhere under `models/`.

| File | What it is |
|---|---|
| [`train.py`](train.py) | Training script: starts from a checkpoint, resumable phases, time limits, loss on Boop's lines |
| [`plot_loss.py`](plot_loss.py) | Draws the loss graph from the log |
| [`logs/`](logs) | The real log (`train_log.csv`), console output of each phase and `phases.json` |

## Recipe

| Setting | Value |
|---|---|
| Starting point | `boop-1-checkpoint-step7499.pt` (release `boop-1-v1.0.0`) |
| Data | [dataset v3](../../datasets/boop-1.1/README.md): 7,407,962 characters of training text |
| Steps | 12,000 (batches of 32 windows of 256 characters: 98.3 million characters seen) |
| Learning rate | 200 warm-up steps to 1e-3, then cosine decay to 5e-5 |
| Optimiser | AdamW, betas (0.9, 0.98), weight decay 0.05 (not on biases, LayerNorm or embeddings), gradient clipping at 1.0, all as for Boop-1; its state is carried over from Boop-1's checkpoint |
| Loss | Only on the characters Boop writes (after `Boop:` up to and including the line break). The user's lines are context, not targets: 65% of the training characters are scored |
| Hardware | The same 4-core CPU as Boop-1, no GPU: about 0.75 s a step |
| Time | 150 minutes, in three phases of 50 minutes, each ending in a resumable checkpoint |

Before training, the CPU was benchmarked (batch 32: 0.72 s a step, about 11,400 characters a second),
which set the budget of 12,000 steps in phases under an hour. No other compute was needed or used.

## What happened

| Phase | Steps | Minutes | Held-out validation loss, Boop's lines | Forgetting check (lower is better) |
|---|---|---|---|---|
| Start (Boop-1) | 0 | | 1.613 | 0.242 |
| 1 | 0 to 3,975 | 50.0 | 0.220 | 0.258 |
| 2 | 3,976 to 7,997 | 50.0 | 0.189 | 0.223 |
| 3 | 7,998 to 11,999 | 50.0 | **0.176** | **0.208** |

Losses are in nats per character, estimated on the same 20 random batches at every evaluation
(every 250 steps), and shown at each phase's last evaluation: steps 3,750, 7,750 and 11,999.

- **Held-out validation loss** is measured on Boop's lines in dataset v3's validation split:
  new conversations never trained on.
- **Forgetting check** is the loss on Boop's lines in Boop-1's own validation split, with Boop-1.1's
  rename applied (`retention_val.txt`). Neither model trained on it. It rose from 0.242 to a peak of
  0.300 in the first few hundred steps, at the highest learning rate. It fell back below Boop-1's
  value at about step 5,500 and ended at 0.208, lower than Boop-1's own.
- **User lines are no longer modelled.** The loss on all of Boop-1's validation text, user lines
  included, rose from 0.226 to 1.31, because Boop-1.1 was not trained to predict what users type.
  This does not affect chatting: the user's text is only ever read as context.

![Loss graph](logs/loss.png)

## A restart, and why

The first attempt at phase 1 was stopped at step 2,350. Scanning the generated training data turned
up a few rude or offensive invented words (random syllables), including one obscenity. The builder
gained a word filter, the dataset was rebuilt, and training restarted from Boop-1's checkpoint. Every
figure here comes from the restarted run, and Boop-1.1 has only ever trained on the filtered data.
The abandoned run's checkpoints were not kept or published.

## Reproduce or continue

```bash
pip install -e ".[dev]"                               # from the repository root
python datasets/boop-1/v2/build_dataset.py            # Boop-1's splits (for the forgetting check)
python datasets/boop-1.1/v3/build_dataset.py          # dataset v3 and retention_val.txt
python scripts/download_assets.py                     # fetches Boop-1's step-7,499 checkpoint

python training/boop-1.1/train.py --init-from models/boop-1/checkpoints/boop-1-checkpoint-step7499.pt \
    --max-iters 12000 --max-minutes 50 --out-dir runs/boop-1.1
python training/boop-1.1/train.py --resume --max-iters 12000 --max-minutes 50 --out-dir runs/boop-1.1   # repeat until done
python training/boop-1.1/plot_loss.py --log runs/boop-1.1/train_log.csv --out runs/boop-1.1/loss.png
```

The run is seeded (`--seed 1111`), and a resumed phase restores the random-number state, so the
batches follow the same sequence. On another CPU or PyTorch version, the floating-point results can
differ slightly.

The resumable checkpoint at the end of each phase is kept on the `assets/boop-1.1` branch
(`progress/`), and the final one is in the release.
