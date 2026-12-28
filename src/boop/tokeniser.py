"""
Character-level tokeniser for Boop-1 and Boop-1.1 (the same 96-character vocabulary).

Why character-level? With only ~1M parameters, a big subword vocabulary would
eat a large share of the model in its embedding table. A fixed set of 96
characters (printable ASCII plus newline) keeps the embedding tiny, needs no
separate training step and copes gracefully with typos and new words.
"""

import json
import re

UNK_CHAR = "?"


class CharTokeniser:
    def __init__(self, chars):
        self.chars = list(chars)
        self.stoi = {c: i for i, c in enumerate(self.chars)}
        self.itos = {i: c for i, c in enumerate(self.chars)}
        self.unk_id = self.stoi[UNK_CHAR]

    @classmethod
    def default(cls):
        # newline + printable ASCII (space .. ~)
        return cls(["\n"] + [chr(i) for i in range(32, 127)])

    @property
    def vocab_size(self):
        return len(self.chars)

    def encode(self, text):
        # Map typographic quotes and dashes to ASCII, anything else unknown -> '?'
        text = (
            text.replace("‘", "'")
            .replace("’", "'")
            .replace("“", '"')
            .replace("”", '"')
            .replace("–", "-")
            .replace("—", "-")
        )
        return [self.stoi.get(c, self.unk_id) for c in text]

    def decode(self, ids):
        return "".join(self.itos[int(i)] for i in ids)

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"type": "char", "chars": self.chars}, f, indent=1)

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if data["type"] == "byte-bpe":  # Boop-1.7 and later
            from .bpe import BPETokeniser

            return BPETokeniser.load(path)
        return (WordTokeniser if data["type"] == "word-char" else cls)(data["chars"])


class WordTokeniser(CharTokeniser):
    """Frequent space-prefixed words plus lossless ASCII character fallback."""

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"type": "word-char", "chars": self.chars}, f, indent=1)
            f.write("\n")

    def encode(self, text):
        ids = []
        for piece in re.findall(r" [A-Za-z]+|[A-Za-z]+|.", text, re.S):
            if piece in self.stoi:
                ids.append(self.stoi[piece])
            else:
                ids.extend(super().encode(piece))
        return ids
