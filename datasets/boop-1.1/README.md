# Boop-1.1 dataset (v3)

Boop-1.1 is Boop-1 trained further, so its data has two parts: new dialogues aimed at Boop-1's
documented weaknesses, and a large share of Boop-1's own training data, kept to reduce forgetting.
Like Boop-1's data, everything is **synthetic**: short dialogues assembled at random from
hand-written pieces by [`v3/build_dataset.py`](v3/build_dataset.py). No scraped or third-party text
is used, and it is covered by the project's [proprietary terms](../../LICENSE).

| Part | Conversations | Characters |
|---|---|---|
| New dialogues (training) | 25,093 | about 6.0 million |
| Boop-1's v2 training data, retained (70%) | 5,003 | about 1.4 million |
| **Training split** (`train.txt`) | **30,096** | **7,407,962** |
| Validation split (`val.txt`, new dialogues only) | 1,320 | 314,039 |
| Forgetting check (`retention_val.txt`) | 438 | 128,848 |

## What the new dialogues teach

Each conversation has an optional greeting, one to three exchanges and an optional farewell. The
exchanges are drawn from about 25 kinds, weighted towards what Boop-1 did worst:

- **Copying unfamiliar text**: greeting a new name, remembering it after one or two other turns,
  repeating a word or number on request, spelling, pets' names, favourite numbers and ages. Names
  and words come from a huge space of invented ones (syllable combinations) as well as about 170
  real names from many cultures, so they cannot simply be memorised.
- **Arithmetic** within 0 to 10, with many wordings (about 20 for addition, 12 for subtraction) and
  word problems; answers always restate the sum (`3 plus 4 is 7`). Also counting (forwards and
  backwards) and number order.
- **Emotions**: positive and negative news, feelings stated directly, and negations (`i'm not
  happy`, `i'm not sad any more`), with replies matched to the kind of news (a win, a loss,
  illness, loneliness, fear and so on).
- **The same request in different words**: greetings, farewells, thanks, apologies, compliments,
  how-are-you, name, creator, abilities, jokes, stories and songs, each with many phrasings.
- **Follow-ups and context**: another joke (never the same one twice), `why?` after a favourite,
  `tell me more`, accepting a refusal without pushing a joke, stories about a named animal, and
  negative statements.
- **Messy typing**: text speak (`u`, `ur`, `pls`), dropped, doubled or swapped letters (never in a
  name or word to be copied), random case and punctuation, and emoticons.

Boop's replies keep her voice: openers and closers such as `Boop!`, `Hehe!` and `*wiggles*`, never
repeated within one reply, and never the same reply twice in a conversation.

## Boop-1's data, retained

The builder re-creates Boop-1's v2 data exactly (it checks the result against
[`../boop-1/SHA256SUMS.txt`](../boop-1/SHA256SUMS.txt)) and keeps a random 70% of its training
split. Boop's lines are updated in two ways and nothing else changes:

- `Boop-1` becomes `Boop-1.1` (including the four lines explaining the name);
- a closing `Boop!`, `Hehe!` or `Yay!` that repeats the opening one is dropped.

## Held-out evaluation material

The evaluation prompts in [`evaluations/boop-1.1/prompts.py`](../../evaluations/boop-1.1/prompts.py)
were written **before** the dataset and are kept out of it. Any generated conversation is rejected
if it contains:

- a held-out name, word, pet, situation or phrase;
- a held-out number;
- a user line equal to an evaluation prompt (ignoring case and punctuation);
- the two numbers of a held-out sum (for example 2 and 7) on a line about arithmetic.

The builder asserts that no conversation in any output leaks, and the evaluator checks the training
text again.

## Word filter

Invented words are random syllables, so some will form rude or offensive words by chance. The first
build of this dataset contained a few, including one obscenity, and it was caught by scanning the
data before any result was published. The builder now rejects any invented word containing a blocked
string, and drops any conversation, new or retained, that contains a blocked word anywhere. Real words
that merely contain one (such as 'Saturday' and 'skills') are allowed by name. Unkind words a user
might say ('you're stupid') are not blocked, because Boop's gentle replies to them are worth
learning.

Training of that first build was stopped at step 2,350 and restarted from Boop-1's checkpoint on this
build, so Boop-1.1 is trained only on the filtered data published here. The held-out and word filters
together dropped 1,554 generated conversations.

`retention_val.txt` is Boop-1's own v2 validation split with the same rename applied. Neither model
trained on it. The loss on Boop's lines in it measures forgetting like for like.

## Rebuilding

```bash
python datasets/boop-1.1/v3/build_dataset.py
cd datasets/boop-1.1 && sha256sum -c SHA256SUMS.txt
```

The script is deterministic and regenerates every file byte for byte, which
`tests/test_datasets.py` checks. Only `boop_dataset.txt` (training plus validation) is stored in
git. The splits are reproducible, and they are also in the release's datasets archive.

**Note on evaluation.** The validation split comes from the same templates as the training
dialogues, so its loss measures how well the model learned this small world. The behaviour probes
in `evaluations/boop-1.1` use held-out names, words, situations and wordings for that reason.
