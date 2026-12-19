"""Strict probe scoring and the paired bootstrap for Boop 2 (rules in RULES.md)."""

import random
import re
from collections import defaultdict

_WORDY = re.compile(r"^[\w' -]+$")


def _has(low, s):
    s = s.lower()
    if _WORDY.match(s):
        return re.search(r"(?<!\w)" + re.escape(s) + r"(?!\w)", low) is not None
    return s in low


def passes(reply, probe):
    why = []
    low = reply.lower()
    if not reply.strip():
        why.append("empty reply")
    if re.search(r"([A-Za-z])\1{5,}", reply):
        why.append("letter run")
    for s in probe.get("all", []):
        if not _has(low, s):
            why.append(f"missing '{s}'")
    if probe.get("any") and not any(_has(low, s) for s in probe["any"]):
        why.append("none of the expected words")
    for s in probe.get("none", []):
        if _has(low, s):
            why.append(f"contains '{s}'")
    for r in probe.get("re", []):
        if not re.search(r, reply, re.I):
            why.append(f"no match for /{r}/")
    for r in probe.get("nre", []):
        if re.search(r, reply, re.I):
            why.append(f"matches forbidden /{r}/")
    if len(reply.split()) < probe.get("min_words", 0):
        why.append("too short")
    if probe.get("max_words") and len(reply.split()) > probe["max_words"]:
        why.append("too long")
    return not why, why


def family(cat):
    return cat.split("-")[0] if cat.startswith(("name", "copy", "feeling", "user", "spell")) else cat


def macro(rows, key="sampled"):
    """rows: list of {category, sampled: [bool], greedy: bool}. Mean over categories of mean per probe."""
    by = defaultdict(list)
    for r in rows:
        v = sum(r["sampled"]) / len(r["sampled"]) if key == "sampled" else float(r["greedy"])
        by[r["category"]].append(v)
    return sum(sum(v) / len(v) for v in by.values()) / len(by), {k: sum(v) / len(v) for k, v in by.items()}


def paired_bootstrap(rows_a, rows_b, key="sampled", n=10000, seed=2026):
    """95% interval of macro(b) - macro(a), resampling probes within each category (paired)."""
    assert [r["id"] for r in rows_a] == [r["id"] for r in rows_b]
    by = defaultdict(list)
    for i, r in enumerate(rows_a):
        by[r["category"]].append(i)
    rng = random.Random(seed)
    diffs = []
    for _ in range(n):
        idx = [rng.choice(v) for v in by.values() for _ in v]
        a = macro([rows_a[i] for i in idx], key)[0]
        b = macro([rows_b[i] for i in idx], key)[0]
        diffs.append(b - a)
    diffs.sort()
    return diffs[int(0.025 * n)], diffs[int(0.975 * n) - 1]


def repeated_sentence_rate(replies):
    """Share of replies that repeat, word for word, a sentence of another reply (5+ words)."""
    sents = defaultdict(set)
    for i, r in enumerate(replies):
        for s in re.split(r"(?<=[.!?])\s+", r.strip()):
            if len(s.split()) >= 5:
                sents[s.lower()].add(i)
    rep = set()
    for ids in sents.values():
        if len(ids) > 1:
            rep |= ids
    return len(rep) / max(1, len(replies))


def self_repetition_rate(replies, n=4):
    """Share of replies in which some word n-gram occurs twice or more (looping within one reply)."""
    bad = 0
    for r in replies:
        w = re.findall(r"[a-z0-9']+", r.lower())
        grams = [tuple(w[i:i + n]) for i in range(len(w) - n + 1)]
        bad += len(grams) != len(set(grams))
    return bad / max(1, len(replies))
