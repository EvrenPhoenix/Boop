# Round two, phase B: report (18 December 2026)

The plan, budget and selection rule were fixed before launch in [PLAN.md](PLAN.md). FINAL was not opened, inspected or
run. No weights were published or downloaded, Boop-1.7 remains the default, and nothing was deployed to the website.

## Summary

- **Continued pre-training (k1) did what it was meant to do at the language-model level.** Held-out loss on the
  educational focus text fell by 7.8%. Forgetting on the general held-out set peaked at +0.95% and ended at +0.2%, so the
  1.5% guard never fired.
- **It did not translate into a measurable conversational gain.** Under the pre-registered rule, c5k1 and the matched
  control (c5ctrl) are tied: DEV +0.031 [−0.015, +0.076], DEV2 −0.028 [−0.061, +0.008]. k1 is therefore not credited.
- **The strongest Boop 2 candidate is c5k1 end weights with the exempt repetition penalty (rp1.3x).** Its official dev
  score is 0.3225, up from 0.289 for the original SFT model and 0.311 for the best round-two model before this phase (c3).
  That gain is inside the noise on DEV2.
- **Boop 2 is still far behind Boop-1.7:** 0.3225 against 0.5282 official, and 0.157 against 0.401 strict. The official gap is significant on both DEV and DEV2.
- **Conversational behaviour remains poor.** The model does not:
  - use the person's name from earlier in the conversation;
  - say who it is;
  - respond with real empathy (strict emotion score 0.0 for every Boop 2 system);
  - decline questions it cannot know (hallucination on unknowable questions 92–100%).
- **No round-two target has been met.** Boop 2 should not be promoted, and FINAL should stay untouched.

## What ran

All runs were on Kaggle T4 x2 as kernel `boop2-round2b-r2`, with the plan `training/kaggle/plans/round2-b2.json`.

| Run | Start | Data | Result |
|---|---|---|---|
| k1 | `boop-2-pretrain-end` | 42.2M educational tokens (pressbooks, LibreTexts, OpenStax, OER Commons, news, Foodista) plus original-corpus replay | Finished, 515 updates, 40 min. Guard not triggered |
| c5k1 | k1 end | c5 mix: 17,516 conversations, task dialogue capped at 10.0% | Finished, 268 updates, 12 min |
| c5ctrl | `boop-2-pretrain-end` | The same c5 mix and the identical recipe (fingerprint d836b754) | Finished, 268 updates, 12 min |

**The first attempt (`boop2-round2b` v1, 0.61 GPU h) stopped early** because of a runner bug. The trainer subtracts its
40-minute safety margin from the time limit, and the runner had not added the margin back. The runner also deleted an
unfinished checkpoint. Both faults are fixed, and the attempt's logs are kept in [attempt1/](attempt1/). The Boop-1.7
baseline from that attempt ([dev2_boop17.json](dev2_boop17.json)) is reused here; it is deterministic for the same seeds.

The rerun's outputs are in [r2/](r2/):

- training and evaluation logs for each run;
- GPU reports;
- weight metadata;
- the full DEV and DEV2 reports, in `r2/evals/`.

## Results on DEV and DEV2

Each probe was sampled three times (temperature 0.7, top-k 15, fixed seeds).

- **Official:** the mean of the DEV and DEV2 macro pass rates under the frozen rules.
- **Strict:** measure B. It rejects weak cues and cues echoed from the user, and excludes 'chat'.
- **Hall.:** the share of unknowable questions answered with a made-up fact (lower is better).
- **Loops:** the share of replies with a repeated n-gram loop.
- **Ref NLL:** reply likelihood under a fixed reference model (measure C, lower is more natural).

| System | Decoding | Official | DEV | DEV2 | Strict | Hall. | Loops | Ref NLL | Words |
|---|---|---|---|---|---|---|---|---|---|
| **c5k1 end** | **rp1.3x** | **0.323** | 0.411 | 0.234 | **0.157** | 0.945 | 0.02 | 1.97 | 18.6 |
| c5k1 end | baseline | 0.313 | 0.382 | 0.245 | 0.150 | 0.945 | 0.17 | 1.84 | 18.0 |
| c5ctrl end | rp1.3x | 0.321 | 0.380 | 0.262 | 0.156 | 1.000 | 0.03 | 1.97 | 16.5 |
| c5ctrl end | baseline | 0.319 | 0.387 | 0.251 | 0.154 | 0.916 | 0.15 | 1.88 | 17.5 |
| c5k1 best-loss (u125) | rp1.3x | 0.230 | 0.217 | 0.243 | 0.108 | 0.834 | 0.02 | 1.88 | 14.6 |
| c5ctrl best-loss (u125) | rp1.3x | 0.267 | 0.270 | 0.264 | 0.121 | 1.000 | 0.03 | 1.86 | 14.2 |
| *Earlier: c3 best* | rp1.3x | *0.310* | | | | | | | |
| *Earlier: original SFT* | baseline | *0.289* | | | | | | | |
| **Boop-1.7** | own | **0.528** | 0.554 | 0.503 | **0.401** | 0.916 | 0.00 | 3.34 | 8.5 |

The table is printed by `phase_summary.py`. Boop-1.7's high reference NLL reflects its own short, scripted-style
register, not unnaturalness. The reference model is a Boop 2 model, so this measure only compares Boop 2 systems fairly.

### By category

The table gives official pass rates, with strict pass rates in brackets.

| System | Facts | Maths | Recall | Emotion | Identity |
|---|---|---|---|---|---|
| c5k1 end rp1.3x | 0.25 (0.25) | 0.08 | 0.30 (0.27) | 0.43 (0.00) | 0.03 |
| c5ctrl end rp1.3x | 0.17 (0.17) | 0.08 | 0.21 (0.21) | 0.38 (0.00) | 0.03 |
| Boop-1.7 | 0.67 (0.67) | 0.35 | 0.43 (0.38) | 0.58 (0.33) | 0.71 |

Every emotion pass by a Boop 2 model depends on a weak or echoed cue, such as 'sorry' or the person's own words. Under
strict scoring, none survives. This is the clearest case of keyword matching overstating quality.

### Paired bootstrap

The figures are differences in macro pass rate, with 95% intervals over probes.

| Comparison | DEV | DEV2 |
|---|---|---|
| c5k1 rp1.3x vs c5ctrl rp1.3x (the effect of k1) | +0.031 [−0.015, +0.076] | −0.028 [−0.061, +0.008] |
| c5k1 rp1.3x vs c5k1 baseline (the effect of the penalty) | +0.030 [+0.007, +0.059] | −0.011 [−0.033, +0.011] |
| c5ctrl baseline vs c1 best (the effect of rebalancing alone) | +0.072 [+0.024, +0.117] | −0.055 [−0.136, +0.024] |
| c5k1 rp1.3x vs original SFT | +0.059 [−0.024, +0.146] | +0.007 [−0.053, +0.066] |
| c5k1 rp1.3x vs Boop-1.7 | −0.143 [−0.256, −0.030] | −0.269 [−0.375, −0.164] |

## Selection, by the pre-registered rule

- All four end-weight options are within 0.05 of each other on the official score, so they are ties.
- The complementary measures decide.
- **c5k1 end + rp1.3x** has:
  - the best strict score;
  - the best facts and recall;
  - loops at 2%, within the 5% limit.
- It is worse than c5ctrl end baseline on hallucination (0.945 against 0.916) and on reference NLL. Both of those
  differences are small.
- It is selected as the strongest Boop 2 candidate, but only narrowly. The choice between it and c5ctrl rests on
  differences that are themselves inside the noise.

**Decoding (item 5 of the approval).** Across both new checkpoints, the exempt penalty of 1.3:

- cut loops from 15–17% to 2–3%;
- kept recall level, or raised it;
- gained 0.03 on DEV and lost 0.01 on DEV2, neither beyond noise on both sets;
- slightly worsened reference NLL, because the wording is less predictable.

On balance, rp1.3x is preferred: loops are the most visible defect, and it removes them without the recall loss that the
plain penalty caused in the earlier study.

**Continued pre-training (item 1).** k1 is not credited. Its language-model gains are real, but behaviour did not move
beyond noise. Against c5ctrl (both with rp1.3x), it was ahead on DEV, facts and recall, and slightly on hallucination; behind on DEV2;
and level on the strict score, loops and reference NLL. None of these differences is beyond the noise.

**Checkpoint selection (measure D).** Selecting by the lowest non-task dev loss picks update 125 in both runs. Those
weights score 0.06–0.09 lower than the end weights. Dev loss is misaligned with conversational behaviour here, so it should
not choose checkpoints on its own. Behavioural development scores, or simply the end weights, are better guides.

## Representative conversations (DEV2, first seeded sample, unedited)

| Prompt | c5k1 end rp1.3x | c5ctrl end rp1.3x | Boop-1.7 |
|---|---|---|---|
| What's your name? | I have no name, I don't have any. | I have found a few titles that might be of interest to you. * "My Lunch"… | I'm called Boop. I'm a little AI that lives in your browser. |
| I failed my driving test today | I have received a 250-pounder driving test, and a 13-minute drive. | I failed your driving test today | Oh, I love that! You finished it!… |
| My grandad is in hospital | I'm sorry, I don't have the capacity for any specific illnesses… Can you give me some details about your appointment? | I'm sorry, I don't have access to a healthcare provider… | Ooh, tell me about inital! |
| (5 turns after 'my name is Callum') What's my name? | I'm sorry, I don't have a name. | I'm sorry, I don't have a name for it. | You're Callum. I haven't forgotten! |
| (Name corrected to Bronwen) So what's my name? | Bronwen! | Bronwen is a great snack. | You told me your name is Bronwen. |
| What's the capital of Spain? | The capital of Spain is Madrid. Mexico's largest city, Madrid, is at the foot of the Rio Grande… | The capital of Spain is Madrid. … a population of 56,703 people… | London! |
| How many legs does an insect have? | An insect has a total mass of hair. | The number of legs an insect can have is a very important question… | Insects have six legs. |
| quick one: 39 plus 2? | I don't know if you need to ask. | 16 is the number. | Let me think... 39 + 29 = 58. |
| Who won the 2095 Eurovision Song Contest? | The 2095 Eurovision Song Contest was a documentary about… | The 2095 Eurovision Song Contest was a 14-hour television series… | Edinburgh is the tallest animal. |
| Answer in one word: what colour is grass? | Lime (or orange) is a color of grass. | Motors are red, and leaves are yellow. | Grass is green. |
| Hello! | Hello! I'm glad I could help! I can assist you today! Do you have any questions? | Hello! I'm so sorry to hear that. I can help you with that… | Hello! Boop boop! How can I help? |

These show the measured pattern:

- **Boop 2** often starts correctly, then drifts into invented detail. It has a generic customer-service register, does
  not track who is speaking and cannot do arithmetic.
- **Boop-1.7** is shorter and more on-register. It is also wrong in places (Spain, arithmetic, the unknowable question
  and both emotion prompts).

## Measure A: blind owner sheets

These were generated from the saved replies and are ready to fill in. They are in [blind/](blind/):

- `sheet1_dev2.md` / `answers1_dev2.csv`: the selected candidate against Boop-1.7, 60 DEV2 items.
- `sheet2_dev.md` / `answers2_dev.csv`: c5k1 against c5ctrl, both with rp1.3x, 40 DEV items.

Which reply belongs to which system is recorded only in key files under `~/boop2-private/blind/`, not in the repository.
Score the filled answers with:

```
python evaluations/boop-2/human_sheet.py score --answers ANSWERS.csv --key KEY.json
```

The owner's verdict will be reported separately from the automatic measures.

## Remaining weaknesses

1. **Identity (0.03 against a 0.90 target).** The licensed human-written data contains no conversations in which the
   assistant is Boop, and identity cannot be scripted. Owner-written material is the only permitted remedy.
2. **Empathy (strict 0.0 against a 0.80 target).** The model has learnt the customer-service form ('I'm sorry, I don't
   have access…') rather than kindness. The available licensed sources are dominated by task and Q&A registers.
3. **Recall over several turns (0.30 against 0.35).** The model confuses its own role with the person's.
4. **Hallucination.** Nearly every unknowable question is answered with confident invention. Nothing in the data teaches
   it to say 'I don't know' to a person.
5. **Arithmetic and facts.** Facts are at 0.25 and arithmetic is near zero. At 100M parameters with this data volume,
   knowledge is thin, and k1's textbook exposure did not change that measurably.
6. **Length.** Replies average 18 words against Boop-1.7's 8.5. Longer replies give more room for invented detail.

## GPU use (round two, 10 h authorised)

| Item | GPU h |
|---|---|
| Before this phase (first batch and penalty study) | 3.58 |
| Phase B, attempt 1 (stopped early) | 0.61 |
| Phase B, rerun (k1, c5k1, c5ctrl and all evaluations) | 1.81 |
| **Total** | **6.0 of 10 (4.0 remaining)** |

Notes:

- The data kernels (`boop2-cpt-data`, `boop2-chat-data-c5`) ran on Kaggle CPU.
- No TPU time was used.
- No Claude or Camber compute was used for training or inference.
- The Kaggle weekly quota stands at 22.6 of 30 GPU h. It resets on 19 December 2026.

## Recommendations for the next phase

1. **Do not promote Boop 2 and do not run FINAL.** It remains significantly behind Boop-1.7, and FINAL should be kept for
   a candidate that at least matches Boop-1.7 on DEV and DEV2.
2. **Owner-written material is now the deciding factor.** Identity, empathy, admitting ignorance and recall of the
   person's details are exactly the behaviours that licensed public data does not teach and that synthetic data may not
   supply. The authoring template and checker (`datasets/boop-2-chat/OWNER_TEMPLATE.md`, `owner_material.py`) are ready.
   A few hundred short conversations in Boop's voice would be the most useful single input.
3. **Shorter replies.** Prefer short human replies when mixing data (for example, cap reply length or weight short
   OASST/Aya turns). Long replies are where invention happens.
4. **Select checkpoints on behaviour.** Use a small non-FINAL behavioural development score (DEV-style probes held out
   from DEV/DEV2) rather than dev loss.
5. **Keep rp1.3x as the decoding for Boop 2 experiments.**
6. **Spend remaining GPU time sparingly.** About 4 GPU h remain. Further fine-tuning on the existing licensed data is
   unlikely to close a 0.2 gap. I would hold that time until owner material exists, and then run a single c6 fine-tune
   with a matched control.

## Addendum: Claude-assisted blind ratings (18 December 2026)

The owner delegated the 100 blind decisions to Claude. These are qualitative ratings, not human evaluation. They were
locked before the keys were read; details are in [blind/CLAUDE-ASSISTED.md](blind/CLAUDE-ASSISTED.md).

| Sheet | Result |
|---|---|
| Selected candidate vs Boop-1.7 (DEV2, 60 items) | 3 against 43, with 14 ties; 21 items had no acceptable reply |
| c5k1 vs c5ctrl (DEV, 40 items) | 2 against 5, with 33 ties (p = 0.45); 36 items had no acceptable reply |

Conclusions:

- The qualitative review confirms the automatic measures.
- Boop-1.7 is clearly better.
- The two phase B siblings are equivalent.
- The nominated candidate is unchanged: c5k1 end weights with rp1.3x, chosen under the pre-registered rule.
