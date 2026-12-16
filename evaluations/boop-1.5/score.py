"""Shuffle unique answers within each question, then aggregate the review."""

import argparse, json, random, re, statistics
from pathlib import Path
from collections import defaultdict
from evaluate import MODELS
from check_split import ROOT, DATA, cases

mean = statistics.mean


def repeated(s):
    sentences = [x.strip().lower() for x in re.split(r"[!?.]+", s) if x.strip()]
    return len(sentences) > len(set(sentences))


def read(path):
    return json.loads(path.read_text())


def interval(xs):
    r = random.Random(150)
    draws = sorted(mean(r.choices(xs, k=len(xs))) for _ in range(10000))
    return [round(100 * v, 2) for v in (mean(xs), draws[249], draws[9749])]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dir", type=Path, default=ROOT / "runs/compare")
    p.add_argument("--review", action="store_true")
    args = p.parse_args()
    results = {m: read(args.dir / f"{m}.json") for m in MODELS}
    lines = [s[6:] for s in (DATA / "train.txt").read_text().splitlines() if s.startswith("Boop: ")]
    stock = set(lines)
    rng = random.Random(151)
    questions = list(cases())
    marks = {}
    for i, (cat, h, q, target) in enumerate(questions):
        answers = sorted(
            {a["text"].strip() for data in results.values() for a in data["results"][i]["samples"]}
        )
        rng.shuffle(answers)
        marks[i] = answers
        if args.review:
            print(i, cat, q, "=>", target)
            for j, reply in enumerate(answers):
                print(chr(97 + j), reply)
    if args.review:
        return
    grades = read(args.dir / "grades.json")
    assert len(grades) == len(questions)
    for i, g in enumerate(grades):
        assert set(g) <= set("abcdefghijkl"[: len(marks[i])]), i
    report = {}
    by_model = {}
    for m, data in results.items():
        responses = []
        scores = defaultdict(list)
        rates = []
        greedy = []
        assert len(data["results"]) == len(questions)
        for i, row in enumerate(data["results"]):
            assert row["target"] == questions[i][-1]
            passed = []
            for a in row["samples"]:
                text = a["text"].strip()
                ok = chr(97 + marks[i].index(text)) in grades[i]
                if a["temperature"] == 0:
                    greedy.append(ok)
                else:
                    responses.append(text)
                    passed.append(ok)
            rates.append(mean(passed))
            scores[row["category"]].append(mean(passed))
        by_model[m] = rates
        words = re.findall(r"[a-z]+(?:'[a-z]+)?", " ".join(responses).lower())
        report[m] = dict(
            greedy=mean(greedy),
            sampled=mean(rates),
            categories={k: mean(v) for k, v in scores.items()},
            repeated_sentence=mean(repeated(s) for s in responses),
            signature=mean("Boop!" in s for s in responses),
            playful=mean(
                bool(re.search(r"Boop!|Hehe|[<>]3|:\)|:3|\*[^*]+\*|giggl|wiggl", s, re.I))
                for s in responses
            ),
            exact_v4_line=mean(s in stock for s in responses),
            distinct_replies=len(set(responses)),
            word_types=len(set(words)),
            words=len(words),
            validation=data["validation"],
        )
    report["paired_difference_points_95ci"] = interval(
        [b - a for a, b in zip(by_model["boop-1.1"], by_model["boop-1.5"])]
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
