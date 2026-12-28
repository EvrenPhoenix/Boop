# Boop 2: resume here

The handover for a new session. Read this file, then [state.json](state.json). Do not rely on earlier conversation
history.

## Where things stand

**Boop 2.0.0 was released on 28 December 2026** and is the default model on the website. It has 100,682,496
parameters, a 20,480-entry byte-level BPE tokeniser and a 1,024-token context. Results are in the
[evaluation](../../evaluations/boop-2/README.md) and the [model card](../../models/boop-2/model-card.md).

The same day the owner asked for three things:

1. a plain chat page without the mascot, and a tidy repository;
2. all of the owner's own material under the owner's proprietary terms, with no open-source licence text left;
3. a better Boop 2 that beats GPT-1: **improve the existing model, not a new one**, using free Kaggle CPUs and GPUs
   or free Colab GPUs.

See [STATUS.md](STATUS.md) for how far each has got.

## Rules that still apply

The full directive, with its amendments, is [DIRECTIVE.md](DIRECTIVE.md).

- Free compute only. No training or model inference in CI or in the session container.
- FINAL (`evaluations/boop-2/probes_v2.py`) has been used once. A new comparison needs a new, unseen probe set, frozen
  before training starts.
- No evaluation prompts or answers in training data. No personal data or secrets.
- Released files are never replaced. A new version gets new files and a new tag.
- A push to `main` that touches `web/` or `models/` deploys the website.

## Where everything is

| What | Where |
|---|---|
| Released model, browser files | `models/boop-2`; large files on the `assets/boop-2` branch and release `boop-2-v2.0.0` |
| Weights the release was made from | `c16k`, listed in `state.json` → `best` |
| Weight backups and recovery | [RECOVERY.md](RECOVERY.md) |
| Training code and recipes | `training/`, [configs](../../configs/README.md), [training guide](../training.md) |
| Data builders | `datasets/boop-2`, `datasets/boop-2-cpt`, [datasets/boop-2-chat](../../datasets/boop-2-chat/README.md) |
| Evaluation rules and results | [evaluations/boop-2](../../evaluations/boop-2/README.md), [results](../../evaluations/boop-2/results/README.md) |
| Experiment log | [EXPERIMENTS.md](EXPERIMENTS.md) |
| Private progress log and blind keys | `~/boop2-private/`, backed up to a private Kaggle dataset |

## Keeping this current

After each milestone update `state.json`, [STATUS.md](STATUS.md) and [EXPERIMENTS.md](EXPERIMENTS.md), then commit and
push.
