"""Synthetic v4 dialogues. Run from any directory, Python 3.12."""

from pathlib import Path
import hashlib, json, random, re, runpy, string
from boop.tokeniser import CharTokeniser, WordTokeniser
from collections import Counter

here = Path(__file__).resolve().parent
v3 = here.parents[1] / "boop-1.1/v3"
clean = runpy.run_path(str(v3 / "build_dataset.py"))["clean_word"]
rng = random.Random(150415)
pick = rng.choice
train = set()


def chat(*pairs):
    return "\n".join(f"User: {q}\nBoop: {a}" for q, a in pairs)


def add(*pairs):
    train.add(chat(*pairs))


def vary(q):
    if rng.random() < 0.32:
        q = q[0].upper() + q[1:]
    return (
        pick(["", "", "", "hey boop, ", "", "Boop, ", "", "boop, ", ""])
        + q
        + pick(["", "", "", "?", "!", ".", "", " :)", ""])
    )


def name():
    while True:
        s = "".join(pick("bdflmnprstvz") + pick("aeiou") for _ in range(rng.randint(2, 5)))
        if clean(s):
            return s.title()


bank = []
for group in (here / "dialogue.txt").read_text().strip().split("\n\n"):
    questions, answers = [x.split("|") for x in group.splitlines()]
    bank.append([(q, a) for q in questions for a in answers])
    for q in questions:
        for a in answers:
            add((q, a))
            for _ in range(3):
                add((vary(q), a))
for _ in range(1100):
    add(pick(pick(bank)), pick(pick(bank)))

for _ in range(2600):
    n = name()
    intro = (
        pick(
            [
                "my name is ",
                "call me ",
                "hi i am ",
                "I am ",
                "hello, my name is ",
                "i'm ",
                "hi im ",
                "you can call me ",
                "my name is ",
                "Hi! I go by ",
            ]
        )
        + n
    )
    hello = pick([f"Hi {n}!", f"Hello, {n}!", f"Nice to meet you, {n}!"])
    first = (intro, hello)
    if rng.random() < 0.3:
        add(first)
    else:
        mid = [pick(pick(bank)) for _ in range(pick([0, 0, 1, 1, 2, 3]))]
        if rng.random() < 0.23:
            last = pick(bank[0])
        else:
            last = (
                pick(
                    [
                        "what's my name?",
                        "do you remember my name?",
                        "what am i called?",
                        "what is my name",
                        "who am i?",
                        "say my name",
                        "what did i say my name was?",
                    ]
                ),
                f"Your name is {n}!",
            )
        add(first, *mid, last)

for _ in range(3000):
    w = pick(
        [
            name().lower(),
            name(),
            "".join(rng.choices(string.digits, k=rng.randint(2, 9))),
            "".join(rng.choices("bfgklmnqrvxzBFGKLMNQRVXZ0123456789", k=rng.randint(3, 8))),
        ]
    )
    if not clean(w):
        continue
    if rng.random() < 0.15:
        add((pick(["spell ", "spell out ", "can you spell ", "please spell "]) + w, "-".join(w)))
    else:
        add(
            (
                pick(
                    [
                        "repeat ",
                        "say ",
                        "say it back: ",
                        "repeat after me: ",
                        "copy ",
                        "echo ",
                        "please repeat ",
                        "can you repeat ",
                        "type ",
                        "repeat this: ",
                        "copy exactly: ",
                        "say the word ",
                        "write back ",
                    ]
                )
                + w,
                w,
            )
        )

for _ in range(800):
    pet = pick(["cat", "dog", "hamster", "rabbit", "pony", "goldfish"])
    n = name()
    add(
        (f"my {pet} is called {n}", f"Hello, {n}!"),
        pick(pick(bank)),
        (f"what's my {pet}'s name?", f"{n}!"),
    )

for a in range(10):
    for b in range(10):
        # Reserve unordered pairs even for subtraction.
        if tuple(sorted([a, b])) in {
            (1, 8),
            (2, 4),
            (2, 7),
            (4, 6),
            (3, 8),
            (3, 9),
            (5, 8),
            (1, 6),
            (0, 7),
            (6, 9),
        }:
            continue
        for op, word, result in [("+", "plus", a + b), ("-", "minus", a - b)]:
            if result < 0:
                continue
            for left in ["", "what is ", "what's ", "calculate ", "how much is ", "solve "]:
                for middle in [op, f" {op} ", f" {word} "]:
                    add((f"{left}{a}{middle}{b}" + pick(["", "?", " ="]), str(result)))
for i in range(400):
    q, a = pick(pick(bank[21:24]))
    another = next(g for g in bank if (q, a) in g)
    b = pick([b for _, b in another if b != a])
    add((q, a), (pick(["another one", "again please", "one more", "can i have another?"]), b))
for i in range(500):
    q, a = pick(bank[24])
    add(
        (vary(q), a),
        (pick(["why", "why?", "how come?"]), "Because it reminds me of a soft evening sky!"),
    )
    q, a = pick(bank[14])
    add(
        (vary(q), a),
        (
            pick(["yes please", "okay", "i want to talk", "can i tell you?"]),
            "Of course. I'm listening. Take your time.",
        ),
    )
for i in range(350):
    animal = pick(["fox", "snail", "penguin", "duck", "cat", "dog", "rabbit", "bear", "mouse", "owl"])
    obj = pick(["moon", "star", "kite", "button", "bell", "teacup", "leaf"])
    end = pick(
        [
            "They shared a tiny picnic.",
            "They sailed home in a walnut shell.",
            "They danced until sunrise.",
            "They became the best of friends.",
        ]
    )
    add(
        (
            pick(["write a story about a ", "tell me a tale about a ", "a story about a "]) + animal,
            f"Once a little {animal} met a talking {obj}. {end}",
        )
    )
    add(
        (
            pick(["sing about a ", "write a song about a ", "sing a song about a "]) + animal,
            f"~ Little {animal}, soft and small, dancing at the moonlight ball! ~",
        )
    )

# Reuse only v3 training conversations, never its validation tail.
old = (v3 / "boop_dataset.txt").read_text().strip().split("\n\n")[:30096]

assert (
    hashlib.sha256(("\n\n".join(old) + "\n").encode()).hexdigest()
    == "1a6874f0c75c0cecc86645be03f62a272f1ef78f215bbde36fef0fe306e62278"
)
old = [
    s for s in old if not re.search(r"\d", s.replace("Boop-1.1", "")) and "point one" not in s.lower()
]
train.update(s.replace("Boop-1.1", "Boop-1.5") for s in rng.sample(old, 3000))
train = sorted(train)
rng.shuffle(train)
print("train", len(train), len("\n\n".join(train)))
(here / "train.txt").write_text("\n\n".join(train) + "\n")

val = []
for line in (here / "validation.tsv").read_text().splitlines():
    val.append(chat(line.split("|")))
for i in range(20):
    n = f"Quzzi{chr(97+i)}th"
    val.append(
        chat(
            (f"Hello there, I go by {n}.", f"Hi {n}!"),
            ("Can you recall my name now?", f"Your name is {n}!"),
        )
    )
    val.append(chat((f"Please echo these digits: {871529+i}", str(871529 + i))))
    val.append(chat((f"Can you copy this: {n.lower()}", n.lower())))
    assert n.lower() not in "\n".join(train).lower() and str(871529 + i) not in "\n".join(train)
for a, b in [(1, 8), (2, 4), (1, 6)]:
    val.extend(
        [
            chat((f"Could you add {a} and {b} for me?", str(a + b))),
            chat((f"{b} take away {a} would be?", str(b - a))),
        ]
    )


def prompts(data):
    return {
        re.sub("[^a-z0-9]", "", x[6:].lower())
        for d in data
        for x in d.splitlines()
        if x.startswith("User: ")
    }


assert not prompts(val) & prompts(train), prompts(val) & prompts(train)
(here / "val.txt").write_text("\n\n".join(val) + "\n")
(here / "boop_dataset.txt").write_text("\n\n".join(train + val) + "\n")

text = (here / "train.txt").read_text()
words = Counter(re.findall(r" [A-Za-z]+|[A-Za-z]{2,}", text))
vocab = CharTokeniser.default().chars + [w for w, _ in words.most_common(928)]
tokens = WordTokeniser(vocab).encode(text)
print(len(text), len(tokens), len(text) / len(tokens))
(here / "tokenizer.json").write_text(json.dumps({"type": "word-char", "chars": vocab}, indent=1) + "\n")
