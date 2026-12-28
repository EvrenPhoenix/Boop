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
        if weights is None:
            weights = d / cfg["weights"]["file"]
            # Weights too large for git (Boop 2) are fetched by scripts/download_assets.py into checkpoints/.
            if not weights.is_file():
                weights = d / "checkpoints" / cfg["weights"]["file"]
            if not weights.is_file():
                raise FileNotFoundError(
                    f"{cfg['weights']['file']} is not in this checkout. Fetch it with: "
                    f"python scripts/download_assets.py {mid}"
                )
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
    if ck.get("meta", {}).get("format") == "boop-weights/1":  # Boop 2
        from .inference2 import from_checkpoint

        d = model_config(model or default_model_id()).get("sampling_defaults", {})
        return from_checkpoint(
            ck, tokeniser, {k: d[k] for k in ("temperature", "top_k", "rep_penalty") if k in d}
        )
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


def _is_boop2(model):
    return type(model).__name__ == "Boop2"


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
    if _is_boop2(model):
        from .inference2 import complete as complete2

        return complete2(
            model, tok, prompt, max_new_chars, temperature, top_k, stop_at_newline, seed
        )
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
    if _is_boop2(model):  # its own chat template and system turn
        from .inference2 import reply as reply2

        return reply2(model, tok, history, user_message, **kw)
    text = complete(model, tok, chat_prompt(history, user_message), **kw)
    return text.strip()
