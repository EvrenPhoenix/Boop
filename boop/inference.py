"""
Shared helpers for loading Boop-1 and sampling replies. Fully offline:
only the local weights file and tokeniser are used.
"""

import os

import torch

from .model import Boop, BoopConfig
from .tokeniser import CharTokeniser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_WEIGHTS = os.path.join(ROOT, "checkpoints", "boop1.pt")
DEFAULT_TOKENISER = os.path.join(ROOT, "tokeniser.json")


def load_boop(weights=DEFAULT_WEIGHTS, tokeniser=DEFAULT_TOKENISER, threads=None):
    if threads:
        torch.set_num_threads(threads)
    ck = torch.load(weights, map_location="cpu", weights_only=False)
    model = Boop(BoopConfig(**ck["config"]))
    model.load_state_dict(ck["model"])
    model.eval()
    return model, CharTokeniser.load(tokeniser)


def complete(model, tok, prompt, max_new_chars=300, temperature=0.8, top_k=20, stop_at_newline=True, seed=None):
    """Continue `prompt` with characters sampled from the model; returns only the new text."""
    if seed is not None:
        torch.manual_seed(seed)
    ids = tok.encode(prompt)[-model.cfg.block_size:]
    x = torch.tensor([ids], dtype=torch.long)
    stop = [tok.stoi["\n"]] if stop_at_newline else None
    out = model.generate(x, max_new_chars, temperature=temperature, top_k=top_k, stop_ids=stop)
    return tok.decode(out[0, len(ids):].tolist()).rstrip("\n")


def chat_prompt(history, user_message):
    """Build the dialogue prompt in the same format as the training data."""
    lines = []
    for u, b in history:
        lines += [f"User: {u}", f"Boop: {b}"]
    lines += [f"User: {user_message}", "Boop:"]
    return "\n".join(lines)


def reply(model, tok, history, user_message, **kw):
    text = complete(model, tok, chat_prompt(history, user_message), **kw)
    return text.strip()
