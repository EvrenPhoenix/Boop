# Boop-1.6 assets (archive branch)

This branch stores the binary assets of **Boop-1.6**, created by Evren Phoenix. Boop-1.6 is Boop-1.5 trained further on dataset v5 for comprehension, context and reliability, with the same 5,034,369-parameter architecture. The branch shares no history with `main` and is not meant to be checked out for development. Commits are only ever added, never rewritten.

Top-level files are the release assets, listed with their SHA-256 in `SHA256SUMS.txt` and in `models/boop-1.6/config.json` on `main`:

| File | What it is |
|---|---|
| `boop-1.6.pt` | Released weights, update 15,300 (end of phase 3) |
| `boop-1.6-checkpoint-step15300.pt` | Complete, resumable training state at the released step |
| `boop-1.6-datasets.zip` | Dataset v5 with splits, tags, builder, development checks and the files it depends on |
| `boop-1.6-evaluation.zip` | Probes, scorer, every reply from all four models, training code, logs, selection and parity fixture |
| `boop-1.6-training-loss.png` | Loss and development checks over all four phases |

`progress/` keeps the training state at the end of each of the four phases (updates 4,500, 9,900, 15,300 and 18,000), the training log and the checkpoint selection. These files are not part of the release. Resume any of them with:

    python training/boop-1.6/train.py --resume progress/<checkpoint>.pt --out runs/boop-1.6

Boop-1, Boop-1.1 and Boop-1.5's assets are on their own branches and are never changed.
