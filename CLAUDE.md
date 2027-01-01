# Instructions for Claude Code sessions

## Boop 2: read before doing anything

1. Read [docs/boop-2/RESUME.md](docs/boop-2/RESUME.md), then [docs/boop-2/state.json](docs/boop-2/state.json).
2. Boop 2.0.0 was released on 28 December 2026 and Boop 2.1.0, the same model trained further, on 1 January 2027. Start no new training, evaluation or release work on it unless the
   owner, Evren Phoenix, asks. Their open requests are listed in RESUME.md.
3. Before any Kaggle accelerator job, check the quota and `state.json` → `gpu_hours`.
4. The owner's full directive is in [docs/boop-2/DIRECTIVE.md](docs/boop-2/DIRECTIVE.md).

## Always

- **Compute.** Model training and inference run only on the owner's free resources: Kaggle (account `evrenphoenix`;
  T4 x2 for GPU work) and, since 27 December 2026, free Colab and other free compute the owner has connected
  (DIRECTIVE.md, amendments). They never run on this container, in CI, or on any paid service.
- **FINAL.** The FINAL probe set (`evaluations/boop-2/probes_v2.py`) was used once, for the Boop 2.0.0 release. Never
  run it again or use it to choose anything; a future model needs a new unseen set.
- **Training data.**
  - No new Claude-written training conversations. Conversations written by an openly licensed model are allowed
    (DIRECTIVE.md, 22 December 2026).
  - No evaluation prompts or answers in training.
  - Licences are verified at source, except where an amendment in DIRECTIVE.md says otherwise.
- **Secrets.** None in git, notebooks, logs or documents. The Kaggle credential stays in the environment's credential
  mechanism.
- **Releases.**
  - Never overwrite a tag or force-push shared history.
  - Released Boop 1.x files are never replaced.
  - A push to `main` touching `web/` or `models/` deploys the website, so merge to `main` only deliberately.
- **Style.** British English, single quotation marks, dates as D Month YYYY, an understated tone. Credit Evren Phoenix.
- **Records.** After each milestone, update `docs/boop-2/state.json`, `STATUS.md` and `EXPERIMENTS.md`, then commit and
  push.
