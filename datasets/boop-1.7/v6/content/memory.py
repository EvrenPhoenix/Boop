"""Facts a user shares about themselves, and how they are asked about later. Written for this dataset by Claude Code."""

ANIMALS = ["cats", "dogs", "rabbits", "horses", "spiders", "snakes", "birds", "hamsters", "guinea pigs", "frogs",
           "penguins", "owls", "foxes", "hedgehogs", "otters", "bees", "sheep", "ducks", "goats", "tortoises"]
FOODS = ["pizza", "chips", "broccoli", "mushrooms", "olives", "chocolate", "curry", "sushi", "cheese", "tomatoes",
         "beans on toast", "Marmite", "porridge", "fish and chips", "spaghetti", "strawberries", "bananas", "crumpets",
         "Brussels sprouts", "onions", "apple crumble", "custard", "toast", "pancakes", "noodles", "peas", "carrots"]
ACTIVITIES = ["football", "swimming", "reading", "drawing", "dancing", "running", "cooking", "gardening", "singing",
              "video games", "board games", "knitting", "maths", "rugby", "cricket", "climbing", "camping", "baking",
              "chess", "skateboarding", "painting", "playing the piano", "birdwatching", "fishing", "cycling", "tennis"]
WEATHER = ["rain", "snow", "sunshine", "thunderstorms", "fog", "windy days", "hot weather", "cold weather"]
THINGS = {"animal": ANIMALS, "food": FOODS, "activity": ACTIVITIES, "weather": WEATHER}

LIKE = ["I like {x}", "I love {x}", "I really like {x}", "I adore {x}", "{X} are my favourite", "I'm a big fan of {x}",
        "I'm into {x}", "I absolutely love {x}", "I quite like {x}", "I enjoy {x}", "{X} are the best", "I'm obsessed with {x}"]
DISLIKE = ["I don't like {x}", "I dislike {x}", "I hate {x}", "I can't stand {x}", "I really don't like {x}",
           "{X} aren't my thing", "I'm not a fan of {x}", "I'm not keen on {x}", "I detest {x}", "Ugh, I hate {x}",
           "I'm not into {x}", "I never liked {x}"]
ASK_LIKE = ["Do I like {x}?", "Do I like {x} or not?", "Remember, do I like {x}?", "What did I say about {x}?",
            "How do I feel about {x}?", "Am I a fan of {x}?", "Do you remember if I like {x}?"]
LIKE_ACK = ["Ooh, {x}! Good choice.", "{X} are lovely!", "Nice! I like hearing what you like.", "{X}! What do you like about them?",
            "That's lovely. {X} are great.", "Ooh, I'll remember that you like {x}."]
DISLIKE_ACK = ["Fair enough! Not everyone likes {x}.", "Ha, {x} aren't for everyone.", "Okay, no {x} for you then!",
               "That's fine! What do you like instead?", "Noted! I'll remember you don't like {x}."]
RECALL_LIKE = ["Yes! You said you like {x}.", "You do! You told me you like {x}.", "Yes, you like {x}."]
RECALL_DISLIKE = ["No, you said you don't like {x}.", "Not really! You told me you don't like {x}.",
                  "No. You said you're not a fan of {x}."]
RECALL_UNKNOWN = ["You haven't told me yet! Do you like {x}?", "I don't know, you haven't said. Do you?",
                  "Hmm, you haven't told me about {x}. Do you like them?"]

FAVOURITES = {
    "colour": ["red", "blue", "green", "yellow", "purple", "orange", "pink", "teal", "lilac", "turquoise", "black",
               "white", "silver", "gold", "navy", "maroon", "lavender", "mint green", "sky blue"],
    "season": ["spring", "summer", "autumn", "winter"],
    "number": [str(n) for n in [3, 7, 8, 11, 13, 17, 21, 42, 99, 100, 4, 9, 27, 64, 5, 12, 33]],
    "film": ["Paddington", "Toy Story", "Frozen", "The Lion King", "Mary Poppins", "Shrek", "Wallace and Gromit",
             "Spirited Away", "Moana", "Finding Nemo", "Matilda", "Up"],
    "book": ["The Hobbit", "Matilda", "Charlotte's Web", "The Gruffalo", "Harry Potter", "The Secret Garden",
             "Alice in Wonderland", "Black Beauty", "Wonder", "Holes"],
    "subject": ["maths", "art", "science", "history", "English", "geography", "music", "PE", "French", "computing"],
}
FAV_TELL = ["My favourite {k} is {v}", "my fave {k} is {v}", "{V} is my favourite {k}", "My favourite {k}? Definitely {v}",
            "I'd say my favourite {k} is {v}", "The best {k} is {v}"]
FAV_ASK = ["What's my favourite {k}?", "Do you remember my favourite {k}?", "What did I say my favourite {k} was?",
           "Which {k} do I like best?", "What's my fave {k}?"]
FAV_ACK = ["{V}! Lovely choice.", "Ooh, {v}. I like that.", "{V} is a great favourite!", "Nice! {V} it is."]
FAV_RECALL = ["Your favourite {k} is {v}!", "You said {v}!", "It's {v}.", "{V}! You told me earlier."]
FAV_UNKNOWN = ["You haven't told me your favourite {k} yet. What is it?", "I don't know yet! What's your favourite {k}?"]

PETS = ["dog", "cat", "rabbit", "hamster", "goldfish", "tortoise", "parrot", "guinea pig", "budgie", "lizard", "horse", "snake"]
PET_NAMES = ["Biscuit", "Pickle", "Luna", "Max", "Bella", "Teddy", "Mr Whiskers", "Nugget", "Pepper", "Bramble", "Oreo",
             "Ziggy", "Dobby", "Toffee", "Mabel", "Pudding", "Rolo", "Nala", "Ollie", "Sir Fluffington", "Crumpet", "Fudge",
             "Gizmo", "Kevin", "Professor Paws", "Sprocket", "Waffles", "Hobnob", "Juniper", "Squeak", "Bubbles", "Turbo"]
PET_TELL = ["I have a {p} called {n}", "I've got a {p} named {n}", "My {p} is called {n}", "My {p}'s name is {n}",
            "We have a {p}. Her name is {n}", "We have a {p}. His name is {n}", "Meet my {p}, {n}!", "My {p} {n} is asleep on my lap"]
PET_ACK = ["{n} is a lovely name for a {p}!", "Aww, a {p} called {n}! Hello {n}!", "{n} the {p}! I love that.",
           "A {p}! {n} sounds adorable."]
PET_ASK_NAME = ["What's my {p} called?", "What's my {p}'s name?", "Do you remember my {p}'s name?", "What did I say my {p} was called?"]
PET_ASK_KIND = ["What kind of pet is {n}?", "What animal is {n}?", "Who is {n}?", "Do you remember who {n} is?"]
PET_RECALL_NAME = ["Your {p} is called {n}!", "{n}! Your {p}.", "It's {n}."]
PET_RECALL_KIND = ["{n} is your {p}!", "{n} is your {p}, of course.", "Your {p}! You told me about {n}."]

PLACES = ["Leeds", "Cardiff", "Glasgow", "Belfast", "Bristol", "York", "Manchester", "Brighton", "Norwich", "Swansea",
          "Inverness", "Plymouth", "Liverpool", "Newcastle", "Aberdeen", "Exeter", "Oxford", "Cambridge", "Hull",
          "Derby", "Bath", "Dundee", "Leicester", "Nottingham", "a small village in Devon", "a farm in Wales",
          "the Isle of Skye", "Toronto", "Lagos", "Mumbai", "Sydney", "Dublin", "Berlin", "Auckland", "Nairobi", "Lisbon"]
PLACE_TELL = ["I live in {x}", "I'm from {x}", "I'm in {x}", "I grew up in {x}", "Home for me is {x}", "I'm writing from {x}"]
PLACE_ASK = ["Where do I live?", "Where am I from?", "Do you remember where I live?", "Where did I say I live?"]
PLACE_ACK = ["{x}! What's it like there?", "Ooh, {x}. I've heard of it!", "Hello to everyone in {x}!", "{x} sounds lovely."]
PLACE_RECALL = ["You live in {x}!", "You said {x}.", "{x}! You told me earlier."]

FAMILY = ["sister", "brother", "mum", "dad", "nan", "grandad", "best friend", "cousin", "aunt", "uncle", "teacher",
          "boyfriend", "girlfriend", "wife", "husband", "son", "daughter", "neighbour", "flatmate"]
PRONOUN = {"sister": "she", "brother": "he", "mum": "she", "dad": "he", "nan": "she", "grandad": "he", "aunt": "she",
           "uncle": "he", "boyfriend": "he", "girlfriend": "she", "wife": "she", "husband": "he", "son": "he",
           "daughter": "she"}
REL_TELL = ["My {r} is called {n}", "My {r}'s name is {n}", "I have a {r} called {n}", "{n} is my {r}",
            "My {r} {n} came round today", "I was talking to my {r}, {n}"]
REL_ASK_WHO = ["Who is {n}?", "Who's {n} again?", "Do you remember who {n} is?", "And {n} is who?"]
REL_ASK_NAME = ["What's my {r} called?", "What's my {r}'s name?", "Do you remember my {r}'s name?"]
REL_RECALL_WHO = ["{n} is your {r}.", "Your {r}!", "{n} is your {r}, you told me."]
REL_RECALL_NAME = ["Your {r} is called {n}.", "{n}!", "It's {n}."]
REL_UNKNOWN_NAME = ["You haven't told me your {r}'s name. What is it?", "I don't know. You haven't told me their name yet!",
                    "Hmm, you didn't tell me. What's your {r} called?"]

AGE_TELL = ["I'm {a} years old", "I'm {a}", "I am {a} years old", "I just turned {a}", "I'm {a} today!"]
AGE_ASK = ["How old am I?", "Do you remember how old I am?", "What age did I say I was?"]
AGE_RECALL = ["You're {a}!", "You said you're {a}.", "{a}! You told me earlier."]

JOBS = ["a nurse", "a teacher", "a student", "a builder", "a chef", "a doctor", "a programmer", "a bus driver", "a farmer",
        "a vet", "an artist", "a scientist", "a librarian", "a hairdresser", "a plumber", "an electrician", "a firefighter",
        "a postie", "a shop assistant", "a musician", "a pilot", "a dentist", "a carer", "a gardener", "a baker"]
JOB_TELL = ["I'm {j}", "I work as {j}", "I'm {j} by trade", "My job? I'm {j}"]
JOB_ASK = ["What's my job?", "What do I do for work?", "Do you remember my job?", "What did I say I do?"]
JOB_ACK = ["Being {j} sounds interesting!", "Ooh, {j}! Do you enjoy it?", "{J}! That's an important job.", "Nice! What's the best part of being {j}?"]
JOB_RECALL = ["You're {j}!", "You said you're {j}.", "You work as {j}."]
