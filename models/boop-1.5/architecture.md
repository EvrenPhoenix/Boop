# Boop-1.5 architecture

Boop-1.5 is a decoder-only transformer. The [Python implementation](../../src/boop/rotary.py) shares Boop's pre-LayerNorm residual blocks, exact GELU, tied input and output weights and causal scaled dot-product attention. The [TypeScript engine](../../web/src/engine/model.ts) evaluates the same operations a token at a time with cached keys and values.

| Trainable component | Calculation | Parameters |
|---|---|---:|
| Token embeddings, tied output | 1,024 × 256 | 262,144 |
| Six residual blocks | 6 × (12 × 256² + 13 × 256) | 4,738,560 |
| Final LayerNorm | 2 × 256 | 512 |
| Pointer projection | 257 × 129 | 33,153 |
| **Total** | Counted once per trainable tensor | **5,034,369** |

Each block uses eight 32-dimensional heads and a 1,024-unit feed-forward layer. LayerNorm epsilon is 1e-5. Dropout is zero. The maximum input length is 512 tokens. Linear and embedding weights start at normal standard deviation 0.02, residual projections at 0.02 divided by √12. Linear biases start at zero except the pointer gate bias of −2.

## Positions and copying

Rotary attention pairs components i and i+16 of each query and key, at angle position × 10000^(−2i/32) for i from 0 to 15. This expresses distance without a learned absolute position table. Values are unchanged. PyTorch's fused scaled dot-product attention applies the causal mask.

A learned projection of each final normalised state produces a 64-dimensional query, 64-dimensional key and scalar gate. At position t, take the softmax of query-key dot products divided by 8 over positions 0 through t. Sum these attention probabilities by source token id and multiply by 16 times the sigmoid of the current gate. Add that vector to the tied language-model logits before sampling. The network learns which tokens matter and when to copy. It has no lookup of prompts, names, facts or replies. Repeated characters can receive excess probability.

Both the decoder width and vocabulary changed, so the earlier checkpoint cannot initialise these tensors directly. Expanding or slicing them could preserve fragments of learned features but would break their relationship to token ids, learned positions and attention dimensions. Training from random weights keeps a clean experiment and avoids importing the earlier self-name regression. The trade-off is that conversational patterns have to be learned again on a small CPU budget.

## Tokenisation

The first 96 ids are newline followed by printable ASCII. The other 928 are the most frequent matches of the training-only pattern ` [A-Za-z]+|[A-Za-z]{2,}` in order of decreasing count, breaking ties by first appearance. Encoding scans case-sensitive ASCII letter runs with an optional single leading space, otherwise one code point at a time. Exact vocabulary matches become a single token. Unmatched pieces fall back to individual characters using Boop's original typographic quote and dash normalisation and “?” for unknown code points. Digits stay separate. Decoding concatenates pieces.

This hybrid reduces training sequence length by about 60% relative to characters. It keeps unseen ASCII strings representable, at the cost of sparse representations for rare spellings. The same text can have several generated token sequences. Reported bits per byte use the deterministic encoder's sequence, an upper bound on the loss obtained by summing all equivalent segmentations.
