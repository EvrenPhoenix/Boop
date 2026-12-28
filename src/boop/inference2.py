"""
Load Boop 2 and sample replies. Fully offline: only local files are used.

This mirrors the browser engine (web/src/engine/host2.ts): the same chat template and system turn, the same rule for
dropping the oldest exchanges when a chat no longer fits, the same seeded sampler and the same repetition penalty.
`boop.inference` hands Boop 2 weights to this module, so `boop-chat` and `boop-generate` work as they do for 1.x.
"""

import math
import secrets

import torch

from . import bpe2, model2
from .reference import Mulberry32, sample

# The released decoding, used when a model's config.json does not say otherwise.
DECODING = {"temperature": 0.5, "top_k": 15, "rep_penalty": 1.3, "rep_exempt": True}


def from_checkpoint(ck, tokeniser, decoding=None):
    """Build (model, tokeniser) from a loaded 'boop-weights/1' dictionary and a tokeniser file."""
    fields = model2.Config.__dataclass_fields__
    model = model2.Boop2(
        model2.Config(**{k: v for k, v in ck["meta"]["model"].items() if k in fields})
    )
    model.load_state_dict(ck["model"])
    model.eval()
    tok = bpe2.Bpe2(str(tokeniser), expect_vocab=model.c.vocab)
    expected = ck["meta"].get("tokenizer_sha256")
    if expected and tok.sha256 != expected:
        raise ValueError("The tokeniser file is not the one these weights were trained with.")
    model.num_params = model.count_parameters
    model.decoding = dict(DECODING, **(decoding or {}))
    model.exempt = (
        frozenset(bpe2.rep_exempt_ids(tok)) if model.decoding["rep_exempt"] else frozenset()
    )
    return model, tok


def bounded_prompt(tok, turns, context, reply_budget):
    """Encode turns, dropping whole earliest exchanges until the prompt and the reply budget fit."""
    start = 0
    while True:
        ids = tok.chat(turns[start:])[0]
        if len(ids) + reply_budget <= context or start >= len(turns) - 1:
            return ids[-(context - reply_budget) :]
        pair = (
            turns[start][0] == "user"
            and start + 1 < len(turns)
            and turns[start + 1][0] == "assistant"
        )
        start += 2 if pair else 1


@torch.no_grad()
def generate_ids(
    model,
    ids,
    max_tokens,
    temperature,
    top_k,
    seed,
    rep_penalty=1.0,
    exempt=frozenset(),
    stop_ids=(bpe2.END, bpe2.EOT),
):
    """Yield new token ids one at a time, using a key and value cache."""
    c = model.c
    empty = torch.zeros(1, c.heads, 0, c.head_dim, dtype=model.embed.weight.dtype)
    caches = [(empty, empty) for _ in range(c.layers)]
    rng = Mulberry32(seed)
    generated, past, new = set(), 0, list(ids)
    for _ in range(max_tokens):
        x = torch.tensor([new])
        pos = torch.arange(past, past + len(new))[None]
        seg_q = torch.ones(1, len(new), dtype=torch.long)
        seg_k = torch.ones(1, past + len(new), dtype=torch.long)
        h, caches = model.hidden(
            x, pos, None, caches, model2.segment_mask(seg_q, seg_k, offset=past)
        )
        past += len(new)
        row = model.logits(h[0, -1]).tolist()
        if rep_penalty != 1.0:
            for i in generated:
                if i not in exempt:
                    row[i] = row[i] / rep_penalty if row[i] > 0 else row[i] * rep_penalty
        nxt = sample(row, temperature, top_k, rng)
        if nxt in stop_ids:
            return
        yield nxt
        if past >= c.context - 1:
            return
        generated.add(nxt)
        new = [nxt]


def _decode_until(model, tok, ids, max_new_chars, temperature, top_k, seed, stop_at_newline=False):
    d = model.decoding
    temperature = d["temperature"] if temperature is None else temperature
    top_k = d["top_k"] if top_k is None else top_k
    seed = secrets.randbits(32) if seed is None else seed
    out, text = [], ""
    for i in generate_ids(
        model, ids, model.c.context, temperature, top_k, seed, d["rep_penalty"], model.exempt
    ):
        out.append(i)
        text = tok.decode(out)
        if stop_at_newline and "\n" in text:
            return text.split("\n", 1)[0]
        if len(text) >= max_new_chars:
            break
    return text[:max_new_chars]


def complete(
    model,
    tok,
    prompt,
    max_new_chars=300,
    temperature=None,
    top_k=None,
    stop_at_newline=True,
    seed=None,
):
    """Continue raw text (no chat template). Returns only the new text."""
    ids = tok.encode(prompt)[-(model.c.context - min(256, math.ceil(max_new_chars / 2))) :]
    return _decode_until(model, tok, ids, max_new_chars, temperature, top_k, seed, stop_at_newline)


def reply(
    model, tok, history, user_message, max_new_chars=600, temperature=None, top_k=None, seed=None
):
    """Answer `user_message` after `history`, a list of (user, boop) exchanges."""
    turns = []
    for u, b in history:
        turns += [("user", u), ("assistant", b)]
    turns.append(("user", user_message))
    budget = min(256, max(32, math.ceil(max_new_chars / 2)))
    ids = bounded_prompt(tok, turns, model.c.context, budget)
    return _decode_until(model, tok, ids, max_new_chars, temperature, top_k, seed).strip()
