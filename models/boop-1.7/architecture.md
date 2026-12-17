# Boop-1.7 architecture

Boop-1.7 is a new model trained from random initialisation. It shares no weights with earlier generations: its tokeniser is new, so none of Boop-1.6's embeddings or output weights could be reused, and transferring only the inner blocks would have kept Boop-1.5's smaller width and shorter context.

| Trainable component | Calculation | Parameters |
|---|---|---:|
| Token embeddings, tied output | 3,072 × 320 | 983,040 |
| Eight residual blocks | 8 × (4 × 320² + 3 × 320 × 864 + 2 × 320) | 9,917,440 |
| Final RMSNorm | 320 | 320 |
| Pointer projection | 320 × 129 + 129 | 41,409 |
| **Total** | Counted once per trainable tensor | **10,942,209** |

The count is `SwiGLUBoop.num_params()` and is checked by the tests and by the browser engine when it loads the weights.

## The network

[Python](../../src/boop/swiglu.py) · [TypeScript](../../web/src/engine/model17.ts)

- Decoder-only transformer with eight pre-norm residual blocks.
- **Width 320, five heads of 64 dimensions**, causal self-attention with rotary position embeddings (rotate-half, base 10,000) on queries and keys.
- **SwiGLU feed-forward layers** (`W2 (silu(W1 x) ⊙ W3 x)`, hidden size 864) instead of Boop-1.5's GELU layers. At the same parameter count, gated feed-forward layers reach a lower loss than GELU ones (Shazeer, 'GLU Variants Improve Transformer', 2020), and the hidden size 864 (2.7 × 320) keeps the block at the size of a 4× GELU layer.
- **RMSNorm** (ε = 10⁻⁵) and no bias terms: simpler and slightly faster, as in most recent small language models.
- **512-token context.** The design allowed 1,024 tokens, but every training sequence was 512 tokens long, so positions beyond 512 were never trained: on held-out dialogue the loss is about 1 nat per token at positions 256–512, then 2.8 at 512–768 and 5.7 at 768–1,024. The released configuration therefore uses the 512 positions that were trained. With the new tokeniser 512 tokens hold about 1,500 characters of dataset v6's held-out dialogue (2.92 characters per token), against about 1,000 for Boop-1.6's 512 word/character tokens (1.99 per token), so the same window holds about half as much conversation again. The web app keeps three quarters of the window when a conversation outgrows it, as before. Rotary embeddings have no parameters, so the parameter count is the same either way.
- Tied input and output embeddings; no dropout (the data is far larger than the model can memorise).
- **Pointer (copy) head**, as introduced in Boop-1.5: a 64-dimensional query and key per position and a gate, all from one linear layer. The gate (`16 × sigmoid`, starting near 0.12 × 16) adds the attention probabilities to the logits of the tokens already in the context. This is what lets a small model repeat a name or code it has never seen. It is learned like every other weight: nothing is matched, looked up or hard-coded.

Initialisation: normal(0, 0.02) for all matrices, with the attention output and `W2` scaled by 1/√(2 × 8); pointer bias zero except the gate, −2.

## The tokeniser

[tokenizer.json](tokenizer.json) · [Python](../../src/boop/bpe.py) · [TypeScript](../../web/src/engine/bpe.ts)

A byte-level BPE with 3,072 entries: the 256 byte values and 2,816 merges.

1. Text is normalised: Unicode NFC, curly quotes and dashes to ASCII, the ellipsis to three dots, non-breaking spaces to spaces and CR/CRLF to LF. (The same normalisation is applied in Python and in the browser.)
2. A pre-tokeniser splits it into pieces: a newline; English contractions ('s, 't, 're, 've, 'm, 'll, 'd); a word with at most one leading space; **one digit**; a run of punctuation with at most one leading space; whitespace.
3. Each piece becomes UTF-8 bytes, and merges are applied lowest rank first. Merges never cross piece boundaries, so the newline (id 10) is always its own token and Boop can stop at the end of a line.

Because every byte is in the vocabulary there is no unknown token: any name, accented letter or emoji can be written and copied. Digits are always single tokens, so "47 + 38" is `4` `7` ` +` ` ` `3` `8`, the same way for every number, which is what arithmetic needs. Names split at ordinary sub-word boundaries (" Lirva" is ` L` `ir` `va`; " Clover" is ` C` `lo` `ver`), so a name that is also an English word is not a special token, and a name followed by punctuation tokenises the same as without it.

### Why this tokeniser

| Option considered | Problem |
|---|---|
| Keep Boop-1.5's word/character hybrid (1,024 entries) | Whole-word name tokens (" Clover", " Ember") made names that are also vocabulary words behave differently from other names: this is why Boop-1.6 confused them with "Boop". Unknown characters became one shared token. |
| Character level | Every reply costs 3× more steps, and a 1,024-character window holds little conversation. |
| A pretrained tokeniser (GPT-2 and similar) | 50,000 entries would need 16M parameters for embeddings alone, more than the whole budget. |
| **Byte-level BPE trained on Boop's own text** | Chosen. |

Vocabulary size was chosen by measurement. Bytes per token on held-out text (more is better):

| Entries | Books | Dialogue | Embedding parameters at width 320 |
|---:|---:|---:|---:|
| 2,048 | 3.05 | 2.64 | 655,360 |
| **3,072** | **3.26** | **2.75** | **983,040** |
| 4,096 | 3.41 | 2.80 | 1,310,720 |
| 6,144 | 3.59 | 2.88 | 1,966,080 |

3,072 gets most of the compression for a third of the embedding cost of 6,144, leaving the parameters for the transformer blocks. It was trained (deterministically; two builds were byte-identical) on the book corpus and Boop-1.6's v5 dialogue, and has never seen dataset v6.

## Why this shape

Throughput on this project's CPUs decided between shapes with about 10–11M parameters ([bench.py](../../training/boop-1.7/bench.py), batch 16 × 512 tokens, bfloat16 on the 4-core Intel Xeon used for training; tokens per second):

| Width × layers | Vocabulary 2,048 | Vocabulary 4,096 |
|---|---:|---:|
| 256 × 10 | 9,198 | 7,086 |
| 320 × 8 | 9,047 | ~7,100–8,000 |
| 384 × 6 | 8,674 | 8,235 |

320 × 8 sits between depth (better for reasoning over context) and width (faster on CPUs), and its 64-dimensional heads match the pointer head. On Camber's AMD EPYC 7R13 nodes, which lack bfloat16 support, the same model trains in 32-bit floats at 1,807 tokens per second on 2 threads and 2,602 on 4 (XXSmall node).

## Browser

The browser engine runs the same forward pass in TypeScript with a key/value cache and reproduces the PyTorch logits to within 10⁻⁴; greedy and seeded replies are identical (see [web/tests](../../web/tests)). The web app downloads **8-bit weights** (11.1 MB instead of 43.8 MB): every matrix is stored as int8 with one float32 scale per row (symmetric, round to nearest), and norms stay in float32. The rule for adopting them was fixed before any result was seen and was met on the development probes: the sampled pass rate fell by 0.4 points (limit 1.5), bits per byte rose by 0.01% (limit 1%) and 96% of greedy replies were identical (limit 90%). The engine multiplies with the dequantised values, so the PyTorch reference rounds its weights the same way ([quantisation.py](../../evaluations/boop-1.7/quantisation.py), [export.py](../../src/boop/export.py)), and the parity fixtures check the 8-bit download against it.
