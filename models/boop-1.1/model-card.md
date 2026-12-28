# Model card: Boop-1.1

## Model details

| | |
|---|---|
| **Name** | Boop-1.1 |
| **Creator** | Evren Phoenix |
| **Date** | December 2026 |
| **Version** | 1.1.0 (release [`boop-1-v1.1.0`](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.1.0)) |
| **Based on** | [Boop-1](../boop-1/model-card.md) 1.0.0: trained further from its released final checkpoint (step 7,499), not from random weights |
| **Type** | Decoder-only transformer language model (GPT-style), character-level |
| **Parameters** | 1,036,672 (unchanged) |
| **Architecture** | Identical to Boop-1: 5 layers, 4 heads, 128-dim embeddings, 512-unit GELU feed-forward, pre-LayerNorm, learned positions, tied embeddings, 256-character context |
| **Tokeniser** | Boop-1's 96-character vocabulary (newline + printable ASCII), unchanged |
| **Licence** | [Proprietary](../../LICENSE) |
| **Framework** | PyTorch; also runs in the browser through Boop's own TypeScript engine |

Boop-1.1 is Boop-1 refined. It has the same tiny model, the same personality (cute, friendly,
curious, playful, affectionate and occasionally silly, with *Boop!*) and the same creator. It was
trained further to fix Boop-1's documented weaknesses: copying names and numbers, noticing
feelings, following up, and repeating itself less. Boop-1 is unchanged and remains available.

## Intended use

As for Boop-1: light-hearted chat in a terminal or the [web app](https://evrenphoenix.github.io/Boop/),
and learning how small language models are built, trained and evaluated.

**Not intended for:** factual questions, advice of any kind (medical, legal, financial, safety),
anything where accuracy matters, or unsupervised use by young children as a source of information.

## Training data

[Dataset v3](../../datasets/boop-1.1/README.md): 7.4 million characters of synthetic dialogue,
written for this project and assembled by
[`datasets/boop-1.1/v3/build_dataset.py`](../../datasets/boop-1.1/v3/build_dataset.py). No external
or scraped text was used.

- **New dialogues (about 6.0 million characters)** aimed at Boop-1's weaknesses:
  - unfamiliar names, words and numbers to greet, repeat, spell and remember;
  - sums from 0 to 10 in many wordings;
  - positive and negative news, feelings and negations;
  - the same request in many wordings;
  - follow-ups such as 'another one', 'why?' and refusals;
  - multi-turn conversations with messy typing.
- **70% of Boop-1's own training data (about 1.4 million characters)**, kept to limit forgetting,
  with its self-name updated to Boop-1.1.
- **A held-out filter**: the evaluation's names, words, numbers, situations, phrasings and five
  arithmetic facts never appear in training.
- **A word filter**: invented words that happen to be rude or offensive are rejected.

## Training procedure

| | |
|---|---|
| Starting point | Boop-1's step-7,499 checkpoint (weights and AdamW state) |
| Hardware | The same 4-core Intel Xeon @ 2.30 GHz, no GPU |
| Steps | 12,000 in three phases of 50 minutes (steps 0 to 3,975, 3,976 to 7,997, 7,998 to 11,999), each ending in a resumable checkpoint |
| Batch | 32 sequences × 256 characters: 98,304,000 characters seen |
| Loss | On Boop's lines only. The user's lines are context, not targets |
| Optimiser | AdamW, β = (0.9, 0.98), weight decay 0.05 (matrices only), gradient clip 1.0 |
| Learning rate | 200-step warm-up to 1e-3, cosine decay to 5e-5 |
| Total | 150 minutes |

Full details, including a restart after the word filter was added, are in
[`training/boop-1.1`](../../training/boop-1.1/README.md).

## Evaluation

Boop-1.1 and Boop-1 were compared on held-out prompts, written before training and kept out of the
data, with identical sampling settings and seeds: 10 samples and a greedy reply per probe. Scoring
is strict. Full report: [`evaluations/boop-1.1`](../../evaluations/boop-1.1/README.md).

| Held-out category | Boop-1 | Boop-1.1 |
|---|---|---|
| Copying names, words and numbers | 0% | **65%** |
| Emotion recognition | 11% | **32%** |
| Context and follow-ups | 7% | **27%** |
| Relevance to differently worded requests | 63% | 69% (not a significant change) |
| Arithmetic and counting | 9% | 11% (not a significant change) |
| **All held-out probes** | | **+21.6 points** (95% interval +13.2 to +30.0) |

| Other measures | Boop-1 | Boop-1.1 |
|---|---|---|
| Recalls a new user's name after another turn | 0% | 75% |
| Names Evren Phoenix as creator (held-out wordings) | 100% | 100% |
| Says its own name (held-out wordings) | 97% | **17%** (regression) |
| Replies with a repeated sentence | 3.3% | 0.4% |
| Replies with a personality marker (`Boop!`, `Hehe!`, `*wiggles*`…) | 73% | 60% |
| Validation loss on Boop's lines, dataset v3 | 1.645 | 0.178 |
| Loss on Boop's lines in Boop-1's own validation text (renamed) | 0.242 | 0.208 |

**Strengths over Boop-1:**
- greets and remembers new names, and repeats numbers;
- answers 'why?' and 'another one';
- describes what it can do;
- comforts more often when the news is bad;
- repeats itself less.

**Weaknesses** (all from the evaluation):
- It names itself much less reliably when asked in a new way. 'what are you called?' is answered
  like a story question (`It was about Pip the penguin!`), and 'may i know your name?' sometimes
  gets the user's name.
- Its arithmetic is still wrong, though it now restates the sum.
- It still misjudges many feelings it has not seen.
- It sometimes treats unusual words as names (`Much is a lovely name for a puppy!`).
- It copies long new words imperfectly.
- It does not take 'no' for an answer.
- It gives more stock replies: 46% are word for word from training, against 25% for Boop-1.

## Files

| File | SHA-256 | Notes |
|---|---|---|
| [`boop-1.1.pt`](boop-1.1.pt) | `a790434f96efe1a4ab8717dcac51bc11748d9162fb9236dcf3a9fb2faa5c4806` | Final weights (4,164,503 bytes) |
| [`tokenizer.json`](tokenizer.json) | `9f4691b5922d0631f351336e10eb694b4aacd432d144071ba45c648eb7cadf99` | 96-character vocabulary, identical to Boop-1's |
| [`browser/boop-1.1.weights.bin`](browser/boop-1.1.weights.bin) | `5bca6a28735c6e69283b6e9b139a879a8656e7ae1716db651d639d2af7281a44` | Browser export: 1,036,672 float32 values (4,146,688 bytes) |
| `boop-1.1-checkpoint-step11999.pt` (release) | `d436f61a31f926054cc8040ab46c91b30bd803ae6f50daba8a2e41270e8e6090` | Full training state for resuming |

The complete list, with download links, is in [`config.json`](config.json). Fetch the release files
with `python scripts/download_assets.py boop-1.1`.

## Browser version

The web app runs these exact weights with Boop's own TypeScript engine. Against PyTorch on five
test prompts, including prompts longer than the context window, the browser's logits agree within
1e-4, and greedy and seeded generations are identical character for character
(`web/tests/fixtures/boop-1.1-parity.json`). Boop-1.1 is the web app's default model, and Boop-1 can
be chosen in the model selector.

## Limitations and risks

- **Tiny and narrow.** Like Boop-1, it knows only the small world in its dataset.
- **Not a source of facts.** Its sums are still wrong.
- **Weaker on its own name** in unfamiliar wordings than Boop-1 (see Evaluation).
- **Short memory.** It reads only the last 256 characters, so it forgets earlier messages.
- **Garbled text.** As a character-level model it can misspell, or form odd words when sampling.
- **Personality is learned, not felt.** Its affectionate tone is a style learned from its data. It
  does not have feelings.

## Credits

Boop-1.1 was created by **Evren Phoenix**, who designed Boop's name, personality and purpose. The
dataset, training and evaluation were carried out for Evren Phoenix's project in December 2026,
with the help of an AI coding assistant working under Evren Phoenix's direction. The training data
is synthetic: written for this project and assembled by scripts.

## Citation

See [`CITATION.cff`](../../CITATION.cff).
