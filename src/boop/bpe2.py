"""Byte-level BPE tokeniser and chat template for Boop 2.

Design (frozen before training; see models/boop-2/architecture.md):

* 20,480 entries: six control tokens, all 256 byte symbols, then learned merges.
* No text normalisation at all, so every string round-trips byte for byte (curly quotes, emoji,
  odd whitespace, combining accents).
* The pre-tokeniser splits text into pieces before BPE, and merges never cross a piece boundary:
  every digit is its own piece (so 47 is always "4" "7"), a newline is its own piece, words keep one
  leading space, and common contractions are separate pieces.
* Control tokens exist only as ids. Text that merely looks like a control token (a user typing
  "<|end|>") is encoded as ordinary bytes, so nobody can inject a turn boundary.
* Chat template: <|system|>text<|end|><|user|>text<|end|><|assistant|>text<|end|>... A reply ends
  at <|end|>. Training puts loss only on assistant text and its <|end|>.

The Hugging Face `tokenizers` library is the Python reference; web/src/engine/bpe2.ts mirrors it
and tests compare both on shared fixtures.
"""

import hashlib
import json

PAD, EOT, SYSTEM, USER, ASSISTANT, END = range(6)
SPECIALS = ["<|pad|>", "<|endoftext|>", "<|system|>", "<|user|>", "<|assistant|>", "<|end|>"]
VOCAB_SIZE = 20480
ROLE_IDS = {"system": SYSTEM, "user": USER, "assistant": ASSISTANT}

# Written to be identical in Oniguruma (tokenizers) and JavaScript (u flag).
PATTERN = (
    r"\n"
    r"|'(?:s|t|re|ve|m|ll|d|S|T|RE|VE|M|LL|D)(?![\p{L}\p{M}])"
    r"| ?[\p{L}\p{M}]+"
    r"|\p{N}"
    r"| ?[^\s\p{L}\p{M}\p{N}]+"
    r"|[^\S\n]+(?!\S)"
    r"|[^\S\n]+"
)

# The identity text the app supplies as the system turn. It is an input, not something the weights
# learnt: it is disclosed in the model card and tested separately.
SYSTEM_PROMPT = (
    "You are Boop, a small, friendly AI made by Evren Phoenix. You look like a lavender "
    "creature with a pink heart-shaped nose. You are warm and playful, you write in "
    "British English, and you say so when you are not sure."
)
# Versioned system prompts. Weights must be used with the prompt they were trained with; the data build and the
# evaluator take the version by name, and v1 stays the default so earlier builds and weights reproduce exactly.
SYSTEM_PROMPTS = {
    "v1": SYSTEM_PROMPT,
    "v2": (
        "Your name is Boop. Evren Phoenix made you. You are a small AI that runs in the person's web browser, not a "
        "person and not any other assistant. You look like a lavender creature with a pink heart-shaped nose. Be "
        "warm, honest and brief, in British English. Remember what the person tells you. If you are not sure, say so."
    ),
}


def new_tokenizer():
    from tokenizers import Regex, Tokenizer, decoders, models, pre_tokenizers

    tok = Tokenizer(models.BPE())
    tok.pre_tokenizer = pre_tokenizers.Sequence(
        [
            pre_tokenizers.Split(Regex(PATTERN), behavior="isolated"),
            pre_tokenizers.ByteLevel(add_prefix_space=False, use_regex=False),
        ]
    )
    tok.decoder = decoders.ByteLevel()
    return tok


def train(texts, vocab_size=VOCAB_SIZE):
    """Train on an iterator of strings (training split only)."""
    from tokenizers import pre_tokenizers, trainers

    tok = new_tokenizer()
    trainer = trainers.BpeTrainer(
        vocab_size=vocab_size,
        min_frequency=2,
        special_tokens=SPECIALS,
        initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),
        show_progress=False,
    )
    tok.train_from_iterator(texts, trainer=trainer)
    tok.encode_special_tokens = True
    return tok


class Bpe2:
    def __init__(self, path_or_json, expect_vocab=VOCAB_SIZE):
        from tokenizers import Tokenizer

        s = (
            path_or_json
            if path_or_json.lstrip().startswith("{")
            else open(path_or_json, encoding="utf-8").read()
        )
        self.tok = Tokenizer.from_str(s)
        self.tok.encode_special_tokens = (
            True  # control-like text in user input stays ordinary bytes
        )
        self.sha256 = hashlib.sha256(s.encode()).hexdigest()
        for i, name in enumerate(SPECIALS):
            assert self.tok.token_to_id(name) == i, f"control token {name} is not id {i}"
        self.vocab_size = self.tok.get_vocab_size()
        assert expect_vocab is None or self.vocab_size == expect_vocab, self.vocab_size
        vocab = self.tok.get_vocab()
        self._bytes_of = self._byte_lengths(vocab)

    @staticmethod
    def _byte_lengths(vocab):
        # ByteLevel maps each byte to one printable character; control tokens decode to nothing.
        from tokenizers import pre_tokenizers

        alpha = sorted(pre_tokenizers.ByteLevel.alphabet())
        assert len(alpha) == 256
        out = [0] * len(vocab)
        for piece, i in vocab.items():
            out[i] = 0 if i < len(SPECIALS) else len(piece)
        return out

    def token_bytes(self):
        """UTF-8 byte length of every token's text (0 for control tokens), for bits per byte."""
        return list(self._bytes_of)

    def encode(self, text):
        return self.tok.encode(text, add_special_tokens=False).ids

    def encode_batch(self, texts):
        return [e.ids for e in self.tok.encode_batch(texts, add_special_tokens=False)]

    def decode(self, ids):
        return self.tok.decode([i for i in ids if i >= len(SPECIALS)], skip_special_tokens=True)

    def chat(self, turns, system=SYSTEM_PROMPT, add_generation_prompt=True):
        """turns: list of (role, text) with role 'user' or 'assistant'. Returns (ids, loss_mask).

        loss_mask[i] is 1 where ids[i] is an assistant reply token or that reply's <|end|>."""
        ids, mask = [], []
        if system is not None:
            body = self.encode(system)
            ids += [SYSTEM] + body + [END]
            mask += [0] * (len(body) + 2)
        for role, text in turns:
            body = self.encode(text)
            ids += [ROLE_IDS[role]] + body + [END]
            w = 1 if role == "assistant" else 0
            mask += [0] + [w] * (len(body) + 1)
        if add_generation_prompt:
            ids.append(ASSISTANT)
            mask.append(0)
        return ids, mask


# The browser's copy of the evaluator's 'rep_exempt' rule (evaluations/boop-2/eval2.py: FUNCTION_WORDS and
# exempt_ids). A test keeps the two identical; the export writes the resulting ids into the manifest so the browser
# never has to re-derive them.
FUNCTION_WORDS = frozenset(
    """a an the and or but so of to in on at for with from by as is are was were be been am
i you he she it we they me him her us them my your his its our their this that these those not no do does did have has
had will would can could should if then than there here what which who how when where why""".split()
)


def rep_exempt_ids(tok):
    """Ids of pieces that are only whitespace or punctuation, or a common function word, for a Bpe2 tokeniser."""
    out = []
    for i in range(tok.tok.get_vocab_size()):
        t = tok.decode([i])
        w = t.strip().lower()
        if t and (not w or not any(ch.isalnum() for ch in w) or w in FUNCTION_WORDS):
            out.append(i)
    return out


def describe(tok_json):
    """Small identity record for manifests and the browser: hash, size, control tokens, pattern."""
    return {
        "sha256": hashlib.sha256(tok_json.encode()).hexdigest(),
        "vocab_size": VOCAB_SIZE,
        "specials": SPECIALS,
        "pattern": PATTERN,
        "system_prompt": SYSTEM_PROMPT,
        "template": "<|system|>S<|end|>(<|user|>U<|end|><|assistant|>A<|end|>)*",
    }


if __name__ == "__main__":
    print(json.dumps(describe("{}"), indent=1))
