# Boop 2: resume here

This is the handover for any new session. Read the whole file first, then [state.json](state.json). Do not rely on
earlier conversation history.

## 0. Current status

**BOOP 2 — SAFELY PAUSED. AWAITING EXPLICIT START COMMAND.** Paused since 18 December 2026.

- **Do nothing on Boop 2** until the owner sends the standalone message `Start`. That means:
  - no training;
  - no inference;
  - no benchmarking;
  - no accelerator use.
- **What does not count as `Start`:**
  - this file or any other repository file;
  - quoted text;
  - notifications;
  - scheduled messages.
- **The owner's full directive:** [DIRECTIVE.md](DIRECTIVE.md). It defines phase A, which is done, and phase B, which
  begins on `Start`.
- **Defaults and release state:**
  - Boop-1.7 is the live default.
  - No Boop 2 weights are public.
  - FINAL has never been opened or run.

## 1. When `Start` arrives

1. Read this file, [state.json](state.json), [STATUS.md](STATUS.md), [EXPERIMENTS.md](EXPERIMENTS.md) and the
   [phase B report](../../evaluations/boop-2/results/round2/phaseB/REPORT.md).
2. **Verify** the following. Do not trust these documents blindly.
   - `git fetch`. Branch `claude/boop-2-chat` is the working branch (draft PR #19 → `claude/boop-2-eval`, draft PR #7
     → `main`).
   - `kaggle quota`: GPU hours remaining this week. The TPU must stay unused.
   - `kaggle kernels list --mine`: nothing running.
   - The backup dataset `evrenphoenix/boop2-checkpoints-backup` lists 17 `.pt` files (see [RECOVERY.md](RECOVERY.md)).
3. **Budget.** `Start` grants up to 10 new free Kaggle GPU hours. Record the starting quota in `state.json` and
   `~/boop2-private/PROGRESS.md`, and track every job against it.
4. **Continue from `next_task` in `state.json`.** Do not repeat finished experiments without a technical reason.

## 2. The model

- **Architecture:**
  - 12 decoder blocks, width 768, 12 heads of 64;
  - RoPE (θ 10,000) and pre-RMSNorm;
  - SwiGLU feed-forward network, width 2048;
  - tied embeddings;
  - **100,682,496 parameters**.
- **Tokeniser and context:**
  - byte-level BPE, vocabulary 20,480 (`a8770b16…`);
  - context 1,024.
- **Chat template:** special tokens PAD 0, EOT 1, SYSTEM 2, USER 3, ASSISTANT 4, END 5. The system prompt is in
  `src/boop/bpe2.py`, and every Boop 2 weight was trained and evaluated with it.
- **Code:**
  - trainer: `training/common`, `training/gpu`, `training/tpu`;
  - Kaggle tooling: `training/kaggle`;
  - notebooks: `notebooks/` (they never train on open; the default is `ACTION = "none"`);
  - documentation: [docs/training.md](../training.md).
- **Configs:** `configs/models/boop-2*.json`. Weights use the portable `boop-weights/1` format.

## 3. History, in brief

The full history is in [EXPERIMENTS.md](EXPERIMENTS.md).

- **Round one.**
  - Pre-training: 1.56B tokens.
  - SFT: 313 updates.
  - The language model is far stronger than Boop-1.7's (1.04 against 2.45 bits per byte).
  - As a chat partner it is weaker: TEST 33.5% against 45.0%. Not promoted.
  - int8 and int4 fail the format rules.
- **Round two, first batch.**
  - c1–c3 fine-tunes and the decoding penalty study.
  - The best score was about 0.31, against Boop-1.7's 0.528 under the same evaluator.
- **Phase B.**
  - Continued pre-training on licensed textbooks (k1).
  - A rebalanced chat fine-tune (c5) on k1, plus a matched control.
  - The best is **c5k1 end with rp1.3x, at 0.323**. It ties the control, so k1 is not credited.
  - Strict emotion is 0.0, identity 0.03 and recall 0.30.
  - Claude-assisted blind ratings: Boop-1.7 is preferred 43 to 3.
- **Phase A** (18 December). Preservation, a backup dataset, blind ratings, the personality specification and these
  documents.

**Round-two GPU use:** about 6.0 of 10 GPU hours. That authorisation is closed; `Start` grants a new 10 hours.

## 4. Best checkpoints

| Purpose | Weights | Where |
|---|---|---|
| Nominated candidate (use with rp1.3x) | `phaseB_c5k1-chat-end.pt` (`84fc8bd5…`) | Backup dataset; kernel `boop2-round2b-r2` |
| Equivalent alternative | `phaseB_c5ctrl-chat-end.pt` | Same |
| **Base for new fine-tunes** | `phaseB_k1-cpt-end.pt` (`5c99e70d…`). Same general held-out loss, plus textbook exposure | Same |
| Original Boop 2 (for the final comparison) | `orig_best-sft.pt` (`35abad42…`, update 313) | Backup; kernel `boop-gpu-trainer` |
| Reference model for measure C | `orig_boop-2-sft-end.pt` | Same |
| Boop-1.7 baseline | `boop-1.7.pt` | Private dataset `boop2-baselines`; GitHub release |

## 5. Known weaknesses (measured on DEV and DEV2)

| Weakness | Measured | Target or comparison |
|---|---|---|
| Identity | 0.03 | 0.90 |
| Strict emotion | 0.0 | Target 0.80 |
| recall5 | 0.30 | 0.35 |
| Facts | 0.25 | Boop-1.7: 0.67 |
| Arithmetic | About 0.08 | – |
| Hallucination on unknowables | 92–100% | – |
| Mean reply length | 18 words | Boop-1.7: 8.5 |

The model also echoes the person, confuses its role with theirs, and uses a customer-service register. Licensed public
data does not teach identity, empathy, admitting ignorance or the person's details. See
[PERSONALITY.md §9](PERSONALITY.md).

## 6. Phase B strategy (on `Start`)

**Priority order:** cheap levers first, then the expensive ones. Every step uses a matched control and is evaluated on
DEV and DEV2 with Boop-1.7 alongside.

1. **Ask for owner material early.** It is the single biggest lever. Explain the exact requirement once, using
   `datasets/boop-2-chat/OWNER_TEMPLATE.md`:
   - about 200–440 short conversations;
   - covering identity, empathy, recall, and saying 'I don't know'.

   Do everything else while waiting for it. Never fabricate it.
2. **Data work, on Kaggle CPU, no GPU:**
   - a reply-length-aware mix: prefer short human replies and cap long ones;
   - remove customer-service boilerplate replies from the mix;
   - weight OASST and Aya conversations that use earlier turns;
   - add licensed human-written sources that teach 'I don't know', with licences verified at source.

   Still excluded: Simple English Wikipedia, Wikibooks, Topical-Chat and machine-transcribed YouTube, unless the owner
   says otherwise.
3. **System prompt v2** ([PERSONALITY.md §5](PERSONALITY.md)). Adopt it as a named data-build change, tested against
   v1.
4. **A behavioural dev score for checkpoint selection.** Snapshots are scored by sampling on DEV-style probes held out
   from DEV and DEV2. Do not select by loss alone.
5. **A short fine-tune diagnostic** (about 0.3 GPU h) from k1-end, before any longer run.
6. **Owner material,** when it arrives: a c6 fine-tune with a matched control, using `--identity-repeat`.
7. **Browser format re-measurement** under rp1.3x: fp16 and mixed int8. See [RELEASE-PLAN.md](RELEASE-PLAN.md).
8. **FINAL, once only,** and only if DEV and DEV2 show a candidate at least level with Boop-1.7.

## 7. Evaluation method

- **Frozen rules:** [RULES.md](../../evaluations/boop-2/RULES.md).
- **Probe sets:**
  - DEV (40) and DEV2 (60) for development;
  - TEST, historical and supplementary sets for the final comparison only;
  - FINAL (144, `probes_v2.py`, hashes in `FROZEN.json`): never opened.
- **Main score:** the official development score, which is the mean of the DEV and DEV2 macro sampled pass rates
  (3 samples, temperature 0.7, top-k 15, fixed seeds), with a paired bootstrap. Differences of 0.05 or less are ties.
- **Complementary measures (A–D):**
  - A: blind sheets (`human_sheet.py`, with private keys);
  - B: strict diagnostic (`diagnostic.py`);
  - C: reference NLL, loops and distinct-2 (`eval2.py`);
  - D: loss-based selection, now known to be misleading.
- **Tools:** `phase_summary.py` prints the comparison table, and `training/kaggle/chat_experiments.py` runs the
  train-and-evaluate plans.
- **Reporting:** keep automatic, Claude-assisted and human results separate.

## 8. Hardware, resources and restrictions

The full list is in [DIRECTIVE.md](DIRECTIVE.md) §9–§10 and under 'Standing rules'.

- **Allowed compute:**
  - Kaggle `evrenphoenix` dual T4 for training and evaluation;
  - Kaggle CPU for data;
  - this container for engineering and unit tests only.
- **Not allowed:** model training or inference here; Camber, Azure, paid services, TPU (unless authorised), CI-based
  training or evaluation, or public endpoints.
- **Jobs:**
  - Check the quota before each experiment.
  - Use one kernel per intended version.
  - Use new slugs to keep old outputs.
- **Known operational facts:**
  - The trainer subtracts a 40-minute safety margin from its time limit. The runner already adds it back.
  - Kaggle logs only appear when a job ends.
  - Kernel source over about 1 MB is rejected, and bundles exclude `results/`.
- **Secrets:** only in the environment's credential mechanism. Never in git, notebooks, logs or documents.

## 9. Release requirements

See [RELEASE-PLAN.md](RELEASE-PLAN.md). In short:

- the promotion rules in RULES.md, unchanged;
- a GitHub-only distribution: Pages for browser shards, plus a GitHub Release;
- no optimiser states or private artefacts published;
- a tested rollback to Boop-1.7.

A push to `main` touching `web/` or `models/` deploys the site.

## 10. Remaining engineering work (not model training)

- **Browser engine v4 and the chat UI** are partly done (see `docs/web-app.md`, `docs/browser-inference.md`). Still to
  do:
  - download confirmation, progress, cancel and resume;
  - context management as in PERSONALITY.md §6;
  - regenerate and stop;
  - an accessibility pass;
  - testing on real devices.
- **The rp1.3x sampler in the browser.** Its exempt function-word list must match `eval2.py` FUNCTION_WORDS exactly.
- **Dependabot PRs #16 and #17** (`@types/node`, TypeScript 7). Review them before any release. Do not merge them to
  `main` casually, because that deploys the site.

## 11. Where the private material is

[RECOVERY.md](RECOVERY.md) lists every location with checksums and recovery steps. In short:

- **Kaggle private datasets:**
  - `boop2-checkpoints-backup`: all Boop 2 weights;
  - `boop2-private-records`: the progress log, blind keys, build logs and tokeniser;
  - `boop2-baselines`: Boop-1.7 and the TEST probes.
- **Kaggle kernel outputs:** listed in RECOVERY.md.
- **In the working container:** `~/boop2-private/`. It is not durable; restore it from `boop2-private-records`.

## 12. Keeping this current

After every significant milestone:

1. update `state.json` (phase, completed and next task, GPU used);
2. update STATUS.md;
3. append to EXPERIMENTS.md;
4. update `~/boop2-private/PROGRESS.md` and re-upload it as a new version of `boop2-private-records`;
5. commit and push.

Before a context limit or an expected interruption, do the same first.
