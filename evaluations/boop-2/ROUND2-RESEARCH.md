# Boop 2, round two: research report (second phase)

18 December 2026. Research, scripts and data preparation only. **No training has been launched.**
FINAL has not been run or inspected, nothing is released, Boop-1.7 stays the default and TPU quota
is untouched.

## 1. Where we are

| | Dev score (mean of DEV and DEV2) |
|---|---|
| Original SFT | 0.289 (0.309 with repetition penalty 1.3) |
| c1 best snapshot | 0.310 |
| c3 best snapshot | 0.311 |
| Boop-1.7 on TEST (round one) | 45.0% (different set, for scale only) |

The fine-tuning experiments moved the score by about two points, which is within noise (section 5).
The failures sit in the base model and in the data, not in decoding:

- **Knowledge:** it says an insect has 2 legs and a day has 100 hours.
- **Identity:** it says 'Yes, I am ChatGPT'.
- **Empathy:** it often answers bad news like a booking agent.
- **Recall:** it rarely recalls a detail from five turns back.

The base model saw 1.56 billion tokens, about 15.5 per parameter. 60% of that was pre-1929 books,
Hansard and Gutenberg. Modern everyday educational text was about 12% (190M tokens).


## 2. Continued pre-training (item 2): proposal k1

**Strategy.** Start from `boop-2-pretrain-end` (not the fine-tuned weights) and make one pass over a
focus set of introductory, everyday-level educational text. 48 of every 128 rows replay the original
corpus. Learning rate peaks at 1e-4 (a third of the original peak) after 100 warm-up updates, then
falls on a cosine to 1e-5. Then repeat the conversational fine-tune on the new base (section 3) and
compare on DEV and DEV2 under the existing rules.

**Forgetting controls** (all built and tested on the CPU smoke test):

- Replay of the first build's rows (48,000 rows sampled).
- A guard that measures mean held-out bits per byte on the 12 original general sources before the
  first update, then stops the phase and keeps the weights if that figure rises by more than 1.5%.
- The best snapshot is chosen by held-out bits per byte, including a new focus held-out set drawn
  only from the first build's dev split.

**Data, measured** (boop2-cpt-data v2, Kaggle CPU, 18 minutes; v1 with a stricter rule gave 29.8M
tokens and was too recipe-heavy):

| Source (all from the first build's pinned downloads unless noted) | Licence (per document, verified) | Focus tokens |
|---|---|---|
| pressbooks | CC BY / CC0 / public domain | 21.2M |
| LibreTexts | CC BY / public domain | 12.4M |
| Common Pile news | CC BY | 3.2M |
| OpenStax *Physics* and *Statistics* (new, pinned files, 2 copies) | CC BY 4.0 (collection XML and LICENSE checked) | 2.1M |
| OER Commons | CC BY / public domain | 1.7M |
| Foodista (capped) | CC BY | 1.7M |
| **Focus set** | | **42.2M** |
| Replay of the original corpus | as first build | about 25M |
| **Training tokens in k1** | | **about 67M (515 updates)** |

**Selection rule** (fixed in advance; it never looks at answers):

- Reading grade at most 10.5 for news and recipes, 12 for textbooks.
- At least 250 words.
- At least 18 everyday-topic words per 1,000.
- A short list of advanced subjects is skipped.
- Documents sharing any 8-word sequence with any frozen probe set (FINAL included) are dropped.
- The first build's test documents are never used.

Samples show genuine introductory material: fractions, heat transfer, sedimentary rocks, nutrition,
vowel sounds. Some course-administration boilerplate still gets through.

**GPU cost:** about 0.6 h for k1, plus about 0.7 h to fine-tune and evaluate on the new base:
about 1.3 h in all.

**What it can realistically do.** This is a second pass over material the model has largely seen
once, plus a little new text. Expect lower held-out loss on educational prose and a small gain on
simple facts. It will not turn a 100M-parameter model trained on 1.6B tokens into a reliable
source of facts. My estimate is a few points on the fact category and nothing on identity,
empathy or recall, which CPT does not touch.

**Why not more.** The honest limit is data, not GPU time:

- **OpenStax:** I checked the licence of every current OpenStax book on GitHub. Almost all are
  **CC BY-NC-SA 4.0**, including *Prealgebra 2e*, *Concepts of Biology*, *Chemistry 2e*,
  *Astronomy 2e*, *College Physics 2e* and *US History*, despite the common description 'CC BY'.
  Only *Physics* (high school), *Statistics* and one government text are CC BY 4.0.
- **Simple English Wikipedia, Wikibooks/Wikijunior:** the best fit for everyday knowledge, but
  CC BY-SA. That is excluded by the current policy; it is **your decision**.
- **Common Pile YouTube:** CC BY per video (for example Khan Academy India), but the text is a
  Whisper machine transcription, not human writing. **Your decision**; excluded by default.
- **Common Pile CCCC:** rejected. The card promises a per-document licence field that the rows
  do not contain.
- **Common Pile Data Provenance Initiative:** rejected. It is mostly instruction sets, many of them
  AI-generated.
- **Tatoeba:** dropped as low value and uncertain provenance. Its CC BY 2.0 FR licence itself is
  verified.
- **CIA World Factbook:** discontinued; low value for prose.

## 3. Conversational data (item 3)

Licences checked at the source repository, not on dataset cards:

| Dataset | What the source says | Verdict |
|---|---|---|
| Taskmaster-4 | CC BY 4.0 (README) | usable, but more coffee-ordering task dialogue; not needed |
| CaSiNo | CC BY 4.0 (LICENSE) | licence fine; peers negotiating about their own lives would teach Boop to claim a life; not used as assistant turns |
| EmpatheticDialogues | original repo **CC BY-NC 4.0**; ParlAI README says CC BY 4.0 | conflicting: excluded (ask Meta if you want it) |
| PersonaChat, Blended Skill Talk, Wizard of Wikipedia | only a ParlAI `LICENSE_DOCUMENTATION` (CC BY 4.0, for documentation); PersonaChat and BST also teach invented personal lives | ambiguous: excluded |
| Topical-Chat | CDLA-Sharing-1.0 (share-alike for data; trained models are 'Results' without obligations) | **your decision**; excluded by default |
| Commonsense-Dialogues | CC BY-NC 4.0 | excluded |
| AnnoMI | no licence stated | excluded |
| AMI meeting corpus | CC BY 4.0 (manual annotations v1.6.2) | multi-party meetings; little value for Boop |

**Conclusion:**

- **Licensed human data.** No verified, permissively licensed, human-written corpus teaches
  empathy or Boop's identity.
- **Your own material.** This is the one real lever for those skills (section 6).
- **Problems inside the current mix.**
  - Task dialogues (Taskmaster and MultiWOZ) make up **40% of `mix_all`**, and their
    booking-agent voice leaks into replies. On DEV2, 'My grandad is in hospital' got 'the
    hospital is located at Hills Rd, Cambridge'.
  - Snapshot selection uses `sft.dev` loss, and half of `sft.dev` is task dialogue, so selection
    also favours that voice.
- **Proposed next fine-tune (c5, on the k1 base).**
  - Task dialogue capped near 10%.
  - OpenAssistant, Aya, QASC, GSM8K and SVAMP as now, plus your material three times.
  - Snapshot chosen on a dev set built from non-task sources only.
  - The task dev set is kept for monitoring.

## 4. Repetition penalty (item 4): measured

This was decode-only, on DEV and DEV2, for the two strongest checkpoints, with 8 decodings each
(Kaggle T4 x2, 1.28 GPU h; results in `results/round2/penalty/`). The baselines reproduce the first
batch exactly (0.3103 and 0.3114).

- `rpX` divides the logits of tokens already in the reply by X.
- `rpXx` does the same, but leaves punctuation and 71 common function words unpenalised
  (new, `rep_exempt`).
- 'Loops' is the share of replies that repeat a 4-word sequence.
- 'NLL' is each reply's mean negative log-likelihood (nats per token) under the same model
  without the penalty. It is a measure of how far the penalty pushes text from what the model
  finds natural; higher means less natural.

| Checkpoint | Decoding | Dev score | Loops | NLL | Recall* | Fact** |
|---|---|---|---|---|---|---|
| c1 best | baseline | **0.310** | 12.7% | 1.30 | 0.21 | 0.14 |
| c1 best | rp1.1 | 0.260 (worse on both sets, CI excludes 0) | 7.7% | 1.41 | 0.10 | 0.14 |
| c1 best | rp1.2 | 0.278 | 1.0% | 1.45 | 0.12 | 0.14 |
| c1 best | rp1.3 | 0.290 | 0.0% | 1.51 | 0.10 | 0.14 |
| c1 best | rp1.4 | 0.277 | 0.3% | 1.55 | 0.10 | 0.22 |
| c1 best | rp1.3x | 0.284 | 3.0% | 1.40 | 0.17 | 0.14 |
| c3 best | baseline | **0.311** | 13.3% | 1.34 | 0.30 | 0.08 |
| c3 best | rp1.3 | 0.298 | 1.0% | 1.55 | 0.17 | 0.08 |
| c3 best | rp1.4 | 0.271 (worse on DEV, CI excludes 0) | 0.0% | 1.57 | 0.17 | 0.08 |
| c3 best | rp1.2x | 0.311 | 3.7% | 1.42 | 0.27 | 0.08 |
| c3 best | rp1.3x | 0.310 | 1.3% | 1.45 | 0.24 | 0.14 |
| c3 best | rp1.4x | **0.315** | 1.0% | 1.45 | 0.22 | 0.08 |

\* Mean of the recall and copy categories (recall5, correction, copy-name, copy-code).
\** Mean of the DEV knowledge and DEV2 fact categories. The full table, with confidence intervals,
maths, emotion and identity, comes from `penalty_summary.py`.

**Findings:**

1. **The penalty never raises the pass rate significantly** on these checkpoints. The plain
   penalty often lowers it, significantly in two cases.
2. **It does remove loops:** from 13% to 0 to 1%. That is real; the original SFT looped in 32% of
   replies and there rp1.3 helped (0.289 to 0.309).
3. **The plain penalty costs naturalness and recall.**
   - Distortion rises by 0.2 to 0.25 nats per token.
   - Recall falls by about half, because answers that need to repeat a word, name or number are
     pushed away from it. For example, 'What's 9 times 6?' gets '9 times 6 is the number of
     people in a city' under rp1.3.
4. **Exempting function words and punctuation keeps most of the benefit at about half the
   cost.**
   - rp1.3x and rp1.4x hold c3's score (0.310 and 0.315) with loops at 1%.
   - Distortion stays at +0.1 nats.
   - The recall loss is smaller.
5. **Factual accuracy is unchanged within noise.** A decoding rule cannot supply knowledge the
   model lacks.

**Recommendation:**

- Use no penalty unless a candidate loops.
- If it loops, use an exempt penalty around 1.3, chosen on DEV and DEV2 before FINAL, as RULES.md
  requires.
- Do not use plain penalties at 1.1 to 1.2. They give the worst trade-off.

## 5. Is the evaluation fair to conversation? (item 5)

The benchmarks and scoring rules are unchanged. These are the measured weaknesses, all from DEV
and DEV2 outputs of the 17 earlier candidate-decoding runs:

1. **False passes on cue words.**
   - Every one of 29 'unknown' passes on DEV2 came from the word 'invented' inside a *fabricated*
     answer, e.g. 'Sir Algernon Pettibone invented a cylinder'. 'invented' is on the hedge list.
   - 103 of 110 emotion passes rest only on weak cues such as 'sorry' or 'understand', including
     'I'm sorry, I didn't understand your request'.
   - 63 of 71 clarify passes rest on a question mark or 'what'.
2. **Echo passes.** Passes satisfied only by words the user had already said:
   - 100% in humour;
   - 94% in 'meaning';
   - 87% in creative;
   - 79% in negation.
3. **Ceiling categories.** DEV2 'chat' needs only three words; every candidate scores 1.0. It is
   a tenth of the DEV2 macro score.
4. **False failures** exist too, though I have not measured how often: a kind, appropriate reply
   fails if it happens to use none of the listed words.
5. **Noise.** With 40 and 60 probes and 3 samples, the paired 95% interval for a difference
   between two candidates is about ±0.05 to ±0.06. Every difference among round-two candidates
   (0.29 to 0.31) is inside it.

Since FINAL comes from the same rule families (`probes_v2.build`), it shares these weaknesses. I
have not opened FINAL.

**Proposed additions** (complementary; nothing replaces the frozen scores):

- **A. Blind pairwise rating by you.**
  - 60 DEV2-style conversations, two candidates' replies side by side in random order, labels
    hidden.
  - You pick the better reply or 'equal'.
  - The sheet is generated from model outputs only, and I would score it after you return it.
  - This is the most direct measure of conversational quality.
- **B. Strict diagnostic re-score.**
  - Report alongside the official score a version that ignores cue words also present in the
    user's message, and the weak cues 'sorry', 'understand', '?' and 'invented'.
  - Labelled diagnostic, never used for promotion.
- **C. Naturalness.** Report the reply NLL above and loops for every candidate, as standard.
- **D. Snapshot selection** on a non-task dev set (section 3), so selection rewards the
  conversation we want.

## 6. Owner material (item 6)

- `datasets/boop-2-chat/OWNER_TEMPLATE.md` is the template: format, quantities and coverage
  topics, with no example conversations written by me.
- `owner_material.py check` and `convert` apply the data build's own screening. They flag lines too
  close to an evaluation item without revealing which, warn on American spellings, and reject a
  Boop reply used more than twice.
- **How much:** about 200 conversations at minimum (60 identity, 80 empathy, 60 recall), roughly
  10,000 words or 4 to 6 hours. About 440 is good.
- **Weighting:** each conversation is used three times in training, about 2% of the mix. Beyond
  roughly 500, variety matters more than volume.
- **Fixed on the way:** the old filter for other assistants' identities would have silently
  deleted owner lines such as 'I'm an AI made by Evren Phoenix'. Owner material now has its own
  narrower rule. Other assistants' names and 'as an AI language model' are still removed.

## 7. Proposed plan, costs and risks

| Step | What | GPU h | Needs your approval |
|---|---|---|---|
| k1 | Continued pre-training, 67M tokens, forgetting guard | about 0.6 | yes |
| c5 | Fine-tune on the k1 base: task dialogue capped near 10%, non-task dev selection, your material if ready | about 0.5 | yes |
| eval | DEV and DEV2 for k1+c5 and a c5 control on the original base, 2 decodings each | about 0.6 | yes (evaluation) |
| FINAL | Only for the single strongest candidate, once, under RULES.md | about 0.5 | later decision |
| | **Total proposed** | **about 2.2** | |

- **GPU used so far in round two:** 3.6 h of the 10 authorised (first batch 2.3 h, penalty study
  1.28 h). Kaggle shows 20.14 of 30 GPU hours this week; TPU 0.
- **Data preparation** used only Kaggle CPU sessions (boop2-cpt-data v1 and v2).

**Risks:**

- **Forgetting.** Guarded by replay and the stop rule; worst case, we lose 0.6 GPU h.
- **Selection noise.** Small DEV gains are within ±0.05; a fair test needs a larger margin.
- **Focus-set quality.** It is introductory, not elementary, and some boilerplate gets through.
- **Owner material.** Too little or too uniform material teaches a catchphrase rather than a
  skill.

**Realistic expectations.**

- The 55% main target and the 90% identity and 80% emotion targets are **not reachable** with
  licensed data alone.
- With your material, identity can plausibly rise well above today's 2 to 11%, and emotion above
  7 to 30%. That is not guaranteed.
- CPT may add a few points on facts.
- Recall above 35% is uncertain; it needs model capacity as much as data.
- My honest central estimate after k1 and c5 with your material is a dev score in the high 0.30s
  to low 0.40s, not 0.55. If that is not enough, Boop-1.7 should stay the default.

## 8. Decisions needed from you

1. **Approve k1 + c5 + evaluation (about 2.2 GPU h)?** Or c5 alone (about 1.1 h) if you would
   rather skip continued pre-training.
2. **Share-alike and machine-transcribed sources:**
   - Simple English Wikipedia and Wikibooks (CC BY-SA)?
   - Topical-Chat (CDLA-Sharing)?
   - Common Pile YouTube transcripts (CC BY, Whisper)?

   The default is no to all three.
3. **Will you write the owner material?** If yes, c5 waits for it; otherwise c5 runs without it.
4. **Evaluation additions A to D** as complementary reports?
