"""Deterministic data order and batches for Boop training (shared by every back-end).

The order of rows is a pure function of (plan, data seed, phase, update number), so the exact next
sample is known from the update counter alone: prefetching, the number of loader workers and the
number of ranks do not change it. A checkpoint therefore stores `phase` and `update` as the data
cursor, and resuming on a different world size reproduces the same global batches.

Global batch of update u in a phase: rows R(u) = order[u*G:(u+1)*G] (G = 128). Rank r of W takes
R(u)[r*G/W:(r+1)*G/W] and splits it into micro-batches.
"""

import json
from pathlib import Path

import numpy as np

SEQ = 1025


class Arrays:
    def __init__(self, data_dir, name):
        d = Path(data_dir)
        self.tokens = np.load(d / f"{name}.tokens.npy", mmap_mode="r")
        self.seg = np.load(d / f"{name}.seg.npy", mmap_mode="r")
        m = d / f"{name}.mask.npy"
        self.mask = np.load(m, mmap_mode="r") if m.exists() else None
        self.rows = self.tokens.shape[0]
        assert self.tokens.shape[1] == SEQ and self.seg.shape == self.tokens.shape


def permutation(n, seed):
    return np.random.default_rng(seed).permutation(n)


class PhaseOrder:
    """Global row order for one phase: list of (array name, row index) per update."""

    def __init__(self, phase, arrays, data_seed, rows_per_update):
        self.phase = phase
        self.G = rows_per_update
        self.main = phase["data"]
        n = arrays[self.main].rows
        epochs = phase.get("epochs", 1)
        rep = phase.get("replay")
        self.replay_rows = rep["rows_per_update"] if rep else 0
        self.main_rows = self.G - self.replay_rows
        order = np.concatenate([permutation(n, data_seed * 100 + e) for e in range(epochs)])
        if phase.get("max_rows"):  # a random subset (the permutation's first rows), so one session can finish a phase
            order = order[: phase["max_rows"]]
        self.updates = len(order) // self.main_rows  # incomplete final batch is dropped (logged)
        self.dropped_rows = len(order) - self.updates * self.main_rows
        self.order = order[: self.updates * self.main_rows]
        if rep:
            m = arrays[rep["data"]].rows
            need = self.updates * self.replay_rows
            self.replay_name = rep["data"]
            rng = np.random.default_rng(data_seed + rep.get("seed_offset", 0))
            if need <= m:
                self.replay = rng.choice(m, size=need, replace=False)  # as in earlier runs: no row twice
            else:
                # more draws than replay rows: whole reshuffled passes, so every row is used about equally often
                self.replay = np.concatenate([rng.permutation(m) for _ in range(-(-need // m))])[:need]
        else:
            self.replay = None

    def rows(self, u):
        out = [(self.main, int(i)) for i in self.order[u * self.main_rows:(u + 1) * self.main_rows]]
        if self.replay is not None:
            out += [(self.replay_name, int(i)) for i in self.replay[u * self.replay_rows:(u + 1) * self.replay_rows]]
        return out


def gather(arrays, refs):
    tok = np.stack([arrays[n].tokens[i] for n, i in refs]).astype(np.int64)
    seg = np.stack([arrays[n].seg[i] for n, i in refs]).astype(np.int64)
    msk = np.stack([arrays[n].mask[i] if arrays[n].mask is not None else np.ones(SEQ, np.uint8) for n, i in refs])
    return tok, seg, msk


def valid_targets(seg, msk):
    """valid[b, t] for predicting token t+1 from tokens <= t."""
    return (seg[:, 1:] == seg[:, :-1]) & (seg[:, 1:] != 0) & (msk[:, 1:] != 0)


def make_batch(tok, seg, msk, scale):
    from boop.model2 import positions_from_segments
    valid = valid_targets(seg, msk)
    ids = tok[:, :-1]
    s = seg[:, :-1]
    return {"ids": ids.astype(np.int32), "pos": positions_from_segments(s), "seg": s.astype(np.int32),
            "tgt": tok[:, 1:].astype(np.int64), "w": (valid * scale).astype(np.float32),
            "nvalid": valid.sum(dtype=np.int64), "ntok": int((s != 0).sum())}


def update_batches(arrays, order, u, rank, world, accum):
    """Micro-batches for this rank at update u, with the global normalisation folded into w."""
    refs = order.rows(u)
    tok, seg, msk = gather(arrays, refs)
    G = int(valid_targets(seg, msk).sum())
    scale = world / max(G, 1)
    per = len(refs) // world
    lo = rank * per
    b = per // accum
    out = []
    for a in range(accum):
        sl = slice(lo + a * b, lo + (a + 1) * b)
        out.append(make_batch(tok[sl], seg[sl], msk[sl], scale))
    return out, {"global_valid": G, "global_tokens": int((seg[:, :-1] != 0).sum()), "rows": [f"{n}:{i}" for n, i in refs[lo:lo + per]]}


def describe(arrays, order):
    return {"phase": order.phase["name"], "updates": order.updates, "dropped_rows": order.dropped_rows,
            "main_rows_per_update": order.main_rows, "replay_rows_per_update": order.replay_rows}


def load_manifest(data_dir):
    return json.loads((Path(data_dir) / "manifest.json").read_text())
