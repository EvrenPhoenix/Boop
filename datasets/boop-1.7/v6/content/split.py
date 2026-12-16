"""Deterministic train/dev/test assignment by content hash.

An item's split depends only on its own text and a namespace, never on list order or on Python's
hash seed, so adding material elsewhere cannot move an item between splits. About 80% of items
go to train, 10% to dev (used for checkpoint selection and design decisions) and 10% to test
(never read while building training data, used once for the final evaluation).
"""

import hashlib

TRAIN, DEV, TEST = "train", "dev", "test"


def split_of(namespace, key, dev=10, test=10):
    h = int(hashlib.sha256(f"{namespace}\x00{key}".encode("utf-8")).hexdigest()[:8], 16) % 100
    if h < test:
        return TEST
    if h < test + dev:
        return DEV
    return TRAIN


def partition(namespace, items, key=lambda x: x, dev=10, test=10):
    out = {TRAIN: [], DEV: [], TEST: []}
    for it in items:
        out[split_of(namespace, key(it), dev, test)].append(it)
    return out
