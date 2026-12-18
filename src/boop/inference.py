"""
Load a Boop model and sample replies. Fully offline: only local files are used.
"""

import torch

from .model import Boop, BoopConfig
from .paths import default_model_id, model_config, model_dir
from .tokeniser import CharTokeniser


def resolve_files(model=None, weights=None, tokeniser=None):
    """Return (weights_path, tokeniser_path) for a registered model id, with optional overrides."""
    if weights is None or tokeniser is None:
        mid = model or default_model_id()
        cfg = model_config(mid)
        d = model_dir(mid)
        weights = weights or d / cfg["weights"]["file"]
        tokeniser = tokeniser or d / cfg["tokenizer"]
    return weights, tokeniser


def load_boop(model=None, weights=None, tokeniser=None, threads=None):
    """Load a model by id (e.g. 'boop-1'), or from explicit weight and tokeniser files.

    `weights` may be a final weights file or a full training checkpoint: both hold
    'model' (a state dict) and 'config'.
    """
    if threads:
        torch.set_num_threads(threads)
    weights, tokeniser = resolve_files(model, weights, tokeniser)
    ck = torch.load(weights, map_location="cpu", weights_only=False)
    arch = ck["config"].get("architecture")
    if arch is None and "ff_hidden" in ck["config"]:  # Boop-1.7 training checkpoints omit the name
        arch = "rotary-swiglu-pointer"
    if arch == "rotary-pointer":
        from .rotary import RotaryBoop, RotaryConfig

        m = RotaryBoop(RotaryConfig(**ck["config"]))
    elif arch == "rotary-swiglu-pointer":
        from .swiglu import SwiGLUBoop, SwiGLUConfig

        m = SwiGLUBoop(SwiGLUConfig(**ck["config"]))
    else:
        m = Boop(BoopConfig(**ck["config"]))
    m.load_state_dict(ck["model"])
    m.eval()
    return m, CharTokeniser.load(tokeniser)


def complete(
    model,
    tok,
    prompt,
    max_new_chars=300,
    temperature=0.8,
    top_k=20,
    stop_at_newline=True,
    seed=None,
):
    """Continue `prompt` with characters sampled from the model; returns only the new text."""
    if getattr(model.cfg, "architecture", None) in ("rotary-pointer", "rotary-swiglu-pointer"):
        from .reference import generate
        import secrets

        return generate(
            model,
            tok,
            prompt,
            max_new_chars,
            temperature,
            top_k,
            secrets.randbits(32) if seed is None else seed,
            stop_at_newline,
        ).rstrip("\n")
    if seed is not None:
        torch.manual_seed(seed)
    ids = tok.encode(prompt)[-model.cfg.block_size :]
    x = torch.tensor([ids], dtype=torch.long)
    stop = [tok.stoi["\n"]] if stop_at_newline else None
    out = model.generate(x, max_new_chars, temperature=temperature, top_k=top_k, stop_ids=stop)
    return tok.decode(out[0, len(ids) :].tolist()).rstrip("\n")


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
