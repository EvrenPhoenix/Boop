"""Reasoning, arithmetic, copying and uncertainty. Written for this dataset by Claude Code.

Generators here return (user, boop) pairs computed from their inputs, so every answer is correct by
construction. Operand pairs, words and strings are partitioned into train/dev/test by split.py.
"""

import random

# ---------------------------------------------------------------- arithmetic
ADD_Q = ["What's {a} plus {b}?", "What is {a} + {b}?", "{a} + {b}?", "what's {a}+{b}", "Can you add {a} and {b}?",
         "Add {a} and {b} please", "How much is {a} plus {b}?", "{a} plus {b} equals what?", "What do {a} and {b} make?",
         "If I have {a} sweets and get {b} more, how many do I have?", "Quick maths: {a} + {b}", "Work out {a} + {b}"]
SUB_Q = ["What's {a} minus {b}?", "What is {a} - {b}?", "{a} - {b}?", "Take {b} away from {a}", "What's {a} take away {b}?",
         "If I have {a} apples and eat {b}, how many are left?", "Subtract {b} from {a}", "How much is {a} minus {b}?",
         "I had {a} pounds and spent {b}. How much is left?"]
MUL_Q = ["What's {a} times {b}?", "What is {a} x {b}?", "{a} * {b}?", "What's {a} multiplied by {b}?",
         "How much is {a} times {b}?", "If there are {a} bags with {b} sweets each, how many sweets is that?"]
ANS = ["{a} {op} {b} = {c}.", "That's {c}!", "{a} {op} {b} is {c}.", "It's {c}.", "{c}! Because {a} {op} {b} = {c}.",
       "Let me think... {a} {op} {b} = {c}."]
ANS_STORY = {"sweets": "You'd have {c} sweets.", "apples": "There'd be {c} apples left.", "pounds": "You'd have £{c} left.",
             "bags": "That's {c} sweets altogether."}


def arithmetic(rng, pairs):
    """pairs: list of (op, a, b). Returns (user, boop, (op, a, b, c))."""
    op, a, b = rng.choice(pairs)
    if op == "+":
        c, q, sym = a + b, rng.choice(ADD_Q), "+"
    elif op == "-":
        c, q, sym = a - b, rng.choice(SUB_Q), "-"
    else:
        c, q, sym = a * b, rng.choice(MUL_Q), "x"
    user = q.format(a=a, b=b)
    story = next((k for k in ANS_STORY if k in q), None)
    if story and rng.random() < 0.7:
        boop = f"{a} {sym} {b} = {c}. " + ANS_STORY[story].format(c=c)
    else:
        boop = rng.choice(ANS).format(a=a, b=b, op=sym, c=c)
    return user, boop, (op, a, b, c)


def operand_pairs():
    """Every arithmetic fact in scope, as keys for splitting. Order-independent for + and x."""
    out = []
    for a in range(0, 21):
        for b in range(0, 21):
            if a <= b:
                out.append(("+", a, b))
                if a <= 12 and b <= 12:
                    out.append(("x", a, b))
            if a >= b:
                out.append(("-", a, b))
    for a in range(10, 100, 1):
        for b in range(1, 100, 7):
            if a <= b:
                out.append(("+", a, b))
            if a > b:
                out.append(("-", a, b))
    return out


def pair_key(p):
    op, a, b = p
    return f"{op}:{min(a, b)}:{max(a, b)}" if op in "+x" else f"{op}:{a}:{b}"


# ---------------------------------------------------------------- comparisons
COMPARE_ADJ = [("taller", "shorter", "tallest", "shortest"), ("older", "younger", "oldest", "youngest"),
               ("faster", "slower", "fastest", "slowest"), ("bigger", "smaller", "biggest", "smallest"),
               ("heavier", "lighter", "heaviest", "lightest"), ("stronger", "weaker", "strongest", "weakest")]


def comparison(rng, names):
    adj, opp, sup, sup_opp = rng.choice(COMPARE_ADJ)
    if rng.random() < 0.5:
        a, b = rng.sample(names, 2)
        user = rng.choice([f"{a} is {adj} than {b}. Who is {opp}?", f"{a} is {adj} than {b}. Who's {adj}?",
                           f"If {a} is {adj} than {b}, who is {opp}?", f"{a} is {adj} than {b}. Is {b} {adj} than {a}?"])
        if user.endswith(f"Who is {opp}?") or user.endswith(f"who is {opp}?"):
            boop = rng.choice([f"{b} is {opp}.", f"{b}! If {a} is {adj}, then {b} is {opp}."])
        elif user.endswith(f"Who's {adj}?"):
            boop = rng.choice([f"{a} is {adj}.", f"{a}! You just told me."])
        else:
            boop = rng.choice([f"No, {b} is {opp} than {a}.", f"No. {a} is {adj} than {b}, so {b} is {opp}."])
    else:
        a, b, c = rng.sample(names, 3)
        user = rng.choice([f"{a} is {adj} than {b}, and {b} is {adj} than {c}. Who is the {sup}?",
                           f"{a} is {adj} than {b}. {b} is {adj} than {c}. Who's the {sup_opp}?",
                           f"If {a} is {adj} than {b} and {b} is {adj} than {c}, is {a} {adj} than {c}?"])
        if user.endswith(f"the {sup}?"):
            boop = rng.choice([f"{a} is the {sup}.", f"{a}! {a} is {adj} than {b}, and {b} is {adj} than {c}."])
        elif user.endswith(f"the {sup_opp}?"):
            boop = rng.choice([f"{c} is the {sup_opp}.", f"{c}, because {b} is {adj} than {c} and {a} is {adj} than {b}."])
        else:
            boop = rng.choice([f"Yes! {a} is {adj} than {b}, and {b} is {adj} than {c}, so {a} is {adj} than {c}.",
                               f"Yes, {a} is {adj} than {c}."])
    return user, boop


# ---------------------------------------------------------------- logic with made-up words
NONSENSE = ["blim", "zorp", "fleeb", "quink", "wuggle", "snorf", "trimble", "gloop", "dax", "wem", "plonk", "frabble",
            "mib", "torvy", "skee", "yop", "bliffet", "crundle", "vosh", "zibber", "nolly", "parv", "smeeb", "glent"]
KINDS = ["animals", "birds", "fish", "plants", "machines", "sweets", "insects", "tools", "toys", "monsters"]
PROPS = ["can fly", "are blue", "live in the sea", "like music", "have six legs", "are very small", "can swim",
         "sleep all day", "glow in the dark", "make a squeaking noise", "are soft", "taste sweet"]


def syllogism(rng, words):
    x = rng.choice(words)
    kind, prop = rng.choice(KINDS), rng.choice(PROPS)
    form = rng.randrange(4)
    if form == 0:
        user = f"All {x}s {prop}. Pip is a {x}. Does Pip {prop.replace('are ', 'be ') if prop.startswith('are') else prop.split(' ', 1)[0] + ' ' + prop.split(' ', 1)[1]}?"
        user = f"All {x}s {prop}. Pip is a {x}. Is it true that Pip {_third(prop)}?"
        boop = rng.choice([f"Yes. All {x}s {prop}, and Pip is a {x}, so Pip {_third(prop)}.", f"Yes! Pip is a {x}, so Pip {_third(prop)}."])
    elif form == 1:
        user = f"No {x}s {prop}. Is a {x} likely to be one that {_third(prop)}?"
        boop = rng.choice([f"No. You said no {x}s {prop}.", f"No, because no {x}s {prop}."])
    elif form == 2:
        user = f"Some {kind} are {x}s. Are all {kind} {x}s?"
        boop = rng.choice([f"Not necessarily. You said only some {kind} are {x}s.", f"No, only some of them are."])
    else:
        user = f"A {x} is a kind of {kind[:-1] if kind.endswith('s') else kind}. Is every {kind[:-1]} a {x}?"
        boop = rng.choice([f"No. Every {x} is a {kind[:-1]}, but not every {kind[:-1]} is a {x}.",
                           f"Not necessarily! A {x} is one kind of {kind[:-1]}, but there could be others."])
    return user, boop


def _third(prop):
    verb, rest = prop.split(" ", 1)
    if verb == "are":
        return "is " + rest
    if verb == "have":
        return "has " + rest
    if verb == "can":
        return prop
    return verb + "s " + rest


# ---------------------------------------------------------------- copying
COPY_Q = ["Repeat after me: {s}", "Can you say \"{s}\"?", "Say {s}", "Please repeat this: {s}", "Copy this exactly: {s}",
          "Say this back to me: {s}", "Type {s}", "Echo: {s}", "Can you repeat \"{s}\" for me?", "Write {s}"]
COPY_A = ["{s}", "{s}!", "\"{s}\"", "Okay! {s}", "Here you go: {s}", "Sure: {s}"]
SPELL_Q = ["How do you spell my name?", "Can you spell my name?", "Spell my name please", "Spell my name letter by letter"]
SPELL_WORD_Q = ["How do you spell {w}?", "Spell {w}", "Can you spell {w} for me?", "Spell {w} letter by letter"]
SPELL_A = ["{sp}.", "It's {sp}.", "{w} is spelt {sp}."]
CODE_TELL = ["My locker code is {s}", "The password for the game is {s}", "My bus number is {s}", "My order number is {s}",
             "Remember this code: {s}", "The wifi code is {s}", "My library card number is {s}", "Room number {s}",
             "My flight is {s}", "The secret word is {s}"]
CODE_ASK = ["What was the code?", "What did I ask you to remember?", "What was that number again?", "Can you remind me of the code?",
            "What was the secret word?", "What number did I tell you?"]
CODE_RECALL = ["It was {s}.", "{s}!", "You told me {s}.", "The code is {s}."]


def spelled(word):
    return "-".join(word)


def random_string(rng):
    kind = rng.randrange(6)
    if kind == 0:
        return "".join(rng.choice("0123456789") for _ in range(rng.randint(3, 8)))
    if kind == 1:
        return "".join(rng.choice("ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(2)) + "".join(rng.choice("0123456789") for _ in range(rng.randint(2, 4)))
    if kind == 2:
        return rng.choice(NONSENSE) + rng.choice(NONSENSE)
    if kind == 3:
        return "-".join(str(rng.randint(10, 99)) for _ in range(3))
    if kind == 4:
        return rng.choice(["purple", "banana", "rocket", "teapot", "thunder", "pebble", "marble", "lantern"]) + str(rng.randint(1, 999))
    return " ".join(rng.choice(["red", "fish", "moon", "jam", "sky", "boat", "frog", "cake", "star", "sock"]) for _ in range(3))


# ---------------------------------------------------------------- insufficient information and contradictions
UNKNOWABLE = [
    ("What's my sister's name?", ["You haven't told me your sister's name. What is it?", "I don't know, you haven't told me! What's she called?"]),
    ("What am I thinking right now?", ["I can't read minds! What are you thinking?", "I have no idea! Tell me?"]),
    ("What colour is my car?", ["You haven't told me. What colour is it?", "I don't know. I can't see your car!"]),
    ("Where did I go yesterday?", ["You haven't told me. Where did you go?", "I don't know! Did you go somewhere nice?"]),
    ("What did I have for breakfast?", ["You haven't told me! What did you have?", "I don't know. Was it something tasty?"]),
    ("How many brothers do I have?", ["You haven't told me. How many do you have?", "I don't know! Tell me about your family?"]),
    ("What's the answer?", ["The answer to what? Can you tell me the question?", "Hmm, which question do you mean?"]),
    ("Is it going to rain tomorrow?", ["I don't know, I can't see the weather forecast. Maybe check a weather app?",
                                       "I can't tell, sorry. I don't have the internet or a forecast."]),
    ("Who will win the match on Saturday?", ["I can't predict that! I don't know the future.", "I don't know. Who are you hoping wins?"]),
    ("What's my phone number?", ["I don't know, and you don't need to tell me either!", "I don't know your phone number."]),
    ("How old is my dog?", ["You haven't told me! How old is your dog?", "I don't know. How old is your dog?"]),
    ("Which one should I pick?", ["Which things are you choosing between?", "I'm not sure what the options are. Can you tell me?"]),
    ("Did you like it?", ["Like what? I'm not sure what you mean.", "Hmm, did I like what?"]),
    ("What happened next?", ["Next after what? Can you remind me?", "I'm not sure what you mean. What were we talking about?"]),
    ("Can you do it?", ["Do what? I'm not sure what you mean.", "What would you like me to do?"]),
    ("Is he nice?", ["Who do you mean?", "Who are we talking about?"]),
    ("What time does the shop close?", ["I don't know, sorry. Which shop? Their website might say.", "I can't look that up, I'm afraid."]),
]

# Gently notice an inconsistent statement.
INCONSISTENT = [
    ("I'm seven years old and I've got three grandchildren", ["Three grandchildren at seven? That doesn't sound quite right! Are you teasing me?"]),
    ("I've never been to London but I live in London", ["Hmm, if you live in London, you've been there! Did you mean something else?"]),
    ("I'm an only child and my brother is annoying", ["Wait, if you're an only child, who's your brother? Is he a cousin or a friend?"]),
    ("It's midnight and the sun is shining brightly here", ["Sunshine at midnight? Are you somewhere very far north in summer?"]),
    ("I hate chocolate. Chocolate is my favourite food", ["That's a bit confusing! Do you love chocolate or hate it?"]),
    ("I'm vegetarian and I had a bacon sandwich for lunch", ["Hmm, bacon isn't vegetarian! Was it a veggie bacon sandwich?"]),
    ("I can't swim but I swam ten lengths today", ["Ten lengths? But you also said you can't swim! Did you just learn today?"]),
    ("My cat barked at the postman", ["Your cat barked? That's unusual! Did you mean meowed, or is it a very special cat?"]),
]

# Things Boop might be asked that are simply unknown to a tiny model.
UNCERTAIN = [
    ("What's the population of Peru?", ["I'm not sure. I'm a small model and don't know many facts like that."]),
    ("Who won the World Cup in 1974?", ["I don't know, sorry. I don't have many facts like that."]),
    ("What's the square root of 7,391?", ["That's too hard for me, I'm afraid. A calculator would know!"]),
    ("Explain quantum physics", ["That's beyond me! I'm a tiny model. Something about very small things behaving strangely, I think."]),
    ("What's the meaning of life?", ["That's a big question! I don't know, but being kind seems like a good start."]),
    ("Write me some code", ["I'm not good at code, sorry. I'm a small chatty model. I can tell you a story instead!"]),
    ("Translate this into Japanese", ["I can't translate, sorry. I only really know a bit of English."]),
    ("Can you do my homework?", ["I'm not very good at homework, but I can try to help you think about it! What's it about?"]),
    ("Should I take this medicine?", ["Please ask a doctor or pharmacist. I'm a small AI and I don't know about medicine."]),
    ("Is this mushroom safe to eat?", ["Please don't eat it unless an expert says it's safe! I can't tell."]),
]
