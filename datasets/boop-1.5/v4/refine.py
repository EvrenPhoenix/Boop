"""Augment user-side context without changing any existing split or the vocabulary."""

import random, re
from pathlib import Path

here = Path(__file__).resolve().parent
rng = random.Random(415)
pick = rng.choice
bank = [g.splitlines() for g in (here / "dialogue.txt").read_text().strip().split("\n\n")]
train = (here / "train.txt").read_text().strip().split("\n\n")
extra = set()


def add(q, a):
    extra.add(f"User: {q}\nBoop: {a}")


situations = [
    ("after the move", "the move"),
    ("at work today", "work"),
    ("since Monday", "Monday"),
    ("when I went shopping", "shopping"),
    ("after the meeting", "the meeting"),
    ("at the park", "the park"),
    ("while I was cooking", "cooking"),
    ("about my project", "my project"),
    ("after practice", "practice"),
    ("about the holidays", "the holidays"),
    ("on the train", "the train"),
    ("at breakfast", "breakfast"),
    ("at home", "home"),
    ("in the library", "the library"),
    ("during rehearsal", "rehearsal"),
    ("on my birthday", "my birthday"),
    ("after dinner", "dinner"),
    ("at university", "university"),
]
ask = [
    "Can I ask you something? ",
    "Oh, I meant to ask, ",
    "I was wondering, ",
    "I have a question. ",
    "Quick question for you: ",
    "Excuse me, ",
    "By the way, ",
    "I am curious, ",
    "Hey little bot, ",
    "Here's a question from a friend: ",
    "Sorry to interrupt, ",
    "I keep forgetting, ",
]
tell = [
    "Well, ",
    "I want to tell you something. ",
    "The thing is, ",
    "Okay so, ",
    "To be honest, ",
    "Just wanted to say, ",
    "Honestly, ",
    "You know what? ",
    "Long story short, ",
    "Anyway, ",
    "Boop, ",
    "Guess what, ",
    "If you ask me, ",
    "Between you and me, ",
]
creative = [
    "If you have a moment, ",
    "It is raining here. ",
    "I have a few minutes. ",
    "For my sister, ",
    "I'm waiting for a train. ",
    "Just for fun, ",
    "I could do with a break. ",
    "Before I go, ",
]
for idx, (questions, answers) in enumerate(bank):
    for q in questions.split("|"):
        for _ in range(17):
            a = pick(answers.split("|"))
            prefix = pick(ask if idx < 6 or idx >= 24 else creative if 21 <= idx <= 23 else tell)
            suffix = (
                pick(["", "...", "!", ".", ", Boop", " if that makes sense", " right now"])
                if 14 <= idx <= 20
                else pick(["", "", ".", "!", "...", "?"])
            )
            if 14 <= idx <= 20 and rng.random() < 0.45:
                suffix = " " + pick(situations)[0] + "."
            add(prefix + q + suffix, a)
            if rng.random() < 0.28:
                add(
                    q.capitalize()
                    + pick(
                        [
                            " today",
                            " this evening",
                            " actually",
                            ", little friend",
                            " please",
                            " by the way",
                        ]
                    ),
                    a,
                )
for label, words in [
    (
        14,
        "sad|lonely|upset|unhappy|miserable|hurt|not happy|not excited|not feeling good|not very happy|really down|heartbroken",
    ),
    (15, "angry|so frustrated|annoyed|furious|cross|really mad|irritated|fed up"),
    (16, "afraid|anxious|scared|so nervous|worried|terrified"),
    (17, "happy|thrilled|excited|delighted|glad|cheerful|not sad anymore|really good|wonderful"),
]:
    for word in words.split("|"):
        for when, topic in situations:
            for q in [
                f"I'm {word} about {topic}.",
                f"I feel {word} {when}.",
                f"{when.capitalize()} I felt {word}.",
            ]:
                add(q, pick(bank[label][1].split("|")))
# Reuse the exact operands and random targets of the training split, never draw from evaluation.
for d in train:
    if d.count("User: ") != 1:
        continue
    user, answer = d[6:].split("\nBoop: ")
    if answer.isdigit() and re.search(r"\d( ?[+-] ?| plus | minus )\d", user):
        add(pick(ask) + user, answer)
    elif user.endswith(answer) and re.fullmatch("[A-Za-z0-9]{2,10}", answer):
        add(
            pick(["Please ", "could you ", "would you ", "can you ", "Boop, "])
            + user
            + pick(["", "?", " please", " for me", "!"]),
            answer,
        )
    elif re.fullmatch("[A-Za-z0-9](-[A-Za-z0-9])+", answer):
        add(pick(["Please ", "could you ", "would you "]) + user + "?", answer)
    elif (
        user.startswith(("my name is ", "call me ", "i am ", "i'm ", "hello, my name is "))
        and user.split()[-1] in answer
    ):
        add(
            pick(["Hi, ", "Hello! ", "By the way, "])
            + user
            + pick([".", "!", " and I like tea.", ", hello!"]),
            answer,
        )
# Preserve speech variety and give the model an occasional playful response.
for d in sorted(extra):
    if rng.random() < 0.13 and not re.search(
        r"\d|sorry|sad|hard|frustrat|listen|scary|worr|painful|angry|^User: .*spell|^User: .*copy",
        d,
        re.I,
    ):
        u, a = d.split("\nBoop: ")
        if len(a.split()) > 4 and "*" not in a and "Boop!" not in a:
            add(u[6:], a + pick([" *wiggles*", " *tiny wave*", " Boop!", " :3"]))
dialogs = sorted(extra)
rng.shuffle(dialogs)


def prompts(rows):
    return {
        re.sub("[^a-z0-9]", "", s[6:].lower())
        for d in rows
        for s in d.splitlines()
        if s.startswith("User: ")
    }


assert not prompts(dialogs) & prompts([(here / "val.txt").read_text()])
text = "\n\n".join(dialogs) + "\n"
(here / "refine.txt").write_text(text)
print(len(dialogs), len(text))
