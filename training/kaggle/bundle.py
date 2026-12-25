"""Deterministic code bundles for Kaggle: a gzip'd tar of repository files with a fixed mtime, owner and
order, so the same files always give the same SHA-256 (the code fingerprint recorded in reports and
checkpoints). Kaggle sessions run with the internet off, so code travels inside the kernel or notebook.
"""

import base64
import gzip
import hashlib
import io
import subprocess
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OWNER = "evrenphoenix"

# Everything a training, evaluation or data session may import. Tests, web and docs stay out.
TRAINING_TREES = ["src/boop", "training/__init__.py", "training/common", "training/gpu", "training/tpu", "configs",
                  "evaluations/boop-2", "evaluations/boop-1.7/handwritten.py"]
DATA_TREES = ["src/boop/__init__.py", "src/boop/bpe2.py", "datasets/boop-2", "evaluations/boop-2/probe_ngrams.json"]


def files_of(trees):
    out = set()
    for t in trees:
        p = ROOT / t
        if p.is_file():
            out.add(t)
            continue
        for f in p.rglob("*"):
            if f.is_file() and "__pycache__" not in f.parts and f.suffix not in (".pyc",) and not f.name.startswith(".") \
                    and "results" not in f.relative_to(p).parts:  # past evaluation outputs are not code
                rel = str(f.relative_to(ROOT))
                if rel.endswith((".py", ".json", ".md", ".txt")):
                    out.add(rel)
    tracked = set(subprocess.run(["git", "ls-files", *sorted(out)], cwd=ROOT, capture_output=True, text=True).stdout.split())
    untracked = sorted(out - tracked)
    if untracked:
        raise SystemExit(f"refusing to bundle files git does not track: {untracked[:5]}")
    return sorted(out)


def build(files):
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as t:
        for f in sorted(files):
            data = (ROOT / f).read_bytes()
            info = tarfile.TarInfo(f)
            info.size, info.mtime, info.mode, info.uid, info.gid = len(data), 0, 0o644, 0, 0
            t.addfile(info, io.BytesIO(data))
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as g:
        g.write(raw.getvalue())
    blob = buf.getvalue()
    return blob, hashlib.sha256(blob).hexdigest()


def git_describe():
    r = subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], cwd=ROOT, capture_output=True, text=True)
    dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return r.stdout.strip() + ("-dirty" if dirty else "")


def b64(blob):
    return base64.b64encode(blob).decode()
