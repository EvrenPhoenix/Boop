# Boop 2 experiments: complete history

All accelerator work ran on Kaggle (account `evrenphoenix`) on dual T4 GPUs, except a TPU smoke check in the first
round. No model training or inference ran on Claude's or Camber's machines.

Scores are the **official development score**: the mean of the DEV and DEV2 macro sampled pass rates under the frozen
rules in [RULES.md](../../evaluations/boop-2/RULES.md). Differences of 0.05 or less are within the paired 95% noise.

## Round one (17–18 December 2026)

| Step | Kaggle kernel | What | Outcome |
|---|---|---|---|
| Data | `boop2-data-acquire`, `boop2-data-build` (CPU) | Licensed human-written corpus, BPE tokeniser (20,480), shards | See [datasets/boop-2/DATA_LICENSES.md](../../datasets/boop-2/DATA_LICENSES.md) |
| Trainer checks | `boop-gpu-trainer` (smoke runs A and B), `boop-tpu-trainer` | Two-GPU correctness; resume; TPU path | Passed; the TPU path is kept but unused |
| Pre-training | `boop-gpu-trainer` | 11,916 updates, 1.562B tokens, context 1,024 | Held-out 1.035 bits per byte |
| Fine-tuning (original SFT) | `boop-gpu-trainer` | 313 updates on 21,827 public conversations (39.8M tokens) | DEV 35.2%. Selected `best-sft` (update 313) |
| Evaluation | `boop2-eval-gpu` | TEST, historical, supplementary sets; int8 and int4 exports | TEST 33.5% against Boop-1.7's 45.0% (−11.5, CI −19.9 to −3.2). Not promoted. int8 and int4 fail the format rules |

Report: [evaluations/boop-2/README.md](../../evaluations/boop-2/README.md).

**Total training tokens to date:**

- original Boop 2: 1.602B, non-padding;
- k1 adds 67.5M;
- each c5 run is 17.2M.

The nominated c5k1 lineage has seen 1.562B pre-training tokens, plus 67.5M (k1), plus 17.2M (c5), which is 1.647B.

## Round two (18 December 2026; 10 GPU h authorised, about 6.0 used)

### Before any round-two result

- DEV2 (60 probes) and FINAL (144 probes) were frozen in `probes_v2.py` and `FROZEN.json`.
- FINAL has never been opened or run.

### Experiments

| Exp. | Kernel | Start | Recipe | Official dev | Notes |
|---|---|---|---|---|---|
| Original SFT, baseline decoding | `boop2-chat-exp` | – | – | 0.289 | rp1.3 gives 0.309; loops fall from 32% to 1% |
| c1 | `boop2-chat-exp` | pretrain-end | All chat sources, lr 1e-4, 4 epochs | 0.293 end, 0.310 best | |
| c2 | `boop2-chat-exp` | pretrain-end | No task dialogue, lr 1e-4, 6 epochs | 0.259 end, 0.305 best | Overfits after epoch 4 |
| c3 | `boop2-chat-exp` | sft-end | All sources, lr 5e-5, 3 epochs | 0.285 end, 0.311 best | |
| c4 | `boop2-chat-exp` | – | lr 2e-4 | Not run | The RAM pre-flight refused it (a false alarm, since fixed). Not repeated |
| Penalty study | `boop2-penalty-study` | c1 best, c3 best | 8 decodings | c3 rp1.4x 0.315 | Plain penalties hurt recall. The exempt penalty (`rp1.3x`, `rp1.4x`) keeps recall and cuts loops to 1% |
| Data: CPT | `boop2-cpt-data` v2 (CPU) | – | 42.2M tokens of educational text, plus replay | – | v1 was recipe-heavy and is superseded |
| Data: c5 | `boop2-chat-data-c5` (CPU) | – | Task dialogue capped at 10.0%. Non-task dev split | – | 17,516 conversations |
| k1 | `boop2-round2b-r2` | pretrain-end | Continued pre-training: 515 updates, lr 1e-4, 1.5% forgetting guard | – | Focus held-out −7.8%. General held-out +0.2% (peak +0.95%). Guard not fired |
| **c5k1** | `boop2-round2b-r2` | k1 end | c5, lr 1e-4, 4 epochs (268 updates) | **0.323 with rp1.3x**, 0.313 baseline | Nominated candidate |
| c5ctrl | `boop2-round2b-r2` | pretrain-end | Identical c5 recipe | 0.321 with rp1.3x, 0.319 baseline | A tie with c5k1: k1 not credited |
| Phase B, attempt 1 | `boop2-round2b` | – | – | – | Stopped early by a runner time-limit bug (0.61 GPU h). Fixed; logs kept |

Reference point: **Boop-1.7 scores 0.528** (strict 0.401) under the same evaluator.

**Reports:**

- [round two, first batch and research](../../evaluations/boop-2/ROUND2-RESEARCH.md);
- [phase B](../../evaluations/boop-2/results/round2/phaseB/REPORT.md);
- [Claude-assisted blind ratings](../../evaluations/boop-2/results/round2/phaseB/blind/CLAUDE-ASSISTED.md).

### Complementary measures introduced in phase B

| Measure | What it is | Where |
|---|---|---|
| A | Blind side-by-side sheets. The keys are private | `human_sheet.py` |
| B | Strict diagnostic: no weak or echoed cues; hallucination rate | `diagnostic.py` |
| C | Reply likelihood under a fixed reference model (`--reference-weights`), self-NLL, distinct-2, loops | `eval2.py` |
| D | Checkpoint selection on non-task dev loss | Trainer metric `sft_dev_loss` |

**Finding from measure D:** loss-chosen snapshots score 0.06–0.09 below the end weights. Do not select checkpoints by
loss alone.

## What worked

- **Two-GPU trainer.** Portable weights, a forgetting guard, a deadline margin and safe resume.
- **The exempt repetition penalty (rp1.3x).** It is the only decoding change that reduced loops without hurting recall.
- **Rebalancing task dialogue to 10%.** It removed booking-style replies to everyday remarks. The gain over c1 is
  significant on DEV only.
- **Continued pre-training on licensed textbooks.** It improves the language model without forgetting. The
  conversational gain is not measurable yet.

## What did not work, or is unproven

- **More fine-tuning epochs.** These overfit (c2).
- **Selecting checkpoints by loss.** It picks behaviourally worse weights.
- **Licensed public chat data alone.** It cannot teach:
  - identity;
  - empathy;
  - admitting ignorance;
  - multi-turn recall of the person's details.

  All Boop 2 variants have strict emotion 0.0, identity at most 0.07, and hallucinate on at least 83% of unknowable
  questions.

## Still open

- Owner-written conversations: the template and checker are ready.
- A reply-length-aware data mix.
- A behavioural dev score for checkpoint selection.
- The v2 system prompt ([PERSONALITY.md](PERSONALITY.md)).
- An int8 or mixed-precision browser format that passes RULES.md.

## Phase B (after the owner's `Start`, 20 December 2026; 10 GPU h for this cycle)

### Cycle 1 (kernel `boop2-phaseb-c1`, 0.82 GPU h including a failed first attempt)

All runs start from k1-end and use the c5 recipe (lr 1e-4, 4 epochs). Scores use rp1.3x on the end weights.

| Run | Data | Prompt | Official | DEV | DEV2 | Strict | Recall | Emotion | Identity | Hallucination |
|---|---|---|---|---|---|---|---|---|---|---|
| c5k1 (earlier) | c5 | v1 | 0.323 | 0.411 | 0.234 | 0.157 | 0.30 | 0.43 | 0.03 | 0.945 |
| c6p | c5 rebuilt | v2 | 0.284 | 0.332 | 0.236 | 0.137 | 0.25 | 0.35 | 0.01 | 1.00 |
| **c6** | c6: task dialogue 5%, replies at most 100 words, plus 3,000 SQuAD 2.0 reading conversations | v2 | **0.341** | 0.413 | 0.269 | 0.162 | **0.34** | 0.19 | 0.03 | 1.00 |

**Comparisons** (paired bootstrap, `compare.py`):

| Comparison | DEV | DEV2 |
|---|---|---|
| c6p vs c5k1 (prompt v2 alone) | −0.080 [−0.130, −0.028] | +0.003 |
| c6 vs c6p (data alone) | +0.081 [+0.007, +0.154] | +0.033 [−0.028, +0.095] |
| Boop-1.7 vs c6 | +0.141 [+0.015, +0.269] | +0.233 [+0.116, +0.349] |

**What this shows:**

- **The data changes help.** Recall reached 0.34, the best Boop 2 so far.
- **Prompt v2 does not teach identity.** The model still does not link 'your name' to 'Your name is Boop' in the system
  turn, even after training on reading passages placed there.
- **The emotion drop is mostly lost weak cues.** Strict emotion is 0 for every run.
- **SQuAD's 'not stated' replies did not carry over** to open unknowable questions. Hallucination is still at 100%.

**Context for the comparison with Boop-1.7.** Boop-1.7's dialogue data was 400,000 template conversations that Claude
wrote under the owner's direction, covering names, recall, feelings and Boop's identity
([datasets/boop-1.7/README.md](../../datasets/boop-1.7/README.md)). Boop 2's rules forbid that kind of data. The gap on
the identity, emotion and recall probes is therefore partly a difference in what each model is allowed to learn from,
not only in model quality.

### Cycle 2 (kernel `boop2-phaseb-c2`, 0.97 GPU h)

| Run | Data | Prompt | Official | DEV | DEV2 | Strict | Facts | Recall | Hallucination |
|---|---|---|---|---|---|---|---|---|---|
| c6r | c6 again, different data-order seed | v2 | 0.268 | 0.322 | 0.213 | 0.150 | 0.17 | 0.32 | 1.00 |
| c7 | c6 data with prompt v1 | v1 | 0.294 | 0.356 | 0.233 | 0.141 | 0.14 | 0.31 | 1.00 |
| c7s | as c7, with 6,000 SQuAD conversations | v1 | 0.335 | 0.432 | 0.239 | **0.195** | **0.31** | **0.44** | 0.92 |

**Training noise is as large as the effects being measured.** c6r differs from c6 only in data order, yet it is 0.074
lower:

| Comparison | DEV | DEV2 |
|---|---|---|
| c6r vs c6 | −0.091 [−0.170, −0.013] | −0.056 [−0.102, −0.011] |

The bootstrap intervals cover probe sampling only, not training variance. Single-run differences under about 0.08 are
therefore not evidence. This applies to:

- prompt v1 against v2;
- c6 against c6p;
- c5k1 against c5ctrl.

**What does hold.** More SQuAD reading conversations raised the strict score, facts and recall together:

| Comparison | DEV | DEV2 |
|---|---|---|
| c7s vs c7 | +0.076 [+0.026, +0.128] | +0.006 |

Cycle 3 checks this with two seeds per recipe and with weight averaging (soups).

### Cycle 3 (kernel `boop2-phaseb-c3`, 1.53 GPU h)

All runs use prompt v1 and start from k1-end. A soup is the plain average of its members' weights.

| System | What it is | Official | DEV | DEV2 | Strict | Recall | Emotion | Identity | Hallucination |
|---|---|---|---|---|---|---|---|---|---|
| c8a | c7s recipe (6,000 SQuAD), second seed | 0.305 | 0.367 | 0.244 | 0.186 | 0.38 | 0.26 | 0.02 | 0.92 |
| c8b | 9,000 SQuAD, seed 20261217 | 0.320 | 0.380 | 0.261 | 0.160 | 0.40 | 0.16 | 0.02 | 1.00 |
| c8c | 9,000 SQuAD, seed 20261220 | 0.298 | 0.348 | 0.247 | 0.164 | 0.36 | 0.16 | 0.02 | 0.83 |
| s7 | soup of c7s and c8a | 0.336 | 0.400 | 0.271 | 0.172 | 0.37 | 0.28 | 0.02 | 0.83 |
| **s8** | **soup of c8b and c8c** | **0.380** | **0.470** | **0.289** | 0.183 | 0.39 | 0.23 | 0.02 | 0.83 |
| s78 | soup of all four | 0.326 | 0.393 | 0.260 | 0.189 | 0.38 | 0.18 | 0.03 | 0.92 |

| Comparison | DEV | DEV2 |
|---|---|---|
| c8a vs c7s (same recipe, new seed) | −0.065 [−0.115, −0.017] | +0.005 [−0.049, +0.058] |
| c8c vs c8b (same recipe, new seed) | −0.031 [−0.078, +0.015] | −0.014 [−0.041, +0.012] |
| s8 vs c8b | +0.091 [+0.043, +0.143] | +0.028 [+0.002, +0.052] |
| s8 vs c8c | +0.122 [+0.080, +0.163] | +0.042 [+0.010, +0.074] |
| s8 vs c7s (previous best) | +0.039 [−0.009, +0.085] | +0.050 [−0.006, +0.105] |
| Boop-1.7 vs s8 | +0.083 [−0.028, +0.196] | +0.214 [+0.074, +0.355] |

**What this shows:**

- **Seed noise is confirmed.** A second seed of the c7s recipe scored 0.03 lower.
- **Averaging two same-recipe runs helped clearly.** s8 beat both of its members on DEV and DEV2, and it is the best
  Boop 2 so far (0.380).
- **Averaging across recipes did not help.** s7 only matched c7s, and the four-way s78 was below s8.
- **The remaining gap to Boop-1.7 is mostly DEV2.** Boop-1.7's DEV lead is no longer significant, but its DEV2 lead is
  (+0.21).
- **Identity is still not learnt.** Replies include 'Yes I am ChatGPT' and invented names. Strict emotion is about 0.02,
  and invented answers to unknowable questions are still 83%.

Cycle 4 tests whether the soup gain holds: two more seeds of the 9,000-SQuAD recipe, their own two-way soup and a
four-way soup.

### Cycle 4 (kernel `boop2-phaseb-c4`, 1.00 GPU h)

Two more seeds of the 9,000-SQuAD recipe, to test whether s8's gain holds.

| System | What it is | Official | DEV | DEV2 | Strict | Recall | Emotion | Identity | Hallucination | Loops |
|---|---|---|---|---|---|---|---|---|---|---|
| c8d | seed 20261221 | 0.325 | 0.413 | 0.237 | 0.151 | 0.39 | 0.24 | 0.02 | 0.92 | 0.047 |
| c8e | seed 20261222 | 0.333 | 0.383 | 0.283 | 0.164 | 0.35 | 0.22 | 0.03 | 1.00 | 0.067 |
| s8de | soup of c8d and c8e | 0.302 | 0.393 | 0.211 | 0.159 | 0.35 | 0.26 | 0.02 | 1.00 | 0.030 |
| s8x4 | soup of c8b, c8c, c8d and c8e | 0.291 | 0.335 | 0.247 | 0.146 | 0.29 | 0.22 | 0.02 | 0.83 | 0.037 |

| Comparison | DEV | DEV2 |
|---|---|---|
| s8de vs c8d | −0.020 [−0.076, +0.035] | −0.026 [−0.070, +0.019] |
| s8de vs c8e | +0.009 [−0.024, +0.044] | −0.072 [−0.116, −0.027] |
| s8x4 vs s8 | −0.135 [−0.194, −0.078] | −0.042 [−0.100, +0.018] |
| c8e vs s8 | −0.087 [−0.137, −0.043] | −0.006 [−0.056, +0.044] |

**The soup gain did not replicate.** s8de fell below its members, and the four-way soup fell below s8. Four seeds of the
same recipe scored 0.298 to 0.333, a mean of 0.32. s8 (0.380) is still the best measured Boop 2. It was picked from
about 15 systems scored on the same DEV and DEV2 probes, though, so part of its lead is very likely a favourable draw.
Expect about 0.32 to 0.35 on fresh probes.

### Phase B conclusion (after 4.32 of 10 GPU hours)

Every change open to Boop 2 under its rules now lands on the same plateau, about 0.30 to 0.34 official dev:

- prompt v1 or v2;
- reply caps;
- 3,000, 6,000 or 9,000 SQuAD reading conversations;
- new seeds;
- weight soups.

Boop-1.7 is at 0.528. The release targets are not reachable this way:

- **Identity is about 2% (target 90%).** No licensed human-written dataset says that Boop is Boop or that Evren Phoenix
  made it, and the model does not take this from the system prompt.
- **Strict emotion is about 2% (target 80%).** Most replies echo the user or change the subject.
- **Invented answers to unknowable questions are still 83 to 100%.**
- **Recall (0.35 to 0.44) is the one target met.** The repetition rate (3 to 7%) is close to its target.

More runs of the same kind would spend GPU hours on differences smaller than the noise, so the remaining 5.68 hours are
kept. The next step needs material only the owner can provide (see STATUS.md, 'What is needed from the owner').

**Sources considered and not used:**

| Source | Why not |
|---|---|
| QuAC | The Hugging Face card gives MIT for the loader. The data licence could not be verified at source |
| Persona-Chat and ConvAI2 | ParlAI's task list and README give no data licence; ParlAI's MIT licence covers the code only |
| EmpatheticDialogues | CC BY-NC per ParlAI. A non-commercial licence would restrict the published weights, which is the owner's decision |
| Synthetic-Persona-Chat and similar | AI-generated, which the rules forbid |

## Phase B with Boop's own material (owner's amendment, 21 December 2026)

The owner asked Claude to write Boop's conversations (DIRECTIVE.md, amendment). `datasets/boop-2-chat/boop_voice.py`
generates them deterministically from hand-written phrase banks; sums are computed by the program. Every user turn is
screened against the frozen probes' hashes, and facts and sums that Claude had seen in DEV or DEV2 are excluded.

All runs below use the 9,000-SQuAD recipe, prompt v1, rp1.3x and end weights. The controls are c8b and c8c, which used
the same data-order seeds.

| System | Boop-voice material | Official | DEV | DEV2 | Strict | Facts | Sums | Recall | Emotion | Identity | Invented answers | Loops |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c8b / c8c (controls) | none | 0.320 / 0.298 | 0.380 / 0.348 | 0.261 / 0.247 | 0.160 / 0.164 | 0.14 / 0.17 | 0.06 / 0.08 | 0.40 / 0.36 | 0.16 / 0.16 | 0.02 / 0.02 | 1.00 / 0.83 | 0.04 |
| c9a / c9b (cycle 5) | v1, 6,000 | 0.414 / 0.413 | 0.426 / 0.372 | 0.401 / 0.455 | 0.273 / 0.296 | 0.11 / 0.08 | 0.03 / 0.03 | 0.34 / 0.39 | 0.53 / 0.57 | 0.72 / 0.86 | 0.78 / 0.72 | 0.00–0.01 |
| s9 (soup of c9a and c9b) | v1 | 0.377 | 0.339 | 0.414 | 0.300 | 0.17 | 0.10 | 0.38 | 0.49 | 0.70 | 0.78 | 0.02 |
| **c10a** / c10b (cycle 6) | v2, 12,000 | **0.487** / 0.467 | 0.448 / 0.439 | 0.525 / 0.495 | 0.309 / 0.315 | 0.03 / 0.03 | 0.07 / 0.04 | 0.40 / 0.40 | 0.54 / 0.48 | 0.80 / 0.76 | 0.56 / 0.61 | 0.01 |
| c11a / c11b (cycle 7) | v3, 16,000 | 0.444 / 0.429 | 0.446 / 0.361 | 0.441 / 0.496 | 0.329 / 0.303 | 0.08 / 0.11 | 0.11 / 0.06 | 0.47 / 0.44 | 0.44 / 0.62 | 0.62 / 0.69 | 0.67 / 0.75 | 0.01–0.03 |
| Boop-1.7 | – | 0.528 | 0.554 | 0.503 | 0.401 | 0.67 | 0.35 | 0.43 | 0.58 | 0.71 | 0.92 | 0.00 |

| Comparison with Boop-1.7 | DEV | DEV2 |
|---|---|---|
| c9b | −0.181 [−0.272, −0.091] | −0.048 [−0.160, +0.062] |
| c10a | −0.106 [−0.198, −0.017] | +0.022 [−0.077, +0.120] |
| c10b | −0.115 [−0.194, −0.035] | −0.008 [−0.119, +0.106] |
| c11a | −0.107 [−0.200, −0.019] | −0.061 [−0.187, +0.064] |

**What this shows:**

- **Boop's own material is what was missing.**
  - Identity rose from 2% to 62–86%.
  - Emotion rose from 16% to 44–62% official, and from 2% to 28–37% strict. Boop-1.7 is at 33% strict.
  - Invented answers to unknowable questions fell from 83–100% to 56–75%. Boop-1.7 invents 92%.
  - Loops almost disappeared.
- **DEV2 is now level with Boop-1.7.** DEV is still about 0.11 behind, and the gap is significant.
- **Facts and sums are the remaining gap.** Boop 2 scores 0.03–0.11 on facts and 0.03–0.11 on sums; Boop-1.7 scores
  0.67 and 0.35. Replies such as 'Fungi make bees' show that the 100-million-parameter model, pre-trained on 1.6
  billion tokens, simply does not hold this everyday knowledge.
- **Version 3 did not help.** Its general-knowledge table, which leaves out every fact seen in a probe, did not carry
  over to the probe questions. The smaller identity share cost identity points.
- **Weight soups again failed to help** (s9).

**Gate 1 (RELEASE-PLAN.md) is not met.** No candidate is level with Boop-1.7 on DEV, so FINAL is not run. c10a is the
strongest Boop 2. It is preserved privately in `evrenphoenix/boop2-phaseb-best` (sha256 `d67ca31a…f823e`) beside s8.

**Disclosure.** One version-2 word-problem template, '… had N biscuits and ate M. How many are left?', shared eight
words with a frozen probe; this was found only when other numbers matched. The screen removed the exact matches, and
version 3 drops the template, but c10a was trained on the template with other numbers.

## Continued pre-training k2 on the TPU (21 December 2026)

About 2.08B tokens (FineWeb-Edu, Wikipedia and computed sums) from k1-end, with 32 replayed first-build rows in each
update.

The first submission (`boop-tpu-trainer` version 3) sat in the queue all day. A check of its start-up path while it
waited found that it could never have trained: the run draws 677,344 replay rows from 48,000, and sampling without
repeats raises an error at that size. Longer draws now use reshuffled passes over the replay rows; runs that fit keep
their earlier order. A CPU test with a tiny stand-in model now runs the shared training loop end to end. Version 4,
with the fix, was submitted at about 21:15 UTC.

Version 3 ran at 11:25 UTC on 22 December, about 25 hours after submission, and failed before reaching the replay
rows: `TPU initialization failed ... Expected 8 worker addresses, got 1`. This was the trainer's first start on real
TPU chips (versions 1 and 2 were quick saves that ran nothing). Kaggle presets `TPU_PROCESS_ADDRESSES=local`, and
PyTorch/XLA keeps preset values. Version 5 removes that variable and `CLOUD_TPU_TASK_ID` before launching, as
PyTorch/XLA's own Kaggle example does. Version 4, still queued, is expected to fail the same way.

Before version 5 was submitted, the TPU trainer (device check, training, save, resume and weights export) was run
here on one XLA CPU device with a tiny stand-in model and random data; all of it passed. XLA's CPU mode cannot
exchange data between devices, so the eight-chip collectives and flash attention remain untried until the real run.

## Conversations from an open-weight model (23 December 2026)

`datasets/boop-2-chat/gen_open.py`, Qwen3-30B-A3B (Q4_K_M, Apache 2.0) with llama.cpp on a Kaggle CPU. The trial run
kept 152 conversations in 18 minutes of generation (6.2 tokens a second; 22 minutes to build llama.cpp and fetch the
model). It showed single exchanges for the multi-turn styles, lower-case replies and guesses about things Boop cannot
see; all three are fixed in commit 31a42e4. Two 10-hour runs (seeds 1 and 2) started on 23 December.

Both finished at about 13:00 UTC: 3,068 conversations kept from seed 1 and 2,979 from seed 2 (6,047), at 6.1 to 6.3
tokens a second. The main rejection was a reply that was not the requested JSON (694 and 837). The c13 chat data build
adds them to the c10 recipe. None of this data has been used in training yet.

## k2 on the TPU: version 5 (23 December 2026)

Version 5 got past TPU start-up and stopped after 18 seconds in pre-flight: the k2 data was not at
`/kaggle/input/notebooks/evrenphoenix/boop2-cpt-k2-data/data`. A CPU session attached to the same three kernel sources
has it there, with the expected checksum, so the TPU session mounted its inputs differently or late (the version 5 log
does not say which). The trainer notebooks now look a configured input up by name when the exact path is absent, wait
up to five minutes for it and list `/kaggle/input` if it is still missing (commit 3430e9a). Not yet proved on a TPU.

## Conversations on Deepnote (23 December 2026)

Qwen3-4B (Apache 2.0) with `gen_open.py --model small` on Deepnote's free 2-CPU, 5 GB machine. The first trial kept
nothing: a background run is cut off after about an hour, and llama.cpp had started a thread for each of the host's
cores (fixed in commit 30cc310). The second trial kept 277 conversations in 30 minutes at about 8 tokens a second.
A sample of 24 was not good enough to train on: answers such as 'They make us sick' to why germs make us sick, a clear
question met with 'What are you asking about?', and muddled recall. No further runs; the trial output is not used.

## k2 on the TPU: versions 6 and 7 (24 December 2026)

- **Version 6** (submitted 23 December 13:32 UTC, ran about 28 hours later). Both inputs were found and pre-flight passed
  on all eight chips. The device check then ran out of chip memory in check 8: the single-chip FP32 reference gradient
  over 16 full-length rows needed 14.93 GB, with 14.62 GB free. No training was done.
- **Fix** (commit 62f7bfa). The check now uses the first 256 tokens of each row and builds the two gradients as separate
  programs. It also runs on one device, and the whole device check passed in an XLA CPU rehearsal (plain attention, so
  memory use on a real chip and flash attention are still unproved).
- **Version 7** submitted 24 December 18:29 UTC, with the same settings.

## Open-model conversations, runs s3 to s7 (24 to 25 December 2026)

Five Kaggle CPU runs of `gen_open.py` (Qwen3-30B-A3B, seeds 3 to 7, 11 h each), at the owner's request.

| Run | Kept | Not JSON | Duplicate | Other rejections |
|---|---|---|---|---|
| s3 | 2,689 | 1,163 | 22 | 7 |
| s4 | 2,896 | 1,227 | 34 | 5 |
| s5 | 2,562 | 1,280 | 21 | 32 |
| s6 | 2,611 | 1,328 | 37 | 16 |
| s7 | 2,692 | 1,100 | 23 | 19 |

13,450 kept in total. The figures come from the run logs. No sample has been read yet, because the output download was
rate limited, and none of these conversations is in any training data. Runs s8 to s12 started on 25 December.

### TPU trainer: attention fall-back (25 December 2026)

Found while version 7 was queued, by reading the code that has not yet run on a chip: the flash-attention check used
32-bit inputs although training passes bfloat16, and if flash had passed the check but failed in calibration the run
would have stopped. The check now covers both types, and a calibration with no fitting candidate under flash is
repeated with plain attention. Rehearsed on XLA CPU with a stand-in that fails in calibration (fell back, trained 20
updates, resume test equal). Version 7 was not resubmitted, to keep its place in the queue; any later submission or
resume includes the change.


## Final cycle, 27 December 2026

**Why.** Boop-1.7, about a ninth of Boop 2's size, learnt from 400,000 conversations. Boop 2's best run had about
20,000. The amount of conversation is the main thing left to change.

**Data `boop2-chat-data-c14`** (CPU build; 36.0 million tokens, 11.4 million of them targets):

| Source | Conversations in the mix |
|---|---|
| Boop-1.7's dialogue generator (`boop_classic.py`, Claude-written templates) | 165,747 |
| Open-model conversations (Qwen3-30B-A3B, Apache 2.0) | 33,954 |
| Boop's own material, voice version 2 (identity, counted twice) | 22,270 |
| SQuAD 2.0, OASST2, Aya, GSM8K, SVAMP, QASC, Taskmaster, MultiWOZ | 24,872 |

The generator's turns are screened against the frozen probes' hashes like every other source (47,325 conversations cut
short for overlap).

**Runs** (`boop2-phaseb-c9`, from k1-end, 4 epochs): c14a at peak learning rate 1e-4 (the cycle 6 value), c14b at 3e-4.

### c14 results (27 December 2026)

Both runs finished (about 1.9 hours of training each). DEV and DEV2, rp1.3x, against Boop-1.7 (paired bootstrap, 95%):

| Model | Official | Strict | Identity | Emotion | Recall | DEV vs Boop-1.7 | DEV2 vs Boop-1.7 |
|---|---|---|---|---|---|---|---|
| Boop-1.7 | 0.528 | 0.401 | 0.712 | 0.584 | 0.427 | – | – |
| c10a (previous best) | 0.487 | 0.309 | 0.80 | 0.54 | 0.40 | −0.106 | +0.022 |
| c14a (lr 1e-4) | 0.682 | 0.495 | 0.756 | 0.584 | 0.677 | +0.170 [+0.089, +0.250] | +0.136 [+0.047, +0.224] |
| c14b (lr 3e-4) | 0.660 | 0.524 | 0.911 | 0.767 | 0.681 | +0.132 [+0.028, +0.230] | +0.132 [+0.020, +0.251] |

c14b is the stronger candidate: higher strict score, identity above the 90% target, emotion close to 80% and fewer made-up
answers. Maths (0.33) and following an instruction's format are still weak. Reports are in
[results/final-cycle](../../evaluations/boop-2/results/final-cycle/).

**Next:** c15 adds about 109,000 conversations from Qwen3-14B (Apache 2.0), 9,000 written on Colab and 25,000 computed
sums (`boop2-chat-data-c15`); k3 continues pre-training from k1-end on T4 x2 over 500,000 rows of the k2 data.

## c15b, a weight average and c16 (27 December 2026, evening)

c15b is c14b's recipe on c15 (154,000 open-model conversations and 25,000 requested sums). DEV and DEV2, rp1.3x.
Official is the mean of the two sets.

| System | Decoding | Official | Strict | Maths | Facts | Recall | Emotion | Identity |
|---|---|---|---|---|---|---|---|---|
| Boop-1.7 | own | 0.528 | 0.401 | 0.348 | 0.666 | 0.427 | 0.584 | 0.712 |
| c14b | temperature 0.7 | 0.660 | 0.524 | 0.334 | 0.723 | 0.681 | 0.767 | 0.911 |
| c15b | temperature 0.7 | 0.695 | 0.529 | 0.792 | 0.778 | 0.687 | 0.492 | 0.867 |
| c15b | temperature 0.5 | 0.739 | 0.540 | 0.792 | 0.778 | 0.734 | 0.575 | 0.911 |
| average of c14b and c15b | temperature 0.7 | 0.674 | 0.561 | 0.570 | 0.528 | 0.722 | 0.666 | 0.855 |

- c15b at 0.5 is ahead of Boop-1.7 by 0.228 on DEV [0.126, 0.326] and 0.195 on DEV2 [0.087, 0.298].
- Emotion fell in c15b. The open-model conversations answer news with a generic 'That must feel…', and the data build
  repeated their emotional ones twice, which was meant only for OpenAssistant.
- The average lost most of c15b's gain in facts, so it is dropped.
- c16 removes the open-model 'feelings' conversations (21,598), does not repeat the other emotional ones and holds
  Boop's own voice material three times (32,600 examples). `boop2-phaseb-c12` trains it from k1-end.

### c16 result (27 December 2026, about 23:00 UTC)

c16 trained from k1-end (`boop2-phaseb-c12`). DEV and DEV2, rp1.3x.

| System | Decoding | Official | Strict | Maths | Facts | Recall | Emotion | Identity |
|---|---|---|---|---|---|---|---|---|
| c16 | temperature 0.7 | 0.725 | 0.572 | 0.750 | 0.555 | 0.745 | 0.692 | 0.811 |
| c16 | temperature 0.5 | 0.733 | 0.560 | 0.722 | 0.667 | 0.733 | 0.675 | 0.811 |
| c15b | temperature 0.5 | 0.739 | 0.540 | 0.792 | 0.778 | 0.734 | 0.575 | 0.911 |

- Against Boop-1.7, c16 at 0.5 is ahead by 0.189 on DEV [0.080, 0.294] and 0.222 on DEV2 [0.124, 0.316].
- Against c15b at 0.5 it is level: DEV −0.039 [−0.087, +0.006], DEV2 +0.027 [−0.033, +0.097].
- Removing the generic feelings replies worked: emotion rose from 0.575 to about 0.69 and the strict score rose.
  Identity fell to 0.81; several of those failures are replies such as 'I was created by Evren Phoenix' to 'who r u',
  which answer without saying 'Boop'.

An average of the c15b and c16 weights was also tried (on free Colab). It scored 0.694 at temperature 0.5 and 0.695 at
0.7, with facts near 0.55, so like the earlier average it is dropped.

### c16k: the same data from the extra pre-training (28 December 2026)

k3 continued pre-training from k1-end for 683M tokens (5,208 updates) on 500,000 rows of the k2 data. Held-out loss on
the new educational and Wikipedia text fell (for example 1.38 to 1.17 bits per byte on the full-Wikipedia sample), with
a small rise on the Common Pile sources (mean metric 1.037 to 1.056). c16k is c16's fine-tune from k3-end
(`boop2-phaseb-c13`).

| System | Decoding | Official | Strict | Maths | Facts | Recall | Emotion | Identity |
|---|---|---|---|---|---|---|---|---|
| Boop-1.7 | own | 0.528 | 0.401 | 0.348 | 0.666 | 0.427 | 0.584 | 0.712 |
| c16k | temperature 0.7 | 0.762 | 0.589 | 0.861 | 0.723 | 0.773 | 0.833 | 0.878 |
| c16k | temperature 0.5 | 0.773 | 0.609 | 0.861 | 0.723 | 0.778 | 0.850 | 0.900 |

- Against Boop-1.7 at 0.5: DEV +0.232 [+0.126, +0.339], DEV2 +0.258 [+0.155, +0.363].
- Against c15b at 0.5: DEV +0.004 [−0.046, +0.056], DEV2 +0.064 [+0.003, +0.132].
- c16k at temperature 0.5 is the candidate.

### The single FINAL run and the browser check (28 December 2026)

- `boop2-final-c16k` (T4 x2), run once: FINAL 0.742 (Boop-1.7 0.541), TEST 0.623 (0.450), historical 0.660 (0.603),
  supplementary 0.477 (0.280). Promotion conditions 1 and 2 pass. Identity (0.862) and emotion (0.778) missed the
  owner's targets.
- `boop2-quant-c16k`: int8 passes (+0.008% bits per byte, 95% identical greedy, DEV −0.74 points); int4 fails.
- Browser (free Colab, 2 virtual CPUs, WebAssembly): 40/40 greedy replies identical to the int8 Python evaluator,
  15.2 tokens a second, 553 MiB peak.
- Released as Boop 2.0.0.


### After release (28 December 2026)

- Deployed site, real Boop 2, desktop and emulated phone on free Colab: both tests pass (load from the web 12.8 s and
  5.3 s, WebAssembly; three scripted turns, then a reload from the browser's cache; no errors or outside requests).
- Deployed site, app and format 4 tests including 1.x parity with PyTorch: 20 of 20 pass.
- All 19 files listed in the release's `SHA256SUMS.txt` match.

## GPT-1 comparison, 28 December 2026

The owner asked for Boop 2 to be improved, not replaced, until it beats GPT-1. GPT-1 is
`openai-community/openai-gpt` (about 117 million parameters, 512 tokens of context). Scripts and results are in
[evaluations/boop-2/gpt1](../../evaluations/boop-2/gpt1/); everything ran on free Colab.

**Language benchmarks** (zero-shot, the same seeded sample of at most 1,500 questions for both, evaluation only):

| Benchmark | Boop 2.0.0 | GPT-1 | Difference, 95% interval (points) |
|---|---|---|---|
| HellaSwag | 29.5% | 23.7% | +3.3 to +8.1 |
| ARC-Easy | 39.1% | 35.3% | +0.9 to +6.4 |
| OpenBookQA | 24.6% | 25.4% | −4.6 to +2.8 |
| PIQA | 57.3% | 57.9% | −3.8 to +2.6 |
| WinoGrande | 49.3% | 52.8% | −7.3 to +0.3 |
| LAMBADA | 19.2% | 51.5% | −35.1 to −29.5 |

LAMBADA passages come from the book collection GPT-1 was trained on, over many more passes than Boop 2 has had of
anything. Fine-tuning on conversations will not close that gap.

**Chat** (`probes_v3.py`, frozen before any training; 55 DEV probes, strict automatic scoring). GPT-1 was never
trained to chat, so it was given four prompt formats at three temperatures and its best one kept (question and answer
form, temperature 0.3).

| System | Macro | Per probe | Greedy |
|---|---|---|---|
| Boop 2.0.0 | 0.612 | 0.642 | 0.623 |
| GPT-1, best format | 0.381 | 0.345 | 0.343 |

Boop 2.0.0's weakest DEV categories were clarifying questions, who-did-what, recall, correction, negation, advice and
instructions. The probes were written by Claude, and the scoring is automatic: treat small differences with caution.

**Next:** more conversations from Qwen3-14B aimed at those skills (`gen_vllm.py --mix`, with a shape filter for the
memory kinds), then two fine-tunes on data build c17 (`training/kaggle/plans/gpt1-c17.json`).

### c17 results and Boop 2.1.0 (1 January 2027)

Both runs finished on Kaggle on 28 December (c17f 43 minutes, 1,055 updates from the 2.0.0 weights; c17k 2 h 43 min,
4,220 updates from k3-end). Kaggle then refused output downloads ('too many requests') until 1 January. DEV, macro:

| System | Temperature 0.5 | Temperature 0.3 |
|---|---|---|
| Boop 2.0.0 | 0.612 | 0.645 |
| c17f | 0.669 | 0.715 |
| c17k | 0.676 | 0.718 |
| average of c17f and c17k | 0.677 | 0.703 |

- c17k at 0.3 was first picked and run on TEST (0.679). It restarts the conversation tuning from the pre-trained base,
  while the owner asked for the existing model to be improved. c17f carries on from the released weights and was level
  on DEV, so c17f replaced it and was also run on TEST. TEST has therefore been used for two candidates; the switch was
  made on the owner's requirement, before c17f's TEST result was known.
- TEST, macro: c17f at 0.3 0.687 (int8 0.680), 2.0.0 as released 0.635, 2.0.0 at 0.3 0.666, GPT-1 0.340. Per probe
  against 2.0.0: +0.027 [−0.019, +0.073]; at the same temperature +0.002 [−0.037, +0.046]. Within chance.
- Categories up: chat, who-did-what, negation. Down: correction (0.62 to 0.33), emotion, admitting ignorance.
- Benchmarks unchanged from 2.0.0 (HellaSwag 29.1%, ARC-Easy 39.4%, OpenBookQA 25.2%, PIQA 57.0%, WinoGrande 49.2%,
  LAMBADA 19.2%).
- Browser (free Colab, 2 virtual CPUs, WebAssembly): 40/40 greedy replies identical to the int8 Python model, 18.1
  tokens a second, 559 MiB peak.
- Released as Boop 2.1.0. 'Beats GPT-1' holds for chat, HellaSwag and ARC-Easy, not for LAMBADA.
- After release: all 19 files of `boop-2-v2.1.0` match `SHA256SUMS.txt`; the deployed site with the real Boop 2.1,
  desktop and emulated phone on free Colab, passed both tests (loaded from the web in 8.0 s and 2.6 s; three scripted
  turns, then a reload from the browser's cache; no errors or outside requests).
- Later on 1 January the owner had the Kaggle account cleared. Kernel outputs and datasets named anywhere in this log no
  longer exist; [RECOVERY.md](RECOVERY.md) lists what survives.
