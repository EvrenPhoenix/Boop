# Boop 2 architecture

Frozen on 17 December 2026, before training. Code: [src/boop/model2.py](../../src/boop/model2.py),
tokeniser [src/boop/bpe2.py](../../src/boop/bpe2.py), browser engine
[web/src/engine/model2.ts](../../web/src/engine/model2.ts).

## Model

| | |
|---|---|
| Type | dense causal decoder, trained from random initialisation (seed 2026) |
| Blocks | 12, pre-RMSNorm (eps 1e-5), two learned norm scales per block, final RMSNorm |
| Width | 768 |
| Attention | standard multi-head, 12 heads of 64, rotary positions (θ = 10,000), no biases |
| Feed-forward | SwiGLU, hidden width 2,048, no biases |
| Output | tied to the token embedding; no copy (pointer) head |
| Context | 1,024 tokens |
| Parameters | **100,682,496** (counted from the unique trainable tensors and asserted in code and tests) |

20,480 × 768 + 12 × (4 × 768² + 3 × 768 × 2,048 + 2 × 768) + 768 = 100,682,496.

Boop-1.7's gated copy head is not in the baseline. If evaluation had shown a clear regression in
copying names and codes, the plan was to check tokenisation, masks and data first, and only then
try a separately versioned copy-head variant; the architecture is never changed within a resume.

## Packed training rows

Training rows hold several independent documents or chats. Each token carries a segment id;
attention is causal and never crosses a segment, positions restart at 0 in each segment, padding
has segment 0, and a target is counted only when it is in the same segment as its input (and, for
chats, is part of an assistant reply). `tests/test_boop_2_host.py` checks that a packed row gives
exactly the logits of its documents run separately.

## Tokeniser

Byte-level BPE with 20,480 entries, trained only on the training split: six control tokens
(`<|pad|>`, `<|endoftext|>`, `<|system|>`, `<|user|>`, `<|assistant|>`, `<|end|>`), all 256 byte
symbols, then merges. There is no normalisation, so any string round-trips exactly. Before merging,
text is split so that every digit is its own piece, a newline is its own piece, words keep one
leading space and common contractions are separate. Control tokens are only ever inserted by the
chat template: text that looks like `<|end|>` is encoded as ordinary bytes.

Chat template: `<|system|>S<|end|><|user|>U<|end|><|assistant|>A<|end|>…`; a reply ends at
`<|end|>`.

## Identity input

The app supplies a fixed system turn with factual project details (Boop's name, its creator Evren
Phoenix, its lavender look and heart-shaped nose, and its manner). This is an input at inference
time, disclosed here and in the model card, and tested separately. The weights did not learn these
facts from training data, and Boop 2 should not be described as knowing them without the system
turn.

## Browser formats

Format version 4 (sharded, checksummed). Norm scales stay float32; the tied embedding is int8 with
one scale per row; other matrices are int8 per row (int8 export) or int4 in groups of 32 with a
float16 scale per group (int4 export). The engine keeps weights quantised in memory and dequantises
inside the dot products.
