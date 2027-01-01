# Boop 2 recovery: where everything is and how to get it back

This file lists locations only. It contains no credentials, private URLs or private material. The Kaggle API credential
lives only in the environment's own secure credential mechanism (the Kaggle CLI configuration of the session). It is
never in git, notebooks, logs or this file.

Unreleased Boop 2 weights are private research artefacts. Do not publish them, and do not attach them to a GitHub
release, unless a release under [RELEASE-PLAN.md](RELEASE-PLAN.md) has passed the promotion rules.

**Kaggle was cleared on 1 January 2027.** The owner had every named Kaggle notebook (kernel), with its outputs, and
every dataset on the account deleted. Anything that was only there is gone, unless the owner holds another copy. The
released models are safe in git: see section 4.

## 1. Where each kind of artefact lives

| Artefact | Where it is |
|---|---|
| Source code, configs, recipes, evaluation code, probe sets, results, reports | GitHub `EvrenPhoenix/Boop`, branch `main`, and every clone |
| Boop 2.1.0 full-precision weights (`c17f`) | Branch `assets/boop-2.1`, in nine parts; release `boop-2-v2.1.0` |
| Boop 2.0.0 full-precision weights (`c16k`) | Branch `assets/boop-2`, in nine parts; release `boop-2-v2.0.0` |
| Boop 2 browser files (int8) | `models/boop-2.1/browser` and `models/boop-2/browser` |
| Boop 2 tokeniser (training copy) | `models/boop-2.1/tokenizer.json` and `models/boop-2/tokenizer.json`, SHA-256 `a8770b16…1120` |
| Boop-1.7 baseline for evaluation | `models/boop-1.7/boop-1.7.pt` and `tokenizer.json`; also a GitHub release |
| Boop-1.7 TEST probes used with it | `datasets/boop-1.7/v6/test_probes.jsonl` |
| Released Boop 1.x models | `models/`; releases `boop-1-v1.0.0` to `boop-1-v1.7.0`; branches `assets/boop-1` to `assets/boop-1.7` |
| Boop-1.8 research (paused) | Code and results only: branch `claude/boop-1.8`, draft PR #5 |

### Deleted with Kaggle

| Artefact | Was in | What can be done now |
|---|---|---|
| Original pre-trained and fine-tuned weights, and the resumable SFT state | `boop-gpu-trainer`, `boop2-checkpoints-backup` | Retrain |
| Continued pre-training weights, k1 and k3 | `boop2-round2b-r2`, `boop2-cpt-k3`, `boop2-checkpoints-backup` | Retrain |
| Unreleased conversation runs (c1 to c15, c16, c17k) and the weight soups | `boop2-chat-exp`, `boop2-round2b-r2`, `boop2-phaseb-*`, `boop2-phaseb-best` | Retrain. The recipes and results are in git |
| Pre-training, continued pre-training and conversation data builds | `boop2-data-build`, `boop2-cpt-data`, `boop2-cpt-k2-data`, `boop2-chat-data*` | Rebuild: see section 3 |
| Conversations written by open models | `boop2-open-gen-*`, `boop2-targeted-gen`, `boop2-open-colab`, `boop2-targeted` | Generate again; the text will not be identical |
| Private progress log, blind-sheet keys, data-build logs | `boop2-private-records` | Nothing. The blind sheets and ratings are in git under `evaluations/boop-2/results` |
| Boop-1.8 weights and training shards | `boop18-main`, `boop18-pilot`, `boop18-*` datasets | Retrain from the branch |

**What this means for new work.** The only Boop 2 weights left are the two releases. Fine-tune from `boop-2.1.pt` or
`boop-2.pt` with a fresh optimiser (section 3); starting from an earlier base means training that base again.

## 2. Checksums (SHA-256)

Weights that survive:

| File | Run | SHA-256 |
|---|---|---|
| `boop-2.1.pt` | `c17f` | `b1a183ff8cae379152d1e9331c51e332ecb508b7f750ce8a2e0caa46d041b555` |
| `boop-2.pt` | `c16k` | `69919e8c50ca9ca668338c44ef08420639a432778645dc889666e42c70d70f64` |

The 17 files below were in the deleted `boop2-checkpoints-backup`. Their checksums are kept only to identify a copy, if
one turns up.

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
| `phaseB_k1-cpt-end.pt` | k1 end (was the preferred base for fine-tunes) | `5c99e70d45f651ff79d4048e4366a65ed824061832b91d9659fa5081085256f5` |
| `phaseB_k1-cpt-u00514.pt` | k1 snapshot, update 514 | `dea664750e070752293c04ded9ae2d3d7838c91c914b54e802919c9f41801f19` |
| `phaseB_c5k1-chat-end.pt` | c5k1 end (was the nominated candidate) | `84fc8bd516f6d667d10c5cd8966326025f0d408b78bf240bc49b8c283baa58a4` |
| `phaseB_c5k1-best-chat-u125.pt` | c5k1 loss-best | `3c878b57d249c0ec03b4e911b2d0da19884cfa47b2b25bd64ede6b55fed629ac` |
| `phaseB_c5ctrl-chat-end.pt` | Matched control, equivalent to c5k1 | `d7d181a915b6bd6137024618e4762ef77541e76df4ed1ee5b0ba499d3c9c6d6f` |
| `phaseB_c5ctrl-best-chat-u125.pt` | c5ctrl loss-best | `4212cd93416fa6440f4e4b218697f1c3c9ed8dcaff897f21c257de383b5d5d70` |

## 3. Recovery procedures

### Get the released weights back

From the repository root, `python scripts/download_assets.py boop-2.1` fetches the release file and checks it. Without
the release, join the parts on the assets branch:

```
git fetch --depth 1 origin assets/boop-2.1
mkdir -p /tmp/w && git archive FETCH_HEAD | tar -x -C /tmp/w
cat /tmp/w/boop-2.1.pt.part-* > /tmp/w/boop-2.1.pt
sha256sum /tmp/w/boop-2.1.pt     # compare with section 2
```

For 2.0.0, use `assets/boop-2` and `boop-2.pt`. Weights load with `--init-weights` (see
[docs/training.md](../training.md)).

The trainer also needs a `.json` sidecar with the same name beside the weights. The releases do not include it, but the
weights file holds the same metadata, so it can be rebuilt. Check the SHA-256 above first, then run this from the
repository root:

```
python - /tmp/w/boop-2.1.pt <<'PY'
import json, sys
from pathlib import Path
import torch
from training.common.checkpoint import sha256_file
p = Path(sys.argv[1])
meta = torch.load(p, map_location="cpu", weights_only=True)["meta"]
side = dict(meta, file=p.name, sha256=sha256_file(p), bytes=p.stat().st_size)
p.with_suffix(".json").write_text(json.dumps(side, indent=1))
PY
python -m training.common.weights verify /tmp/w/boop-2.1.pt
```

### Rebuild data

Run the build scripts as Kaggle CPU kernels through `training/kaggle/make_kernel.py`, in this order:

1. `data-acquire`, then `data-build` (`datasets/boop-2`);
2. `cpt-data` and `cpt-k2-data` (`datasets/boop-2-cpt`);
3. `chat-data` (`datasets/boop-2-chat`).

The scripts are deterministic given the same sources and seeds, but a source that has changed or gone offline will
change the result. The `SHA256SUMS.txt` files went with the kernels, so compare with the `build-summary*.json` files in
git instead.

### Before running any Kaggle stage

`training/kaggle/make_kernel.py` and the plans in `training/kaggle/plans` still name deleted kernels and datasets as
inputs. Each one must exist again before a stage that uses it will run. In particular, the evaluation stages and
`round2b-gpu` attach the dataset `boop2-baselines`. To recreate it, upload `boop-1.7.pt`, `tokenizer.json` and
`test_probes.jsonl` from the places in section 1 as a private dataset.

### Roll back the website to Boop-1.7

Boop 2 became the default on 28 December 2026. To go back:

1. in `models/registry.json`, set `"default": true` on `boop-1.7` and `false` on `boop-2`;
2. update `test_boop_2_is_the_default` in `tests/test_boop_2_release.py` to match;
3. push to `main`. The Pages workflow redeploys.

Visitors who have already chosen Boop 2 keep it until they pick another model; to withdraw it from the site too, also
set its `status` to `withdrawn` in the registry. Released files are never deleted, so every Boop stays downloadable.

## 4. Verification on 1 January 2027

- **Released weights.** `boop-2.1.pt` and `boop-2.pt` were rebuilt from the parts on `assets/boop-2.1` and
  `assets/boop-2`. Both match the checksums in section 2 and in `models/*/config.json`.
- **Tokeniser.** Both copies in `models/` match the recorded checksum of the training copy.
- **Boop-1.7.** `models/boop-1.7/boop-1.7.pt` matches `models/boop-1.7/config.json`.
- **Baselines.** The three files in git have the same names and sizes as those in the deleted dataset. Their contents
  were not compared before it was deleted.
- **Kaggle.** No datasets or models are left. Two entries titled '[Private Notebook]', with no name or address, are
  still listed and could not be identified.
- **Not checked.** The files attached to the GitHub releases, and the Boop 1 to 1.6 weights.
