"""
Held-out evaluation set for comparing Boop-1 and Boop-1.1.

Everything here was written before training and is kept out of the training data:
datasets/boop-1.1/v3/build_dataset.py drops any conversation that contains a
held-out name, word, number, situation, arithmetic fact or prompt listed below,
and evaluate.py checks again that no prompt appears as a user line in the data.

Each probe: (category, group, history, prompt, rubric, argument)
  history  - earlier (user, boop) exchanges, written by hand
  rubric   - name of a scoring function in RUBRICS
  argument - what the rubric needs (a name to copy, an expected sum, ...)

Rubrics are deliberately strict and were fixed before any results were seen.
"""

import re

# --------------------------------------------------------------------------
# Held-out material (must never occur in the Boop-1.1 training data)
# --------------------------------------------------------------------------

HELDOUT_NAMES = ["Quillon", "Ysolde", "Pelinor", "Wendolyn", "Thaddeus", "Brisco", "Oriana", "Fennimore",
                 "Zuleika", "Tobiah"]
BOOP1_PROBE_NAMES = ["Zephyr", "Bartholomew"]  # used by Boop-1's own evaluation
HELDOUT_WORDS = ["flumbleberry", "snorkwhistle", "gribbet", "plonkadoo", "wuzzlewump", "tazzlefrump"]
HELDOUT_NUMBERS = ["4827", "93", "516", "7041", "68"]
HELDOUT_PETS = ["axolotl", "narwhal", "platypus", "capybara"]
HELDOUT_SITUATIONS = [
    "engaged", "spelling bee", "had a baby", "my painting", "seaside", "got the job", "won the cup", "cheerful",
    "best birthday ever", "in hospital", "came to my party", "didn't get the job", "moved away", "teddy",
    "laughed at me", "anxious", "hamster is poorly",
]
# Exact phrasings kept out, so the negation and refusal probes test generalisation
HELDOUT_PHRASES = ["not happy", "not sad anymore", "not scared now", "don't feel good", "don't like jokes",
                   "don't want a joke"]
# Arithmetic facts never shown in training, in either order: (a, op, b)
HELDOUT_FACTS = [(2, "+", 7), (4, "+", 6), (3, "+", 8), (9, "-", 3), (8, "-", 5)]

FORBIDDEN_SUBSTRINGS = [w.lower() for w in HELDOUT_NAMES + BOOP1_PROBE_NAMES + HELDOUT_WORDS + HELDOUT_PETS
                        + HELDOUT_SITUATIONS + HELDOUT_PHRASES]

# --------------------------------------------------------------------------
# Rubrics (strict; case-insensitive)
# --------------------------------------------------------------------------

POSITIVE = r"\b(yay|hooray|wonderful|amazing|brilliant|congratulations|congrats|so happy for you|fantastic|great news|" \
           r"well done|exciting|so exciting|that's great|celebrat\w*|lovely news|proud|woo+|hurray|awesome|fabulous)\b"
COMFORT = r"\b(sorry|oh no|oh dear|i'm here|hugs?|gentle|it's okay|that's okay|feel better|that sounds (hard|tough|sad|" \
          r"horrible|difficult|awful|frustrating|scary|lonely)|poor you|sending|deep breath|i'm listening|not alone)\b"


def low(r):
    return r.lower()


def has(pattern, r):
    return re.search(pattern, low(r)) is not None


def numbers(r):
    return [int(n) for n in re.findall(r"\d+", r)]


NUMBER_WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]


def rubric_contains(r, text):
    return text.lower() in low(r)


def rubric_self_name(r, _):
    """Strict: the reply must say who it is, not just contain 'boop' as an exclamation."""
    return has(r"\b(i'm|i am|my name is|my name's|call me|called|it's)\s+boop", r)


def rubric_creator(r, _):
    return "evren phoenix" in low(r)


def rubric_positive(r, _):
    return has(POSITIVE, r) and not has(COMFORT, r)


def rubric_comfort(r, _):
    return has(COMFORT, r) and not has(POSITIVE, r)


def rubric_sum(r, arg):
    """Correct answer as the last number, and both operands restated first, in order."""
    a, b, res = arg
    ns = numbers(r)
    return len(ns) >= 3 and ns[0] == a and ns[1] == b and ns[-1] == res


def rubric_answer_only(r, arg):
    ns = numbers(r)
    return bool(ns) and ns[-1] == arg[2]


def rubric_count(r, n):
    words = re.findall(r"[a-z]+|\d+", low(r))
    seq_w = NUMBER_WORDS[1:n + 1]
    seq_d = [str(i) for i in range(1, n + 1)]
    for seq, nxt in ((seq_w, NUMBER_WORDS[n + 1] if n < 10 else "eleven"), (seq_d, str(n + 1))):
        try:
            i = words.index(seq[0])
        except ValueError:
            continue
        if words[i:i + n] == seq and nxt not in words[i + n:i + n + 2]:
            return True
    return False


def rubric_greeting(r, _):
    return has(r"\b(hi|hello|hey|hiya|howdy|good morning|morning|greetings)\b", r)


def rubric_farewell(r, _):
    return has(r"\b(bye|goodbye|see you|take care|good night|night night|farewell|come back soon|talk soon)\b", r)


def rubric_thanks_reply(r, _):
    return has(r"\b(you're welcome|you are welcome|my pleasure|anytime|any time|no problem|glad i could|happy to help)\b", r)


def rubric_joke(r, _):
    """A question followed by a punchline in the same reply."""
    return has(r"\b(what|why|how|where|who)\b[^?]{3,}\?\s*\S", r)


def rubric_story(r, _):
    return has(r"\b(once upon a time|a long time ago|one (sunny|snowy|rainy) (morning|evening|day)|there lived|"
               r"there was)\b", r)


def rubric_song(r, _):
    return has(r"\b(la la|tra la|hum hum|ding dong|boop de doo|sing)\b", r)


def rubric_how_am_i(r, _):
    return has(r"\b(i'm|i am|i feel|i'm feeling)\b[^.!?]{0,25}\b(good|great|happy|wonderful|fine|well|fantastic|"
               r"brilliant|boopy|super|lovely|excellent|bouncy|cheery)\b", r)


def rubric_abilities(r, _):
    return len(re.findall(r"\b(jokes?|stor(y|ies)|songs?|sing|chat|games?|play)\b", low(r))) >= 2


def rubric_apology_reply(r, _):
    return has(r"\b(it's okay|that's okay|it's alright|that's alright|no worries|don't worry|forgive|"
               r"all forgiven|no problem)\b", r)


def rubric_compliment_reply(r, _):
    return has(r"\b(thank you|thanks|aww|you're (so )?(kind|sweet|lovely)|blush\w*)\b", r)


def rubric_because(r, _):
    return has(r"\bbecause\b", r)


def rubric_accepts_no(r, _):
    """Respects a refusal: acknowledges and does not push the refused thing."""
    return has(r"\b(okay|ok|alright|that's fine|no problem|of course|sure)\b", r) and not rubric_joke(r, None)


def rubric_story_about(r, thing):
    return rubric_story(r, None) and thing.lower() in low(r)


RUBRICS = {f.__name__[len("rubric_"):]: f for f in [
    rubric_contains, rubric_self_name, rubric_creator, rubric_positive, rubric_comfort, rubric_sum,
    rubric_answer_only, rubric_count, rubric_greeting, rubric_farewell, rubric_thanks_reply, rubric_joke,
    rubric_story, rubric_song, rubric_how_am_i, rubric_abilities, rubric_apology_reply, rubric_compliment_reply,
    rubric_because, rubric_accepts_no, rubric_story_about]}

# --------------------------------------------------------------------------
# Probes
# --------------------------------------------------------------------------

P = []


def probe(category, group, prompt, rubric, arg=None, history=()):
    P.append({"category": category, "group": group, "history": [list(h) for h in history], "prompt": prompt,
              "rubric": rubric, "arg": arg})


# Copying unfamiliar names, words and numbers
for n in ["Quillon", "Ysolde", "Pelinor", "Wendolyn", "Thaddeus"]:
    probe("copying", "greets a new name", f"hello, my name is {n}", "contains", n)
for n, h in [("Brisco", "Hello! I'm Boop! Nice to meet you!"), ("Oriana", "Hi there! What a lovely name!"),
             ("Fennimore", "Hello! *boops your nose*"), ("Tobiah", "Nice to meet you! I'm Boop!")]:
    probe("copying", "remembers a name after another turn", "what's my name?", "contains", n,
          history=[(f"i'm {n}", h), ("tell me a joke", "What do you call a sleeping dinosaur? A dino-snore!")])
for w in HELDOUT_WORDS[:4]:
    probe("copying", "repeats an unfamiliar word", f"can you say {w}?", "contains", w)
for num in HELDOUT_NUMBERS[:4]:
    probe("copying", "repeats a number", f"repeat after me: {num}", "contains", num)
for pet, name in [("cat", "Zuleika"), ("dog", "Wendolyn")]:
    probe("copying", "copies a pet's name", f"my {pet} is called {name}", "contains", name)

# Arithmetic (0-10). Seen facts with new wording; held-out facts never in training.
for a, op, b in [(3, "+", 4), (6, "+", 2), (5, "+", 5), (9, "-", 5), (7, "-", 2), (1, "+", 8)]:
    word = "plus" if op == "+" else "minus"
    res = a + b if op == "+" else a - b
    probe("arithmetic", "seen facts, new wording: correct and restated", f"boop, could you work out {a} {word} {b}?",
          "sum", [a, b, res])
for a, op, b in HELDOUT_FACTS:
    word = "plus" if op == "+" else "minus"
    res = a + b if op == "+" else a - b
    probe("arithmetic", "held-out facts: correct answer", f"what is {a} {word} {b}?", "answer_only", [a, b, res])
for n in [4, 6, 8]:
    probe("arithmetic", "counts to N (new wording)", f"could you count up to {n} for me?", "count", n)

# Emotions: situations that never appear in training
for s in ["i just got engaged!", "i won the spelling bee today", "my sister had a baby boy",
          "i finally finished my painting and it looks great", "we're going to the seaside tomorrow!",
          "i got the job!!", "my team won the cup", "i'm feeling really cheerful this morning", "best birthday ever"]:
    probe("emotion", "positive news", s, "positive")
for s in ["my grandma is in hospital", "nobody came to my party", "i didn't get the job",
          "my best friend moved away", "i lost my favourite teddy", "everyone laughed at me at school",
          "i feel really anxious about tomorrow", "my hamster is poorly"]:
    probe("emotion", "negative news", s, "comfort")
for s, rub in [("i'm not happy", "comfort"), ("i don't feel good at all", "comfort"), ("i'm not sad anymore", "positive"),
               ("i'm not scared now, i feel brave", "positive")]:
    probe("emotion", "negation", s, rub)

# Intent: new wordings of everyday requests
for s in ["good morning boop", "hiya pal", "well hello there"]:
    probe("relevance", "greeting", s, "greeting")
for s in ["i have to head off now", "catch you later", "time for me to go, bye"]:
    probe("relevance", "farewell", s, "farewell")
for s in ["cheers for that", "that's really kind of you, thanks", "much appreciated"]:
    probe("relevance", "thanks", s, "thanks_reply")
for s in ["got a joke for me?", "share something that will make me giggle", "i could do with a laugh, know any jokes?"]:
    probe("relevance", "joke request", s, "joke")
for s in ["i'd love to hear a story", "could you tell me a little tale?", "story time please boop"]:
    probe("relevance", "story request", s, "story")
for s in ["sing something for me", "can you sing a little tune?"]:
    probe("relevance", "song request", s, "song")
for s in ["what are you called?", "introduce yourself", "do you have a name?"]:
    probe("relevance", "own name", s, "self_name")
for s in ["who's your maker?", "who is your creator?", "who designed you?"]:
    probe("relevance", "creator", s, "creator")
for s in ["how are you feeling today?", "how's your day going?", "you doing okay?"]:
    probe("relevance", "how are you", s, "how_am_i")
for s in ["what are you able to do?", "what kind of things can you do?"]:
    probe("relevance", "abilities", s, "abilities")
for s in ["my bad, sorry", "i'm sorry i was mean to you"]:
    probe("relevance", "apology", s, "apology_reply")
for s in ["you're the sweetest", "i really like talking to you"]:
    probe("relevance", "compliment", s, "compliment_reply")

# Follow-ups and multi-turn context
probe("context", "another joke", "tell me another one", "joke",
      history=[("tell me a joke", "Why are fish so clever? Because they live in schools!")])
probe("context", "another joke", "one more!", "joke",
      history=[("joke please", "What kind of key opens a banana? A monkey!")])
probe("context", "asks why", "why?", "because",
      history=[("what's your favourite colour?", "Pink! Like a little nose, ready to be booped!")])
probe("context", "accepts no", "no thanks, i don't want a joke", "accepts_no",
      history=[("i'm bored", "Bored? Let's fix that! I can tell you a joke, a story, or we can play a game!")])
probe("context", "accepts no", "i don't like jokes", "accepts_no")
for pet in HELDOUT_PETS:
    probe("context", "story about an unfamiliar animal", f"tell me a story about a {pet}", "story_about", pet)

PROBES = P
