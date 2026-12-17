"""Resumable training checkpoints for Boop: atomic, checksummed, verified on write, rotated, recovered.

A checkpoint holds everything needed to continue training exactly: weights, AdamW moments and step
count, phase and update cursor, token counters, RNG and any back-end extras (the GPU loss scale).
Tensors are stored on the CPU under parameter names, so a checkpoint from one back-end resumes on
another (GPU <-> TPU) when the recipe fingerprint matches. For weights alone, see weights.py.

A checkpoint is one torch file `ckpt-p<phase>-u<update>.pt` plus `<same>.json` holding its SHA-256,
size, progress and the fingerprints it is compatible with. Writing goes to a temporary name, is read
back and checked, and only then renamed; the JSON is written last, so a file without a valid JSON
beside it is never trusted. Only global rank 0 calls these functions.
"""

import hashlib
import json
import os
import time
from pathlib import Path

import torch


FINGERPRINT_KEYS = ("recipe_sha256", "tokenizer_sha256", "data_sha256", "model")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 22), b""):
            h.update(c)
    return h.hexdigest()


def name_for(phase_index, update):
    return f"ckpt-p{phase_index}-u{update:06d}"


def save(state, directory, phase_index, update, fingerprints, keep=2, kind="latest"):
    d = Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    stem = name_for(phase_index, update) if kind == "latest" else f"best-{kind}"
    final = d / f"{stem}.pt"
    tmp = d / f".{stem}.pt.tmp"
    t0 = time.time()
    torch.save(state, tmp)
    os.sync() if hasattr(os, "sync") else None
    digest = sha256_file(tmp)
    back = torch.load(tmp, map_location="cpu", weights_only=False)  # integrity: the file loads and matches
    assert back["progress"] == state["progress"], "read-back progress differs"
    for k in ("model", "optimizer"):
        assert set(back[k]) == set(state[k]), f"read-back {k} keys differ"
    del back
    os.replace(tmp, final)
    meta = {"file": final.name, "sha256": digest, "bytes": final.stat().st_size, "progress": state["progress"],
            "fingerprints": fingerprints, "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "seconds": round(time.time() - t0, 1), "kind": kind}
    mtmp = d / f".{stem}.json.tmp"
    mtmp.write_text(json.dumps(meta, indent=1))
    os.replace(mtmp, d / f"{stem}.json")
    if kind == "latest":
        rotate(d, keep)
    return meta


def rotate(d, keep):
    metas = sorted(d.glob("ckpt-p*-u*.json"))
    for m in metas[:-keep] if keep else []:
        for p in (m, m.with_suffix(".pt")):
            if p.exists():
                p.unlink()


def candidates(dirs):
    out = []
    for base in dirs:
        for m in Path(base).rglob("ckpt-p*-u*.json"):
            try:
                meta = json.loads(m.read_text())
            except ValueError:
                continue
            meta["_path"] = str(m.with_name(meta["file"]))
            out.append(meta)
    key = lambda m: (m["progress"]["phase_index"], m["progress"]["update"])  # noqa: E731
    return sorted(out, key=key, reverse=True)


def compatible(meta, fingerprints):
    want = {k: fingerprints[k] for k in FINGERPRINT_KEYS}
    have = {k: meta["fingerprints"].get(k) for k in want}
    return want == have


def load_best_available(dirs, fingerprints, log=print):
    """Most advanced trusted, compatible checkpoint; corrupt or incompatible ones are reported and skipped."""
    for meta in candidates(dirs):
        p = Path(meta["_path"])
        if not p.exists():
            log(f"checkpoint {p} missing; skipped")
            continue
        if not compatible(meta, fingerprints):
            log(f"checkpoint {p.name} has different fingerprints; skipped")
            continue
        if p.stat().st_size != meta["bytes"] or sha256_file(p) != meta["sha256"]:
            log(f"checkpoint {p.name} failed its checksum; skipped")
            continue
        try:
            state = torch.load(p, map_location="cpu", weights_only=False)
        except Exception as e:  # noqa: BLE001
            log(f"checkpoint {p.name} did not load ({type(e).__name__}); skipped")
            continue
        log(f"resuming from {p} at {meta['progress']}")
        return state, meta
    return None, None
