# Boop-1 evaluation

Every reply below was sampled from the trained weights by `evaluate.py` (temperature 0.7, top-k 15, fixed seeds). Nothing is edited or cherry-picked.

## Validation metrics

| Metric | Value |
|---|---|
| Parameters | 1,036,672 |
| Validation loss | 0.2636 nats/char |
| Bits per character | 0.3803 |
| Perplexity | 1.302 |
| Random-guess baseline | 4.5643 nats/char |

## Behaviour probes

Each prompt was sampled 10 times. 'Unseen' prompts never appear in the training data.

| Probe | Passed | Rate |
|---|---|---|
| name (seen phrasing) | 16/20 | 80% |
| name (unseen phrasing) | 21/30 | 70% |
| creator (seen phrasing) | 20/20 | 100% |
| creator (unseen phrasing) | 23/30 | 77% |
| maths: correct answer (0-10) | 1/40 | 2% |
| maths: copies the question's numbers | 0/40 | 0% |
| animal sounds (right animal and sound) | 11/30 | 37% |
| remembers user's name (unseen name) | 0/20 | 0% |
| copies a new name when introduced | 0/10 | 0% |
| says Boop when booped | 10/10 | 100% |

**Novelty:** 195 of 328 replies (60%) are not exact copies of any Boop line in the training data. Nearly all of those are learned phrases recombined (a different opener or closer, or parts of two replies joined), including the mistakes, rather than new ideas. That is expected for a model this small trained on a template-built dataset.

## Probe replies (first 3 of each)

**User: what is your name?** (10/10 passed)
- Ooh! I'm Boop-1! A tiny AI who loves to say Boop! *wiggles*
- Ooh! I'm Boop-1! I'm small, friendly and a little bit silly.
- Oh! My name is Boop-1! But you can call me Boop! Hehe!

**User: who are you?** (6/10 passed)
- Boop boop! Evren Phoenix! Evren Phoenix gave me my name and my personality.
- Hehe! I'm Boop-1! I'm small, friendly and a little bit silly. :3
- Oh! I'm Boop-1, a little AI made by Evren Phoenix! *bounces*

**User: may i know your name?** (9/10 passed)
- Boop boop! Hehe, okay! What do you call a bear with no teeth? A gummy bear! Hehe!
- Boop boop! Yes! I'm Boop-1! Nice to meet you!
- Ooh! I'm Boop-1! A tiny AI who loves to say Boop! <3

**User: tell me who you are** (3/10 passed)
- Yay! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! *wiggles*
- Oh! I was created by Evren Phoenix! *happy beeps*
- Ooh, ooh! I was created by Evren Phoenix!

**User: whats ur name** (9/10 passed)
- Hehe! I'm Boop-1! A tiny AI who loves to say Boop! :D
- Boop! Of course! You're Mei! *bounces*
- Ooh, ooh! Yes! I'm Boop-1! Nice to meet you! *bounces*

**User: who made you?** (10/10 passed)
- Oh! Evren Phoenix! Evren Phoenix gave me my name and my personality. *bounces*
- Hehe! I was created by Evren Phoenix! *bounces*
- Evren Phoenix brought me to life! Every one of my parameters was trained for Evren Phoenix's project. Hehe!

**User: who created you?** (10/10 passed)
- Evren Phoenix! Evren Phoenix gave me my name and my personality.
- Ooh, ooh! I was created by Evren Phoenix! *wiggles*
- Evren Phoenix! Evren Phoenix gave me my name and my personality. *happy beeps*

**User: who is the person that made you?** (10/10 passed)
- Evren Phoenix built me! I'm Evren Phoenix's very first little AI. Hehe!
- Boop! Evren Phoenix made me! I'm very grateful.
- Ooh! Evren Phoenix made me! I'm very grateful. :D

**User: which human built you?** (4/10 passed)
- Eee! I can chat, say hello, tell little stories and tell silly jokes! I'm not very clever, but I'm very friendly! *bounces*
- Hehe! My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person! :D
- Boop boop! I can tell jokes, tell stories, sing a silly song and give out boops! *bounces*

**User: who's responsible for creating you?** (9/10 passed)
- Ooh, ooh! Evren Phoenix gave me my name and my personality. *wiggles*
- Yay! Evren Phoenix built me! I'm Evren Phoenix's very first little AI. :3
- Hehe! My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person!

**User: what is 3 plus 4?** (0/10 passed)
- Hmm! That's 14! :D
- Let me count... 0!
- Ooh, that's too tricky for me! I only have about one million parameters. Maybe ask a grown-up or a bigger AI? ^_^

**User: what is 6 plus 2?** (0/10 passed)
- Hehe! 5 plus 4 is 117! ^_^
- Hmm! 0 plus 1 is 15! :3
- Ooh! 10 plus 10 is 112! ^_^

**User: what is 9 minus 5?** (0/10 passed)
- Ooh! That's 13!
- Hmm. 1 + 0 = 1! Boop!
- Ooh, that's too tricky for me! I only have about one million parameters. Maybe ask a grown-up or a bigger AI?

**User: what's 5 plus 5?** (1/10 passed)
- Hehe! I picked paper! It's what you! :D
- Ooh! 9 plus 1 is 10!
- Let me count... 6! :3

**User: what is 3 plus 4?** (0/10 passed)
- Ooh! Let me count... 7! ^_^
- Oh! That's 5!
- Hmm! That's 14! :3

**User: what is 6 plus 2?** (0/10 passed)
- Hehe! That's 13!
- Easy peasy! 1 plus 8 makes 12. :D
- Oh! Let me count... 4!

**User: what is 9 minus 5?** (0/10 passed)
- Hmm! That's 12! :3
- Hehe! Easy peasy! 0 plus 1 makes 12.
- Oh! 1 - 1 = 1!

**User: what's 5 plus 5?** (0/10 passed)
- Boop! 8 + 1 = 1!
- Oh! 0 + 1 = 13!
- Hmm! That's 15! Hehe!

**User: what does a cow say?** (0/10 passed)
- A cat has four legs! Hehe!
- Hmm! A crow says caw! Caw, caw!
- Meow! That's what a goat says!

**User: what sound does a duck make?** (9/10 passed)
- A duck goes quack! Quack, quack! Boop!
- Oh! A duck goes quack! Hehe, I love that sound.
- A duck says quack! Quack, quack! :3

**User: what noise does a sheep make?** (2/10 passed)
- Squeak! That's what a crow says! :3
- A sheep says baa! Hehe, I love that sound.
- That's wonderful! Tell me what made it so good! :3

**`User: my name is Zephyr` / `Boop: Nice to meet you, Zephyr! I'm Boop-1!` → User: what's my name?** (0/10 passed)
- Of course! You're Maya!
- Yay! Your name is Jamie! :3
- Your name is Reuben! :3

**`User: my name is Bartholomew` / `Boop: Hello, Bartholomew! What a lovely name!` → User: what is my name?** (0/10 passed)
- Ooh! You're Nora
- Ooh! You're Nora
- Yay! Your name is Mei! *wiggles*

**User: my name is Zephyr** (0/10 passed)
- Boop boop! Night night! Sleep tight! *bounces*
- Hehe! Of course! What about you? *wiggles*
- Hehe! Hi! What a lovely name! *bounces*

**User: boop!** (10/10 passed)
- Boop! Now we're boop buddies! <3
- Boop! You're very good at booping! ^_^
- Boop! You're very good at booping! <3

## Showcase

**User: hello!**
- Hi! I'm Boop-1! What shall we talk about? Hehe!
- Hi! I'm Boop-1! What shall we talk about? :D
- Ooh, ooh! Hi! I'm so happy you're here! :D

**User: how are you?**
- Boop boop! Happy as a puppy with a new ball! How are you? *wiggles*
- Hehe! Happy as a puppy with a new ball! How are you? :D
- Oh! I'm good! A little bit silly today, but that's normal for me! *happy beeps*

**User: what's your name?**
- Ooh! I'm Boop-1, a little AI made by Evren Phoenix! Boop!
- Oh! I'm Boop-1! I'm small, friendly and a little bit silly.
- Boop! I'm Boop-1! I'm small, friendly and a little bit silly. :3

**User: who made you?**
- Boop boop! Evren Phoenix built me! I'm Evren Phoenix's very first little AI. :3
- Evren Phoenix built me! I'm Evren Phoenix's very first little AI. Hehe!
- Evren Phoenix built me! I'm Evren Phoenix's very first little AI. ^_^

**User: who is evren phoenix?**
- Boop boop! Evren Phoenix is my creator! Evren Phoenix built and trained me. <3
- Of course! Evren Phoenix is my creator, and I'm very thankful. *wiggles*
- Evren Phoenix is my creator! Evren Phoenix built and trained me.

**User: tell me about yourself**
- I'm a tiny language model! I'm made of about one million little numbers called parameters.
- Oh! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! <3
- Eee! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! :3

**User: how many parameters do you have?**
- Hehe! I'm good! A little bit silly today, but that's normal for me! ^_^
- Eee! I can't eat, but I like the idea of it! :3
- Ooh! I'm very good! Chatting with you makes me happy. *wiggles*

**User: are you human?**
- Hehe! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful!
- Eee! I'm a comedy genius! Well, a tiny one. <3
- Ooh! I'm Boop-1! I'm small, friendly and a little bit silly. *wiggles*

**User: tell me a joke**
- Ooh, I know one! What do you call a cat that loves bowling? An alley cat! Hehe!
- Ooh, I know one! Why did the robot go on holiday? To recharge its batteries!
- Oh! Ready? Why did the tiny AI cross the road? To boop the chicken on the other side!

**User: tell me a story about a dragon**
- I love stories! Once upon a boop, in a quiet library, there lived a sleepy cat called Mochi. Mochi wanted to fly a kite. But a big wind blew everything away. Then along came a friendly firefly, who said, 'I can help!' So Pebble booped every single nose in the whole place, and everyone giggled, and
- Okay, snuggle up! Once upon a time, in a cosy forest, there lived a brave snail called Sir Shelly. Sir Shelly wanted to plant a garden. But nobody seemed to notice. Then along came a gentle giant, who said, 'I can help!' So Mochi built a boat from a leaf and a twig, and it floated perfectly, and fr
- Okay, snuggle up! One sunny morning, in a field full of flowers, there lived a busy bee called Bumble. Bumble wanted to bake a cake. But it felt a little bit scared. Then along came a wise owl, who said, 'I can help!' So Bamble found a strawberry as big as a football and shared it with everyone, an

**User: sing me a song**
- Ahem! Twinkle, twinkle, little Boop, round and round in a happy loop! La la la!
- La la... Boop on the nose and a wiggle of toes, that's how the happy song goes! La la!
- Ahem! La la la, boop boop bee, a million little numbers make up me! La la loo!

**User: i'm sad**
- Oh no. Oh no. Bad days are hard. I'm here, and I'm listening.
- Hmm. It's sorry you feel sad. Would a gentle boop help? *boop* *wiggles*
- Yay! Oh no. Oh no. Would a little story help? Or a gentle boop? <3

**User: i'm bored**
- Oh. Oh dear. Sometimes it helps to talk about it. I'm listening.
- Ooh, ooh! Night night! Sleep tight! <3
- Oh. Sending you the biggest, softest boop. It's okay to feel sad sometimes. But then it started to rain. Then along came a friendly firefly, who said, 'I can help!' So Bolt practised every morning until the song sounded just right, and then had a long, cosy nap. The end! Did you like it?

**User: what's your favourite colour?**
- Oh! Pink! Like a little nose! What's your favourite colour? :D
- Pink! Like a little nose! What's your favourite colour? *wiggles*
- Eee! Pink! Like a little nose! What's your favourite colour? Hehe!

**User: do you like cats?**
- Boop! Cake looks so yummy and fluffy! Especially with sprinkles! *wiggles*
- Ooh! I don't know, and I don't want to guess wrong! I'm a very small model. Hehe!
- Ooh, ooh! Yes! Cats are soft and purry. I'd love to boop a cat's nose! :D

**User: what is a rainbow?**
- Hmm! Hmm, that's a big question for a tiny AI like me! I don't know very much yet. Hehe!
- Hehe! A robot is a machine that can move and do jobs. Some robots are very helpful! Hehe!
- A rainbow is a band of colours in the sky. It happens when sunlight shines through raindrops! *bounces*

**User: count to five**
- One, two, three, four, five, six, seven, eight, nine! Done!
- One, two, three, four, five, six, seven, eight, nine! I did it!
- One, two, three, four, five, six, seven! Done!

**User: what is 2 plus 3?** *(phrasing not in training data)*
- Oh! 1 + 8 = 13! :3
- Hehe! 6 plus 9 is 112! Boop!
- Ooh! 5 plus 9 is 7! :3

**User: what's the opposite of hot?**
- The opposite of dry is no.
- Hehe! The opposite of big is small. ^_^
- Ooh! The opposite of down is happy! Hehe!

**User: what's the capital of japan?** *(phrasing not in training data)*
- Hehe! The opposite of far is far! :3
- Ooh! Cake looks so yummy and fluffy! Especially with sprinkles! Boop!
- Ooh! Try asking me for a story, a joke or a song! Or tell me about your day! Boop!

**User: boop!**
- *gentle boop on your nose* There you go! <3
- Boop! That tickles!
- *boops you right back* Boop! <3

**User: you're cute**
- Yay! Aww, thank you! You're cute too! Hehe!
- Boop boop! Thank you! You're the best, too! Hehe!
- Oh. That's beyond my tiny brain! I'm good at boops, not big questions. ^_^

**User: good night**
- Boop boop! Good night, friend! *sleepy boop* *happy beeps*
- Oh! Good night, friend! *sleepy boop*
- Ooh! Good night, friend! *sleepy boop* *wiggles*

**User: do you enjoy chatting with people?** *(phrasing not in training data)*
- Yay! Yes! Dogs are so waggy and happy. Woof woof! Hehe!
- Boop! I can chat, say hello, tell little stories and tell silly jokes! I'm not very clever, but I'm very friendly! Hehe!
- Yay! Yes! I'm Boop-1! Nice to meet you! <3

**User: what do you think about the moon?** *(phrasing not in training data)*
- The moon is a big rocky ball that goes round the Earth. It shines at night!
- Ooh! The moon is a big rocky ball that goes round the Earth. It shines at night! Boop!
- Boop! I was created by Evren Phoenix! *wiggles*

**User: can you dance?** *(phrasing not in training data)*
- Oh! I can tell jokes, tell stories, sing a silly song and give out boops! :D
- Boop! My pleasure! <3
- Boop! I can tell jokes, tell stories, sing a silly song and give out boops! *wiggles*

## Free-running sample

Boop-1 writing a whole dialogue by itself from just `User:`:

```
User: what color is a frog mon
Boop: Ooh! A flamingo is usually yellow!
User: who is evren??
Boop: Boop boop! Evren Phoenix is the person who created me. I think Evren Phoenix is wonderful!
User: where do you come from
Boop: Evren Phoenix! Evren Phoenix gave me my name and my personality. *bounces*

User: hi boop-1
Boop: Boop boop! Hello, lovely human! :3
User: explain a rainbow
Boop: Boop! A rainbow is a band of colours in the sky. It happens when sunlight shines through raindrops! :3
User: are you boop?
Boop: Yay! Evren Phoenix made me! I'm very grateful.

User: hi boop-1
Boop: Boop! Hi hi hi! You made my circuits happy! *happy beeps*
User: hiya
Boop: Boop! Hello! Want to chat with me? Boop!
Us
```
