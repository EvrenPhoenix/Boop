"""
Download a model's release assets (checkpoints, archives) and verify their SHA-256 checksums.

    python scripts/download_assets.py                        # Boop-1's .pt files (the model defaults to boop-1)
    python scripts/download_assets.py boop-1.1               # Boop-1.1's .pt files
    python scripts/download_assets.py boop-1 --all           # every asset, including archives
    python scripts/download_assets.py boop-1 --only boop-1-checkpoint-step7499.pt

Files go to models/<id>/checkpoints/ (ignored by git). Each asset lists several
URLs in models/<id>/config.json: the GitHub Release first, then the repository's
assets/<id> archive branch. Files already present with the right checksum are skipped.
Uses only the Python standard library.
"""

import argparse
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url, dest):
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "boop-download-assets"})
    with urllib.request.urlopen(req, timeout=60) as r, open(tmp, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
    tmp.replace(dest)


def main():
    ap = argparse.ArgumentParser()
    # Defaults to boop-1, not the registry default: CI and older instructions rely on it.
    ap.add_argument("model", nargs="?", default="boop-1", help="model id (default: boop-1)")
    ap.add_argument("--all", action="store_true", help="download every asset, not just .pt files")
    ap.add_argument("--only", action="append", help="download only this file (repeatable)")
    args = ap.parse_args()

    cfg_path = ROOT / "models" / args.model / "config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    dest_dir = ROOT / "models" / args.model / "checkpoints"
    dest_dir.mkdir(parents=True, exist_ok=True)

    failures = 0
    for a in cfg["assets"]:
        name = a["file"]
        if args.only and name not in args.only:
            continue
        if not args.only and (
            a.get("in_repository") or (not args.all and not name.endswith(".pt"))
        ):
            continue  # files already in the repository are only fetched when named with --only
        dest = dest_dir / name
        if dest.exists() and sha256(dest) == a["sha256"]:
            print(f"ok       {name} (already present)")
            continue
        for url in a["urls"]:
            try:
                print(f"fetching {name} from {url}")
                fetch(url, dest)
            except Exception as e:  # try the next source
                print(f"  failed: {e}")
                continue
            if sha256(dest) == a["sha256"]:
                print(f"ok       {name} ({dest.stat().st_size:,} bytes, checksum verified)")
                break
            print("  checksum mismatch; trying next source")
            dest.unlink()
        else:
            print(f"FAILED   {name}")
            failures += 1
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
