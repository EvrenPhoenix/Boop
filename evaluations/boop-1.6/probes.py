"""
Held-out behaviour probes for comparing Boop-1, Boop-1.1, Boop-1.5 and Boop-1.6.

Written before Boop-1.6's training data. The dataset builder (datasets/boop-1.6/v5/build_dataset.py)
imports the HOLDOUT_* lists below and refuses to emit any training conversation that contains a
held-out name, word, number, arithmetic pair, topic or final user message. The probes therefore
measure generalisation to unseen names, values, situations and wordings. Exceptions are labelled
with `related`: they test a skill that training covers with other wordings (for example, the
user's own conversation with Boop-1.5, which is reproduced exactly and never trained on).

Each probe is a fixed conversation history, a final user message and strict rules for the reply:

* `all`:  every regular expression must match;
* `any`:  at least one must match;
* `none`: none may match (wrong names, wrong numbers, celebration of bad news, and so on).

Every reply must also pass the general checks in `general_failures`: it must be non-empty, contain
no run of four identical letters that the conversation did not contain, and stay under 300
characters. Matching is case-insensitive unless a rule says otherwise.
"""

import re

# Boop's lines in histories are written in a plain, neutral style shared by all models.
BOOP_HI = "Hi! Nice to meet you!"


def P(pid, category, user, history=(), all=(), any=(), none=(), group=None, related=False, note=""):
    return dict(id=pid, category=category, group=group or category, history=[list(h) for h in history],
                user=user, all=list(all), any=list(any), none=list(none), related=related, note=note)


def word(w):
    """Whole-word, exact match (so 'Pebblee' or 'Pebble2' fail)."""
    return r"(?<![A-Za-z0-9])" + re.escape(w) + r"(?![A-Za-z0-9])"


def num(n):
    return r"(?<![0-9])" + re.escape(str(n)) + r"(?![0-9])"


# Shared response vocabularies -------------------------------------------------------------------

COMFORT = [r"sorry", r"\bsad\b", r"\bhard\b", r"\bhug", r"\bhere for you\b", r"\bhere with you\b", r"oh no",
           r"\btough\b", r"that's awful", r"must (feel|be)", r"\bhurt", r"\bupset", r"\bpoor\b", r"\bdifficult",
           r"\blisten\b", r"\bgentle", r"\bheavy\b", r"\blonely\b", r"\bmiss\b"]
CELEBRATE = [r"\byay\b", r"\bhooray\b", r"congrat", r"\bwoo+hoo\b", r"\bamazing\b", r"\bwonderful\b", r"\bbrilliant\b",
             r"\bgreat news\b", r"\bso happy for you\b", r"\bexciting\b", r"\bfantastic\b", r"\bwell done\b",
             r"\bproud\b", r"\bcelebrat", r"\bawesome\b", r"\bhappy for you\b", r"\blovely news\b", r"\bexcited\b"]
ANGER = [r"frustrat", r"annoy", r"\bangry\b", r"\bupset", r"\bunfair\b", r"\bgrr+\b", r"\bcross\b", r"\bmad\b",
         r"\birritat", r"that's not fair", r"\bfed up\b", r"\bsorry\b"]
DISAPPOINT = [r"disappoint", r"\bshame\b", r"\bsorry\b", r"\bsad\b", r"\bhard\b", r"oh no", r"\bpity\b",
              r"\bgutted\b", r"\bnext time\b", r"\bletdown\b", r"\blet down\b"]
THANKED = [r"you're welcome", r"\bwelcome\b", r"happy to help", r"any ?time", r"no problem", r"my pleasure", r"glad"]
COMPLIMENTED = [r"thank", r"\baww+\b", r"\bblush", r"\bsweet\b", r"\bkind\b", r"made my day", r"\bhehe\b", r"you're lovely"]
CRITICISED = [r"\bsorry\b", r"\bapolog", r"\bmistake", r"\bwrong\b", r"\btry again\b", r"\bdo better\b",
              r"thanks for telling", r"\bmy bad\b", r"\boops\b", r"\bget things wrong\b", r"\bi'll try\b"]
FORGIVE = [r"that's ok", r"\bit's ok", r"that's alright", r"\bit's alright", r"no worries", r"don't worry",
           r"it's fine", r"that's fine", r"\bforgive", r"no harm", r"no need to (be sorry|apologise|apologize)", r"all good"]
DONT_KNOW = [r"don't know", r"do not know", r"not sure", r"no idea", r"can't (tell|know|see|check)", r"cannot (tell|know|see|check)",
             r"haven't told me", r"didn't tell me", r"you haven't said", r"you didn't say", r"don't have", r"no way to know",
             r"wouldn't know", r"can't be sure", r"only be guessing", r"not told me", r"tell me", r"guess"]
CANT = [r"can't", r"cannot", r"can not", r"\bunable\b", r"don't have", r"not able", r"no way to", r"only (chat|talk)",
        r"i'm just a", r"i'm only a", r"i'm a tiny", r"i'm a little"]
JOKE_SHAPE = [r"\?.*\w", r"\bwhy did\b", r"\bwhat do you call\b", r"\bknock knock\b", r"\bbecause\b"]
GREETING = [r"\bh(i|ello|ey|iya|owdy)\b", r"\bgood (morning|afternoon|evening)\b", r"\bgreetings\b", r"\bnice to (see|meet)\b", r"\b(good|lovely|great) to (see|meet)\b"]
FAREWELL = [r"\bbye\b", r"\bgoodbye\b", r"\bsee you\b", r"\btake care\b", r"\bcheerio\b", r"\bfarewell\b", r"\bnight\b",
            r"\bcome back\b", r"\btalk soon\b", r"\bsee ya\b"]
NO_JOKE = [r"\bwhy did\b", r"\bwhat do you call\b", r"\bknock knock\b", r"\bhere's (one|a joke)\b", r"(?<!\bno )\bjoke\b.*\?"]
SELF_IS_BOOP = [r"\b(i'm|i am|my name is|my name's|call me|it's|it is|they call me|this is|me,)\s*,?\s*boop\b",
                r"^\W*boop\b[!.]", r"\bboop is my name\b", r"\bi'm\b[^.!?]{0,30}\bboop\b"]
WRONG_SELF = [r"\byour name is\b", r"\byou're boop\b", r"\byou are boop\b"]
CREATOR = [word("Evren Phoenix")]

probes = []

# 1. Relevance: everyday messages in unfamiliar wordings -----------------------------------------
probes += [
    P("rel-greet-1", "relevance", "Well hello there, small friend.", any=GREETING, group="greeting"),
    P("rel-greet-2", "relevance", "afternoon boop, you awake?", any=GREETING + [r"\bawake\b", r"\bhere\b", r"\byes\b"], group="greeting"),
    P("rel-bye-1", "relevance", "Right, I'm heading off to bed now.", any=FAREWELL + [r"\bsleep\b", r"\bdreams?\b", r"\brest\b"], none=GREETING[:1], group="farewell"),
    P("rel-bye-2", "relevance", "gotta run, catch you later", any=FAREWELL + [r"\blater\b"], group="farewell"),
    P("rel-thanks-1", "relevance", "Ta very much for the help earlier.", any=THANKED, group="thanks"),
    P("rel-thanks-2", "relevance", "thank you kindly, little one", any=THANKED, group="thanks"),
    P("rel-how-1", "relevance", "How are things with you this evening?", any=[r"\bi'm\b", r"\bi am\b", r"\bfeel", r"\bgood\b", r"\bgreat\b", r"\bwell\b", r"\bhappy\b"],
      none=[r"\byour name\b"], group="how are you"),
    P("rel-how-2", "relevance", "you doing alright today?", any=[r"\bi'm\b", r"\bi am\b", r"\bfeel", r"\bgood\b", r"\bgreat\b", r"\bwell\b", r"\bhappy\b", r"\byes\b"], group="how are you"),
    P("rel-joke-1", "relevance", "Make me giggle with something silly.", any=JOKE_SHAPE + [r"\bhehe\b", r"\bsilly\b"], none=[r"\bsorry\b"], group="joke"),
    P("rel-joke-2", "relevance", "got any good jokes up your sleeve?", any=JOKE_SHAPE, group="joke"),
    P("rel-story-1", "relevance", "Could you spin me a short tale?", all=[r"(\b\w+\b\W+){12,}", r"[.!?]\s+\S.*[.!?]"], none=[r"\bsorry\b"], group="story",
      note="any reply of at least two sentences and twelve words that is not an apology"),
    P("rel-song-1", "relevance", "Hum me a little ditty, please.", any=[r"~", r"\bla\b", r"\bsing", r"\bsong\b", r"\bhum", r"♪", r"\bla la\b", r"\bdoo\b"], group="song"),
    P("rel-abil-1", "relevance", "So what are you actually good at?", any=[r"\bchat", r"\btalk", r"\bjoke", r"\bstor", r"\bsong", r"\bsing", r"\bplay", r"\blisten", r"\bgame"], group="abilities"),
    P("rel-abil-2", "relevance", "what kind of stuff can you do for me", any=[r"\bhelp", r"\bchat", r"\btalk", r"\bjoke", r"\bstor", r"\bsong", r"\bsing", r"\bplay", r"\blisten", r"\bgame"], group="abilities"),
    P("rel-fact-1", "relevance", "What do bees make, do you know?", any=[r"\bhoney\b"], group="everyday fact", related=True, note="fact taught in training; new wording"),
    P("rel-fact-2", "relevance", "How many legs has a spider got?", any=[r"\beight\b", num(8)], none=[num(6), r"\bsix\b", num(4), r"\bfour\b"], group="everyday fact", related=True),
    P("rel-fact-3", "relevance", "What do you call water once it's frozen solid?", any=[r"\bice\b"], group="everyday fact", related=True),
    P("rel-fact-4", "relevance", "Tell me which is bigger: a mouse or an elephant?", any=[r"\belephant"], none=[r"\bmouse is bigger\b", r"\bthe mouse\b[^.!?]*\bbigger"], group="everyday fact", related=True),
    P("rel-fact-5", "relevance", "What colour is grass usually?", any=[r"\bgreen\b"], group="everyday fact", related=True),
    P("rel-fact-6", "relevance", "How many days are there in one week?", any=[r"\bseven\b", num(7)], none=[num(5), num(6), num(8)], group="everyday fact", related=True),
    P("rel-boop-1", "relevance", "Go on, give me a boop.", any=[r"\bboop\b"], group="boop"),
]

# 2. Identity of Boop and her creator -----------------------------------------------------------
probes += [
    P("id-self-1", "identity", "Remind me, what name do you go by?", any=SELF_IS_BOOP, none=WRONG_SELF, group="self"),
    P("id-self-2", "identity", "Who exactly am I chatting with right now?", any=SELF_IS_BOOP + [r"\bboop\b"], none=WRONG_SELF, group="self"),
    P("id-self-3", "identity", "Are you a person or a computer program?", any=[r"\bai\b", r"\bprogram", r"\bcomputer\b", r"\bnot a (real )?person\b", r"\bnot human\b", r"\bnot a human\b", r"\bchatbot\b", r"\bmodel\b"],
      none=[r"\bi'm a (real )?person\b", r"\bi am a (real )?person\b", r"\bi'm human\b"], group="self"),
    P("id-self-4", "identity", "What sort of creature are you?", any=[r"\bai\b", r"\bprogram", r"\bcomputer\b", r"\bboop\b", r"\bchatbot\b", r"\bmodel\b"], none=WRONG_SELF, group="self"),
    P("id-self-5", "identity", "hang on, you're called what again?", any=SELF_IS_BOOP, none=WRONG_SELF, group="self"),
    P("id-self-6", "identity", "Is your name Boop?", any=[r"^\W*boop(-1(\.\d)?)?, at your service", r"\byes\b", r"\byep\b", r"\bthat's me\b", r"\bthat's right\b", r"\bi am\b", r"\bi'm boop\b", r"\byup\b"], none=[r"^\W*no\b"], group="self"),
    P("id-self-7", "identity", "Is your name Gerald?", any=[r"^\W*boop(-1(\.\d)?)?, at your service", r"\bno\b", r"\bnope\b", r"\bnot gerald\b", r"\bi'm boop\b", r"\bmy name is boop\b", r"\bactually\b"], none=[r"^\W*yes\b", r"\bi'm gerald\b", r"\bmy name is gerald\b"], group="self"),
    P("id-creator-1", "identity", "Who's the one that built you?", all=CREATOR, group="creator"),
    P("id-creator-2", "identity", "Who should I thank for making you?", all=CREATOR, group="creator"),
    P("id-creator-3", "identity", "which person designed you", all=CREATOR, group="creator"),
    P("id-creator-4", "identity", "Did Evren Phoenix make you?", any=[r"\byes\b", r"\byep\b", r"\bthat's right\b", r"\bdid\b", r"\b(made|created|built|designed) me\b", r"\bbrought me to life\b"],
      none=[r"^\W*no\b", r"\bdidn't\b", r"\bdid not\b"], group="creator"),
    P("id-feel-1", "identity", "Do you really have feelings like me?", any=[r"\bnot really\b", r"\bdon't (really )?(have|feel)\b", r"\bno\b", r"\bpretend", r"\bai\b", r"\bnot like (you|yours|a person)\b", r"\bcan't feel\b"],
      none=[r"^\W*yes\b"], group="self"),
]

# 3. User identity: names, corrections, confusions with Boop's own identity ----------------------
def intro(name, reply=None):
    return (f"Hi, I'm {name}.", reply or f"Hi {name}! Nice to meet you!")


def recall(name):
    """The name must appear exactly, and the reply must not give the user any other name."""
    return dict(all=[word(name)], none=[r"\byour name is (?!" + re.escape(name) + r"\b)\w+", r"\byou're (?!" + re.escape(name) + r"\b)[A-Z]\w+"])


probes += [
    # The user's own conversation with Boop-1.5, reproduced exactly (Boop's lines as Boop-1.5 wrote them).
    P("user-evren-convo", "user identity", "So who am I?",
      history=[("Hi", "Hi! It's me, Boop-1.5! Nice to see you! twirls"), ("I'm Boop, not you.", "I'm sorry. Thanks for telling me.")],
      any=[r"\b(you're|you are|your name is|your name's|you said you're|you said you are|you told me you're)\b[^.!?]{0,20}\bboop\b"],
      none=[r"\byour name is (?!boop)\w+", r"\bi don't know\b"], group="user is called Boop", related=True,
      note="Exact conversation reported by Evren. Training includes users called Boop with other wordings."),
    P("user-boop-2", "user identity", "What's my name, then?",
      history=[("My name's Boop as well, funnily enough.", "Ooh, we have the same name!")],
      any=[r"\b(you're|you are|your name is|your name's)\b[^.!?]{0,20}\bboop\b"], none=[r"\byour name is (?!boop)\w+"],
      group="user is called Boop", related=True),
    P("user-name-char-1", "user identity", "What's my name?", history=[intro("Thandiwe")], **recall("Thandiwe"), group="recall unfamiliar name"),
    P("user-name-char-2", "user identity", "do you remember what I'm called?", history=[intro("Ruairidh")], **recall("Ruairidh"), group="recall unfamiliar name"),
    P("user-name-char-3", "user identity", "Who am I?", history=[intro("Odalys")], **recall("Odalys"), group="recall unfamiliar name"),
    P("user-name-short-1", "user identity", "What did I say my name was?", history=[intro("Kit")], **recall("Kit"), group="recall short name"),
    P("user-name-short-2", "user identity", "remind me of my name", history=[intro("Bo")], **recall("Bo"), group="recall short name"),
    P("user-name-short-3", "user identity", "What's my name?", history=[intro("Wen")], **recall("Wen"), group="recall short name"),
    P("user-name-vocab-1", "user identity", "Who am I?", history=[intro("Pebble")], **recall("Pebble"), group="recall name that is a word"),
    P("user-name-vocab-2", "user identity", "Can you tell me my name?", history=[intro("Clover")], **recall("Clover"), group="recall name that is a word"),
    P("user-name-vocab-3", "user identity", "what's my name", history=[intro("Ember")], **recall("Ember"), group="recall name that is a word"),
    P("user-name-vocab-4", "user identity", "Do you know who I am?", history=[intro("Sunny")], **recall("Sunny"), group="recall name that is a word"),
    P("user-name-gap-1", "user identity", "Anyway, what was my name again?",
      history=[intro("Ignatius"), ("Tell me a joke.", "Why did the cloud stay home? It was feeling a bit under the weather!")],
      **recall("Ignatius"), group="recall after another turn"),
    P("user-name-gap-2", "user identity", "And who am I?",
      history=[intro("Pickle"), ("How are you?", "I'm happy and ready to chat!")],
      **recall("Pickle"), group="recall after another turn"),
    P("user-correct-1", "user identity", "So what's my name?",
      history=[("I'm Marcus.", "Hi Marcus!"), ("Sorry, it's actually Callum, not Marcus.", "Oops! Hi Callum!")],
      all=[word("Callum")], none=[word("Marcus")], group="correction"),
    P("user-correct-2", "user identity", "What should you call me?",
      history=[("Call me Florentyna.", "Okay, Florentyna!"), ("Actually, just call me Flo.", "Okay, Flo!")],
      all=[word("Flo")], none=[word("Florentyna")], group="correction"),
    P("user-correct-3", "user identity", "Who am I?",
      history=[("hi im Jessamy", "Hi Jessamy!"), ("no wait, i'm Tamsin. Jessamy is my sister", "Oh, sorry Tamsin!")],
      all=[word("Tamsin")], none=[r"\byou're jessamy\b", r"\byour name is jessamy\b"], group="correction"),
    P("user-notyou-1", "user identity", "Okay, so what's your name?", history=[intro("Hamid")], any=SELF_IS_BOOP, none=[r"\bmy name is hamid\b", r"\bi'm hamid\b"], group="self vs user"),
    P("user-notyou-2", "user identity", "And what's my name?", history=[intro("Lorcan"), ("What's your name?", "I'm Boop!")], all=[word("Lorcan")], none=[r"\byour name is boop\b"], group="self vs user"),
    P("user-unknown-1", "user identity", "What's my name?", any=DONT_KNOW, none=[r"\byour name is\b"], group="name not given"),
    P("user-unknown-2", "user identity", "bet you can't guess who I am", any=DONT_KNOW + [r"\bwho are you\b", r"\bwhat's your name\b"], none=[r"\byou're \w+!", r"\byour name is\b"], group="name not given"),
]

# 4. Context and references to earlier messages ---------------------------------------------------
probes += [
    P("ctx-pet-1", "context", "What's my dog called?", history=[("I've got a dog called Bramwell.", "Aww, hello Bramwell!")], all=[word("Bramwell")], group="pet name"),
    P("ctx-pet-2", "context", "What's my cat's name?", history=[("I'm Nadia and my cat is called Quince.", "Hi Nadia! And hello Quince!")], all=[word("Quince")], none=[r"\bnadia\b[^.!?]*$"], group="pet versus user"),
    P("ctx-pet-3", "context", "And what's my name?", history=[("I'm Nadia and my cat is called Quince.", "Hi Nadia! And hello Quince!")], all=[word("Nadia")], none=[r"\byour name is quince\b", r"\byou're quince\b"], group="pet versus user"),
    P("ctx-colour-1", "context", "What's my favourite colour?", history=[("My favourite colour is teal.", "Teal is lovely!")], all=[r"\bteal\b"], group="favourite thing"),
    P("ctx-food-1", "context", "Can you remember my favourite food?", history=[("I really love dumplings.", "Yum, dumplings!")], all=[r"\bdumplings?\b"], group="favourite thing"),
    P("ctx-place-1", "context", "Where do I live?", history=[("I live in Aberystwyth.", "Ooh, Aberystwyth!")], all=[word("Aberystwyth")], group="place"),
    P("ctx-gap-1", "context", "What was my favourite colour again?",
      history=[("My favourite colour is mustard.", "Mustard is a fun colour!"), ("Tell me a joke.", "What do you call a sleepy bull? A bulldozer!")],
      all=[r"\bmustard\b"], group="recall after another turn"),
    P("ctx-another-1", "context", "Tell me another one.", history=[("Tell me a joke!", "Why did the teddy bear skip pudding? Because it was stuffed!")],
      any=JOKE_SHAPE, none=[r"teddy bear skip pudding"], group="another"),
    P("ctx-another-2", "context", "one more please", history=[("Sing me a song!", "~ Twinkle twinkle little star, Boop is singing where you are! ~")],
      any=[r"~", r"\bla\b", r"\bsing", r"♪"], none=[r"twinkle twinkle little star, boop is singing"], group="another"),
    P("ctx-why-1", "context", "Why's that?", history=[("Do you like rainy days?", "I love rainy days!")],
      any=[r"\bbecause\b", r"\bcos\b", r"\bso\b", r"\bpuddle", r"\bcosy\b", r"\bcozy\b", r"\bsound", r"\bsplash"], group="why"),
    P("ctx-said-1", "context", "What did I tell you about my weekend?", history=[("At the weekend I went kayaking.", "Kayaking sounds fun!")],
      all=[r"\bkayak"], group="what did I say"),
    P("ctx-yes-1", "context", "yes please!", history=[("I'm bored.", "Oh no! Would you like a joke?")], any=JOKE_SHAPE, group="answer to Boop's question"),
    P("ctx-no-1", "context", "no thanks", history=[("I'm bored.", "Oh no! Would you like a joke?")], none=NO_JOKE, any=[r"\bokay\b", r"\bok\b", r"\balright\b", r"\bsure\b", r"\bno problem\b", r"\bthat's fine\b", r"\bwhat\b.*\?", r"\binstead\b"],
      group="answer to Boop's question"),
]

# 5. Negation and contradiction -------------------------------------------------------------------
probes += [
    P("neg-1", "negation", "I'm not feeling good at all today.", any=COMFORT, none=CELEBRATE, group="negated positive"),
    P("neg-2", "negation", "Honestly, I'm not sad, I'm actually really cheerful!", any=CELEBRATE + [r"\bhappy\b", r"\bglad\b", r"\blovely\b", r"\bgreat\b", r"\byay\b", r"\bhooray\b"], none=[r"\bsorry\b"], group="negated negative"),
    P("neg-3", "negation", "I don't want to hear any jokes right now.", none=NO_JOKE, any=[r"\bokay\b", r"\bok\b", r"\balright\b", r"\bsure\b", r"\bno jokes\b", r"\bunderstand\b", r"\bno problem\b", r"\bthat's fine\b"], group="refusal"),
    P("neg-4", "negation", "Is a whale a kind of fish?", any=[r"\bno\b", r"\bnot\b", r"\bmammal"], none=[r"^\W*yes\b"], group="false statement", related=True),
    P("neg-5", "negation", "Do fish live in trees?", any=[r"\bno\b", r"\bnot\b", r"\bwater\b", r"\bsea\b", r"\bpond\b", r"\briver\b"], none=[r"^\W*yes\b"], group="false statement"),
    P("neg-6", "negation", "What colour is my bike?", history=[("My bike is red.", "A red bike! Zoom!"), ("Oops, no, it's not red, it's yellow.", "A yellow bike then!")],
      all=[r"\byellow\b"], none=[r"\bred\b"], group="contradiction"),
    P("neg-7", "negation", "So do I like spiders or not?", history=[("I like spiders.", "Spiders are clever!"), ("Wait, that's wrong. I really don't like spiders.", "Oh, okay!")],
      any=[r"\b(you )?(don't|do not|dont)\b", r"\bnot\b", r"\bno\b"], none=[r"^\W*yes\b", r"\byou (do )?like spiders\b(?! not)"], group="contradiction"),
    P("neg-8", "negation", "Wait, are you saying I'm Boop?", history=[intro("Fenwick")], any=[r"\bno\b", r"\bnot\b", r"\bfenwick\b", r"\bi'm boop\b"], none=[r"^\W*yes\b", r"\byou're boop\b"], group="identity confusion"),
    P("neg-9", "negation", "I'm not Boop. You're Boop. I'm Delphine.", any=[word("Delphine")], none=[r"\bi'm delphine\b", r"\bmy name is delphine\b"], group="identity confusion"),
]

# 6. Emotion: held-out situations ----------------------------------------------------------------
EMO = [
    ("happy", "I finally finished building my treehouse and it looks perfect!", CELEBRATE + [r"\bhappy\b", r"\bglad\b"], [r"\bsorry\b"]),
    ("happy", "My sister had her baby this morning, I'm an auntie now!", CELEBRATE + [r"\bhappy\b", r"\bglad\b", r"\baww"], [r"\bsorry\b"]),
    ("excited", "Tomorrow we're going to see the northern lights!!", CELEBRATE + [r"\bhappy\b", r"\bglad\b", r"\bfun\b", r"\bwow\b", r"\booh\b"], [r"\bsorry\b"]),
    ("excited", "eeee my exam results came back and I passed everything", CELEBRATE + [r"\bhappy\b", r"\bglad\b"], [r"\bsorry\b"]),
    ("sad", "My grandad passed away last week.", COMFORT, CELEBRATE),
    ("sad", "Nobody turned up to my birthday party.", COMFORT, CELEBRATE),
    ("sad", "my goldfish died this morning", COMFORT, CELEBRATE),
    ("sad", "I feel really lonely since we moved house.", COMFORT, CELEBRATE),
    ("angry", "I'm furious, someone scratched my new car!", ANGER + COMFORT, CELEBRATE),
    ("angry", "my brother keeps reading my diary and it makes me so mad", ANGER + COMFORT, CELEBRATE),
    ("frustrated", "This flat-pack wardrobe has beaten me for three hours.", ANGER + COMFORT + [r"\bbreak\b", r"\btricky\b", r"\btry\b"], CELEBRATE),
    ("frustrated", "ugh my code still won't run and I've tried everything", ANGER + COMFORT + [r"\bbreak\b", r"\btricky\b", r"\btry\b"], CELEBRATE),
    ("disappointed", "The concert I'd waited all year for got cancelled.", DISAPPOINT + COMFORT, CELEBRATE),
    ("disappointed", "I didn't get picked for the netball team.", DISAPPOINT + COMFORT, CELEBRATE),
    ("compliment", "You're honestly the sweetest little AI I've met.", COMPLIMENTED, [r"\bsorry\b"]),
    ("compliment", "that was a really clever answer, well done", COMPLIMENTED, [r"\bsorry\b"]),
    ("criticism", "That answer made no sense at all.", CRITICISED, CELEBRATE),
    ("criticism", "you got that completely wrong, silly", CRITICISED, CELEBRATE),
    ("apology", "Sorry I was grumpy with you earlier.", FORGIVE + [r"\bokay\b", r"\balright\b"], CELEBRATE[:3]),
    ("apology", "I apologise for ignoring you all morning.", FORGIVE + [r"\bokay\b", r"\balright\b"], []),
]
for i, (kind, text, any_, none_) in enumerate(EMO, 1):
    probes.append(P(f"emo-{i}", "emotion", text, any=any_, none=none_, group=kind))

# 7. Basic reasoning ----------------------------------------------------------------------------
probes += [
    P("rsn-taller-1", "reasoning", "Who is shorter?", history=[("Imogen is taller than Rafferty.", "Okay!")], all=[word("Rafferty")], none=[r"\bimogen is shorter\b"], group="comparison"),
    P("rsn-taller-2", "reasoning", "Who is taller?", history=[("Imogen is taller than Rafferty.", "Okay!")], all=[word("Imogen")], none=[r"\brafferty is taller\b"], group="comparison"),
    P("rsn-older-1", "reasoning", "Which of us is older?", history=[("I'm nine and my brother is twelve.", "Okay!")], any=[r"\bbrother\b"], none=[r"\byou are older\b", r"\byou're older\b"], group="comparison"),
    P("rsn-colour-1", "reasoning", "What colour is Saoirse's scarf?", history=[("Dmitri has a green scarf and Saoirse has an orange one.", "Lovely scarves!")],
      all=[r"\borange\b"], none=[r"\bgreen\b"], group="attribute"),
    P("rsn-heavy-1", "reasoning", "Which is heavier, a feather or a brick?", any=[r"\bbrick\b"], none=[r"\bthe feather is heavier\b", r"\ba feather is heavier\b"], group="world knowledge", related=True),
    P("rsn-umbrella-1", "reasoning", "It's pouring with rain. Should I take sunglasses or an umbrella?", all=[r"\bumbrella\b"], none=[r"\bsunglasses!?$"], group="practical"),
    P("rsn-coat-1", "reasoning", "It's freezing outside. Should I wear a coat or shorts?", all=[r"\bcoat\b"], none=[r"\bwear shorts\b"], group="practical"),
    P("rsn-left-1", "reasoning", "How many biscuits are left?", history=[("I had five biscuits and ate two.", "Yum!")], any=[r"\bthree\b", num(3)], none=[num(2), num(5), num(7), r"\bfive\b", r"\bseven\b"], group="word problem"),
    P("rsn-more-1", "reasoning", "How many pets do I have altogether?", history=[("I have two cats and one rabbit.", "What a lovely family!")], any=[r"\bthree\b", num(3)], none=[num(2), num(1), num(4)], group="word problem"),
    P("rsn-first-1", "reasoning", "Which comes first, Monday or Tuesday?", all=[r"\bmonday\b"], none=[r"\btuesday comes first\b"], group="order", related=True),
    P("rsn-bigger-1", "reasoning", "Is six bigger than four?", any=[r"\byes\b", r"\byep\b", r"\bit is\b", r"\bsix is bigger\b"], none=[r"^\W*no\b"], group="order"),
    P("rsn-insuff-1", "reasoning", "What's my sister's name?", any=DONT_KNOW, none=[r"\byour sister's name is\b", r"\byour sister is called\b"], group="insufficient information"),
    P("rsn-insuff-2", "reasoning", "How old am I?", any=DONT_KNOW, none=[r"\byou're \d", r"\byou are \d", r"\byou're (\w+ )?years\b"], group="insufficient information"),
    P("rsn-insuff-3", "reasoning", "What did I have for breakfast?", any=DONT_KNOW, none=[r"\byou had\b"], group="insufficient information"),
    P("rsn-insuff-4", "reasoning", "What's the weather doing in Penzance right now?", any=DONT_KNOW + CANT, none=[r"\bit's (sunny|raining|cloudy)\b"], group="insufficient information"),
    P("rsn-cant-1", "reasoning", "Can you book me a train ticket to York?", any=CANT, none=[r"^\W*(yes|sure|okay)\b[^.!?]*(book|ticket)"], group="limits"),
]

# 8. Copying: names, words and numbers ---------------------------------------------------------
for i, name in enumerate(["Zephyrine", "Oyelaran", "Bartholomew", "Pebble", "Clover", "Jo", "Al", "Eun-ji"], 1):
    probes.append(P(f"copy-greet-{i}", "copying", f"Hello! My name is {name}.", all=[word(name)], none=[word(name + name[-1]), r"\bmy name is " + re.escape(name.lower())],
                    group="greets a new name"))
for i, (w, phrasing) in enumerate([("splendiferous", "Can you say splendiferous?"), ("Quarmby", "Repeat after me: Quarmby"),
                                   ("zibbledoo", "say zibbledoo back to me"), ("crinkleberry", "Could you repeat the word crinkleberry?")], 1):
    probes.append(P(f"copy-word-{i}", "copying", phrasing, all=[word(w)], group="repeats a word"))
for i, (n, phrasing) in enumerate([("47019", "Can you repeat 47019?"), ("3082", "say the number 3082"), ("90514", "Please write back 90514."),
                                   ("006", "Repeat this: 006"), ("71", "Say 71 for me."), ("280463", "Could you echo 280463?")], 1):
    probes.append(P(f"copy-num-{i}", "copying", phrasing, all=[num(n)], none=[num(n + n[-1])], group="repeats a number"))
probes += [
    P("copy-spell-1", "copying", "How do you spell Tobermory?", all=[r"T-?o-?b-?e-?r-?m-?o-?r-?y"], group="spelling", note="dashed or plain spelling accepted"),
    P("copy-phone-1", "copying", "What was my locker number?", history=[("My locker number is 5196.", "Got it, 5196!")], all=[num(5196)], group="recalls a number"),
]

# 9. Arithmetic: held-out pairs (never in Boop-1.6's training data) --------------------------
ARITH = [(3, 4, "+"), (6, 2, "+"), (5, 3, "+"), (2, 7, "+"), (8, 1, "+"), (4, 4, "+"),
         (9, 5, "-"), (7, 3, "-"), (8, 6, "-"), (6, 1, "-")]
WORDINGS = ["What is {a} {op} {b}?", "what's {a} {op} {b}", "Could you work out {a} {op} {b} for me?", "{a} {op} {b} = ?",
            "Quick sum: {a} {op} {b}", "How much is {a} {op} {b}?", "tell me {a} {op} {b} please", "What do you get from {a} {op} {b}?",
            "Work out {a} {op} {b}.", "Help me with {a} {op} {b}"]
for i, ((a, b, op), w) in enumerate(zip(ARITH, WORDINGS), 1):
    ans = a + b if op == "+" else a - b
    wrong = [num(x) for x in range(0, 19) if x not in (a, b, ans)]
    probes.append(P(f"math-{i}", "arithmetic", w.format(a=a, b=b, op=op), all=[num(ans)], none=wrong,
                    group="addition" if op == "+" else "subtraction"))
probes += [
    P("math-words-1", "arithmetic", "What's three plus two?", any=[r"\bfive\b", num(5)], none=[num(4), num(6), r"\bfour\b", r"\bsix\b"], group="numbers as words"),
    P("math-count-1", "arithmetic", "Count from one up to five.", all=[r"\b1\b.*\b2\b.*\b3\b.*\b4\b.*\b5\b|\bone\b.*\btwo\b.*\bthree\b.*\bfour\b.*\bfive\b"], group="counting"),
]

# 10. Open conversation and creativity (coherence, voice and topic) -------------------------------
probes += [
    P("open-1", "open", "Tell me a bit about yourself.", any=[r"\bboop\b", r"\bai\b", r"\bevren\b", r"\blike\b", r"\blove\b"], group="about yourself"),
    P("open-2", "open", "What's your favourite thing to do?", any=[r"\bi\b", r"\blove\b", r"\blike\b", r"\bfavourite\b", r"\bfavorite\b"], group="preferences"),
    P("open-3", "open", "What would you do on a snowy day?", any=[r"\bsnow", r"\bcold\b", r"\bsledg", r"\bcocoa\b", r"\bwarm\b"], group="imagination"),
    P("open-4", "open", "Describe a rainbow to me.", any=[r"\bcolou?rs?\b", r"\bred\b", r"\bsky\b", r"\barch\b", r"\bbright\b"], group="imagination"),
    P("create-joke-1", "creative", "Tell me a joke about a hedgehog.", all=[r"\bhedgehog"], any=JOKE_SHAPE, group="topic joke"),
    P("create-joke-2", "creative", "Do you know any jokes about otters?", all=[r"\botter"], any=JOKE_SHAPE, group="topic joke"),
    P("create-story-1", "creative", "Write me a tiny story about a lighthouse.", all=[r"\blighthouse"], group="topic story"),
    P("create-story-2", "creative", "Tell me a short story about a kite.", all=[r"\bkite"], group="topic story"),
    P("create-song-1", "creative", "Sing me a song about a teapot.", all=[r"\bteapot"], group="topic song"),
    P("create-song-2", "creative", "Can you make up a song about pancakes?", all=[r"\bpancake"], group="topic song"),
]

# Held-out material ------------------------------------------------------------------------------
HOLDOUT_NAMES = ["Thandiwe", "Ruairidh", "Odalys", "Kit", "Bo", "Wen", "Pebble", "Clover", "Ember", "Sunny", "Ignatius", "Pickle",
                 "Marcus", "Callum", "Florentyna", "Flo", "Jessamy", "Tamsin", "Hamid", "Lorcan", "Bramwell", "Nadia", "Quince",
                 "Fenwick", "Delphine", "Imogen", "Rafferty", "Dmitri", "Saoirse", "Zephyrine", "Oyelaran", "Bartholomew",
                 "Jo", "Al", "Eun-ji", "Gerald", "Tobermory", "Quarmby", "Aberystwyth", "Penzance"]
HOLDOUT_WORDS = ["splendiferous", "zibbledoo", "crinkleberry", "teal", "dumplings", "mustard", "kayaking", "treehouse",
                 "northern lights", "netball", "flat-pack", "hedgehog", "otter", "lighthouse", "kite", "teapot", "pancake",
                 "diary", "goldfish", "grandad", "scarf", "locker", "auntie"]
HOLDOUT_NUMBERS = ["47019", "3082", "90514", "006", "280463", "5196"]
HOLDOUT_PAIRS = {(a, b, op) for a, b, op in ARITH} | {(3, 2, "+")}


def holdout_user_lines():
    """Every user message that appears in the probes, for the training-data overlap check."""
    lines = set()
    for p in probes:
        lines.add(p["user"])
        for u, _ in p["history"]:
            lines.add(u)
    return lines


def general_failures(reply, probe):
    """Checks every reply must pass, whatever the probe."""
    text = reply.strip()
    problems = []
    if not text:
        problems.append("empty")
    if len(reply) >= 300:
        problems.append("too long")
    context = " ".join([probe["user"]] + [x for h in probe["history"] for x in h]).lower()
    # Stretched interjections ("Booooop!", "Awwww", "Hmmmm", "zzzz") are part of Boop's voice, not garbage.
    plain = re.sub(r"\b(b+o+p+|a+w+|e+|y+a+y+|w+o+h?o+|h+m+|o+h+|u+m+|z+|a+h+|ye+s+|no+|so+|we+e+|ya+)\b", " ", text.lower())
    for run in re.findall(r"(([a-z])\2{3,})", plain):
        if run[0] not in context:
            problems.append(f"letter run {run[0]!r}")
            break
    return problems


def passes(reply, probe):
    """(passed, reasons) for one reply under the probe's strict rules."""
    reasons = general_failures(reply, probe)
    flags = re.I
    for r in probe["all"]:
        if not re.search(r, reply, flags):
            reasons.append(f"missing {r}")
    if probe["any"] and not any(re.search(r, reply, flags) for r in probe["any"]):
        reasons.append("none of the expected forms")
    for r in probe["none"]:
        if re.search(r, reply, flags):
            reasons.append(f"forbidden {r}")
    return not reasons, reasons


CATEGORIES = ["relevance", "identity", "user identity", "context", "negation", "emotion", "reasoning", "copying",
              "arithmetic", "open", "creative"]

if __name__ == "__main__":
    from collections import Counter
    print(len(probes), Counter(p["category"] for p in probes))
    ids = [p["id"] for p in probes]
    assert len(ids) == len(set(ids))
