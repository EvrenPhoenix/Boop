# Boop-1.1 release assets (archive branch)

This branch stores the binary assets of **Boop-1.1**, created by Evren Phoenix: a refined Boop-1,
trained further from Boop-1's released checkpoint. It shares no history with `main` and is not meant
to be checked out for development. Commits are only ever added, never rewritten.

The `Release a model` workflow on `main` publishes the files at the top level as the GitHub Release
`boop-1-v1.1.0`, and `scripts/download_assets.py boop-1.1` on `main` can fetch them from here or from
the release and verify them.

| File | What it is |
|---|---|
| `boop-1.1.pt` | Final weights (step 11,999 of Boop-1.1's training); identical to `models/boop-1.1/boop-1.1.pt` on `main` |
| `boop-1.1-checkpoint-step11999.pt` | Full resumable training state: weights, AdamW optimiser state, step, RNG state, configuration |
| `boop-1.1-datasets.zip` | Dataset v3 with its splits, the forgetting-check split and the files its builder reads |
| `boop-1.1-evaluation.zip` | The held-out probes, evaluator and full results (Boop-1 vs Boop-1.1) |
| `boop-1.1-training-loss.png` | Training loss graph |
| `SHA256SUMS.txt` | SHA-256 checksums of the files above; verify with `sha256sum -c SHA256SUMS.txt` |
| `progress/` | The resumable checkpoint saved at the end of each of the three training phases, with the log, kept while training ran so that no progress could be lost (not part of the release) |

Boop-1's assets are on the separate branch `assets/boop-1` and are never changed.
