# Boop-1 release assets (archive branch)

This branch stores the original binary assets of **Boop-1**, created by Evren Phoenix,
so that they are permanently preserved in the repository. It shares no history with `main`
and is not meant to be checked out for development.

The `Release model` workflow on `main` publishes these files as the GitHub Release
`boop-1-v1.0.0`, and `scripts/download_assets.py` on `main` can fetch them from here or
from the release and verify them.

| File | What it is |
|---|---|
| `boop-1.pt` | Final trained weights (step 7,499); identical to `models/boop-1/boop-1.pt` on `main` |
| `boop-1-phase1.pt` | Weights at the end of training phase 1 (step 4,499) |
| `boop-1-checkpoint-step7499.pt` | Full resumable training state: weights, AdamW optimiser state, step, RNG state, configuration |
| `boop-1-original-project.zip` | The complete original project archive, exactly as first delivered |
| `boop-1-datasets.zip` | Dataset versions 1 and 2, including train/validation splits and generation scripts |
| `boop-1-evaluation.zip` | Evaluation results and samples for the final and phase-1 weights |
| `boop-1-training-loss.png` | Training loss graph |
| `SHA256SUMS.txt` | SHA-256 checksums; verify with `sha256sum -c SHA256SUMS.txt` |

Do not modify or rewrite this branch: these files are the reference copies of Boop-1.
