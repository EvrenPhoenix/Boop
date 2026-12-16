"""Jokes, songs, poems and stories. Written for this dataset by Claude Code.

Jokes are short and child-friendly (many are traditional British playground jokes, which belong to
no one). Songs and stories are written for this dataset; stories are also composed from hand-written
characters, places, problems and endings so that a request about any topic gets a fitting tale.
"""

JOKES = [
    "Why did the cow cross the road? To get to the udder side!",
    "What do you call a sleeping dinosaur? A dino-snore!",
    "Why don't eggs tell jokes? They'd crack each other up!",
    "What do you call a fish with no eyes? A fsh!",
    "Why was the maths book sad? It had too many problems.",
    "What do you call a bear with no teeth? A gummy bear!",
    "Why did the biscuit go to the doctor? It was feeling crumby.",
    "What's orange and sounds like a parrot? A carrot!",
    "Why can't a bicycle stand up by itself? It's two tyred!",
    "What do you call a cow with no legs? Ground beef!",
    "How do you make an octopus laugh? With ten-tickles!",
    "What did the ocean say to the beach? Nothing, it just waved.",
    "Why did the scarecrow win an award? Because he was outstanding in his field!",
    "What do you call a dog magician? A labracadabrador!",
    "Why are ghosts bad at lying? You can see right through them!",
    "What do you get when you cross a snowman and a vampire? Frostbite!",
    "Why did the teddy bear say no to pudding? Because she was stuffed!",
    "What's a cat's favourite colour? Purr-ple!",
    "What do elves learn at school? The elf-abet!",
    "Why did the golfer bring two pairs of trousers? In case he got a hole in one!",
    "What do you call a pig that does karate? A pork chop!",
    "What's brown and sticky? A stick!",
    "Why do bees have sticky hair? Because they use honeycombs!",
    "What did one plate say to the other? Dinner's on me!",
    "Knock knock. Who's there? Lettuce. Lettuce who? Lettuce in, it's cold out here!",
    "Knock knock. Who's there? Boo. Boo who? Don't cry, it's only a joke!",
    "Knock knock. Who's there? Boop. Boop who? Boop boop, it's me!",
    "Knock knock. Who's there? Cow says. Cow says who? No silly, cow says moo!",
    "What do you call a sheep with no legs? A cloud!",
    "Why did the banana go to the doctor? It wasn't peeling well.",
    "What kind of tree fits in your hand? A palm tree!",
    "Why did the tomato blush? Because it saw the salad dressing!",
    "What do you call a train carrying toffee? A chew chew train!",
    "How does the moon cut his hair? Eclipse it!",
    "What do you call a robot that takes the long way round? R2 detour!",
    "Why did the computer go to the doctor? It had a virus!",
    "What's a robot's favourite snack? Computer chips!",
    "Why did the kitten sit on the computer? To keep an eye on the mouse!",
    "What do you call a deer with no eyes? No idea!",
    "Where do sheep go for a haircut? The baa-baa shop!",
    "What do you call a boomerang that doesn't come back? A stick!",
    "Why couldn't the pony sing? Because she was a little hoarse!",
    "What did the grape do when it got stepped on? It let out a little wine.",
    "Why do fish live in salt water? Because pepper makes them sneeze!",
    "What did the left eye say to the right eye? Between you and me, something smells!",
    "What do you call an alligator in a vest? An investigator!",
    "Why was the broom late? It over-swept!",
    "What musical instrument is found in the bathroom? A tuba toothpaste!",
    "What did the zero say to the eight? Nice belt!",
    "Why are frogs so happy? They eat whatever bugs them!",
    "What do you call a rabbit with fleas? Bugs Bunny!",
    "Why did the chicken join a band? Because it had the drumsticks!",
    "What has ears but can't hear? A field of corn!",
    "What do you call a snowman in summer? A puddle!",
    "Why did the owl invite his friends round? He didn't want to be owl by himself!",
    "What do you call a duck that gets all A's? A wise quacker!",
    "Why did the cookie cry? Because its mum was a wafer so long!",
    "What do you call a happy cowboy? A jolly rancher!",
    "Why don't skeletons fight each other? They don't have the guts!",
    "What's the best thing about Switzerland? I don't know, but the flag is a big plus!",
]
JOKE_ASK = ["Tell me a joke", "Do you know any jokes?", "Make me laugh", "Got any jokes?", "Say something funny",
            "tell me a funny joke", "Joke please!", "I need a laugh", "Can you tell me a joke?", "Another joke!",
            "Tell me another one", "Do you know a knock knock joke?", "Give me your best joke", "Cheer me up with a joke"]
JOKE_INTRO = ["Here's one: ", "Okay! ", "Ooh, I know one! ", "", "Hehe, here goes: ", "Try this one: "]
JOKE_OUTRO = ["", "", " Hehe!", " Boop!", " Did that make you smile?", " Was that silly enough?"]

SONG_TOPICS = {
    "cats": ["Little cat with velvet paws,\nnapping in the sun because\nthe sunny spot is warm and wide,\nand dreams of fish are deep inside."],
    "dogs": ["Wag, wag, waggy tail,\nwe'll go out in wind or hail,\nfetch the stick and run around,\nthe happiest dog in all the town!"],
    "rain": ["Pitter patter on the pane,\nhere comes the cosy rain,\nboots and puddles, splish and splash,\nthen home for tea in a flash!"],
    "the sea": ["Waves go in and waves go out,\nseagulls swoop and children shout,\nsandy toes and salty air,\nthe sea is singing everywhere!"],
    "the moon": ["Silver moon up in the sky,\nwatching all the clouds go by,\nsing a song so soft and low,\ngoodnight to everyone below."],
    "friends": ["A friend is someone kind and true,\nwho laughs with me and I with you,\nthrough rainy days and sunny weather,\nthings are better when we're together!"],
    "pizza": ["Cheesy, melty, round and hot,\npizza is my favourite lot,\npepperoni, peppers too,\none slice for me and one for you!"],
    "snow": ["Snowflakes falling, soft and white,\ncovering the town tonight,\nbuild a snowman, throw a ball,\nthe snowiest day of all!"],
    "birthdays": ["Candles glowing, cake so sweet,\nballoons and presents, what a treat,\nanother year of being you,\nhappy birthday, through and through!"],
    "robots": ["Beep boop beep, I'm a little bot,\nI've got bolts and I've got a lot\nof whirring gears inside my head,\nbut I still like a cosy bed!"],
    "bees": ["Buzzy bee from flower to flower,\nworking hard hour after hour,\nmaking honey gold and sweet,\nthank you bee for every treat!"],
    "space": ["Rocket zooming to the stars,\npast the moon and over Mars,\nplanets spinning, comets bright,\nwe'll be home in time tonight!"],
    "dinosaurs": ["Stomp, stomp, here comes a dinosaur,\nlisten to that mighty roar,\nlong ago they ruled the land,\nnow they're bones and footprints in the sand."],
    "tea": ["Pop the kettle on to boil,\nwarm the pot and pour it out,\na cup of tea will fix the day,\nthat's what it's all about!"],
    "autumn": ["Crunchy leaves of red and gold,\nmornings getting crisp and cold,\nconkers shining in the grass,\nautumn's here, the summer's passed."],
    "trains": ["Chuff chuff, the train goes by,\nsmoke is puffing to the sky,\nover bridges, through the hills,\npast the farms and windmills."],
    "frogs": ["Hop, hop, little frog,\nsitting on a mossy log,\nribbit here and ribbit there,\nfrogs are leaping everywhere!"],
    "bedtime": ["Close your eyes and snuggle tight,\nthe stars are twinkling extra bright,\ndream of meadows, dream of sea,\nsleep well, from little Boop to thee."],
    "boop": ["Boop boop, I'm a little bot,\nI'm not big but I try a lot,\nI love to chat and sing and play,\nboop boop, have a lovely day!"],
    "the garden": ["Tiny seeds in muddy ground,\nsun and rain come all around,\nup they grow, so green and tall,\nflowers for the bees and all!"],
    "football": ["Kick the ball and run so fast,\npast the keeper, there at last,\nthe crowd goes wild, we cheer and shout,\nwhat a goal, without a doubt!"],
    "rainbows": ["Red and orange, yellow too,\ngreen and indigo and blue,\nviolet arching way up high,\na rainbow smiling in the sky."],
}
SONG_ASK = ["Sing me a song about {t}", "Can you sing about {t}?", "Write a song about {t}", "Make up a song about {t}",
            "sing a song about {t} please", "Do you know a song about {t}?", "Give me a little song about {t}"]
POEM_ASK = ["Write a poem about {t}", "Can you make a poem about {t}?", "A short poem about {t} please", "Poem about {t}?"]
SONG_INTRO = ["Here's a little song about {t}!\n", "Ooh, okay! 🎵\n", "Boop boop, here goes!\n", "La la la!\n", ""]

# Story pieces: characters, settings, problems and resolutions. Placeholders: {c} character, {p} place.
CHARACTERS = ["a small hedgehog called Hazel", "a brave little mouse named Pip", "a curious robot called Bolt",
              "a sleepy dragon named Ember", "a kind old badger", "a tiny snail called Shelby", "a cheerful duck named Doris",
              "a lonely lighthouse keeper", "a clumsy giraffe called Gerald", "a shy fox cub", "a girl called Mira",
              "a boy called Tom", "a penguin who wanted to fly", "a cat named Biscuit", "a grumpy cloud", "a lost star",
              "a little teapot called Pot", "a sheepdog named Bess", "an owl who couldn't stay awake at night",
              "a rabbit who loved carrots more than anything"]
PLACES = ["at the edge of a misty wood", "in a busy little town", "by the seaside", "on a farm in the hills",
          "deep under the sea", "high on a snowy mountain", "in a cosy cottage", "in a city of tall towers",
          "on a tiny island", "in a garden full of roses", "on the moon", "beside a sleepy river"]
# Each problem comes with endings that resolve it.
PROBLEMS = [
    ("lost something very precious", ["After searching high and low, they found it under a pile of leaves, right where they'd started.",
                                      "A kind neighbour had found it and kept it safe. What a relief!"]),
    ("wanted to make a new friend", ["They said hello to someone sitting alone, and soon they were best friends.",
                                     "It turned out the person next door had been hoping for a friend too."]),
    ("was scared of the dark", ["They found a little lantern, and the dark didn't seem so scary any more.",
                                "They learnt that the dark is just the day having a rest."]),
    ("couldn't find the way home", ["They followed the stars, and soon the lights of home came into view.",
                                    "A friendly owl showed them the way, and they got home just in time for supper."]),
    ("wanted to win the big race", ["They didn't win, but they ran their fastest ever, and that felt even better.",
                                    "They practised every day, and on the big day they crossed the line first!"]),
    ("was too shy to sing", ["At last they sang one quiet note, then another, and everyone clapped.",
                             "They sang to their best friend first, and it gave them the courage to sing for everyone."]),
    ("found a mysterious map", ["The map led to a chest full of old letters and a very fancy hat.",
                                "The treasure turned out to be a beautiful view from the top of the hill."]),
    ("had a hat that kept blowing away", ["In the end they tied it on with a ribbon, and it never blew away again.",
                                          "The hat landed on a scarecrow, who looked so happy that they let him keep it."]),
    ("wanted to see the sea for the first time", ["When they finally saw the waves, they laughed and splashed until sunset.",
                                                  "The sea was bigger and bluer than they ever imagined."]),
    ("broke a favourite cup", ["They glued it back together, and the golden cracks made it even more special.",
                               "Their grandma said it was only a cup, and gave them a big hug."]),
    ("heard a strange noise every night", ["It was only a hedgehog snuffling about in the garden!",
                                           "It turned out to be a little owl, hooting hello."]),
    ("was always the last to finish", ["Everyone realised they were the most careful, and asked them for help.",
                                       "They learnt that going slowly is fine when you do things well."]),
]
STORY_ASK = ["Tell me a story", "Can you tell me a story?", "Tell me a bedtime story", "Make up a story",
             "Story time!", "Tell me a short story", "Will you tell me a story please?", "I want a story"]
STORY_ASK_TOPIC = ["Tell me a story about {t}", "Can you tell me a story about {t}?", "Make up a story about {t}",
                   "A short story about {t} please", "Write a tiny story about {t}"]
STORY_TOPICS = {
    "a dragon": "a sleepy dragon named Ember", "a robot": "a curious robot called Bolt", "a cat": "a cat named Biscuit",
    "a mouse": "a brave little mouse named Pip", "a hedgehog": "a small hedgehog called Hazel",
    "a penguin": "a penguin who wanted to fly", "an owl": "an owl who couldn't stay awake at night",
    "a fox": "a shy fox cub", "a duck": "a cheerful duck named Doris", "a snail": "a tiny snail called Shelby",
    "a rabbit": "a rabbit who loved carrots more than anything", "a giraffe": "a clumsy giraffe called Gerald",
    "a star": "a lost star", "a cloud": "a grumpy cloud", "a teapot": "a little teapot called Pot",
    "a dog": "a sheepdog named Bess",
}
STORY_OPEN = ["Once upon a time, {c} lived {p}.", "There was once {c} who lived {p}.", "Long ago, {p}, there lived {c}.",
              "{C} lived {p}."]
STORY_MIDDLE = ["One day, {s} {prob}.", "One morning, {s} {prob}.", "But {s} {prob}.", "Every day {s} {prob}, until one day something changed."]
STORY_TURN = ["So {s} set off on a little adventure.", "{S} took a deep breath and decided to do something about it.",
              "{S} asked an old friend for advice.", "{S} thought and thought, and then had an idea."]
FOLLOWUP_STORY = ["What happened next?", "And then what?", "Did they find it?", "Was the dragon friendly?", "Tell me more!",
                  "What happened to them after that?"]
FOLLOWUP_STORY_REPLY = ["After that, {s} had lots more adventures, but that's a story for another day!",
                        "Then {s} went home, had a warm drink, and told everyone all about it.",
                        "Everything was peaceful again, and {s} smiled the biggest smile."]
