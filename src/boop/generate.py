"""
Standalone offline generation with a Boop model.

    python -m boop.generate --message "who made you?"            # one chat reply
    python -m boop.generate --message "hello" --samples 5         # several replies
    python -m boop.generate --raw "User: hi\\nBoop:" --chars 400   # free-running text
"""

import argparse

from .inference import complete, load_boop, reply


def main():
    ap = argparse.ArgumentParser(description="Generate text with Boop.")
    ap.add_argument("--model", default=None, help="model id from models/registry.json")
    ap.add_argument("--weights", default=None, help="use this weights or checkpoint file instead")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--message", help="a single user message; prints the model's reply")
    g.add_argument("--raw", help="raw prompt text to continue (use \\n for new lines)")
    ap.add_argument("--samples", type=int, default=1)
    ap.add_argument("--chars", type=int, default=300)
    ap.add_argument(
        "--temperature",
        type=float,
        default=None,
        help="default: 0.7 (Boop 2: its released setting)",
    )
    ap.add_argument("--top-k", type=int, default=None, help="default: 15")
    ap.add_argument("--seed", type=int, default=None)
    args = ap.parse_args()

    model, tok = load_boop(model=args.model, weights=args.weights)
    prompt = None if args.raw is None else args.raw.replace("\\n", "\n")
    boop2 = type(model).__name__ == "Boop2"
    temperature = args.temperature if args.temperature is not None or boop2 else 0.7
    top_k = args.top_k if args.top_k is not None or boop2 else 15
    for i in range(args.samples):
        seed = None if args.seed is None else args.seed + i
        kw = dict(max_new_chars=args.chars, temperature=temperature, top_k=top_k, seed=seed)
        if args.message is not None:
            print(f"Boop: {reply(model, tok, [], args.message, **kw)}")
        else:
            out = complete(model, tok, prompt, stop_at_newline=False, **kw)
            print(prompt + out)
            print("-" * 60)


if __name__ == "__main__":
    main()
