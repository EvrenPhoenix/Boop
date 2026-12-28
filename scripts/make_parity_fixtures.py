"""
Produce reference outputs from the original PyTorch model, which the browser
engine (web/src/engine) must reproduce.

    python scripts/make_parity_fixtures.py                      # writes web/tests/fixtures/boop-1-parity.json
    python scripts/make_parity_fixtures.py --model boop-1.1     # writes web/tests/fixtures/boop-1.1-parity.json
    python scripts/make_parity_fixtures.py --check              # regenerate and compare with the committed file

For a model whose registered browser manifest holds int8 weights, the reference
model is the PyTorch model with the same rounding applied (src/boop/export.py),
which is exactly what the browser runs.

The fixture holds, for several prompts: the logits after the prompt, a greedy
continuation, and seeded sampled continuations (using src/boop/reference.py,
whose sampler and PRNG the browser engine copies exactly). One prompt is longer
than the context window and one continuation runs past it, to exercise
truncation and the window rule.
"""

import argparse
import json
import sys
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
try:
    import boop  # noqa: F401
except ImportError:
    sys.path.insert(0, str(ROOT / "src"))

from boop.inference import chat_prompt, load_boop  # noqa: E402
from boop.reference import Mulberry32, generate, last_logits  # noqa: E402

FIXTURES = ROOT / "web" / "tests" / "fixtures"

LONG_HISTORY = [
    ("hello!", "Hi there, friend!"),
    ("how are you?", "I'm feeling bouncy and happy! How are you?"),
    ("i'm good", "Yay! That makes me happy too!"),
    ("what's your favourite colour?", "Pink! Like a little nose! What's your favourite colour?"),
    ("blue", "Blue! That's lovely, like the sky and the sea!"),
]

CASES = [
    {"name": "creator", "prompt": chat_prompt([], "who made you?"), "stop_at_newline": True},
    {
        "name": "joke with history",
        "prompt": chat_prompt([("hello!", "Hi there, friend!")], "tell me a joke"),
        "stop_at_newline": True,
    },
    {
        "name": "prompt longer than the window",
        "prompt": chat_prompt(LONG_HISTORY, "who are you?"),
        "stop_at_newline": True,
    },
    {
        "name": "unicode normalisation",
        "prompt": chat_prompt([], "hi “Boop” — what’s up? \U0001f43e"),
        "stop_at_newline": True,
    },
    {
        "name": "free-running past the window",
        "prompt": chat_prompt([], "tell me a story about a dragon"),
        "stop_at_newline": False,
        "max_new_chars": 420,
    },
]
SAMPLED = [
    {"seed": 1, "temperature": 0.7, "top_k": 15},
    {"seed": 42, "temperature": 0.7, "top_k": 15},
    {"seed": 2026, "temperature": 1.0, "top_k": 0},
]


def browser_manifest(model_id):
    reg = json.loads((ROOT / "models" / "registry.json").read_text())
    entry = next(m for m in reg["models"] if m["id"] == model_id)
    return json.loads((ROOT / entry["browser_manifest"]).read_text())


def apply_int8(model):
    """Round every 2-D weight as the int8 export does, so PyTorch runs the browser's weights."""
    from boop.export import dequantise_rows, quantise_rows

    sd = model.state_dict()
    tied = (
        "lm_head.weight" in sd
        and sd["lm_head.weight"].data_ptr() == sd["tok_emb.weight"].data_ptr()
    )
    with torch.no_grad():
        for k, t in sd.items():
            if t.dim() == 2 and not (tied and k == "lm_head.weight"):
                t.copy_(dequantise_rows(*quantise_rows(t)))


def build(model_id):
    torch.set_num_threads(1)
    model, tok = load_boop(model=model_id)
    weights = browser_manifest(model_id)["weights"].get("dtype", "float32")
    if weights.startswith("int8"):
        apply_int8(model)
    cases = []
    inputs = CASES
    if model_id in ("boop-1.5", "boop-1.6"):  # the case set for the 512-token rotary models
        inputs = [
            CASES[0],
            CASES[1],
            CASES[3],
            {
                "name": "copy digits",
                "prompt": chat_prompt([], "repeat 763102"),
                "stop_at_newline": True,
            },
            {
                "name": "name recall",
                "prompt": chat_prompt([("my name is Lirva", "Hi Lirva!")], "what's my name?"),
                "stop_at_newline": True,
            },
            {
                "name": "truncate and shift",
                "prompt": chat_prompt(LONG_HISTORY * 7, "who are you?"),
                "stop_at_newline": False,
                "max_new_chars": 12,
            },
        ]
    if model_id == "boop-1.7":  # the 1,024-token byte-level model
        inputs = [
            CASES[0],
            CASES[1],
            {
                "name": "unicode and accents",
                "prompt": chat_prompt([], "hi “Boop” — what’s up? \U0001f43e café"),
                "stop_at_newline": True,
            },
            {
                "name": "arithmetic",
                "prompt": chat_prompt([], "what is 47 + 38?"),
                "stop_at_newline": True,
            },
            {
                "name": "name recall",
                "prompt": chat_prompt([("my name is Lirva", "Hi Lirva!")], "what's my name?"),
                "stop_at_newline": True,
            },
            {
                "name": "truncate and shift",
                "prompt": chat_prompt(LONG_HISTORY * 16, "who are you?"),
                "stop_at_newline": False,
                "max_new_chars": 40,
            },
        ]
    for c in inputs:
        max_new = c.get("max_new_chars", 200)
        ids = tok.encode(c["prompt"])[-model.cfg.block_size :]
        entry = {
            "name": c["name"],
            "prompt": c["prompt"],
            "prompt_chars": len(tok.encode(c["prompt"])),
            "stop_at_newline": c["stop_at_newline"],
            "max_new_chars": max_new,
            "logits": [round(v, 6) for v in last_logits(model, ids)],
            "greedy": generate(
                model,
                tok,
                c["prompt"],
                max_new,
                temperature=0,
                top_k=0,
                seed=0,
                stop_at_newline=c["stop_at_newline"],
            ),
            "sampled": [],
        }
        for s in SAMPLED:
            entry["sampled"].append(
                {
                    **s,
                    "text": generate(
                        model,
                        tok,
                        c["prompt"],
                        max_new,
                        temperature=s["temperature"],
                        top_k=s["top_k"],
                        seed=s["seed"],
                        stop_at_newline=c["stop_at_newline"],
                    ),
                }
            )
        cases.append(entry)
    rngs = {}
    for seed in (1, 2026, 4294967295):
        r = Mulberry32(seed)
        rngs[str(seed)] = [r.next() for _ in range(5)]
    cfg = json.loads((ROOT / "models" / model_id / "config.json").read_text())
    return {
        "model": model_id,
        "weights_sha256": cfg["weights"]["sha256"],
        "browser_weights": weights,
        "mulberry32": rngs,
        "cases": cases,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="boop-1", help="a registered model id (default: boop-1)")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    OUT = FIXTURES / f"{args.model}-parity.json"
    data = build(args.model)
    if args.check:
        old = json.loads(OUT.read_text())
        problems = []
        for a, b in zip(old["cases"], data["cases"]):
            worst = max(abs(x - y) for x, y in zip(a["logits"], b["logits"]))
            if worst > 1e-4:
                problems.append(f"{a['name']}: logits differ by {worst}")
            if a["greedy"] != b["greedy"] or a["sampled"] != b["sampled"]:
                problems.append(f"{a['name']}: generated text differs")
        if old["mulberry32"] != data["mulberry32"]:
            problems.append("mulberry32 sequence differs")
        print("\n".join(problems) or "fixtures match")
        sys.exit(1 if problems else 0)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
