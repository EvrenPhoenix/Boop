"""Public-domain children's books for Boop-1.7's language-foundation stage.

Every book is from Project Gutenberg and every author (and translator) died before 1956, so the
texts are in the public domain in the UK as well as the US. The Project Gutenberg header, licence
and footer are removed (as Project Gutenberg asks when the text is redistributed without its
trademark), along with tables of contents, chapter headings and illustration markers. Wrapped lines
are joined into paragraphs and typographic punctuation is normalised exactly as the tokeniser does.

Books were chosen for clear, well-edited prose and range of vocabulary. Some were left out on
purpose: The Story of Doctor Dolittle, The Water-Babies, Kim and The Thirty-Nine Steps contain
racist or antisemitic passages, Kidnapped and Wuthering Heights are written largely in dialect, and
some candidates were too dark or too adult in tone (Poe, Conrad). The remaining books are old and carry their era's attitudes;
see the dataset README.

    python datasets/boop-1.7/v6/books.py --raw DIR --out books.txt
downloads any missing raw files into DIR, checks their SHA-256 against RAW_SHA256 (filled in
when the corpus was first built), and writes one paragraph per line.
"""

import argparse
import hashlib
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))
from boop.bpe import normalise  # noqa: E402

BOOKS = [
    # (Gutenberg id, author, author's death year, title)
    (11, "Lewis Carroll", 1898, "Alice's Adventures in Wonderland"),
    (12, "Lewis Carroll", 1898, "Through the Looking-Glass"),
    (289, "Kenneth Grahame", 1932, "The Wind in the Willows"),
    (14838, "Beatrix Potter", 1943, "The Tale of Peter Rabbit"),
    (14868, "Beatrix Potter", 1943, "The Tailor of Gloucester"),
    (15077, "Beatrix Potter", 1943, "The Tale of Mr. Jeremy Fisher"),
    (14837, "Beatrix Potter", 1943, "The Tale of Tom Kitten"),
    (14872, "Beatrix Potter", 1943, "The Tale of Squirrel Nutkin"),
    (14797, "Beatrix Potter", 1943, "The Tale of Timmy Tiptoes"),
    (1874, "E. Nesbit", 1924, "The Railway Children"),
    (778, "E. Nesbit", 1924, "Five Children and It"),
    (836, "E. Nesbit", 1924, "The Phoenix and the Carpet"),
    (770, "E. Nesbit", 1924, "The Story of the Treasure Seekers"),
    (3536, "E. Nesbit", 1924, "The Enchanted Castle"),
    (794, "E. Nesbit", 1924, "The Wouldbegoods"),
    (2781, "Rudyard Kipling", 1936, "Just So Stories"),
    (236, "Rudyard Kipling", 1936, "The Jungle Book"),
    (557, "Rudyard Kipling", 1936, "Puck of Pook's Hill"),
    (113, "Frances Hodgson Burnett", 1924, "The Secret Garden"),
    (146, "Frances Hodgson Burnett", 1924, "A Little Princess"),
    (479, "Frances Hodgson Burnett", 1924, "Little Lord Fauntleroy"),
    (45, "L. M. Montgomery", 1942, "Anne of Green Gables"),
    (47, "L. M. Montgomery", 1942, "Anne of Avonlea"),
    (51, "L. M. Montgomery", 1942, "Anne of the Island"),
    (271, "Anna Sewell", 1878, "Black Beauty"),
    (55, "L. Frank Baum", 1919, "The Wonderful Wizard of Oz"),
    (54, "L. Frank Baum", 1919, "The Marvelous Land of Oz"),
    (21, "Aesop, tr. George Fyler Townsend", 1900, "Aesop's Fables"),
    (514, "Louisa May Alcott", 1888, "Little Women"),
    (2788, "Louisa May Alcott", 1888, "Little Men"),
    (34339, "George MacDonald", 1905, "The Princess and the Goblin"),
    (709, "George MacDonald", 1905, "The Princess and Curdie"),
    (225, "George MacDonald", 1905, "At the Back of the North Wind"),
    (1597, "Hans Christian Andersen, tr. H. P. Paull", 1888, "Andersen's Fairy Tales"),
    (2591, "Brothers Grimm, tr. Margaret Hunt", 1912, "Grimms' Fairy Tales"),
    (503, "Andrew Lang (ed.)", 1912, "The Blue Fairy Book"),
    (540, "Andrew Lang (ed.)", 1912, "The Red Fairy Book"),
    (25609, "Robert Louis Stevenson", 1894, "A Child's Garden of Verses"),
    (120, "Robert Louis Stevenson", 1894, "Treasure Island"),
    (43, "Robert Louis Stevenson", 1894, "The Strange Case of Dr Jekyll and Mr Hyde"),
    (1342, "Jane Austen", 1817, "Pride and Prejudice"),
    (158, "Jane Austen", 1817, "Emma"),
    (105, "Jane Austen", 1817, "Persuasion"),
    (161, "Jane Austen", 1817, "Sense and Sensibility"),
    (121, "Jane Austen", 1817, "Northanger Abbey"),
    (1661, "Arthur Conan Doyle", 1930, "The Adventures of Sherlock Holmes"),
    (834, "Arthur Conan Doyle", 1930, "The Memoirs of Sherlock Holmes"),
    (108, "Arthur Conan Doyle", 1930, "The Return of Sherlock Holmes"),
    (2852, "Arthur Conan Doyle", 1930, "The Hound of the Baskervilles"),
    (2097, "Arthur Conan Doyle", 1930, "The Sign of the Four"),
    (308, "Jerome K. Jerome", 1927, "Three Men in a Boat"),
    (46, "Charles Dickens", 1870, "A Christmas Carol"),
    (1400, "Charles Dickens", 1870, "Great Expectations"),
    (35, "H. G. Wells", 1946, "The Time Machine"),
    (36, "H. G. Wells", 1946, "The War of the Worlds"),
    (5230, "H. G. Wells", 1946, "The Invisible Man"),
    (215, "Jack London", 1916, "The Call of the Wild"),
    (910, "Jack London", 1916, "White Fang"),
    (1937, "Rudyard Kipling", 1936, "The Second Jungle Book"),
    (13, "Lewis Carroll", 1898, "The Hunting of the Snark"),
    (1450, "Eleanor H. Porter", 1920, "Pollyanna"),
    (498, "Kate Douglas Wiggin", 1923, "Rebecca of Sunnybrook Farm"),
    (2726, "Louisa May Alcott", 1888, "Eight Cousins"),
    (95, "Anthony Hope", 1933, "The Prisoner of Zenda"),
    (204, "G. K. Chesterton", 1936, "The Innocence of Father Brown"),
    (902, "Oscar Wilde", 1900, "The Happy Prince and Other Tales"),
    (844, "Oscar Wilde", 1900, "The Importance of Being Earnest"),
    (641, "Andrew Lang (ed.)", 1912, "The Violet Fairy Book"),
    (486, "L. Frank Baum", 1919, "Ozma of Oz"),
    (420, "L. Frank Baum", 1919, "Dorothy and the Wizard in Oz"),
    (1260, "Charlotte Bronte", 1855, "Jane Eyre"),
    (23661, "E. Nesbit", 1924, "The Book of Dragons"),
]

HERE = Path(__file__).resolve().parent
RAW_SHA256_FILE = HERE / "books-raw-sha256.json"

_START = re.compile(r"\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*", re.I)
_END = re.compile(r"\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG EBOOK", re.I)
_HEADING = re.compile(r"^(chapter|book|part|stave|contents|illustrations|list of|preface|the end|finis|footnotes?)\b|^[IVXLC]+\.?$", re.I)


def clean(raw):
    text = raw.replace("\r\n", "\n")
    m = _START.search(text)
    if m:
        text = text[m.end():]
    m = _END.search(text)
    if m:
        text = text[: m.start()]
    text = re.sub(r"\[(Illustration|Footnote|Sidenote)[^\]]*\]", " ", text, flags=re.S)
    text = text.replace("_", "")
    paragraphs = []
    for block in re.split(r"\n\s*\n", text):
        lines = [ln.strip() for ln in block.strip().split("\n") if ln.strip()]
        if not lines:
            continue
        para = " ".join(lines)
        para = normalise(para)
        para = re.sub(r"\s+", " ", para).strip()
        letters = sum(c.isalpha() for c in para)
        if len(para) < 25 or letters < 0.6 * len(para):
            continue
        if para.upper() == para:  # headings in capitals
            continue
        if _HEADING.match(para) and len(para) < 80:
            continue
        if "gutenberg" in para.lower() or "transcriber" in para.lower():
            continue
        paragraphs.append(para)
    return paragraphs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True, help="folder for raw Gutenberg downloads")
    ap.add_argument("--out", required=True)
    ap.add_argument("--record", action="store_true", help="record raw SHA-256 values instead of checking them")
    a = ap.parse_args()
    raw_dir = Path(a.raw)
    raw_dir.mkdir(parents=True, exist_ok=True)
    known = json.loads(RAW_SHA256_FILE.read_text()) if RAW_SHA256_FILE.exists() else {}
    seen, total, out = {}, 0, []
    for gid, author, died, title in BOOKS:
        assert died < 1956, (gid, author)
        p = raw_dir / f"pg{gid}.txt"
        if not p.exists():
            urllib.request.urlretrieve(f"https://www.gutenberg.org/cache/epub/{gid}/pg{gid}.txt", p)
        data = p.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if a.record:
            seen[str(gid)] = digest
        elif known.get(str(gid)) != digest:
            raise SystemExit(f"pg{gid}.txt does not match its recorded SHA-256; Project Gutenberg may have revised it")
        paras = clean(data.decode("utf-8-sig"))
        total += sum(len(x) for x in paras)
        out.extend(paras)
        print(f"{gid:>6} {title[:40]:<40} {len(paras):>6} paragraphs")
    Path(a.out).write_text("\n".join(out) + "\n", encoding="utf-8")
    if a.record:
        RAW_SHA256_FILE.write_text(json.dumps(seen, indent=1) + "\n")
    print(f"{len(out):,} paragraphs, {total:,} characters")


if __name__ == "__main__":
    main()
