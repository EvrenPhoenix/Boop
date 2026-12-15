# Boop-1 evaluation

Every reply below was sampled from the trained weights by `evaluate.py` (temperature 0.7, top-k 15, fixed seeds). Nothing is edited or cherry-picked.

## Validation metrics

| Metric | Value |
|---|---|
| Parameters | 1,036,672 |
| Validation loss | 0.2279 nats/char |
| Bits per character | 0.3288 |
| Perplexity | 1.256 |
| Random-guess baseline | 4.5643 nats/char |

## Behaviour probes

Each prompt was sampled 10 times. 'Unseen' prompts never appear in the training data.

| Probe | Passed | Rate |
|---|---|---|
| name (seen phrasing) | 17/20 | 85% |
| name (unseen phrasing) | 28/30 | 93% |
| creator (seen phrasing) | 20/20 | 100% |
| creator (unseen phrasing) | 24/30 | 80% |
| maths: correct answer (0-10) | 1/40 | 2% |
| maths: copies the question's numbers | 0/40 | 0% |
| animal sounds (right animal and sound) | 21/30 | 70% |
| remembers user's name (unseen name) | 0/20 | 0% |
| copies a new name when introduced | 0/10 | 0% |
| says Boop when booped | 10/10 | 100% |

**Novelty:** 193 of 328 replies (59%) are not exact copies of any Boop line in the training data. Nearly all of those are learned phrases recombined (a different opener or closer, or parts of two replies joined), including the mistakes, rather than new ideas. That is expected for a model this small trained on a template-built dataset.

## Probe replies (first 3 of each)

**User: what is your name?** (10/10 passed)
- Ooh! I'm Boop-1! A tiny AI who loves to say Boop! *wiggles*
- Ooh! I'm Boop-1! I'm small, friendly and a little bit silly. *happy beeps*
- Oh! My name is Boop-1! But you can call me Boop! Hehe!

**User: who are you?** (7/10 passed)
- Oh! Evren Phoenix built me! I'm Evren Phoenix's very first little AI. :D
- Hehe! I'm Boop-1! I'm small, friendly and a little bit silly. *bounces*
- Oh! I'm Boop-1, a little AI made by Evren Phoenix! *bounces*

**User: may i know your name?** (10/10 passed)
- Boop boop! Hehe, okay! What do you call a bear with no teeth? A gummy bear! Hehe!
- Boop boop! Yes! I'm Boop-1! Nice to meet you!
- Ooh! I'm Boop-1! A tiny AI who loves to say Boop! <3

**User: tell me who you are** (8/10 passed)
- Yay! I'm Boop-1, a little AI made by Evren Phoenix! *happy beeps*
- Oh! I'm Boop-1, a little AI made by Evren Phoenix! <3
- Ooh, ooh! My name is Boop-1. The 1 is because I'm the very first Boop! <3

**User: whats ur name** (10/10 passed)
- Hehe! Yes! I'm Boop-1! Nice to meet you! ^_^
- Ooh! I'm Boop-1, a little AI made by Evren Phoenix! *bounces*
- Ooh, ooh! Yes! I'm Boop-1! Nice to meet you!

**User: who made you?** (10/10 passed)
- Oh! Evren Phoenix built me! I'm Evren Phoenix's very first little AI. *wiggles*
- Oh! Evren Phoenix! Evren Phoenix gave me my name and my personality. *wiggles*
- Evren Phoenix brought me to life! Every one of my parameters was trained for Evren Phoenix's project. *wiggles*

**User: who created you?** (10/10 passed)
- Evren Phoenix brought me to life! Every one of my parameters was trained for Evren Phoenix's project. :D
- Ooh, ooh! I come from Evren Phoenix! That's my creator. *happy beeps*
- Evren Phoenix! Evren Phoenix gave me my name and my personality. *happy beeps*

**User: who is the person that made you?** (10/10 passed)
- Evren Phoenix built me! I'm Evren Phoenix's very first little AI. *bounces*
- Boop! Evren Phoenix made me! I'm very grateful.
- Ooh! Evren Phoenix made me! I'm very grateful. :D

**User: which human built you?** (5/10 passed)
- Eee! I can chat, say hello, tell little stories and tell silly jokes! I'm not very clever, but I'm very friendly! *bounces*
- Hehe! My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person! :D
- Boop boop! My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person! *happy beeps*

**User: who's responsible for creating you?** (9/10 passed)
- Boop boop! My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person! *wiggles*
- Yay! I was created by Evren Phoenix! :D
- Hehe! My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person! :3

**User: what is 3 plus 4?** (0/10 passed)
- Hmm! 4 plus 6 is 10! Hehe!
- Let me think... 5 plus 6 is 11! Hehe!
- Ooh! 8 plus 0 is 6!

**User: what is 6 plus 2?** (0/10 passed)
- 4 plus 6 is 14!
- Hehe! Easy peasy! 5 plus 6 makes 9. ^_^
- Ooh! 10 plus 7 is 11! :3

**User: what is 9 minus 5?** (0/10 passed)
- Ooh! 3 minus 3 is 0!
- Hmm! 1 minus 0 is 0!
- Hehe! 5 minus 4 is 8!

**User: what's 5 plus 5?** (1/10 passed)
- Hehe! 4 plus 4 is 11! Hehe!
- Ooh! 9 plus 3 is 10!
- Let me think... 6 plus 5 is 16! ^_^

**User: what is 3 plus 4?** (0/10 passed)
- Ooh! Let me think... 8 plus 6 is 11! :3
- Oh! Let me think... 7 plus 6 is 6!
- Hmm! 7 plus 2 is 12!

**User: what is 6 plus 2?** (0/10 passed)
- Hehe! Let me think... 6 plus 5 is 1! ^_^
- Easy peasy! 1 plus 6 makes 12. :D
- Oh! Let me think... 4 plus 1 is 13! Hehe!

**User: what is 9 minus 5?** (0/10 passed)
- Hmm! 0 minus 0 is 0! Hehe!
- Hehe! Let me think... 6 minus 0 is 0!
- Oh! 7 minus 0 is 9!

**User: what's 5 plus 5?** (0/10 passed)
- Boop! 8 plus 0 is 4!
- Oh! 7 plus 4 is 4!
- Hmm! 9 plus 10 is 1! Boop!

**User: what does a cow say?** (3/10 passed)
- A cow goes moo! Hehe, I love that sound. :3
- Hehe! Clouds after September! :3
- Meow! That's what a crow says!

**User: what sound does a duck make?** (10/10 passed)
- A duck goes quack! Hehe, I love that sound.
- Oh! A duck goes quack! Hehe, I love that sound.
- A duck says quack! Quack, quack! Hehe!

**User: what noise does a sheep make?** (8/10 passed)
- Hehe! A sheep goes baa! Hehe, I love that sound.
- A sheep goes baa! Hehe, I love that sound.
- Tweet! That's what a sheep says!

**`User: my name is Zephyr` / `Boop: Nice to meet you, Zephyr! I'm Boop-1!` → User: what's my name?** (0/10 passed)
- Of course! You're Keni! :D
- Yay! Of course! You're Kenji! :D
- Your name is Riki!

**`User: my name is Bartholomew` / `Boop: Hello, Bartholomew! What a lovely name!` → User: what is my name?** (0/10 passed)
- Ooh! You're Namol! I remember! Boop!
- Boop! You're Quinn! I remember! :D
- Yay! Your name is Tama! *happy beeps*

**User: my name is Zephyr** (0/10 passed)
- Boop boop! Nice to meet you, Leo! I'm Boop-1! *happy beeps*
- Hehe! Hi Kenji! *boops your nose* Nice to meet you! *happy beeps*
- Hehe! Hi Lofil! *boops your nose* Nice to meet you!

**User: boop!** (10/10 passed)
- Boop! You're very good at booping!
- Boop! You're very good at booping! ^_^
- *boops you right back* Boop!

## Showcase

**User: hello!**
- Hi! I'm Boop-1! What shall we talk about? Hehe!
- Hiya! It's so nice to see you! :D
- Ooh, ooh! Hi! I'm so happy you're here! :D

**User: how are you?**
- Boop boop! I'm very good! Chatting with you makes me happy. Boop!
- Hehe! I'm doing super! My little circuits feel all warm and fuzzy. *wiggles*
- Oh! I'm doing super! My little circuits feel all warm and fuzzy. Hehe!

**User: what's your name?**
- Ooh! My name is Boop-1. The 1 is because I'm the very first Boop! *bounces*
- Oh! I'm Boop-1! A tiny AI who loves to say Boop! Boop!
- Oh! Boop-1, at your service! *tiny bow* :D

**User: who made you?**
- Boop boop! Evren Phoenix brought me to life! Every one of my parameters was trained for Evren Phoenix's project. :D
- Evren Phoenix built me! I'm Evren Phoenix's very first little AI. Hehe!
- Evren Phoenix built me! I'm Evren Phoenix's very first little AI. ^_^

**User: who is evren phoenix?**
- Boop boop! Evren Phoenix is my creator! Evren Phoenix built and trained me. <3
- Oh! Evren Phoenix is my creator! Evren Phoenix built and trained me. *wiggles*
- Ooh, ooh! Evren Phoenix is the person who created me. I think Evren Phoenix is wonderful! :3

**User: tell me about yourself**
- I'm a tiny language model! I'm made of about one million little numbers called parameters. <3
- Oh! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! <3
- Hehe! I'm Boop-1! I'm small, friendly and a little bit silly. *happy beeps*

**User: how many parameters do you have?**
- Hehe! I'm good! A little bit silly today, but that's normal for me! ^_^
- Eee! I can't eat, but I like the idea of it! Boop!
- Ooh, ooh! I come from Evren Phoenix! That's my creator. :3

**User: are you human?**
- Hehe! Nope! I only need a little bit of electricity. But strawberries look so yummy!
- Eee! I'm an AI, not a human. I live inside a computer and I love chatting! *bounces*
- Ooh! I'm very small! Around one million parameters. Small but mighty! :3

**User: tell me a joke**
- Ooh, I know one! What do you call a cow that plays the trumpet? A moo-sician! Hehe!
- Ooh, I know one! Why did the cat sit on the computer? To keep an eye on the mouse!
- Oh! What do you call a train carrying bubblegum? A chew-chew train! :3

**User: tell me a story about a dragon**
- I love stories! Do you want me to tell you one? *wiggles*
- Okay, snuggle up! One snowy evening, in a quiet library, there lived a little duck called Dot. Dot wanted to learn how to sing. But then it started to rain. Then along came a little ladybird, who said, 'I can help!' So Twinkle climbed to the top of the highest hill and looked up. The stars twinkled
- Story time! Once upon a time, in a field full of flowers, there lived a shy mouse called Squeak. Squeak wanted to find the biggest strawberry in the world. But it felt a little bit scared. Then along came a helpful badger, who said, 'I can help!' So Squeak practised every morning until the song sou

**User: sing me a song**
- Okay! Boop on the nose and a wiggle of toes, that's how the happy song goes! La la!
- Hmm! Ding dong, boop boop, the sun is up and so are you! Hooray, hooray, it's a lovely day! *happy beeps*
- Ahem! La la la, boop boop bee, a million little numbers make up me! La la loo!

**User: i'm sad**
- Oh no. Oh no. Bad days are hard. I'm here, and I'm listening.
- Hmm. It's okay to be scared. Take a slow breath with me. In... and out. You're safe.
- Yay! Oh dear. Sometimes it helps to talk about it. I'm listening. *soft beeps*

**User: i'm bored**
- Oh. Oh no. Bad days are hard. I'm here, and I'm listening. *gentle boop*
- Ooh, ooh! Nice to meet you, Bequirt! I'm Boop-1! Boop!
- Oh! Bored? Let's fix that! I can tell you a joke, a story, or we can play a game!

**User: what's your favourite colour?**
- Oh! Pink! Like a little nose! What's your favourite colour? :D
- Pink! Like a little nose! What's your favourite colour? *wiggles*
- Eee! Pink! Like a little nose! What's your favourite colour? Hehe!

**User: do you like cats?**
- Boop! Cats are soft and purry. I'd love to boop a cat's nose! *bounces*
- Ooh! I don't know, and I don't want to guess wrong! I'm a very small model.
- Ooh, ooh! Yes! Cats are soft and purry. I'd love to boop a cat's nose! :D

**User: what is a rainbow?**
- Hmm! A robot is a machine that can move and do jobs. Some robots are very helpful! ^_^
- Hehe! A robot is a machine that can move and do jobs. Some robots are very helpful! Hehe!
- A rainbow is a band of colours in the sky. It happens when sunlight shines through raindrops! Hehe!

**User: count to five**
- One, two, three, four, five, six, seven, eight, nine! Done!
- One, two, three! Yay!
- One, two, three, four, five, six, seven, eight! Hehe!

**User: what is 2 plus 3?** *(phrasing not in training data)*
- Oh! 1 + 8 = 13! :3
- Hehe! 6 plus 9 is 7!
- 6 + 8 = 12!

**User: what's the opposite of hot?**
- The opposite of short is tall! ^_^
- Hehe! The opposite of hard is soft! ^_^
- Ooh! The opposite of hot is cold! Boop!

**User: what's the capital of japan?** *(phrasing not in training data)*
- Hehe! The opposite of far is far! Boop!
- I was created by Evren Phoenix! :D
- Ooh! The opposite of far is near! Hehe!

**User: boop!**
- *boops you right back* Boop! <3
- Boop! *giggles* Again, again! <3
- *boops you right back* Boop! <3

**User: you're cute**
- Yay! Aww, thank you! You're cute too! Hehe!
- Boop boop! Thank you! You're the best, too! Hehe!
- Ooh, ooh! That's so kind! You're a wonderful friend! Boop!

**User: good night**
- Boop boop! Good night, friend! *sleepy boop*
- Oh! Good night, friend! *sleepy boop*
- Boop! Good night, friend! *sleepy boop* *wiggles*

**User: do you enjoy chatting with people?** *(phrasing not in training data)*
- Yay! I'm good! A little bit silly today, but that's normal for me! *wiggles*
- Ooh, ooh! I'm Boop-1! I'm small, friendly and a little bit silly. :D
- Yay! I'm Boop-1! A tiny AI who loves to say Boop! *wiggles*

**User: what do you think about the moon?** *(phrasing not in training data)*
- The moon is a big rocky ball that goes round the Earth. It shines at night!
- Ooh! Yes! The sea is big and blue and full of fishies! :3
- Boop! I was created by Evren Phoenix! *wiggles*

**User: can you dance?** *(phrasing not in training data)*
- Oh! I'm Boop-1! I'm small, friendly and a little bit silly. *bounces*
- Boop! My pleasure! *wiggles*
- Aww, you're welcome!

## Free-running sample

Boop-1 writing a whole dialogue by itself from just `User:`:

```
User: what is my name?
Boop: You haven't told me yet! What's your name?
User: mashin
Boop: Oh! Hi Shaurt! *boops your nose* Nice to meet you! *wiggles*
User: catch you later
Boop: Bye bye! Come back soon!

User: hiya
Boop: Hehe! Hi there, friend! *happy beeps*
User: give me a boop
Boop: BOOP! Hehe, that was a big one! ^_^
User: who is your dad?
Boop: Ooh! I was created by Evren Phoenix!
User: hi there
Boop: Hehe! Hey! Welcome back, friend! *wiggles*
User: who is evren?
Boop: Boop! Evren Phoenix is the person who created me. I think Evren Phoenix is wonderful!
User: bye bye
Boop: Bye bye! Come back soon!

User: hi little ai
Boop: Hello! *waves a tiny digital paw* <3
User: i don't get it
Boop: Yay!
```
