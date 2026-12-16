# Evaluating Boop-1.1 against Boop-1

Boop-1.1 was compared with Boop-1 on prompts neither model was trained on, using identical prompts,
sampling settings and random seeds. Scoring is strict and automatic, and every reply is published.

| File | What it is |
|---|---|
| [`prompts.py`](prompts.py) | The held-out probes and rubrics, written **before** dataset v3 and training |
| [`evaluate.py`](evaluate.py) | Runs any number of models on the probes and scores them |
| [`results/summary.md`](results/summary.md) | All scores: categories, groups, style measures, losses |
| [`results/samples.md`](results/samples.md) | For every probe, both models' greedy reply and first three samples, marked PASS or FAIL |
| [`results/results.json`](results/results.json) | Everything, including all 2,400 replies |
| [`name_check.py`](name_check.py) | A looser check on the name probes (see 'Rubric sensitivity') |

## Method

- **Held-out probes.** There are 95 probes in five categories: copying, arithmetic, emotion,
  relevance and context. They use names, invented words, numbers, pets, situations, phrasings and
  arithmetic facts that the dataset builder keeps out of training. The evaluator checks the
  training text again: no probe prompt appears in it word for word, and none of the held-out names,
  words, pets or situations appears at all.
- **Boop-1's original probes** (25 prompts from `evaluations/boop-1`, plus strict re-scores of its
  five name probes) are rerun for continuity. They are **not** held out from Boop-1.1: 14 of their
  prompts appear word for word in its training data, including 'whats ur name', which Boop-1's
  evaluation counted as an unseen wording.
- **Identical sampling.** Each probe gets 10 sampled replies (temperature 0.7, top-k 15, at most
  300 characters, the web app's defaults) and one greedy reply. Seed `20261215 + 1000 × probe + sample`
  is the same for both models. Generation follows the browser engine exactly (the seeded mulberry32
  sampler and the context-window rule, `src/boop/reference.py`).
- **Strict rubrics.**
  - A sum must be restated with the right answer last (`3 plus 4 is 7`).
  - A comforting reply must not also celebrate, and a celebrating one must not comfort.
  - A joke needs a question and a punchline.
  - Naming herself needs 'I'm Boop', 'my name is Boop' or similar. Merely containing 'boop' isn't enough: Boop-1's old rubric accepted that, so both are shown.
- **Statistics.** For each category, the difference is the mean per-probe change in pass rate, with
  a 95% bootstrap interval from resampling probes.

## Headline results

| Category (held-out) | Boop-1 | Boop-1.1 | Difference (95% interval) |
|---|---|---|---|
| Copying names, words and numbers | 0.0% | **64.7%** | +64.7 points (+45.3 to +82.6) |
| Emotion recognition | 10.9% | **31.9%** | +20.9 points (+10.0 to +32.4) |
| Context and follow-ups | 6.7% | **26.7%** | +20.0 points (+1.1 to +44.4) |
| Relevance to differently worded requests | 63.4% | 69.1% | +5.6 points (−8.8 to +20.3) |
| Arithmetic and counting | 9.3% | 10.7% | +1.4 points (−7.9 to +11.4) |
| **All held-out probes** | | | **+21.6 points (+13.2 to +30.0)** |
| Boop-1's original probes (not held out) | 53.7% | 69.3% | +15.7 points (0.0 to +32.3) |

Copying, emotion and context improved by margins well clear of the noise. Relevance and arithmetic
did not change measurably.

| Losses (nats per character) | Boop-1 | Boop-1.1 |
|---|---|---|
| v3 validation split, Boop's lines | 1.645 | **0.178** |
| v3 validation split, all text | 1.697 | 1.586 |
| Boop-1's v2 validation split, all text | **0.228** | 1.328 |

The last row is worse because Boop-1.1 was trained only on Boop's lines and no longer predicts what
users type. On Boop's own lines in Boop-1's validation text (renamed), it is better than Boop-1:
0.208 against 0.242 (see the [training notes](../../training/boop-1.1/README.md)).

## The objectives, one by one

| Objective | Result |
|---|---|
| Copy unfamiliar names, words and numbers | **Much better.** Greets a new name 60% (Boop-1 0%), recalls it after another turn 75% (0%), repeats a number 83% (0%). Boop-1's own memory probe: 45% (0%) |
| Recognise positive and negative emotions | **Better, still unreliable.** Positive news 24% (11%), negative news 30% (6%), negations 53% (20%) |
| Understand differently worded questions | **Mixed.** Abilities 85% (5%), how-are-you 97% (73%), songs 100% (75%), farewells 77% (40%). Thanks 33% and compliments 35% remain weak. **Naming herself fell to 17% (97%)**, see below |
| Follow-ups and context | **Better.** 'Why?' after a favourite 100% (0%), another joke 65% (25%). Taking 'no' for an answer still fails (0%) |
| Basic arithmetic | **No real improvement.** She now restates the question's numbers every time (Boop-1's probe: 100%, was 2.5%), but the answers are still wrong: `3 plus 4 is 14!` |
| Less repetition | **Better.** Replies repeating a sentence: 0.4% (3.3%). Distinct replies per probe 9.5 of 10 (9.8) |
| Keep her personality and creator | **Creator kept** (100% on seen wordings, 83% on unseen). Personality markers (`Boop!`, `Hehe!`, `*wiggles*`…) appear in 60% of replies (73%), and 'boop' in 32% (42%). **Her own name regressed** |

## Genuine failures

1. **She often fails to give her own name.** On new wordings she names herself in 17% of replies
   (Boop-1 97%). The new data caused it:
   - 'what are you called?' is answered like the story follow-up 'what was the X called?':
     `It was about Pip the penguin!`;
   - after heavy practice recalling the user's name, 'may i know your name?' sometimes gets
     `You told me! It's Janoth!`.

   Asked the familiar way ('what is your name?'), she still answers `My name is Boop-1.1! But you can
   call me Boop!`. The fix (more varied self-introductions, and contrasting 'my name' with 'your
   name' and 'called' with story questions) is left for a future version. It must be tested on new
   held-out prompts, because these results are now known.
2. **Arithmetic is still guesswork.** The format is right and the operands are copied, but the
   answers are not computed. Within 0 to 10, a 1-million-parameter character model trained this
   briefly did not learn addition.
3. **Emotions are often misjudged** for situations she has not seen. 'my grandma is in hospital'
   gets a cheerful greeting, and 'i'm not sad anymore' gets comfort.
4. **Over-eager copying.** She sometimes treats an unfamiliar word as a name, as in
   `Much is a lovely name for a puppy!` (for 'much appreciated') and `Hi hi hisppital!`. Long or
   unusual words are copied imperfectly: `flumblery` for 'flumbleberry', `axol` for 'axolotl',
   `Wendoly` for 'Wendolyn'.
5. **She does not take no for an answer**: 'i don't like jokes' gets a joke.
6. **More stock replies.** 46% of replies are word for word a line from training (Boop-1: 25%).
   They're shorter and more template-like, though less repetitive.

## Rubric sensitivity

The strict self-name rubric fails correct replies such as `Boop-1.1, at your service!`. A looser check
([`name_check.py`](name_check.py), written after the results were seen and applied to both models
identically) counts any reply that names itself, unless it confuses its name with the user's:

| Group | Boop-1 | Boop-1.1 |
|---|---|---|
| Own name (held-out wordings) | 30/30 | 6/30 |
| Name, Boop-1's seen wordings | 19/20 | 13/20 |
| Name, Boop-1's unseen wordings | 24/30 | 17/30 |

The regression is real and not caused by the rubric.

## Decision

Across the held-out probes, Boop-1.1 is better by 21.6 points (95% interval 13 to 30). That
includes large gains in three of the objectives (copying, emotions and context) and less
repetition, at the cost of naming herself less reliably. This counts as a meaningful improvement,
so **Boop-1.1 is the default in the web app**, with the regression listed in its limitations.
Boop-1 is unchanged and stays one click away in the model selector.

## Reproduce

```bash
python datasets/boop-1/v2/build_dataset.py && python datasets/boop-1.1/v3/build_dataset.py
python evaluations/boop-1.1/evaluate.py --model boop-1=models/boop-1/boop-1.pt \
    --model boop-1.1=models/boop-1.1/boop-1.1.pt --out runs/eval/boop-1.1
python evaluations/boop-1.1/name_check.py runs/eval/boop-1.1/results.json
```

The replies are fully determined by the weights and seeds. Floating-point differences on another
CPU or PyTorch version can occasionally change a sampled character. On the 4-core CPU, generating
all the replies took about 2 minutes per model, plus the loss measurements.
