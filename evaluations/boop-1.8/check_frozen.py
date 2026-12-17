"""Check that Boop-1.8's test probes are exactly the ones frozen before training (FROZEN.json).

Written by Claude Code (MIT). Exits with status 1 if any checksum differs.

    python evaluations/boop-1.8/check_frozen.py
"""

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    frozen = json.loads((ROOT / "evaluations/boop-1.8/FROZEN.json").read_text())
    spec = importlib.util.spec_from_file_location("hw18", ROOT / "evaluations/boop-1.8/handwritten.py")
    hw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hw)
    canon = lambda rows: hashlib.sha256(json.dumps(rows, ensure_ascii=False, sort_keys=True).encode()).hexdigest()  # noqa: E731
    ok = True
    for key, rows in (("handwritten_test", hw.TEST), ("handwritten_dev", hw.DEV)):
        good = canon(rows) == frozen[key]["sha256_canonical_json"]
        ok &= good
        print(f"{key}: {len(rows)} probes, {'matches' if good else 'DIFFERS FROM'} the frozen copy")
    for key in ("generated_test", "generated_dev"):
        f = ROOT / frozen[key]["file"]
        good = hashlib.sha256(f.read_bytes()).hexdigest() == frozen[key]["sha256"]
        ok &= good
        print(f"{key}: {f.name} {'matches' if good else 'DIFFERS FROM'} the frozen copy")
    print("frozen at", frozen["frozen_at_utc"])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
