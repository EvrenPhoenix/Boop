"""Shuffle unique answers within each question, then aggregate the review."""

import argparse, json, random, re, statistics
from pathlib import Path
from collections import defaultdict
from evaluate import MODELS
from boop.inference import chat_prompt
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


def training_lines():
    """Reconstruct the legacy training splits without altering their files."""
    base = set()
    for version in ["v1", "v2"]:
        path = ROOT / "datasets/boop-1" / version / "boop_dataset.txt"
        dialogues = path.read_text().strip().split("\n\n")
        base.update("\n".join(dialogues[int(.05 * len(dialogues)):]).splitlines())
    v3 = (ROOT / "datasets/boop-1.1/v3/boop_dataset.txt").read_text().split("\n\n")[:30096]
    v4 = (DATA / "train.txt").read_text() + (DATA / "refine.txt").read_text()
    return {m: {line[6:] for line in corpus if line.startswith("Boop: ")}
            for m, corpus in zip(MODELS, (base, base.union("\n".join(v3).splitlines()), v4.splitlines()))}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dir", type=Path, default=ROOT / "runs/compare")
    p.add_argument("--review", action="store_true")
    p.add_argument("--annotate", type=Path, help="Write individual marks to a new JSON file")
    args = p.parse_args()
    annotated = []
    results = {m: read(args.dir / f"{m}.json") for m in MODELS}
    stock = training_lines()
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
            assert row["prompt"] == chat_prompt(questions[i][1], questions[i][2])
            passed = []
            for a in row["samples"]:
                text = a["text"].strip()
                ok = chr(97 + marks[i].index(text)) in grades[i]
                annotated.append(dict(model=m, index=i, passed=ok, **a))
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
            exact_training_line=mean(s in stock[m] for s in responses),
            capped=mean(len(a["text"]) == 240 for r in data["results"] for a in r["samples"][1:]),
            excluding_creative=mean(v for v, q in zip(rates, questions) if q[0] != "creative"),
            distinct_replies=len(set(responses)),
            word_types=len(set(words)),
            words=len(words),
            validation=data["validation"],
        )
    report["paired_difference_points_95ci"] = interval(
        [b - a for a, b in zip(by_model["boop-1.1"], by_model["boop-1.5"])]
    )
    if args.annotate:
        with args.annotate.open("x") as f:
            json.dump(annotated, f, indent=1)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
