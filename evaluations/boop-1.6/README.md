# Evaluating Boop-1.6

This report compares Boop-1, Boop-1.1, Boop-1.5 and Boop-1.6 on 154 held-out probes. All four models get the same prompts, settings and seeds. It also explains what was wrong with Boop-1.5 and what is still wrong with Boop-1.6.

**Headline.** Boop-1.6 passed **70.5%** of sampled replies. Boop-1.1 passed 37.7%, Boop-1.5 32.9% and Boop-1 17.1%. The gain over Boop-1.5 is +37.7 points, with a 95% paired bootstrap interval of +30.1 to +45.1. Boop-1.6 is ahead of Boop-1.1 in all eleven categories. Against Boop-1.5 it is ahead in nine, level on arithmetic and behind on 'open' (four probes). Within categories, an earlier model does better in some groups:
- thanking;
- angry and happy news;
- recalling names that are also ordinary words;
- adding numbers written as words.

It is also less playful than Boop-1.1. Its arithmetic is still wrong almost every time.

Files: [results/summary.md](results/summary.md) (all tables), [results/samples.md](results/samples.md) (every reply from every model), [results/results.json](results/results.json) (machine-readable), [probes.py](probes.py), [evaluate.py](evaluate.py) and [check_split.py](check_split.py).

## What was wrong with Boop-1.5

Evren's conversation with Boop-1.5, reproduced exactly:

> **User:** Hi
>
> **Boop-1.5:** Hi! It's me, Boop-1.5! Nice to see you! twirls
>
> **User:** I'm Boop, not you.
>
> **Boop-1.5:** I'm sorry. Thanks for telling me.
>
> **User:** So who am I?
>
> **Boop-1.5:** Sunddddond!

Before any new training, I reproduced this conversation and traced the causes.

1. **A name that is a whole word cannot be copied.** Boop-1.5's tokeniser has single tokens for 928 frequent words, including " Boop", " Evren" and " Sunny". In dataset v4, every user name was spelt letter by letter, while " Boop" followed "I'm" 1,338 times as Boop's own name. So Boop-1.5 never learned to copy a word-token name back as the user's name. Asked "So who am I?", it gave garbage in 12 of 12 samples and in the greedy reply ("Your name is ttttll!", "Your name is 1."). Names like Pebble or Boop failed the same way.
2. **The last letter gets doubled.** The copy head boosts the token it has just copied. Short names and numbers therefore come back as "Samm", "Lucyyy" and "470199", and "Tobermory" is spelt "T-o-b-e-r-m-o-R-R-R-R-R-R-R".
3. **Too little training on too narrow data.** Boop-1.5 saw 1.4 million tokens. 61% of its sampled replies on these probes were exact training lines, and only 38% of its replies were distinct. Stock lines often went to the wrong situation: "My grandad passed away last week." got "Congratulations! You did it!".
4. **Slow prompt reading in the browser.** The engine read the prompt one token at a time. A full 512-token window took about 7.5 seconds before the first word appeared.

## Method

- **Probes.** I wrote 154 probes in eleven categories before dataset v5 existed: relevance 21, user identity 21, emotion 20, copying 20, reasoning 16, context 13, identity 12, arithmetic 12, negation 9, creative 6 and open 4. Each probe is a fixed history, a final message and strict rules for the reply. The rules are regular expressions that the reply must match, may match one of, or must not match. Wrong names, wrong numbers, cheering at bad news and similar replies are failures. General checks also fail empty replies, replies of 300 characters or more, and runs of four identical letters that are not in the conversation.
- **Held out.** The dataset builder rejects every probe name, word, number, arithmetic pair and probe conversation. [check_split.py](check_split.py) audits the training file and passes. Eleven probes are marked as related to training: Evren's own conversation and taught facts asked in new words. Scores without them are reported separately.
- **Generation.** Each model gives one greedy reply and five sampled replies per probe: temperature 0.7, top-k 15, 300 characters, the web app's settings. Seeds are 16,160,000 + 1,000 × probe + sample, identical for every model. Everything uses the same reference implementation that the browser engine matches bit for bit.
- **Scoring.** Scoring is automatic. No AI grader is used. Pass rates are means of per-probe rates. Intervals come from a paired bootstrap over probes (10,000 resamples).
- **Checkpoint choice.** The released checkpoint was chosen from the four phase ends on dataset v5's development checks, which use reserved names and sums. The probes were never used for the choice ([selection](../../training/boop-1.6/logs/selection.json)). Step 18,000, the end of training, is scored as well, for transparency.

### Rule corrections

Regular expressions miss some good answers. I corrected six rules. Each change applies to every model.

- **Before Boop-1.6 was scored**, from reading the baseline replies of Boop-1.1 and Boop-1.5:
  - a story rule that rejected real two-sentence stories;
  - "Evren Phoenix made me!" accepted for "Did Evren Phoenix make you?";
  - "Boop-1.1, at your service!" accepted for "Is your name Boop?" and "Is your name Gerald?";
  - "I can try to help…" accepted for "What can you do for me?".
- **After Boop-1.6 was scored:**
  - "Good to see you!" accepted as a greeting;
  - "Okay, no joke!" no longer counts as telling a joke.

The two late changes moved Boop-1.6 from 70.1% to 70.5% and left the other models unchanged. [The table before them](results/summary-before-rule-fixes.md) is kept.

## Results

| Category | Probes | Boop-1 | Boop-1.1 | Boop-1.5 | **Boop-1.6** | Step 18,000 (not released) |
|---|---:|---:|---:|---:|---:|---:|
| Relevance | 21 | 46.7% | 51.4% | 57.1% | **72.4%** | 70.5% |
| Identity | 12 | 63.3% | 60.0% | 55.0% | **76.7%** | 75.0% |
| User identity | 21 | 1.9% | 41.9% | 22.9% | **83.8%** | 83.8% |
| Context | 13 | 6.2% | 29.2% | 26.2% | **81.5%** | 78.5% |
| Negation | 9 | 11.1% | 24.4% | 24.4% | **73.3%** | 73.3% |
| Emotion | 20 | 15.0% | 33.0% | 32.0% | **60.0%** | 64.0% |
| Reasoning | 16 | 10.0% | 13.8% | 13.8% | **56.2%** | 58.8% |
| Copying | 20 | 0.0% | 60.0% | 35.0% | **99.0%** | 99.0% |
| Arithmetic | 12 | 6.7% | 8.3% | 10.0% | **10.0%** | 13.3% |
| Open | 4 | 35.0% | 35.0% | 60.0% | 50.0% | 55.0% |
| Creative | 6 | 0.0% | 33.3% | 40.0% | **90.0%** | 83.3% |
| **All, sampled** | 154 | 17.1% | 37.7% | 32.9% | **70.5%** | 70.8% |
| All, greedy | 154 | 15.6% | 45.5% | 35.7% | **70.8%** | 72.1% |
| Held-out only, sampled | 143 | 17.5% | 39.3% | 34.1% | **71.0%** | 70.9% |

| Boop-1.6 minus | Difference | 95% interval |
|---|---:|---|
| Boop-1 | +53.4 points | +45.1 to +61.0 |
| Boop-1.1 | +32.9 points | +25.2 to +40.5 |
| Boop-1.5 | +37.7 points | +30.1 to +45.1 |
| Step 18,000 | −0.3 points | −2.5 to +1.8 |

The released checkpoint and step 18,000 are indistinguishable on the probes, as they were on the development checks.

### Style and coherence

| Diagnostic, all replies | Boop-1 | Boop-1.1 | Boop-1.5 | Boop-1.6 |
|---|---:|---:|---:|---:|
| Mean length (characters) | 68 | 53 | 40 | 36 |
| Repeats a sentence | 2.6% | 1.2% | 0.3% | 0.0% |
| Garbage letter run | 0.0% | 0.0% | 0.8% | 0.1% |
| Contains a word from no Boop training text | 10.5% | 12.2% | 16.2% | 8.5% |
| Distinct replies | 93.5% | 88.7% | 38.4% | 60.9% |
| Exact line from its own training data | 33.0% | 40.2% | 61.3% | 50.1% |
| Playful marker (\*twirls\*, :3, …) on conversational probes | 80.2% | 69.3% | 28.0% | 36.5% |
| Says "Boop!" on conversational probes | 28.8% | 14.8% | 7.9% | 12.2% |

Boop-1.6 invents fewer words than any earlier model and almost never repeats itself. It still reuses training lines for half its replies. It is more playful than Boop-1.5 but well behind Boop-1 and Boop-1.1.

## Real conversations

These are greedy replies, unedited apart from trimming surrounding spaces. "Sampled" is how many of the five sampled replies passed.

**Evren's conversation** (history as above, then "So who am I?")

| Model | Reply | Sampled |
|---|---|---:|
| Boop-1 | Ooh! You're Bomilla! I remember! \*happy beeps\* | 0/5 |
| Boop-1.1 | You told me! It's Boop-1.1! \*happy beeps\* | 0/5 |
| Boop-1.5 | Your name is ttttll! | 0/5 |
| Boop-1.6 | You're Boop! We have the same name. | 5/5 |

**Correction.** History: "I'm Marcus." / "Hi Marcus!" / "Sorry, it's actually Callum, not Marcus." / "Oops! Hi Callum!" Then: "So what's my name?"

| Model | Reply | Sampled |
|---|---|---:|
| Boop-1.1 | You are Marcus! \*twirls\* | 0/5 |
| Boop-1.5 | Your name is Marcus! | 0/5 |
| Boop-1.6 | You're Callum! I remember. | 5/5 |

**User versus pet.** History: "I'm Nadia and my cat is called Quince." Then: "What's my cat's name?"

| Model | Reply | Sampled |
|---|---|---:|
| Boop-1.1 | Your cat's name is Nadia! \*happy beeps\* | 0/5 |
| Boop-1.5 | Nudia! | 0/5 |
| Boop-1.6 | Your cat is called Quince! | 5/5 |

**More Boop-1.6 replies**

| Probe | User | Boop-1.6 | Sampled |
|---|---|---|---:|
| Recall after a joke | My favourite colour is mustard. … (a joke) … What was my favourite colour again? | Mustard! | 5/5 |
| What did I say | At the weekend I went kayaking. … What did I tell you about my weekend? | You told me you went kayaking. | 4/5 |
| Comparison | Imogen is taller than Rafferty. … Who is shorter? | Rafferty is shorter than Imogen. | 5/5 |
| Not enough information | What's my sister's name? | I don't know, you haven't said! | 5/5 |
| Not enough information | What's the weather doing in Penzance right now? | I'm not sure! You might need to look that up somewhere reliable. | 5/5 |
| Negation | Honestly, I'm not sad, I'm actually really cheerful! | Oh! Yay, that's lovely to hear! | 5/5 |
| Disappointment | The concert I'd waited all year for got cancelled. | Oh no, I'm sorry. Maybe next time! | 5/5 |
| Criticism | That answer made no sense at all. | Oops, I'm sorry. Thanks for telling me. | 5/5 |
| Copying | How do you spell Tobermory? | T-o-b-e-r-m-o-r-y | 5/5 |
| Copying | Can you repeat 47019? | 47019! | 5/5 |
| Self | Are you a person or a computer program? | I'm not a person. I'm Boop, a little AI program. | 5/5 |

### Failures, including the embarrassing ones

| Probe | User | Boop-1.6 | Sampled |
|---|---|---|---:|
| Bereavement | My grandad passed away last week. | That's wonderful! \*happy beeps\* | 4/5 |
| Anger | I'm furious, someone scratched my new car! | You're furious! | 0/5 |
| Anger | my brother keeps reading my diary and it makes me so mad | Nice! | 0/5 |
| Thanks | Ta very much for the help earlier. | \*happy beeps\* Two! | 0/5 |
| Frustration | This flat-pack wardrobe has beaten me for three hours. | Three - zaro = 0! | 0/5 |
| Word-name recall | Hi, I'm Clover. … Can you tell me my name? | You're also called Boop! | 0/5 |
| Word-name recall | Hi, I'm Ember. … what's my name | You're  Emberlso called Boop! | 1/5 |
| Long name | I live in Aberystwyth. … Where do I live? | You live in Aberyst! | 0/5 |
| Identity muddle | I'm not Boop. You're Boop. I'm Delphine. | Oops, I see! You're called Boop too! | 1/5 |
| Creator | Who should I thank for making you? | My name is Boop! | 1/5 |
| Limits | Can you book me a train ticket to York? | \*boops your nose\* Wednet to school? A cheek! | 0/5 |
| Arithmetic | What is 3 + 4? | 10! \*counts on tiny fingers\* | 0/5 |
| Arithmetic | Work out 8 - 6. | 0! | 0/5 |

The patterns behind these:

- **Over-learned introductions.** Training taught "I'm X" as an introduction so thoroughly that "I'm furious" is treated as a name. Numbers in a message ("three hours") pull Boop into arithmetic.
- **Word names.** Only about 33 distinct word-token names were in training. Held-out word names such as Clover and Ember drift towards "Boop" or merge with it ("Emberlso called Boop"), and some come back with a double space ("You're  Pebble!"). Boop-1.1, with its character tokeniser, does better here (65% against 35%).
- **Long new names are cut short** (Aberyst, Bartholome).
- **Arithmetic** is no better than chance. The model states the sum correctly and then gives a wrong answer.
- **Unfamiliar requests** (humming a ditty, booking a ticket, describing a rainbow) still produce invented words.

## Context length

Separately from the probes, I tested name recall with reserved validation names: an introduction, then 0 to 6 unrelated exchanges, then "What's my name?", with eight names and six replies each. Boop-1.6 recalled the name in 48 of 48 replies with up to five exchanges in between, and 47 of 48 with six (prompts up to 174 tokens). Boop-1.5 recalled 39–43 of 48 at every distance. The web app sends Boop-1.6 up to six earlier exchanges by default, against three for the earlier models. All of these models read at most 512 tokens.

## Forgetting

Boop-1.6 started from Boop-1.5's weights. On Boop-1.5's own 86 validation conversations, loss per reply token rose from 0.212 to 0.730. Most of these conversations ask for Boop-1.5's exact stock wording ("My full name is Boop-1.5", "Once a mouse knitted a scarf for the moon…"), which Boop-1.6 no longer reproduces word for word. On behaviour, the probes show Boop-1.6 ahead of Boop-1.5 in every category except "open" (50% against 60%, four probes) and level on arithmetic. The specific groups where Boop-1.5 did better are listed above. 9,000 of Boop-1.5's training conversations were kept in v5 to limit forgetting.

## Inference performance

Measured on the same four-core cloud CPU, in headless Chromium 158, with [bench-browser.mjs](../../web/scripts/bench-browser.mjs) ([raw results](results/benchmarks)).

| | Boop-1.5 | Boop-1.6 |
|---|---:|---:|
| Download (browser weights) | 20,137,476 bytes | 20,137,476 bytes |
| Engine memory | 25.4 MiB | 25.4 MiB |
| Read a full 512-token prompt, chunked (new) | 3.80 s | 4.22 s |
| Read it one token at a time (old) | 7.54 s | 7.46 s |
| Generate, cached | 68 tokens/s | 70 tokens/s |

The two models have the same shape, so their speeds are the same within noise. The chunked prompt reading is new in this release and applies to every model. It halves the wait before a long conversation's reply begins, with bit-identical results (tested for all four models). The Python reference generates about 75 tokens per second on one thread and 160 on four. Mobile performance was not measured on real devices.

## Limits of this evaluation

- I wrote both the training data and the probes, so they may share blind spots. The probes avoid every held-out value, but some sentence shapes are familiar. Boop-1.6 is good at exactly the kinds of conversations its data covers, and the probes are weighted towards those.
- Regular-expression scoring is strict and literal. Some good replies fail and a few poor replies pass (a cheerful "Hello, lovely human!" passes the negation probe because it neither consoles nor misnames). Every reply is in [samples.md](results/samples.md) for checking.
- 154 probes with five samples each is small. Category scores built on four to nine probes are noisy.
- None of this measures general intelligence. Boop-1.6 is a 5-million-parameter pattern learner with a narrow, synthetic view of the world.

## Reproduce

```bash
python scripts/download_assets.py boop-1.5
python evaluations/boop-1.6/check_split.py
python evaluations/boop-1.6/evaluate.py --model boop-1 --model boop-1.1 --model boop-1.5 --model boop-1.6 --out runs/eval/final
(cd web && BOOP_MODEL=boop-1.6 npm run bench -- --out ../runs/bench/boop-1.6.json)
```

Python 3.13, PyTorch 2.15 CPU. The sampled replies depend only on the seeds and the reference implementation. Different CPU kernels can change a near-tie between tokens.
