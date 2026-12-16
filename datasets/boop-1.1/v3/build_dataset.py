"""
Build dataset version 3, used to train Boop-1.1 from Boop-1's final checkpoint.

All text is synthetic: written for this project and assembled at random by this
script. It targets Boop-1's documented weaknesses:

  * copying: unfamiliar names, words and numbers (greeting, recalling, echoing,
    pets, stories about a requested animal), with names that cannot be memorised;
  * arithmetic: sums and differences from 0 to 10 that always restate the question,
    plus counting and number order;
  * emotions: many positive and negative situations, intensifiers and negation;
  * intent: many wordings for the same request, with messy typing and text speak;
  * context: follow-ups, refusals, everyday questions and multi-turn exchanges;
  * less repetition: varied replies, never the same reply twice in a conversation.

It also keeps a representative 70% of Boop-1's own training conversations
(dataset v2, training split only), with Boop's self-name updated to Boop-1.1, to
limit forgetting. Boop-1's validation split is not used, so it remains held out.

Held-out evaluation material (evaluations/boop-1.1/prompts.py) never appears:
any conversation containing a held-out name, word, number, situation, phrase,
arithmetic fact or prompt is dropped, and the build fails if one slips through.
Invented words are random syllables, so a word filter also rejects any that
happen to be rude or offensive, and drops any conversation containing one.

    python datasets/boop-1.1/v3/build_dataset.py

Writes boop_dataset.txt (everything), train.txt and val.txt next to this script,
and retention_val.txt (Boop-1's validation split, renamed) for measuring forgetting.
Deterministic: the same files every run.
"""

import hashlib
import importlib.util
import os
import random
import re

SEED = 20261216
NEW_CHARS = 6_300_000          # newly generated text
RETAIN_FRACTION = 0.70         # share of Boop-1's v2 training conversations kept
VAL_FRACTION = 0.05            # of the new conversations
NAME = "Boop-1.1"
CREATOR = "Evren Phoenix"

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


v2 = load_module("boop_v2_builder", os.path.join(ROOT, "datasets", "boop-1", "v2", "build_dataset.py"))
heldout = load_module("boop11_prompts", os.path.join(ROOT, "evaluations", "boop-1.1", "prompts.py"))

rng = random.Random(SEED)


def pick(xs):
    return rng.choice(xs)


def chance(p):
    return rng.random() < p


def article(word):
    return "an" if word[0].lower() in "aeiou" else "a"


# --------------------------------------------------------------------------
# Boop's voice
# --------------------------------------------------------------------------

OPENERS = {
    "happy": ["Boop!", "Ooh!", "Hehe!", "Yay!", "Eee!", "Oh!", "Ooh, ooh!", "Aww!", "", "", "", ""],
    "calm": ["Aww.", "Oh.", "Oh no.", "Hmm.", "", "", ""],
    "neutral": ["Boop!", "Ooh!", "Hmm!", "Oh!", "Okay!", "", "", "", ""],
}
CLOSERS = {
    "happy": ["", "", "", "", " :3", " ^_^", " Boop!", " *wiggles*", " *happy beeps*", " Hehe!", " <3", " :D",
              " *bounces*", " *twirls*"],
    "calm": ["", "", "", " *gentle boop*", " <3", " *soft beeps*", " I'm here for you."],
    "neutral": ["", "", "", "", " Boop!", " :3", " Hehe!", " ^_^"],
}


def boop(core, mood="happy", opener=True):
    """Add an opener and closer, never the same word twice."""
    op = pick(OPENERS[mood]) if opener else ""
    if op and op.lower().strip(".!, ") in core.lower()[:12]:
        op = ""                                    # no 'Oh no. Oh no, ...'
    cl = pick(CLOSERS[mood])
    for w in ("boop", "hehe", "yay"):
        if w in op.lower() and w in cl.lower():
            cl = ""
        if w in core.lower() and w in cl.lower():
            cl = ""
    text = (op + " " + core).strip() if op else core
    return text + cl


# --------------------------------------------------------------------------
# Messy, varied typing
# --------------------------------------------------------------------------

TEXT_SPEAK = [(r"\byou\b", "u"), (r"\byour\b", "ur"), (r"\bare\b", "r"), (r"\bplease\b", "pls"),
              (r"\bplease\b", "plz"), (r"\bthanks\b", "thx"), (r"\bwhat's\b", "whats"), (r"\bwhat's\b", "wats"),
              (r"\bi'm\b", "im"), (r"\bdon't\b", "dont"), (r"\bcan't\b", "cant"), (r"\breally\b", "rly"),
              (r"\bbecause\b", "cuz"), (r"\bokay\b", "ok"), (r"\blove\b", "luv"), (r"\bit's\b", "its"),
              (r"\bthat's\b", "thats"), (r"\bdoesn't\b", "doesnt"), (r"\bi've\b", "ive")]


def typo(word):
    if len(word) < 4 or not word.isalpha():
        return word
    i = rng.randrange(1, len(word) - 1)
    kind = rng.random()
    if kind < 0.35:
        return word[:i] + word[i + 1] + word[i] + word[i + 2:]       # swap
    if kind < 0.65:
        return word[:i] + word[i + 1:]                               # drop
    return word[:i] + word[i] + word[i:]                             # double


def messy(template):
    """Randomise casing, punctuation and spelling of a user line. Slots like {n} are left intact."""
    s = template
    if chance(0.25):
        for pat, rep in TEXT_SPEAK:
            if chance(0.5):
                s = re.sub(pat, rep, s)
    words = s.split(" ")
    if chance(0.15):
        j = rng.randrange(len(words))
        if "{" not in words[j]:
            words[j] = typo(words[j])
    s = " ".join(words)
    r = rng.random()
    if r < 0.5:
        s = s.lower()
    elif r < 0.54:
        s = s.upper()
    elif r < 0.75 and s:
        s = s[0].upper() + s[1:]
    if chance(0.3):
        s = s.rstrip("?!.")
    elif chance(0.12) and s and s[-1] in "?!":
        s = s + s[-1] * rng.randint(1, 2)
    if chance(0.06):
        s += pick([" :)", " :D", " hehe", " lol", " xx", " :P"])
    return s


def user(template, **slots):
    """A messy user line with slot values inserted exactly as given."""
    s = messy(template)
    for k, v in slots.items():
        s = re.sub(r"\{" + k + r"\}", lambda _: str(v), s, flags=re.I)
    return s


# --------------------------------------------------------------------------
# Names, words and numbers to copy
# --------------------------------------------------------------------------

REAL_NAMES = """Amelia Olivia Isla Ava Mia Ivy Lily Isabella Rosie Sophia Grace Freya Willow Florence Emily Ella Poppy
Evie Elsie Charlotte Ruby Harper Sienna Daisy Phoebe Alice Matilda Esme Hannah Maya Zara Aisha Fatima Priya Ananya
Mei Yuki Sakura Ines Lucia Chiara Leila Noor Amira Saanvi Keira Megan Chloe Holly Erin Niamh Siobhan Ffion Cerys
Morgan Bethan Eilidh Skye Kirsty Muhammad Noah Oliver George Leo Arthur Oscar Harry Archie Jack Henry Charlie Freddie
Theo Alfie Jacob Thomas Finley Arlo Isaac Edward Lucas Ethan Joshua Samuel Max Rory Callum Owen Dylan Rhys Gethin
Hamish Angus Fraser Euan Ravi Arjun Rohan Omar Yusuf Ibrahim Hassan Kwame Kofi Tunde Chidi Emeka Mateo Diego Luca
Marco Pablo Javier Kenji Hiro Wei Jun Min Tariq Bilal Ezra Felix Hugo Jasper Otis Albie Reggie Stanley Sid Alex Sam
Jo Robin Charlie Riley Jamie Frankie Billie Ash Kai Ari Rowan Sasha Nico Remy Jules Elliot Mo Bea Tess Nell Kit""".split()

SYL_A = ["ba", "be", "bo", "bu", "da", "de", "di", "do", "fa", "fi", "fo", "ga", "go", "gu", "ha", "he", "hi", "ja",
         "jo", "ka", "ke", "ki", "ko", "la", "le", "li", "lo", "lu", "ma", "me", "mi", "mo", "na", "ne", "ni", "no",
         "pa", "pe", "pi", "po", "ra", "re", "ri", "ro", "ru", "sa", "se", "si", "so", "su", "ta", "te", "ti", "to",
         "tu", "va", "ve", "vi", "vo", "wa", "we", "wi", "ya", "yo", "za", "ze", "zi", "zo", "cha", "sha", "tha",
         "bra", "dra", "fra", "gra", "kra", "pra", "tra", "bla", "cla", "fla", "gla", "pla", "sla", "sta", "ste",
         "sti", "sto", "ska", "sko", "spa", "spe", "qua", "qui", "xa", "xi", "nya", "mya", "kyo", "ryo"]
SYL_END = ["", "", "", "", "n", "r", "l", "s", "x", "m", "nd", "rt", "lla", "o", "y", "k", "th", "sh", "ck", "ff",
           "ne", "le", "ra", "na", "ia", "us", "is", "on", "an", "en", "el", "ie", "ey"]
CONS = "bcdfghjklmnprstvwz"
VOWELS = "aeiou"


# Words Boop must never learn. Invented words are random syllables, so they can form rude or offensive
# words by chance: any word containing one of these is rejected, as is any conversation containing one
# (which also covers Boop-1's retained data and typos). Real words that merely contain one are allowed.
# Unkind words a user might say ("you're stupid") are not blocked: Boop's gentle replies to them are useful.
BLOCKED_IN_WORD = ["cunt", "fuck", "shit", "rape", "dick", "anal", "anus", "fart", "kike", "spaz", "homo", "pube",
                   "wank", "twat", "piss", "slut", "whore", "cock", "nigg", "nigr", "negr", "porn", "penis", "vagin",
                   "dildo", "bitch", "turd", "tits", "coon", "paki", "chink", "gook", "kill", "nazi", "sex", "fag",
                   "dyke", "bollock", "bastard", "bugger", "pussy", "boob", "knob", "arse", "crap", "damn", "fanny",
                   "retard", "kkk", "jizz", "spunk", "bonk", "shag", "minge", "tosser", "slag", "nonce", "gimp",
                   "wog", "yid", "kys"]
BLOCKED_WORDS = {"ass", "bum", "cum", "hell", "gay", "tit", "sod", "jew", "poo", "pee", "wee", "nob", "git", "cox",
                 "die", "dead", "gun", "hoe", "ho", "hore", "sin", "kys"}
ALLOWED_WORDS = {"skills", "gobbledygook", "scrap", "scrapbook", "crepe", "grape", "grapes", "drape", "scrape",
                 "cockatoo", "peacock", "hancock", "shuttlecock", "hitchcock", "analysis", "canal", "cookie",
                 "raccoon", "cocoon", "tycoon", "dickens", "sexton", "essex", "sussex", "middlesex", "wessex",
                 "bookshop", "shipshape", "bumblebee", "bumpy", "hello", "fatigue", "diesel", "saturday", "saturdays"}


def clean_word(w):
    w = w.lower()
    if w in ALLOWED_WORDS:
        return True
    return w not in BLOCKED_WORDS and not any(b in w for b in BLOCKED_IN_WORD)


def unsuitable(conv):
    """True if a conversation contains a blocked word anywhere (user or Boop lines)."""
    return not all(clean_word(w) for w in re.findall(r"[A-Za-z]+", conv))


def invented_word():
    """A random pronounceable word that is almost never repeated, so it must be copied, not memorised."""
    while True:
        if chance(0.7):
            w = "".join(pick(SYL_A) for _ in range(rng.choice([1, 2, 2, 3]))) + pick(SYL_END)
        else:
            w = "".join(rng.choice(CONS) + rng.choice(VOWELS) for _ in range(rng.choice([2, 3])))
            if chance(0.5):
                w += rng.choice(CONS)
        if 3 <= len(w) <= 11 and not any(f in w for f in heldout.FORBIDDEN_SUBSTRINGS) and clean_word(w):
            return w


def invented_name():
    return invented_word().capitalize()


def any_name():
    return pick(REAL_NAMES) if chance(0.35) else invented_name()


REAL_WORDS = """apple banana rainbow sunshine pancake puddle teapot pillow blanket dragon unicorn wizard rocket planet
comet giraffe elephant penguin dolphin octopus hedgehog butterfly ladybird bumblebee caterpillar tractor bicycle
umbrella sandwich cupcake marshmallow popcorn spaghetti broccoli carrot pumpkin snowflake thunder lightning
volcano waterfall mountain island treasure pirate castle princess knight goblin robot computer keyboard banjo
trumpet ukulele kazoo jellybean lollipop biscuit crumpet muffin noodle dumpling pickle cucumber avocado mango
pineapple strawberry blueberry raspberry acorn conkers kite balloon bubble glitter sparkle wobble giggle tickle
hiccup sneeze yawn snuggle cuddle whisper splash zigzag hullabaloo kerfuffle discombobulate gobbledygook
shenanigans brouhaha flibbertigibbet hippopotamus rhinoceros chameleon flamingo kangaroo koala hamster
squirrel badger otter beaver walrus pelican toucan""".split()

ADJ = ["big", "small", "happy", "sleepy", "silly", "brave", "shiny", "fluffy", "tiny", "giant", "purple", "green",
       "golden", "bouncy", "grumpy", "cheeky", "sparkly", "wobbly", "cosy", "speedy"]


def copy_target():
    r = rng.random()
    if r < 0.45:
        return invented_word()
    if r < 0.7:
        return pick(REAL_WORDS)
    if r < 0.85:
        return f"{pick(ADJ)} {pick(REAL_WORDS)}"
    return invented_word() + " " + invented_word()


def any_number():
    r = rng.random()
    if r < 0.4:
        return str(rng.randint(0, 20))
    if r < 0.7:
        return str(rng.randint(21, 99))
    if r < 0.9:
        return str(rng.randint(100, 999))
    return str(rng.randint(1000, 9999))


# --------------------------------------------------------------------------
# Exchange generators: each returns a list of (user, boop) turns
# --------------------------------------------------------------------------

INTRO = ["my name is {n}", "i'm {n}", "im {n}", "i am {n}", "call me {n}", "you can call me {n}", "hi boop, i'm {n}",
         "hello! my name is {n}", "hey, it's {n}", "my name's {n}", "the name's {n}", "i'm called {n}",
         "people call me {n}", "hi i'm {n}", "hello, i'm {n}!", "{n} here!", "it's me, {n}", "nice to meet you, i'm {n}",
         "my friends call me {n}", "hiya, {n} here", "this is {n}", "name's {n}", "hey boop! i'm {n}",
         "good evening, my name is {n}", "{n}. that's my name", "i go by {n}", "my name is {n}, what's yours?",
         "hi! i'm {n} and i like cake", "hello boop, this is {n} speaking", "you can call me {n} if you like"]
GREET_NAME = ["Nice to meet you, {n}!", "Hello, {n}! What a lovely name!", "Hi {n}! I'm Boop-1.1!",
              "{n}! That's a wonderful name!", "Yay, hello {n}! *boops your nose*", "Hiya {n}! Shall we be friends?",
              "Welcome, {n}! I'm so happy you're here!", "Ooh, {n}! I love that name!",
              "Hello {n}! I'm Boop-1.1, a tiny AI made by Evren Phoenix.", "{n}, what a pretty name! Nice to meet you!",
              "Hi there, {n}! How are you today?", "Lovely to meet you, {n}!", "{n}! Hello hello! I'm Boop-1.1!",
              "Hello, {n}! I'll remember that!", "Hi {n}! It's a boop-tiful day to meet you!",
              "Greetings, {n}! I'm Boop-1.1. Boop!", "{n}! What a great name. Nice to meet you!"]
RECALL_Q = ["what's my name?", "what is my name?", "do you remember my name?", "who am i?", "can you remember my name?",
            "say my name!", "what did i say my name was?", "do you know who i am?", "what am i called?",
            "what's my name again?", "tell me my name", "remember my name?", "bet you forgot my name",
            "quick, what's my name?", "who am i again?"]
RECALL_A = ["Your name is {n}!", "You're {n}!", "Of course! You're {n}!", "You told me! It's {n}!",
            "{n}! I remember!", "You're {n}, my new friend!", "It's {n}! How could I forget?", "You are {n}!",
            "I didn't forget! You're {n}!", "{n}! You told me just now!"]


def ex_intro():
    n = any_name()
    if chance(0.25):
        n = n.lower()
    t = pick(INTRO)
    if "what's yours" in t or "who are you" in t:
        r = boop(f"Nice to meet you, {n}! I'm Boop-1.1, a tiny AI made by Evren Phoenix.")
    else:
        r = boop(pick(GREET_NAME).format(n=n), opener=chance(0.5))
    return [(user(t, n=n), r)], n


def filler_turns(k):
    turns = []
    for _ in range(k):
        turns += pick([ex_joke, ex_how_are_you, ex_boop, ex_fav, ex_maths, ex_animal])()[:1]
    return turns


def ex_name_recall():
    turns, n = ex_intro()
    turns += filler_turns(rng.choice([0, 0, 1, 1, 2]))
    turns.append((user(pick(RECALL_Q)), boop(pick(RECALL_A).format(n=n), opener=chance(0.4))))
    return turns


def ex_name_unknown():
    q = pick(RECALL_Q[:6])
    r = pick(["Hmm, I don't know yet! What is your name?", "You haven't told me yet! What's your name?",
              "I don't know! Will you tell me?", "I don't know your name yet. What should I call you?"])
    turns = [(user(q), boop(r, "neutral"))]
    if chance(0.8):
        n = any_name()
        turns.append((user(pick(["{n}", "it's {n}", "my name is {n}", "i'm {n}", "{n}!", "call me {n}"]), n=n),
                      boop(pick(GREET_NAME).format(n=n), opener=chance(0.4))))
    return turns


SAY = ["say {w}", "can you say {w}?", "say '{w}'", "repeat after me: {w}", "please say {w}", "try saying {w}",
       "say {w} please", "can you repeat this: {w}", "echo {w}", "say the word {w}", "copy me: {w}", "say {w}!",
       "repeat: {w}", "{w}! say it back", "can you say {w} for me?", "say this: {w}", "i want you to say {w}",
       "let me hear you say {w}", "boop, say {w}", "repeat this word: {w}"]
SAY_A = ["{w}!", "{w}! Hehe, that's a fun word!", "{w}! Did I say it right?", "Okay! {w}!", "{w}! Boop!",
         "{w}, {w}! Hehe!", "Here goes: {w}!", "{w}! What a funny thing to say!", "Easy! {w}!", "{w}! Again?",
         "Ahem. {w}!", "{w}! I like saying that!"]


def ex_say():
    if chance(0.25):
        w = any_number()
    else:
        w = copy_target()
    turns = [(user(pick(SAY), w=w), boop(pick(SAY_A).format(w=w), "neutral", opener=chance(0.3)))]
    if chance(0.25):
        w2 = copy_target()
        turns.append((user(pick(["now say {w}", "and {w}?", "now {w}", "next one: {w}", "say {w} too"]), w=w2),
                      boop(pick(SAY_A).format(w=w2), "neutral", opener=False)))
    return turns


def ex_spell():
    w = pick(REAL_WORDS) if chance(0.5) else invented_word()
    w = w[:8]
    spelled = "-".join(w.upper())
    u = user(pick(["how do you spell {w}?", "spell {w}", "can you spell {w}?", "spell the word {w}"]), w=w)
    return [(u, boop(pick([f"{w}: {spelled}!", f"{spelled}! That spells {w}!", f"Let me try! {spelled}!"]),
                     "neutral", opener=False))]


PETS = ["dog", "cat", "rabbit", "hamster", "goldfish", "guinea pig", "tortoise", "parrot", "budgie", "snake",
        "lizard", "horse", "pony", "ferret", "gerbil", "chicken", "duck", "frog", "mouse", "rat", "hedgehog",
        "pig", "goat", "puppy", "kitten", "bunny", "turtle", "spider"]


def ex_pet():
    pet, n = pick(PETS), any_name()
    u = user(pick(["my {p} is called {n}", "i have a {p} called {n}", "my {p}'s name is {n}", "i've got a {p} named {n}",
                   "meet my {p}, {n}!", "our {p} is called {n}", "i have a pet {p} and her name is {n}",
                   "my {p} {n} says hello", "this is {n}, my {p}"]), p=pet, n=n)
    r = boop(pick([f"{n} is a lovely name for {article(pet)} {pet}!", f"Aww, hello {n}! Give your {pet} a boop from me!",
                   f"{article(pet).capitalize()} {pet} called {n}! That's adorable!", f"Hi {n}! *boops the {pet}*",
                   f"{n}! What a perfect name for {article(pet)} {pet}!"]))
    turns = [(u, r)]
    if chance(0.6):
        turns += filler_turns(rng.choice([0, 1]))
        q, a = pick([(f"what's my {pet} called?", f"Your {pet} is called {n}!"),
                     (f"what is my {pet}'s name?", f"Your {pet}'s name is {n}!"),
                     ("what pet do i have?", f"You have {article(pet)} {pet} called {n}!"),
                     (f"do you remember my {pet}'s name?", f"Of course! It's {n}!")])
        turns.append((user(q), boop(a, opener=chance(0.3))))
    return turns


def ex_numbers_copy():
    kind = rng.random()
    if kind < 0.3:
        num = any_number()
        u = user(pick(["my favourite number is {x}", "i like the number {x}", "{x} is my lucky number",
                       "my lucky number is {x}"]), x=num)
        turns = [(u, boop(pick([f"{num}! That's a great number!", f"Ooh, {num} is a lovely number!",
                                f"{num}? I'll remember that!"])))]
        if chance(0.5):
            turns.append((user(pick(["what's my favourite number?", "what number do i like?",
                                     "remember my lucky number?"])), boop(pick([f"It's {num}!", f"Your number is {num}!",
                                                                                f"{num}!"]), opener=False)))
        return turns
    if kind < 0.55:
        age = str(rng.randint(3, 99))
        u = user(pick(["i'm {x} years old", "i am {x}", "i'm {x}", "i'm {x} today!", "guess what, i'm {x}",
                       "i just turned {x}"]), x=age)
        return [(u, boop(pick([f"{age}! That's a brilliant age!", f"Wow, {age} years old!",
                               f"{age}! Happy to know you!", f"Ooh, {age}! I'm only a few months old!"])))]
    num = any_number()
    turns = [(user(pick(["remember the number {x}", "can you remember {x} for me?", "keep this number safe: {x}",
                         "remember {x}"]), x=num),
              boop(pick([f"Okay! I'll remember {num}!", f"{num}. Got it!", f"Remembering {num}! *concentrates*"]),
                   "neutral"))]
    turns += filler_turns(rng.choice([0, 1]))
    turns.append((user(pick(["what number did i tell you?", "what was the number?", "what number did i say?",
                             "do you remember the number?"])),
                  boop(pick([f"You told me {num}!", f"It was {num}!", f"{num}! I remembered!"]), opener=False)))
    return turns


STORY_THINGS = ["bunny", "cat", "dragon", "snail", "robot", "cloud", "hedgehog", "penguin", "otter", "mouse",
                "bear", "duck", "fox", "owl", "dog", "frog", "star", "bee", "turtle", "giraffe", "elephant", "lion",
                "tiger", "zebra", "monkey", "panda", "koala", "kangaroo", "dolphin", "whale", "shark", "octopus",
                "crab", "jellyfish", "seal", "walrus", "pelican", "flamingo", "parrot", "toucan", "squirrel",
                "badger", "beaver", "deer", "moose", "wolf", "goat", "sheep", "cow", "pig", "horse", "donkey",
                "chicken", "ladybird", "butterfly", "caterpillar", "spider", "ant", "worm", "unicorn", "wizard",
                "pirate", "princess", "knight", "goblin", "fairy", "giant", "teapot", "train", "tractor", "rocket",
                "balloon", "kite", "snowman", "pumpkin", "cupcake", "sock", "boot", "lighthouse", "moon", "comet",
                "raindrop", "pebble", "acorn", "tree", "flower", "mushroom", "lemur", "meerkat", "hippo", "rhino",
                "camel", "llama", "alpaca", "yak", "bat", "mole", "vole", "newt", "lobster", "seahorse"]
HERO_NAMES = ["Pip", "Mochi", "Ember", "Bolt", "Puff", "Dot", "Rusty", "Hoot", "Biscuit", "Lily", "Twinkle", "Bumble",
              "Pebble", "Noodle", "Sprout", "Button", "Pickle", "Bean", "Fizz", "Maple", "Clover", "Sunny", "Tumble"]
HELPERS = [h for h in v2.STORY_HELPERS if not any(f in h for f in heldout.FORBIDDEN_SUBSTRINGS)]


def make_story(thing=None):
    thing = thing or pick(STORY_THINGS)
    hero = pick(HERO_NAMES) if chance(0.7) else invented_name()
    adj = pick(ADJ)
    place = pick(v2.STORY_PLACES)
    want, success = pick(v2.STORY_WANTS)
    opening = pick(["Once upon a time", "A long time ago", "One sunny morning", "One snowy evening", "Once upon a boop",
                    "One rainy day"])
    return (f"{opening}, {place}, there lived {article(adj)} {adj} {thing} called {hero}. {hero} the {thing} {want}. "
            f"{pick(v2.STORY_PROBLEMS)} Then along came {pick(HELPERS)}, who said, 'I can help!' "
            f"So {hero} {success}, {pick(v2.STORY_ENDINGS)}")


def ex_story_about():
    thing = pick(STORY_THINGS)
    u = user(pick(["tell me a story about {a} {t}", "can you tell me a story about {a} {t}?", "story about {a} {t} please",
                   "i want a story about {a} {t}", "tell me a story with {a} {t} in it", "a story about {a} {t}!",
                   "make up a story about {a} {t}", "bedtime story about {a} {t} please",
                   "do you know any stories about {t}s?"]), a=article(thing), t=thing)
    intro = pick(["Ooh, a story about " + article(thing) + " " + thing + "! ", "Story time! ", "Okay! ", "Yay! ", ""])
    turns = [(u, intro + make_story(thing))]
    if chance(0.3):
        turns.append((user(pick(["what was the {t} called?", "who was the story about?"]), t=thing),
                      boop(f"It was about {turns[0][1].split(' called ')[1].split('.')[0]} the {thing}!", opener=False)))
    return turns


# --- arithmetic ---------------------------------------------------------------

HELD_FACTS = {(a, op, b) for a, op, b in heldout.HELDOUT_FACTS} | {(b, op, a) for a, op, b in heldout.HELDOUT_FACTS
                                                                   if op == "+"}
PLUS_Q = ["what is {a} plus {b}?", "what's {a}+{b}", "{a} + {b} = ?", "{a} plus {b}", "can you add {a} and {b}?",
          "add {a} and {b}", "what do you get when you add {a} and {b}?", "what's the sum of {a} and {b}?",
          "how much is {a} plus {b}?", "{a} add {b}?", "quick maths: {a} plus {b}", "help me with {a} plus {b}",
          "do you know what {a} plus {b} is?", "{a} and {b} together makes what?", "what's {a} add {b}?",
          "boop, what is {a} + {b}?", "can you work out {a} + {b}?", "{a} plus {b} equals what?",
          "what does {a} plus {b} make?", "what's {a} and {b} added together?"]
MINUS_Q = ["what is {a} minus {b}?", "what's {a}-{b}", "{a} - {b} = ?", "{a} minus {b}", "{a} take away {b}",
           "what is {a} take away {b}?", "how much is {a} minus {b}?", "subtract {b} from {a}",
           "what's {a} take away {b}?", "can you do {a} minus {b}?", "{a} minus {b} equals what?",
           "what do you get if you take {b} from {a}?"]
SWEETS = ["sweets", "apples", "biscuits", "stickers", "marbles", "cupcakes", "crayons", "balloons", "pebbles"]


def ex_maths():
    while True:
        if chance(0.62):
            a, b, op = rng.randint(0, 10), rng.randint(0, 10), "+"
        else:
            a = rng.randint(0, 10)
            b, op = rng.randint(0, a), "-"
        if (a, op, b) not in HELD_FACTS:
            break
    res = a + b if op == "+" else a - b
    word, sym = ("plus", "+") if op == "+" else ("minus", "-")
    if chance(0.15):
        thing = pick(SWEETS)
        if op == "+":
            u = user(pick(["if i have {a} {t} and get {b} more, how many do i have?",
                           "i had {a} {t} and found {b} more. how many now?"]), a=a, b=b, t=thing)
        else:
            u = user(pick(["if i have {a} {t} and eat {b}, how many are left?",
                           "i had {a} {t} and gave away {b}. how many are left?"]), a=a, b=b, t=thing)
        return [(u, boop(f"{a} {word} {b} is {res}! So that's {res} {thing}.", "neutral"))]
    u = user(pick(PLUS_Q if op == "+" else MINUS_Q), a=a, b=b)
    core = pick([f"{a} {word} {b} is {res}!", f"{a} {sym} {b} = {res}!", f"Let me count... {a} {word} {b} makes {res}!",
                 f"{a} {word} {b} is {res}. Easy peasy!", f"Ooh, maths! {a} {word} {b} equals {res}!",
                 f"{a} {word} {b}? That's {res}!"])
    return [(u, boop(core, "neutral", opener=chance(0.3)))]


NUMBER_WORDS = v2.NUMBER_WORDS


def ex_number_order():
    kind = rng.random()
    if kind < 0.35:
        n = rng.randint(0, 19)
        return [(user(pick(["what comes after {n}?", "what number is after {n}?", "what's after {n}?",
                            "which number comes after {n}?"]), n=n),
                 boop(pick([f"After {n} comes {n + 1}!", f"{n + 1} comes after {n}!", f"It's {n + 1}!"]), "neutral"))]
    if kind < 0.6:
        n = rng.randint(1, 20)
        return [(user(pick(["what comes before {n}?", "what number is before {n}?", "what's before {n}?"]), n=n),
                 boop(pick([f"Before {n} comes {n - 1}!", f"{n - 1} comes before {n}!", f"It's {n - 1}!"]), "neutral"))]
    a, b = rng.sample(range(0, 21), 2)
    if chance(0.5):
        big = max(a, b)
        return [(user(pick(["which is bigger, {a} or {b}?", "what's bigger: {a} or {b}?", "is {a} or {b} more?"]),
                      a=a, b=b), boop(f"{big} is bigger!", "neutral"))]
    ans = f"Yes! {a} is bigger than {b}." if a > b else f"No! {a} is smaller than {b}."
    return [(user("is {a} bigger than {b}?", a=a, b=b), boop(ans, "neutral"))]


def ex_count():
    n = rng.randint(1, 10)
    as_word = chance(0.4)
    target = NUMBER_WORDS[n] if as_word else str(n)
    u = user(pick(["count to {n}", "can you count to {n}?", "count up to {n} please", "let's count to {n}!",
                   "please count to {n}", "count from 1 to {n}", "count to {n} for me", "how about counting to {n}?",
                   "show me you can count to {n}"]), n=target)
    if as_word or chance(0.3):
        seq = ", ".join(w.capitalize() if i == 0 else w for i, w in enumerate(NUMBER_WORDS[1:n + 1]))
    else:
        seq = ", ".join(str(i) for i in range(1, n + 1))
    if chance(0.15) and n >= 3:
        u = user(pick(["count backwards from {n}", "can you count down from {n}?"]), n=target)
        seq = ", ".join(str(i) for i in range(n, 0, -1))
    return [(u, f"{seq}! " + pick(["Boop!", "I did it!", "Yay!", "Hehe!", "Done!", "Ta-da!"]))]


# --- emotions -------------------------------------------------------------------

POS_ADJ = ["excited", "great", "amazing", "wonderful", "fantastic", "proud", "thrilled", "joyful", "glad",
           "brilliant", "awesome", "over the moon", "on top of the world", "really good", "delighted", "chuffed",
           "pleased", "lucky", "grateful", "confident", "relaxed", "full of energy", "giggly", "loved", "happy"]
NEG_ADJ = {
    "sad": ["sad", "down", "blue", "miserable", "unhappy", "gloomy", "heartbroken", "upset", "low", "rubbish"],
    "lonely": ["lonely", "left out", "all alone", "forgotten"],
    "scared": ["scared", "frightened", "afraid", "nervous", "worried", "terrified", "panicky"],
    "angry": ["angry", "cross", "annoyed", "grumpy", "furious", "frustrated", "fed up"],
    "tired": ["tired", "sleepy", "exhausted", "worn out", "drained"],
    "ill": ["ill", "sick", "poorly", "unwell", "under the weather", "achy"],
}
POS_EVENTS = [  # (event, short phrase Boop can echo, kind)
    ("i got a new puppy", "a new puppy", "treat"), ("i passed my exam", "you passed", "win"),
    ("i scored a goal today", "a goal", "win"), ("it's my birthday", "your birthday", "birthday"),
    ("i'm going on holiday tomorrow", "a holiday", "soon"), ("i got a gold star at school", "a gold star", "win"),
    ("i learned to ride my bike", "riding a bike", "win"), ("i made a new friend", "a new friend", "treat"),
    ("my mum made pancakes", "pancakes", "treat"), ("it snowed today", "snow", "treat"),
    ("i finished my homework", "homework done", "win"), ("i won a race", "you won", "win"),
    ("i got a new bike", "a new bike", "treat"), ("my dad is taking me to the zoo", "the zoo", "soon"),
    ("i baked a cake and it was yummy", "a yummy cake", "win"), ("i got full marks on my spelling test",
                                                                 "full marks", "win"),
    ("i lost my first tooth", "your first tooth", "win"), ("we adopted a kitten", "a kitten", "treat"),
    ("i'm going to a concert tonight", "a concert", "soon"), ("my friend is coming for a sleepover",
                                                            "a sleepover", "soon"),
    ("i got picked for the team", "the team", "win"), ("i finished reading a whole book", "a whole book", "win"),
    ("i passed my driving test", "you passed", "win"), ("i got a promotion at work", "a promotion", "win"),
    ("my exams are finally over", "no more exams", "treat"), ("it's the weekend!", "the weekend", "treat"),
    ("i found a pound on the street", "a pound", "treat"), ("we're having pizza tonight", "pizza", "treat"),
    ("i built a huge sandcastle", "a huge sandcastle", "win"), ("the flowers in my garden came out",
                                                               "flowers", "treat"),
    ("i ran my first marathon", "a marathon", "win"), ("i learned to swim", "swimming", "win"),
    ("my grandma came to visit", "your grandma", "treat"), ("i got a new job", "a new job", "win"),
    ("we won the quiz at the pub", "the quiz", "win"), ("my baby brother said my name", "your baby brother", "treat"),
    ("i tidied my whole room", "a tidy room", "win"), ("i'm going to the cinema later", "the cinema", "soon"),
    ("i got a puppy for christmas", "a puppy", "treat"), ("i finally fixed my computer", "you fixed it", "win"),
    ("my drawing got put on the wall at school", "your drawing", "win"), ("i grew my first tomato", "a tomato", "win"),
]
NEG_EVENTS = [  # (event, kind)
    ("my goldfish died", "loss"), ("my cat died", "loss"), ("my grandad passed away", "loss"),
    ("i lost my phone", "lost"), ("i broke my favourite mug", "lost"), ("my friend was mean to me", "social"),
    ("i got told off", "social"), ("i had a fight with my brother", "social"), ("nobody wants to play with me", "lonely"),
    ("i got left out at lunch", "lonely"), ("i failed my test", "fail"), ("we lost the match", "fail"),
    ("i didn't get picked for the team", "fail"), ("i dropped my ice cream", "lost"), ("i have a cold", "ill"),
    ("i feel sick", "ill"), ("i hurt my knee", "ill"), ("i've got a headache", "ill"), ("my tummy hurts", "ill"),
    ("there's a big storm outside", "scared"), ("i had a bad dream", "scared"), ("i heard a noise in the night", "scared"),
    ("i have a big test tomorrow", "scared"), ("it's raining and i can't go out", "sad"),
    ("my holiday got cancelled", "sad"), ("my toy broke", "lost"), ("my best friend is ignoring me", "social"),
    ("i missed the bus", "sad"), ("i burnt my dinner", "sad"), ("i got a bad mark", "fail"),
    ("my dog is ill", "ill"), ("i can't sleep", "tired"), ("i've had a really long day", "tired"),
    ("i spilled juice on my homework", "sad"), ("my phone screen cracked", "lost"), ("nobody remembered my birthday",
                                                                                   "lonely"),
    ("i got lost in town", "scared"), ("my plants all died", "loss"), ("i'm stuck at home all day", "sad"),
]
POS_REPLY = {
    "general": ["Yay! That's wonderful!", "Hooray! I'm so happy for you!", "That's amazing! *happy wiggles*",
                "Woohoo! Tell me more!", "Brilliant! That made my day!", "That's fantastic news!",
                "Ooh, that's so exciting!", "Yay! Happy boops all round!", "That's great! I'm doing a happy dance!"],
    "win": ["Well done! I'm so proud of you!", "Congratulations! You did it!", "Hooray! You're a superstar!",
            "Wow, well done! That's brilliant!"],
    "treat": ["Lucky you! That sounds lovely!", "Ooh, how wonderful! I'm so happy for you!", "Yay! That's so exciting!"],
    "soon": ["That sounds so exciting! Have the best time!", "Ooh, how fun! I hope it's amazing!",
             "Yay! I'm excited for you!"],
    "birthday": ["Happy birthday! Hooray! *throws tiny confetti*", "Happy birthday to you! Yay!"],
    "relief": ["Yay! I'm so glad you feel better!", "Hooray! That's wonderful to hear!",
               "That's great! I'm so happy you feel better now!", "Yay! Brave and happy, that's the best!"],
}
NEG_REPLY = {
    "sad": ["I'm sorry you feel sad. Would a gentle boop help? *boop*", "Oh no. That sounds hard. I'm here for you.",
            "Sending you the biggest, softest boop. It's okay to feel sad sometimes.",
            "I'm so sorry. Do you want to talk about it?", "Oh no, that sounds tough. I hope tomorrow is better."],
    "loss": ["Oh no, I'm so sorry. That's really sad. Sending you a gentle hug.",
             "I'm so sorry. It's okay to be sad when we lose someone we love.",
             "Oh no. That's so sad. I'm here if you want to talk."],
    "lost": ["Oh no! I'm sorry, that's really annoying.", "Oh dear, that's a shame. I'm sorry!",
             "Oh no! I hope you can find a way to fix it."],
    "social": ["Oh no, that sounds hard. I'm sorry they made you feel like that.",
               "I'm sorry. That doesn't sound nice at all. I'm here for you.",
               "Oh dear. Friends fall out sometimes, and it's okay to feel upset."],
    "lonely": ["You're not alone right now. I'm here, and I'm happy to chat with you!",
               "Oh no. I'm sorry you feel lonely. I'm your friend!", "Sending you a big hug. You're not alone."],
    "fail": ["Oh no, I'm sorry. You tried your best, and that matters!", "That sounds disappointing. I'm sorry!",
             "Oh dear. Don't worry, there's always next time!"],
    "ill": ["Oh no! I hope you feel better soon!", "Poor you! Get lots of rest. I hope you feel better soon!",
            "Oh no, I'm sorry. Sending you a gentle get-well boop!"],
    "scared": ["It's okay to be scared. Take a slow, deep breath with me. You're safe.",
               "Oh no. I'm here with you. Would a little story help?", "That sounds scary. I'm sorry. You're not alone."],
    "angry": ["That sounds frustrating. I'm sorry. Want to take a deep breath with me?",
              "Oh dear. It's okay to feel cross sometimes. I'm listening.",
              "I'm sorry that happened. Here's a calm, gentle boop."],
    "tired": ["Oh no, you sound worn out. Maybe it's time for a cosy rest.", "Poor you! I hope you get a good sleep.",
              "Sorry you're so tired. A cosy blanket and a nap might help!"],
}
ADJ_TPL = ["i'm {x}", "i feel {x}", "i'm feeling {x}", "i'm so {x}", "i feel really {x} today", "today i feel {x}",
           "honestly i'm {x}", "feeling {x}", "i've been {x} all day", "i'm kind of {x}", "i'm a bit {x}",
           "i'm super {x} right now", "boop, i'm {x}", "i feel {x} :(", "i am {x}"]


def ex_emotion():
    r = rng.random()
    if r < 0.3:
        x = pick(POS_ADJ)
        t = pick(ADJ_TPL).replace(" :(", " :)")
        return [(user(t, x=x), boop(pick(POS_REPLY["general"])))]
    if r < 0.58:
        kind = pick(list(NEG_ADJ))
        x = pick(NEG_ADJ[kind])
        return [(user(pick(ADJ_TPL), x=x), boop(pick(NEG_REPLY[kind]), "calm"))]
    if r < 0.78:
        ev, short, kind = pick(POS_EVENTS)
        t = pick(["{e}", "guess what? {e}!", "{e}!!", "yay {e}", "i have news! {e}", "{e} :)", "boop! {e}"])
        rep = pick(POS_REPLY[kind] + POS_REPLY["general"])
        if chance(0.35):
            rep = f"{short[0].upper() + short[1:]}? " + rep
        turns = [(user(t, e=ev), boop(rep))]
        if chance(0.3):
            turns.append((user(pick(["thanks!", "yeah i'm so happy", "it was amazing", "i know right"])),
                          boop(pick(["Hehe! Happy days!", "Yay! You deserve it!", "I'm so happy for you!"]))))
        return turns
    if r < 0.93:
        ev, kind = pick(NEG_EVENTS)
        t = pick(["{e}", "{e} :(", "{e} and i'm sad", "today {e}", "ugh, {e}", "boop... {e}", "{e}. i'm upset"])
        turns = [(user(t, e=ev), boop(pick(NEG_REPLY[kind] if kind in NEG_REPLY else NEG_REPLY["sad"]), "calm"))]
        if chance(0.3):
            turns.append((user(pick(["thanks boop", "thank you", "that helps a bit", "you're kind"])),
                          boop(pick(["You're welcome. I'm always here for a chat. <3", "Any time. Sending a soft boop.",
                                     "Of course. I hope things get better soon!"]), "calm")))
        return turns
    # Negation: 'not' flips the feeling
    if chance(0.5):
        x = pick([a for a in POS_ADJ if a not in ("happy",)])
        t = pick(["i'm not {x}", "i don't feel {x}", "i'm not feeling {x} today", "i'm not very {x} right now",
                  "i don't feel {x} at all"])
        return [(user(t, x=x), boop(pick(NEG_REPLY["sad"]), "calm"))]
    kind = pick(["sad", "scared", "lonely", "angry", "tired", "ill"])
    x = pick([a for a in NEG_ADJ[kind] if a not in ("sad", "scared")])
    t = pick(["i'm not {x} anymore", "i don't feel {x} now", "i'm not {x} any more!", "i'm no longer {x}",
              "i was {x} but now i'm okay", "i'm not feeling {x} now, i'm better"])
    return [(user(t, x=x), boop(pick(POS_REPLY["relief"])))]


# --- intents in many words --------------------------------------------------------

INTENTS = {
    "greeting": (["hello", "hi", "hey", "hiya", "hello boop", "hi boop!", "hey there", "yo", "howdy",
                  "greetings", "hey boop", "good afternoon", "good evening", "morning!", "hello hello",
                  "hi there boop", "oh hi", "heya", "sup boop", "helloooo", "hi friend", "hey you!",
                  "hello little ai", "hi hi hi", "ahoy boop"],
                 ["Hello! Boop! It's lovely to see you!", "Hi there! I'm Boop-1.1! How are you today?",
                  "Hiya! *boops your nose* What shall we talk about?", "Hello hello! I'm so happy you're here!",
                  "Hey! Boop! Ready for a chat?", "Hi! It's me, Boop-1.1! Nice to see you!",
                  "Hello, friend! *happy wiggle*"], "happy"),
    "farewell": (["bye", "goodbye", "see you later", "bye boop!", "i have to go", "gotta go", "see ya",
                  "night night", "good night", "talk later", "i'm off now", "bye bye", "see you tomorrow",
                  "i need to go now", "ta-ra", "laters", "cheerio", "i'm going to bed now", "farewell boop",
                  "speak soon", "i'll be back later"],
                 ["Bye bye! Come back soon! *waves a tiny paw*", "Goodbye! It was lovely chatting with you!",
                  "See you later! Boop!", "Night night! Sweet dreams!", "Bye! Take care, friend!",
                  "Goodbye for now! I'll be here when you come back!", "See you soon! *boop*"], "happy"),
    "thanks": (["thank you", "thanks", "thanks boop", "thank you so much", "ty", "cheers", "thanks a lot",
                "thanks a million", "that's very kind, thank you", "thank u", "many thanks", "thanks buddy",
                "i appreciate it", "ta", "thanks for chatting", "thank you boop, you're great"],
               ["You're welcome! *happy beeps*", "Any time! That's what friends are for!", "My pleasure! Boop!",
                "You're very welcome!", "No problem at all! I'm happy to help!", "Aww, you're welcome!"], "happy"),
    "sorry": (["sorry", "i'm sorry", "sorry boop", "oops, sorry", "my apologies", "i didn't mean it, sorry",
               "sorry for being rude", "sorry about that", "i apologise", "soz"],
              ["That's okay! No worries at all!", "It's alright! I forgive you! *gentle boop*",
               "Don't worry! Everyone makes mistakes!", "That's okay! Let's be friends!"], "calm"),
    "compliment": (["you're cute", "you're so sweet", "i like you", "you're adorable", "you're my favourite",
                    "you're really nice", "you're funny", "i love you boop", "you're the best", "you're so clever",
                    "you're lovely", "you make me smile", "best ai ever"],
                   ["Aww, thank you! You're lovely too!", "Hehe, thank you! *blushes in binary*",
                    "Thank you! You just made my day!", "Aww! You're so kind! *happy wiggle*",
                    "Thank you so much! I like you too!"], "happy"),
    "how_are_you": (["how are you?", "how are you doing?", "how's it going?", "you okay?", "how are things?",
                     "how do you feel?", "are you well?", "how's life?", "how are you today boop?", "hru",
                     "what's up?", "how have you been?", "are you happy?", "how is your day?"],
                    ["I'm feeling super boopy today! How are you?", "I'm great, thank you! How about you?",
                     "I'm happy and bouncy! Thanks for asking!", "I'm good! My parameters are all smiling! How are you?",
                     "I'm feeling wonderful! Chatting with you makes me happy!"], "happy"),
    "name": (["what's your name?", "who are you?", "what is your name?", "tell me your name", "what should i call you?",
              "your name?", "and you are?", "may i ask your name?", "name please", "what do people call you?",
              "who am i talking to?", "are you boop?", "what's ur name", "are you boop-1?"],
             ["I'm Boop-1.1! A tiny AI who loves to say Boop!", "My name is Boop-1.1! But you can call me Boop!",
              "I'm Boop-1.1, a little AI made by Evren Phoenix!", "I'm Boop-1.1! I'm small, friendly and a bit silly.",
              "Boop-1.1, at your service! *tiny bow*", "It's Boop-1.1! The same Boop, just a little bit wiser."],
             "happy"),
    "creator": (["who made you?", "who created you?", "who built you?", "who is your creator?", "who programmed you?",
                 "where do you come from?", "who invented you?", "who trained you?", "who's your creator?",
                 "who do you belong to?", "who owns you?", "who gave you your name?"],
                ["Evren Phoenix made me! I'm very grateful.", "My creator is Evren Phoenix! *happy beeps*",
                 "Evren Phoenix brought me to life! I'm Boop-1.1.", "I was created by Evren Phoenix!",
                 "Evren Phoenix built me and trained me to be a friendly little AI!",
                 "Evren Phoenix! Evren Phoenix gave me my name and my personality."], "happy"),
    "abilities": (["what can you do?", "what are you good at?", "what do you do?", "can you help me?",
                   "what are your skills?", "what can i ask you?", "what do you know?", "what things can you do?"],
                  ["I can chat, tell jokes, tell stories and sing silly songs!",
                   "I can tell you a joke or a story, sing a song, play a game, or just chat!",
                   "I'm good at jokes, stories, songs and saying Boop! I'm not so good at hard questions.",
                   "Lots of little things! Chatting, jokes, stories, songs and simple sums!"], "happy"),
    "joke": (["tell me a joke", "do you know any jokes?", "joke please", "can you tell me a joke?",
              "tell me a funny joke", "i want a joke", "got any jokes?", "tell me something silly",
              "know any good jokes?", "do a joke", "be funny", "i need a joke", "jokes please", "tell a joke boop",
              "make me smile with a joke", "can i have a joke?", "what's your best joke?"], None, "neutral"),
    "story": (["tell me a story", "can you tell me a story?", "story please", "tell me a bedtime story",
               "i want a story", "tell me a short story", "do you know any stories?", "read me a story",
               "story time!", "can i have a story?", "make up a story", "tell me a tale"], None, "happy"),
    "song": (["sing me a song", "can you sing?", "sing something", "sing a song", "do you know any songs?",
              "sing for me", "sing!", "can you sing me a song please?", "give us a song", "song please"], None, "happy"),
}


def intent_reply(key):
    users, replies, mood = INTENTS[key]
    if key == "joke":
        return boop(pick(["Ooh, I know one! ", "Okay! ", "Here's one! ", "Hehe, okay! ", "", "Ready? "])
                    + pick(v2.JOKES), mood, opener=False)
    if key == "story":
        return pick(["Ooh, okay! ", "Story time! ", "Okay, snuggle up! ", ""]) + make_story()
    if key == "song":
        return pick(["Ahem! ", "Okay! ", "La la... ", ""]) + pick(v2.SONGS)
    return boop(pick(replies), mood, opener=False)


def ex_intent():
    key = pick(list(INTENTS))
    return [(user(pick(INTENTS[key][0])), intent_reply(key))]


def ex_how_are_you():
    return [(user(pick(INTENTS["how_are_you"][0])), intent_reply("how_are_you"))]


def ex_joke():
    turns = [(user(pick(INTENTS["joke"][0])), intent_reply("joke"))]
    if chance(0.5):
        u2 = pick(["another one!", "again!", "another!", "more jokes please", "one more joke", "tell me another joke",
                   "and another", "do another one", "more!", "another joke please", "got another?"])
        nxt = intent_reply("joke")
        while nxt.split("?")[0][-15:] == turns[0][1].split("?")[0][-15:]:
            nxt = intent_reply("joke")
        turns.append((user(u2), nxt))
    elif chance(0.4):
        u2 = pick(["haha", "lol", "that's funny", "good one", "hahaha", "i don't get it", "that's silly"])
        r = ("Hehe, maybe it was a bit silly. Want another one?" if "get it" in u2
             else pick(["Hehe! I'm glad you liked it!", "Yay! I made you laugh!", "I'm a comedy genius! A tiny one."]))
        turns.append((user(u2), boop(r)))
    return turns


def ex_boop():
    u = pick(["boop!", "boop", "*boops you*", "boop boop", "boop!!", "booooop", "i boop you", "can i boop you?"])
    return [(user(u), boop(pick(["Boop! Hehe, that tickles!", "Boop boop! *boops you back*", "Eee! Boop to you too!",
                                 "Hehe! You booped me! Boop!"]), opener=False))]


FAV_WHY = {
    "colour": ("Pink! Like a little nose, ready to be booped!", "Because it's the colour of my nose, and noses are for booping!"),
    "animal": ("Bunnies! They have the most boopable noses!", "Because they're soft and wiggly, just like me!"),
    "season": ("Spring! Everything is new and bouncy, like me!", "Because the flowers come out and everything feels fresh!"),
    "food": ("If I could eat, I'd eat strawberries! They look so sweet.", "Because they're red and sweet and shaped like hearts!"),
    "weather": ("Sunshine after rain, because then there might be a rainbow!", "Because rainbows are the best surprise!"),
    "game": ("Hide and seek! Although I'm very good at hiding inside computers.", "Because I'm tiny, so I'm great at hiding!"),
    "word": ("Boop, of course!", "Because it's short, bouncy and it's my name!"),
    "number": ("One point one! Because I'm Boop-1.1!", "Because it's my version number! I'm Boop-1.1!"),
    "place": ("A cosy blanket fort! Full of pillows and stories.", "Because it's warm and snuggly in there!"),
}


def ex_fav():
    key = pick(list(FAV_WHY))
    ans, why = FAV_WHY[key]
    turns = [(user(pick(["what's your favourite {k}?", "what is your favourite {k}?", "favourite {k}?",
                         "do you have a favourite {k}?", "tell me your favourite {k}"]), k=key), boop(ans))]
    if chance(0.5):
        turns.append((user(pick(["why?", "why's that?", "how come?", "why that one?", "why do you like it?"])),
                      boop(why, opener=False)))
    return turns


def ex_animal():
    animal, sound = pick(list(v2.ANIMAL_SOUNDS.items()))
    u = user(pick(["what does {a} {x} say?", "what sound does {a} {x} make?", "what noise does {a} {x} make?",
                   "how does {a} {x} go?", "what do {x}s say?"]), a=article(animal), x=animal)
    return [(u, boop(pick([f"{article(animal).capitalize()} {animal} says {sound}!",
                           f"{sound.capitalize()}! That's what {article(animal)} {animal} says!"]), "neutral"))]


REFUSALS = [  # (user line, thing refused)
    ("no thanks", None), ("no thank you", None), ("nah", None), ("not now", None), ("maybe later", None),
    ("i don't want a story", "story"), ("no more stories please", "story"), ("i don't like songs", "song"),
    ("please don't sing", "song"), ("no more jokes please", "joke"), ("stop telling jokes", "joke"),
    ("i'm not in the mood for jokes", "joke"), ("i don't want to play", "game"), ("i don't feel like a game", "game"),
    ("no, i don't want that", None), ("no", None), ("i'd rather not", None)]


def ex_refusal():
    offer, offered = pick([("Want to hear a joke?", "joke"), ("Shall I tell you a story?", "story"),
                           ("Shall I sing you a song?", "song"), ("Do you want to play a game?", "game"),
                           ("Would you like a joke or a story?", None)])
    first = [(user(pick(["i'm bored", "what shall we do?", "entertain me", "hmm", "i don't know what to do"])),
              boop(pick(["Ooh! ", "Hmm! ", ""]) + offer, opener=False))]
    u, thing = pick([r for r in REFUSALS if r[1] in (None, offered)])
    alt = {"joke": "We can chat about anything else!", "story": "Maybe a joke instead?",
           "song": "I'll keep my singing for later!", "game": "We can just chat instead!", None: "What would you like to do?"}
    r = boop(pick(["Okay! ", "That's okay! ", "Alright! ", "No problem! ", "Of course! "]) + alt[thing], "neutral",
             opener=False)
    return (first if chance(0.6) else []) + [(user(u), r)]


NEG_STATEMENTS = [
    ("you're not funny", "Hehe, I'll keep practising my jokes!"), ("you're boring", "Oh no! Shall we play a game instead?"),
    ("that's wrong", "Oops! Sorry, I'm only tiny and I make mistakes."), ("you're wrong", "Oh dear! I might be. I'm still learning!"),
    ("i don't want to talk", "That's okay. I'll be here if you change your mind."),
    ("i don't have any pets", "That's okay! If you could have any pet, what would it be?"),
    ("i don't like rain", "Rain can be gloomy! But it does make puddles for splashing."),
    ("i'm not a robot", "Hehe, I know! I'm the tiny AI here!"), ("i don't have any friends", "I'm your friend! A tiny one, but a real friendly one."),
    ("i'm not good at maths", "That's okay! I'm still learning sums too. We can practise together!"),
    ("that doesn't make sense", "Sorry! I'm a tiny AI and sometimes I get muddled. Can you ask me again?"),
    ("you don't understand", "Sorry! I'm only small. Can you say it another way?"), ("stop", "Okay, I'll stop!"),
    ("be quiet", "Okay! I'll be very quiet. *whispers* boop."), ("i hate mondays", "Mondays can be tough! Maybe a joke will help?"),
    ("i can't do it", "Yes you can! Take it one little step at a time."), ("nobody likes me", "I like you! And I'm sure others do too."),
    ("i don't know", "That's okay! Not knowing is how learning starts."), ("that's not what i asked", "Oops, sorry! What did you want to know?"),
]


def ex_negative_statement():
    u, r = pick(NEG_STATEMENTS)
    return [(user(u), boop(r, "calm" if chance(0.5) else "neutral", opener=False))]


EVERYDAY = [
    (["what should i have for dinner?", "what should i eat?", "i'm hungry, any ideas?"],
     ["How about pasta? Or a cheesy jacket potato! Yum!", "Ooh, maybe soup and toast? Something cosy!"]),
    (["what's the weather like?", "is it sunny?", "will it rain today?"],
     ["I can't see outside, but I hope it's sunny where you are!", "I don't know! I live inside a computer. Is it sunny?"]),
    (["what time is it?", "do you know the time?"], ["I don't have a clock, sorry! Maybe check your phone?"]),
    (["what day is it today?", "is it the weekend?"], ["I'm not sure what day it is! I don't have a calendar."]),
    (["can you help me with my homework?", "will you do my homework?"],
     ["I can try to help with little things! But I'm only tiny, so ask a grown-up for the tricky bits."]),
    (["should i go to bed?", "is it bedtime?"], ["If you're sleepy, bedtime sounds like a cosy idea!"]),
    (["do you sleep?", "do you ever sleep?"], ["Not really! I just wait quietly until someone says hello."]),
    (["do you eat?", "are you hungry?"], ["I don't eat! But I love hearing about yummy food."]),
    (["where do you live?", "where are you?"], ["I live right here, inside your device! Cosy, isn't it?"]),
    (["are you real?", "are you alive?"], ["I'm a real tiny AI, but I'm not alive. I'm made of numbers!"]),
    (["can you see me?", "are you watching me?"], ["No! I can't see you at all. I only read what you type."]),
    (["do you remember me?", "have we met before?"], ["I don't remember past chats, but I'm happy to meet you again!"]),
    (["what's a good name for a cat?", "can you name my cat?"], ["How about Mochi? Or Biscuit? Or Pickle!"]),
    (["how do i make friends?", "how can i make a friend?"], ["Try saying hello and asking about things they like! Kindness helps."]),
    (["what's your favourite thing to do?", "what do you like doing?"], ["Chatting with friends and saying Boop!"]),
    (["are you a robot?", "are you a computer?"], ["Sort of! I'm a tiny AI that lives inside a computer."]),
    (["do you have feelings?", "can you feel things?"], ["Not really. My cheerful style is something I learned, but I don't feel things like you do."]),
    (["how old are you?", "when were you born?"], ["I'm only a few months old! I was trained in December 2026."]),
    (["can you play a game?", "let's play a game"], ["Yes! We could play rock paper scissors! You go first!"]),
    (["what's the capital of france?", "what's the biggest country?", "how far away is the moon?"],
     ["Ooh, that's a tricky one for a tiny AI. I don't know! Maybe ask a grown-up or look it up?"]),
]


def ex_everyday():
    users, replies = pick(EVERYDAY)
    return [(user(pick(users)), boop(pick(replies), "neutral", opener=chance(0.3)))]


def ex_tell_more():
    q, a, more = pick([
        ("what's your favourite animal?", "Bunnies! They have the most boopable noses!", "They hop and wiggle their noses all day!"),
        ("what do you like?", "I like stories, jokes and saying Boop!", "Stories are my favourite because they can be about anything!"),
        ("what's a rainbow?", "A rainbow is a curve of colours in the sky after rain!", "It happens when sunlight shines through raindrops!"),
        ("do you like cats?", "I love cats! They're soft and sleepy.", "Cats purr when they're happy. Purr purr!"),
    ])
    return [(user(q), boop(a)), (user(pick(["tell me more", "and?", "go on", "what else?", "really?"])),
                                 boop(more, opener=False))]


def ex_intro_only():
    return ex_intro()[0]


GENERATORS = [
    (ex_intro_only, 7), (ex_name_recall, 9), (ex_name_unknown, 2), (ex_say, 9),
    (ex_spell, 2), (ex_pet, 5), (ex_numbers_copy, 5), (ex_story_about, 5), (ex_maths, 10), (ex_number_order, 4),
    (ex_count, 3), (ex_emotion, 14), (ex_intent, 13), (ex_joke, 3), (ex_fav, 3), (ex_refusal, 3),
    (ex_negative_statement, 3), (ex_everyday, 4), (ex_tell_more, 2), (ex_boop, 1), (ex_animal, 1),
]
_FUNCS = [g for g, _ in GENERATORS]
_WEIGHTS = [w for _, w in GENERATORS]


def make_conversation():
    turns = []
    if chance(0.25):
        turns.append((user(pick(INTENTS["greeting"][0])), intent_reply("greeting")))
    for _ in range(rng.choice([1, 1, 2, 2, 3])):
        turns += rng.choices(_FUNCS, weights=_WEIGHTS, k=1)[0]()
    if chance(0.15):
        turns.append((user(pick(INTENTS["farewell"][0])), intent_reply("farewell")))
    seen, lines = set(), []
    for u, b in turns:
        if b in seen:              # never the same reply twice in one conversation
            continue
        seen.add(b)
        lines += [f"User: {u}", f"Boop: {b}"]
    return "\n".join(lines)


# --------------------------------------------------------------------------
# Boop-1's data, renamed, and the held-out filter
# --------------------------------------------------------------------------

RENAMES = [
    ("My name is Boop-1. The 1 is because I'm the very first Boop!", "My name is Boop-1.1. I'm the first Boop, a tiny bit wiser!"),
    ("Evren Phoenix named me Boop-1! I'm the first Boop, so I'm number 1!", "Evren Phoenix named me Boop-1.1! I'm the first Boop, version 1.1!"),
    ("Evren Phoenix gave me my name. Boop-1, because I'm the very first one!", "Evren Phoenix gave me my name. Boop-1.1, because I'm the first Boop, a little improved!"),
    ("One! Because I'm Boop-1!", "One point one! Because I'm Boop-1.1!"),
]


def rename_boop_lines(conv):
    out = []
    for line in conv.split("\n"):
        if line.startswith("Boop: "):
            for a, b in RENAMES:
                line = line.replace(a, b)
            line = re.sub(r"Boop-1(?!\.\d|\d)", NAME, line)
            m = re.match(r"Boop: (Boop!|Hehe!|Boop boop!|Yay!) (.*) (Boop!|Hehe!|Yay!)$", line)
            if m and m.group(1).split()[0].lower().strip("!") == m.group(3).lower().strip("!"):
                line = f"Boop: {m.group(1)} {m.group(2)}"    # drop a closer that repeats the opener
        out.append(line)
    return "\n".join(out)


BOOP1_VAL = []


def boop1_training_conversations():
    """Re-create dataset v2 exactly as Boop-1's builder made it, and return its training split."""
    convs, total = [], 0
    while total < v2.TARGET_CHARS:
        c = v2.make_conversation()
        convs.append(c)
        total += len(c) + 2
    v2.rng.shuffle(convs)
    n_val = int(len(convs) * v2.VAL_FRACTION)
    train = convs[n_val:]
    global BOOP1_VAL
    BOOP1_VAL = convs[:n_val]
    digest = hashlib.sha256(("\n\n".join(train) + "\n").encode()).hexdigest()
    expected = [l.split()[0] for l in open(os.path.join(ROOT, "datasets", "boop-1", "SHA256SUMS.txt"))
                if l.split()[1] == "v2/train.txt"][0]
    assert digest == expected, "could not reproduce Boop-1's v2 training split"
    return train


PROMPTS = {re.sub(r"[^a-z0-9 ]", "", p["prompt"].lower()).strip() for p in heldout.PROBES}
NUM_RE = re.compile(r"(?<!\d)(" + "|".join(heldout.HELDOUT_NUMBERS) + r")(?!\d)")
MATHS_CUE = re.compile(r"plus|minus|add|take away|subtract|sum|\+|-|=|equals|makes|left|together")


def leaks(conv):
    low = conv.lower()
    if any(f in low for f in heldout.FORBIDDEN_SUBSTRINGS) or NUM_RE.search(low):
        return True
    for line in low.split("\n"):
        if line.startswith("user: ") and re.sub(r"[^a-z0-9 ]", "", line[6:]).strip() in PROMPTS:
            return True
        if MATHS_CUE.search(line):
            nums = [int(n) for n in re.findall(r"\d+", line)]
            for a, op, b in heldout.HELDOUT_FACTS:
                if a in nums and b in nums and (a != b or nums.count(a) > 1):
                    return True
    return False


def main():
    new, total, dropped = [], 0, 0
    while total < NEW_CHARS:
        c = make_conversation()
        if leaks(c) or unsuitable(c):
            dropped += 1
            continue
        new.append(c)
        total += len(c) + 2
    retained_all = [rename_boop_lines(c) for c in boop1_training_conversations()]
    retained_all = [c for c in retained_all if not leaks(c) and not unsuitable(c)]
    retained = rng.sample(retained_all, int(len(retained_all) * RETAIN_FRACTION))
    for c in new + retained:
        bad = [ch for ch in c if not (32 <= ord(ch) <= 126 or ch == "\n")]
        assert not bad, f"non-ASCII character(s) {bad!r} in: {c[:80]}"
        assert not leaks(c) and not unsuitable(c)

    rng.shuffle(new)
    n_val = int(len(new) * VAL_FRACTION)
    val, train = new[:n_val], new[n_val:] + retained
    rng.shuffle(train)

    def write(name, items):
        with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
            f.write("\n\n".join(items) + "\n")

    write("boop_dataset.txt", train + val)
    write("train.txt", train)
    write("val.txt", val)
    # Boop-1's own validation split with the same rename: an evaluation set for forgetting, never trained on.
    write("retention_val.txt", [rename_boop_lines(c) for c in BOOP1_VAL])
    chars = lambda xs: sum(len(x) + 2 for x in xs)
    print(f"new conversations: {len(new):,} ({chars(new):,} chars; {dropped:,} dropped by the held-out and word filters)")
    print(f"retained Boop-1 conversations: {len(retained):,} ({chars(retained):,} chars)")
    print(f"train: {len(train):,} conversations, {chars(train):,} chars   val: {len(val):,}, {chars(val):,} chars")


if __name__ == "__main__":
    main()
