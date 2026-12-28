Boop-1 is the first model of the Boop project, created by **Evren Phoenix**: a tiny conversational
language model with a cute, friendly and playful personality, trained from scratch on a CPU.

**Try it in your browser:** https://evrenphoenix.github.io/Boop/ (runs entirely on your device)

## The model

| | |
|---|---|
| Architecture | Decoder-only transformer (GPT-style), 5 layers, 4 heads, 128-dimensional embeddings, 256-character context, tied embeddings |
| Parameters | 1,036,672 |
| Tokeniser | Character-level, 96 symbols (newline and printable ASCII) |
| Training | 7,500 steps in two phases (54.3 + 36.3 = 90.6 minutes), 61,440,000 characters, 4-core Intel Xeon CPU, no GPU |
| Data | About 2.6 million characters of synthetic dialogue per dataset version, written for this project |
| Validation loss | 4.5625 at step 0 → 0.2263 at the end (training log); 0.2279 over the full validation set |

**What it does well:** says who it is and who made it, including for phrasings it has never seen,
keeps a consistent and affectionate voice, and gives the right kind of reply (a joke, a song,
comfort, a goodbye).

**What it cannot do:** copy new names or numbers from the conversation (so it does not remember
your name), do arithmetic (sums are essentially random), or reliably keep to the question (it
sometimes answers a different one). It knows only its small training world and reads only the last
256 characters. Full results are in the [model card](https://github.com/EvrenPhoenix/Boop/blob/main/models/boop-1/model-card.md).

## Files

| File | Contents |
|---|---|
| `boop-1.pt` | Final weights (step 7,499) |
| `boop-1.weights.bin`, `boop-1.manifest.json` | The same weights for the browser (float32, exact copy) |
| `boop-1-tokenizer.json`, `boop-1-config.json` | Tokeniser and model configuration |
| `boop-1-phase1.pt` | Weights at the end of phase 1 (step 4,499) |
| `boop-1-checkpoint-step7499.pt` | Full training state for resuming: weights, AdamW optimiser, step, random-number state |
| `boop-1-datasets.zip` | Dataset versions 1 and 2, train and validation splits, generation scripts |
| `boop-1-evaluation.zip` | Evaluation results and samples for the final and phase-1 weights |
| `boop-1-training-loss.png` | Training loss graph |
| `boop-1-original-project.zip` | The complete original project, exactly as trained |
| `SHA256SUMS.txt` | Checksums of all of the above |

## Install

```bash
git clone https://github.com/EvrenPhoenix/Boop.git && cd Boop
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -e .
boop-chat
```

Verify downloaded files with `sha256sum -c SHA256SUMS.txt`. Fetch the large files into a clone with
`python scripts/download_assets.py --all`.

Boop-1's code, data and weights are under the project's proprietary terms. It was developed with the help of an AI coding
assistant under Evren Phoenix's direction; its training data is synthetic.
