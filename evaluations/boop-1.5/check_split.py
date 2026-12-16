"""Reject final prompts shared with the training corpora and check held-out slots."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "datasets/boop-1.5/v4"


def cases():
    for row in (DATA / "test.txt").read_text().splitlines():
        category, dialogue, target = row.split("|")
        *history, last = dialogue.split("~")
        assert len(history) % 2 == 0
        yield category, list(zip(history[::2], history[1::2])), last, target


def normal(text):
    return re.sub("[^a-z0-9]", "", text.lower())


def check():
    texts = [p.read_text().lower() for p in (ROOT / "datasets").glob("*/v*/boop_dataset.txt")]
    texts.append((DATA / "refine.txt").read_text().lower())
    users = {normal(s[6:]) for text in texts for s in text.splitlines() if s.startswith("user: ")}
    problems = []
    for group, history, last, target in cases():
        if normal(last) in users:
            problems.append(last)
        if group in ["name", "words", "numbers"] or (group == "context" and " " not in target):
            if any(target.lower() in text for text in texts):
                problems.append(target)
        if group == "arithmetic":
            a, b = sorted(map(int, re.findall(r"\d+", last)))
            assert (a, b) in {(2, 7), (4, 6), (3, 8), (3, 9), (5, 8), (6, 9)}
            for line in (
                (DATA / "boop_dataset.txt").read_text() + (DATA / "refine.txt").read_text()
            ).splitlines():
                if (
                    line.startswith("User: ")
                    and re.search(r"plus|minus|[+-]", line)
                    and sorted(map(int, re.findall(r"\d+", line))) == [a, b]
                ):
                    problems.append(line)
    assert not problems, problems
    print("Held-out checks passed for", len(list(cases())), "prompts.")


if __name__ == "__main__":
    check()
