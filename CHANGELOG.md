# Changelog

All notable changes to this repository are recorded here. Model releases have their own tags
(`boop-1-v1.0.0`) and notes in [`docs/releases/`](docs/releases); see [Releasing](docs/releasing.md).
Dates are in UK format.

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

[0.1.0]: https://github.com/EvrenPhoenix/Boop/commits/main
