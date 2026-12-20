"""Paired comparison of two systems from saved dev2 reports (DEV and DEV2 separately), using score.paired_bootstrap.

    python evaluations/boop-2/compare.py A B [A2 B2 ...]

Each system is REPORT:FILE_SUFFIX:DECODING (a candidate in an eval2 --mode dev2 report) or REPORT:boop-1.7 (the
report's Boop-1.7 baseline). Systems are taken in pairs; for each pair the script prints B minus A with the 95%
interval on DEV and on DEV2. No model runs here: it only reads saved replies and scores.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import paired_bootstrap  # noqa: E402


def system(spec):
    path, rest = spec.split(":", 1)
    rep = json.loads(Path(path).read_text())
    if rest == "boop-1.7":
        return rep["baseline_boop17"]
    suffix, dec = rest.rsplit(":", 1)
    hits = [c for c in rep["candidates"] if c["file"].endswith(suffix) and c["decoding"]["name"] == dec]
    if len(hits) != 1:
        raise SystemExit(f"{spec}: {len(hits)} matches")
    return hits[0]


def main(argv):
    if len(argv) < 2 or len(argv) % 2:
        raise SystemExit(__doc__)
    for a_spec, b_spec in zip(argv[::2], argv[1::2]):
        a, b = system(a_spec), system(b_spec)
        out = []
        for key in ("rows_dev", "rows_dev2"):
            lo, hi = paired_bootstrap(a[key], b[key])
            d = b["dev" if key == "rows_dev" else "dev2"]["macro_sampled"] - a["dev" if key == "rows_dev" else "dev2"]["macro_sampled"]
            out.append(f"{key[5:].upper()} {d:+.3f} [{lo:+.3f}, {hi:+.3f}]")
        print(f"{b_spec}  minus  {a_spec}:  " + "  |  ".join(out))


if __name__ == "__main__":
    main(sys.argv[1:])
