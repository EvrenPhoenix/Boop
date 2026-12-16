# Releasing

## Version numbers

Boop has two independent kinds of version, so that a model's version is never confused with the
app's or the repository's:

| What | Tag | Example | Meaning |
|---|---|---|---|
| A model | `boop-<generation>-v<MAJOR>.<MINOR>.<PATCH>` | `boop-1-v1.0.0`, `boop-1-v1.1.0` | The generation is part of the name (Boop-1, Boop-2…); the version describes that generation's files |
| The repository, web app and Python package | `v<MAJOR>.<MINOR>.<PATCH>` | `v0.1.0` | Code and site |

For a model:

- **MAJOR**: incompatible change to the file format, tokeniser or architecture, needing new loading code.
- **MINOR**: new weights for the same generation (for example further training), with new checksums.
- **PATCH**: packaging, documentation or export fixes; the PyTorch weights are byte-identical.

A larger change of approach is a new generation (`boop-2`), not a new version of `boop-1`.
Released files are never replaced. A tag, once published, always points at the same files.

Each released set of weights has its own model id and folder, so an earlier version is never
overwritten: `models/boop-1` is released as `boop-1-v1.0.0`, and the refined weights in
`models/boop-1.1` as `boop-1-v1.1.0`. The tag is the `release_tag` in the folder's `config.json`,
and the large files live on the branch `assets/<model id>` (`assets/boop-1`, `assets/boop-1.1`).

## What a model release contains

- PyTorch weights, intermediate weights and the full resumable training checkpoint
- The browser export (`.weights.bin` and `.manifest.json`), tokeniser and `config.json`
- Datasets (all versions, with splits and scripts), evaluation results and the loss graph
- Where one exists, an archive of the original project as trained
- `SHA256SUMS.txt` covering every file

Large files are also committed to an orphan branch, `assets/<model>`, which is never rewritten. It
is the source the release workflow builds from, and a fallback download location for
`scripts/download_assets.py`.

## Steps

1. Commit the large files to `assets/<model id>` with a `SHA256SUMS.txt`. Only top-level files are
   released; folders such as `progress/` (checkpoints saved during training) stay on the branch.
2. Make sure `models/<model>/config.json` lists every asset with its checksum and URLs, and that
   CI passes on `main`.
3. Write the notes in `docs/releases/<release_tag>.md` and add the release to `CHANGELOG.md`.
4. In GitHub, open **Actions → Release a model → Run workflow**, keep **Use workflow from** on `main`,
   and enter the model id and version (for example `boop-1.1` and `1.1.0`).
   The workflow checks the version and the `release_tag` against `config.json`, verifies every file against its checksum,
   writes a fresh `SHA256SUMS.txt` and publishes the release with the notes.
5. Check the release page, and run `python scripts/download_assets.py <model id> --all` in a fresh
   clone to confirm that the downloads verify.

## Repository releases

Repository versions follow [Semantic Versioning](https://semver.org/) and are recorded in
`CHANGELOG.md`. Tag them `v0.1.0`, `v0.2.0` and so on, and create the GitHub release by hand from
the changelog entry.
