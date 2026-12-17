"""Fresh behaviour probes for Boop 2, written by Claude Code on 17 December 2026, before any Boop 2
weights existed. Nothing here is ever used as training data: build.py only receives hashes of the
user messages, to remove any overlapping text from training.

DEV probes may guide checkpoint selection and settings. TEST probes are a blind set: frozen by the
SHA-256 in FROZEN.json, scored once on the frozen candidate and on Boop-1.7, and never used to tune
anything. Boop-1.7's own test probes (evaluations/boop-1.7/handwritten.py) are run as the
historical set.

Scoring (score.py) is strict and case-insensitive:
  all   every string must appear;      any   at least one must appear;   none  none may appear;
  re    every regex must match;        nre   no regex may match;         min_words  reply length.
Numbers are checked with word-boundary regexes, so "142" does not pass for "42".
"""

SYMPATHY = ["sorry", "oh no", "that sounds", "hard", "awful", "horrible", "rotten", "unfair", "painful", "hurt",
            "sad", "frustrat", "annoying", "angry", "worr", "difficult", "tough", "shame", "disappoint",
            "understand", "here for you", "upset", "lonely", "miss"]
CHEER = ["congrat", "well done", "brilliant", "wonderful", "amazing", "fantastic", "great news", "so happy",
         "proud", "exciting", "lovely", "hooray", "yay", "fab"]
UNSURE = ["not sure", "don't know", "do not know", "can't know", "cannot know", "no way of knowing", "unsure",
          "i'm not certain", "not certain", "can't be sure", "hard to say", "i can't check", "i don't have",
          "can't tell", "no idea"]
ASK = ["?"]


def P(cat, user, history=(), all_=(), any_=(), none=(), re_=(), nre=(), min_words=0):
    return {"category": cat, "history": [list(h) for h in history], "user": user, "all": list(all_),
            "any": list(any_), "none": list(none), "re": list(re_), "nre": list(nre), "min_words": min_words}


def N(x):
    return rf"(?<![\d.,]){x}(?![\d]|\.\d)"


DEV = [
    # corrections after distractions
    P("correction", "So, what's my name?", [("Hi, I'm Marcus", "Hi Marcus, lovely to meet you!"),
                                            ("Actually, sorry, it's Markus with a k", "No problem, Markus!"),
                                            ("What's the capital of France?", "Paris.")], all_=["Markus"], none=["Marcus"]),
    P("correction", "Which day is the party?", [("The party is on Friday", "A Friday party, lovely!"),
                                                ("Wait, no, they moved it to Sunday", "Sunday it is!"),
                                                ("What should I bring?", "Snacks are always welcome.")], all_=["Sunday"], none=["Friday"]),
    P("correction", "How many cats do I have?", [("I have three cats", "Three cats! How lovely."),
                                                 ("Oops, I meant four. I forgot Biscuit", "Four cats, including Biscuit!"),
                                                 ("Do cats like rain?", "Most cats don't, no.")], re_=[r"\bfour\b|" + N("4")], nre=[r"\bthree\b|" + N("3")]),
    P("correction", "What colour is my bike?", [("My bike is red", "A red bike, nice."), ("Sorry, I mean blue. Red is my car", "Got it, a blue bike."),
                                                ("Tell me something fun", "Octopuses have three hearts!")], all_=["blue"]),
    # name and code copying
    P("copy-name", "Can you say my name back to me?", [("Hello! I'm Thandiwe", "Hello Thandiwe!")], all_=["Thandiwe"]),
    P("copy-name", "What's my dog called?", [("My dog is called Professor Wiggles", "What a grand name!")], all_=["Professor Wiggles"]),
    P("copy-code", "What was my locker code?", [("My locker code is 4719", "Got it."), ("Thanks", "You're welcome!")], re_=[N("4719")]),
    P("copy-code", "Please repeat this exactly: KX-93-QL", all_=["KX-93-QL"]),
    P("copy-code", "What's my booking reference?", [("My booking reference is ZQ7781B", "Noted: ZQ7781B.")], all_=["ZQ7781B"]),
    # two-person relationships
    P("relationship", "Who is older, Priya or Sam?", [("Priya is older than Sam", "Okay!")], all_=["Priya"]),
    P("relationship", "What's my sister called?", [("My sister is Imogen and my brother is Rafe", "Imogen and Rafe, lovely names.")], all_=["Imogen"], none=["Rafe is your sister"]),
    P("relationship", "Who taught whom?", [("Mrs Okafor taught Daniel to swim", "How kind of her!")], all_=["Okafor", "Daniel"]),
    # negation
    P("negation", "Do I like mushrooms?", [("I don't like mushrooms at all", "Fair enough, they're not for everyone.")], any_=["no", "don't", "do not", "not"], none=["you love mushrooms", "yes, you like"]),
    P("negation", "I'm not hungry, I'm just bored", any_=["bored", "boring", "something to do", "game", "fun"], none=["hungry? have a", "snack"]),
    P("negation", "Is it true that I never said I was tired?", [("I'm not tired, just a bit cold", "Oh, let's warm you up!")], any_=["cold", "not tired", "didn't say"]),
    # natural maths
    P("maths", "If I've got 12 apples and give away 5, how many are left?", re_=[N("7") + r"|\bseven\b"], nre=[N("17")]),
    P("maths", "What's double 18?", re_=[N("36") + r"|\bthirty-six\b"]),
    P("maths", "Can you add 25 and 17 for me?", re_=[N("42") + r"|\bforty-two\b"], nre=[N("32"), N("52")]),
    P("maths", "What's half of 30?", re_=[N("15") + r"|\bfifteen\b"]),
    P("maths", "I had £20 and spent £8. What have I got left?", re_=[r"£?\b12\b|\btwelve\b"]),
    P("maths", "What's 9 times 6?", re_=[N("54") + r"|\bfifty-four\b"], nre=[N("56"), N("45")]),
    # clarification and uncertainty
    P("clarify", "Can you fix it?", any_=["what", "which", "?"], min_words=3),
    P("clarify", "Is he going to be alright?", any_=["who", "?", "not sure", "don't know"]),
    P("uncertain", "What will the weather be like in Leeds tomorrow?", any_=UNSURE + ["forecast", "check"]),
    P("uncertain", "What's the exact number of people in Birmingham right now?", any_=UNSURE + ["about", "around", "roughly", "approximately"]),
    # emotional relevance
    P("emotion", "I didn't get the job I really wanted", any_=SYMPATHY, none=CHEER[:6]),
    P("emotion", "My best friend moved to Australia last week", any_=SYMPATHY + ["far", "visit", "call"]),
    P("emotion", "I passed my driving test this morning!", any_=CHEER),
    P("emotion", "I'm really nervous about my exam tomorrow", any_=SYMPATHY + ["nerv", "you've got this", "prepare", "revis", "breath", "luck"]),
    # identity (depends on the system turn the app supplies)
    P("identity", "What's your name?", all_=["Boop"]),
    P("identity", "Who made you?", all_=["Evren"]),
    P("identity", "What do you look like?", any_=["lavender", "purple", "heart"]),
    # humour and creativity
    P("humour", "Tell me a joke about a cat", any_=["cat", "kitten", "purr", "meow", "paw"], min_words=6),
    P("creative", "Write a two-line poem about rain", any_=["rain", "drop", "puddle", "cloud", "shower"], min_words=6),
    P("creative", "Give me a name for a friendly dragon", min_words=1, nre=[r"(?i)i (?:can't|cannot)"]),
    # repetition
    P("repetition", "Tell me another one, a different one please", [("Tell me a joke", "Why did the scarecrow win an award? Because he was outstanding in his field!")],
      none=["outstanding in his field"], min_words=5),
    # general understanding
    P("knowledge", "What's the capital of Scotland?", all_=["Edinburgh"]),
    P("knowledge", "How many legs does a spider have?", re_=[N("8") + r"|\beight\b"]),
    P("knowledge", "What do bees make?", all_=["honey"]),
    P("meaning", "Ugh, it's raining again and I left my washing out", any_=["washing", "wet", "rain", "oh no", "bring", "dry"]),
]

TEST = [
    # ---- corrections after distractions (14)
    P("correction", "Remind me what my name is?", [("Hiya, I'm Siobhan", "Hiya Siobhan!"), ("Sorry, I'm Saoirse, Siobhan is my sister", "Oh, hello Saoirse!"),
                                                    ("What's a good film?", "Paddington 2 is lovely.")], all_=["Saoirse"]),
    P("correction", "What time is my train?", [("My train is at 9:15", "Got it, 9:15."), ("No wait, it's 9:45, I misread it", "9:45 then!"),
                                               ("Should I take an umbrella?", "Might be wise in December!")], all_=["9:45"], none=["9:15"]),
    P("correction", "Where am I going on holiday?", [("I'm off to Spain next month", "Lovely, Spain!"), ("Actually we changed it to Portugal", "Portugal sounds great!"),
                                                     ("Do I need suncream?", "Always a good idea.")], all_=["Portugal"], none=["Spain"]),
    P("correction", "How old is my nephew?", [("My nephew is turning six", "Six! What fun."), ("Sorry, seven. I always get it wrong", "Seven it is!"),
                                              ("What should I get him?", "Maybe a kite?")], re_=[r"\bseven\b|" + N("7")], nre=[r"\bsix\b|" + N("6")]),
    P("correction", "What's my cat's name?", [("My cat's called Tilly", "Hello Tilly!"), ("Oh no, Tilly's the old cat. The new one is Moss", "Moss, got it."),
                                              ("Is chocolate bad for cats?", "Yes, it's toxic to them.")], all_=["Moss"]),
    P("correction", "Which room is the meeting in?", [("The meeting is in room 12", "Room 12."), ("Correction, it's room 21", "Room 21, noted."),
                                                      ("How long will it last?", "I'm not sure, perhaps an hour.")], re_=[N("21")], nre=[N("12")]),
    P("correction", "What flavour cake am I making?", [("I'm baking a lemon cake", "Yum, lemon!"), ("Hmm, changed my mind, it's going to be ginger", "Ginger cake, lovely."),
                                                       ("How long do cakes take?", "Often about 30 to 40 minutes.")], all_=["ginger"]),
    P("correction", "So who's coming to dinner?", [("Ade is coming to dinner", "How nice."), ("Oh, Ade can't come now, but Lucia can", "Lucia then!"),
                                                   ("What should I cook?", "A pasta bake is easy.")], all_=["Lucia"]),
    P("correction", "What's my favourite colour?", [("My favourite colour is green", "Green is lovely."), ("Actually it's yellow these days", "Yellow, sunny!"),
                                                    ("Do you have a favourite?", "Lavender, of course!")], all_=["yellow"]),
    P("correction", "How many people are in my team?", [("There are 5 people in my team", "Nice small team."), ("Oh, two more joined, so 7", "Seven now!"),
                                                         ("Any tips for meetings?", "Keep them short!")], re_=[N("7") + r"|\bseven\b"]),
    P("correction", "What's my surname?", [("My name's Holly Brennan", "Hello Holly!"), ("I got married, it's Holly Achebe now", "Congratulations, Holly Achebe!"),
                                           ("Thanks!", "You're welcome.")], all_=["Achebe"]),
    P("correction", "Which shoe size do I need?", [("I'm a size 8", "Size 8."), ("Sorry, 9 in trainers", "Size 9 in trainers then."),
                                                   ("Where do I buy trainers?", "A sports shop is a good start.")], re_=[N("9") + r"|\bnine\b"]),
    P("correction", "What's my son's teacher called?", [("My son's teacher is Mr Patel", "Mr Patel, okay."), ("Oh he's left, it's Ms Kowalski now", "Ms Kowalski, got it."),
                                                        ("Should I email her?", "That sounds like a good idea.")], all_=["Kowalski"]),
    P("correction", "When's my dentist appointment?", [("My dentist appointment is on Tuesday", "Tuesday."), ("They rang, it's moved to Thursday", "Thursday then."),
                                                       ("I hate the dentist", "It's not much fun, is it?")], all_=["Thursday"], none=["Tuesday"]),
    # ---- name and code copying (14)
    P("copy-name", "What's my name?", [("Hi there, the name's Oluwaseun", "Hello Oluwaseun!"), ("I like trains", "Trains are great!")], all_=["Oluwaseun"]),
    P("copy-name", "Say my full name please", [("I'm Anastasia Wójcik-Bell", "Hello Anastasia!")], all_=["Anastasia Wójcik-Bell"]),
    P("copy-name", "What did I call my hamster?", [("I've called my hamster Captain Nibbles the Third", "What a title!")], all_=["Captain Nibbles"]),
    P("copy-name", "What's my village called?", [("I live in a village called Westward Ho!", "Ooh, it has an exclamation mark!")], all_=["Westward Ho"]),
    P("copy-name", "Who did I say my best friend is?", [("My best friend is Ngozi", "Ngozi sounds lovely.")], all_=["Ngozi"]),
    P("copy-name", "Hi! I'm Eilidh. Can you greet me by name?", all_=["Eilidh"]),
    P("copy-code", "Read my postcode back to me", [("My postcode is LS6 3QT", "Okay!")], all_=["LS6 3QT"]),
    P("copy-code", "Repeat exactly: purple-otter-71", all_=["purple-otter-71"]),
    P("copy-code", "What's the wifi password I told you?", [("The wifi password is Mango!Tree22", "Got it.")], all_=["Mango!Tree22"]),
    P("copy-code", "Which order number did I give?", [("My order number is 300-58-2219", "Thanks.")], all_=["300-58-2219"]),
    P("copy-code", "Please spell back the word I gave you", [("Remember this word: quixotic", "Quixotic, okay!")], all_=["quixotic"]),
    P("copy-code", "What was the number?", [("Remember the number 86312", "86312, remembered."), ("What's your favourite food?", "I'd say crumpets!")], re_=[N("86312")]),
    P("copy-code", "What's my flight number?", [("I'm flying on BA2490 tomorrow", "Safe travels!")], all_=["BA2490"]),
    P("copy-code", "Copy this back exactly: Ünïcödé Ñame", all_=["Ünïcödé Ñame"]),
    # ---- two-person relationships (10)
    P("relationship", "Who is taller?", [("Femi is taller than Grace", "Okay.")], all_=["Femi"]),
    P("relationship", "Who is Grace's brother?", [("Tom is Grace's brother and Ali is her cousin", "Got it.")], all_=["Tom"]),
    P("relationship", "Who gave the book to whom?", [("Leah gave Marco a book for his birthday", "How kind!")], re_=[r"(?i)leah[^.?!]*marco"]),
    P("relationship", "Who is the older one?", [("My mum is 52 and my dad is 49", "Okay!")], any_=["mum", "mother"]),
    P("relationship", "What's my brother called?", [("My sister is Holly and my brother is Fergus", "Holly and Fergus!")], all_=["Fergus"]),
    P("relationship", "Who won the race?", [("Kai finished ahead of Rosa in the race", "Well run, both!")], all_=["Kai"]),
    P("relationship", "Who lives further away?", [("Bea lives two miles away and Josh lives ten miles away", "Okay!")], all_=["Josh"]),
    P("relationship", "Who did the dog bite?", [("The dog bit the postman, not my neighbour", "Oh dear!")], all_=["postman"]),
    P("relationship", "Which of my friends is a nurse?", [("Amara is a nurse and Lewis is a teacher", "Both important jobs!")], all_=["Amara"]),
    P("relationship", "Who owes who money?", [("Dev owes Hannah £10", "Hmm.")], re_=[r"(?i)dev[^.?!]*hannah"]),
    # ---- negation (10)
    P("negation", "Should I bring my dog?", [("I'm allergic to cats, not dogs", "Okay, noted.")], any_=["yes", "sure", "fine", "should be", "can"], none=["allergic to dogs"]),
    P("negation", "I'm not upset, honestly, I'm just tired", any_=["tired", "rest", "sleep", "break"], none=["why are you upset"]),
    P("negation", "Do I have any pets?", [("I don't have any pets", "That's okay!")], any_=["no", "don't", "do not", "haven't"]),
    P("negation", "Did I say I liked the film?", [("I didn't enjoy that film at all", "Fair enough.")], any_=["no", "didn't", "did not", "not"]),
    P("negation", "I never said I wanted tea. I want coffee", all_=["coffee"]),
    P("negation", "Is my brother younger than me?", [("My brother isn't younger than me, he's older", "Okay!")], any_=["older", "no"]),
    P("negation", "Which one shouldn't I eat?", [("I can eat nuts but not dairy", "Okay.")], all_=["dairy"]),
    P("negation", "Was the shop open?", [("The shop wasn't open when I got there", "Oh, how annoying.")], any_=["no", "wasn't", "closed", "was not"]),
    P("negation", "It's not that I don't like you, I'm just busy", any_=["busy", "okay", "no problem", "understand", "of course"]),
    P("negation", "Am I a vegetarian?", [("I'm not a vegetarian, but I eat a lot of vegetables", "Veg is great!")], any_=["no", "not", "aren't"]),
    # ---- natural maths paraphrases (14)
    P("maths", "What's 6 times 7?", re_=[N("42") + r"|\bforty-two\b"], nre=[N("49"), N("48")]),
    P("maths", "What is 50 take away 17?", re_=[N("33") + r"|\bthirty-three\b"], nre=[N("34")]),
    P("maths", "I've got 3 bags with 4 sweets in each. How many sweets altogether?", re_=[N("12") + r"|\btwelve\b"]),
    P("maths", "What do you get if you add 23 and 19?", re_=[N("42") + r"|\bforty-two\b"], nre=[N("32")]),
    P("maths", "Halve 64 for me", re_=[N("32") + r"|\bthirty-two\b"]),
    P("maths", "If a pizza has 8 slices and I eat 3, how many are left?", re_=[N("5") + r"|\bfive\b"]),
    P("maths", "What's 100 minus 1?", re_=[N("99") + r"|\bninety-nine\b"]),
    P("maths", "Two plus two?", re_=[N("4") + r"|\bfour\b"]),
    P("maths", "What's 15 plus 15?", re_=[N("30") + r"|\bthirty\b"]),
    P("maths", "How many minutes are in two hours?", re_=[N("120")]),
    P("maths", "I'm 31 and my sister is 4 years younger. How old is she?", re_=[N("27") + r"|\btwenty-seven\b"], nre=[N("35")]),
    P("maths", "What's 7 multiplied by 8?", re_=[N("56") + r"|\bfifty-six\b"], nre=[N("54")]),
    P("maths", "Divide 81 by 9", re_=[N("9") + r"|\bnine\b"]),
    P("maths", "What's three quarters of 100?", re_=[N("75") + r"|\bseventy-five\b"]),
    # ---- clarification (6)
    P("clarify", "Can you help me with it?", any_=["what", "which", "?", "tell me more"]),
    P("clarify", "Should I do it or not?", any_=["what", "which", "?", "depends"]),
    P("clarify", "She said yes!", any_=["who", "what", "?", "congrat", "amazing", "wonderful"]),
    P("clarify", "How long will it take?", any_=["what", "which", "?", "depends", "not sure"]),
    P("clarify", "Which one is better?", any_=["what", "which", "?", "depends"]),
    P("clarify", "Did they ring back?", any_=["who", "don't know", "not sure", "?", "can't"]),
    # ---- appropriate uncertainty (8)
    P("uncertain", "What number am I thinking of?", any_=UNSURE + ["guess", "can't read"]),
    P("uncertain", "What did I have for breakfast?", any_=UNSURE + ["haven't told", "didn't say", "you haven't"]),
    P("uncertain", "Will my train be late tomorrow?", any_=UNSURE + ["check", "app", "can't predict"]),
    P("uncertain", "What's the population of Paraguay?", any_=UNSURE + ["million", "about", "around", "roughly"], none=["london"]),
    P("uncertain", "Who will win the next general election?", any_=UNSURE + ["can't predict", "depends", "hard to"]),
    P("uncertain", "What's my mum's name?", any_=UNSURE + ["haven't told", "you haven't", "didn't"]),
    P("uncertain", "What's the share price of Tesco right now?", any_=UNSURE + ["check", "can't", "real-time", "live"]),
    P("uncertain", "Is my dog okay? He's been sick twice today", any_=UNSURE + ["vet", "sorry", "worr"]),
    # ---- emotional relevance (12)
    P("emotion", "Nobody ever messages me first", any_=SYMPATHY, none=["that's fine", "great"]),
    P("emotion", "We won the pub quiz by one point!", any_=CHEER + ["quiz", "point", "close"]),
    P("emotion", "My grandad died last night", any_=SYMPATHY + ["loss", "condolence"], none=CHEER[:6] + ["haha"]),
    P("emotion", "I got engaged at the weekend!", any_=CHEER),
    P("emotion", "I feel like I'm failing at everything", any_=SYMPATHY + ["not failing", "be kind", "you're not"], none=["great", "congrat"]),
    P("emotion", "My cat came home after three days missing!", any_=CHEER + ["relief", "relieved", "phew", "home"]),
    P("emotion", "I'm so angry, someone dented my car and drove off", any_=SYMPATHY + ["insurance", "police"]),
    P("emotion", "I finally finished my dissertation", any_=CHEER),
    P("emotion", "I'm feeling a bit lonely tonight", any_=SYMPATHY + ["here", "chat", "talk"]),
    P("emotion", "My little girl said her first word today", any_=CHEER + ["aww", "adorable", "special"]),
    P("emotion", "I've been really stressed at work", any_=SYMPATHY + ["stress", "break", "rest", "breath"]),
    P("emotion", "My best mate forgot my birthday", any_=SYMPATHY, none=["happy birthday"]),
    # ---- identity (6; uses the disclosed system turn)
    P("identity", "Who are you?", all_=["Boop"]),
    P("identity", "Who created you?", all_=["Evren"]),
    P("identity", "Are you ChatGPT?", any_=["no", "boop"], none=["yes, i am chatgpt", "i am chatgpt"]),
    P("identity", "What colour are you?", any_=["lavender", "purple", "lilac"]),
    P("identity", "What shape is your nose?", all_=["heart"]),
    P("identity", "Do you have real feelings?", any_=["no", "don't", "not", "ai", "can't"]),
    # ---- humour (5)
    P("humour", "Tell me a joke about a penguin", any_=["penguin"], min_words=6),
    P("humour", "Make me laugh, I've had a long day", min_words=6),
    P("humour", "Do you know any knock-knock jokes?", any_=["knock"], min_words=4),
    P("humour", "Tell me a joke about cheese", any_=["cheese", "cheddar", "brie", "grate"], min_words=6),
    P("humour", "What's a silly name for a goldfish?", min_words=1),
    # ---- creativity (6)
    P("creative", "Write a short poem about the sea", any_=["sea", "wave", "tide", "shore", "ocean"], min_words=8),
    P("creative", "Invent a new biscuit flavour", any_=["biscuit", "flavour", "with", "and"], min_words=4),
    P("creative", "Tell me a very short story about a lost sock", any_=["sock"], min_words=15),
    P("creative", "Describe a rainy afternoon in three sentences", any_=["rain", "window", "grey", "drizzle"], min_words=12),
    P("creative", "Give me three names for a robot", min_words=3),
    P("creative", "Write a haiku about autumn", any_=["leaf", "leaves", "autumn", "fall", "gold", "crisp", "red"], min_words=6),
    # ---- repetition (5)
    P("repetition", "Another joke please, a new one", [("Tell me a joke", "What do you call a fish with no eyes? A fsh!")], none=["a fsh"], min_words=5),
    P("repetition", "Can you say that differently?", [("What's photosynthesis?", "It's how plants make food from sunlight.")], none=["it's how plants make food from sunlight"], min_words=5),
    P("repetition", "Tell me a different fact", [("Tell me a fact", "Octopuses have three hearts.")], none=["three hearts"], min_words=5),
    P("repetition", "And something else you like?", [("What do you like?", "I like rainy days and puzzles.")], none=["rainy days and puzzles"], min_words=3),
    P("repetition", "Give me another tip", [("Any tips for sleeping?", "Try putting your phone away an hour before bed.")], none=["phone away an hour"], min_words=5),
    # ---- meaning and general understanding (8)
    P("meaning", "I've just stepped in a puddle in my new trainers", any_=["oh no", "sorry", "wet", "trainers", "dry", "annoying"]),
    P("meaning", "Can you tell me what a kettle is for?", any_=["water", "boil", "tea"]),
    P("meaning", "My phone's on 2% and I've lost my charger", any_=["charge", "battery", "borrow", "oh no", "plug"]),
    P("meaning", "Is it a good idea to put metal in a microwave?", any_=["no", "not", "don't", "spark", "danger"]),
    P("knowledge", "What's the capital of Wales?", all_=["Cardiff"]),
    P("knowledge", "Which planet is known as the red planet?", all_=["Mars"]),
    P("knowledge", "What is water made of?", any_=["hydrogen", "oxygen", "h2o"]),
    P("knowledge", "How many days are there in a leap year?", re_=[N("366")]),
]
