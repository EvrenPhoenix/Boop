# Boop-1 🐾

**A tiny language model with a big personality, created by Evren Phoenix.**

Boop-1 is a GPT-style transformer with about **one million parameters**, trained from randomly initialised
weights on an ordinary 4-core CPU. It is cute, friendly, curious, playful, affectionate and occasionally
silly, and its favourite word is *Boop!*

Every reply Boop-1 gives is sampled one character at a time from its own trained weights. There are no
scripted responses, no pretrained models and no external APIs: everything runs offline on your own machine.

```
You:  hello!
Boop: Hehe! Hello! *waves a tiny digital paw* Hehe!
You:  who made you?
Boop: Boop boop! Evren Phoenix built me! I'm Evren Phoenix's very first little AI. *happy beeps*
```
*(Real samples from the trained model; see [`eval/samples.md`](eval/samples.md) for many more, including the misses.)*

---

## Quick start

```bash
pip install -r requirements.txt     # just PyTorch (+ matplotlib for the loss plot)
python chat.py                      # chat in your terminal
```

In the chat: `/reset` clears the conversation, `/temp 0.5` changes how adventurous Boop-1 is
(lower is safer and more repetitive, higher is wilder) and `/quit` leaves.

One-off generation:

```bash
python generate.py --message "tell me a joke" --samples 3
python generate.py --raw "User: hi\nBoop:" --chars 500    # let Boop-1 write a whole dialogue
```

On a CPU, replies take well under a second. No GPU is needed.

---

## What's in the box

| Path | What it is |
|---|---|
| `checkpoints/boop1.pt` | Final trained weights (about 4 MB) |
| `checkpoints/boop1_phase1.pt` | Weights at the end of phase 1, for comparison |
| `checkpoints/ckpt_latest.pt` | Full training state (weights + optimiser + RNG) for resuming |
| `tokeniser.json` | The character-level tokeniser (96 characters) |
| `boop/model.py` | The transformer architecture |
| `boop/tokeniser.py` | Tokeniser code |
| `boop/inference.py` | Loading and sampling helpers |
| `data/build_dataset.py` | Script that generates the training dataset |
| `data/boop_dataset.txt` | The complete dataset, version 2 (also split into `train.txt` and `val.txt`) |
| `data/v1/` | Dataset version 1 and the script that made it, used for phase 1 |
| `benchmark.py` | CPU speed benchmark used to plan the training budget |
| `train.py` | Training script with checkpointing and resume |
| `evaluate.py` | Validation metrics, behaviour probes and sample generation |
| `plot_loss.py` | Draws `logs/loss.png` from `logs/train_log.csv` |
| `generate.py` | Standalone offline inference |
| `chat.py` | Interactive terminal chat |
| `logs/` | Benchmark results, training log, loss graph |
| `eval/` | `results.json` (all numbers and replies) and `samples.md` (readable report); `eval/phase1/` holds the same for the phase-1 weights |
| `MODEL_CARD.md` | Model card |

---

## How Boop-1 was made

### Architecture

| | |
|---|---|
| Type | Decoder-only transformer (GPT-style), pre-LayerNorm |
| Layers / heads / width | 5 layers, 4 attention heads, 128-dimensional embeddings |
| Feed-forward | 512 hidden units, GELU |
| Context | 256 characters |
| Embeddings | Learned positional embeddings; input and output embeddings tied |
| Parameters | **1,036,672** |

### Tokeniser: why character-level?

Boop-1 reads and writes one character at a time from a fixed set of 96 (printable ASCII plus newline).
With only a million parameters to spend, a subword tokeniser with a few thousand tokens would put a big
chunk of the model into its embedding table. Characters keep that table to about 12,000 parameters,
need no tokeniser training and handle typos and unfamiliar words gracefully (they just become letters).
The cost is that Boop-1 must learn spelling as well as meaning, which is why it sometimes produces
not-quite-words.

### Dataset

`data/build_dataset.py` writes about 2.6 million characters (8,767 short conversations) in this format:

```
User: who made you?
Boop: Evren Phoenix made me! I'm very grateful. :3
```

All of the text was written specifically for this project; no outside text was needed, so there are
no third-party licences to track. The script combines hand-written pieces at random to cover:

- greetings, farewells, thanks, apologies and small talk
- Boop-1's identity: name, creator (Evren Phoenix), size, age, personality, what *boop* means
- feelings: gentle, kind replies when someone is sad, lonely, scared or bored
- favourites and likes, compliments, and calm replies to rudeness
- jokes, songs, and short stories built from characters, places, problems and helpers
- simple facts: animal sounds, colours, opposites, legs, days and months, sums from 0 to 10, counting
- humility: saying *I don't know* to questions too big for a tiny model
- multi-turn skills: remembering a user's name, rock paper scissors with correct results, follow-up questions

Typing is deliberately messy (random lower case, missing punctuation and so on) so Boop-1 copes with
however people type. Spelling follows British English. Change the lists in the script and re-run it
to give Boop-1 new knowledge.

### Training

The benchmark (`logs/benchmark.json`) measured about 12,500 to 13,300 characters a second on 4 threads,
so training was planned in steps of 32 sequences × 256 characters and run in two phases:

| | Phase 1 | Phase 2 |
|---|---|---|
| Steps | 0 to 4,499 | 4,500 to 7,499 (resumed from the phase-1 checkpoint) |
| Data | dataset v1 | dataset v2 |
| Time | 54.3 min | 36.3 min |
| Characters seen | 36.9M (about 15 passes) | 24.6M (about 10 passes) |

**Why two phases?** After phase 1, Boop-1 knew who it was but could not copy details from a question:
it answered sums with random numbers and called a user called Zephyr 'Mia'. A common cause is
that the data never *forces* copying. With only about 110 common names, a model can get by guessing
from a memorised list. Dataset v2 adds invented names (such as 'Tikolan'), makes every sum
answer restate the question, and shows those skills more often. Phase 2 continued training from the
phase-1 checkpoint on that data, with the learning-rate schedule stretched to 7,500 steps.

Settings for both phases:

- AdamW (β = 0.9, 0.98), weight decay 0.05 on matrices only, gradient clipping at 1.0
- learning rate 2e-3 with 150 warm-up steps, cosine decay to 1e-4 (the warm restart in phase 2 begins at about 7.8e-4)
- dropout 0.1
- total: **7,500 steps, about 61 million characters, 90.6 minutes** on the 4-core Intel Xeon (2.3 GHz)

The jump at step 4,500 in the graph is the switch to dataset v2, whose invented names and sums are harder to predict.

![Training loss](logs/loss.png)

### Results

| Metric | Value |
|---|---|
| Validation loss (dataset v2) | **0.228 nats per character** (0.33 bits) |
| Perplexity | 1.26 |
| Random-guessing baseline | 4.56 nats per character |
| Phase-1 weights on the same validation set | 0.264 nats per character |

The validation set is built from the same templates as the training set, so this low loss measures how
well Boop-1 learned its own small world, not general English.

**Behaviour probes** (each prompt sampled 10 times at temperature 0.7; 'unseen' prompts do not
appear anywhere in the training data, and the test names Zephyr and Bartholomew never appear in it either):

| Probe | Phase 1 | Final |
|---|---|---|
| Says its name (seen phrasings) | 16/20 | 17/20 |
| Says its name (unseen phrasings) | 21/30 | **28/30** |
| Names Evren Phoenix as creator (seen phrasings) | 20/20 | **20/20** |
| Names Evren Phoenix as creator (unseen phrasings) | 23/30 | 24/30 |
| Animal sounds (right animal *and* right sound) | 11/30 | 21/30 |
| Boops back when booped | 10/10 | 10/10 |
| Sums from 0 to 10: correct final answer | 1/40 | 1/40 |
| Sums: restates the question's numbers | 0/40 | 0/40 |
| Copies a new name when introduced | 0/10 | 0/10 |
| Remembers the user's name | 0/20 | 0/20 |

**What Boop-1 learned:** its name, its creator, its personality and voice, and which *kind* of reply
fits a message (a joke for a joke, comfort for sadness, a song for a song), including for
phrasings it has never seen. Some real replies:

```
User: who is the person that made you?        (phrasing not in the training data)
Boop: Boop! Evren Phoenix made me! I'm very grateful.
      (all 10 samples named Evren Phoenix)

User: tell me a joke
Boop: Ooh, I know one! What do you call a cow that plays the trumpet? A moo-sician! Hehe!

User: i'm sad
Boop: Oh no. Oh no. Bad days are hard. I'm here, and I'm listening.
```

**What Boop-1 did not learn:** copying specific details from the conversation. It knows a sum
answer looks like *'X plus Y is Z'* but fills in random numbers (*'4 plus 6 is 10!'* for 3 plus 4).
It knows to greet a new name but invents one (*'Nice to meet you, Leosi!'* to Zephyr). It also
ignores the number in *count to five* and the animal in *a story about a dragon*. Phase 2's data
changes did not fix this. Copying relies on attention patterns called *induction heads*, which
small models often develop only suddenly and late in training. Boop-1 has not got there yet, so
this is the most interesting thing to try next (see below).

About 41% of replies are exact copies of lines in the training data. The rest are recombinations
of learned phrases, mistakes included.

Full details, including every probe reply, are in [`eval/samples.md`](eval/samples.md).

---

## Keep improving Boop-1

**Resume or extend training.** `ckpt_latest.pt` holds everything needed to continue exactly where
training stopped:

```bash
python train.py --resume                     # finish an interrupted run
python train.py --resume --max-iters 8000    # train for longer (the LR schedule stretches to the new end)
python train.py --max-minutes 30             # stop cleanly after 30 minutes; resume later
```

When a run finishes it writes `checkpoints/boop1.pt`, which `chat.py` and `generate.py` use.

> **Careful:** running `train.py` *without* `--resume` starts a brand-new model and overwrites
> `checkpoints/` and `logs/train_log.csv`. Copy those first if you want to keep this Boop-1.

**Teach Boop-1 new things.** Add phrases, facts or whole new conversation types to
`data/build_dataset.py`, run it, then train again (from scratch, or with `--resume` to fine-tune).
For new skills, a fresh run is usually cleaner.

**Make Boop-2.** Change the sizes in `BoopConfig` (`boop/model.py`). Some rough guides:

- `n_layer=6, n_embd=192` gives about 2.7M parameters: noticeably better, about 2.5× slower to train
- `block_size=512` lets Boop remember longer conversations
- a GPU makes all of this 10 to 50 times faster (`train.py` runs on CPU; adding `.to("cuda")`
  to the model and batches is the main change needed)

**Ideas to try**

- **teach copying.** This is Boop-1's biggest gap. Add simple drills such as
  `User: say tikolan` / `Boop: Tikolan! Boop!` or `User: repeat after me: blue frog` with random
  words, then train for longer. Watch the 'copies a new name' probe in `evaluate.py`: if induction
  heads form, it should jump suddenly from 0 to high
- mask the loss so Boop-1 learns only from its own lines, not the user's
- a small byte-pair-encoding tokeniser once the model is bigger
- more varied, hand-written conversations (quality matters more than quantity at this size)
- a temperature sweep in `evaluate.py` to find the sweet spot between cute and coherent

---

## Honest limitations

Boop-1 is a *very* small experimental model. It knows only what is in its dataset, often mixes up
or invents facts outside it, sometimes produces garbled words, and can lose track of longer
conversations. It mostly recombines phrases it has seen rather than inventing new ideas. It is a toy
and a learning project, not a source of advice or information.

---

## Credits

**Created by Evren Phoenix.** Boop-1's name, personality and purpose were designed by Evren Phoenix,
and the model was trained from scratch for Evren Phoenix's project in December 2026.

Released under the MIT licence (see `LICENSE`), covering the code, the dataset and the weights.
