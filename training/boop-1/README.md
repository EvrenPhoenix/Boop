# Training Boop-1

This folder holds the script, logs and recipe that produced Boop-1. The released weights are in
[`models/boop-1`](../../models/boop-1/README.md); results are summarised in the
[model card](../../models/boop-1/model-card.md).

| File | What it is |
|---|---|
| [`train.py`](train.py) | Training script: checkpointing, resume, time limits |
| [`plot_loss.py`](plot_loss.py) | Draws the loss graph from a training log |
| [`logs/`](logs) | The real logs of both phases: `train_log.csv`, console output, evaluation output, `phases.json`, `loss.png` |

## Reproduce or continue the run

```bash
pip install -e ".[dev]"                                   # from the repository root
python datasets/boop-1/v2/build_dataset.py                # writes train.txt and val.txt (gitignored)
python scripts/download_assets.py                          # fetches the step-7,499 checkpoint
```

Then:

```bash
# Continue Boop-1 from exactly where training stopped (weights, AdamW state, step and RNG state):
python training/boop-1/train.py --resume models/boop-1/checkpoints/boop-1-checkpoint-step7499.pt \
    --max-iters 8000 --out-dir runs/boop-1-continued

# Repeat phase 1 from scratch on dataset v1:
python datasets/boop-1/v1/build_dataset.py
python training/boop-1/train.py --data-dir datasets/boop-1/v1 --max-iters 4500 --out-dir runs/boop-1-phase1

# ...then phase 2: continue that run on dataset v2 to step 7,500:
python training/boop-1/train.py --resume runs/boop-1-phase1/ckpt_latest.pt --data-dir datasets/boop-1/v2 \
    --max-iters 7500 --out-dir runs/boop-1-phase2

# Resume an interrupted run in the same folder:
python training/boop-1/train.py --resume --out-dir runs/boop-1-phase1

# Stop cleanly after 30 minutes (resume later with --resume):
python training/boop-1/train.py --max-minutes 30 --out-dir runs/my-run
```

Each run writes `ckpt_latest.pt`, `train_log.csv`, `tokenizer.json` and, when it finishes,
`final.pt` into its `--out-dir` (default `runs/boop-1`, which is gitignored). The script refuses to
write into `models/`, so the released weights cannot be overwritten by accident. Try a new run with
`boop-generate --weights runs/my-run/final.pt --message "hello!"`, and plot it with
`python training/boop-1/plot_loss.py --log runs/my-run/train_log.csv --out runs/my-run/loss.png`.

Exact reproduction of the original numbers needs the same PyTorch build and thread count (4);
other set-ups give slightly different, equally valid runs.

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

[`datasets/boop-1/v2/build_dataset.py`](../../datasets/boop-1/v2/build_dataset.py) writes about 2.6 million characters (8,767 short conversations) in this format:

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

The benchmark ([`benchmarks/results/boop-1-cpu-training.json`](../../benchmarks/results/boop-1-cpu-training.json)) measured about 12,500 to 13,300 characters a second on 4 threads,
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
this is the most interesting thing to try next (see *Ideas to try* below).

About 41% of replies are exact copies of lines in the training data. The rest are recombinations
of learned phrases, mistakes included.

Full details, including every probe reply, are in [`evaluations/boop-1/final/samples.md`](../../evaluations/boop-1/final/samples.md).

---

---

## Ideas for the next generation

- **Teach copying.** This is Boop-1's biggest gap. Add simple drills such as
  `User: say tikolan` / `Boop: Tikolan! Boop!` with random words, train for longer, and watch the
  'copies a new name' probe: if induction heads form, it should jump suddenly from 0.
- Mask the loss so the model learns only from Boop's lines, not the user's.
- A larger model: `n_layer=6, n_embd=192` is about 2.7M parameters and roughly 2.5× slower to train;
  `block_size=512` doubles the memory.
- A small byte-pair-encoding tokeniser once the model is bigger.
- More varied, hand-written conversations: at this size quality matters more than quantity.

See [Adding a new model generation](../../docs/training-new-models.md) for how a new model joins the project.
