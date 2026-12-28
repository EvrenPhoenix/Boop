#!/usr/bin/env python3
"""Check that relative links in the repository's Markdown files point at files that exist.

Links to https://github.com/EvrenPhoenix/Boop/(blob|tree)/main/<path> are checked against
the working tree too. Other web links are not fetched. Exit status 1 if anything is broken.

    python scripts/check_links.py
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {
    ".git",
    "node_modules",
    "dist",
    "runs",
    "test-results",
    "playwright-report",
    ".pytest_cache",
}
LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
REF = re.compile(r"^\s*\[[^\]]+\]:\s*(\S+)", re.M)
REPO_URL = re.compile(r"^https://github\.com/EvrenPhoenix/Boop/(?:blob|tree)/main/(.+)$")


def markdown_files():
    for p in ROOT.rglob("*.md"):
        if not SKIP_DIRS.intersection(p.relative_to(ROOT).parts):
            yield p


def target_of(md: Path, link: str):
    link = link.split("#", 1)[0].split("?", 1)[0]
    if not link:
        return None
    m = REPO_URL.match(link)
    if m:
        return ROOT / m.group(1)
    if re.match(r"^[a-z][a-z0-9+.-]*:", link, re.I):
        return None  # other web links, mailto: and so on
    return (ROOT / link.lstrip("/")) if link.startswith("/") else (md.parent / link)


def main():
    broken = []
    count = 0
    for md in markdown_files():
        text = md.read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.S)  # ignore code blocks
        for link in LINK.findall(text) + REF.findall(text):
            target = target_of(md, link)
            if target is None:
                continue
            count += 1
            if not target.exists():
                broken.append(f"{md.relative_to(ROOT)}: {link}")
    if broken:
        print("Broken links:\n  " + "\n  ".join(broken))
        sys.exit(1)
    print(f"checked {count} links in Markdown files: all resolve")


if __name__ == "__main__":
    main()
