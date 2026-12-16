# Boop-1.6 architecture

Boop-1.6 has exactly Boop-1.5's architecture and vocabulary. Training started from Boop-1.5's released weights (SHA-256 `c5514bcaf5dec6964e57eca923d026d099f47ff6fdaaf80c3b09d0e5a804593c`) and changed only their values. [Boop-1.5's architecture notes](../boop-1.5/architecture.md) describe every operation, and the [Python implementation](../../src/boop/rotary.py) and [TypeScript engine](../../web/src/engine/model.ts) are shared.

| Trainable component | Calculation | Parameters |
|---|---|---:|
| Token embeddings, tied output | 1,024 × 256 | 262,144 |
| Six residual blocks | 6 × (12 × 256² + 13 × 256) | 4,738,560 |
| Final LayerNorm | 2 × 256 | 512 |
| Pointer projection | 257 × 129 | 33,153 |
| **Total** | Counted once per trainable tensor | **5,034,369** |

- Decoder-only, pre-LayerNorm, six blocks of eight 32-dimensional heads, 1,024-unit exact-GELU feed-forward layers, rotary positions, tied embeddings, no dropout.
- 512-token context. The web app reads up to 3/4 of the window when the conversation is longer and slides it as the reply grows, as for Boop-1.5.
- A gated pointer head adds copy probabilities for tokens already in the context. This is what lets Boop repeat a new name or number. It has no lookup of prompts, names, facts or replies.
- [The tokeniser](tokenizer.json) is a byte-identical copy of Boop-1.5's: 96 characters plus 928 frequent words, with character fallback.

## Why the architecture was kept

Boop-1.5's failures were in what it had learned, not in its capacity. The investigation is in the [evaluation report](../../evaluations/boop-1.6/README.md).

- Its copy head already copies single-token names correctly when it has been trained to.
- Its window holds the longest training conversation (495 tokens) with room to spare.
- About 0.38 s per 4,096-token update on four CPU cores was enough for 18,000 updates in about two hours.

Keeping the shape also keeps the browser format (version 2), the parity tests and the download size (19.2 MiB of float32 weights) unchanged, and makes the comparison with Boop-1.5 about training alone.

## Browser prefill

Boop-1.6 ships with a change to the shared browser engine. The engine now reads the prompt 32 tokens at a time in one batched pass per layer, instead of one token at a time. The result is bit-identical: the engine tests compare logits and the key-value cache after chunked and stepwise prefill, for every model. The change affects only speed and applies to every model in the selector. Timings are in the [evaluation report](../../evaluations/boop-1.6/README.md).
