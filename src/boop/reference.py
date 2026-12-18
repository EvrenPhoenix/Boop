"""
Reference implementation of the browser engine's generation algorithm.

The web app (web/src/engine/) runs Boop models in JavaScript with a key/value
cache. This module reproduces the same algorithm in Python using the original
PyTorch model, so the two can be compared on identical inputs:

* the same seeded random-number generator (mulberry32);
* the same sampler (temperature, then top-k, then softmax, then one uniform draw);
* the same context-window rule: the prompt is cut to its last `block_size`
  characters; when the window is full, it is cut to its last `keep` characters
  (three quarters of the block) and positions restart from zero.

Within a full window the logits are identical to `Boop.generate` in model.py;
the only difference from that original sampling loop is the window rule above,
which the cached browser engine needs to stay fast (the original slides the
window one character at a time).
"""

import math

import torch


class Mulberry32:
    """Tiny seeded PRNG, bit-for-bit identical to the JavaScript version."""

    def __init__(self, seed: int):
        self.state = seed & 0xFFFFFFFF

    def next(self) -> float:
        self.state = (self.state + 0x6D2B79F5) & 0xFFFFFFFF
        t = self.state
        t = _imul(t ^ (t >> 15), t | 1)
        t ^= (t + _imul(t ^ (t >> 7), t | 61)) & 0xFFFFFFFF
        t &= 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0


def _imul(a: int, b: int) -> int:
    return (a * b) & 0xFFFFFFFF


def sample(logits, temperature: float, top_k: int, rng: Mulberry32) -> int:
    """Pick the next character id from a list of logits (Python floats)."""
    if temperature <= 0:
        best = 0
        for i in range(1, len(logits)):
            if logits[i] > logits[best]:
                best = i
        return best
    order = sorted(range(len(logits)), key=lambda i: (-logits[i], i))
    k = len(logits) if not top_k or top_k <= 0 else min(top_k, len(logits))
    kept = order[:k]
    scaled = [logits[i] / temperature for i in kept]
    m = max(scaled)
    weights = [math.exp(s - m) for s in scaled]
    total = sum(weights)
    u = rng.next() * total
    acc = 0.0
    for i, w in zip(kept, weights):
        acc += w
        if u < acc:
            return i
    return kept[-1]


@torch.no_grad()
def last_logits(model, window_ids):
    x = torch.tensor([window_ids], dtype=torch.long)
    logits, _ = model(x)
    return logits[0, -1].tolist()


@torch.no_grad()
def generate(
    model,
    tok,
    prompt,
    max_new_chars=300,
    temperature=0.7,
    top_k=15,
    seed=1,
    stop_at_newline=True,
    keep=None,
):
    """Generate exactly as the browser engine does. Returns the new text."""
    block = model.cfg.block_size
    keep = keep or (block * 3) // 4
    rng = Mulberry32(seed)
    ids = tok.encode(prompt)[-block:]
    newline = tok.stoi["\n"]
    out = []
    remaining = max_new_chars
    while remaining > 0:
        nxt = sample(last_logits(model, ids), temperature, top_k, rng)
        if stop_at_newline and nxt == newline:
            break
        out.append(nxt)
        remaining -= len(tok.chars[nxt])
        ids = ids + [nxt]
        if len(ids) > block:
            ids = ids[-keep:]
    return tok.decode(out)[:max_new_chars]
