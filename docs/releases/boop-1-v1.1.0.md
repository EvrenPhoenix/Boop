Boop-1.1 is a refined Boop-1, created by **Evren Phoenix**. It is the same tiny conversational model
with the same personality, trained further on new synthetic dialogue to copy names and numbers,
notice feelings and follow a conversation. Boop-1 (`boop-1-v1.0.0`) is unchanged and still available.

**Try it in your browser:** https://evrenphoenix.github.io/Boop/ (runs entirely on your device; Boop-1
can still be chosen in the model selector)

## The model

| | |
|---|---|
| Architecture | Identical to Boop-1: decoder-only transformer (GPT-style), 5 layers, 4 heads, 128-dimensional embeddings, 256-character context, tied embeddings |
| Parameters | 1,036,672 (unchanged) |
| Tokeniser | Boop-1's character-level vocabulary of 96 symbols, unchanged |
| Starting point | Boop-1's released step-7,499 checkpoint (weights and optimiser state), not random weights |
| Training | 12,000 steps in three phases of 50 minutes (150 minutes), 98,304,000 characters, the same 4-core Intel Xeon CPU, no GPU |
| Data | Dataset v3: 7.4 million characters of synthetic dialogue, 70% of Boop-1's data kept to limit forgetting; the loss covers Boop's lines only |
| Validation loss (Boop's lines) | 1.61 at the start → 0.176 on dataset v3's validation split; 0.242 → 0.208 on Boop-1's own validation dialogues |

## Evaluation

Both models were compared on held-out prompts, written before training and kept out of the data,
with identical sampling settings and seeds (10 samples and a greedy reply per prompt). Scoring is
strict.

| Held-out category | Boop-1 | Boop-1.1 |
|---|---|---|
| Copying names, words and numbers | 0% | **65%** |
| Emotion recognition | 11% | **32%** |
| Context and follow-ups | 7% | **27%** |
| Relevance to differently worded requests | 63% | 69% (not a significant change) |
| Arithmetic and counting | 9% | 11% (not a significant change) |

Over all held-out prompts Boop-1.1 is 21.6 points better (95% interval +13.2 to +30.0). It also
repeats itself less and stays more on topic.

**Where it is worse or still fails:**
- **Its own name.** Asked its name in an unfamiliar way ('what are you called?'), Boop-1.1 is right
  only 17% of the time, against 97% for Boop-1. It often answers with a story or uses the user's name.
- **Arithmetic** is still wrong. It now repeats the numbers in the question but rarely gives the right total.
- It misreads some feelings (bad news met with a cheerful greeting), copies names too eagerly, and
  does not accept 'no' gracefully.
- Personality markers are a little rarer: 60% of replies against 73%.

Full results, with failures quoted, are in the
[evaluation report](https://github.com/EvrenPhoenix/Boop/blob/main/evaluations/boop-1.1/README.md) and the
[model card](https://github.com/EvrenPhoenix/Boop/blob/main/models/boop-1.1/model-card.md).

## Files

| File | Contents |
|---|---|
| `boop-1.1.pt` | Final weights (step 11,999) |
| `boop-1.1.weights.bin`, `boop-1.1.manifest.json` | The same weights for the browser (float32, exact copy) |
| `boop-1.1-tokenizer.json`, `boop-1.1-config.json` | Tokeniser and model configuration |
| `boop-1.1-checkpoint-step11999.pt` | Full training state for resuming: weights, AdamW optimiser, step, random-number state |
| `boop-1.1-datasets.zip` | Dataset v3 with train and validation splits, the forgetting-check split and the generation scripts |
| `boop-1.1-evaluation.zip` | Held-out prompts, the evaluator and the full results against Boop-1 |
| `boop-1.1-training-loss.png` | Training loss graph |
| `SHA256SUMS.txt` | Checksums of all of the above |

The checkpoints at the end of phases 1 and 2 are kept on the
[`assets/boop-1.1`](https://github.com/EvrenPhoenix/Boop/tree/assets/boop-1.1/progress) branch.

## Install

```bash
git clone https://github.com/EvrenPhoenix/Boop.git && cd Boop
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -e .
boop-chat                    # Boop-1.1
boop-chat --model boop-1     # Boop-1
```

Verify downloaded files with `sha256sum -c SHA256SUMS.txt`. Fetch the large files into a clone with
`python scripts/download_assets.py boop-1.1 --all`.

Boop-1.1's code, data and weights are under the project's proprietary terms. It was developed with the help of an AI coding
assistant under Evren Phoenix's direction; its training data is synthetic.
