# Dialogue dataset v5

Evren Phoenix's Boop project, [proprietary terms](../../LICENSE). Claude (Anthropic) wrote the generator under Evren's direction. Every conversation is synthetic. The only reused text is Boop's own earlier synthetic data. No crawled text, real chat histories, pretrained tokenisers or external inference services were used.

| Split | Conversations | Boop replies | Bytes |
|---|---:|---:|---:|
| Training (new) | 95,000 | — | — |
| Training (kept from v4) | 9,000 | — | — |
| Training (total) | 104,000 | 342,676 | 24,462,435 |
| Validation | 2,400 | 4,173 | 305,067 |
| Development checks ([dev.json](v5/dev.json)) | 70 checks | One greedy reply each | — |
| Final evaluation ([probes.py](../../evaluations/boop-1.6/probes.py)) | 154 probes | Never trained on | — |

The training file holds 142,562 distinct user lines and 92,123 distinct Boop lines; 80,963 conversations have two or more exchanges. Conversations average 110 tokens and never exceed 495, so each fits in Boop's 512-token window. All text is ASCII. Boop-1.5's tokeniser is reused unchanged.

## Why a new dataset

Boop-1.5 could not tell the user apart from herself when the user's name was a whole word in her vocabulary. In v4, every user name was spelt with letters, while the word " Boop" appeared after "I'm" 1,338 times as her own name. So "I'm Boop, not you." followed by "So who am I?" produced nonsense ("Sunddddond!"). Most of v4 was also a small set of templates: 57% of Boop-1.5's replies on new prompts were exact training lines.

v5 is built from small parts that combine. The same skill appears in many wordings, situations and conversation shapes.

- **Names and identity.** The user introduces themselves, corrects a mistake, changes name or shares Boop's name. Names include ordinary words in Boop's vocabulary (Biscuit, Daisy, Phoenix), very short names, invented names and hyphenated names. Boop answers "who am I?" and "who are you?" differently, and says when she has not been told.
- **Context.** Details are given (pets, favourite things, numbers, places), and then recalled one to several turns later. Unrelated small talk sits in between. Some questions ask about details that were never given, and Boop says she does not know.
- **Comprehension.** Statements, questions, instructions, rewordings, corrections, negation ("I'm *not* happy") and contradictions.
- **Emotion.** Happiness, sadness, anger, frustration, excitement and disappointment. Compliments, criticism, apologies and thanks.
- **Reasoning.** Comparisons, simple deductions, counting and recognising when there is not enough information.
- **Copying and arithmetic.** Copying words, numbers and spellings exactly. Single-digit addition and subtraction in digits and words, and counting to ten.
- **Personality.** Greetings, farewells, jokes, short stories and songs. Questions about herself and Evren Phoenix. Admitting limits.

User lines vary in case, punctuation, typing slips, text-speak, politeness and whether they address Boop. Slot values (names, numbers, words) are never altered. Boop's replies vary in wording and in how often they carry her markers (\*twirls\*, *happy beeps*, "Boop!").

Contrastive pairs share most of their words but need different answers: "what's my name?" against "what's your name?", "I'm happy" against "I'm not happy", a detail given against a detail never given.

Nine thousand conversations are kept from v4's first 17,421 training conversations, relabelled as Boop-1.6 and filtered by the same held-out rules, to limit forgetting.

## Separation

The final probes are written in [probes.py](../../evaluations/boop-1.6/probes.py) and are never used for training or checkpoint selection.

- Probe names (40), words, numbers and arithmetic pairs are rejected wherever they appear in training or validation text. That includes v4's kept conversations and sums written as words.
- A conversation is rejected if its user lines repeat a probe conversation.
- Validation and dev checks use a further set of 20 reserved names, words and five arithmetic pairs. These are absent from training. Validation loss therefore measures generalisation to new values, and dev checks choose checkpoints without touching the probes.

[check_split.py](../../evaluations/boop-1.6/check_split.py) audits the published training file against the probes. Its last run passed. It lists 33 probes whose final message also appears in training, such as "What's my name?" asked after a new name. These probes test recall of new values, not new wording, and the report counts them separately as 'related'.

## Limitations

This is still a small, template-built English corpus. Replies are short, the world it describes is narrow, and generated wording can be stiff. Arithmetic covers single digits only. Boop's facts about the world are deliberately few. Replies that are acceptable but outside the expected wording are common in the evaluation.

## Rebuild with Python 3.13

```bash
python datasets/boop-1.6/v5/build_dataset.py
(cd datasets/boop-1.6 && sha256sum -c SHA256SUMS.txt)
python evaluations/boop-1.6/check_split.py
```

The seed is 16052026. The builder reads Boop-1.1's v3 builder (for its word filter), dataset v4's `boop_dataset.txt`, the probe file and Boop-1.5's tokeniser (to keep every conversation within 500 tokens). It takes about two minutes. `tests/test_datasets.py` rebuilds v5 in a temporary copy and checks every checksum. The 24 MB training file is not tracked in git. It is in `boop-1.6-datasets.zip` on the release and the `assets/boop-1.6` branch.
