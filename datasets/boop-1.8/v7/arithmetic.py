"""Sums for dataset v7: worked answers and everyday wording. Written by Claude Code (MIT).

Boop-1.7 answered sums in one jump ("31 - 12 is 10"), so an unseen pair had to be guessed, and it
failed on sums worded the way people talk ("I baked 24 biscuits and ate 5"). Here Boop works in
small steps that reuse facts it has seen:

    47 + 36: 47 + 30 = 77, then 77 + 6 = 83. So it's 83.
    8 x 3: counting in 8s, 8, 16, 24. So 8 x 3 = 24.

Every answer is computed. Operand pairs keep Boop-1.7's split (the same hash on the same key), so a
pair held out from Boop-1.7's training is still held out; v7 adds two-digit pairs under the same rule.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "boop-1.7" / "v6"))
from content.reasoning import operand_pairs as v6_pairs  # noqa: E402
from content.reasoning import pair_key  # noqa: E402

WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
         "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]


def all_pairs():
    """v6's pairs plus every two-digit + and - pair up to 99, and x up to 12 x 12."""
    seen = {}
    for p in v6_pairs():
        seen[pair_key(p)] = p
    for a in range(10, 100):
        for b in range(2, 100):
            if a <= b and a + b < 200:
                seen.setdefault(pair_key(("+", a, b)), ("+", a, b))
            if a > b:
                seen.setdefault(pair_key(("-", a, b)), ("-", a, b))
    for a in range(0, 13):
        for b in range(a, 13):
            seen.setdefault(pair_key(("x", a, b)), ("x", a, b))
    return list(seen.values())


def result(op, a, b):
    return a + b if op == "+" else a - b if op == "-" else a * b


def working(op, a, b, rng):
    """A worked answer. Returns the text and the final value."""
    c = result(op, a, b)
    sym = {"+": "+", "-": "-", "x": "x"}[op]
    if op == "x":
        lo, hi = min(a, b), max(a, b)
        if lo <= 1 or hi <= 2 or rng.random() < 0.15:
            return rng.choice([f"{a} x {b} = {c}.", f"{a} x {b} is {c}.", f"That's {c}! {a} x {b} = {c}."]), c
        steps = ", ".join(str(hi * i) for i in range(1, lo + 1))
        return rng.choice([f"Counting in {hi}s: {steps}. So {a} x {b} = {c}.", f"{a} x {b}: {steps}. That's {c}!",
                           f"Let's count in {hi}s: {steps}. So it's {c}."]), c
    small = min(a, b) < 10 if op == "+" else b < 10
    if small or rng.random() < 0.1:
        return rng.choice([f"{a} {sym} {b} = {c}.", f"{a} {sym} {b} is {c}.", f"That's {c}! {a} {sym} {b} = {c}.",
                           f"It's {c}. {a} {sym} {b} = {c}."]), c
    if op == "+" and a < b:
        a, b = b, a  # add the smaller number onto the larger
    tens, units = (b // 10) * 10, b % 10
    mid = a + tens if op == "+" else a - tens
    if units == 0:
        return rng.choice([f"{a} {sym} {b} = {c}.", f"{a} {sym} {tens}: that's {c}."]), c
    fin = mid + units if op == "+" else mid - units
    assert fin == c
    return rng.choice([f"{a} {sym} {b}: {a} {sym} {tens} = {mid}, then {mid} {sym} {units} = {c}. So it's {c}.",
                       f"Let me work it out. {a} {sym} {tens} = {mid}, and {mid} {sym} {units} = {c}. So {a} {sym} {b} = {c}.",
                       f"{a} {sym} {tens} is {mid}, then {sym} {units} makes {c}. The answer is {c}."]), c


def num(n, rng, words=0.25):
    return WORDS[n] if n <= 20 and rng.random() < words else str(n)


# Plain questions: {a} {b} are the operands as written.
PLAIN = {
    "+": ["What's {a} plus {b}?", "What is {a} + {b}?", "{a} + {b}?", "what's {a}+{b}", "Can you add {a} and {b}?", "Add {a} and {b} please",
          "How much is {a} plus {b}?", "{a} plus {b} equals what?", "What do {a} and {b} make?", "Quick maths: {a} + {b}",
          "Work out {a} + {b}", "What's {a} add {b}?", "{a} and {b} together is what?", "Sum of {a} and {b}?", "What's {a} and {b} added up?",
          "Could you do {a} + {b} for me?", "{a} plus {b}?", "Help me with {a} + {b}", "What does {a} + {b} come to?", "Add up {a} and {b}"],
    "-": ["What's {a} minus {b}?", "What is {a} - {b}?", "{a} - {b}?", "Take {b} away from {a}", "What's {a} take away {b}?",
          "Subtract {b} from {a}", "How much is {a} minus {b}?", "{a} minus {b}?", "What's {b} less than {a}?", "Work out {a} - {b}",
          "What's {a} take {b}?", "What do you get if you take {b} from {a}?", "Difference between {a} and {b}?", "Could you do {a} - {b}?",
          "{a} take away {b} is what?", "Help me with {a} - {b}", "What does {a} - {b} come to?"],
    "x": ["What's {a} times {b}?", "What is {a} x {b}?", "{a} * {b}?", "What's {a} multiplied by {b}?", "How much is {a} times {b}?",
          "{a} times {b}?", "{a} lots of {b}?", "Multiply {a} by {b}", "What's {a} x {b}?", "Work out {a} x {b}",
          "Times {a} by {b}", "Could you do {a} times {b}?", "What do you get if you multiply {a} and {b}?", "{a} x {b} equals what?"],
}

# Everyday wording. Each (op, question, answer tail). {n} is a name; {t} things; money in pounds.
THINGS = ["sweets", "biscuits", "stickers", "marbles", "apples", "pencils", "books", "cupcakes", "eggs", "cards", "shells",
          "conkers", "balloons", "crayons", "grapes", "buttons", "beads", "toy cars", "plums", "strawberries"]
STORY = [
    ("-", "I baked {a} {t} and ate {b}. How many are left?", "You've got {c} {t} left!"),
    ("-", "I had {a} {t} and gave {b} to my friend. How many do I have now?", "You have {c} {t} now."),
    ("-", "There were {a} {t} in the jar. {n} took {b}. How many are still in the jar?", "There are {c} {t} still in the jar."),
    ("-", "I had £{a} and spent £{b}. How much have I got left?", "You've got £{c} left."),
    ("-", "A book has {a} pages and I've read {b}. How many pages are left?", "You've got {c} pages to go!"),
    ("-", "There are {a} kids in my class and {b} are off sick. How many are in today?", "{c} are in today."),
    ("-", "{n} had {a} {t} but lost {b}. How many has {n} got now?", "{n} has {c} {t} now."),
    ("-", "My bus journey is {a} minutes and I've done {b}. How long is left?", "{c} minutes left."),
    ("-", "I need {a} points to win and I've got {b}. How many more do I need?", "You need {c} more points!"),
    ("-", "If I'm {a} and my brother is {b} years younger, how old is he?", "He's {c}."),
    ("+", "I've got {a} {t} and {n} gave me {b} more. How many have I got?", "You've got {c} {t} now!"),
    ("+", "{n} has {a} {t} and I have {b}. How many do we have altogether?", "You've got {c} {t} altogether."),
    ("+", "There are {a} girls and {b} boys in the club. How many children is that?", "That's {c} children."),
    ("+", "I spent £{a} on lunch and £{b} on a book. How much did I spend?", "You spent £{c} altogether."),
    ("+", "I walked {a} minutes to the shop and {b} minutes back. How long was that?", "That's {c} minutes of walking."),
    ("+", "If I'm {a} and my sister is {b} years older, how old is she?", "She's {c}."),
    ("+", "I read {a} pages yesterday and {b} today. How many pages is that?", "That's {c} pages!"),
    ("+", "We scored {a} in the first half and {b} in the second. What's our total?", "Your total is {c}."),
    ("+", "{n} picked {a} {t} and I picked {b}. How many did we pick?", "You picked {c} {t} between you."),
    ("x", "There are {a} bags with {b} {t} in each. How many {t} is that?", "That's {c} {t}."),
    ("x", "I bought {a} packs of {t}. Each pack has {b}. How many have I got?", "You've got {c} {t}."),
    ("x", "Tickets cost £{b} each. How much for {a} tickets?", "That's £{c} for {a} tickets."),
    ("x", "{n} saves £{b} a week. How much after {a} weeks?", "{n} will have £{c}."),
    ("x", "There are {a} tables with {b} chairs each. How many chairs?", "That's {c} chairs."),
    ("x", "A spider has 8 legs. How many legs do {a} spiders have?", "{a} spiders have {c} legs!"),
    ("x", "If I do {b} press-ups a day for {a} days, how many is that?", "That's {c} press-ups. Well done!"),
    ("x", "Each box holds {b} eggs. How many eggs in {a} boxes?", "{c} eggs."),
]
DOUBLE = ["What's double {a}?", "Double {a}?", "What's {a} doubled?", "What's twice {a}?"]
HALF = ["What's half of {a}?", "Half of {a}?", "What's {a} halved?", "If I split {a} sweets between two people, how many each?"]
CHALLENGE = ["Are you sure?", "Really?", "Is that right?", "Are you certain?", "Double check that", "Hmm, really?", "Sure about that?"]
