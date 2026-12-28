"""Licence admission and text-quality filters for Boop 2 (pure functions, unit-tested).

Every rejection returns a short reason code so the manifest can count them.
"""

from pathlib import Path
import hashlib
import re
import unicodedata

# ---- licences -------------------------------------------------------------------------------------
_BY = "Creative Commons - Attribution - "


def licence_class(lic):
    """Map an upstream per-document licence string to an admitted class, or None to reject."""
    s = (lic or "").strip()
    if not s:
        return None
    low = s.lower()
    if any(x in low for x in ("share-alike", "sharealike", "share alike", "noncommercial", "non-commercial",
                              "noderiv", "no derivatives", "-nc", "-nd", "-sa")):
        return None
    if s == "Public Domain" or low.startswith("public domain"):
        return "public-domain"
    if low.startswith("creative commons zero") or "cc0" in low or "publicdomain/zero" in low:
        return "cc0"
    if s.startswith(_BY):
        return "cc-by"
    if "open parliament licence" in low:
        return "open-parliament-licence"
    if "open government licence" in low:
        return "open-government-licence"
    return None


# ---- secrets and private identifiers ------------------------------------------------------------
SECRET = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|\bAKIA[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{36}\b|\bsk-[A-Za-z0-9]{32,}\b"
    r"|\bxox[baprs]-[A-Za-z0-9-]{10,}\b|\bAIza[0-9A-Za-z_-]{35}\b|[?&](?:sig|signature|token|access_token|X-Amz-Signature)=[A-Za-z0-9%_.-]{16,}")
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE = re.compile(r"(?:\+\d{1,3}[\s.-]?)?\(?\d{3,5}\)?[\s.-]\d{3,4}[\s.-]\d{3,4}\b")
NATIONAL_ID = re.compile(r"\b\d{3}-\d{2}-\d{4}\b|\b[A-CEGHJ-PR-TW-Z]{2}\s?\d{2}\s?\d{2}\s?\d{2}\s?[A-D]\b")
CARD = re.compile(r"\b(?:\d[ -]?){15,16}\b")

# ---- assistant identity that contradicts Boop ----------------------------------------------------
OTHER_IDENTITY = re.compile(
    r"open[\s-]?assistant|\blaion\b|chat\s?gpt|\bopenai\b|\bgpt-?[2345]\b|\bbard\b|\bclaude\b|\bgemini\b|\bllama\b"
    r"|(?:language|ai) model (?:developed|created|trained|made|built) by|as an ai language model"
    r"|i(?:'m| am) an? (?:ai|artificial intelligence|large language model|language model)\b"
    r"|\bmy name is (?!boop)\w+", re.I)

# Owner-written Boop material may say plainly that Boop is an AI; other assistants' names and the stock
# "as an AI language model" disclaimer stay excluded.
OTHER_IDENTITY_OWNER = re.compile(
    r"open[\s-]?assistant|\blaion\b|chat\s?gpt|\bopenai\b|\bgpt-?[2345]\b|\bbard\b|\bclaude\b|\bgemini\b|\bllama\b"
    r"|(?:language|ai) model (?:developed|created|trained|made|built) by|as an ai language model"
    r"|\bmy name is (?!boop)\w+", re.I)

MOJIBAKE = re.compile(r"Ã[\x80-\xbf¡-ÿ]|â€|Â[\x80-\xbf ]|\ufffd")
STOP = re.compile(r"\b(?:the|and|of|to|a|in|is|that|it|was|for|you|with|on|as|he|she|be|at|this|have)\b", re.I)


def clean_text(text):
    """Line-ending normalisation and removal of NUL/control characters; keeps all punctuation."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = "".join(ch for ch in text if ch in "\n\t" or unicodedata.category(ch) != "Cc")
    text = re.sub(r"\n{4,}", "\n\n\n", text)
    return text.strip()


def redact(text):
    """Replace e-mail addresses and phone/ID/card-like numbers; returns (text, count)."""
    n = 0
    for pat, rep in ((EMAIL, "[email removed]"), (NATIONAL_ID, "[number removed]"), (CARD, "[number removed]")):
        text, k = pat.subn(rep, text)
        n += k
    return text, n


def prose_reject(text, min_chars=400):
    """Return a reason code if a prose document should be dropped, else None."""
    if len(text) < min_chars:
        return "too-short"
    if SECRET.search(text):
        return "secret"
    sample = text[:200_000]
    if len(MOJIBAKE.findall(sample)) > max(3, len(sample) / 2000):
        return "broken-encoding"
    letters = sum(ch.isalpha() for ch in sample)
    if letters < 0.55 * len(sample):
        return "low-letter-ratio"
    ascii_letters = sum("a" <= ch.lower() <= "z" for ch in sample)
    if ascii_letters < 0.85 * max(1, letters):
        return "not-english"
    words = max(1, len(sample.split()))
    if len(STOP.findall(sample)) / words < 0.12:
        return "not-english-or-ocr-noise"
    lines = [l for l in sample.split("\n") if l.strip()]
    if lines:
        top = max(lines.count(l) for l in set(lines[:2000]))
        if len(lines) > 20 and top > 0.3 * len(lines):
            return "repetitive"
    if len(EMAIL.findall(sample)) > 20:
        return "contact-list"
    return None


def message_reject(text, role, owner=False):
    if SECRET.search(text):
        return "secret"
    if EMAIL.search(text) or PHONE.search(text) or NATIONAL_ID.search(text):
        return "private-identifier"
    if role == "assistant" and (OTHER_IDENTITY_OWNER if owner else OTHER_IDENTITY).search(text):
        return "other-assistant-identity"
    if MOJIBAKE.search(text):
        return "broken-encoding"
    if len(text.strip()) < 2:
        return "empty"
    return None


def norm_key(text):
    """Key for exact-duplicate detection: case, whitespace and punctuation folded."""
    t = re.sub(r"[\W_]+", " ", text.lower()).strip()
    return hashlib.blake2b(t.encode(), digest_size=8).digest()


def work_key(source, meta, text):
    """Group key used for splitting: every copy or chunk of one work lands in the same split."""
    title = (meta.get("title") or "").lower()
    author = meta.get("author") or meta.get("authors") or ""
    if isinstance(author, list):
        author = ";".join(map(str, author))
    if title and source in ("project_gutenberg", "pre_1929_books", "library_of_congress", "doab", "pressbooks",
                            "libretexts"):
        # Books: the same title and author across sources and editions is the same work.
        t = re.sub(r"[\W_]+", " ", title).strip()[:120]
        a = re.sub(r"[\W_]+", " ", str(author).lower()).strip()[:60]
        return "book:" + t + "|" + a
    url = meta.get("book_url") or meta.get("url") or meta.get("item_url") or ""
    if source == "doab" and meta.get("book_id"):
        return "doab:" + str(meta["book_id"])
    if url:
        return source + ":" + url
    return source + ":" + hashlib.blake2b(text[:2000].encode(), digest_size=8).hexdigest()


def split_of(key, dev_per_mille=2, test_per_mille=2):
    """Deterministic split from a group key: about 0.2% dev, 0.2% test, the rest train."""
    h = int.from_bytes(hashlib.sha256(("boop2-split|" + key).encode()).digest()[:4], "big") % 1000
    if h < dev_per_mille:
        return "dev"
    if h < dev_per_mille + test_per_mille:
        return "test"
    return "train"


def shingles(text, n=10):
    """Hashes of n-word shingles of lower-cased word sequences, for evaluation-overlap checks."""
    w = re.findall(r"[a-z0-9']+", text.lower())
    return {hashlib.blake2b(" ".join(w[i:i + n]).encode(), digest_size=8).hexdigest() for i in range(len(w) - n + 1)}


# Claude's illustrative conversation in docs/boop-2/PERSONALITY.md is documentation only. The owner's rule forbids
# Claude-written training conversations, so owner material that copies it is rejected (exact utterances of four or more
# words, or any shared six-word run).
ILLUSTRATION_DOC = Path(__file__).resolve().parents[2] / "docs/boop-2/PERSONALITY.md"
_ILLUSTRATION = None


def _illustration():
    global _ILLUSTRATION
    if _ILLUSTRATION is None:
        if not ILLUSTRATION_DOC.exists():
            raise FileNotFoundError(f"{ILLUSTRATION_DOC} is needed to screen owner material")
        doc = ILLUSTRATION_DOC.read_text(encoding="utf-8")
        block = doc.split("<!-- illustration:start -->", 1)[1].split("<!-- illustration:end -->", 1)[0]
        lines = [re.sub(r"^\s*(?:Person|Boop):\s*", "", ln) for ln in block.splitlines()]
        lines = [ln for ln in lines if ln.strip() and not ln.startswith("```")]
        _ILLUSTRATION = ({norm_key(ln) for ln in lines if len(ln.split()) >= 4},
                         set().union(*(shingles(ln, 6) for ln in lines)))
    return _ILLUSTRATION


def copies_illustration(text):
    keys, sh = _illustration()
    return (len(text.split()) >= 4 and norm_key(text) in keys) or bool(shingles(text, 6) & sh)
