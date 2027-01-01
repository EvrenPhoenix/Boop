# Training Boop: the shared training system

This guide explains how Boop models from Boop 2 onwards are trained, resumed, moved between hardware and
exported. It should be enough to operate the system without any earlier conversation. Boop 1.x models
keep their own self-contained trainers in `training/boop-1*/`, and nothing here changes them.

**Status, 17 December 2026: Boop 2 training is paused by the owner. Do not start a training or
benchmark session, on either accelerator, without the owner's explicit permission.**

## Map

```
configs/models/boop-2.json   what to train: architecture, tokeniser, data build, training recipe (hardware-free)
configs/gpu/t4x2.json        Kaggle GPU T4 x2: precision, loss scaling, micro-batch candidates, session cap
configs/tpu/v5e-8.json       Kaggle TPU v5e-8: precision, calibration candidates, flash attention, session cap
training/common/             shared: config validation, data order, AdamW, engine, loop, checkpoints,
                             portable weights, pre-flight safety, command line
training/gpu/                PyTorch + CUDA + NCCL back-end and entry point (torchrun)
training/tpu/                PyTorch/XLA back-end and entry point (torch_xla.launch)
training/kaggle/             code bundles, data/evaluation kernels, the two trainer notebooks and their guards
notebooks/                   Notebook A boop-gpu-trainer.ipynb, Notebook B boop-tpu-trainer.ipynb
datasets/boop-2/             data acquisition and build (runs on Kaggle CPU), licences, build summary
evaluations/boop-2/          frozen probes, rules and the evaluation script (either back-end)
src/boop/                    the model (model2.py), tokeniser, quantisation and browser export
```

Both back-ends build the same PyTorch module (`boop.model2.Boop2`), use the same data order, loss
normalisation, optimiser, schedule and loop, and write the same checkpoint format. Only the device
layer differs: precision (float16 with loss scaling on T4, bfloat16 on TPU), gradient averaging (NCCL
or `xm.reduce_gradients`), attention kernel and launch. The TPU back-end uses PyTorch/XLA rather than
JAX for that reason: one model definition, no parameter mapping.

## The two notebooks

| | Notebook A: Boop GPU Trainer | Notebook B: Boop TPU Trainer |
|---|---|---|
| Kaggle | `evrenphoenix/boop-gpu-trainer` (private) | `evrenphoenix/boop-tpu-trainer` (private) |
| Git | [notebooks/boop-gpu-trainer.ipynb](../notebooks/boop-gpu-trainer.ipynb) | [notebooks/boop-tpu-trainer.ipynb](../notebooks/boop-tpu-trainer.ipynb) |
| Hardware | GPU T4 x2 (`NvidiaTeslaT4`) | TPU v5e-8 (`TpuV5E8`) |
| Runs | `training/gpu/train.py` under torchrun | `training/tpu/train.py` under torch_xla |
| Session cap (config) | 12 h, stop 40 min early | 9 h, stop 25 min early |

Each notebook has one settings cell. `ACTION = "none"` is the stored default: opening the notebook,
or running it as it is, starts nothing. `ACTION = "preflight"` runs every check and the device checks
without training. `ACTION = "train"` trains. `START` must be chosen explicitly: `"fresh"` or `"resume"`.

The git copies are generated from `training/kaggle/notebooks.py`. Do not edit them by hand: change the
generator and run `python training/kaggle/notebooks.py write`. A test fails if they drift. The Kaggle
copies embed a hash-checked bundle of the training code: Kaggle sessions run offline, so the code
travels inside the notebook. Each Kaggle version is therefore pinned to the exact code it ran.

## Launching training (only with the owner's permission)

Prerequisites: the Kaggle CLI is authenticated for `evrenphoenix` (credentials stay in the CLI's own
config, never in notebooks or git), and the data build `evrenphoenix/boop2-data-build` is complete. Kaggle was
cleared on 1 January 2027, so the data build must be made again and both notebooks pushed again first
([recovery notes](boop-2/RECOVERY.md)).

1. **Check quota and that nothing is running.**
   `kaggle quota` shows the hours used, remaining and the weekly reset. `kaggle kernels list --mine`
   followed by `kaggle kernels status <ref>` shows whether a session is queued or running.
2. **Optionally run a pre-flight session first.** Same as step 3 with `--set ACTION=preflight`. It uses
   a few minutes of accelerator time.
3. **Start a fresh run** (Boop 2, GPU):
   ```
   python training/kaggle/notebooks.py push gpu --out ~/boop-private/kaggle \
       --set ACTION=train --set START=fresh --run --owner-authorised
   ```
   For the TPU, use `push tpu`. The command refuses without `--owner-authorised`, refuses while any
   Boop kernel is queued or running, and refuses `ACTION=none` with `--run`. It attaches the accelerator
   only for this push.
   From the Kaggle website instead: open the notebook, choose the accelerator in the side panel, set
   `ACTION` and `START`, then *Save Version*, *Save & Run All*.
4. **Watch it.** `kaggle kernels status evrenphoenix/boop-gpu-trainer` reports QUEUED, then RUNNING.
   QUEUED means waiting for hardware, not training. `kaggle kernels logs -f evrenphoenix/boop-gpu-trainer`
   streams the log: pre-flight, the device check, the chosen execution mode, then one JSON line every 50
   updates with loss, learning rate, gradient norm, tokens per second and the estimated time left in the
   phase. Held-out bits per byte follow every 1,000 updates.
5. **Stop early** if needed: *Stop session* in the notebook's Kaggle page (Code, Your Work, the
   notebook, Active Events). The CLI cannot cancel a session; `kaggle kernels delete` removes the whole
   notebook and was the only CLI way on 17 December 2026. A stopped session keeps only what it saved.
   Checkpoints are written every 22 minutes and the trainer stops itself before the session cap.

## Resuming

The trainer resumes from the newest checkpoint that is complete, checksum-valid and compatible:
same recipe fingerprint, tokeniser and data build. It searches `OUT/checkpoints` and everything under
`/kaggle/input`. Corrupt or incompatible files are reported and skipped.

1. Attach the finished session's output as an input of the next session. Kaggle CLI:
   `--resume-from evrenphoenix/boop-gpu-trainer`. Website: *Add Input*, *Your Work*, the notebook.
2. Push with `--set START=resume --set SKIP_DEVICE_CHECK=True`. For TPU resumes, also set the calibrated
   `BATCH`, `ACCUM` and `ATTN` from the first session's report.
3. The data stream continues exactly: the order of rows is a pure function of the update number, so
   the next batch is identical whatever the number of devices.

Refusals protect the run. `START=fresh` stops if a compatible checkpoint is attached or present. Use
`--allow-fresh-over-checkpoints` only deliberately. `START=resume` stops if there is nothing to resume
or the newest checkpoint already finished every phase. An output folder held by a live run (a
`RUN.lock` file with a live process id) is refused.

*Unverified:* whether a Kaggle notebook can attach its own previous version's output. If Kaggle refuses,
push the session as a separately named notebook: use `--out` and edit the slug, or use
`training/kaggle/make_kernel.py`'s `--slug` and `--kernel-source` pattern, which attaching kernel
outputs has already proved (the data build read the acquisition kernel's output this way).

## Budgets and stopping conditions

| Setting | Effect |
|---|---|
| hardware `session.cap_hours`, `safety_margin_minutes` | save and stop before Kaggle ends the session |
| `MAX_HOURS` / `--max-hours` | stop earlier |
| `MAX_UPDATES` / `--max-updates` | stop after this many updates in this session |
| `STOP_AFTER_PHASE` / `--stop-after-phase` | stop when a phase ends; the resume starts the next phase |
| SIGTERM or SIGINT | one coordinated save, then a clean stop (checked every 20 updates) |
| non-finite loss or gradient norm | stop at once; the last checkpoint is intact |
| float16 overflow (GPU) | that update is skipped and the loss scale halved; more than 24 in a row stops the run |
| development metric rising 3 evaluations running | a warning in the log (no stop) |

## Outputs of a session

```
checkpoints/ckpt-p<phase>-u<update>.pt + .json   resumable (2 newest kept, verified on write)
weights/<model>-<phase>-end.pt + .json           portable weights at the end of each phase (never overwritten)
snapshots/best-<phase>.pt, <phase>-u<update>.pt  model-only, for selection and evaluation
train_log.jsonl, eval_log.jsonl                  training and held-out monitoring
gpu_report.json / tpu_report.json                pre-flight, device checks, calibration, timing, memory, counters
```

## Checkpoints and portable weights

* A **checkpoint** resumes training exactly: weights, AdamW moments and step count, phase and update
  cursor, token counters, RNG, the GPU loss scale and the full plan. It is back-end neutral: CPU tensors
  under parameter names. A GPU checkpoint resumes on the TPU trainer and the reverse. A TPU checkpoint
  has no loss scale, so the GPU trainer starts from its configured scale.
* A **portable weights file** holds the model only, as float32 with provenance and a SHA-256 sidecar.
  Use it for evaluation, the browser export and fresh starts (`INIT_WEIGHTS`, fresh optimiser). It
  cannot resume a run identically.
  `python -m training.common.weights export CHECKPOINT.pt OUT.pt` converts one;
  `python -m training.common.weights verify OUT.pt` checks one.

Moving between GPU and TPU therefore needs no conversion step. Attach the other trainer's output and
resume. The micro-batch and accumulation may differ: the global batch of 128 rows of 1,024 positions is
the same on 2 GPUs or 8 chips.

What is verified: host tests load a GPU-engine checkpoint into the TPU engine and back with identical
weights and optimiser state, and round-trip weights files (`tests/test_training_system.py`). A CPU run
stopped after 3 updates and resumed ends bit-identical to an uninterrupted run
(`tests/smoke_gpu_backend_cpu.py`). *Not yet verified on accelerators:* a real GPU-to-TPU or
TPU-to-GPU resume. Expect small numerical differences from the hardware's arithmetic (float16 against
bfloat16), not identical continuations.

## Pre-flight checks (every session, before any weight is touched)

Config consistency, including the parameter count, batch divisibility and phases. The data build's
`SHA256SUMS.txt` must match the config, and every training and development array its checksum
(`--verify-data quick` checks presence only). The tokeniser must match on SHA-256, vocabulary, special
tokens and the build's round trip. The checks also cover free host and accelerator memory, the start
mode against the checkpoints found, and the output lock. Then the device checks run.

GPU: exactly two T4s and NCCL all-reduce. On full checks only, also: identical start, loss
normalisation against a single-device reference, float16 against float32, disjoint rank rows,
replicas equal after 3 updates, exact checkpoint reload and rejection of a corrupted checkpoint, then
eager against compiled timing.

TPU: the eight-chip topology, collectives, the same normalisation and replica checks, bfloat16
autocast, flash attention against plain attention, micro-batch calibration, CPU fallbacks,
recompilation, and an exact save, reload and next-step test.

## Configuring a new Boop model

1. Copy `configs/models/boop-2.json` to `configs/models/<name>.json`. Change `name`, `model`
   (architecture: vocabulary, width, layers, heads, head dimension, feed-forward width, context; set
   `parameters` to the exact count, which the validator recomputes), `tokenizer`, `data` and `training`
   (phases, learning rates, batch, evaluation, checkpoint interval).
2. Validate: `python -c "from training.common import config; print(config.load('<name>', 't4x2')['recipe_sha256'])"`.
3. A different architecture family needs a module in `src/boop/` and a branch in
   `training/common/config.py` (`architecture`) and `engine.py`. Hardware configs need changing only
   for new hardware or new micro-batch candidates.
4. Train with `--set MODEL=<name>`. Changing anything in the model config changes the recipe
   fingerprint, so old checkpoints no longer resume into it. That is deliberate.

## Data

The Boop 2 data is built on Kaggle CPU by `datasets/boop-2/acquire.py` (kernel `boop2-data-acquire`)
and `build.py` (kernel `boop2-data-build`). Their outputs are the training inputs; keep both kernels
once they are rebuilt (the originals were deleted on 1 January 2027).
Counts and checksums are in `datasets/boop-2/build-summary.json`, and licences in
`datasets/boop-2/DATA_LICENSES.md`. No document text goes into git or logs. To rebuild, run
`python training/kaggle/make_kernel.py --stage data-build --out DIR` and push that folder; this is CPU
only. Rebuilt data has a new `SHA256SUMS.txt`: update `data.sha256sums_sha256` in the model config
deliberately. The tokeniser was trained with `tokenizers` 0.23.3. Version 1.0 moved the trainer API, so a
rebuild needs a 0.x release (pinned in `requirements-training.txt`); `build.py` stops at once if the
image lacks it.

## Monitoring compute

`kaggle quota` prints GPU and TPU hours used, remaining and the reset time. On 17 December 2026,
15:50 UTC: GPU 1.64 of 30 hours, TPU 0 of 20, resetting at 00:00 UTC on 19 December. Kaggle counts
session wall time, including time spent in checks and calibration.

## Recovering from a failed session

1. Read the report's `error` and `traceback_tail` (`kaggle kernels output <ref> --file-pattern 'report'`)
   or the log (`kaggle kernels logs <ref>`).
2. A failed pre-flight or device check means nothing was trained: fix the cause and push again.
3. A failure during training leaves the last periodic checkpoint. Resume from it. Checkpoints are
   written to a temporary name, read back, checksummed and only then published, so a crash cannot
   leave a half-written checkpoint that would be trusted.
4. If the session hit Kaggle's hard limit before saving, the output may be missing entirely. The
   safety margin exists to prevent this: lower `MAX_HOURS` if sessions run long.

## Exporting for deployment

Export portable weights or a best snapshot for the browser with `src/boop/export2.py` (int8 and int4
formats, see [exporting weights](exporting-weights.md) and [browser inference](browser-inference.md)).
Evaluate first with `evaluations/boop-2/eval2.py` on either back-end
(`training/kaggle/make_kernel.py --stage eval-dev-gpu` and similar), following
`evaluations/boop-2/RULES.md`.

## Verification status

| | Implemented | Host-tested | Tested on the accelerator |
|---|---|---|---|
| GPU device checks (identity, all-reduce, normalisation, float16, replicas, reload, corrupt checkpoint) | yes | yes (gloo, stand-in model) | yes, on 17 Dec 2026 with the pre-refactor version of the same logic, one T4 x2 session; not yet with this code |
| GPU calibration, torch.compile on T4, training throughput | yes | control flow only | **no** |
| Full GPU training session, periodic checkpoints, persistence of outputs | yes | yes (CPU stand-in) | **no** |
| SIGTERM handling when Kaggle stops a session | yes | no | **no** |
| TPU back-end (torch_xla in the Kaggle image, eight-chip checks, flash attention, calibration) | yes | the engine builds on CPU; checkpoint portability | **no**: TPU sessions have never run |
| GPU <-> TPU checkpoint and weights portability | yes | yes | **no** |
| Notebooks inert by default; push guards | yes | yes | Quick Save checked on 17 Dec 2026: Kaggle renders the notebook to HTML on a CPU for about 7 s, executes no cell, attaches no accelerator; quota unchanged |
| A notebook attaching its own previous output | documented | no | **no** |
| Evaluation on GPU (`eval2.py --backend gpu`) | yes | generation loop only | **no** |

## Pending hardware validation

Each item below needs an accelerator session, so it waits for the owner's explicit permission. Nothing
here has been run. Run them in this order; each later one depends on the earlier ones.

| # | Session | Command (add `--run --owner-authorised` only when authorised) | Expected cost | Passes when |
|---|---|---|---|---|
| 1 | GPU pre-flight | `notebooks.py push gpu --out DIR --set ACTION=preflight --set START=fresh` | about 10 min of GPU | `gpu_report.json`: `ok`, every pre-flight item `ok`, `device_check` complete (normalisation under 1e-4, float16 within 0.5%, replicas equal, reload exact, corrupt checkpoint rejected) |
| 2 | GPU throughput | as 1 with `ACTION=train`, `MAX_UPDATES=60` | about 15–30 min of GPU | `calibration` lists eager and compiled; `timing.steady50.tokens_per_s` recorded; checkpoint and phase-weights files written; the outputs persist after the session |
| 3 | GPU resume | `START=resume`, `SKIP_DEVICE_CHECK=True`, `--resume-from evrenphoenix/boop-gpu-trainer`, `MAX_UPDATES=20` | about 10 min of GPU | `resumed_from` names step 2's checkpoint; the loss continues smoothly; if a notebook cannot attach its own output, use the separately named kernel route above |
| 4 | Stop handling | during a run, *Stop session* in the Kaggle UI | minutes | the log shows `interrupt signal: saving and stopping` and a checkpoint (if Kaggle gives no grace period, record that) |
| 5 | TPU pre-flight | `notebooks.py push tpu --out DIR --set ACTION=preflight --set START=fresh` | about 15–30 min of TPU | `tpu_report.json`: `torch_xla` present, 8 workers, collectives, normalisation, flash attention `ok` (or plain attention chosen), a calibration choice, exact resume |
| 6 | Cross-hardware resume | TPU `START=resume` from a GPU checkpoint (and the reverse) | about 15 min each | resumes at the right update with a smooth loss (not bit-identical: float16 and bfloat16 differ) |
| 7 | Evaluation on GPU | `make_kernel.py --stage eval-dev-gpu` | about 30 min of GPU | `eval_dev.json` written; probe generation and bits per byte complete |
| 8 | Browser WebGPU on real GPUs | the site with `?backend=webgpu` on named devices | none (not Kaggle) | tokens per second recorded per device and browser; equal greedy text to WebAssembly |

Only once steps 1–3 pass is a production run worth starting. Its length then follows from the measured
throughput: 1.56 billion pretraining tokens plus the dialogue phase, within the 12-hour GPU sessions and
the weekly allowance shown by `kaggle quota`.
