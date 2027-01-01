# Changelog

All notable changes to this repository are recorded here. Model releases have their own tags
(`boop-1-v1.0.0`) and notes in [`docs/releases/`](docs/releases); see [Releasing](docs/releasing.md).
Dates are in UK format.

## [0.6.0] – 1 January 2027: Boop 2.1

### Added
- [Boop 2.1](models/boop-2.1/model-card.md) (model release `boop-2-v2.1.0`), now the default: Boop 2 trained further from
  the 2.0.0 weights. On 55 held-out chat probes it passed 68.7% against 63.5% for Boop 2.0.0 and 34.0% for GPT-1. The
  gain over 2.0.0 is within chance on a set this size, and it is worse at taking in a correction.
- A comparison with GPT-1 on public language tests and on chat probes
  ([evaluations/boop-2/gpt1](evaluations/boop-2/gpt1/)).

### Changed
- Boop 2.1's released temperature is 0.3. Boop 2.0.0 stays available, unchanged.

## [0.5.1] – 28 December 2026: a plain chat page

### Changed
- The web app was redesigned as a plain chat page: a chat list in a sidebar, replies as ordinary text, the message box
  in the middle of a new chat, and light and dark themes in Settings. It uses the device's own fonts.
- Each chat has a menu to rename, export or delete it. 'Delete all chats' moved into Settings.

### Removed
- The mascot, its bundled fonts and the decorative status dot.

### Licence
- All of the project's own code, documentation, datasets and model weights, including earlier Boops, are now marked as
  under the [proprietary terms](LICENSE). Third-party material keeps its own terms.

### Maintenance
- TypeScript 7.1.2, Vite 8.4.6 and Playwright 1.66.1. Node types stay on 22, to match the Node version CI uses.
- The phase B handover moved to `docs/boop-2/archive`; new index pages for the records, configurations and results.

## [0.5.0] – 28 December 2026: Boop 2

### Added
- [Boop 2](models/boop-2/model-card.md) (model release `boop-2-v2.0.0`): a new model with 100,682,496 parameters, trained
  from random initialisation with its own 20,480-entry byte-level BPE tokeniser and a 1,024-token context. On 144
  unseen probes it passed 74.2% of sampled replies, against 54.1% for Boop-1.7. It is now the default.
- Shared training system for Boop 2 onwards: `configs/`, `training/common`, `training/gpu` (Kaggle GPU T4 x2) and
  `training/tpu` (Kaggle TPU v5e-8). Guide: [docs/training.md](docs/training.md).
- Boop 2 data pipelines (`datasets/boop-2`, `boop-2-cpt`, `boop-2-chat`), model, quantisation and browser export code,
  and frozen evaluation probes and rules (`evaluations/boop-2`).
- Web app: browser format 4 engine (sharded, checksummed int8 weights) with a WebGPU back-end and WebAssembly
  fallback; chat rename and export; safe Markdown in replies; download size confirmation, cancel and resume; offline
  app shell (service worker).
- `boop-chat` and `boop-generate` run Boop 2.

### Changed
- The Python package now needs `tokenizers` as well as PyTorch.
- If a large download is declined on a first visit, the app loads Boop-1.7 instead.
- Python code in `src/`, `tests/` and `scripts/` is formatted with Ruff (100-character lines), and CI
  checks it. Datasets, models, training and evaluation records are left out.
- Dependabot proposes weekly updates for the web app's packages and the workflows' actions.
- New work, including Boop 2, is under the [proprietary terms](LICENSE).


## [0.4.0] – 16 December 2026: Boop-1.7

### Added
- [Boop-1.7](models/boop-1.7/model-card.md) (model release `boop-1-v1.7.0`): a new model with 10,942,209 parameters, trained
  from random initialisation with its own byte-level BPE tokeniser (3,072 entries, one token per digit), SwiGLU blocks, RMSNorm,
  rotary attention, Boop-1.5's copy head and a 512-token context. On 225 held-out test probes it passed 72.7% of sampled replies,
  against 53.3% for Boop-1.6 (+19.4 points, 95% interval +12.6 to +26.4). Weights, 8-bit browser export, model card,
  checksums and the complete training state in two files; large files are on the `assets/boop-1.7` branch.
- [Dataset v6](datasets/boop-1.7/README.md):
  - 400,000 synthetic conversations, with train, development and test items kept apart by hash;
  - 72 public-domain books;
  - a focus set and a names set in which most names are invented afresh and used once.

  The split audit finds no exact or near-duplicate probes and no test answers in training replies.
- [Training on two machines](training/boop-1.7/README.md):
  - local SGD between this project's CPU and a Camber XXSmall node (free Student allowance);
  - weights exchanged through Camber Stash with SHA-256 checks;
  - a keepalive that restarts the worker when the node stops;
  - per-phase learning rates, a selection rule fixed in advance, logs and a loss plot.
- [A five-model evaluation](evaluations/boop-1.7/README.md):
  - 104 hand-written and 121 generated test probes, with identical seeds for every model;
  - bits per byte on shared text, paired bootstrap intervals, style diagnostics, and every reply published;
  - `combine.py` merges separate runs.
- Browser engine format 3: the `rotary-swiglu-pointer` architecture, the byte-level tokeniser with streaming UTF-8 decoding,
  int8 weights with one scale per row, a blocked matrix kernel for prompt reading (bit-identical results) and key/value cache
  reuse between turns.
- Parity fixtures for Boop-1.7 against PyTorch with the same int8 rounding, and tests for its files, export, configuration and
  training state.

### Changed
- Boop-1.7 is the default model in the web app and the command-line tools, because it is clearly better overall. Its weaknesses
  (naturally worded sums, missed feelings, few facts, less playfulness) are listed in the registry, the model card and the app's
  model information. Boop-1, Boop-1.1, Boop-1.5 and Boop-1.6 are unchanged.
- The parity fixture script and engine test load the browser weights the registry names.
- The Python package and web app versions are now 0.4.0.

### Unchanged
- The weights, files, assets branches and releases of Boop-1, Boop-1.1, Boop-1.5 and Boop-1.6.

## [0.3.0] – 16 December 2026: Boop-1.6

### Added
- [Boop-1.6](models/boop-1.6/model-card.md) (model release `boop-1-v1.6.0`): Boop-1.5's released weights trained further,
  with the same architecture, tokeniser and 5,034,369 parameters. It passed 70.5% of sampled replies on 154 held-out probes,
  against 37.7% for Boop-1.1 and 32.9% for Boop-1.5. Weights, browser export, model card, checksums and a resumable checkpoint;
  large files are on the `assets/boop-1.6` branch, with the training state at the end of each phase.
- [Dataset v5](datasets/boop-1.6/README.md): 104,000 synthetic conversations about who is who, corrections, remembered details,
  negation, emotion, reasoning, missing information, copying and sums, plus 9,000 kept from v4. The builder rejects every held-out
  probe name, word, number, sum and conversation. A test rebuilds it byte for byte.
- [Phased continued training](training/boop-1.6/README.md) with per-phase sampling weights, development checks on reserved values,
  a checkpoint selection rule that never reads the probes, logs and a loss graph.
- [A four-model evaluation](evaluations/boop-1.6/README.md): 154 probes, five seeded samples and a greedy reply per model,
  strict automatic scoring, bootstrap intervals, style diagnostics, and every reply published, including the failures.
- Tests for Boop-1.6's files, lineage, export, parity and checkpoint restore.

### Changed
- Boop-1.6 is the default model in the web app and the command-line tools, because it is clearly better overall.
  Its weaknesses (arithmetic, mistaking "I'm furious" for a name, anger, names that are ordinary words, less playfulness)
  are listed in the registry, the model card and the app's model information. Boop-1, Boop-1.1 and Boop-1.5 are unchanged.
- The browser engine reads prompts 32 tokens at a time instead of one at a time. A full 512-token window takes about
  4 seconds instead of 7.5. The results are bit-identical, and tests check this for every model.
- Boop-1.6's default conversation memory is six earlier exchanges. The other models keep three.
- The Python package and web app versions are now 0.3.0.
- PR #2's documentation refresh after Boop-1.1 is included.

### Unchanged
- The weights, files, assets branches and releases of Boop-1, Boop-1.1 and Boop-1.5.

## Boop-1.5 – 16 December 2026

- Added [Boop-1.5](models/boop-1.5/model-card.md), 5,034,369 parameters trained from scratch with rotary attention, a learned copy head and a 512-token context.
- Published [v4 data](datasets/boop-1.5/README.md), [CPU training logs](training/boop-1.5/README.md), and a [71-prompt comparison](evaluations/boop-1.5/README.md) with raw replies and grades.
- Added browser format v2, cancellable prompt processing, verification of cached weights and protection against overlapping model loads. The two original models retain their v1 exports. Boop-1.1 remains the default.

## [0.2.0] – 15 December 2026

### Added
- **Boop-1.1** (model release `boop-1-v1.1.0`): Boop-1 trained for a further 12,000 steps from its
  released checkpoint, with the same architecture, 1,036,672 parameters, personality and creator.
  Includes weights, a resumable checkpoint, per-phase checkpoints, browser export, model card and
  checksums. Large files are on the `assets/boop-1.1` branch.
- Dataset v3 (`datasets/boop-1.1`): new synthetic dialogue for copying, emotions, varied wordings,
  follow-ups and arithmetic, plus 70% of Boop-1's data. Filters keep the evaluation's held-out
  material and rude invented words out of training.
- Training script for continued training (`training/boop-1.1`): loss on Boop's lines only, a
  forgetting check against Boop-1's validation dialogues, resumable phases and loss graphs.
- Held-out evaluation comparing Boop-1 and Boop-1.1 with identical prompts, settings and seeds
  (`evaluations/boop-1.1`), with bootstrap intervals and the full samples.
- Both models in the web app's model selector, with tests for parity and switching models.
- Tests:
  - Boop-1.1's weights, lineage and release tag;
  - its export and parity;
  - byte-identical regeneration of dataset v3;
  - a check that every Python script compiles.

### Changed
- Boop-1.1 is the web app's and the command-line tools' default model, because it is clearly better
  on held-out prompts. Its regression (saying its own name when asked in an unfamiliar way) is listed
  in the registry, the model card and the app's model information. Boop-1 remains available.
- The model release workflow takes the tag from each model's `config.json` (`boop-1.1` is released
  as `boop-1-v1.1.0`). It also skips folders on the assets branch.
- `scripts/download_assets.py` documents that it defaults to `boop-1`.

### Fixed
- `evaluations/boop-1/evaluate.py` failed to compile (a `global` declaration came after the name's
  first use). Boop-1's published results are unaffected.

### After the release
- `boop-1-v1.1.0` was published and the site redeployed. The release files were checked against their
  checksums, and the browser tests were run against the live site.
- The README screenshots now show Boop-1.1. The issue template links to both model cards.
- The guides now cover Boop-1.1: evaluation, export, parity fixtures, the release steps and
  the new-model guide.
- The release workflow's model and version fields start empty, so it cannot be run for Boop-1 by mistake.
- The Python package and web app versions are now 0.2.0.

### Unchanged
- Boop-1's weights, files, assets branch and `boop-1-v1.0.0` release.

## [0.1.0] – 15 December 2026

### Added
- **Boop-1** (model release `boop-1-v1.0.0`): 1,036,672-parameter character-level transformer by
  Evren Phoenix, with weights, phase-1 weights, resumable checkpoint, datasets, training logs,
  evaluation, model card and checksums.
- Web app at https://evrenphoenix.github.io/Boop/: chat with Boop entirely in the browser, with
  streaming, stop, regenerate, copy, saved chats, settings, light and dark themes and a model selector.
- In-browser inference engine (TypeScript, key/value cache, Web Worker) matching PyTorch: logits
  within 1e-4 and identical seeded generations.
- Python package `boop` with `boop-chat`, `boop-generate` and `boop-export`.
- Model registry (`models/registry.json`) and per-model `config.json` for future generations.
- Browser weight format `boop-browser-weights` version 1.
- Tests: tokeniser, weights and checksums, parameter count, deterministic generation, export,
  engine parity, dataset regeneration, checkpoint resume, web build and browser tests.
- GitHub Actions for CI, GitHub Pages deployment and model releases.
- Documentation for training, evaluating, exporting and releasing models.

### Changed
- The original Boop-1 project was reorganised into the repository layout. The original layout is
  preserved in the first commit and in `boop-1-original-project.zip`; the weights are byte-identical.

[0.2.0]: https://github.com/EvrenPhoenix/Boop/pull/1
[0.1.0]: https://github.com/EvrenPhoenix/Boop/commits/main
