"""Train Boop-1.7's byte-level BPE tokeniser (3,072 entries) deterministically.

Training text: the cleaned public-domain book corpus (books.py) and Boop-1.6's dataset v5
training text (MIT, from this repository). Nothing from dataset v6 is used, so no dev or test
name, number or phrasing can influence which merges exist.

Vocabulary size was chosen by measurement (models/boop-1.7/architecture.md): moving from 2,048 to
3,072 entries shortens text by 4-7%, while 4,096 adds only 2-4% more for a larger embedding and
about 6% slower training.

    python datasets/boop-1.7/v6/build_tokeniser.py --books books.txt --out tokenizer.json
"""

import argparse
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from boop.bpe import pieces, train_bpe  # noqa: E402

VOCAB_SIZE = 3072


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--books", required=True)
    ap.add_argument("--v5", default=str(ROOT / "datasets/boop-1.6/v5/train.txt"),
                    help="Boop-1.6 dataset v5 training text (rebuild with datasets/boop-1.6/v5/build_dataset.py)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    counts = Counter()
    for path in (a.books, a.v5):
        with open(path, encoding="utf-8") as f:
            for line in f:
                counts.update(pieces(line))
    tok = train_bpe(counts, VOCAB_SIZE)
    tok.save(a.out)
    print(f"{tok.vocab_size} entries; {len(counts):,} distinct pieces in the training text")


if __name__ == "__main__":
    main()
