"""
Chat with a Boop model in your terminal. Every reply is sampled from the trained
weights; nothing is scripted.

    python -m boop.chat                      # the default model (Boop-1.1)
    python -m boop.chat --model boop-1 --temperature 0.6 --top-k 10

Commands:  /reset  clear the conversation    /temp 0.7  change temperature
           /quit   leave
"""

import argparse

from .inference import load_boop, reply
from .paths import default_model_id, model_config

BANNER = r"""
   ____
  | __ )  ___   ___  _ __
  |  _ \ / _ \ / _ \| '_ \
  | |_) | (_) | (_) | |_) |
  |____/ \___/ \___/| .__/
                    |_|   by Evren Phoenix
"""


def main():
    ap = argparse.ArgumentParser(description="Chat with Boop in the terminal.")
    ap.add_argument(
        "--model",
        default=None,
        help="model id from models/registry.json (default: the default model)",
    )
    ap.add_argument("--weights", default=None, help="use this weights or checkpoint file instead")
    ap.add_argument("--temperature", type=float, default=None)
    ap.add_argument("--top-k", type=int, default=None)
    ap.add_argument(
        "--memory", type=int, default=None, help="how many previous exchanges to include as context"
    )
    args = ap.parse_args()

    mid = args.model or default_model_id()
    defaults = model_config(mid).get("sampling_defaults", {})
    temp = args.temperature if args.temperature is not None else defaults.get("temperature", 0.7)
    top_k = args.top_k if args.top_k is not None else defaults.get("top_k", 15)
    memory = args.memory if args.memory is not None else defaults.get("memory_turns", 3)

    model, tok = load_boop(model=mid, weights=args.weights)
    print(BANNER)
    print(
        f"{model_config(mid)['name']}: {model.num_params():,} parameters, running locally. "
        "Type /quit to leave, /reset to start over.\n"
    )
    history = []
    while True:
        try:
            msg = input("You:  ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not msg:
            continue
        if msg in ("/quit", "/exit"):
            break
        if msg == "/reset":
            history = []
            print("(conversation cleared)\n")
            continue
        if msg.startswith("/temp"):
            try:
                temp = float(msg.split()[1])
                print(f"(temperature set to {temp})\n")
            except (IndexError, ValueError):
                print("(usage: /temp 0.7)\n")
            continue
        msg = msg.replace("\n", " ")
        ans = reply(
            model, tok, history[-memory:] if memory else [], msg, temperature=temp, top_k=top_k
        )
        print(f"Boop: {ans}\n")
        history.append((msg, ans))


if __name__ == "__main__":
    main()
