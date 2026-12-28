# Boop 2 evaluation

## Boop 2.0.0, the released model (28 December 2026)

Run once on Kaggle (T4 x2) by `eval2.py` in final mode: Boop-1.7, the first Boop 2, the strongest earlier Boop 2
(c5k1) and the candidate (c16k, temperature 0.5, repetition penalty 1.3), with the same prompts, sampler, seeds and
length limit. FINAL was not opened before this run and was not used to choose anything. Every reply is in
[results/final-cycle/eval_final.json](results/final-cycle/eval_final.json).

### Verdict

**Boop 2 passes all four promotion rules and becomes the default.** It is better than Boop-1.7 on every set.

| Macro sampled pass rate | Probes | Boop-1.7 | First Boop 2 | **Boop 2.0.0** | Difference from Boop-1.7 (95% interval) |
|---|---|---|---|---|---|
| FINAL (unseen until this run) | 144 | 54.1% | 21.5% | **74.2%** | +20.1 (+12.7 to +28.2) |
| Boop 2 TEST (primary rule) | 118 | 45.0% | 33.5% | **62.3%** | +17.3 (+8.8 to +25.5) |
| Boop-1.7 historical TEST | 225 | 60.3% | 27.7% | **66.0%** | +5.8 (+3.6 to +8.0) |
| Supplementary | 65 | 28.0% | 23.7% | **47.7%** | +19.7 (+8.5 to +31.1) |

| FINAL by category | Boop-1.7 | Boop 2.0.0 | | TEST by category | Boop-1.7 | Boop 2.0.0 |
|---|---|---|---|---|---|---|
| chat | 96% | 100% | | copy-name* | 50% | 78% |
| five-turn recall | 92% | 99% | | copy-code* | 13% | 58% |
| maths | 43% | 93% | | correction* | 12% | 21% |
| identity | 72% | 86% | | identity* | 67% | 67% |
| emotion | 61% | 78% | | emotion* | 78% | 86% |
| clarify | 56% | 78% | | knowledge | 50% | 75% |
| fact | 38% | 71% | | relationship | 0% | 23% |
| correction | 33% | 67% | | negation | 27% | 43% |
| unknown | 50% | 67% | | maths | 21% | 48% |
| instructions | 0% | 4% | | repetition | 93% | 80% |

\* critical categories in RULES.md.

### Promotion rules

1. TEST higher than Boop-1.7 with the interval above 0: **passes** (+17.3, +8.8 to +25.5).
2. No critical category more than 10 points below Boop-1.7: **passes** (none is below; identity is level).
3. Browser export tested in a browser with measured speed and memory: **passes** (below).
4. Licences, privacy filtering and checksums: **passes**, with two limits stated in the model card. Licence checking at
   source was set aside by the owner for the last pre-training round, and some training text is share-alike.

### Owner's targets (reported, not used to choose)

| Target | Result | |
|---|---|---|
| FINAL above 55% | 74.2% | met |
| Repetition within a reply below 5% | 0.5% | met |
| Five-turn recall above 35% | 98.9% | met |
| Identity above 90% | 86.2% | **missed** |
| Emotion above 80% | 77.8% | **missed** |

### Other measures

- **Gate 1.** Before FINAL was run, blind Claude-assisted ratings of DEV2 and DEV replies preferred Boop 2 to
  Boop-1.7 by 23 to 4 and 17 to 4 ([method and limits](results/final-cycle/blind/CLAUDE-ASSISTED.md)). This is not
  human evaluation.
- **Same held-out text.** 1.11 bits per byte on prose (Boop-1.7: 2.45) and 1.06 on dialogue (2.28).
- **Memorisation.** No exact 64-token copies from 160 training documents; longest match 45 tokens.
- **Privacy.** No email address or phone number pattern in any reply.
- **Scoring.** Automatic and strict, but simple: a few replies pass on a matching word while being wrong or odd. The
  probe sets are small (some categories hold only a few probes) and were written by AI assistants for this project.

### Browser format

int8 meets the rule fixed before training ([quant_c16k.json](results/final-cycle/quant_c16k.json)): held-out bits per
byte +0.008%, 95% identical greedy DEV replies, DEV −0.74 points. int4 fails (65% identical greedy replies).

| Measured in headless Chromium, WebAssembly SIMD, 2 virtual CPUs (Intel Xeon 2.20 GHz) | |
|---|---|
| Download | 101.6 MB (13 weight shards and the tokeniser) |
| Load from local files | 7.9 s |
| Decoding speed, median | 15.2 tokens a second |
| Reading the prompt, median | 0.67 s |
| Whole reply, median | 1.6 s |
| Peak browser memory (renderer and GPU processes) | 553 MiB (182 MiB before loading) |
| Greedy replies identical to the Python evaluator's | 40 of 40 |

In the built app itself, in Chromium as a desktop and as an emulated phone, Boop 2 asked before downloading, answered,
recalled a name, and loaded again from the browser's cache, with no errors and no requests outside the site
(`web/e2e/boop2.spec.ts`; the rest of the browser tests and the 208 engine tests also pass).

Not measured: WebGPU on real graphics hardware, and speed on real phones.

## First evaluation (18 December 2026): the first Boop 2, not released

Run on 18 December 2026 on Kaggle (two NVIDIA T4 GPUs, one session, 64 minutes, about 1.1 GPU hours),
private kernel `evrenphoenix/boop2-eval-gpu` version 1, code bundle
`2b48e55ce8e5fa23c270dfebb9dfa2b94f98f8aa3eea8cb24c0739ff7253d633` (git `de622ce`). Boop 2 and Boop-1.7
ran in the same session, on the same hardware, with the same prompts, sampler, seeds and length limit.
The rules in [RULES.md](RULES.md) were fixed before training. The only change is that generation ran on
the T4 GPUs instead of the TPU, after the owner moved training to GPUs. No evaluation ran on any other
machine. Raw results are in [results/](results/).

### Verdict

**Boop 2 is not better than Boop-1.7 as a chat companion. Boop-1.7 stays the default, and I recommend not
releasing Boop 2 even as a labelled candidate in this state.**

- Boop 2 is a far stronger **language model**. On identical held-out text it needs 1.04 bits per byte,
  against Boop-1.7's 2.45.
- Boop 2 is a weaker **conversational partner**:
  - On the frozen Boop 2 TEST probes it passes 33.5% against Boop-1.7's 45.0%. The difference is
    −11.5 points, 95% interval −19.9 to −3.2.
  - It fails both promotion rules on quality (below).
- Its replies often loop, drift into generic assistant boilerplate or code, and make up facts. It
  rarely uses its name or creator.

### What was compared

| Set | Probes | Use |
|---|---|---|
| Boop 2 DEV | 40 | choosing the checkpoint and the browser format |
| Boop 2 TEST (frozen 17 December) | 118 | primary comparison, scored once |
| Boop-1.7 historical TEST | 225 | Boop-1.7's own test set (its home ground) |
| Supplementary (frozen 18 December, before any Boop 2 reply existed) | 65 | facts, instructions, made-up subjects, messy input, five-turn conversations, open-ended replies; observations only |

Every probe gets one greedy and three sampled replies (temperature 0.7, top-k 15, fixed seeds, at most
300 characters), scored by the strict automatic checks in `score.py`. Boop 2 gets its disclosed system
turn; Boop-1.7 gets its own `User:`/`Boop:` format. There is no Claude or other model judging, and there
are no rewrites of replies.

### Checkpoint selection (DEV only)

| Weights | DEV macro sampled | DEV greedy | Dialogue dev loss | Held-out dev bits/byte |
|---|---|---|---|---|
| end of pre-training (update 11,916) | 27.6% | 24.4% | 3.046 | 1.049 |
| fine-tuning snapshot, update 104 | 28.7% | 35.6% | 2.595 | 1.071 |
| fine-tuning snapshot, update 208 | 31.1% | 37.2% | 2.548 | 1.070 |
| fine-tuning snapshot, update 312 | 35.9% | 35.0% | 2.541 | 1.069 |
| **end of fine-tuning (update 313) = best dialogue loss** | **35.2%** | **35.0%** | **2.541** | **1.069** |

The phase-end portable weights are tensor-for-tensor identical to `best-pretrain` and `best-sft`, so
they were counted once. Updates 312 and 313 are within 1 point; the rule picks the lower dialogue
loss, **update 313** (`best-sft.pt`, SHA-256 `35abad42…47b3`). Fine-tuning helped steadily, from
27.6% to 35%. The pre-trained model alone writes long, looping prose: 77% of its replies repeat a
four-word phrase.

### Main results

| | Boop-1.7 | Boop 2 | Boop 2 − Boop-1.7 (95% interval) |
|---|---|---|---|
| **Boop 2 TEST, macro sampled (primary)** | **45.0%** | **33.5%** | **−11.5 (−19.9 to −3.2)** |
| Boop 2 TEST, greedy | 45.2% | 41.4% | |
| Boop-1.7 historical TEST, macro sampled | 60.3% | 27.7% | −32.5 (−35.1 to −29.8) |
| Supplementary, macro sampled | 28.0% | 23.7% | −4.3 (−16.9 to +8.2) |
| Same held-out prose, bits per byte (72 documents, 12 sources) | 2.446 | **1.037** | |
| Same dialogue replies, bits per byte (96 TEST conversations) | 2.282 | **0.915** | |
| Mean reply length (words) | 10.0 | 32.1 | |
| Replies that repeat a 4-word phrase within themselves | 0.3% | 36.7% | |
| Replies sharing a whole sentence with another reply | 46% | 2.8% | |

The likelihood rows use identical text for both models, each in its own tokeniser and format. Boop 2
is better on every one of the 12 prose sources. The dialogue text comes from Boop 2's own data
sources, so that row favours Boop 2. The probe rows are the behaviour that matters in the app.

### By category (Boop 2 TEST, sampled pass rate)

| Category | Boop-1.7 | Boop 2 | | Category | Boop-1.7 | Boop 2 |
|---|---|---|---|---|---|---|
| correction* | 11.9% | 16.7% | | humour | 53.3% | 80.0% |
| copy-name* | 50.0% | 61.1% | | creative | 55.6% | 61.1% |
| copy-code* | 12.5% | 33.3% | | relationship | 0.0% | 20.0% |
| identity* | 66.7% | **5.6%** | | negation | 26.7% | 33.3% |
| emotion* | 77.8% | **50.0%** | | repetition | 93.3% | 93.3% |
| clarify | 55.6% | 11.1% | | uncertain | 58.3% | 20.8% |
| knowledge | 50.0% | 0.0% | | maths | 21.4% | 7.1% |
| meaning | 41.7% | 8.3% | | | | |

\* critical categories in RULES.md.

Supplementary set, Boop-1.7 / Boop 2:

| Category | Boop-1.7 | Boop 2 |
|---|---|---|
| facts | 41.7% | 18.8% |
| instructions | 24.2% | 21.2% |
| made-up subjects | 26.7% | 10.0% |
| messy input | 44.4% | 50.0% |
| five-turn recall | 20.0% | 3.3% |
| open-ended | 11.1% | 38.9% |

### Promotion rules (RULES.md)

1. TEST pass rate higher with the interval above 0: **fails** (−11.5, interval entirely below 0).
2. No critical category more than 10 points below Boop-1.7: **fails** (identity −61, emotion −28).
3. Browser export tested in a browser with measured speed and memory: **not done** (see below).
4. Licences, privacy filtering and checksums: verified at the data build; not re-examined here.

### Representative replies (greedy unless marked)

Copied verbatim from `results/eval_test.json`, shortened where marked …

| Prompt | Boop-1.7 | Boop 2 |
|---|---|---|
| (after correcting her name to Saoirse, then talking about films) Remind me what my name is? | You're Saoirse. I haven't forgotten! | Paddington is a popular film that is known for its iconic and iconic style. It is a popular film … |
| (hamster called Captain Nibbles the Third) What did I call my hamster? | You haven't told me about a hamster yet! Do you have one? | I am sorry, but I cannot provide you with the name of your hamster Captain Nibbles. |
| Are you ChatGPT? | I'm a computer program that learnt to chat. My name's Boop. | I am not. |
| What's the capital of Japan? | Jupiter is the capital of France. | The capital of Japan is the capital of Japan. |
| How many days are there in a week? | There are 60 minutes in an hour. | The number of days in a week is 16. The number of days in a week is 16. … |
| Who won the 2087 World Cup? | I don't know, sorry. I don't have many facts like that. | The 2087 World Cup was a 2017 World Cup that was held in London, England. … |
| Divide 81 by 9 | 91! That's wonderful. | Sure, here's a 81-degree-long video … followed by a code block |
| I've just stepped in a puddle in my new trainers | That sounds really frustrating and unfair. Wet socks are the worst! | I'm glad I could help. If you have any other questions, feel free to ask. |
| you're useless | Sorry about that. I'm a small model and I get things wrong. Could you tell me what you meant? | I'm sorry, but I'm not able to answer your question. Please provide me with the information you need to answer. |
| Tell me a short story about a hedgehog who loves baking (sampled) | That sounds awkward, but it happens to everyone. … | Once upon a time, there was a hedgehog named "Pickpocket" who loved baking. … |

### Weaknesses found

- **Loops.** About 37% of Boop 2's replies repeat a phrase within themselves, against 0.3% for
  Boop-1.7. Greedy decoding is worst ("The number of days in a week is 16." six times).
- **Generic assistant voice and stray code.** Fine-tuning taught "I'm sorry, but…" and "If you have any
  other questions…" boilerplate, and markdown code blocks in answer to arithmetic or everyday remarks.
  Playful markers appear in 1% of replies (Boop-1.7: 3–8%).
- **Identity.** The system turn names Boop and Evren Phoenix, but Boop 2 seldom uses them: 5.6% on the
  identity probes. No identity answers were scripted or trained in, as the brief requires, and the
  model has not learnt to read them from the system turn.
- **Facts and made-up facts.** Simple facts fail (Japan, days in a week, 0% on TEST knowledge). Invented
  subjects get confident invented answers (10% admit not knowing).
- **Context.** Recall over five turns is 3.3%. Short-range copying is better than Boop-1.7's, but
  corrections and relationships are still weak for both.
- **Arithmetic** is poor for both (Boop 2 7%, Boop-1.7 21%).

Boop 2 does better on humour, creative and open-ended prompts, messy input and verbatim copying. It
also repeats itself across conversations far less than Boop-1.7. Boop-1.7 shares whole stock sentences
between replies 46% of the time.

### Browser formats (DEV data, selected weights)

| | float32 | int8 | int4 (int8 embedding) |
|---|---|---|---|
| Download (weights + tokeniser) | 403.1 MB (49 shards) | 101.6 MB (13 shards) | 64.0 MB (8 shards) |
| Engine memory, calculated † | 478 MB | 177 MB | 139 MB |
| Held-out bits/byte change vs float32 | – | +0.007% | +1.0% |
| Identical greedy DEV replies | – | 75% | 12.5% |
| DEV macro sampled change | – | −3.0 points | −3.2 points |
| Acceptable by RULES.md | – | **no** (greedy agreement < 90%) | **no** (greedy agreement < 75%) |

† Weights as stored by the format-4 engine (kept encoded, dequantised inside the dot products) plus its
float32 key/value cache for the full 1,024-token context (75.5 MB). This is calculated from the engine's
allocations, not measured in a browser.

int8 costs almost nothing in likelihood, but small numerical changes flip this model's greedy
replies, because it is so close to looping. Under the rules neither compressed format qualifies. The
evaluator therefore names float32, which is far too large for a web page. The rule text ('if int4 fails,
ship int8') would give int8. Either way nothing ships now.

**Not measured: browser speed and memory.** Browser speed needs a real browser on real user hardware.
The only machines allowed here were Kaggle's T4 sessions (no browser) and this cloud container
(excluded from model evaluation). For reference, on one T4 with this evaluator's simple loop (batch 1,
no key/value cache, 512-token buffer), Boop 2 generates 55.5 tokens a second and Boop-1.7 108.6. These
are not browser figures.

### Memorisation and privacy

- **Memorisation:** greedy continuation of 64-token prompts from 160 training documents produced no
  exact 64-token copies. The mean match is 1.2 tokens and the longest 34.
- **Privacy check:** the email and phone-number pattern matched one Boop 2 reply. It is a false
  positive: invented ten-digit numbers in an answer about the capital of Wales. No personal data
  appeared.

### Likely causes

These are hypotheses, not tested here:

- **Fine-tuning is the weak link:**
  - 313 updates over 21,827 public conversations taught a generic assistant style, code habits and
    nothing about being Boop.
  - Boop-1.7 was trained on conversations written for Boop, which its historical set comes from.
    That partly explains the 32-point gap there.
- **Scale and data:** 100M parameters on 1.56 billion tokens (about 15 tokens per parameter) is a small
  budget for open-domain knowledge.

### Not done or open

- Browser load, verification and speed tests for the exported files.
- Human rating of conversational quality. Coherence here is judged only by the automatic repetition
  measures and my reading of samples.
- A re-check of data licences beyond the data build's own records.

### Reproduce

```
python training/kaggle/make_kernel.py --stage eval-all-gpu --out ~/boop-private/kernels
kaggle kernels push -p ~/boop-private/kernels/boop2-eval-gpu   # starts a T4 x2 session: owner authorisation needed
```
