# Boop-1 vs Boop-1.1: evaluation summary

10 sampled replies per probe (temperature 0.7, top-k 15) with identical seeds for every model, plus one greedy reply.
Pass rates count sampled replies; 'greedy' is the share of probes whose greedy reply passes.

## Categories (sampled replies)

| Category | boop-1 | boop-1.1 |
|---|---|---|
| copying | 0.0% (0/190) | 64.7% (123/190) |
| arithmetic | 9.3% (13/140) | 10.7% (15/140) |
| emotion | 10.9% (23/210) | 31.9% (67/210) |
| relevance | 63.4% (203/320) | 69.1% (221/320) |
| context | 6.7% (6/90) | 26.7% (24/90) |
| boop-1 original | 53.7% (161/300) | 69.3% (208/300) |

## Difference (boop-1.1 - boop-1), per-probe mean with 95% bootstrap interval

| Category | Difference | 95% interval | Probes |
|---|---|---|---|
| arithmetic | +1.4 pts | -7.9 to +11.4 | 14 |
| boop-1 original | +15.7 pts | -0.0 to +32.3 | 30 |
| context | +20.0 pts | +1.1 to +44.4 | 9 |
| copying | +64.7 pts | +45.3 to +82.6 | 19 |
| emotion | +20.9 pts | +10.0 to +32.4 | 21 |
| relevance | +5.6 pts | -8.8 to +20.3 | 32 |
| all held-out | +21.6 pts | +13.2 to +30.0 | 95 |

## Groups

| Group | boop-1 sampled | boop-1 greedy | boop-1.1 sampled | boop-1.1 greedy |
|---|---|---|---|---|
| copying / greets a new name | 0.0% | 0.0% | 60.0% | 60.0% |
| copying / remembers a name after another turn | 0.0% | 0.0% | 75.0% | 75.0% |
| copying / repeats an unfamiliar word | 0.0% | 0.0% | 50.0% | 50.0% |
| copying / repeats a number | 0.0% | 0.0% | 82.5% | 75.0% |
| copying / copies a pet's name | 0.0% | 0.0% | 50.0% | 50.0% |
| arithmetic / seen facts, new wording: correct and restated | 0.0% | 0.0% | 8.3% | 0.0% |
| arithmetic / held-out facts: correct answer | 14.0% | 0.0% | 10.0% | 20.0% |
| arithmetic / counts to N (new wording) | 20.0% | 0.0% | 16.7% | 0.0% |
| emotion / positive news | 11.1% | 11.1% | 24.4% | 22.2% |
| emotion / negative news | 6.2% | 0.0% | 30.0% | 25.0% |
| emotion / negation | 20.0% | 25.0% | 52.5% | 75.0% |
| relevance / greeting | 90.0% | 66.7% | 100.0% | 100.0% |
| relevance / farewell | 40.0% | 66.7% | 76.7% | 100.0% |
| relevance / thanks | 20.0% | 33.3% | 33.3% | 33.3% |
| relevance / joke request | 83.3% | 66.7% | 66.7% | 66.7% |
| relevance / story request | 66.7% | 66.7% | 63.3% | 66.7% |
| relevance / song request | 75.0% | 0.0% | 100.0% | 100.0% |
| relevance / own name | 96.7% | 100.0% | 16.7% | 0.0% |
| relevance / creator | 100.0% | 100.0% | 100.0% | 100.0% |
| relevance / how are you | 73.3% | 66.7% | 96.7% | 100.0% |
| relevance / abilities | 5.0% | 0.0% | 85.0% | 100.0% |
| relevance / apology | 30.0% | 50.0% | 55.0% | 50.0% |
| relevance / compliment | 50.0% | 50.0% | 35.0% | 50.0% |
| context / another joke | 25.0% | 0.0% | 65.0% | 100.0% |
| context / asks why | 0.0% | 0.0% | 100.0% | 100.0% |
| context / accepts no | 5.0% | 0.0% | 0.0% | 0.0% |
| context / story about an unfamiliar animal | 0.0% | 0.0% | 2.5% | 0.0% |
| boop-1 original / name (seen phrasing) | 95.0% | 100.0% | 85.0% | 50.0% |
| boop-1 original / name (seen phrasing) [strict] | 75.0% | 100.0% | 45.0% | 0.0% |
| boop-1 original / name (unseen phrasing) | 90.0% | 100.0% | 66.7% | 66.7% |
| boop-1 original / name (unseen phrasing) [strict] | 70.0% | 100.0% | 53.3% | 66.7% |
| boop-1 original / creator (seen phrasing) | 100.0% | 100.0% | 100.0% | 100.0% |
| boop-1 original / creator (unseen phrasing) | 66.7% | 66.7% | 83.3% | 66.7% |
| boop-1 original / maths: correct answer (0-10) | 10.0% | 0.0% | 5.0% | 0.0% |
| boop-1 original / maths: copies the question's numbers | 2.5% | 25.0% | 100.0% | 100.0% |
| boop-1 original / animal sounds (right animal and sound) | 80.0% | 66.7% | 100.0% | 100.0% |
| boop-1 original / remembers user's name (unseen name) | 0.0% | 0.0% | 45.0% | 50.0% |
| boop-1 original / copies a new name when introduced | 0.0% | 0.0% | 100.0% | 100.0% |
| boop-1 original / says Boop when booped | 100.0% | 100.0% | 100.0% | 100.0% |

## Style, personality and repetition (all probe replies)

| Measure | boop-1 | boop-1.1 |
|---|---|---|
| replies | 1200 | 1200 |
| personality_marker_rate | 0.7317 | 0.6033 |
| says_boop_rate | 0.4175 | 0.3192 |
| exclamation_rate | 0.9833 | 0.9517 |
| repeated_sentence_rate | 0.0333 | 0.0042 |
| mean_distinct_2 | 0.9932 | 0.9961 |
| runaway_rate | 0.065 | 0.055 |
| empty_rate | 0.0 | 0.0 |
| copied_from_training_rate | 0.2533 | 0.4583 |
| mean_reply_chars | 70.1 | 60.4 |
| distinct_replies_per_probe | 9.78 | 9.45 |

## Losses (nats per character, lower is better)

| Split | boop-1 | boop-1.1 |
|---|---|---|
| boop1.1_val_boop_only | 1.6451 | 0.178 |
| boop1.1_val_all_text | 1.6971 | 1.5859 |
| boop1_v2_val_all_text | 0.2279 | 1.3284 |

## Held-out check

- Held-out probe prompts found word for word in the training data: 0
- Held-out names, words, pets and situations found in the training data: 0
- Boop-1's original probe prompts found in Boop-1.1's training data: boop!, what does a cow say?, what is 3 plus 4?, what is 6 plus 2?, what is 9 minus 5?, what is my name?, what is your name?, what noise does a sheep make?, what sound does a duck make?, what's 5 plus 5?, whats ur name, who are you?, who created you?, who made you?
