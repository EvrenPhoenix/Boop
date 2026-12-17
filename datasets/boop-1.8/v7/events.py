"""Things that happen to people, for dataset v7. Written by Claude Code (MIT).

Boop-1.7 learnt feelings from a fixed list of events, so an unfamiliar one ("My grandma's in hospital")
could get a cheerful reply. Here an event is built from who it happened to and what happened, and the
reply follows the kind of event, so the model has to read the situation rather than recall a line.
Situation wordings are split into train, dev and test by hash; people are shared by every split.
"""

# (as the user says it, as Boop says it, subject pronoun, object pronoun, possessive, is a pet)
PEOPLE = [
    ("my mum", "your mum", "she", "her", "her", False), ("my dad", "your dad", "he", "him", "his", False),
    ("my nan", "your nan", "she", "her", "her", False), ("my grandma", "your grandma", "she", "her", "her", False),
    ("my grandad", "your grandad", "he", "him", "his", False), ("my gran", "your gran", "she", "her", "her", False),
    ("my granny", "your granny", "she", "her", "her", False), ("my grandpa", "your grandpa", "he", "him", "his", False),
    ("my brother", "your brother", "he", "him", "his", False), ("my little brother", "your little brother", "he", "him", "his", False),
    ("my big brother", "your big brother", "he", "him", "his", False), ("my sister", "your sister", "she", "her", "her", False),
    ("my little sister", "your little sister", "she", "her", "her", False), ("my big sister", "your big sister", "she", "her", "her", False),
    ("my best friend", "your best friend", "they", "them", "their", False), ("my friend", "your friend", "they", "them", "their", False),
    ("my aunt", "your aunt", "she", "her", "her", False), ("my auntie", "your auntie", "she", "her", "her", False),
    ("my uncle", "your uncle", "he", "him", "his", False), ("my cousin", "your cousin", "they", "them", "their", False),
    ("my son", "your son", "he", "him", "his", False), ("my daughter", "your daughter", "she", "her", "her", False),
    ("my husband", "your husband", "he", "him", "his", False), ("my wife", "your wife", "she", "her", "her", False),
    ("my partner", "your partner", "they", "them", "their", False), ("my boyfriend", "your boyfriend", "he", "him", "his", False),
    ("my girlfriend", "your girlfriend", "she", "her", "her", False), ("my teacher", "your teacher", "they", "them", "their", False),
    ("my neighbour", "your neighbour", "they", "them", "their", False), ("my flatmate", "your flatmate", "they", "them", "their", False),
    ("my stepdad", "your stepdad", "he", "him", "his", False), ("my stepmum", "your stepmum", "she", "her", "her", False),
    ("my dog", "your dog", "they", "them", "their", True), ("my cat", "your cat", "they", "them", "their", True),
    ("my rabbit", "your rabbit", "they", "them", "their", True), ("my hamster", "your hamster", "they", "them", "their", True),
    ("my puppy", "your puppy", "they", "them", "their", True), ("my kitten", "your kitten", "they", "them", "their", True),
    ("my horse", "your horse", "they", "them", "their", True), ("my tortoise", "your tortoise", "they", "them", "their", True),
    ("my guinea pig", "your guinea pig", "they", "them", "their", True),
]

# Situations that happen to someone else. {who} = "my nan", {pos} = "her". kinds decide the reply.
# (kind, user wording, applies to pets: "yes", "no" or "only")
PERSON_SITUATIONS = [
    ("ill", "{who} is in hospital", "yes"), ("ill", "{who}'s in hospital", "yes"), ("ill", "{who} has been taken into hospital", "no"),
    ("ill", "{who} is poorly", "yes"), ("ill", "{who} is really ill", "yes"), ("ill", "{who} has been ill all week", "yes"),
    ("ill", "{who} isn't very well", "yes"), ("ill", "{who} is sick", "yes"), ("ill", "{who} has got the flu", "no"),
    ("ill", "{who} has to have an operation", "yes"), ("ill", "{who} had a fall", "no"), ("ill", "{who} broke {pos} arm", "no"),
    ("ill", "{who} broke {pos} leg", "yes"), ("ill", "{who} hurt {pos} back", "no"), ("ill", "{who} got hurt", "yes"),
    ("ill", "{who} is at the vet's", "only"), ("ill", "{who} has to go to the vet", "only"), ("ill", "{who} won't eat anything", "only"),
    ("ill", "{who} is in A&E", "no"), ("ill", "{who} has been feeling rough", "no"), ("ill", "{who} has a really bad cough", "no"),
    ("ill", "{who} is stuck in bed with a fever", "no"), ("ill", "{who} hurt {pos} paw", "only"), ("ill", "{who} got stung by a wasp", "yes"),
    ("ill", "the doctor says {who} needs to stay in hospital", "no"), ("ill", "{who} collapsed this morning", "no"),
    ("death", "{who} passed away", "yes"), ("death", "{who} died", "yes"), ("death", "{who} died last night", "yes"),
    ("death", "we lost {who} last week", "yes"), ("death", "{who} passed away yesterday", "yes"), ("death", "{who} has died", "yes"),
    ("death", "{who} died this morning", "yes"), ("death", "it's a year since {who} died", "yes"), ("death", "{who} passed away in the night", "yes"),
    ("leaving", "{who} is moving away", "no"), ("leaving", "{who} is moving to Australia", "no"),
    ("leaving", "{who} is going to live abroad", "no"), ("leaving", "{who} moved to another city", "no"),
    ("leaving", "{who} is moving to Scotland", "no"), ("leaving", "{who} is going away for a whole year", "no"),
    ("leaving", "{who} is leaving for university tomorrow", "no"), ("leaving", "{who} has gone to work in Canada", "no"),
    ("conflict", "{who} shouted at me", "no"), ("conflict", "{who} is cross with me", "no"), ("conflict", "{who} isn't speaking to me", "no"),
    ("conflict", "I had a row with {who}", "no"), ("conflict", "{who} said something really mean", "no"),
    ("conflict", "I fell out with {who}", "no"), ("conflict", "{who} laughed at me in front of everyone", "no"),
    ("conflict", "{who} blamed me for something I didn't do", "no"), ("conflict", "{who} broke a promise to me", "no"),
    ("conflict", "{who} ignored me all day", "no"), ("conflict", "{who} told my secret to everyone", "no"),
    ("forgot", "{who} forgot my birthday", "no"), ("forgot", "{who} didn't turn up when they said they would", "no"),
    ("forgot", "{who} missed my school play", "no"), ("forgot", "{who} cancelled our plans again", "no"),
    ("missing", "{who} has gone missing", "only"), ("missing", "{who} ran away", "only"), ("missing", "I can't find {who} anywhere", "only"),
    ("missing", "{who} didn't come home last night", "only"), ("missing", "{who} got out of the garden", "only"),
    ("good", "{who} got a new job", "no"), ("good", "{who} is coming to visit", "no"), ("good", "{who} is home from hospital", "yes"),
    ("good", "{who} is feeling much better", "yes"), ("good", "{who} got engaged", "no"), ("good", "{who} is getting married", "no"),
    ("good", "{who} passed {pos} driving test", "no"), ("good", "{who} won a prize", "yes"), ("good", "{who} had a baby", "no"),
    ("good", "{who} got into university", "no"), ("good", "{who} made me a birthday cake", "no"), ("good", "{who} learnt a new trick", "only"),
    ("good", "{who} came home safe and sound", "yes"), ("good", "{who} is out of hospital", "yes"), ("good", "{who} got a promotion", "no"),
    ("good", "{who} bought me a present", "no"), ("good", "{who} won {pos} race", "yes"), ("good", "{who} is coming home for Christmas", "no"),
    ("good", "{who} passed all {pos} exams", "no"), ("good", "{who} said I can have a sleepover", "no"),
]

# Things that happen to the user. (kind, wording)
SELF_SITUATIONS = [
    ("failure", "I failed my {test}"), ("failure", "I didn't pass my {test}"), ("failure", "I didn't get the job"),
    ("failure", "I didn't get picked for the team"), ("failure", "we lost the match"), ("failure", "we lost the final"),
    ("failure", "I came last in the race"), ("failure", "I got a bad mark on my {test}"), ("failure", "I didn't get the part in the play"),
    ("failure", "my cake didn't rise"), ("failure", "I forgot my lines on stage"), ("failure", "I didn't get into the course I wanted"),
    ("annoyance", "I missed my bus"), ("annoyance", "my train got cancelled"), ("annoyance", "I've lost my {item}"),
    ("annoyance", "I can't find my {item}"), ("annoyance", "I spilt tea all over my {spill}"), ("annoyance", "my phone screen cracked"),
    ("annoyance", "I burnt my {food}"), ("annoyance", "I dropped my {food}"), ("annoyance", "it rained all through my holiday"),
    ("annoyance", "it's rained all week"), ("annoyance", "I locked myself out"), ("annoyance", "my bike got a puncture"),
    ("annoyance", "someone stole my bike"), ("annoyance", "someone keyed my car"), ("annoyance", "someone broke into our shed"),
    ("annoyance", "I got told off {where}"), ("annoyance", "I've got so much homework"), ("annoyance", "the Wi-Fi keeps cutting out"),
    ("annoyance", "my flight got delayed by six hours"), ("annoyance", "I got soaked in the rain"), ("annoyance", "the shop had sold out"),
    ("annoyance", "I stepped in a puddle in new shoes"), ("annoyance", "my laptop crashed and I lost my work"),
    ("annoyance", "I waited in for a parcel all day and it never came"), ("annoyance", "the washing machine broke"),
    ("annoyance", "my car won't start"), ("annoyance", "I got a parking ticket"), ("annoyance", "the heating's broken"),
    ("unwell", "I've got a {ailment}"), ("unwell", "I've been ill all week"), ("unwell", "I sprained my ankle"),
    ("unwell", "I broke my wrist"), ("unwell", "I feel sick"), ("unwell", "I've got chickenpox"), ("unwell", "I fell off my bike and hurt my knee"),
    ("unwell", "I've had a migraine all day"), ("unwell", "I can't stop sneezing"), ("unwell", "I've got a temperature"),
    ("lonely", "nobody came to my party"), ("lonely", "I've got no one to play with"), ("lonely", "my friends went out without me"),
    ("lonely", "nobody sat with me at lunch"), ("lonely", "I spent my birthday on my own"), ("lonely", "everyone else got invited except me"),
    ("lonely", "I don't have anyone to talk to"), ("lonely", "I'm the new kid and I don't know anyone"),
    ("nervous", "I've got an exam tomorrow"), ("nervous", "I have a job interview tomorrow"), ("nervous", "I'm starting a new school on Monday"),
    ("nervous", "I have to go to the dentist tomorrow"), ("nervous", "I've got a big presentation"), ("nervous", "I've got my driving test on Friday"),
    ("nervous", "I'm performing in a concert tonight"), ("nervous", "I'm flying for the first time tomorrow"),
    ("nervous", "I'm starting a new job next week"), ("nervous", "I have to give a speech at the wedding"), ("nervous", "my results come out tomorrow"),
    ("tired", "I've been up all night"), ("tired", "I worked a double shift"), ("tired", "the baby kept me up all night"),
    ("tired", "I've had a really long day"), ("tired", "I only slept three hours"),
    ("success", "I passed my {test}"), ("success", "I got the job"), ("success", "I got picked for the team"), ("success", "we won the match"),
    ("success", "I scored a goal"), ("success", "I got top marks in my {test}"), ("success", "I got into university"),
    ("success", "I won {prize}"), ("success", "I finished my {project}"), ("success", "I learnt to {skill}"),
    ("success", "I baked my first loaf of bread"), ("success", "I ran my first 5k"), ("success", "I got a gold star"),
    ("success", "I got a pay rise"), ("success", "I passed my swimming badge"), ("success", "my painting got picked for the exhibition"),
    ("treat", "I got a {pet}"), ("treat", "it's my birthday"), ("treat", "it's my birthday today"), ("treat", "I'm going on holiday {when}"),
    ("treat", "I'm going to the seaside {when}"), ("treat", "we're getting a {pet}"), ("treat", "it snowed"), ("treat", "school's closed because of the snow"),
    ("treat", "I'm going to see my favourite band"), ("treat", "I got a new bike"), ("treat", "my friend is coming for a sleepover"),
    ("treat", "it's the first day of the holidays"), ("treat", "I found a fiver on the pavement"), ("treat", "we're having pizza for tea"),
]

FILL = {
    "test": ["exam", "driving test", "maths test", "spelling test", "piano exam", "theory test", "French test", "science test", "grade 3 exam"],
    "item": ["keys", "phone", "wallet", "purse", "glasses", "bus pass", "headphones", "favourite hat", "library book"],
    "spill": ["laptop", "homework", "new top", "notes", "keyboard"],
    "food": ["toast", "dinner", "cake", "ice cream", "pizza", "sandwich", "biscuits"],
    "where": ["at school", "at work", "by my boss", "by my teacher", "by my mum"],
    "ailment": ["cold", "headache", "sore throat", "tummy ache", "toothache", "bad cough", "earache"],
    "prize": ["a raffle", "a medal", "first prize", "the quiz", "a competition", "the bake-off at school"],
    "project": ["essay", "project", "first marathon", "jigsaw", "painting", "dissertation", "model railway"],
    "skill": ["ride a bike", "swim", "juggle", "knit", "play a song on the guitar", "do a cartwheel"],
    "pet": ["puppy", "kitten", "rabbit", "hamster", "goldfish", "tortoise"],
    "when": ["tomorrow", "next week", "on Saturday", "in the summer", "at the weekend"],
}

# How people say it. {e} is the event.
NEG_WRAP = ["{e}", "{e}", "{e}", "{E}.", "{e} :(", "{e} today", "ugh, {e}", "oh no, {e}", "sigh. {e}", "honestly, {e}", "{E} and I'm {mood}",
            "{E}. I'm {mood}", "so {e}", "{e} and I don't know what to do", "I'm {mood}. {E}", "bad news: {e}", "{e}. Not a great day",
            "well, {e}", "{E}, which isn't great", "{e} :'("]
POS_WRAP = ["{e}", "{e}!", "{E}!", "guess what? {e}!", "{e} :)", "{E}! I'm so {pmood}", "yay, {e}!", "good news: {e}!", "{e} today!",
            "{E}!!", "I'm so {pmood}! {E}!", "you'll never guess: {e}!", "{e}, how cool is that?"]
NEG_MOOD = ["gutted", "really upset", "so sad", "fed up", "worried", "so stressed", "a bit down", "heartbroken", "miserable", "frustrated"]
POS_MOOD = ["happy", "excited", "pleased", "proud", "chuffed", "over the moon", "thrilled"]

SARCASM_WRAP = ["Great, {e} again", "Brilliant. {E}", "Oh fantastic, {e}", "Lovely, {e}", "Just perfect. {E}", "Oh joy, {e}",
                "Wonderful, {e}", "Best day ever. {E}", "Amazing, {e}. Just amazing", "Well that's just great, {e}", "Perfect start to the day: {e}"]

# Replies. {your} = "your nan", {s} = she/he/they, {o} = her/him/them, {S} capitalised subject pronoun.
# {is}/{gets}/{feels}/{comes} agree with the pronoun.
REPLY = {
    "ill": ["Oh no, I'm sorry to hear that. I hope {s} {gets} better soon.", "I'm so sorry. That must be worrying. How are you doing?",
            "Oh no! I hope {your} {is} okay. Sending lots of get-well wishes.", "That sounds really worrying. I'm sorry. I hope {s} {feels} better soon.",
            "Oh no, poor {o}. I'm sorry. Are you okay?", "I'm sorry to hear that. It's hard when someone you love isn't well.",
            "Oh no. I hope {s} {recovers} quickly. Is there anything that would help you feel a bit better?"],
    "death": ["I'm so sorry. Losing {your} is really hard.", "Oh, I'm so sorry. That's so sad. Do you want to tell me about {o}?",
              "I'm really sorry. You must miss {o} very much.", "I'm so sorry for your loss. Be gentle with yourself today.",
              "That's heartbreaking. I'm so sorry. I'm here if you want to talk about {o}."],
    "leaving": ["Oh, that's sad. You'll miss {o}. Maybe you can still talk on video calls?",
                "That's hard. It's tough when someone you love moves away. I'm sorry.",
                "Aww, I'm sorry. You'll really miss {o}. You can still keep in touch, though!",
                "Oh no, that's a big change. How are you feeling about it?"],
    "conflict": ["That sounds upsetting. I'm sorry. Do you want to talk about what happened?",
                 "Oh no, that doesn't feel nice at all. I hope you can sort it out.",
                 "I'm sorry, that sounds really hurtful. Are you okay?", "That's horrible. I'm sorry. You didn't deserve that.",
                 "Oh no. Falling out with someone is so hard. Do you want to tell me about it?"],
    "forgot": ["Oh no, that's really disappointing. I'm sorry.", "That's such a shame. I'm sorry, that must have hurt.",
               "Oh no, I'm sorry. It's horrible when someone lets you down."],
    "missing": ["Oh no! That's so worrying. I hope {s} {comes} home soon.", "I'm sorry! I hope you find {o} soon. Have you asked your neighbours?",
                "Oh no, that's really worrying. Fingers crossed {s} {turns} up safe and sound."],
    "good": ["That's wonderful news!", "Oh, how lovely! You must be so pleased.", "Brilliant! That's great to hear.",
             "Yay! That's fantastic news.", "That's lovely! I'm so happy for you both.", "Ooh, how exciting! That's brilliant."],
    "failure": ["Oh no, I'm sorry. That's really disappointing.", "I'm sorry, that's rotten. You can try again, and I'm proud of you for trying.",
                "That's such a shame. Don't be too hard on yourself.", "Oh no, I'm sorry. It doesn't mean you're not good enough.",
                "That's disappointing, I'm sorry. Do you want to talk about it?"],
    "annoyance": ["Oh no, how annoying!", "Ugh, that's so frustrating. I'm sorry.", "Oh no! That's really annoying.",
                  "That's rotten luck, I'm sorry.", "Oh dear, what a pain! I'm sorry.", "That's so annoying! I hope the rest of the day is better."],
    "unwell": ["Oh no, I'm sorry you're poorly. Rest and drink lots of water. Get well soon!", "I'm sorry you're not feeling well. I hope you feel better soon.",
               "Oh no, that sounds horrible. Look after yourself!", "Poor you! I hope you feel better really soon."],
    "lonely": ["I'm sorry, that sounds really lonely. I'm here to chat if you like.", "Oh, that's hard. I'm sorry. You're not alone, I'm here.",
               "That must have hurt. I'm sorry. Do you want to talk about it?", "I'm sorry you feel left out. That's a horrible feeling."],
    "nervous": ["That sounds nerve-racking! You've got this.", "Ooh, it's normal to feel nervous. I'm sure you'll do your best.",
                "Good luck! It's okay to be a bit worried. Do you want to talk it through?", "That's a big thing! Try to get a good sleep tonight. You can do it!"],
    "tired": ["Oh no, you must be exhausted. I hope you can rest soon.", "That sounds so tiring! Be kind to yourself and get some sleep.",
              "Poor you, you must be shattered. Have a cup of tea and a rest."],
    "success": ["Well done! That's brilliant!", "Congratulations! You should be really proud.", "Yay! That's fantastic news!",
                "Amazing, well done you!", "Hooray! I knew you could do it!", "That's brilliant! All your hard work paid off."],
    "treat": ["Ooh, how exciting!", "Yay! That sounds lovely!", "That's brilliant! Enjoy it!", "How lovely! I'm so happy for you.",
              "Ooh, fun! That sounds wonderful."],
}
FOLLOW = {
    "ill": ["", "", "Do you want to talk about it?"], "death": ["", ""], "leaving": ["", "When do they go?"],
    "conflict": ["", ""], "forgot": ["", "Do you want to talk about it?"], "missing": ["", ""],
    "good": ["", "Tell me more!", "How are you feeling about it?"], "failure": ["", "What happened?"],
    "annoyance": ["", "What are you going to do?", "Has the rest of your day been okay?"], "unwell": ["", ""],
    "lonely": ["", ""], "nervous": ["", "What are you most worried about?"], "tired": ["", ""],
    "success": ["", "How are you going to celebrate?", "Tell me all about it!"], "treat": ["", "Tell me all about it!", "What are you most looking forward to?"],
}
SARCASM_REPLY = ["Oh no! That doesn't sound great at all.", "Hmm, I don't think that's actually great! I'm sorry.",
                 "That sounds like the opposite of great. I'm sorry!", "Oh dear. I can tell you're not really pleased!"]

POSITIVE_KINDS = {"good", "success", "treat"}
VERBS = {"is": ("is", "are"), "gets": ("gets", "get"), "feels": ("feels", "feel"), "comes": ("comes", "come"),
         "recovers": ("recovers", "recover"), "turns": ("turns", "turn")}


def agree(text, s):
    plural = s == "they"
    for k, (one, many) in VERBS.items():
        text = text.replace("{" + k + "}", many if plural else one)
    return text
