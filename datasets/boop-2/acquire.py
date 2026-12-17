"""Boop 2 data acquisition: the only step that uses the network.

Downloads each pinned upstream file listed in sources.json (a fixed Hugging Face revision, never a
branch name), streams it to disk and checks its size and SHA-256 against the manifest. Nothing is
parsed or executed here: downloaded files are treated as untrusted data. The offline transform
(build.py) reads only the verified files.

    python datasets/boop-2/acquire.py --out /kaggle/working/raw

Restartable: files that already exist with the right checksum are kept.
"""

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url, dest, size, sha, tries=6):
    tmp = dest.with_suffix(dest.suffix + ".part")
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "boop-data-acquire/2"})
            with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
                h = hashlib.sha256()
                n = 0
                for chunk in iter(lambda: r.read(1 << 22), b""):
                    f.write(chunk)
                    h.update(chunk)
                    n += len(chunk)
            if n != size or h.hexdigest() != sha:
                raise IOError(f"size/hash mismatch ({n} bytes)")
            tmp.replace(dest)
            return attempt
        except (urllib.error.URLError, IOError, TimeoutError) as e:
            wait = min(300, 15 * 2 ** attempt)
            print(f"  retry {attempt + 1} after {type(e).__name__}: {str(e)[:120]}; waiting {wait}s", flush=True)
            time.sleep(wait)
    raise SystemExit(f"failed to fetch {url}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--manifest", default=str(HERE / "sources.json"))
    a = ap.parse_args()
    out = Path(a.out)
    manifest = json.loads(Path(a.manifest).read_text())
    report = {"manifest_sha256": sha256_of(a.manifest), "files": []}
    t0 = time.time()
    for ds, src in manifest["sources"].items():
        for f in src["files"]:
            dest = out / ds.replace("/", "__") / f["path"].replace("/", "__")
            dest.parent.mkdir(parents=True, exist_ok=True)
            url = f"https://huggingface.co/datasets/{ds}/resolve/{src['revision']}/{f['path']}"
            if dest.exists() and dest.stat().st_size == f["size"] and sha256_of(dest) == f["sha256"]:
                status, retries = "kept", 0
            else:
                retries = fetch(url, dest, f["size"], f["sha256"])
                status = "downloaded"
            report["files"].append({"source": ds, "path": f["path"], "bytes": f["size"], "sha256": f["sha256"],
                                    "status": status, "retries": retries})
            print(f"{status:10s} {ds}/{f['path']} {f['size'] / 1e6:.0f} MB [{time.time() - t0:.0f}s]", flush=True)
    report["seconds"] = round(time.time() - t0)
    (out / "acquire.json").write_text(json.dumps(report, indent=1))
    print("all files verified", flush=True)


if __name__ == "__main__":
    sys.exit(main())
