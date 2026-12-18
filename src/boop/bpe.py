"""Byte-level BPE tokeniser for Boop-1.7.

Why this design (see models/boop-1.7/architecture.md for the measurements):

* Every string round-trips exactly: text is NFC-normalised, typographic quotes and dashes become
  ASCII (as in every earlier Boop), and the result is encoded as UTF-8 bytes. Names with accents
  (Zoë, Siân, José) and emoji are never replaced by '?', unlike the 96-character vocabulary.
* A word is always split the same way wherever it appears after a space, so a name typed by the
  user and the same name in Boop's reply are the same token sequence. The pre-tokeniser keeps
  one leading space with each word, so "Evren" in "My name is Evren." and "Hi Evren!" match.
* Digits are always single tokens, so 47 is "4" "7" wherever it appears and arithmetic and
  number copying work on digits.
* Newline is always its own token, so stopping at the end of a reply is one id.

The pre-tokeniser pattern and the merge procedure are mirrored exactly in
web/src/engine/bpe.ts; tests/test_boop_1_7.py checks both against shared fixtures.
"""

import json
import re
import unicodedata
from collections import Counter, defaultdict

# Letters: ASCII letters and every non-ASCII code point (so accented letters and emoji join words).
_L = "A-Za-z\u0080-\U0010ffff"
PATTERN = (
    r"\n"
    r"|'(?:s|t|re|ve|m|ll|d|S|T|RE|VE|M|LL|D)(?![A-Za-z])"
    rf"| ?[{_L}]+"
    r"|[0-9]"
    rf"| ?[^\s0-9{_L}]+"
    r"|[^\S\n]+(?!\S)"
    r"|[^\S\n]+"
)
_PIECES = re.compile(PATTERN)
_REPLACE = {
    "‘": "'",
    "’": "'",
    "“": '"',
    "”": '"',
    "–": "-",
    "—": "-",
    "…": "...",
    " ": " ",
    "\r\n": "\n",
    "\r": "\n",
}


def normalise(text):
    text = unicodedata.normalize("NFC", text)
    for a, b in _REPLACE.items():
        text = text.replace(a, b)
    return text


def pieces(text):
    return _PIECES.findall(normalise(text))


class BPETokeniser:
    """ids 0..255 are bytes; id 256+i is the result of merges[i]."""

    def __init__(self, merges):
        self.merges = [tuple(m) for m in merges]
        self.ranks = {m: i for i, m in enumerate(self.merges)}
        self.vocab = [bytes([i]) for i in range(256)]
        for a, b in self.merges:
            self.vocab.append(self.vocab[a] + self.vocab[b])
        self.stoi = {"\n": 10}  # what earlier generations' code reads for the stop token
        # Text of each token, for code that counts generated characters (a token that is part of a
        # multi-byte character counts as one).
        self.chars = [b.decode("utf-8", errors="replace") for b in self.vocab]
        self._cache = {}

    @property
    def vocab_size(self):
        return len(self.vocab)

    def _encode_piece(self, piece):
        ids = self._cache.get(piece)
        if ids is not None:
            return ids
        ids = list(piece.encode("utf-8"))
        while len(ids) > 1:
            best, at = None, -1
            for i in range(len(ids) - 1):
                r = self.ranks.get((ids[i], ids[i + 1]))
                if r is not None and (best is None or r < best):
                    best, at = r, i
            if best is None:
                break
            # merge every occurrence of the best pair, left to right
            a, b = self.merges[best]
            out, i = [], 0
            while i < len(ids):
                if i < len(ids) - 1 and ids[i] == a and ids[i + 1] == b:
                    out.append(256 + best)
                    i += 2
                else:
                    out.append(ids[i])
                    i += 1
            ids = out
        if len(self._cache) < 200_000:
            self._cache[piece] = ids
        return ids

    def encode(self, text):
        out = []
        for p in pieces(text):
            out.extend(self._encode_piece(p))
        return out

    def decode_bytes(self, ids):
        return b"".join(self.vocab[int(i)] for i in ids)

    def decode(self, ids):
        return self.decode_bytes(ids).decode("utf-8", errors="replace")

    def token_str(self, i):
        return self.vocab[i].decode("utf-8", errors="backslashreplace")

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "type": "byte-bpe",
                    "version": 1,
                    "pattern": PATTERN,
                    "normalisation": "NFC+ascii-punct",
                    "vocab_size": self.vocab_size,
                    "merges": [list(m) for m in self.merges],
                },
                f,
            )
            f.write("\n")

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if data.get("type") != "byte-bpe" or data.get("pattern") != PATTERN:
            raise ValueError(
                f"{path} is not a Boop byte-BPE tokeniser with this pre-tokeniser pattern"
            )
        return cls(data["merges"])


def train_bpe(piece_counts, vocab_size, min_count=2, forbid=None):
    """Learn merges from a Counter of pre-tokenised pieces.

    Deterministic: ties between equally frequent pairs go to the smallest (a, b) id pair.
    `forbid(a_bytes, b_bytes)` may veto a merge (used to keep digits single).
    """
    words = [list(p.encode("utf-8")) for p in piece_counts]
    freqs = [piece_counts[p] for p in piece_counts]
    vocab = [bytes([i]) for i in range(256)]
    pair_counts = Counter()
    where = defaultdict(set)
    for wi, w in enumerate(words):
        f = freqs[wi]
        for i in range(len(w) - 1):
            pair_counts[(w[i], w[i + 1])] += f
            where[(w[i], w[i + 1])].add(wi)
    merges = []
    banned = set()
    while len(vocab) < vocab_size:
        best, best_n = None, 0
        for pair, n in pair_counts.items():
            if n > best_n or (n == best_n and best is not None and pair < best):
                if pair in banned:
                    continue
                if forbid and forbid(vocab[pair[0]], vocab[pair[1]]):
                    banned.add(pair)
                    continue
                best, best_n = pair, n
        if best is None or best_n < min_count:
            break
        new_id = len(vocab)
        vocab.append(vocab[best[0]] + vocab[best[1]])
        merges.append(best)
        a, b = best
        for wi in list(where[best]):
            w, f = words[wi], freqs[wi]
            for i in range(len(w) - 1):
                pair_counts[(w[i], w[i + 1])] -= f
            out, i = [], 0
            while i < len(w):
                if i < len(w) - 1 and w[i] == a and w[i + 1] == b:
                    out.append(new_id)
                    i += 2
                else:
                    out.append(w[i])
                    i += 1
            words[wi] = out
            for i in range(len(out) - 1):
                pair_counts[(out[i], out[i + 1])] += f
                where[(out[i], out[i + 1])].add(wi)
        del pair_counts[best]
        where.pop(best, None)
    return BPETokeniser(merges)
