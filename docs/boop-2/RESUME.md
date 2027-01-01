# Boop 2: resume here

The handover for a new session. Read this file, then [state.json](state.json). Do not rely on earlier conversation
history.

## Where things stand

**Boop 2.1.0 was released on 1 January 2027** and is the default model on the website. It is Boop 2.0.0 (28 December
2026) trained further: 100,682,496 parameters, a 20,480-entry byte-level BPE tokeniser and a 1,024-token context.
Results are in the [2.1.0 model card](../../models/boop-2.1/model-card.md).

The owner's three requests of 28 December 2026 (a plain chat page and tidy repository; proprietary terms on the
owner's own material; a better Boop 2 that beats GPT-1) are done. The third has limits: the gain over 2.0.0 is within
chance, and Boop is ahead of GPT-1 at chat, HellaSwag and ARC-Easy but not at everything. Nothing is queued.

**Kaggle was cleared on 1 January 2027** at the owner's request. The released weights are safe in git, but every other
Boop 2 checkpoint, the built training data and the private records are gone. Read [RECOVERY.md](RECOVERY.md) before
planning any training or evaluation.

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
| Released models, browser files | `models/boop-2.1` (current) and `models/boop-2`; large files on `assets/boop-2.1` and `assets/boop-2`; releases `boop-2-v2.1.0` and `boop-2-v2.0.0` |
| Weights the releases were made from | `c17f` (2.1.0) and `c16k` (2.0.0), in `state.json` → `release_2_1_0` and `best` |
| What survives, and how to recover it | [RECOVERY.md](RECOVERY.md) |
| Training code and recipes | `training/`, [configs](../../configs/README.md), [training guide](../training.md) |
| Data builders | `datasets/boop-2`, `datasets/boop-2-cpt`, [datasets/boop-2-chat](../../datasets/boop-2-chat/README.md) |
| Evaluation rules and results | [evaluations/boop-2](../../evaluations/boop-2/README.md), [results](../../evaluations/boop-2/results/README.md) |
| Experiment log | [EXPERIMENTS.md](EXPERIMENTS.md) |
| Private progress log and blind keys | Deleted with Kaggle on 1 January 2027 |

## Keeping this current

After each milestone update `state.json`, [STATUS.md](STATUS.md) and [EXPERIMENTS.md](EXPERIMENTS.md), then commit and
push.
