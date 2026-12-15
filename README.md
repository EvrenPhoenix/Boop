# Boop-1.1 assets (archive branch)

This branch stores the binary assets of **Boop-1.1**, created by Evren Phoenix: a refined
Boop-1, trained further from Boop-1's released checkpoint. It shares no history with `main`
and is not meant to be checked out for development. Commits are only ever added, never rewritten.

While training is in progress, `progress/` holds the resumable checkpoint at the end of each
training phase (weights, AdamW optimiser state, step and random-number state), with the
training log and console output, so that no progress can be lost. Resume with:

    python training/boop-1.1/train.py --resume progress/<checkpoint>.pt --max-iters 12000

Boop-1's assets are on the separate branch `assets/boop-1` and are never changed.
