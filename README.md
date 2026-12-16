# Boop-1.7 assets (archive branch)

This branch stores the binary assets of **Boop-1.7**, created by Evren Phoenix. Boop-1.7 is a new 10,942,209-parameter model trained from scratch with its own byte-level tokeniser, on public-domain books and dataset v6. The branch shares no history with `main` and is not meant to be checked out for development. Commits are only ever added, never rewritten.

Top-level files are the release assets, listed with their SHA-256 in `SHA256SUMS.txt` and in `models/boop-1.7/config.json` on `main`:

| File | What it is |
|---|---|
| `boop-1.7.pt` | Released weights: the merged weights at 264.9M tokens (global v19) |
| `boop-1.7-checkpoint-step24928.pt` | Training state at the end of training: weights, merge base, schedule, data and random states, history |
| `boop-1.7-optimiser-step24928.pt` | The AdamW moments for the same state (kept separate to stay under GitHub's 100 MB file limit) |
| `boop-1.7-datasets.zip` | Dataset v6 (training, validation, development and test probes), the focus and names sets, and the book text |
| `boop-1.7-evaluation.zip` | Probes, scorer, every reply from all five models, development and selection results, int8 study, parity fixture and both machines' training logs |
| `boop-1.7-training-loss.png` | Training loss of both machines and held-out bits per byte across the four phases |

`progress/` keeps two other merged weight files, which are not part of the release:
- the end of phase C (`global v18`, 248.4M tokens);
- the final merge (`global v20`, 277.3M tokens).

It also holds the checkpoint selection record. To resume training from the release, see `training/boop-1.7/README.md` on `main`.

The assets of Boop-1, Boop-1.1, Boop-1.5 and Boop-1.6 are on their own branches and are never changed.
