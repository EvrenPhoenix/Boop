# Boop 2 recovery: where everything is and how to get it back

This file lists locations only. It contains no credentials, private URLs or private material. The Kaggle API credential
lives only in the environment's own secure credential mechanism (the Kaggle CLI configuration of the session). It is
never in git, notebooks, logs or this file.

Unreleased Boop 2 weights are private research artefacts. Do not publish them, and do not attach them to a GitHub
release, unless a release under [RELEASE-PLAN.md](RELEASE-PLAN.md) has passed the promotion rules.

## 1. Where each kind of artefact lives

| Artefact | Primary copy | Redundant copy |
|---|---|---|
| Source code, configs, recipes, evaluation code, probe sets, results, reports | GitHub `EvrenPhoenix/Boop`, branch `main` | Every clone |
| Released Boop 2.0.0 | Release `boop-2-v2.0.0` and branch `assets/boop-2` | `models/boop-2/config.json` checksums |
| Boop 2.0.0 source weights (`c16k`) | Kernel output `evrenphoenix/boop2-phaseb-c13`, `runs/c16k/weights/` | Private Kaggle dataset `evrenphoenix/boop2-final-candidate` |
| Boop 2 weights and resumable state (17 files, fp32 `boop-weights/1`) | Kaggle kernel outputs (below) | Private Kaggle dataset `evrenphoenix/boop2-checkpoints-backup` (created 18 December 2026) |
| Phase B best, s8 soup (`s8-soup-end.pt`, sha256 `b59ddd32…688a`, with its sidecar beside it) | Kernel output `evrenphoenix/boop2-phaseb-c3`, `soups/s8/weights/` | Private Kaggle dataset `evrenphoenix/boop2-phaseb-best` (created 20 December 2026) |
| Boop 2 tokeniser (training copy) | Kaggle `boop2-data-build` output, `data/tokenizer.json`, SHA-256 `a8770b16…1120` | Private dataset `evrenphoenix/boop2-private-records`. The browser-format copy is in git at `web/tests/fixtures/boop-2-tokenizer.json` |
| Pre-training and fine-tuning data shards | Kaggle `boop2-data-build` output (`data/`, with `SHA256SUMS.txt` and `attribution.csv.gz`) | Rebuild from git: `datasets/boop-2/build.py` |
| Round-two chat data | Kaggle `boop2-chat-data` (c1–c3) and `boop2-chat-data-c5` outputs | Rebuild: `datasets/boop-2-chat/build_chat.py` |
| CPT data | Kaggle `boop2-cpt-data` v2 output, SHA256SUMS `df63d4f0…` | Rebuild: `datasets/boop-2-cpt/build_cpt.py` |
| Boop-1.7 baseline for evaluation, Boop 2 TEST probes | Private Kaggle dataset `evrenphoenix/boop2-baselines` | Boop-1.7 is also a public GitHub release |
| Private progress log, blind-sheet keys, data-build logs, kernel sources | `~/boop2-private/` in the working container | Private dataset `evrenphoenix/boop2-private-records` |
| Released Boop 1.x models | GitHub releases `boop-1-v1.0.0` to `boop-1-v1.7.0`, branches `assets/boop-1…1.7` | `models/*/config.json` checksums |
| Boop-1.8 research (paused) | Branch `claude/boop-1.8`, draft PR #5; Kaggle datasets `boop18-*` | – |

**Kaggle kernel outputs.** Each output is replaced only if that kernel is pushed again. New experiments therefore use
new slugs.

| Kernel | Holds |
|---|---|
| `boop-gpu-trainer` (v of 18 Dec 04:15Z) | `weights/boop-2-pretrain-end`, `weights/boop-2-sft-end`, `snapshots/best-pretrain`, `snapshots/best-sft`, `sft-u00104/208/312`, `checkpoints/ckpt-p1-u000280` and `ckpt-p1-u000313` (resumable, with optimiser state) |
| `boop2-chat-exp` | c1, c2 and c3 end weights, best snapshots and periodic snapshots |
| `boop2-round2b-r2` | k1 end weights and `cpt-u00257/514`; c5k1 and c5ctrl end weights, best (update 125) and update 134 snapshots; evaluation reports |
| `boop2-round2b` (attempt 1, stopped early) | A partial k1 (best and update 257 snapshots) and a c5ctrl update-20 checkpoint. Superseded and kept only for the record |

**Lost by design.** These were not saved and cannot be recovered:

- **The resumable state for the c5 and k1 runs.** The runner deleted checkpoints after a run finished and its weights
  were written. To continue them, start from their end weights with a fresh optimiser.
- **The pre-training optimiser state.** Only the SFT-phase checkpoints keep optimiser state.

## 2. Checksums (SHA-256) of the backed-up weights

The names are as stored in `boop2-checkpoints-backup`. The kernel paths are given in section 1.

| File | Origin | SHA-256 |
|---|---|---|
| `orig_boop-2-pretrain-end.pt` | End of pre-training (update 11,916) | `02389e20925def712fdda72953abda06f206e6436aebfacf8bde15ba77af659d` |
| `orig_best-pretrain.pt` | Best held-out pre-training snapshot | `1974fb747019e52cbec21c19fc5a8ab7ce5e3eaba41bd34d1096d7732e050203` |
| `orig_boop-2-sft-end.pt` | Original fine-tune, end (update 313); reference model for measure C | `3bbb98246a64aeabea08d7c27849e269df829520145df60e34cfc24bb54abfc4` |
| `orig_best-sft.pt` | Original selected Boop 2 (round-one evaluation) | `35abad42f789bda54a89a74210755949a3fda255dada7c100281258dc63247b3` |
| `orig_resume-ckpt-p1-u000313.pt` | Resumable SFT state, with optimiser (1.2 GB) | `cfb6cc1406422aab184e96130b07f00b7f67d208f1fa50b7ee71834d62fb196e` |
| `exp1_c1-chat-end.pt` | c1 end | `7377b4147ad8683785aa1d0344e4f07e957b54a680234f4071928960ceda2794` |
| `exp1_c1-best-chat.pt` | c1 best | `8430b8f43db8ac0268a2a2e9da03e0106b62175ff328c94aed8812716707647d` |
| `exp1_c2-chat-end.pt` | c2 end | `74cf25e37f115cbba4ad9fac24db8a2974b95636432fe35a78367700a509eaa3` |
| `exp1_c2-best-chat.pt` | c2 best | `899b71edba89e57bcd7e27c89887646a79ef2ae15f31f622586a6c3dbccd160d` |
| `exp1_c3-chat-end.pt` | c3 end | `896fc635340ef10bea76e5fbd2729ff2c74f425beeb745e7be0e1c324c4b1935` |
| `exp1_c3-best-chat.pt` | c3 best | `a8416df419b76e572a3be7573fe6cd674f0affee537e32d83da3ec87cfc7baf0` |
| `phaseB_k1-cpt-end.pt` | k1 end: **preferred base for future fine-tunes** | `5c99e70d45f651ff79d4048e4366a65ed824061832b91d9659fa5081085256f5` |
| `phaseB_k1-cpt-u00514.pt` | k1 snapshot, update 514 | `dea664750e070752293c04ded9ae2d3d7838c91c914b54e802919c9f41801f19` |
| `phaseB_c5k1-chat-end.pt` | **Nominated candidate** (use with rp1.3x) | `84fc8bd516f6d667d10c5cd8966326025f0d408b78bf240bc49b8c283baa58a4` |
| `phaseB_c5k1-best-chat-u125.pt` | c5k1 loss-best | `3c878b57d249c0ec03b4e911b2d0da19884cfa47b2b25bd64ede6b55fed629ac` |
| `phaseB_c5ctrl-chat-end.pt` | Matched control, equivalent to c5k1 | `d7d181a915b6bd6137024618e4762ef77541e76df4ed1ee5b0ba499d3c9c6d6f` |
| `phaseB_c5ctrl-best-chat-u125.pt` | c5ctrl loss-best | `4212cd93416fa6440f4e4b218697f1c3c9ed8dcaff897f21c257de383b5d5d70` |

**Weight metadata.** The `.json` sidecar for each weights file holds:

- recipe and code hashes;
- tokeniser hash;
- token counters.

The sidecars are in the dataset under `meta/`. Kaggle unpacked `meta.tar.gz`, so its checksum line no longer applies.

## 3. Recovery procedures

### Get a weights file back

Use the Kaggle CLI. The credential comes from the environment, never from a file in the repository.

```
kaggle datasets download evrenphoenix/boop2-checkpoints-backup -f phaseB_c5k1-chat-end.pt -p /tmp/w
sha256sum /tmp/w/phaseB_c5k1-chat-end.pt     # compare with the table above
```

Inside a Kaggle kernel, add the dataset as an input instead. It mounts at
`/kaggle/input/datasets/evrenphoenix/boop2-checkpoints-backup/`.

Weights load with `--init-weights` (see [docs/training.md](../training.md)). The trainer also reads the weights' `.json`
sidecar, which must sit next to the weights file with the same name. In this dataset the sidecars are under `meta/meta/`
with path-style names. To use a backed-up file directly:

1. copy the weights file and its sidecar into a working folder;
2. rename the sidecar to `<weights name>.json`.

Where the original kernel output still exists, it is simpler to use that, because it has the sidecars in place. Phase B
cycle 1 does this.

### Resume the original SFT run

`orig_resume-ckpt-p1-u000313.pt` is a full trainer checkpoint. Place it where the trainer expects checkpoints and start
with resume. It finished its schedule, so resuming is only useful for an extension of that exact run.

### Rebuild data

The build scripts are deterministic, given the same sources and seeds. Run them as Kaggle CPU kernels through
`training/kaggle/make_kernel.py`, and compare against the recorded `SHA256SUMS`.

### Restore the private records

Download `evrenphoenix/boop2-private-records` into `~/boop2-private/`. It holds:

- `PROGRESS.md`;
- the blind-sheet keys `blind/key1_dev2.json` and `blind/key2_dev.json`;
- the round-one data-build logs and kernel sources;
- the training tokeniser.

### Roll back the website to Boop-1.7

Boop 2 became the default on 28 December 2026. To go back:

1. in `models/registry.json`, set `"default": true` on `boop-1.7` and `false` on `boop-2`;
2. update `test_boop_2_is_the_default` in `tests/test_boop_2_release.py` to match;
3. push to `main`. The Pages workflow redeploys.

Visitors who have already chosen Boop 2 keep it until they pick another model; to withdraw it from the site too, also
set its `status` to `withdrawn` in the registry. Released files are never deleted, so every Boop stays downloadable.

## 4. Verification on 18 December 2026

- **Backup dataset.** All 17 `.pt` files are present at their exact byte sizes. The checksums above were computed from
  the downloaded copies before upload.
- **Released models.** All five releases (`boop-1-v1.0.0` to `v1.7.0`) are present. Every asset that GitHub reports a
  digest for matches the checksum in `models/*/config.json`, with no mismatches.
- **Live site and `main`.** Both use `boop-1.7` as the default. `main` is at `9b5e8d4`.
- **Kaggle.** No kernel was running or queued.
