"""A tiny phrase grammar for Boop-1.8's dataset v7. Written by Claude Code for Evren Phoenix's Boop project (MIT).

Boop-1.7 saw about a dozen wordings for each kind of question, so a new wording ("What name did I give
you?") could defeat it. Here each intent is written as a few patterns that expand to hundreds of
wordings:

    {a|b|c}   one of the alternatives (alternatives may be empty: {|please })
    [x]       optional: x or nothing

Patterns nest. expand() returns every wording, in a stable order, with doubled spaces and spaces
before punctuation tidied away. Wordings are then split into train, dev and test by hash, like every
other item, so development and test probes use wordings that training never saw.
"""

import re


def _parse(s, i=0, stop=""):
    """Parse s from i until a character in stop. Returns (node, index). A node is a list of parts;
    a part is a string, ("alt", [nodes]) or ("opt", node)."""
    parts = []
    buf = []
    while i < len(s) and s[i] not in stop:
        c = s[i]
        if c == "{":
            if buf:
                parts.append("".join(buf))
                buf = []
            alts = []
            i += 1
            while True:
                node, i = _parse(s, i, "|}")
                alts.append(node)
                if i >= len(s):
                    raise ValueError(f"unclosed {{ in {s!r}")
                if s[i] == "}":
                    i += 1
                    break
                i += 1
            parts.append(("alt", alts))
        elif c == "[":
            if buf:
                parts.append("".join(buf))
                buf = []
            node, i = _parse(s, i + 1, "]")
            if i >= len(s):
                raise ValueError(f"unclosed [ in {s!r}")
            i += 1
            parts.append(("opt", node))
        else:
            buf.append(c)
            i += 1
    if buf:
        parts.append("".join(buf))
    return parts, i


def _gen(node):
    out = [""]
    for part in node:
        if isinstance(part, str):
            opts = [part]
        elif part[0] == "alt":
            opts = [w for alt in part[1] for w in _gen(alt)]
        else:
            opts = [""] + _gen(part[1])
        out = [a + b for a in out for b in opts]
    return out


def tidy(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,.!?;:])", r"\1", s)
    s = re.sub(r",([,.!?])", r"\1", s)
    s = re.sub(r"^[,.;:]\s*", "", s)
    s = re.sub(r"([.!?] )([a-z])", lambda m: m.group(1) + m.group(2).upper(), s)
    return s


def cap(s):
    return s[:1].upper() + s[1:]


def expand(*patterns, capitalise=True, limit=None):
    """Every wording of the patterns, de-duplicated, in a stable order."""
    seen = {}
    for p in patterns:
        node, i = _parse(p)
        if i != len(p):
            raise ValueError(f"unbalanced pattern {p!r}")
        for w in _gen(node):
            w = tidy(w)
            if capitalise:
                w = cap(w)
            if w and w not in seen:
                seen[w] = None
    out = list(seen)
    return out[:limit] if limit else out


if __name__ == "__main__":
    ws = expand("{what's|what is} my name[ again]?", "do you {remember|know} {my name|who I am}?")
    print(len(ws), ws)
