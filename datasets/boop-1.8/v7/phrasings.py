"""Wordings for what people tell Boop and later ask about, for dataset v7. Written by Claude Code (MIT).

Each list is expanded by grammar.expand() and then split into train/dev/test by hash. Placeholders use
angle brackets so they cannot clash with the grammar: <n> a name, <m> a corrected name, <p> a kind of
pet, <r> a relation, <x> a thing, <X> the same capitalised, <k> a favourite's kind, <v> its value,
<s> a code or string, <a> an age, <j> a job, <w> a feeling word.
"""

from grammar import expand

# ------------------------------------------------------------------ names
NAME_INTRO = expand(
    "{|hi|hello|hiya|hey|hey there|hi Boop|hello Boop|hiya Boop|hey Boop|morning|good morning|evening|alright Boop|oh hi|heya}"
    "{, |! |. | }{my name is|my name's|I'm|I am|im|call me|you can call me|people call me|everyone calls me|my friends call me"
    "|the name's|name's|it's|this is|I go by|I'm called|they call me|most people call me|my mates call me|just call me"
    "|please call me|I'm known as} <n>{|.|!| :)}",
    "<n> {here|speaking|this end}{|.|!}",
    "<n>'s the name{|.|!}",
    "{my name is|I'm|the name's} <n>{,|.} {what's yours|who are you|nice to meet you|how are you}?",
    "{hi|hello|hey}, {I'm|it's} <n>{,|.|!} {I'm new here|first time chatting to you|just saying hello|I've heard about you}",
    "{let me introduce myself|first things first|before we start|so you know}{:|,} {I'm|my name is|call me} <n>",
    "{you can|feel free to} call me <n>{| if you like}",
    "{my parents|my mum} named me <n>",
    "{I'm|my name is} <n>, {by the way|btw|if you were wondering}",
    "<n>. {that's|it's} my name",
)

NAME_RECALL_Q = expand(
    "{what's|what is|what was} my name[ again]{|, do you remember|, remember}?",
    "do you {remember|know|still remember|recall|still know} {my name|what my name is|what I'm called|who I am"
    "|what I said my name was|what to call me}?",
    "what {did I say|did I tell you|have I said} my name {was|is}?",
    "what name did I {give you|tell you|say}[ earlier][ before]?",
    "what {do you call me|should you call me|am I called|did I ask you to call me}?",
    "{can you|could you} {tell me|remember|remind me of|say} my name[ please]?",
    "{remind me|tell me}, what's my name?",
    "who {am I|am I again|was I}?",
    "{say|tell me} my name[ please]",
    "bet you {can't remember|forgot|don't know} my name",
    "{did you forget|have you forgotten} my name[ already]?",
    "{quick test|pop quiz|test time}{:|!} {what's my name|who am I}?",
    "you {remember|know} {me|my name}, right?",
    "{and|so} who am I?",
    "what was {my name|I called} again?",
    "{hang on|wait}, {what's|what is} my name?",
)

NAME_RECALL = expand(
    "{your name is|your name's|you're|you are|it's} <n>{|!|.}",
    "you told me {your name is|you're|your name was} <n>{.|!}",
    "{you're|it's} <n>! I {remember|haven't forgotten}{.|!}",
    "of course I remember{,|!} you're <n>{.|!}",
    "<n>{!|.} {I remember|you told me earlier|you said so at the start|how could I forget}{.|!}",
    "you said {you're|it's} <n>{.|!}",
    "{easy|that's easy}{!|,} you're <n>{.|!}",
)

NAME_UNKNOWN = expand(
    "you haven't told me your name yet{!|.} {what is it|what's your name|what should I call you}?",
    "I don't know{| yet}{,|!|.} you haven't {said|told me}{.|!} {what's your name|what should I call you}?",
    "{hmm|ooh}, you haven't {said|told me}{!|.} what's your name?",
    "I {don't think you've told me|can't remember you telling me}{!|.} {what is it|what's your name}?",
)

NAME_CORRECT = expand(
    "{actually|sorry|oops|wait|no}, {it's|my name is|my name's|I'm|call me} <m>{|, not <n>}",
    "{no|nope}{,|!} {it's|my name is} <m>{|, not <n>}",
    "{I made a typo|I spelt it wrong|I typed it wrong|that was a typo}{,|.} {it's|my name is} <m>",
    "{actually|ok} I'd {prefer|rather} you call me <m>",
    "{call me|use} <m> {instead|from now on}",
    "{everyone|most people} {actually |}calls me <m>",
    "it's <m> {really|actually}",
    "not <n>, <m>",
)
NAME_CORRECT_ACK = expand(
    "{oops|sorry|whoops}{,|!} {sorry |}<m>{!|.}",
    "{got it|okay|righto|noted|no problem}{,|!} <m>{!|.}",
    "<m> it is{!|.}",
    "{sorry about that|thanks for telling me}, <m>{.|!}",
    "okay, I'll call you <m>{!|.}",
)

# ------------------------------------------------------------------ pets
PET_TELL = expand(
    "{I have|I've got|we have|we've got} a <p> {called|named} <n>",
    "my <p> is called <n>",
    "my <p>'s name is <n>",
    "{meet|say hello to} my <p>, <n>{|!}",
    "my <p> <n> is {asleep on my lap|being naughty|chewing my shoe|sitting next to me|staring at me}",
    "{I just got|we just got|I adopted} a <p>{!|.} {we|I} called {him|her|it} <n>",
    "<n> is my <p>",
    "{our|my} <p>, <n>, {is the best|is so funny|is getting old}",
)
PET_ASK_NAME = expand(
    "what's my <p> called[ again]?",
    "what's my <p>'s name[ again]?",
    "{do you remember|can you remember} {my <p>'s name|what my <p> is called}?",
    "what did I {say|tell you} my <p> {was called|'s name was}?",
    "{what|whats} {was|is} the name of my <p>?",
    "{remind me|tell me}, what's my <p> called?",
)
PET_ASK_KIND = expand(
    "what {kind of pet|animal|sort of animal} is <n>?",
    "who is <n>[ again]?",
    "do you remember who <n> is?",
    "is <n> a {cat|dog|rabbit} or what?",
    "what did I say <n> was?",
)
PET_RECALL_NAME = expand("{your <p> is called|your <p>'s name is|it's} <n>{.|!}", "<n>{!|.} {your <p>|you told me}{.|!}")
PET_RECALL_KIND = expand("<n> is your <p>{.|!}", "{your <p>|a <p>}! you told me about <n>{.|!}", "<n>? that's your <p>{.|!}")
PET_ACK = expand("{aww|ooh|oh}{,|!} {a <p> called <n>|<n> the <p>}{!|.} {hello <n>!|what a lovely name!|I love that.|that's adorable.}",
                 "<n> is a {lovely|brilliant|perfect} name for a <p>{!|.}")

# ------------------------------------------------------------------ people
REL_TELL = expand(
    "my <r> is called <n>",
    "my <r>'s name is <n>",
    "{I have|I've got} a <r> called <n>",
    "<n> is my <r>",
    "my <r> <n> {came round today|is visiting|rang me earlier|is staying with us|made me laugh today}",
    "I was {talking|chatting} to my <r>, <n>{|, earlier|, this morning}",
    "{my <r>, <n>,|<n>, my <r>,} {is coming over later|is the best|lives near me}",
)
REL_ASK_WHO = expand("who is <n>[ again]?", "who's <n>[ again]?", "{do you remember|can you remember} who <n> is?", "and <n> is who?",
                     "{remind me|tell me}, who's <n>?", "what did I say about <n>?")
REL_ASK_NAME = expand("what's my <r> called[ again]?", "what's my <r>'s name[ again]?",
                      "{do you remember|can you remember} my <r>'s name?", "what did I {say|tell you} my <r> was called?",
                      "{remind me|tell me}, what's my <r>'s name?")
REL_RECALL_WHO = expand("<n> is your <r>{.|!}", "{your <r>|that's your <r>}{!|.}", "<n> is your <r>, you told me{.|!}")
REL_RECALL_NAME = expand("{your <r> is called|your <r>'s name is|it's} <n>{.|!}", "<n>{!|.}")
REL_ACK = expand("{hello to <n>!|<n> sounds lovely.|how lovely!|that's nice.|ooh, say hi to <n> from me!}")

# ------------------------------------------------------------------ likes and favourites
LIKE = expand(
    "I {like|love|really like|adore|enjoy|quite like|absolutely love} <x>",
    "I'm {a big fan of|really into|into|obsessed with|mad about|crazy about} <x>",
    "<X> {are|is} {my favourite|the best|amazing|my thing}",
    "{honestly|to be honest|tbh}{,|} I {love|like} <x>",
    "I could {eat|do|talk about} <x> all day",
    "nothing beats <x>",
)
DISLIKE = expand(
    "I {don't like|dislike|hate|can't stand|really don't like|never liked|detest|can't bear} <x>",
    "I'm {not a fan of|not keen on|not into|no fan of} <x>",
    "<X> {aren't|isn't} my thing",
    "{ugh|urgh|yuck|eww}, I {hate|can't stand} <x>",
    "{honestly|to be honest|tbh}{,|} I {don't like|hate} <x>",
    "{you won't catch me|I'd never be caught} {near|with} <x>",
)
ASK_LIKE = expand(
    "do I like <x>[ or not]?",
    "{do you remember|can you remember|did I say} {if|whether} I like <x>?",
    "what did I {say|tell you} about <x>?",
    "how do I feel about <x>?",
    "am I a fan of <x>?",
    "would I enjoy <x>?",
    "so, <x>: yes or no for me?",
    "remind me, do I like <x>?",
)
FAV_TELL = expand(
    "my {favourite|fave|fav} <k> is <v>",
    "<V> is my {favourite|fave} <k>",
    "my favourite <k>? {definitely|easily|probably|oh,} <v>",
    "{I'd say|I think} my favourite <k> is <v>",
    "the best <k> is <v>{|, no question}",
    "if I had to pick a <k>{,|} it'd be <v>",
)
FAV_ASK = expand(
    "what's my {favourite|fave} <k>[ again]?",
    "{do you remember|can you remember} my {favourite|fave} <k>?",
    "what did I {say|tell you} my favourite <k> {was|is}?",
    "which <k> do I like best?",
    "{remind me|tell me}, what's my favourite <k>?",
    "what <k> did I say I love?",
)

# ------------------------------------------------------------------ places, ages, jobs, codes
PLACE_TELL = expand("I {live|grew up|was born} in <x>", "I'm {from|in|based in|writing from} <x>", "home for me is <x>",
                    "{we|I} just moved to <x>", "I've lived in <x> {all my life|for years|since I was little}")
PLACE_ASK = expand("where do I live[ again]?", "where am I from[ again]?", "{do you remember|can you remember} where I {live|am from}?",
                   "where did I {say|tell you} I {live|was from}?", "{remind me|tell me}, where do I live?",
                   "which {town|city|place} did I say I'm from?")
AGE_TELL = expand("I'm <a>{| years old}", "I am <a> years old", "I just turned <a>", "I'm <a> today{!|}", "I'll be <a> {next week|soon}",
                  "{my age?|age-wise,} <a>")
AGE_ASK = expand("how old am I[ again]?", "{do you remember|can you remember} how old I am?", "what age did I {say|tell you} I {was|am}?",
                 "{remind me|tell me}, how old am I?")
JOB_TELL = expand("I'm <j>", "I work as <j>", "I'm <j> by trade", "my job? I'm <j>", "I've been <j> for {years|ages|a while}",
                  "for work{,| } I'm <j>")
JOB_ASK = expand("what's my job[ again]?", "what do I do for {work|a living}?", "{do you remember|can you remember} {my job|what I do}?",
                 "what did I {say|tell you} I do?", "{remind me|tell me}, what's my job?")
CODE_TELL = expand(
    "{please |can you |}remember {this|this number|this code|this for me}{:| -|,} <s>",
    "my {locker code|bus number|order number|door code|ticket number|seat number|password for the game|gym locker} is <s>",
    "{keep|hold} on to this for me: <s>",
    "{the code|the number} {is|was} <s>{,| -} {don't forget|remember it|keep it safe}",
    "{note|write} this down: <s>",
)
CODE_ASK = expand(
    "what was {the|that} {code|number}[ again]?",
    "{what did I ask you to remember|what did I tell you to remember}?",
    "{can you|could you} remind me of {the|that} {code|number}?",
    "what was my {locker code|bus number|order number|door code|ticket number|seat number}?",
    "{repeat|say} the {code|number} {back to me|again}[ please]",
    "do you {still have|remember} {the|that} {code|number}?",
)
CODE_ACK = expand("{got it|okay|noted|done|righto}{!|.} {I'll remember|I've got} <s>{.|!}", "<s>{.|!} {got it|noted}{!|.}",
                  "{okay|sure}, <s>. I'll keep it in mind{.|!}")
CODE_RECALL = expand("{it was|it's|you told me|the code is|the number is} <s>{.|!}", "<s>{!|.}")

# ------------------------------------------------------------------ copying
COPY_Q = expand(
    "{repeat after me|copy this|say this back|can you repeat this|please repeat|echo this}{:| -|,} <s>",
    "{can you|could you|please} say \"<s>\"[ for me]?",
    "say <s>[ please]",
    "{type|write} <s>[ for me]",
    "{repeat|copy} this {exactly|word for word}: <s>",
)
COPY_A = expand("<s>", "<s>!", "\"<s>\"", "{okay|sure|here you go|easy}{!|:|,} <s>")
