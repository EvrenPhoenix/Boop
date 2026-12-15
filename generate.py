"""
Standalone offline generation with Boop-1.

    python generate.py --message "who made you?"          # one chat reply
    python generate.py --message "hello" --samples 5       # several replies
    python generate.py --raw "User: hi\nBoop:" --chars 400  # free-running text
"""

import argparse

from boop.inference import DEFAULT_WEIGHTS, chat_prompt, complete, load_boop


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", default=DEFAULT_WEIGHTS)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--message", help="a single user message; prints Boop-1's reply")
    g.add_argument("--raw", help="raw prompt text to continue (use \\n for new lines)")
    ap.add_argument("--samples", type=int, default=1)
    ap.add_argument("--chars", type=int, default=300)
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--top-k", type=int, default=15)
    ap.add_argument("--seed", type=int, default=None)
    args = ap.parse_args()

    model, tok = load_boop(args.weights)
    if args.message is not None:
        prompt, stop = chat_prompt([], args.message), True
    else:
        prompt, stop = args.raw.replace("\\n", "\n"), False
    for i in range(args.samples):
        seed = None if args.seed is None else args.seed + i
        out = complete(model, tok, prompt, max_new_chars=args.chars, temperature=args.temperature,
                       top_k=args.top_k, stop_at_newline=stop, seed=seed)
        if args.message is not None:
            print(f"Boop: {out.strip()}")
        else:
            print(prompt + out)
            print("-" * 60)


if __name__ == "__main__":
    main()
