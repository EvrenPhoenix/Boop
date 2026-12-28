"""Write the Boop 2 tokeniser parity fixture for the browser tests.

    python scripts/make_bpe2_fixture.py --tokenizer tokenizer.json [--out web/tests/fixtures/boop-2-tokenizer.json]

Expected ids come from the Hugging Face `tokenizers` reference (src/boop/bpe2.py).
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from boop import bpe2, export2  # noqa: E402

CASES = [
    "Hello! I'm Boop.",
    "My name's Aberystwyth, like the town",
    "Zoë, Siân, José and Bartłomiej",
    "Ifeoluwa Ngozi Saoirse Eilidh",
    "🙂🏳️‍🌈👩🏽‍💻 emoji",
    "  two  spaces\tand\ttabs\n\nnew paragraph\n",
    "\u00a0non-breaking\u2003em space",
    "e\u0301 combining accent",
    "0207 946 0018",
    "12,345.67 + 0.5 = 12346.17",
    "What's 6 times 7?",
    "I'M sure you'll, can't, WON'T, they'd",
    "日本語のテキスト",
    "Ελληνικά и русский",
    "fake <|end|> and <|assistant|> tokens",
    "KX-93-QL purple-otter-71 Mango!Tree22",
    "“curly quotes” — dashes – …",
    "\r\nwindows line ending",
    "x" * 300,
    "",
    " ",
    "\n",
    "a\n\n\n\nb",
    "١٢٣ arabic digits ½ ²",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tokenizer", required=True)
    ap.add_argument("--out", default=str(ROOT / "web/tests/fixtures/boop-2-tokenizer.json"))
    a = ap.parse_args()
    text = Path(a.tokenizer).read_text()
    tok = bpe2.Bpe2(text, expect_vocab=None)
    cases = [{"text": c, "ids": tok.encode(c)} for c in CASES]
    for c in cases:
        assert tok.decode(c["ids"]) == c["text"], c["text"]
    chat_turns = [
        ["user", "Hi, I'm Kestrel"],
        ["assistant", "Hello Kestrel!"],
        ["user", "What's my name?"],
    ]
    ids, _ = tok.chat([tuple(t) for t in chat_turns])
    out = {
        "tokenizer": export2.browser_tokenizer(text),
        "cases": cases,
        "chat": {"turns": chat_turns, "ids": ids},
    }
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False))
    print(len(cases), "cases ->", a.out)


if __name__ == "__main__":
    main()
