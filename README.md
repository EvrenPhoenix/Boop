# Boop-1.6 assets (archive branch)

This branch stores the binary assets of **Boop-1.6**, created by Evren Phoenix: Boop-1.5 trained
further on dataset v5 for comprehension, context and reliability, with the same 5,034,369-parameter
architecture. It shares no history with `main` and is not meant to be checked out for development.
Commits are only ever added, never rewritten.

While training is in progress, `progress/` holds the resumable checkpoint saved at the end of each
training phase (weights, AdamW optimiser state, random-number states, schedule and history), with
the training log, so that no progress can be lost. Resume with:

    python training/boop-1.6/train.py --resume progress/<checkpoint>.pt --out runs/boop-1.6

Boop-1, Boop-1.1 and Boop-1.5's assets are on their own branches and are never changed.
