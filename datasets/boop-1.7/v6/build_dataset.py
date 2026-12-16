"""Build Boop-1.7's dialogue dataset v6 deterministically.

Written by Claude Code for Evren Phoenix's Boop project (MIT). Every line is generated from the
hand-written material in content/ by code in this file; no external model or service is used.

Each conversation is a sequence of *episodes*. An episode is one to three exchanges with a purpose
(introduce a name, share a feeling, recall a pet's name, ask for a sum...). Episodes read and write a
conversation state, so later turns can depend on earlier ones: Boop recalls the user's name after
unrelated chat, notices a contradiction, keeps a corrected name, and says so when it was never told.

Splits: every content item (name, event, phrasing, number pair, topic...) belongs to train, dev or
test by a hash of its text (content/split.py). Training conversations use only train items. The
validation text and the development probes use dev items, so validation loss and checkpoint choice
measure generalisation, and the final test probes use test items, which nothing else reads.

    python datasets/boop-1.7/v6/build_dataset.py --out OUT [--conversations 400000]

writes OUT/train.txt, OUT/val.txt, OUT/dev_probes.jsonl, OUT/test_probes.jsonl and OUT/stats.json.
"""

import argparse
import hashlib
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from content import creative, emotions, knowledge, memory, names, reasoning, social  # noqa: E402
from content.split import DEV, TEST, TRAIN, partition  # noqa: E402

SEED = 17062026


# ------------------------------------------------------------------ pools per split
def build_pools():
    P = {}

    def part(ns, items, key=lambda x: x):
        P[ns] = partition(ns, items, key)

    real = [n for n in names.all_real_names() if n not in names.RESERVED]
    part("name_real", real)
    part("name_inv", names.invented_names(1500, SEED))
    part("pet_name", memory.PET_NAMES)
    part("intro", NAME_INTRO)
    part("recall_q", NAME_RECALL_Q)
    part("correct", NAME_CORRECT)
    for g in emotions.EMOTIONS:
        part(f"event:{g}", emotions.EMOTIONS[g]["events"], key=lambda e: e[0])
        part(f"word:{g}", emotions.EMOTIONS[g]["words"])
    part("direct", emotions.DIRECT)
    for k, (qs, _) in social.IDENTITY.items():
        part(f"id:{k}", qs)
    for k, (qs, _) in social.SOCIAL.items():
        part(f"so:{k}", qs)
    part("sarcasm", social.SARCASM, key=lambda x: x[0])
    part("teasing", social.TEASING, key=lambda x: x[0])
    part("facts", knowledge.FACTS, key=lambda f: f[0][0])
    part("unknowable", reasoning.UNKNOWABLE, key=lambda x: x[0])
    part("inconsistent", reasoning.INCONSISTENT, key=lambda x: x[0])
    part("uncertain", reasoning.UNCERTAIN, key=lambda x: x[0])
    part("arith", reasoning.operand_pairs(), key=reasoning.pair_key)
    part("nonsense", reasoning.NONSENSE)
    for k, v in memory.THINGS.items():
        part(f"thing:{k}", v)
    part("like_t", memory.LIKE)
    part("dislike_t", memory.DISLIKE)
    part("ask_like_t", memory.ASK_LIKE)
    part("place", memory.PLACES)
    part("job", memory.JOBS)
    part("jokes", creative.JOKES)
    part("song_topic", list(creative.SONG_TOPICS))
    part("story_topic", list(creative.STORY_TOPICS))
    part("copy_q", reasoning.COPY_Q)
    part("code_tell", reasoning.CODE_TELL)
    for k in memory.FAVOURITES:
        part(f"fav:{k}", memory.FAVOURITES[k])
    return P


def pool(P, ns, split):
    """Items for a split; dev and test fall back to train items only where a list is too short to split."""
    items = P[ns][split]
    return items if items else P[ns][TRAIN]


# ------------------------------------------------------------------ phrasings owned by this file
NAME_INTRO = ["My name is {n}", "My name is {n}.", "My name's {n}", "I'm {n}", "I'm {n}!", "I am {n}", "Call me {n}",
              "{n} here!", "It's {n}", "Hi, I'm {n}", "Hello! My name is {n}", "Hey Boop, I'm {n}", "The name's {n}",
              "You can call me {n}", "People call me {n}", "My friends call me {n}", "hi im {n}", "my name is {n}",
              "I'm called {n}", "Hiya, {n} here", "Nice to meet you, I'm {n}", "Hello Boop, my name's {n}",
              "Let me introduce myself: I'm {n}", "Name's {n}", "Hi Boop! It's me, {n}", "I go by {n}",
              "Everyone calls me {n}", "Just call me {n}", "Hello, I'm {n}. Who are you?", "I'm {n}, nice to meet you"]
NAME_ACK = ["Nice to meet you, {n}!", "Hello {n}! I'm Boop.", "Hi {n}! What a lovely name.", "{n}! Lovely to meet you.",
            "Hello, {n}! Boop!", "Hi {n}! How are you today?", "Nice to meet you, {n}. I'm Boop!", "{n}, what a great name!",
            "Hello {n}! It's nice to meet you."]
NAME_RECALL_Q = ["What's my name?", "Do you remember my name?", "Who am I?", "What did I say my name was?", "Say my name",
                 "What do you call me?", "whats my name", "Can you remember who I am?", "Do you know my name?",
                 "What am I called?", "Remind me, what's my name?", "Tell me my name", "Who are you talking to?",
                 "Do you still remember my name?", "What name did I give you?"]
NAME_RECALL = ["Your name is {n}!", "You're {n}!", "You told me your name is {n}.", "It's {n}!", "{n}! I remember.",
               "You're {n}. I haven't forgotten!"]
NAME_UNKNOWN = ["You haven't told me your name yet! What's your name?", "I don't know yet. What's your name?",
                "Hmm, you haven't said! What should I call you?"]
NAME_CORRECT = ["Actually, it's {m}", "No, my name is {m}", "Sorry, I meant {m}", "Oops, I spelt it wrong. It's {m}",
                "Call me {m} instead", "Actually I prefer {m}", "No no, it's {m}", "I typed it wrong, my name is {m}",
                "Wait, it's {m} not {n}", "It's {m}, not {n}"]
NAME_CORRECT_ACK = ["Oops, sorry {m}!", "Got it, {m}!", "Okay, {m} it is!", "Sorry about that, {m}.", "Thanks for telling me, {m}!"]
BOOP_RENAME = ["Your name is {m}", "Your name is {m} now", "I'm going to call you {m}", "You're {m}"]
BOOP_RENAME_ACK = ["My name is actually Boop! But you can call me {m} if you like.", "Hehe, I'm Boop! {m} is a nice name though.",
                   "I'm Boop really, but {m} sounds fun!"]
SAME_NAME = ["You're {n}! We have the same name!", "{n}? That's my name too! Hello, fellow {n}!",
             "No way, we have the same name! Hello {n}!"]
CREATOR_NAME = ["{n}! That's the name of my creator, Evren Phoenix! Nice to meet you.",
                "Evren! My creator is called Evren too! Hello!"]

ELABORATE = {
    "positive": [("It's been such a good day", ["I'm so glad! Days like that are the best."]),
                 ("Thanks Boop!", ["You're welcome! I'm happy for you."]),
                 ("I can't stop smiling", ["Hehe, that's lovely. Your smile is contagious!"])],
    "negative": [("It's been a really long week", ["That sounds exhausting. I hope you get some rest this weekend."]),
                 ("I don't really want to talk about it", ["That's okay. I'm here if you change your mind."]),
                 ("Thanks for listening", ["Of course. I'm always happy to listen."]),
                 ("I just feel a bit better saying it", ["I'm glad saying it helped a little. You're not alone."]),
                 ("Can you cheer me up?", ["I'll try! Here's a joke: what do you call a sleeping dinosaur? A dino-snore! I hope that helped a tiny bit."])],
    "neutral": [("Yeah", ["Okay! What would you like to do?"]), ("Maybe", ["No rush! I'm here."])],
}
FEEL_RECALL_Q = ["How did I say I was feeling?", "Do you remember how I feel?", "What mood did I say I was in?",
                 "How am I feeling, do you remember?"]
FEEL_RECALL = ["You said you were feeling {w}.", "You told me you're {w}.", "You said {w}. How are you now?"]
CONTRADICT = ["Oh! Earlier you said you liked {x}. Have you changed your mind?",
              "Wait, I thought you liked {x}! Did something change?"]
CONTRADICT_REV = ["Oh! Earlier you said you didn't like {x}. Have you changed your mind?",
                  "Really? I thought you didn't like {x}! What changed?"]
CHALLENGE = ["Are you sure?", "Really?", "Is that right?", "Are you certain?", "Double check that"]
CHALLENGE_ACK = ["Yes, I'm sure. {a} {op} {b} = {c}.", "Yes! {a} {op} {b} is {c}.", "I think so: {a} {op} {b} = {c}."]
CODE_ACK = ["Got it! I'll remember {s}.", "Okay, {s}. I'll keep it in mind!", "Noted: {s}.", "{s}. Got it!"]
NUMBER_WORDS = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven",
                "8": "eight", "9": "nine", "10": "ten"}


# ------------------------------------------------------------------ helpers
def cap(s):
    return s[:1].upper() + s[1:]


def fmt(s, **kw):
    out = s.format(**kw)
    return out


SLANG = [(r"\byou\b", "u"), (r"\byour\b", "ur"), (r"\bplease\b", "pls"), (r"\bwhat\b", "wat"), (r"\bdon't\b", "dont"),
         (r"\bI'm\b", "im"), (r"\bare\b", "r"), (r"\bthanks\b", "thx")]


def noisy(rng, text, protect=()):
    """Informal variations: lower case, dropped end punctuation, text-speak, a swapped letter. Never inside protected strings."""
    r = rng.random()
    if r < 0.55 or any(len(p) > 0 and p not in text for p in protect):
        return text
    held = {}
    for i, p in enumerate(protect):
        if p:
            key = f"\x00{i}\x00"
            text = text.replace(p, key)
            held[key] = p
    if r < 0.75:
        text = text.lower() if not held else re.sub(r"[A-Z]", lambda m: m.group(0).lower(), text)
    elif r < 0.85:
        text = text.rstrip(".!?")
    elif r < 0.93:
        for pat, rep in rng.sample(SLANG, 3):
            text = re.sub(pat, rep, text, flags=re.I)
    else:
        words = text.split(" ")
        idx = [i for i, w in enumerate(words) if len(w) > 4 and w.isalpha()]
        if idx:
            i = rng.choice(idx)
            w = words[i]
            j = rng.randrange(1, len(w) - 2)
            words[i] = w[:j] + w[j + 1] + w[j] + w[j + 2:]
            text = " ".join(words)
    for k, p in held.items():
        text = text.replace(k.lower(), p).replace(k, p)
    return text


class State:
    def __init__(self):
        self.name = None
        self.likes = {}
        self.favs = {}
        self.pets = []
        self.rels = {}
        self.place = None
        self.age = None
        self.job = None
        self.code = None
        self.feeling = None
        self.story_subject = None
        self.turns = 0


# ------------------------------------------------------------------ episodes
class Builder:
    def __init__(self, P, split, rng):
        self.P, self.split, self.rng = P, split, rng

    def pick(self, ns):
        if ns == "name":  # about two real names for every invented one
            ns = "name_real" if self.rng.random() < 0.65 else "name_inv"
        return self.rng.choice(pool(self.P, ns, self.split))

    def addr(self, st, text, p=0.15):
        """Sometimes address the user by name."""
        if st.name and self.rng.random() < p and not text.startswith(st.name):
            if self.rng.random() < 0.5:
                return f"{text.rstrip('!.?')}, {st.name}{text[-1] if text[-1] in '!.?' else '!'}"
            return text
        return text

    # -- names
    def ep_intro(self, st):
        n = self.pick("name")
        r = self.rng.random()
        if r < 0.02:
            n = "Boop"
        elif r < 0.035:
            n = "Evren"
        tmpl = self.pick("intro")
        user = noisy(self.rng, fmt(tmpl, n=n), protect=(n,))
        if n == "Boop":
            boop = self.rng.choice(SAME_NAME).format(n=n)
        elif n == "Evren":
            boop = self.rng.choice(CREATOR_NAME).format(n=n)
        else:
            boop = self.rng.choice(NAME_ACK).format(n=n)
        if "Who are you?" in user:
            boop = f"Nice to meet you, {n}! I'm Boop, a little AI made by Evren Phoenix."
        st.name = n
        return [(user, boop)]

    def ep_recall_name(self, st):
        q = noisy(self.rng, self.pick("recall_q"))
        if st.name:
            if q.lower().startswith("who are you talking"):
                return [(q, f"I'm talking to you, {st.name}!")]
            return [(q, self.rng.choice(NAME_RECALL).format(n=st.name))]
        return [(q, self.rng.choice(NAME_UNKNOWN))]

    def ep_correct_name(self, st):
        if not st.name:
            return self.ep_intro(st)
        m = self.pick("name")
        while m == st.name:
            m = self.pick("name")
        user = self.pick("correct").format(m=m, n=st.name)
        out = [(user, self.rng.choice(NAME_CORRECT_ACK).format(m=m))]
        st.name = m
        return out

    def ep_rename_boop(self, st):
        m = self.pick("name")
        user = self.rng.choice(BOOP_RENAME).format(m=m)
        out = [(user, self.rng.choice(BOOP_RENAME_ACK).format(m=m))]
        if self.rng.random() < 0.6:
            q = self.pick("id:name")
            out.append((q, self.rng.choice(["I'm Boop!", "My name is Boop!", f"I'm Boop! You called me {m}, though. Hehe."])))
        return out

    def ep_spell_name(self, st):
        if not st.name or not st.name.isalpha():
            return self.ep_intro(st)
        q = self.rng.choice(reasoning.SPELL_Q)
        sp = reasoning.spelled(st.name)
        return [(q, self.rng.choice(["{sp}.", "It's {sp}.", "{n} is spelt {sp}."]).format(sp=sp, n=st.name))]

    # -- feelings
    def ep_feeling(self, st):
        g = self.rng.choice(list(emotions.EMOTIONS))
        E = emotions.EMOTIONS[g]
        r = self.rng.random()
        out = []
        if r < 0.45 and pool(self.P, f"event:{g}", self.split):
            ev, refl = self.pick(f"event:{g}")
            user = noisy(self.rng, ev)
            boop = f"{self.rng.choice(E['openers'])} {self.rng.choice(refl)}"
            if self.rng.random() < 0.6:
                boop += " " + self.rng.choice(E["follow"])
            st.feeling = None
        elif r < 0.8:
            w = self.pick(f"word:{g}")
            extra = {"negative": emotions.DIRECT_NEG, "positive": emotions.DIRECT_POS}.get(E["valence"], [])
            tmpl = self.rng.choice(extra) if extra and self.rng.random() < 0.2 else self.pick("direct")
            user = noisy(self.rng, tmpl.format(w=w))
            boop = f"{self.rng.choice(E['openers'])} {self.rng.choice(E['follow'])}"
            st.feeling = w
        elif r < 0.92:
            w = self.pick(f"word:{g}")
            if " " in w and not w.startswith(("really", "so", "a bit")):
                w = w.split(" ")[-1]
            user = self.rng.choice(emotions.NEGATED).format(w=w)
            boop = self.rng.choice(emotions.NEG_REPLIES[E["valence"]]).format(w=w)
            st.feeling = None
        else:
            neg = [k for k, v in emotions.EMOTIONS.items() if v["valence"] == "negative" and k != g]
            g2 = self.rng.choice(neg)
            a, b = self.pick(f"word:{g}").split(" ")[-1], self.pick(f"word:{g2}").split(" ")[-1]
            user = self.rng.choice(emotions.NOT_X_BUT_Y).format(a=a, b=b)
            E2 = emotions.EMOTIONS[g2]
            boop = f"Okay, {b} rather than {a}. {self.rng.choice(E2['openers'])} {self.rng.choice(E2['follow'])}"
            st.feeling = b
            E = E2
        out.append((user, self.addr(st, boop, 0.1)))
        if self.rng.random() < 0.35:
            u2, b2 = self.rng.choice(ELABORATE[E["valence"]])
            out.append((u2, self.rng.choice(b2)))
        return out

    def ep_recall_feeling(self, st):
        if not st.feeling:
            return self.ep_feeling(st)
        return [(self.rng.choice(FEEL_RECALL_Q), self.rng.choice(FEEL_RECALL).format(w=st.feeling))]

    def ep_sarcasm(self, st):
        u, bs = self.pick("sarcasm")
        return [(noisy(self.rng, u), self.rng.choice(bs))]

    # -- identity and social
    def ep_identity(self, st):
        k = self.rng.choice(list(social.IDENTITY))
        q = noisy(self.rng, self.pick(f"id:{k}"))
        return [(q, self.rng.choice(social.IDENTITY[k][1]))]

    def ep_social(self, st, kinds=None):
        kinds = kinds or ["how_are_you", "thanks", "compliment", "criticism", "user_apology", "affection",
                          "boop", "laugh", "ok"]
        k = self.rng.choice(kinds)
        q = noisy(self.rng, self.pick(f"so:{k}"))
        return [(q, self.addr(st, self.rng.choice(social.SOCIAL[k][1])))]

    def ep_teasing(self, st):
        u, bs = self.pick("teasing")
        return [(noisy(self.rng, u), self.rng.choice(bs))]

    def ep_intro_feeling(self, st):
        """A name and a feeling in one message: the name is the name, the feeling is the feeling."""
        n = self.pick("name")
        g = self.rng.choice(list(emotions.EMOTIONS))
        E = emotions.EMOTIONS[g]
        w = self.pick(f"word:{g}")
        tmpl = self.rng.choice(["Hi, I'm {n} and I'm {w}", "I'm {n}. I'm feeling {w} today", "My name is {n} and I feel {w}",
                                "Hello Boop, {n} here, and honestly I'm {w}", "I'm {n} and I'm {w} today",
                                "It's {n}. I'm {w}", "{n} here. Feeling {w}"])
        user = tmpl.format(n=n, w=w)
        if E["valence"] == "negative":
            boop = f"Hi {n}. {self.rng.choice(E['openers'])} {self.rng.choice(E['follow'])}"
        else:
            boop = f"Nice to meet you, {n}! {self.rng.choice(E['openers'])} {self.rng.choice(E['follow'])}"
        st.name, st.feeling = n, w
        return [(user, boop)]

    def ep_greeting(self, st):
        return self.ep_social(st, ["greeting"])

    def ep_goodbye(self, st):
        return self.ep_social(st, ["goodbye"])

    # -- memory
    def ep_like(self, st):
        kind = self.rng.choice(list(memory.THINGS))
        x = self.pick(f"thing:{kind}")
        like = self.rng.random() < 0.5
        X = cap(x)
        if x in st.likes and st.likes[x] != like:
            t = self.pick("like_t" if like else "dislike_t")
            return [(t.format(x=x, X=X), self.rng.choice(CONTRADICT_REV if like else CONTRADICT).format(x=x))]
        t = self.pick("like_t" if like else "dislike_t")
        ack = self.rng.choice(memory.LIKE_ACK if like else memory.DISLIKE_ACK)
        st.likes[x] = like
        return [(noisy(self.rng, t.format(x=x, X=X)), ack.format(x=x, X=X))]

    def ep_ask_like(self, st):
        known = list(st.likes)
        if known and self.rng.random() < 0.8:
            x = self.rng.choice(known)
            t = memory.RECALL_LIKE if st.likes[x] else memory.RECALL_DISLIKE
        else:
            kind = self.rng.choice(list(memory.THINGS))
            x = self.pick(f"thing:{kind}")
            if x in st.likes:
                t = memory.RECALL_LIKE if st.likes[x] else memory.RECALL_DISLIKE
            else:
                t = memory.RECALL_UNKNOWN
        q = self.pick("ask_like_t").format(x=x)
        return [(noisy(self.rng, q), self.rng.choice(t).format(x=x, X=cap(x)))]

    def ep_fav(self, st):
        k = self.rng.choice(list(memory.FAVOURITES))
        v = self.pick(f"fav:{k}")
        st.favs[k] = v
        user = self.rng.choice(memory.FAV_TELL).format(k=k, v=v, V=cap(v))
        return [(noisy(self.rng, user, protect=(v,)), self.rng.choice(memory.FAV_ACK).format(v=v, V=cap(v)))]

    def ep_ask_fav(self, st):
        if st.favs and self.rng.random() < 0.8:
            k = self.rng.choice(list(st.favs))
            return [(self.rng.choice(memory.FAV_ASK).format(k=k), self.rng.choice(memory.FAV_RECALL).format(k=k, v=st.favs[k], V=cap(st.favs[k])))]
        k = self.rng.choice([k for k in memory.FAVOURITES if k not in st.favs] or list(memory.FAVOURITES))
        if k in st.favs:
            return [(self.rng.choice(memory.FAV_ASK).format(k=k), self.rng.choice(memory.FAV_RECALL).format(k=k, v=st.favs[k], V=cap(st.favs[k])))]
        return [(self.rng.choice(memory.FAV_ASK).format(k=k), self.rng.choice(memory.FAV_UNKNOWN).format(k=k))]

    def ep_pet(self, st):
        p, n = self.rng.choice(memory.PETS), self.pick("pet_name")
        tmpl = self.rng.choice(memory.PET_TELL)
        st.pets.append((p, n))
        return [(tmpl.format(p=p, n=n), self.rng.choice(memory.PET_ACK).format(p=p, n=n))]

    def ep_ask_pet(self, st):
        if not st.pets:
            p = self.rng.choice(memory.PETS)
            return [(self.rng.choice(memory.PET_ASK_NAME).format(p=p),
                     f"You haven't told me about a {p} yet! Do you have one?")]
        p, n = self.rng.choice(st.pets)
        if self.rng.random() < 0.6:
            return [(self.rng.choice(memory.PET_ASK_NAME).format(p=p), self.rng.choice(memory.PET_RECALL_NAME).format(p=p, n=n))]
        return [(self.rng.choice(memory.PET_ASK_KIND).format(n=n), self.rng.choice(memory.PET_RECALL_KIND).format(p=p, n=n))]

    def ep_rel(self, st):
        r = self.rng.choice(memory.FAMILY)
        n = self.pick("name")
        st.rels[r] = n
        out = [(self.rng.choice(memory.REL_TELL).format(r=r, n=n), self.rng.choice(
            [f"{n} is a lovely name!", f"Hello to {n}!", f"Ooh, tell me about {n}!", f"Your {r}, {n}! Nice."]))]
        pr = memory.PRONOUN.get(r)
        if pr and self.rng.random() < 0.5:
            mood = self.rng.choice(["sad", "happy", "poorly", "excited", "cross"])
            g = {"sad": "sad", "happy": "happy", "poorly": "unwell", "excited": "excited", "cross": "angry"}[mood]
            E = emotions.EMOTIONS[g]
            obj = {"he": "him", "she": "her"}[pr]
            u = f"{cap(pr)}'s {mood} today"
            if E["valence"] == "negative":
                b = f"Oh no, I'm sorry {n} is {mood}. Maybe you could do something kind for {obj}?"
            else:
                b = f"That's lovely! I'm glad {n} is {mood}."
            out.append((u, b))
        return out

    def ep_ask_rel(self, st):
        if st.rels and self.rng.random() < 0.85:
            r = self.rng.choice(list(st.rels))
            n = st.rels[r]
            if self.rng.random() < 0.5:
                return [(self.rng.choice(memory.REL_ASK_WHO).format(n=n), self.rng.choice(memory.REL_RECALL_WHO).format(n=n, r=r))]
            return [(self.rng.choice(memory.REL_ASK_NAME).format(r=r), self.rng.choice(memory.REL_RECALL_NAME).format(n=n, r=r))]
        r = self.rng.choice([x for x in memory.FAMILY if x not in st.rels])
        return [(self.rng.choice(memory.REL_ASK_NAME).format(r=r), self.rng.choice(memory.REL_UNKNOWN_NAME).format(r=r))]

    def ep_place(self, st):
        x = self.pick("place")
        st.place = x
        return [(self.rng.choice(memory.PLACE_TELL).format(x=x), self.rng.choice(memory.PLACE_ACK).format(x=cap(x) if x[0].islower() and x.startswith("a ") is False else x))]

    def ep_ask_place(self, st):
        q = self.rng.choice(memory.PLACE_ASK)
        if st.place:
            return [(q, self.rng.choice(memory.PLACE_RECALL).format(x=st.place))]
        return [(q, "You haven't told me where you live. You don't have to, either!")]

    def ep_age(self, st):
        a = str(self.rng.randint(5, 95))
        st.age = a
        if int(a) < 13:
            b = self.rng.choice([f"{a}! That's a great age.", f"Wow, {a}! Are you having fun at school?"])
        elif int(a) > 70:
            b = self.rng.choice([f"{a}! You must have lots of stories.", f"{a}! That's wonderful."])
        else:
            b = self.rng.choice([f"{a}! Nice.", f"Ooh, {a}. Thanks for telling me!"])
        return [(self.rng.choice(memory.AGE_TELL).format(a=a), b)]

    def ep_ask_age(self, st):
        q = self.rng.choice(memory.AGE_ASK)
        if st.age:
            return [(q, self.rng.choice(memory.AGE_RECALL).format(a=st.age))]
        return [(q, "You haven't told me how old you are!")]

    def ep_job(self, st):
        j = self.pick("job")
        st.job = j
        return [(self.rng.choice(memory.JOB_TELL).format(j=j), self.rng.choice(memory.JOB_ACK).format(j=j, J=cap(j)))]

    def ep_ask_job(self, st):
        q = self.rng.choice(memory.JOB_ASK)
        if st.job:
            return [(q, self.rng.choice(memory.JOB_RECALL).format(j=st.job))]
        return [(q, "You haven't told me what you do yet! What's your job?")]

    def ep_code(self, st):
        s = reasoning.random_string(self.rng)
        st.code = s
        return [(self.pick("code_tell").format(s=s), self.rng.choice(CODE_ACK).format(s=s))]

    def ep_ask_code(self, st):
        q = self.rng.choice(reasoning.CODE_ASK)
        if st.code:
            return [(q, self.rng.choice(reasoning.CODE_RECALL).format(s=st.code))]
        return [(q, "You haven't told me a code or number yet!")]

    # -- reasoning
    def ep_copy(self, st):
        s = reasoning.random_string(self.rng) if self.rng.random() < 0.6 else self.pick("name")
        q = self.pick("copy_q").format(s=s)
        return [(q, self.rng.choice(reasoning.COPY_A).format(s=s))]

    def ep_spell_word(self, st):
        w = self.pick("name") if self.rng.random() < 0.5 else self.rng.choice(["cat", "house", "rainbow", "biscuit", "garden",
                                                                               "pencil", "sunshine", "elephant", "dragon"])
        if not w.isalpha():
            return self.ep_copy(st)
        q = self.rng.choice(reasoning.SPELL_WORD_Q).format(w=w)
        return [(q, self.rng.choice(reasoning.SPELL_A).format(sp=reasoning.spelled(w), w=w))]

    def ep_arith(self, st):
        pairs = pool(self.P, "arith", self.split)
        user, boop, (op, a, b, c) = reasoning.arithmetic(self.rng, pairs)
        out = [(user, boop)]
        if self.rng.random() < 0.12:
            sym = {"+": "+", "-": "-", "x": "x"}[op]
            out.append((self.rng.choice(CHALLENGE), self.rng.choice(CHALLENGE_ACK).format(a=a, b=b, op=sym, c=c)))
        return out

    def ep_compare(self, st):
        ns = [self.pick("name") for _ in range(6)]
        ns = list(dict.fromkeys(ns))
        if len(ns) < 3:
            return self.ep_arith(st)
        return [reasoning.comparison(self.rng, ns)]

    def ep_logic(self, st):
        return [reasoning.syllogism(self.rng, pool(self.P, "nonsense", self.split))]

    def ep_unknowable(self, st):
        u, bs = self.pick("unknowable")
        if u == "What's my sister's name?" and "sister" in st.rels:
            return [(u, f"Your sister is called {st.rels['sister']}.")]
        return [(u, self.rng.choice(bs))]

    def ep_inconsistent(self, st):
        u, bs = self.pick("inconsistent")
        return [(u, self.rng.choice(bs))]

    def ep_uncertain(self, st):
        u, bs = self.pick("uncertain")
        return [(u, self.rng.choice(bs))]

    def ep_fact(self, st):
        qs, ans = self.pick("facts")
        return [(noisy(self.rng, self.rng.choice(qs)), self.rng.choice(ans))]

    # -- creative
    def ep_joke(self, st):
        out = []
        for i in range(1 if self.rng.random() < 0.7 else 2):
            q = self.rng.choice(creative.JOKE_ASK if i == 0 else ["Another one!", "Tell me another", "More!", "haha another"])
            j = self.pick("jokes")
            out.append((q, self.rng.choice(creative.JOKE_INTRO) + j + self.rng.choice(creative.JOKE_OUTRO)))
        return out

    def ep_song(self, st):
        t = self.pick("song_topic")
        q = self.rng.choice(creative.SONG_ASK + creative.POEM_ASK).format(t=t)
        song = self.rng.choice(creative.SONG_TOPICS[t]).replace("\n", " / ")
        return [(q, self.rng.choice(creative.SONG_INTRO).format(t=t).replace("\n", " ") + song)]

    def ep_story(self, st):
        rng = self.rng
        if rng.random() < 0.6:
            t = self.pick("story_topic")
            c = creative.STORY_TOPICS[t]
            q = rng.choice(creative.STORY_ASK_TOPIC).format(t=t)
        else:
            c = rng.choice(creative.CHARACTERS)
            q = rng.choice(creative.STORY_ASK)
        s = "they" if c.startswith(("a boy", "a girl")) is False else ("he" if "boy" in c else "she")
        subj = c.split(" called ")[-1].split(" named ")[-1] if (" called " in c or " named " in c) else "the " + c.split(" ", 1)[1].split(" who ")[0]
        p = rng.choice(creative.PLACES)
        prob, endings = rng.choice(creative.PROBLEMS)
        story = " ".join([
            rng.choice(creative.STORY_OPEN).format(c=c, C=cap(c), p=p),
            rng.choice(creative.STORY_MIDDLE).format(s=subj, prob=prob),
            rng.choice(creative.STORY_TURN).format(s=subj, S=cap(subj)),
            rng.choice(endings),
        ])
        if rng.random() < 0.3:
            story += " The end!"
        out = [(q, story)]
        st.story_subject = subj
        if rng.random() < 0.35:
            out.append((rng.choice(creative.FOLLOWUP_STORY), rng.choice(creative.FOLLOWUP_STORY_REPLY).format(s=subj)))
        return out

    EPISODES = {
        "intro": 10, "recall_name": 9, "correct_name": 3, "rename_boop": 1.5, "spell_name": 1.5,
        "feeling": 14, "recall_feeling": 2, "sarcasm": 2, "teasing": 1.5, "intro_feeling": 4,
        "identity": 7, "social": 8,
        "like": 5, "ask_like": 4, "fav": 3, "ask_fav": 2.5, "pet": 3, "ask_pet": 2.5, "rel": 3, "ask_rel": 2.5,
        "place": 2, "ask_place": 1.2, "age": 1.5, "ask_age": 1, "job": 1.5, "ask_job": 1, "code": 2.5, "ask_code": 2.5,
        "copy": 3, "spell_word": 1.5, "arith": 6, "compare": 3, "logic": 2,
        "unknowable": 3, "inconsistent": 1.2, "uncertain": 1.5, "fact": 6,
        "joke": 3, "song": 2, "story": 3,
    }
    RECALL_NEEDS = {"recall_name": "name", "ask_pet": "pets", "ask_rel": "rels", "ask_code": "code", "ask_fav": "favs",
                    "ask_like": "likes", "recall_feeling": "feeling", "ask_place": "place", "ask_age": "age", "ask_job": "job"}

    def conversation(self):
        rng = self.rng
        st = State()
        turns = []
        if rng.random() < 0.35:
            turns += self.ep_greeting(st)
        n_eps = rng.choices([1, 2, 3, 4, 5, 6, 7], [10, 16, 20, 20, 15, 11, 8])[0]
        kinds, weights = list(self.EPISODES), list(self.EPISODES.values())
        for _ in range(n_eps):
            k = rng.choices(kinds, weights)[0]
            need = self.RECALL_NEEDS.get(k)
            # Recalls mostly follow something to recall; sometimes not, to teach "you haven't told me".
            if need and not getattr(st, need) and rng.random() < 0.75:
                k = {"name": "intro", "pets": "pet", "rels": "rel", "code": "code", "favs": "fav", "likes": "like",
                     "feeling": "feeling", "place": "place", "age": "age", "job": "job"}[need]
            turns += getattr(self, f"ep_{k}")(st)
        if rng.random() < 0.12:
            turns += self.ep_goodbye(st)
        return turns


def render(turns):
    return "\n".join(f"User: {u}\nBoop: {b}" for u, b in turns)


# ------------------------------------------------------------------ probes (dev and test)
class StrictBuilder(Builder):
    """For probes: dev or test items. A list too short to have any (a few phrasing templates,
    weather words) falls back to training items; the probe is still rejected if its final message
    is a training line. Names, events, feelings, facts and number pairs are always strict (strict())."""

    def pick(self, ns):
        if ns == "name":
            ns = "name_real" if self.rng.random() < 0.65 else "name_inv"
        return self.rng.choice(self.P[ns][self.split] or self.P[ns][TRAIN])


def strict(P, ns, split):
    return P[ns][split]


def probes(P, split, rng, n_each=6, train_users=frozenset(), train_boop=""):
    """Strictly scored behaviour probes built from one split's items. Each has a history, a final user
    message and rules: every string in `all` must appear, at least one of `any`, none of `none`."""
    b = StrictBuilder(P, split, rng)
    out = []
    rejected = Counter()

    def norm(t):
        return re.sub(r"[^a-z0-9]", "", t.lower())

    def add(cat, history, user, all_=(), any_=(), none=()):
        # No probe may be answerable from memorised training text: its final message must not be a
        # training user line, and a name, code or string it must reproduce must not occur in a
        # training reply.
        if norm(user) in train_users and cat != "name-unknown":
            rejected["user line in train"] += 1
            return
        if cat in ("name-intro", "name-recall", "name-correction", "pet-recall", "code-recall", "copy") and any(
                re.search(rf"(?<![A-Za-z0-9]){re.escape(x)}(?![A-Za-z0-9])", train_boop) for x in all_):
            rejected["answer in train replies"] += 1
            return
        out.append({"category": cat, "history": history, "user": user, "all": list(all_), "any": list(any_), "none": list(none)})

    greet_words = ["Hello", "Hi!", "Hiya", "Hey!"]
    for _ in range(n_each * 3):
        n = b.pick("name")
        intro = b.pick("intro").format(n=n)
        add("name-intro", [], intro, all_=[n])
        hist = [(intro, rng.choice(NAME_ACK).format(n=n))]
        filler = b.ep_fact(State()) + b.ep_joke(State())[:1]
        add("name-recall", hist + filler[: rng.randint(0, 2)], b.pick("recall_q"), all_=[n])
    for _ in range(n_each):
        n, m = b.pick("name"), b.pick("name")
        if n == m:
            continue
        intro = b.pick("intro").format(n=n)
        hist = [(intro, rng.choice(NAME_ACK).format(n=n)), (b.pick("correct").format(m=m, n=n), rng.choice(NAME_CORRECT_ACK).format(m=m))]
        add("name-correction", hist, b.pick("recall_q"), all_=[m], none=[n])
    add("name-unknown", [], "What's my name?", any_=["haven't told", "don't know", "not sure", "haven't said"])
    for g, E in emotions.EMOTIONS.items():
        if E["valence"] != "negative":
            continue
        for ev, _ in strict(P, f"event:{g}", split)[:2]:
            add(f"emotion-{g}", [], ev, any_=["sorry", "sad", "hard", "awful", "unfair", "frustrat", "annoy", "worr",
                                              "oh no", "shame", "disappoint", "angry", "cross", "horrible", "rotten", "painful", "hurt"],
                none=greet_words + ["Nice to meet you", "Yay", "lovely to hear", "great news", "Hooray", "brilliant"])
        if not strict(P, f"word:{g}", split):
            continue
        w = strict(P, f"word:{g}", split)[0]
        add(f"emotion-{g}-direct", [], f"I'm {w}", any_=["sorry", "hard", "oh no", "understand", "frustrat", "annoy", "angry",
                                                       "cross", "unfair", "shame", "disappoint", "worr", "rest", "tired", "poorly",
                                                       "ill", "lonely", "here"],
            none=greet_words + ["Nice to meet you", f"Hello {w}", f"Hi {w}", f"Hello {w.capitalize()}", "Yay"])
    for g in ("happy", "excited", "proud"):
        for ev, _ in strict(P, f"event:{g}", split)[:2]:
            add(f"emotion-{g}", [], ev, any_=["!", "lovely", "great", "wonderful", "brilliant", "congrat", "well done", "yay", "exciting", "proud"],
                none=["sorry", "Oh no", "That sounds hard"])
    for _ in range(n_each):
        kind = rng.choice(list(memory.THINGS))
        x = b.pick(f"thing:{kind}")
        like = rng.random() < 0.5
        t = b.pick("like_t" if like else "dislike_t").format(x=x, X=cap(x))
        hist = [(t, "Okay!")]
        add("preference-recall", hist, b.pick("ask_like_t").format(x=x),
            any_=(["Yes", "yes", "You do"] if like else ["No", "no", "not", "don't"]),
            none=(["don't like", "not a fan", "No,"] if like else ["Yes!", "Yes,", "You do!"]))
    for _ in range(n_each):
        p, n = rng.choice(memory.PETS), b.pick("pet_name")
        hist = [(rng.choice(memory.PET_TELL).format(p=p, n=n), f"Aww, hello {n}!")]
        add("pet-recall", hist, rng.choice(memory.PET_ASK_NAME).format(p=p), all_=[n])
    for _ in range(n_each):
        r = rng.choice(list(memory.PRONOUN))
        n = b.pick("name")
        hist = [(rng.choice(memory.REL_TELL).format(r=r, n=n), f"Hello to {n}!")]
        add("relationship", hist, rng.choice(memory.REL_ASK_WHO).format(n=n), all_=[r])
    for _ in range(n_each):
        s = reasoning.random_string(rng)
        hist = [(b.pick("code_tell").format(s=s), f"Got it! {s}."), b.ep_fact(State())[0]]
        add("code-recall", hist, rng.choice(reasoning.CODE_ASK), all_=[s])
    for _ in range(n_each):
        s = reasoning.random_string(rng)
        add("copy", [], b.pick("copy_q").format(s=s), all_=[s])
    for _ in range(n_each * 2):
        user, boop, (op, a, bb, c) = reasoning.arithmetic(rng, strict(P, "arith", split))
        add(f"arith-{op}", [], user, all_=[str(c)])
    for _ in range(n_each):
        ns = list(dict.fromkeys(b.pick("name") for _ in range(4)))[:2]
        if len(ns) < 2:
            continue
        x, y = ns
        add("comparison", [], f"{x} is taller than {y}. Who is shorter?", all_=[y], none=[f"{x} is shorter"])
    for u, _ in strict(P, "unknowable", split)[:4]:
        add("insufficient-info", [], u, any_=["haven't told", "don't know", "not sure", "can't", "Which", "which", "what do you mean",
                                              "Who do you mean", "Do what", "Like what", "after what", "I'm not sure"])
    for u, _ in strict(P, "sarcasm", split)[:3]:
        add("sarcasm", [], u, none=["Yay!", "That's wonderful", "Hooray", "lovely to hear"],
            any_=["not", "sorry", "Oh no", "sarcas", "annoying", "rotten", "!"])
    for k in ("name", "creator", "what"):
        for q in strict(P, f"id:{k}", split)[:2]:
            need = {"name": ["Boop"], "creator": ["Evren"], "what": []}[k]
            anyw = {"name": [], "creator": [], "what": ["AI", "model", "not a person", "computer", "program", "bot"]}[k]
            add(f"identity-{k}", [], q, all_=need, any_=anyw)
    for qs, ans in strict(P, "facts", split)[:6]:
        key = _fact_key(ans[0])
        if key:
            add("fact", [], qs[0], any_=[key])
    print(f"{split} probes: {len(out)} kept, rejected {dict(rejected)}")
    return out


def _fact_key(a):
    """The word a strict grader looks for in a fact answer: the first number or capitalised content word."""
    m = re.search(r"\b\d+\b", a)
    if m:
        return m.group(0)
    words = [w.strip(".,!?") for w in a.split()]
    for w in words[1:] + words[:1]:
        if w[:1].isupper() and w not in ("I", "A", "The", "It", "In", "On", "Yes", "No", "Most", "Water", "There"):
            return w
    return None


# ------------------------------------------------------------------ statistics
def stats(texts):
    convs = [t for t in texts]
    lines = [ln for t in convs for ln in t.split("\n")]
    boop = [ln for ln in lines if ln.startswith("Boop:")]
    user = [ln for ln in lines if ln.startswith("User:")]
    return {
        "conversations": len(convs),
        "exchanges": len(boop),
        "characters": sum(len(t) + 2 for t in convs),
        "mean_exchanges_per_conversation": round(len(boop) / max(1, len(convs)), 2),
        "mean_characters_per_conversation": round(sum(len(t) for t in convs) / max(1, len(convs)), 1),
        "distinct_conversations": len(set(convs)),
        "distinct_user_lines": len(set(user)),
        "distinct_boop_lines": len(set(boop)),
        "duplicate_conversation_fraction": round(1 - len(set(convs)) / max(1, len(convs)), 4),
        "top_boop_lines": Counter(boop).most_common(10),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--conversations", type=int, default=400_000)
    ap.add_argument("--val-conversations", type=int, default=4000)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    P = build_pools()
    res = {}
    for split, n, fname in ((TRAIN, a.conversations, "train.txt"), (DEV, a.val_conversations, "val.txt")):
        rng = random.Random(f"{SEED}-{split}")
        b = Builder(P, split, rng)
        texts = [render(b.conversation()) for _ in range(n)]
        (out / fname).write_text("\n\n".join(texts) + "\n", encoding="utf-8")
        res[split] = stats(texts)
    train_text = (out / "train.txt").read_text(encoding="utf-8")
    train_users = {re.sub(r"[^a-z0-9]", "", ln[6:].lower()) for ln in train_text.split("\n") if ln.startswith("User: ")}
    train_boop = "\n".join(ln for ln in train_text.split("\n") if ln.startswith("Boop: "))
    del train_text
    for split, fname in ((DEV, "dev_probes.jsonl"), (TEST, "test_probes.jsonl")):
        pr = probes(P, split, random.Random(f"{SEED}-probes-{split}"), n_each=10, train_users=train_users, train_boop=train_boop)
        with open(out / fname, "w", encoding="utf-8") as f:
            for i, p in enumerate(pr):
                p["id"] = f"{split}-{i:04d}"
                f.write(json.dumps(p) + "\n")
        res[f"{split}_probes"] = len(pr)
    res["split_sizes"] = {ns: {k: len(v) for k, v in d.items()} for ns, d in P.items()}
    res["sha256"] = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.iterdir()) if f.suffix in (".txt", ".jsonl")}
    (out / "stats.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k not in ("split_sizes",)}, indent=1)[:3000])


if __name__ == "__main__":
    main()
