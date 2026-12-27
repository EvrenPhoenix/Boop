#!/usr/bin/env python3
"""Add a model's browser files to a release folder and check every file against its checksums.

    python3 scripts/release_assets.py <model id> <release folder>

The release folder already holds the large files from the assets branch. Browser format versions 1 to 3 are one
weights file and a manifest; version 4 (Boop 2) is a manifest, a browser tokeniser and several shards.
"""

import hashlib
import json
import shutil
import sys
from pathlib import Path


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(model, release, root="."):
    root, release = Path(root), Path(release)
    folder = root / "models" / model
    cfg = json.loads((folder / "config.json").read_text())
    manifest = folder / cfg.get("browser", {}).get("manifest", f"browser/{model}.manifest.json")
    man = json.loads(manifest.read_text())
    bad = [a["file"] for a in cfg["assets"] if sha(release / a["file"]) != a["sha256"]]
    shutil.copy(manifest, release / manifest.name)
    if man.get("format_version") == 4:
        for f in [man["tokenizer"], *man["shards"]]:
            shutil.copy(manifest.parent / f["file"], release / f["file"])
            if sha(release / f["file"]) != f["sha256"] or (release / f["file"]).stat().st_size != f["bytes"]:
                bad.append(f["file"])
        source = man["source_weights_sha256"]
    else:
        weights = man["weights"]["file"]
        shutil.copy(manifest.parent / weights, release / weights)
        if sha(release / weights) != man["weights"]["sha256"]:
            bad.append("browser weights")
        source = man["source"]["sha256"]
    if source != cfg["weights"]["sha256"]:
        bad.append("browser export source")
    if bad:
        sys.exit(f"checksum mismatch: {bad}")
    print("all assets match config.json and the browser manifest")


if __name__ == "__main__":
    main(*sys.argv[1:3])
