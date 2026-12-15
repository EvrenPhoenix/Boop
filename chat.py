"""
Chat with Boop-1 in your terminal. Every reply is sampled from the trained
weights; nothing is scripted.

    python chat.py
    python chat.py --temperature 0.6 --top-k 10

Commands:  /reset  clear the conversation    /temp 0.7  change temperature
           /quit   leave
"""

import argparse

from boop.inference import DEFAULT_WEIGHTS, load_boop, reply

BANNER = r"""
   ____                          _
  | __ )  ___   ___  _ __       / |
  |  _ \ / _ \ / _ \| '_ \ _____| |
  | |_) | (_) | (_) | |_) |_____| |
  |____/ \___/ \___/| .__/      |_|
                    |_|   a tiny AI by Evren Phoenix
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", default=DEFAULT_WEIGHTS)
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--top-k", type=int, default=15)
    ap.add_argument("--memory", type=int, default=3, help="how many previous exchanges to include as context")
    args = ap.parse_args()

    model, tok = load_boop(args.weights)
    print(BANNER)
    print(f"Loaded {model.num_params():,} parameters. Type /quit to leave, /reset to start over.\n")
    history = []
    temp = args.temperature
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
        ans = reply(model, tok, history[-args.memory:] if args.memory else [], msg,
                    temperature=temp, top_k=args.top_k)
        print(f"Boop: {ans}\n")
        history.append((msg, ans))


if __name__ == "__main__":
    main()
