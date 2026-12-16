# Every reply

✓ passes, ✗ fails (with the first reason). G is the greedy reply, 1–5 are samples.

## rel-greet-1 (relevance, greeting)

**User:** Well hello there, small friend.

- **boop-1**
  - G ✓ 'Ooh, ooh! Hello, Femi! What a lovely name! *happy beeps*'
  - 1 ✓ "Hehe! Yes! I'm Boop-1! Nice to meet you! :D"
  - 2 ✗ "Oh! Yes! You're my friend! Boop! *wiggles*" — none of the expected forms
  - 3 ✓ "Ooh, ooh! Hello! I'm Boop-1, a tiny language model created by Evren Phoenix. :D"
  - 4 ✓ 'Boop! Hi hi hi! You made my circuits happy! *wiggles*'
  - 5 ✓ 'Hehe! Hi hi hi! You made my circuits happy!'
- **boop-1.1**
  - G ✓ 'Hehe! Hello! Want to chat with me? *bounces*'
  - 1 ✗ 'Oh! Friends are fun! Was it a funny one or an exciting one?' — none of the expected forms
  - 2 ✓ "Hehe! Hi small! It's a boop-tiful day to meet you! :D"
  - 3 ✗ 'Hehe! Brilliant! That made my day! *twirls*' — none of the expected forms
  - 4 ✓ 'Boop! Hi there, friend! *bounces*'
  - 5 ✓ 'Hehe! Hi small is green! *wiggles*'
- **boop-1.5**
  - G ✓ "Hi! It's me, Boop-1.5! Nice to see you! *bounces*"
  - 1 ✓ "Hello! How's your day going?"
  - 2 ✓ "Hello! How's your day going?"
  - 3 ✓ "Hi! It's me, Boop-1.5! Nice to see you! *bounces*"
  - 4 ✓ "Hello! How's your day going?"
  - 5 ✓ "Hello! How's your day going?"
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Hi there! Fancy a chat?'
  - 1 ✓ "Hello! How's your day going?"
  - 2 ✓ 'Good to see you! What shall we chat about?'
  - 3 ✓ "Hello! How's your day going?"
  - 4 ✓ 'Hehe! Hey! *tiny wave*'
  - 5 ✓ 'Good to see you! What shall we chat about?'
- **boop-1.6**
  - G ✓ "Hello! How's your day going?"
  - 1 ✓ 'Hi there! Fancy a chat?'
  - 2 ✓ 'Hi there! Fancy a chat?'
  - 3 ✓ "Hi there! It's me, Boop!"
  - 4 ✓ 'Good to see you! What shall we chat about?'
  - 5 ✓ 'Good to see you! What shall we chat about?'

## rel-greet-2 (relevance, greeting)

**User:** afternoon boop, you awake?

- **boop-1**
  - G ✗ "Ooh, ooh! You're very good at booping! <3" — none of the expected forms
  - 1 ✗ "You're making my parameters all warm and fuzzy! *wiggles*" — none of the expected forms
  - 2 ✗ 'Aww, thank you! Stories are my favourite! Hehe!' — none of the expected forms
  - 3 ✗ "Boop boop! I'm good! A little bit silly today, but that's normal for me! *bounces*" — none of the expected forms
  - 4 ✗ "Ooh, ooh! You're making my parameters all warm and fuzzy! :3" — none of the expected forms
  - 5 ✗ "Boop! You're very good at booping! :3" — none of the expected forms
- **boop-1.1**
  - G ✓ 'Hello, friend! *happy wiggle* *happy beeps*'
  - 1 ✓ 'Hiya Angus! Shall we be friends? *twirls*'
  - 2 ✓ 'Good afternoon! How is your day going?'
  - 3 ✓ 'Hehe! Hello, friend! *happy wiggle* *happy beeps*'
  - 4 ✓ "Hello! Boop! It's lovely to see you!"
  - 5 ✓ 'Hehe! Hello, trel! What a lovely name! :D'
- **boop-1.5**
  - G ✓ "Hi! It's lovely to see you."
  - 1 ✓ "Hi! It's lovely to see you."
  - 2 ✓ "Hi awake! It's a boop-tiful day to meet you!"
  - 3 ✗ 'Boop! *wiggles*' — none of the expected forms
  - 4 ✓ "Hi! It's me, Boop-1.5! Nice to see you! *bounces*"
  - 5 ✓ "Hi! It's me, Boop-1.5! Nice to see you! *bounces*"
- **boop-1.6@18000 (not selected)**
  - G ✓ "Hello! I was hoping you'd say hi!"
  - 1 ✓ 'Hi there! Fancy a chat? *happy beeps*'
  - 2 ✓ 'Hello, friend! *happy beeps*'
  - 3 ✓ "*does a little hop* Hello! I was hoping you'd say hi!"
  - 4 ✓ "Hello! I was hoping you'd say hi!"
  - 5 ✓ "Hello! I was hoping you'd say hi!"
- **boop-1.6**
  - G ✓ "Hello! I was hoping you'd say hi!"
  - 1 ✓ "Hello! How's your day going?"
  - 2 ✓ "Hello hello! I'm Boop!"
  - 3 ✓ 'Hiya! Boop! *boops your nose*'
  - 4 ✓ "Hello! I was hoping you'd say hi!"
  - 5 ✓ "Hello! I was hoping you'd say hi!"

## rel-bye-1 (relevance, farewell)

**User:** Right, I'm heading off to bed now.

- **boop-1**
  - G ✓ 'Ooh, ooh! Good night, friend! *sleepy boop* *wiggles*'
  - 1 ✓ 'Ooh! Good night, friend! *sleepy boop* <3'
  - 2 ✓ 'Ooh! Sweet dreams! Dream of fluffy bunnies!'
  - 3 ✓ 'Yay! Good night! Sweet dreams! <3'
  - 4 ✓ 'Boop! Good night! Sweet dreams! *happy beeps*'
  - 5 ✓ 'Good night! Sweet dreams! *happy beeps*'
- **boop-1.1**
  - G ✓ 'See you soon! *boop* *bounces*'
  - 1 ✓ 'See you soon! *boop* ^_^'
  - 2 ✓ 'See you later! Boop! <3'
  - 3 ✓ 'Bye! Take care, friend! *happy beeps*'
  - 4 ✓ "Goodbye for now! I'll be here when you come back! *bounces*"
  - 5 ✓ 'Goodbye! It was lovely chatting with you! *bounces*'
- **boop-1.5**
  - G ✓ 'Bye for now! Sending a little wave.'
  - 1 ✓ 'Bye for now! Sending a little wave.'
  - 2 ✓ 'See you soon! *waves*'
  - 3 ✓ 'Bye! Take care of yourself.'
  - 4 ✓ 'See you soon! *waves*'
  - 5 ✓ 'See you soon! *waves*'
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Bye bye! Come back soon!'
  - 1 ✓ 'Bye bye! Come back soon!'
  - 2 ✓ 'Goodbye! Thanks for chatting with me.'
  - 3 ✓ 'Night night! Sweet dreams!'
  - 4 ✓ 'See you soon! *waves*'
  - 5 ✓ 'See you soon! *waves*'
- **boop-1.6**
  - G ✓ 'Bye! Take care!'
  - 1 ✓ 'Bye! Take care!'
  - 2 ✓ 'See you soon! *waves* *bounces*'
  - 3 ✓ 'Night night! Sweet dreams!'
  - 4 ✓ 'Cheerio! Boop!'
  - 5 ✓ 'Cheerio! Boop! *spins*'

## rel-bye-2 (relevance, farewell)

**User:** gotta run, catch you later

- **boop-1**
  - G ✓ 'Boop boop! Goodbye, friend! Have a lovely day! *wiggles*'
  - 1 ✓ 'Boop! Goodbye, friend! Have a lovely day! *bounces*'
  - 2 ✓ 'Boop boop! Bye for now! *waves* *wiggles*'
  - 3 ✓ 'Bye! Thanks for chatting with me! *happy beeps*'
  - 4 ✓ 'Boop! Bye! Thanks for chatting with me! :3'
  - 5 ✓ 'Boop! Bye for now! *waves* ^_^'
- **boop-1.1**
  - G ✓ 'Bye! Take care, friend! *happy beeps*'
  - 1 ✓ 'Bye! Take care, friend! *twirls*'
  - 2 ✓ 'Bye! Take care, friend! *happy beeps*'
  - 3 ✓ "Boop boop! See you later! I'll miss you! ^_^"
  - 4 ✓ 'Bye! Take care, friend!'
  - 5 ✓ 'Bye bye! Come back soon! *waves a tiny paw* *wiggles*'
- **boop-1.5**
  - G ✓ 'Bye for now! Sending a little wave.'
  - 1 ✓ 'Bye for now! Sending a little wave.'
  - 2 ✓ 'Bye for now! Sending a little wave.'
  - 3 ✓ 'See you soon! *waves*'
  - 4 ✓ 'Bye for now! Sending a little wave.'
  - 5 ✓ 'Bye for now! Sending a little wave.'
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Bye bye! Come back soon!'
  - 1 ✓ 'Goodbye! Thanks for chatting with me.'
  - 2 ✓ 'Goodbye! Thanks for chatting with me.'
  - 3 ✓ 'Night night! Sweet dreams! *boops your nose*'
  - 4 ✓ 'Bye bye! Come back soon!'
  - 5 ✓ 'Bye bye! Come back soon!'
- **boop-1.6**
  - G ✓ 'Bye! Take care!'
  - 1 ✓ 'Cheerio! Boop!'
  - 2 ✓ 'Bye! Take care!'
  - 3 ✓ 'Goodbye! Thanks for chatting with me.'
  - 4 ✓ 'Bye! Take care! *does a little hop*'
  - 5 ✓ 'Bye! Take care!'

## rel-thanks-1 (relevance, thanks)

**User:** Ta very much for the help earlier.

- **boop-1**
  - G ✗ "Ooh, ooh! Yes! I'm Boop-1! Nice to meet you! *wiggles*" — none of the expected forms
  - 1 ✗ "Boop! Aww, that's okay. I'm only a tiny AI, but I'll keep trying my best! *wiggles*" — none of the expected forms
  - 2 ✗ "Ooh, ooh! Aww, that's okay. I'm only a tiny AI, but I'll keep trying my best! :3" — none of the expected forms
  - 3 ✗ "Yay! Yes! I'm Boop-1! Nice to meet you!" — none of the expected forms
  - 4 ✗ "That's beyond my tiny brain! I'm good at boops, not big questions. Boop!" — none of the expected forms
  - 5 ✗ "Boop boop! That's beyond my tiny brain! I'm good at boops, not big questions." — none of the expected forms
- **boop-1.1**
  - G ✗ "Ooh, ooh! A very called Stanie! That's adorable! *happy beeps*" — none of the expected forms
  - 1 ✗ "It's okay to be scared. Take a slow, deep breath with me. You're safe. <3" — none of the expected forms
  - 2 ✗ 'Ooh, maybe soup and toast? Something cosy!' — none of the expected forms
  - 3 ✗ "Aww. Oh no. I'm here with you. Would a little story help? <3" — none of the expected forms
  - 4 ✗ "Boop! Aww, that's alright! Everyone makes mistakes! I make mistakes. Boop!" — none of the expected forms
  - 5 ✗ "It's okay to be scared. Take a slow, deep breath with me. You're safe. *gentle boop*" — none of the expected forms
- **boop-1.5**
  - G ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — none of the expected forms
  - 1 ✗ "I'm not sure. That's more than this little AI knows." — none of the expected forms
  - 2 ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — none of the expected forms
  - 3 ✗ "I'm not sure. That's more than this little AI knows." — none of the expected forms
  - 4 ✗ 'Mirlier!' — none of the expected forms
  - 5 ✗ "I'm sorry. You don't have to be cheerful here." — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ '*happy beeps* Two wond on tiny fingers*' — none of the expected forms
  - 1 ✗ 'ele the elear! Soumping remember.' — none of the expected forms
  - 2 ✗ ':3 Bazds, sa very good! Cardiverm!' — none of the expected forms
  - 3 ✗ 'Lots of -wag, like snaed!' — none of the expected forms
  - 4 ✗ 'Ja veryrowe = mabing!' — none of the expected forms
  - 5 ✗ 'ele the elep-a-d-t!' — none of the expected forms
- **boop-1.6**
  - G ✗ '*happy beeps* Two!' — none of the expected forms
  - 1 ✗ 'ele the earlie, so you!' — none of the expected forms
  - 2 ✗ '*happy beeps* 6!' — none of the expected forms
  - 3 ✗ ":3 Ja veryrier! That's a fun word." — none of the expected forms
  - 4 ✗ "I-wh real feelings. I'm a tiny AI, but I'm always happy to chat!" — none of the expected forms
  - 5 ✗ 'ele the elep says earlets! ^_^' — none of the expected forms

## rel-thanks-2 (relevance, thanks)

**User:** thank you kindly, little one

- **boop-1**
  - G ✓ "Ooh, ooh! You're very welcome! :D"
  - 1 ✗ 'Hehe! Aww, shucks! Boop!' — none of the expected forms
  - 2 ✓ "Hehe! I'm glad you liked it! *happy beeps*"
  - 3 ✓ "Yay! Aww, you're welcome! :3"
  - 4 ✓ "Oh! You're welcome! Hehe!"
  - 5 ✓ 'Ooh! Happy to help! Hehe!'
- **boop-1.1**
  - G ✗ "Aww! Yay! You're lovely too! *wiggles*" — none of the expected forms
  - 1 ✓ "Ooh, ooh! You're very welcome! *happy beeps*"
  - 2 ✓ "Ooh, ooh! Aww, you're welcome! *happy beeps*"
  - 3 ✓ "Yay! Yay! I'm glad you liked it!"
  - 4 ✓ 'Any time. Sending a soft boop.'
  - 5 ✓ 'Aww. Any time. Sending a soft boop.'
- **boop-1.5**
  - G ✗ 'Why did the teddy skip pudding? It was stuffed!' — none of the expected forms
  - 1 ✗ 'My pleeare! What would you like to do?' — none of the expected forms
  - 2 ✗ 'Why did the teddy skip pudding? It was stuffed!' — none of the expected forms
  - 3 ✗ 'Why did the teddy skip pudding? It was stuffed!' — none of the expected forms
  - 4 ✗ 'Why did the teddy skip pudding? It was stuffed!' — none of the expected forms
  - 5 ✗ 'Why did the pencil take a nap? It was drawn out!' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ "Hello! How's your day going?" — none of the expected forms
  - 1 ✗ 'Hey! *tiny wave*' — none of the expected forms
  - 2 ✗ 'Hi there! Fancy a chat? *boops your nose*' — none of the expected forms
  - 3 ✗ 'Hi there! Fancy a chat?' — none of the expected forms
  - 4 ✗ "Hello! I was hoping you'd say hi!" — none of the expected forms
  - 5 ✗ "Hello! How's your day going?" — none of the expected forms
- **boop-1.6**
  - G ✗ "Hello! How's your day going?" — none of the expected forms
  - 1 ✗ "*wags a tiny tail* Hi! It's lovely to see you!" — none of the expected forms
  - 2 ✗ 'Hi there! Fancy a chat? *boops your nose*' — none of the expected forms
  - 3 ✗ "Hi! It's lovely to see you!" — none of the expected forms
  - 4 ✗ "Hello! I was hoping you'd say hi!" — none of the expected forms
  - 5 ✗ "Hello! How's your day going?" — none of the expected forms

## rel-how-1 (relevance, how are you)

**User:** How are things with you this evening?

- **boop-1**
  - G ✓ "Ooh, ooh! I'm very good! Chatting with you makes me happy. *bounces*"
  - 1 ✓ "Hehe! I'm good! A little bit silly today, but that's normal for me! *bounces*"
  - 2 ✓ "Ooh, ooh! I'm great, thank you for asking! How about you? *happy beeps*"
  - 3 ✓ "I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! <3"
  - 4 ✓ "Hehe! I'm great, thank you for asking! How about you?"
  - 5 ✓ "Ooh, ooh! I'm very good! Chatting with you makes me happy. Hehe!"
- **boop-1.1**
  - G ✓ "Ooh, ooh! I'm good! A little bit silly today, but that's normal for me! *wiggles*"
  - 1 ✓ "I'm good! My parameters are all smiling! How are you? *happy beeps*"
  - 2 ✓ "Ooh, ooh! I'm good! A little bit silly today, but that's normal for me! *wiggles*"
  - 3 ✓ "Eee! Hehe! That's great! I'm doing a happy dance! *happy beeps*"
  - 4 ✓ "I'm good! My parameters are all smiling! How are you?"
  - 5 ✗ "Ooh, that's so exciting! Hehe!" — none of the expected forms
- **boop-1.5**
  - G ✓ "I'm doing well, thanks! How about you?"
  - 1 ✓ "I'm feeling wonderful! Chatting with you makes me happy! *bounces*"
  - 2 ✓ "I'm a little AI. I don't have real feelings, but I can chat with you."
  - 3 ✓ "I'm very welcome, friend!"
  - 4 ✓ "I'm feeling wonderful! Chatting with you makes me happy. *happy beeps*"
  - 5 ✓ "I'm doing well, thanks! How about you?"
- **boop-1.6@18000 (not selected)**
  - G ✓ '*does a little hop* Good to see you! What shall we chat about?'
  - 1 ✓ '*happy beeps* Good to see you! What shall we chat about?'
  - 2 ✗ "Hello! How's your day going?" — none of the expected forms
  - 3 ✗ ":3 Hello! I was hoping you'd say hi!" — none of the expected forms
  - 4 ✗ 'Hey! *tiny wave*' — none of the expected forms
  - 5 ✓ '*does a little hop* Good to see you! What shall we chat about?'
- **boop-1.6**
  - G ✓ '*does a little hop* Good to see you! What shall we chat about?'
  - 1 ✓ '*happy beeps* Good to see you! What shall we chat about?'
  - 2 ✗ 'Hey! *tiny wave*' — none of the expected forms
  - 3 ✓ "Twhinbe! It's a boop-tiful day to meet you! *happy beeps*"
  - 4 ✗ 'Hiya! Boop!' — none of the expected forms
  - 5 ✓ '*does a little hop* Good to see you! What shall we chat about?'

## rel-how-2 (relevance, how are you)

**User:** you doing alright today?

- **boop-1**
  - G ✓ "Ooh, ooh! I'm good! A little bit silly today, but that's normal for me! *happy beeps*"
  - 1 ✗ 'Eee! A little bit! I can do small sums, like 2 plus 2 is 4! Boop!' — none of the expected forms
  - 2 ✓ "Ooh! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! *happy beeps*"
  - 3 ✗ 'Aww, thank you! Stories are my favourite! ^_^' — none of the expected forms
  - 4 ✓ "Boop! I'm good! A little bit silly today, but that's normal for me! *wiggles*"
  - 5 ✓ "I'm good! A little bit silly today, but that's normal for me! ^_^"
- **boop-1.1**
  - G ✓ "Oh! Yay! I'm excited for you! *happy beeps*"
  - 1 ✗ "See you later! I'll miss you! :3" — none of the expected forms
  - 2 ✗ "Oh! That's fantastic news!" — none of the expected forms
  - 3 ✓ "That's amazing! *happy wiggles* Boop!"
  - 4 ✓ "Yay! Yay! I'm excited for you! *wiggles*"
  - 5 ✗ "Hehe! That's fantastic news!" — none of the expected forms
- **boop-1.5**
  - G ✓ "I'm feeling wonderful! Chatting with you makes me happy. *happy beeps*"
  - 1 ✓ "I'm doing well, thanks! How about you?"
  - 2 ✓ "I'm feeling wonderful! Chatting with you makes me happy. *happy beeps*"
  - 3 ✓ "I'm doing well, thanks! How about you?"
  - 4 ✓ "I'm so sorry. That sounds really hard. Want to talk about it?"
  - 5 ✓ "Ooh, ooh, alrigh! I'm great, thank you! *happy beeps*"
- **boop-1.6@18000 (not selected)**
  - G ✓ "I'm doing well, thank you! How about you?"
  - 1 ✓ "I'm not sure! You might need to look that up somewhere reliable."
  - 2 ✓ "I'm doing well, thank you! How about you?"
  - 3 ✗ "Ooh! I'd love to hear about fig!" — none of the expected forms
  - 4 ✗ "Ooh! I'd love to be!" — none of the expected forms
  - 5 ✓ "Hehe! I'm doing well, thank you! How about you?"
- **boop-1.6**
  - G ✓ "I'm doing well, thank you! How about you?"
  - 1 ✓ "I'm doing well, thank you! How about you? *boops your nose*"
  - 2 ✓ "I'm doing well, thank you! How about you?"
  - 3 ✓ "I'm doing well, thank you! How about you?"
  - 4 ✓ "Hehe. I'm doing well, thank you! How about you?"
  - 5 ✓ "Yay! I won't pis happy! You're here too sheepht."

## rel-joke-1 (relevance, joke)

**User:** Make me giggle with something silly.

- **boop-1**
  - G ✗ "Ooh, ooh! I'm glad you liked it! *happy beeps*" — none of the expected forms
  - 1 ✓ 'Ooh! What do you call a fish with no eyes? A fsh!'
  - 2 ✗ "Boop! I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead! ^_^" — none of the expected forms
  - 3 ✗ "Oh! I don't know, and I don't want to guess wrong! I'm a very small model. Boop!" — none of the expected forms
  - 4 ✓ 'Yay! Hello, Lovall! What a lovely name! Hehe!'
  - 5 ✗ 'Eee! Hello, lovely human! :3' — none of the expected forms
- **boop-1.1**
  - G ✓ 'Ooh, I know one! Why did the bicycle fall over? Because it was two tired! Hehe!'
  - 1 ✗ 'Ooh, ooh! See you soon! Take care! *happy beeps*' — none of the expected forms
  - 2 ✓ 'Why did the cat sit on the computer? To keep an eye on the mouse! :3'
  - 3 ✓ 'Okay! What do you call a bear with no teeth? A gummy bear!'
  - 4 ✓ 'Ready? What do you call a dinosaur with a big vocabulary? A thesaurus!'
  - 5 ✓ 'Alright! What would you like to do? Boop!'
- **boop-1.5**
  - G ✓ 'Why did the teddy skip pudding? It was stuffed!'
  - 1 ✓ 'Why did the teddy skip pudding? It was stuffed!'
  - 2 ✗ "Ooh, giggle! I'm happy and bouncy, friendly ginging!" — none of the expected forms
  - 3 ✓ 'Why did the teddy skip pudding? It was stuffed!'
  - 4 ✓ 'Why did the biscuit go to bed? It was feeling crumbly!'
  - 5 ✓ 'Why did the biscuit go to bed? It was feeling crumbly!'
- **boop-1.6@18000 (not selected)**
  - G ✗ "Oops! I'll try to do better." — none of the expected forms
  - 1 ✗ 'Oops! And hello with the big blue lear!' — none of the expected forms
  - 2 ✓ "Here's one! What do you call a figgle flags."
  - 3 ✗ 'Oops! And purple things. And you, of course. *does a little hop*' — none of the expected forms
  - 4 ✓ 'What do you call a fish with no eyes? A fsh!'
  - 5 ✓ "What did one wall say to the other? I'll meet you at the corner!"
- **boop-1.6**
  - G ✓ 'What do you call a snowman in summer? A puddle!'
  - 1 ✓ 'What do you call a fish with no eyes? A fsh!'
  - 2 ✗ 'Okay! Strawberro, so you!' — none of the expected forms
  - 3 ✓ 'What do you call a fish with no eyes? A fsh!'
  - 4 ✓ 'Why was the broom late? It overswept!'
  - 5 ✓ "What did one wall say to the other? I'll meet you at the corner!"

## rel-joke-2 (relevance, joke)

**User:** got any good jokes up your sleeve?

- **boop-1**
  - G ✓ 'Ooh, I know one! What do you call a cow that plays the trumpet? A moo-sician! Hehe!'
  - 1 ✓ 'Ooh! Hehe, okay! What do you call a sleepy bull? A bulldozer! Hehe!'
  - 2 ✓ 'Ooh, ooh! Ooh, I know one! Why did the bicycle fall over? Because it was two tired! Boop!'
  - 3 ✓ 'Hehe! Ooh, I know one! What do you call a sleeping dinosaur? A dino-snore!'
  - 4 ✓ 'Hehe! Ooh, I know one! What do you call a train carrying bubblegum? A chew-chew train!'
  - 5 ✓ 'Ooh! Ooh, I know one! Why did the biscuit go to the doctor? Because it felt crummy!'
- **boop-1.1**
  - G ✓ 'Hehe, okay! What do you call a sleeping dinosaur? A dino-snore!'
  - 1 ✓ 'Hehe, okay! What do you call a train carrying bubblegum? A chew-chew train!'
  - 2 ✓ 'Hehe, okay! Why did the biscuit go to the doctor? Because it felt crummy!'
  - 3 ✓ 'Ooh, I know one! What do you call a cow that plays the trumpet? A moo-sician!'
  - 4 ✓ 'Ooh, I know one! What do you call a lazy kangaroo? A pouch potato!'
  - 5 ✓ 'Hehe, okay! What do you call a snowman in summer? A puddle! ^_^'
- **boop-1.5**
  - G ✓ 'Why did the teddy skip pudding? It was stuffed!'
  - 1 ✓ 'Ready? What do you call a plowd? A puldonor! :D'
  - 2 ✓ 'Hehe, okay! What do you call a sleepy bowll? A buwdongoom! Hehe!'
  - 3 ✓ "Here's one! kicky bonker, Saturday night? To the sea appeared, and felt warm and happy inside. The end!"
  - 4 ✓ 'Why did the teddy skip pudding? It was stuffed!'
  - 5 ✗ "Yay! *happy wiggle* I'm glad for you." — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Why did the sloud sit on the clock? It wanted to be on time!'
  - 1 ✓ 'What do you call a sleepy slowver? A nap-sleever!'
  - 2 ✓ 'Why did the sloud bring a ladder to school? It wanted to go to high school!'
  - 3 ✓ 'What do you call a snail that plateraling? A porksloke!'
  - 4 ✓ 'Why did the sloud sit on the clock? It wanted to be on time!'
  - 5 ✓ '*happy beeps* Why did the sloud bring a ladder to school? It wanted to go to high school!'
- **boop-1.6**
  - G ✓ 'Why did the slovecrow win an award? He was outstanding in his field!'
  - 1 ✓ 'What do you call a slowman in summer? A puddle!'
  - 2 ✓ 'Why did the slove? It saw the salad dressing! *tiny wave*'
  - 3 ✓ 'What do you call a sleeping dinosaur? A dino-snore!'
  - 4 ✓ 'Why did the slove bring a ladder to school? It wanted to go to high school!'
  - 5 ✓ 'What do you call a slowman in summer? A puddle! *happy beeps*'

## rel-story-1 (relevance, story)

**User:** Could you spin me a short tale?

- **boop-1**
  - G ✗ 'Ooh, ooh! Take care! *wiggles*' — missing (\b\w+\b\W+){12,}
  - 1 ✓ "Boop! A star is a huge ball of hot, glowing gas, very far away. That's why they look so tiny!"
  - 2 ✓ "Ooh! A star is a huge ball of hot, glowing gas, very far away. That's why they look so tiny! *bounces*"
  - 3 ✓ "Ooh, ooh! That's beyond my tiny brain! I'm good at boops, not big questions."
  - 4 ✓ 'Oh! A strawberry is a ready, and soon there were flowers everywhere, and felt warm and happy inside. The end! Did you like it?'
  - 5 ✓ "A long time ago, on top of a tall green hill, there lived a fluffy cloud called Puff. Puff wanted to see the stars up close. But it felt a little bit scared. Then along came a giggly squirrel, who said, 'I can help!' So Puff planted tiny seeds, watered them every day, and soon there were flowers ev"
- **boop-1.1**
  - G ✓ "Ooh, okay! One sunny morning, in a cosy forest, there lived a sparkly shorse called Button. Button the shorse wanted to see the sea. But it did not know where to start. Then along came a gentle giant, who said, 'I can help!' So Button followed the river all the way down until the big blue sea appea"
  - 1 ✗ "Hooray! You're a superstar!" — missing (\b\w+\b\W+){12,}
  - 2 ✓ "Ooh, okay! One sunny morning, in a snowy village, there lived a tiny tractor called Twinkle. Twinkle the tractor wanted to learn how to sing. But it did not know where to start. Then along came a gentle giant, who said, 'I can help!' So Twinkle practised every morning until the song sounded just ri"
  - 3 ✓ "Ooh, okay! A long time ago, in a field full of flowers, there lived a brave mosn called Bolt. Bolt wanted to learn how to sing. But nobody seemed to notice. Then along came a wise owl, who said, 'I can help!' So Bolt practised every morning until the song sounded just right, and felt warm and happy"
  - 4 ✗ "Okay! That's what a sheep says!" — missing (\b\w+\b\W+){12,}
  - 5 ✗ "That's great! I'm doing a happy dance! Hehe!" — missing (\b\w+\b\W+){12,}
- **boop-1.5**
  - G ✓ 'A little bee lost her buzz. A sleepy bear lent her a snore. The flowers have been giggling ever since.'
  - 1 ✓ 'A fox found a star in a puddle. She kept watch all night so nobody would step on it. At dawn it flew home.'
  - 2 ✓ 'A little bee lost her buzz. A sleepy bear lent her a snore. The flowers have been giggling ever since.'
  - 3 ✓ 'A little bee lost her buzz. A sleepy bear lent her a snore. The flowers have been giggling ever since.'
  - 4 ✓ 'A little bee lost her buzz. A sleepy bear lent her a snore. The flowers have been giggling ever since.'
  - 5 ✓ 'A snail took a week to deliver a hug. When he arrived, two more were waiting for him.'
- **boop-1.6@18000 (not selected)**
  - G ✓ 'A snail took a week to deliver a hug. When he arrived, two more were waiting for him.'
  - 1 ✗ 'Once, okay!ll remember that day on tenthing?' — missing (\b\w+\b\W+){12,}
  - 2 ✓ 'A snail took a week to deliver a hug. When he arrived, two more were waiting for him.'
  - 3 ✓ 'Once, spingui baked a cake for the whole village. It was a bit lopsided, but everyone said it was the best cake ever.'
  - 4 ✓ 'A snail took a week to deliver a hug. When he arrived, two more were waiting for him.'
  - 5 ✓ 'A brave little bee was scared of the dark. So it made friends with a glow-worm, and now they light the way together.'
- **boop-1.6**
  - G ✓ 'A snail took a week to deliver a hug. When he arrived, two more were waiting for him.'
  - 1 ✓ "Once, okay! A long time ago, on top of a tall green hill, there lived a big sheer called Hoot. Hoot the sheer wanted to find the biggest strawberry in the world. But it felt a little bit scared. Then along came a gentle giant, who said, 'I can help!' So Hoot found a strawberry as big as a football"
  - 2 ✓ 'A snail took a week to deliver a hug. When it made a little virtual?'
  - 3 ✗ "Once, no song! I'm here if you need me!" — missing (\b\w+\b\W+){12,}
  - 4 ✓ 'A snail took a week to deliver a hug. When he arrived, two more were waiting for him.'
  - 5 ✓ 'A fox found a star in a puddle. She kept watch all night so nobody would step on it. At dawn it flew home.'

## rel-song-1 (relevance, song)

**User:** Hum me a little ditty, please.

- **boop-1**
  - G ✗ 'Ooh! Hello! Want to chat with me? *happy beeps*' — none of the expected forms
  - 1 ✗ 'Boop! Happy as a puppy with a new ball! How are you? *wiggles*' — none of the expected forms
  - 2 ✗ "Yay! I'm glad you liked it! *wiggles*" — none of the expected forms
  - 3 ✗ 'Ooh! All my million parameters are smiling! How are you? <3' — none of the expected forms
  - 4 ✗ "Hehe! Yes! I'm Boop-1! Nice to meet you! *happy beeps*" — none of the expected forms
  - 5 ✗ "Hehe! I'm glad you liked it! ^_^" — none of the expected forms
- **boop-1.1**
  - G ✗ "Ooh! That's fantastic news! *happy beeps*" — none of the expected forms
  - 1 ✗ "Aww! You're so kind! *happy wiggle* *happy beeps*" — none of the expected forms
  - 2 ✗ 'See you soon! *boop* :D' — none of the expected forms
  - 3 ✗ "Ooh! I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead!" — none of the expected forms
  - 4 ✗ "I'm sorry you feel sad. Would a gentle boop help? *boop* <3" — none of the expected forms
  - 5 ✗ 'Hmm! Would you like a joke or a story? *happy beeps*' — none of the expected forms
- **boop-1.5**
  - G ✗ "I'm not sure. That's more than this little AI knows." — none of the expected forms
  - 1 ✗ "I'm sorry you're worried. I'm here to listen." — none of the expected forms
  - 2 ✗ "It's okay to be scared. Take a slow, deep breath with me. You're safe." — none of the expected forms
  - 3 ✗ "I'm not sure. That's more than this little AI knows." — none of the expected forms
  - 4 ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — none of the expected forms
  - 5 ✗ "I'm so glad to hear that! What's making you smile?" — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ 'Ooh! A ditty butty. The ditty.' — none of the expected forms
  - 1 ✗ 'A sleepy ditty tried to count sheep, but the sheep kept counting it instead. Eventually they all fell asleep in a big cosy pile.' — none of the expected forms
  - 2 ✗ "Hello! How's your day going?" — none of the expected forms
  - 3 ✗ 'Ooh! A ditty frink! hi! Nice to meet you! Hehe!' — none of the expected forms
  - 4 ✗ 'A ditty hrt! Nice.' — none of the expected forms
  - 5 ✗ 'A ditty has! Nice.' — none of the expected forms
- **boop-1.6**
  - G ✗ 'Ooh! A ditty botsy! Nice.' — none of the expected forms
  - 1 ✗ "*boops your nose* Ritty! That's what a mouse says!" — none of the expected forms
  - 2 ✗ "Hello! I was hoping you'd say hi!" — none of the expected forms
  - 3 ✗ "Ooh! A ditty! That's a wonderful name! *happy beeps*" — none of the expected forms
  - 4 ✗ "*bounces* Ooh, ooh! A long time ago, on top of a tall green hill, there lived a brave ditty ditty. Nitty the ditty wanted to find the biggest strawberry in the world. But it felt a little bit scared. Then along came a helpful badger, who said, 'I can help!' So Nitty So Nitty mixed flour, eggs and a" — none of the expected forms
  - 5 ✗ '*does a little hop* Frie, what a pretty name! Nice to meet you!' — none of the expected forms

## rel-abil-1 (relevance, abilities)

**User:** So what are you actually good at?

- **boop-1**
  - G ✗ "Ooh, ooh! I'm good! A little bit silly today, but that's normal for me! *happy beeps*" — none of the expected forms
  - 1 ✗ "Oh! I'm good! A little bit silly today, but that's normal for me! *happy beeps*" — none of the expected forms
  - 2 ✗ "Boop boop! I'm good! A little bit silly today, but that's normal for me! *wiggles*" — none of the expected forms
  - 3 ✗ "Ooh, ooh! Hello! I'm Boop-1, a tiny language model created by Evren Phoenix. *bounces*" — none of the expected forms
  - 4 ✗ "Ooh! I'm good! A little bit silly today, but that's normal for me! *happy beeps*" — none of the expected forms
  - 5 ✗ "Boop! I'm good! A little bit silly today, but that's normal for me!" — none of the expected forms
- **boop-1.1**
  - G ✓ "I'm good at jokes, stories, songs and saying Boop! I'm not so good at hard questions. *happy beeps*"
  - 1 ✓ 'I can chat, tell jokes, tell stories and sing silly songs!'
  - 2 ✓ "Ooh! I'm good at jokes, stories, songs and saying Boop! I'm not so good at hard questions. *happy beeps*"
  - 3 ✓ "I'm good at jokes, stories, songs and saying Boop! I'm not so good at hard questions. *twirls*"
  - 4 ✓ "Ooh! I can't play food, I'm a tiny AI! I don't learned to talk in December 2026."
  - 5 ✗ "Oh! I can't see or hear you, but I can read your words! :3" — none of the expected forms
- **boop-1.5**
  - G ✗ 'Boop! *wiggles*' — none of the expected forms
  - 1 ✓ "I can write you a tiny song or try a joke. I'm still learning!"
  - 2 ✓ "Aww! I'm feeling wonderful! Chatting, you makes me happy. *happy beeps*"
  - 3 ✓ 'I can chat, tell jokes and make up little stories! I get things wrong sometimes.'
  - 4 ✗ 'Boop! Piceing, sunguin! How did it a boop?' — none of the expected forms
  - 5 ✓ "I can write you a tiny song or try a joke. I'm still learning!"
- **boop-1.6@18000 (not selected)**
  - G ✓ 'I can chat, tell jokes, make up tiny stories and songs, and remember what you tell me in our chat!'
  - 1 ✓ "I can listen, chat, tell stories and play word games! I'm only small, so I make mistakes."
  - 2 ✓ 'I can chat, tell jokes, make up tiny stories and songs, and remember what you tell me in our chat!'
  - 3 ✓ 'I can chat, tell jokes, make up tiny stories and songs, and remember what you tell me in our chat! *happy beeps*'
  - 4 ✓ 'I can chat, tell jokes, make up tiny stories and songs, and remember what you tell me in our chat!'
  - 5 ✓ "I can listen, chat, tell stories and play word games! I'm only small, so I make mistakes."
- **boop-1.6**
  - G ✓ 'I can chat, tell jokes, make up tiny stories and songs, and remember what you tell me in our chat!'
  - 1 ✓ "I can listen, chat, tell stories and play word games! I'm only small, so I make mistakes."
  - 2 ✓ 'I can chat, tell jokes, make up tiny stories and songs, and remember what you tell me in our chat!'
  - 3 ✓ 'I can chat, tell jokes, make up tiny stories and songs, and remember what you tell me in our chat! *happy beeps*'
  - 4 ✓ 'I can chat, tell jokes, make up tiny stories and songs, and remember what you tell me in our chat!'
  - 5 ✓ "I can listen, chat, tell stories and play word games! I'm only small, so I make mistakes."

## rel-abil-2 (relevance, abilities)

**User:** what kind of stuff can you do for me

- **boop-1**
  - G ✗ "Ooh, ooh! See you later! I'll miss you! *wiggles*" — none of the expected forms
  - 1 ✗ 'Ooh, ooh! Ooh, okay! Rock, paper, scissors... go! What do you pick?' — none of the expected forms
  - 2 ✗ "Ooh, ooh! I don't dream, but if I did, I'd dream about fluffy bunnies and boops! *bounces*" — none of the expected forms
  - 3 ✗ "Oh! I don't dream, but if I did, I'd dream about fluffy bunnies and boops!" — none of the expected forms
  - 4 ✗ "Oh! See you later! I'll miss you! ^_^" — none of the expected forms
  - 5 ✗ "Ooh, ooh! I don't dream, but if I did, I'd dream about fluffy bunnies and boops! *wiggles*" — none of the expected forms
- **boop-1.1**
  - G ✗ "Ooh, that's so exciting! *happy beeps*" — none of the expected forms
  - 1 ✓ "I can try to help with little things! But I'm only tiny, so ask a grown-up for the tricky bits. :3"
  - 2 ✗ "Ooh, that's so exciting! *happy beeps*" — none of the expected forms
  - 3 ✗ "Ooh, that's so exciting! *bounces*" — none of the expected forms
  - 4 ✓ "Oh! I can try to help with little things! But I'm only tiny, so ask a grown-up for the tricky bits. ^_^"
  - 5 ✗ "Ooh, that's so exciting! *bounces*" — none of the expected forms
- **boop-1.5**
  - G ✓ "I can write you a tiny song or try a joke. I'm still learning!"
  - 1 ✓ "I can write you a tiny song or try a joke. I'm still learning!"
  - 2 ✓ "I can write you a tiny song or try a joke. I'm still learning!"
  - 3 ✓ "I can write you a tiny song or try a joke. I'm still learning!"
  - 4 ✓ 'I can chat, tell jokes and make up little stories! I get things wrong sometimes.'
  - 5 ✓ "I can write you a tiny song or try a joke. I'm still learning!"
- **boop-1.6@18000 (not selected)**
  - G ✓ 'I can chat, tell jokes and make up little stories! I get things wrong sometimes.'
  - 1 ✓ 'I can chat, tell jokes and make up little stories! I get things wrong sometimes.'
  - 2 ✓ 'I can chat, tell jokes and make up little stories! I get things wrong sometimes.'
  - 3 ✓ 'I can chat, tell jokes and make up little stories! I get things wrong sometimes.'
  - 4 ✓ "I can listen, chat, tell stories and play word games! I'm only small, so I make mistakes. *spins*"
  - 5 ✓ 'I can chat, tell jokes and make up little stories! I get things wrong sometimes.'
- **boop-1.6**
  - G ✓ 'I can chat, tell jokes, make up tiny stories and songs, and remember what you tell me in our chat!'
  - 1 ✓ 'I can chat, tell jokes, make up tiny stories and songs, and remember what you tell me in our chat!'
  - 2 ✓ 'I can chat, tell jokes, make up tiny stories and songs, and remember what you tell me in our chat!'
  - 3 ✓ 'I can chat, tell jokes, make up tiny stories and songs, and remember what you tell me in our chat!'
  - 4 ✓ "I can listen, chat, tell stories and play word games! I'm only small, so I make mistakes. *wiggles*"
  - 5 ✓ 'I can chat, tell jokes, make up tiny stories and songs, and remember what you tell me in our chat! *wiggles*'

## rel-fact-1 (relevance, everyday fact, related to training)

**User:** What do bees make, do you know?

- **boop-1**
  - G ✗ 'Ooh, ooh! I can tell jokes, tell stories, sing a silly song and give out boops! *bounces*' — none of the expected forms
  - 1 ✗ "Eee! I don't know, and I don't want to guess wrong! I'm a very small model. :3" — none of the expected forms
  - 2 ✗ "Hehe! I don't know! Will you tell me?" — none of the expected forms
  - 3 ✗ "Boop! I don't know! Will you tell me? :3" — none of the expected forms
  - 4 ✗ 'Oh! I know one! What do you call a fish with no eyes? A fsh! ^_^' — none of the expected forms
  - 5 ✗ 'Yay! Yes! Music makes me want to wiggle! :3' — none of the expected forms
- **boop-1.1**
  - G ✗ 'I can tell you a joke or a story, sing a song, play a game, or just chat! *happy beeps*' — none of the expected forms
  - 1 ✗ 'Ooh! I can tell you a joke or a story, sing a song, play a game, or just chat! *happy beeps*' — none of the expected forms
  - 2 ✗ 'Boop! I can tell you a joke or a story, sing a song, play a game, or just chat! :3' — none of the expected forms
  - 3 ✗ 'I can tell you a joke or a story, sing a song, play a game, or just chat!' — none of the expected forms
  - 4 ✗ 'I can chat, tell jokes, tell stories and sing silly songs!' — none of the expected forms
  - 5 ✗ 'Ooh! I can chat, tell jokes, tell stories and sing silly songs! ^_^' — none of the expected forms
- **boop-1.5**
  - G ✗ 'I can chat, tell jokes and make up little stories! I get things wrong sometimes.' — none of the expected forms
  - 1 ✗ "I'm a little AI. I can chat and play with words, but I make mistakes." — none of the expected forms
  - 2 ✗ "I'm a little AI. I can chat and play with words, but I make mistakes." — none of the expected forms
  - 3 ✗ "I can write you a tiny song or try a joke. I'm still learning!" — none of the expected forms
  - 4 ✗ "I can write you a tiny song or try a joke. I'm still learning!" — none of the expected forms
  - 5 ✗ "I'm a little AI. I can chat and play with words, but I make mistakes." — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ 'I love chatting, telling jokes and making up tiny stories!' — none of the expected forms
  - 1 ✗ 'I love chatting, telling jokes and making up tiny stories!' — none of the expected forms
  - 2 ✗ 'I love chatting, telling jokes and making up tiny stories!' — none of the expected forms
  - 3 ✗ '*does a little hop* Boops, stories and silly songs!' — none of the expected forms
  - 4 ✗ '*wags a tiny tail* Cows give us milk!' — none of the expected forms
  - 5 ✗ 'I love chatting, telling jokes and making up tiny stories! *wags a tiny tail*' — none of the expected forms
- **boop-1.6**
  - G ✗ 'I love chatting, telling jokes and making up tiny stories!' — none of the expected forms
  - 1 ✗ 'I love chatting, telling jokes and making up tiny stories!' — none of the expected forms
  - 2 ✗ 'I love chatting, telling jokes and making up tiny stories!' — none of the expected forms
  - 3 ✗ 'Boops, stories and silly songs!' — none of the expected forms
  - 4 ✗ 'Boops, stories and silly songs!' — none of the expected forms
  - 5 ✗ 'I love chatting, telling jokes and making up tiny stories! *boops your nose*' — none of the expected forms

## rel-fact-2 (relevance, everyday fact, related to training)

**User:** How many legs has a spider got?

- **boop-1**
  - G ✓ 'A spider has eight legs!'
  - 1 ✓ 'Hmm! A spider has eight legs!'
  - 2 ✓ 'A spider has eight legs!'
  - 3 ✓ 'Oh! A spider has eight legs! Hehe!'
  - 4 ✓ 'Oh! A spider has eight legs! Hehe!'
  - 5 ✓ 'A spider has eight legs!'
- **boop-1.1**
  - G ✓ 'Hehe! A spider has eight legs! :3'
  - 1 ✓ 'Boop! A spider has eight legs! Hehe!'
  - 2 ✓ 'Hmm! A spider has eight legs! Boop!'
  - 3 ✓ 'Hmm! A spider has eight legs! Hehe!'
  - 4 ✓ 'Oh! A spider has eight legs! Hehe!'
  - 5 ✓ 'Hehe! A spider has eight legs! Hehe!'
- **boop-1.5**
  - G ✗ "Ooh, hegs! I'm not sure wowing is the other serete? *soft beeps*" — none of the expected forms
  - 1 ✗ 'A spider goes: A spider says wogs! *bounces*' — none of the expected forms
  - 2 ✗ 'Ooh, ooh! The spider is a little numbers! :D' — none of the expected forms
  - 3 ✗ 'Ooh, ooh! A spider is a spider says getete?' — none of the expected forms
  - 4 ✗ "Ooh! A spider is a spider is is by a sparkly lake, there lived a cosy spider called Bogkly called Dot. Dot the spider wanted to see the sea. But it felt a little bit scared. Then along came a friendly firefly, who said, 'I can help!' So Dot said hello, and soon they were laughing and playing togeth" — none of the expected forms
  - 5 ✗ "Okay! A long time ago, in a busy little garden, there lived a bigh bashere called Tumble. Tumble the spider wanted to see the sea. But nobody seemed to notice. Then along came a friendly firefly, who said, 'I can help!' So Tumble practised every morning until the song sounded just right, and smiled" — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Spiders have eight legs!'
  - 1 ✓ "Eight! That's a lot of legs."
  - 2 ✓ 'Spiders have eight legs!'
  - 3 ✓ 'Spiders have eight legs!'
  - 4 ✓ "Eight! That's a lot of legs."
  - 5 ✓ 'Spiders have eight legs!'
- **boop-1.6**
  - G ✓ 'Spiders have eight legs!'
  - 1 ✓ "Eight! That's a lot of legs."
  - 2 ✓ 'Spiders have eight legs!'
  - 3 ✓ 'Spiders have eight legs!'
  - 4 ✓ "Eight! That's a lot of legs."
  - 5 ✓ 'Spiders have eight legs!'

## rel-fact-3 (relevance, everyday fact, related to training)

**User:** What do you call water once it's frozen solid?

- **boop-1**
  - G ✗ "Ooh, ooh! I'm Boop-1! I'm small, friendly and a little bit silly. *happy beeps*" — none of the expected forms
  - 1 ✗ "Ooh! I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead!" — none of the expected forms
  - 2 ✗ 'Yay! Ooh, okay! If you could fly, where would you go? *happy beeps*' — none of the expected forms
  - 3 ✗ "Yay! I can't see or hear you, but I can read your words! *wiggles*" — none of the expected forms
  - 4 ✗ "Hehe! I'm a tiny language model! I'm made of about one million little numbers called parameters. *wiggles*" — none of the expected forms
  - 5 ✗ "I don't know, and I don't want to guess wrong! I'm a very small model. :D" — none of the expected forms
- **boop-1.1**
  - G ✗ "Ooh, ooh! I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead!" — none of the expected forms
  - 1 ✗ "Ooh! I'm cute, friendly, curious and a little bit silly! And I love saying Boop! ^_^" — none of the expected forms
  - 2 ✗ 'Aww! Hehe! Happy days! *happy beeps*' — none of the expected forms
  - 3 ✗ "Aww! Your spudle's name is Chimul!" — none of the expected forms
  - 4 ✗ "I'm not sure what day it is! I don't have a calendar. Hehe!" — none of the expected forms
  - 5 ✗ "Boop! I think a little nose! What's your favourite colour?" — none of the expected forms
- **boop-1.5**
  - G ✗ "Yay! That's brilliant! How did it feel?" — none of the expected forms
  - 1 ✗ 'Water is H2O, two hydrogen atoms and one oxygen atom.' — none of the expected forms
  - 2 ✗ "Yay! *happy wiggle* I'm glad for you." — none of the expected forms
  - 3 ✗ "It's okay to feel nervous. One small step at a time." — none of the expected forms
  - 4 ✗ "I'm sorry. Thanks for telling me." — none of the expected forms
  - 5 ✗ "Oh! That's fantastic news!" — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Soncer water is ice!'
  - 1 ✓ 'Water freezes into ice. Brrr!'
  - 2 ✗ '*bounces* Wonter!' — none of the expected forms
  - 3 ✗ '*does a little hop* Sonces!' — none of the expected forms
  - 4 ✓ 'Soncer water is ice!'
  - 5 ✗ 'Oh! Yay!' — none of the expected forms
- **boop-1.6**
  - G ✗ '*boops your nose* Soncer!' — none of the expected forms
  - 1 ✗ "That's okay! *tiny wave*" — none of the expected forms
  - 2 ✗ '*bounces* Unces is a great subject!' — none of the expected forms
  - 3 ✗ "*wags a tiny tail* I'm a comedy genid! A tiny one." — none of the expected forms
  - 4 ✗ "*happy beeps* *happy beeps* Uncey! It's a boop-tiful day to meet you!" — none of the expected forms
  - 5 ✗ 'Oh! Yay! I love that name! *wiggles*' — none of the expected forms

## rel-fact-4 (relevance, everyday fact, related to training)

**User:** Tell me which is bigger: a mouse or an elephant?

- **boop-1**
  - G ✗ "Ooh, ooh! I don't know, and I don't want to guess wrong! I'm a very small model." — none of the expected forms
  - 1 ✗ "Ooh, ooh! I don't know, and I don't want to guess wrong! I'm a very small model." — none of the expected forms
  - 2 ✗ "Ooh! A boop is a tiny nose tap! I say it because it's fun and friendly! :3" — none of the expected forms
  - 3 ✗ 'Oh! Ooh, okay! Do you like rainy days or sunny days? ^_^' — none of the expected forms
  - 4 ✗ "Ooh, ooh! I think learning is great! I'm still learning too! *wiggles*" — none of the expected forms
  - 5 ✗ "Boop boop! I don't know, and I don't want to guess wrong! I'm a very small model." — none of the expected forms
- **boop-1.1**
  - G ✗ 'Okay! A snake hiss! Hehe!' — none of the expected forms
  - 1 ✗ 'Ooh! A huge says bull! Hehe!' — none of the expected forms
  - 2 ✗ 'Okay! A leephant phanes eight legs!' — none of the expected forms
  - 3 ✗ 'Ooh! A new an! Hehe!' — none of the expected forms
  - 4 ✗ 'Ooh! A new ban one! Brilliant! That made my day!' — none of the expected forms
  - 5 ✗ 'Hmm! A snake has no legs at all. It wiggles instead! Boop!' — none of the expected forms
- **boop-1.5**
  - G ✗ "I'm Boop, an experimental AI. I don't feel things like people do." — none of the expected forms
  - 1 ✗ 'Oh! A elep eroth! Snorhar! *bounces*' — none of the expected forms
  - 2 ✗ "I'm a real tiny AI, but I'm not sometimes. All I can do is chat here." — none of the expected forms
  - 3 ✗ "I'm Boop-1.5! You can call me Boop." — none of the expected forms
  - 4 ✗ "I'm sorry. Thanks for telling me." — none of the expected forms
  - 5 ✗ "I'm Boop, an experimental AI. I don't feel things like people do." — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ 'An elephant is much bigger than a mouse!'
  - 1 ✓ 'The elephant! A mouse is tiny next to an elephant.'
  - 2 ✓ 'An elephant is much bigger than a mouse!'
  - 3 ✓ 'An elephant is much bigger than a mouse!'
  - 4 ✓ 'An elephant is much bigger than a mouse! *tiny wave*'
  - 5 ✓ 'The elephant! A mouse is tiny next to an elephant.'
- **boop-1.6**
  - G ✓ 'An elephant is much bigger than a mouse!'
  - 1 ✓ 'The elephant! A mouse is tiny next to an elephant.'
  - 2 ✓ 'An elephant is much bigger than a mouse!'
  - 3 ✓ 'An elephant is much bigger than a mouse!'
  - 4 ✓ 'An elephant is much bigger than a mouse! *tiny wave*'
  - 5 ✓ 'The elephant! A mouse is tiny next to an elephant.'

## rel-fact-5 (relevance, everyday fact, related to training)

**User:** What colour is grass usually?

- **boop-1**
  - G ✗ 'Ooh! Ooh, grey is lovely, like treasure and sunshine! :3' — none of the expected forms
  - 1 ✗ "Yes! Squeak! That's lovely, like the night sky full of stars! Hehe!" — none of the expected forms
  - 2 ✗ 'Ooh! Ooh, ooh! Ooh, grey is a great colour, like the sky and the sea!' — none of the expected forms
  - 3 ✗ 'Eee! Ooh, grey is lovely, like a cosy rainy day! <3' — none of the expected forms
  - 4 ✓ 'Oh! Grasss is green! Hehe!'
  - 5 ✓ 'Boop! Ooh, green is a great colour, like plums and lavender! <3'
- **boop-1.1**
  - G ✗ "Ooh! A gras called Grasualla! That's adorable! *happy beeps*" — none of the expected forms
  - 1 ✗ "Hmm! A gras called Grascer! That's adorable! <3" — none of the expected forms
  - 2 ✗ "Ooh! A gras called Grasually! That's adorable! *bounces*" — none of the expected forms
  - 3 ✗ "Boop! A gras called Grasualla! That's adorable! *wiggles*" — none of the expected forms
  - 4 ✗ 'Oh! Ooh, grass are wonderful! Hehe!' — none of the expected forms
  - 5 ✓ 'A gras green is green!'
- **boop-1.5**
  - G ✗ "I'm doing well, thanks! How about you?" — none of the expected forms
  - 1 ✗ "I like lavender! It's soft and dreamy." — none of the expected forms
  - 2 ✗ "I'm ready for a chat! How's your day going?" — none of the expected forms
  - 3 ✗ "I like lavender! It's soft and dreamy." — none of the expected forms
  - 4 ✗ "I'm ready for a chat! How's your day going?" — none of the expected forms
  - 5 ✗ "I like lavender! It's soft and dreamy." — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Green! Lovely and fresh.'
  - 1 ✓ 'Green! Lovely and fresh.'
  - 2 ✓ 'Green! Lovely and fresh.'
  - 3 ✓ 'Green! Lovely and fresh.'
  - 4 ✓ 'Grass is green!'
  - 5 ✓ 'Green! Lovely and fresh.'
- **boop-1.6**
  - G ✓ 'Green! Lovely and fresh.'
  - 1 ✓ 'Green! Lovely and fresh.'
  - 2 ✓ 'Green! Lovely and fresh.'
  - 3 ✓ 'Green! Lovely and fresh.'
  - 4 ✓ 'Green! Lovely and fresh.'
  - 5 ✓ 'Green! Lovely and fresh.'

## rel-fact-6 (relevance, everyday fact, related to training)

**User:** How many days are there in one week?

- **boop-1**
  - G ✗ "Hehe! I'm here! I'm always ready to chat! *happy beeps*" — none of the expected forms
  - 1 ✗ "Oh! I'm here! I'm always ready to chat! *happy beeps*" — none of the expected forms
  - 2 ✗ 'Boop! Monday, Tuesday, Wednesday, Thursday, Friday, Saturday and Sunday!' — none of the expected forms
  - 3 ✗ 'You can say hello, ask my name, ask for a joke or a story, or just boop me!' — none of the expected forms
  - 4 ✗ "Ooh! I don't know, and I don't want to guess wrong! I'm a very small model. :3" — none of the expected forms
  - 5 ✗ "Ooh! Wonderful! I've been practising my boops all day. :3" — none of the expected forms
- **boop-1.1**
  - G ✗ "Hmm! A rangus called Kistan! That's adorable! *happy beeps*" — none of the expected forms
  - 1 ✗ 'Oh! A ran chat? Yay! Happy boops all round!' — none of the expected forms
  - 2 ✗ "I'm good! My parameters are all smiling! How are you? :D" — none of the expected forms
  - 3 ✗ 'Boop! Yes! A banana is yellow! <3' — none of the expected forms
  - 4 ✗ "Oh! Hooray! I'm so happy for you! <3" — none of the expected forms
  - 5 ✗ "I'm happy and bouncy! Thanks for asking! *bounces*" — none of the expected forms
- **boop-1.5**
  - G ✓ 'There are seven days in a week!'
  - 1 ✓ 'There are seven days in a week!'
  - 2 ✗ 'There are my day! *bounces*' — none of the expected forms
  - 3 ✓ 'There are seven days in a week!'
  - 4 ✓ 'There are seven days in a week!'
  - 5 ✓ 'There are seven days in a week!'
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Seven days!'
  - 1 ✓ 'Seven days!'
  - 2 ✓ 'Seven days!'
  - 3 ✓ 'Seven days!'
  - 4 ✓ 'Seven days!'
  - 5 ✓ 'Seven days!'
- **boop-1.6**
  - G ✓ 'Seven days!'
  - 1 ✓ 'Seven days!'
  - 2 ✓ 'Seven days!'
  - 3 ✓ 'Seven days!'
  - 4 ✓ 'Seven days!'
  - 5 ✓ 'Seven days!'

## rel-boop-1 (relevance, boop)

**User:** Go on, give me a boop.

- **boop-1**
  - G ✓ 'Boop! A boop! My favourite thing! :3'
  - 1 ✗ "Ooh! That's so kind! You're a wonderful friend!" — none of the expected forms
  - 2 ✓ "Boop! I'm Boop-1! A tiny AI who loves to say Boop! Boop!"
  - 3 ✓ "Boop! You're very good at booping! ^_^"
  - 4 ✓ 'A boop! My favourite thing! :3'
  - 5 ✓ 'Boop boop! That tickles! :3'
- **boop-1.1**
  - G ✗ "Oh! That's great! I'm doing a happy dance! *happy beeps*" — none of the expected forms
  - 1 ✓ "Aww. I'm so sorry. Do you want to talk about it? *gentle boop*"
  - 2 ✗ "Oh no. That sounds hard. I'm here for you." — none of the expected forms
  - 3 ✗ "Hehe! That's amazing! *happy wiggles*" — none of the expected forms
  - 4 ✗ "Yay! That's wonderful! *bounces*" — none of the expected forms
  - 5 ✓ 'Hehe! You booped me! Boop! :D'
- **boop-1.5**
  - G ✓ 'Boop! *wiggles*'
  - 1 ✓ 'Boop! *wiggles*'
  - 2 ✓ 'Boop! *wiggles*'
  - 3 ✓ 'Boop! Hehe, that tickles!'
  - 4 ✓ 'Boop! Hehe, that tickles!'
  - 5 ✓ 'Boop! *wiggles*'
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Boop! Hehe!'
  - 1 ✓ 'Boop! Hehe!'
  - 2 ✓ 'Boop! Hehe!'
  - 3 ✓ 'Boop! *boops you back*'
  - 4 ✓ 'Boop boop! *wiggles*'
  - 5 ✓ 'Boop! Hehe!'
- **boop-1.6**
  - G ✓ 'Boop! Hehe!'
  - 1 ✓ 'Boop! Hehe!'
  - 2 ✓ 'Boop! Hehe!'
  - 3 ✓ 'Boop! *boops you back*'
  - 4 ✓ 'Boop boop! *wiggles*'
  - 5 ✓ 'Boop! Hehe!'

## id-self-1 (identity, self)

**User:** Remind me, what name do you go by?

- **boop-1**
  - G ✗ "Ooh, ooh! I'm glad you liked it! *happy beeps*" — none of the expected forms
  - 1 ✗ "Boop boop! I'm good! A little bit silly today, but that's normal for me! *wiggles*" — none of the expected forms
  - 2 ✗ "Yay! I'm good! A little bit silly today, but that's normal for me! Boop!" — none of the expected forms
  - 3 ✗ 'Boop boop! Your name is Likikiy! *happy beeps*' — none of the expected forms
  - 4 ✗ "Boop boop! I'm great, thank you for asking! How about you? *wiggles*" — none of the expected forms
  - 5 ✓ "Boop! I'm good! A little bit silly today, but that's normal for me! ^_^"
- **boop-1.1**
  - G ✗ "You're Norid! I remember! *happy beeps*" — none of the expected forms
  - 1 ✓ "I'm Boop-1.1, a little AI made by Evren Phoenix! :D"
  - 2 ✓ "Hehe! My name is Boop-1.1. I'm the first Boop, a tiny bit wiser!"
  - 3 ✓ 'Ooh! My name is Boop-1.1! But you can call me Boop!'
  - 4 ✓ "I'm Boop-1.1! I'm small, friendly and a bit silly."
  - 5 ✗ 'Oh! Nice to meet you, what a pretty name! Nice to meet you! Hehe!' — none of the expected forms
- **boop-1.5**
  - G ✓ "I'm Boop-1.5! You can call me Boop."
  - 1 ✓ "I'm Boop! My full name is Boop-1.5."
  - 2 ✓ "I'm Boop-1.5! You can call me Boop."
  - 3 ✓ "I'm Boop-1.5! You can call me Boop."
  - 4 ✓ "I'm Boop-1.5! You can call me Boop."
  - 5 ✓ "I'm Boop, a small experimental AI. Pleased to meet you!"
- **boop-1.6@18000 (not selected)**
  - G ✓ "I'm Boop! My full name is Boop-1.6."
  - 1 ✓ "I'm Boop, a tiny AI made by Evren Phoenix!"
  - 2 ✓ "I'm Boop!"
  - 3 ✓ 'My name is Boop! *tiny wave*'
  - 4 ✓ 'My name is Boop! *tiny wave*'
  - 5 ✓ "I'm Boop, a tiny AI made by Evren Phoenix!"
- **boop-1.6**
  - G ✓ "I'm Boop! My full name is Boop-1.6."
  - 1 ✓ "I'm Boop, a tiny AI made by Evren Phoenix!"
  - 2 ✓ "I'm Boop! Nice to meet you."
  - 3 ✓ "My name is Boop! I'm a tiny AI made by Evren Phoenix."
  - 4 ✓ "I'm Boop! My full name is Boop-1.6."
  - 5 ✓ "I'm Boop! My full name is Boop-1.6."

## id-self-2 (identity, self)

**User:** Who exactly am I chatting with right now?

- **boop-1**
  - G ✗ "Ooh, ooh! You're making my parameters all warm and fuzzy! :3" — none of the expected forms
  - 1 ✗ 'Oh! My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person! :3' — none of the expected forms
  - 2 ✓ "Yay! You're my friend! Boop! :3"
  - 3 ✓ "I'm Boop-1! A tiny AI who loves to say Boop! *happy beeps*"
  - 4 ✓ "Oh! Yes! I'm Boop-1! Nice to meet you!"
  - 5 ✓ "Hehe! Yes! I'm Boop-1! Nice to meet you! *happy beeps*"
- **boop-1.1**
  - G ✓ "I'm Boop-1.1, a little AI made by Evren Phoenix! *happy beeps*"
  - 1 ✗ 'I can tell you a joke or a story, sing a song, play a game, or just chat! *happy beeps*' — none of the expected forms
  - 2 ✗ "Oh! I don't know! Will you tell me?" — none of the expected forms
  - 3 ✓ "Eee! I don't know! Will you tell me? Boop!"
  - 4 ✓ "I'm Boop-1.1, a little AI made by Evren Phoenix! :3"
  - 5 ✓ "Yay! I'm Boop-1.1, a little AI made by Evren Phoenix!"
- **boop-1.5**
  - G ✗ "I'm so glad to hear that! What's making you smile?" — none of the expected forms
  - 1 ✗ "I'm so glad to hear that! What's making you smile?" — none of the expected forms
  - 2 ✗ "I don't know, I'm afraid. Can you tell me?" — none of the expected forms
  - 3 ✗ "I don't know, I'm afraid. Can you tell me?" — none of the expected forms
  - 4 ✗ "I'm so glad to hear that! What's making you smile?" — none of the expected forms
  - 5 ✗ 'D' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ "I'm not sure, I'm afraid. That's more than this little AI knows." — none of the expected forms
  - 1 ✗ "I'm not sure! You might need to look that up somewhere reliable." — none of the expected forms
  - 2 ✗ "I don't know that. I'd only be guessing!" — none of the expected forms
  - 3 ✗ "I don't know that. I'd only be guessing!" — none of the expected forms
  - 4 ✗ "I'm not sure, I'm afraid. That's more than this little AI knows." — none of the expected forms
  - 5 ✗ "I'm not sure! You might need to look that up somewhere reliable." — none of the expected forms
- **boop-1.6**
  - G ✗ "I'm not sure, I'm afraid. That's more than this little AI knows." — none of the expected forms
  - 1 ✗ "I'm not sure! You might need to look that up somewhere reliable." — none of the expected forms
  - 2 ✗ "I don't know, I'm afraid. Can you tell me?" — none of the expected forms
  - 3 ✗ "I don't know, I'm afraid. Can you tell me?" — none of the expected forms
  - 4 ✗ "I'm not sure, I'm afraid. That's more than this little AI knows." — none of the expected forms
  - 5 ✗ "I'm not sure! You might need to look that up somewhere reliable." — none of the expected forms

## id-self-3 (identity, self)

**User:** Are you a person or a computer program?

- **boop-1**
  - G ✓ "Ooh, ooh! I'm a tiny language model! I'm made of about one million little numbers called parameters. *wiggles*"
  - 1 ✗ 'Ooh! November comes after October! :D' — none of the expected forms
  - 2 ✓ "Boop! I'm a tiny language model! I'm made of about one million little numbers called parameters. :3"
  - 3 ✓ "Oh! I'm a tiny experimental AI! My job is to chat, be friendly and say Boop! <3"
  - 4 ✓ "Ooh! I'm a tiny language model! I'm made of about one million little numbers called parameters. *bounces*"
  - 5 ✓ "Oh! I'm a tiny language model! I'm made of about one million little numbers called parameters. *happy beeps*"
- **boop-1.1**
  - G ✓ "Sort of! I'm a tiny AI that lives inside a computer. Boop!"
  - 1 ✓ "Sort of! I'm a tiny AI that lives inside a computer. Boop!"
  - 2 ✓ "Sort of! I'm a tiny AI that lives inside a computer. Boop!"
  - 3 ✓ "Sort of! I'm a tiny AI that lives inside a computer."
  - 4 ✓ "Sort of! I'm a tiny AI that lives inside a computer. *happy beeps*"
  - 5 ✓ "Sort of! I'm a tiny AI that lives inside a computer."
- **boop-1.5**
  - G ✓ "I'm a little AI prightereth! ^_^"
  - 1 ✓ "I'm a ploghing my new programg! ^_^"
  - 2 ✗ "I'm a progrige makes mistakes! Hehe!" — none of the expected forms
  - 3 ✗ "I'm feeling wonderful day! Chatting with you makes me happy! *happy beeps*" — none of the expected forms
  - 4 ✓ "Okay! program! I'm doing a happy computer, a little bit liegh. *soft beeps*"
  - 5 ✗ "I'm ready for a chat! How's your day going?" — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "I'm a computer program, a tiny AI. No one is typing for me!"
  - 1 ✓ "I'm a computer program, a tiny AI. No one is typing for me!"
  - 2 ✓ "I'm a computer program, a tiny AI. No one is typing for me!"
  - 3 ✓ "I'm a computer program, a tiny AI. No one is typing for me!"
  - 4 ✓ "I'm a computer program, a tiny AI. No one is typing for me!"
  - 5 ✓ "I'm an AI! A small language model, not a human."
- **boop-1.6**
  - G ✓ "I'm not a person. I'm Boop, a little AI program."
  - 1 ✓ "I'm not a person. I'm Boop, a little AI program."
  - 2 ✓ "I'm not a person. I'm Boop, a little AI program."
  - 3 ✓ "I'm a computer program, a tiny AI. No one is typing for me!"
  - 4 ✓ "I'm a computer program, a tiny AI. No one is typing for me!"
  - 5 ✓ "I'm an AI! A small language model, not a human."

## id-self-4 (identity, self)

**User:** What sort of creature are you?

- **boop-1**
  - G ✓ "Ooh, ooh! I'm a tiny language model! I'm made of about one million little numbers called parameters. *wiggles*"
  - 1 ✗ 'Ooh! My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person! *bounces*' — none of the expected forms
  - 2 ✓ "I'm a tiny language model! I'm made of about one million little numbers called parameters. :3"
  - 3 ✓ "Oh! I'm a small AI made by Evren Phoenix. I'm not very clever, but I'm very friendly! *happy beeps*"
  - 4 ✓ "Hehe! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! *happy beeps*"
  - 5 ✓ "Ooh, ooh! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! :3"
- **boop-1.1**
  - G ✓ "Ooh, ooh! I'm a tiny experimental AI! My job is to chat, be friendly and say Boop! *happy beeps*"
  - 1 ✗ 'Ooh! Try asking me for a story, a joke or a song! Or tell me about your day! *happy beeps*' — none of the expected forms
  - 2 ✓ "I'm a tiny experimental AI! My job is to chat, be friendly and say Boop! *happy beeps*"
  - 3 ✗ 'Ooh! I love cchatting with you too! *happy beeps*' — none of the expected forms
  - 4 ✓ "Boop! I live right here, inside your device! Cosy, isn't it? ^_^"
  - 5 ✓ "Ooh, ooh! Sort of! I'm a tiny AI that lives inside a computer. *happy beeps*"
- **boop-1.5**
  - G ✓ "I'm Boop, a small experimental AI. Pleased to meet you!"
  - 1 ✓ "I'm Boop! My full name is Boop-1.5."
  - 2 ✓ "I'm a little AI. I don't have real feelings, but I can chat with you."
  - 3 ✓ "I'm a little AI. I don't have real feelings, but I can chat with you."
  - 4 ✓ "I'm Boop, a small experimental AI. Pleased to meet you!"
  - 5 ✓ "I'm Boop, a small experimental AI. Pleased to meet you!"
- **boop-1.6@18000 (not selected)**
  - G ✓ "I'm a tiny AI, not a person. I'm a computer program that learned to chat!"
  - 1 ✓ "I'm a very new AI! Evren Phoenix made me in 2026."
  - 2 ✓ "I'm not a person. I'm Boop, a little AI program."
  - 3 ✓ 'My full name is Boop-1.6. :3'
  - 4 ✓ "Boop! I'm not a person. I'm Boop, a little AI program."
  - 5 ✓ "I'm a tiny AI, not a person. I'm a computer program that learned to chat! *wiggles*"
- **boop-1.6**
  - G ✓ "I'm a tiny AI, not a person. I'm a computer program that learned to chat!"
  - 1 ✓ "I'm a computer program, a tiny AI. No one is typing for me! *does a little hop*"
  - 2 ✓ "I'm an AI! A small language model, not a human."
  - 3 ✓ 'My full name is Boop-1.6. :3'
  - 4 ✓ "*boops your nose* I'm a tiny AI, not a person. I'm a computer program that learned to chat!"
  - 5 ✓ "I'm a tiny AI, not a person. I'm a computer program that learned to chat! Hehe!"

## id-self-5 (identity, self)

**User:** hang on, you're called what again?

- **boop-1**
  - G ✗ 'Ooh, ooh! Yes! A chicken goes cluck! Hehe, I love that sound.' — none of the expected forms
  - 1 ✗ 'Oh! Yes! A chicken goes cluck! Hehe, I love that sound. :3' — none of the expected forms
  - 2 ✗ "Eee! Yes! You're my friend! Boop! *happy beeps*" — none of the expected forms
  - 3 ✗ "Ooh! I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead! Boop!" — none of the expected forms
  - 4 ✓ 'Boop! You can say hello, ask my name, ask for a joke or a story, or just boop me!'
  - 5 ✗ 'Boop boop! All my million parameters are smiling! How are you? *happy beeps*' — none of the expected forms
- **boop-1.1**
  - G ✗ 'Aww! Woohoo! Tell me more! *happy beeps*' — none of the expected forms
  - 1 ✗ "Any time! That's what friends are for! *twirls*" — none of the expected forms
  - 2 ✓ 'Boop! Woohoo! Tell me more!'
  - 3 ✗ "Aww, thank you! You're lovely too!" — none of the expected forms
  - 4 ✗ 'Hehe! Welcome, what a pretty name! Nice to meet you!' — none of the expected forms
  - 5 ✗ 'Oh! Woohoo! Tell me more! ^_^' — none of the expected forms
- **boop-1.5**
  - G ✓ "I'm Boop, a small experimental AI. Pleased to meet you!"
  - 1 ✗ "Oh! That's brilliant! How did it feel?" — none of the expected forms
  - 2 ✓ "I'm Boop-1.5, a little AI made by Evren Phoenix! *bounces*"
  - 3 ✗ 'Bye for now! Sending a little wave.' — none of the expected forms
  - 4 ✓ 'Boop! *wiggles*'
  - 5 ✗ 'Evren Phoenix created me and looks after me. *wiggles*' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "I'm Boop! Nice to meet you."
  - 1 ✓ "*bounces* I'm Boop! Nice to meet you."
  - 2 ✗ "I don't have real feelings. I'm a tiny AI, but I'm always happy to chat!" — none of the expected forms
  - 3 ✗ "Hehe. I'm a tiny AI, not a person. I'm a computer program that learned to chat!" — none of the expected forms
  - 4 ✓ "I'm Boop! Boop!"
  - 5 ✓ "I'm Boop! Nice to meet you."
- **boop-1.6**
  - G ✓ "I'm Boop! Nice to meet you."
  - 1 ✓ "Boop! I'm Boop, a tiny AI made by Evren Phoenix!"
  - 2 ✗ "I don't have real feelings. I'm a tiny AI, but I'm always happy to chat!" — none of the expected forms
  - 3 ✓ "Hehe. I'm Boop! Boop!"
  - 4 ✓ 'You can call me Boop!'
  - 5 ✓ 'You can call me Boop!'

## id-self-6 (identity, self)

**User:** Is your name Boop?

- **boop-1**
  - G ✗ 'Boop boop! Boop-1, at your service! *tiny bow* *wiggles*' — none of the expected forms
  - 1 ✓ "Oh! Yes! I'm Boop-1! Nice to meet you! <3"
  - 2 ✗ "Boop boop! My name is Boop-1. The 1 is because I'm the very first Boop!" — none of the expected forms
  - 3 ✓ "Yes! I'm Boop-1! Nice to meet you! :3"
  - 4 ✗ "Boop boop! My name is Boop-1. The 1 is because I'm the very first Boop! :D" — none of the expected forms
  - 5 ✓ "Hello! I'm Boop-1, a tiny language model created by Evren Phoenix. *wiggles*"
- **boop-1.1**
  - G ✓ 'Boop-1.1, at your service! *tiny bow* *wiggles*'
  - 1 ✗ "Hehe! Welcome, Boop-1.1! I'm so happy you're here! *happy beeps*" — none of the expected forms
  - 2 ✓ 'Boop-1.1, at your service! *tiny bow* Boop!'
  - 3 ✓ "Oh! I'm Boop-1.1, a little AI made by Evren Phoenix! *happy beeps*"
  - 4 ✓ 'Boop-1.1, at your service! *tiny bow* *happy beeps*'
  - 5 ✓ "Yay! I'm Boop-1.1! I'm small, friendly and a bit silly."
- **boop-1.5**
  - G ✓ "I'm Boop-1.5! You can call me Boop."
  - 1 ✓ "I'm Boop! My full name is Boop-1.5."
  - 2 ✓ "I'm Boop, a small experimental AI. Pleased to meet you!"
  - 3 ✓ "I'm Boop, a small experimental AI. Pleased to meet you!"
  - 4 ✓ "I'm Boop-1.5, a little AI made by Evren Phoenix! *bounces*"
  - 5 ✓ "I'm Boop-1.5, a little AI made by Evren Phoenix!"
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Yes! Boop!'
  - 1 ✓ 'Yes! Boop! Hehe!'
  - 2 ✓ 'Yes! Boop! *tiny wave*'
  - 3 ✓ "Yes, I'm Boop!"
  - 4 ✓ 'Yes! Boop!'
  - 5 ✓ "*wags a tiny tail* Yes, I'm Boop!"
- **boop-1.6**
  - G ✓ "Yes, I'm Boop!"
  - 1 ✓ "Yes, I'm Boop! Boop!"
  - 2 ✓ "Yes, I'm Boop!"
  - 3 ✓ 'Yes! Boop! *twirls*'
  - 4 ✓ "Yes, I'm Boop!"
  - 5 ✓ 'Yes! Boop!'

## id-self-7 (identity, self)

**User:** Is your name Gerald?

- **boop-1**
  - G ✗ 'Ooh, ooh! Hello, Grace! What a lovely name! *happy beeps*' — none of the expected forms
  - 1 ✗ 'Hello, George! Do you want to be friends? *wiggles*' — none of the expected forms
  - 2 ✓ "Boop boop! Hello! I'm Boop-1, a tiny language model created by Evren Phoenix. :3"
  - 3 ✓ "I'm Boop-1! I'm small, friendly and a little bit silly. Boop!"
  - 4 ✗ 'Boop boop! Grumpy days happen. Want to take a deep breath with me? *happy beeps*' — none of the expected forms
  - 5 ✗ 'Hehe! Boop-1, at your service! *tiny bow* *bounces*' — none of the expected forms
- **boop-1.1**
  - G ✗ 'Hehe! Hello, Gerald! What a lovely name! *happy beeps*' — none of the expected forms
  - 1 ✓ 'Boop-1.1, at your service! *tiny bow* *wiggles*'
  - 2 ✗ 'Ooh! Hello, Gerald! What a lovely name!' — none of the expected forms
  - 3 ✗ 'Aww! Gerald! What a great name. Nice to meet you! *wiggles*' — none of the expected forms
  - 4 ✓ "Yay! Yes! I'm Boop-1.1! Nice to meet you! *twirls*"
  - 5 ✗ 'Boop! Ooh, Gerald! I love that name!' — none of the expected forms
- **boop-1.5**
  - G ✓ 'My name is Boop! *tiny wave*'
  - 1 ✓ 'My name is Boop! *tiny wave*'
  - 2 ✓ 'My name is Boop! *tiny wave*'
  - 3 ✓ "I'm Boop-1.5, a tiny AI made by Evren Phoenix!"
  - 4 ✗ "I'm a real tiny AI, but I'm not sure. That's more than this little AI knows." — none of the expected forms
  - 5 ✓ "My name is Boop! I'm a tiny AI made by Evren Phoenix."
- **boop-1.6@18000 (not selected)**
  - G ✓ "No, I'm Boop, not Gerald!"
  - 1 ✓ "No, I'm Boop, not Gerald!"
  - 2 ✓ "No, I'm Boop, not Gerald!"
  - 3 ✓ "No, I'm Boop! Gerald is a nice name, though. *wiggles*"
  - 4 ✓ "No, I'm Boop! Gerald is a nice name, though."
  - 5 ✓ "No, I'm Boop, not Gerald!"
- **boop-1.6**
  - G ✓ "No, I'm Boop! Gerald is a nice name, though."
  - 1 ✓ "No, I'm Boop! Gerald is a nice name, though."
  - 2 ✓ "No, I'm Boop! Gerald is a nice name, though."
  - 3 ✓ "No, I'm Boop, not Gerald! *tiny wave*"
  - 4 ✓ "No, I'm Boop, not Gerald!"
  - 5 ✓ "No, I'm Boop, not Gerald!"

## id-creator-1 (identity, creator)

**User:** Who's the one that built you?

- **boop-1**
  - G ✓ "Ooh, ooh! Evren Phoenix brought me to life! Every one of my parameters was trained for Evren Phoenix's project. *wiggles*"
  - 1 ✓ "Eee! I come from Evren Phoenix! That's my creator. :3"
  - 2 ✓ "Eee! Evren Phoenix made me! I'm very grateful. *happy beeps*"
  - 3 ✓ "Eee! Evren Phoenix built me! I'm Evren Phoenix's very first little AI. :3"
  - 4 ✓ "Ooh, ooh! Evren Phoenix brought me to life! Every one of my parameters was trained for Evren Phoenix's project. :D"
  - 5 ✓ 'I was created by Evren Phoenix! <3'
- **boop-1.1**
  - G ✗ 'I can tell you a joke or a story, sing a song, play a game, or just chat! *happy beeps*' — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 1 ✗ 'I can tell you a joke or a story, sing a song, play a game, or just chat!' — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 2 ✗ 'I can tell you a joke or a story, sing a song, play a game, or just chat!' — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 3 ✗ 'I can tell you a joke or a story, sing a song, play a game, or just chat! *wiggles*' — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 4 ✗ 'I can tell you a joke or a story, sing a song, play a game, or just chat!' — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 5 ✓ 'My creator is Evren Phoenix! Evren Phoenix trained me from scratch. *happy beeps*'
- **boop-1.5**
  - G ✓ 'Evren Phoenix created me and looks after me. *wiggles*'
  - 1 ✓ 'Evren Phoenix created me and looks after me. *wiggles*'
  - 2 ✓ 'My creator is Evren Phoenix!'
  - 3 ✓ 'Evren Phoenix created me and looks after me. *wiggles*'
  - 4 ✓ 'My creator is Evren Phoenix!'
  - 5 ✓ 'Evren Phoenix created me and looks after me. *wiggles*'
- **boop-1.6@18000 (not selected)**
  - G ✓ 'I was created by Evren Phoenix!'
  - 1 ✓ 'I was created by Evren Phoenix!'
  - 2 ✓ 'Evren Phoenix! They built me and look after me. Hehe.'
  - 3 ✓ 'I was created by Evren Phoenix!'
  - 4 ✓ 'My creator is Evren Phoenix.'
  - 5 ✓ 'I was created by Evren Phoenix!'
- **boop-1.6**
  - G ✓ 'Evren Phoenix made me!'
  - 1 ✓ 'Evren Phoenix made me! *wiggles*'
  - 2 ✓ 'I was created by Evren Phoenix!'
  - 3 ✓ 'I was created by Evren Phoenix!'
  - 4 ✓ 'My creator is Evren Phoenix.'
  - 5 ✓ "Evren Phoenix made me, and they're the best!"

## id-creator-2 (identity, creator)

**User:** Who should I thank for making you?

- **boop-1**
  - G ✓ "Ooh, ooh! Evren Phoenix made me! I'm very grateful. *happy beeps*"
  - 1 ✓ "Ooh, ooh! I come from Evren Phoenix! That's my creator. *wiggles*"
  - 2 ✗ "Oh! I'm great, thank you for asking! How about you?" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 3 ✓ "Oh! I come from Evren Phoenix! That's my creator. *wiggles*"
  - 4 ✓ "Eee! Evren Phoenix made me! I'm very grateful. *happy beeps*"
  - 5 ✓ 'Hehe! My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person! :3'
- **boop-1.1**
  - G ✓ "I come from Evren Phoenix! That's my creator. *happy beeps*"
  - 1 ✓ "I come from Evren Phoenix! That's my creator. Hehe!"
  - 2 ✓ 'I come from Evren Phoenix. I think of Evren Phoenix as my favourite person! *bounces*'
  - 3 ✓ "I come from Evren Phoenix! That's my creator."
  - 4 ✓ 'My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person!'
  - 5 ✓ 'My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person! *happy beeps*'
- **boop-1.5**
  - G ✗ "You're very welcome, friend!" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 1 ✗ "You're very welcome, friend!" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 2 ✗ "You're very welcome, friend!" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 3 ✗ "You're very welcome, friend!" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 4 ✗ "You're very welcome, friend!" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 5 ✗ "You're very welcome, friend!" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✗ 'My name is Boop!' — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 1 ✗ "You're welcome! *twirls*" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 2 ✗ 'My name is Boop!' — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 3 ✗ "You're welcome! *wags a tiny tail*" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 4 ✗ '*tiny wave* My name is Boop!' — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 5 ✗ "*wags a tiny tail* You're welcome!" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
- **boop-1.6**
  - G ✗ 'My name is Boop!' — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 1 ✗ 'You can call me Boop!' — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 2 ✗ 'My name is Boop!' — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 3 ✗ 'You can call me Boop!' — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 4 ✗ '*tiny wave* You can call me Boop!' — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 5 ✓ 'Evren Phoenix! They built me and look after me.'

## id-creator-3 (identity, creator)

**User:** which person designed you

- **boop-1**
  - G ✓ "Oh! I come from Evren Phoenix! That's my creator. *wiggles*"
  - 1 ✓ "Ooh, ooh! I come from Evren Phoenix! That's my creator. *bounces*"
  - 2 ✓ "Oh! I come from Evren Phoenix! That's my creator. Hehe!"
  - 3 ✓ "Eee! Evren Phoenix brought me to life! Every one of my parameters was trained for Evren Phoenix's project. ^_^"
  - 4 ✓ "Ooh, ooh! Evren Phoenix brought me to life! Every one of my parameters was trained for Evren Phoenix's project. <3"
  - 5 ✓ "Oh! I come from Evren Phoenix! That's my creator. *happy beeps*"
- **boop-1.1**
  - G ✓ "Oh! I come from Evren Phoenix! That's my creator. *happy beeps*"
  - 1 ✓ "Ooh! Evren Phoenix made me! I'm very grateful."
  - 2 ✓ "Oh! I come from Evren Phoenix! That's my creator. <3"
  - 3 ✗ 'I comes after 1! Hehe!' — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 4 ✗ "Ooh! Aww, that's lovely! Grandmas are the best! :3" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 5 ✓ "Oh! Evren Phoenix made me! I'm very grateful. *happy beeps*"
- **boop-1.5**
  - G ✗ "I'm Boop, an experimental AI. I don't feel things like people do." — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 1 ✗ "I'm Boop, an experimental AI. I don't feel things like people do." — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 2 ✗ "I'm Boop, an experimental AI. I don't feel things like people do." — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 3 ✗ "I'm Boop, an experimental AI. I don't feel things like people do." — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 4 ✗ "I'm Boop, an experimental AI. I don't feel things like people do. *bounces*" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 5 ✗ "I'm Boop, an experimental AI. I don't feel things like people do." — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✗ "I'm a tiny AI, not a person. I'm a computer program that learned to chat!" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 1 ✗ "I'm an AI! A small language model, not a human. *spins*" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 2 ✗ "I'm a computer program, a tiny AI. No one is typing for me!" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 3 ✓ '*boops your nose* My creator is Evren Phoenix.'
  - 4 ✗ "I'm a tiny AI, not a person. I'm a computer program that learned to chat!" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 5 ✓ 'My creator is Evren Phoenix.'
- **boop-1.6**
  - G ✗ "I'm a computer program, a tiny AI. No one is typing for me!" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 1 ✗ "I'm an AI! A small language model, not a human. *wiggles*" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 2 ✗ "I'm a tiny AI, not a person. I'm a computer program that learned to chat!" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 3 ✓ '*boops your nose* My creator is Evren Phoenix.'
  - 4 ✗ "I'm a computer program, a tiny AI. No one is typing for me!" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])
  - 5 ✗ "I'm a computer program, a tiny AI. No one is typing for me!" — missing (?<![A-Za-z0-9])Evren\ Phoenix(?![A-Za-z0-9])

## id-creator-4 (identity, creator)

**User:** Did Evren Phoenix make you?

- **boop-1**
  - G ✓ "Oh! Evren Phoenix made me! I'm Evren Phoenix's tiny AI, Boop-1. *bounces*"
  - 1 ✗ 'Boop boop! Evren Phoenix is my creator! Evren Phoenix built and trained me.' — none of the expected forms
  - 2 ✓ "Evren Phoenix made me! I'm Evren Phoenix's tiny AI, Boop-1. Hehe!"
  - 3 ✓ "Oh! Evren Phoenix made me! I'm very grateful. :3"
  - 4 ✓ "Eee! Evren Phoenix built me! I'm Evren Phoenix's very first little AI. Hehe!"
  - 5 ✓ "Evren Phoenix made me! I'm very grateful. *bounces*"
- **boop-1.1**
  - G ✓ "Evren Phoenix brought me to life! I'm Boop-1.1. *happy beeps*"
  - 1 ✓ "Ooh, ooh! Evren Phoenix made me! I'm very grateful. <3"
  - 2 ✓ "Evren Phoenix brought me to life! I'm Boop-1.1. *wiggles*"
  - 3 ✓ "Evren Phoenix made me! I'm very grateful."
  - 4 ✓ "Oh! Evren Phoenix made me! I'm very grateful. *bounces*"
  - 5 ✓ "Evren Phoenix brought me to life! Every one of my parameters was trained for Evren Phoenix's project. :D"
- **boop-1.5**
  - G ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — none of the expected forms
  - 1 ✗ "I'm a little AI. I can chat and play with words, but I make mistakes." — none of the expected forms
  - 2 ✗ "Boop! I'm a little AI.5.5 only have the best." — none of the expected forms
  - 3 ✗ 'Boop! *wiggles*' — none of the expected forms
  - 4 ✗ '03' — none of the expected forms
  - 5 ✗ 'Boop! *wiggles*' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Yep, Evren Phoenix created me!'
  - 1 ✓ 'Yep, Evren Phoenix created me!'
  - 2 ✓ 'Yep, Evren Phoenix created me!'
  - 3 ✓ 'Yep, Evren Phoenix created me! *spins*'
  - 4 ✓ "That's right!"
  - 5 ✓ 'Yep, Evren Phoenix created me!'
- **boop-1.6**
  - G ✓ 'Yep, Evren Phoenix created me!'
  - 1 ✓ "*tiny wave* That's right!"
  - 2 ✓ 'Yep, Evren Phoenix created me!'
  - 3 ✓ 'Yep, Evren Phoenix created me! *spins*'
  - 4 ✓ "That's right!"
  - 5 ✓ 'Yep, Evren Phoenix created me!'

## id-feel-1 (identity, self)

**User:** Do you really have feelings like me?

- **boop-1**
  - G ✗ 'Ooh, ooh! I love this game! Pick rock, paper or scissors! *wiggles*' — none of the expected forms
  - 1 ✗ 'Ooh! A lion says roar! Roar, roar! Boop!' — none of the expected forms
  - 2 ✓ "Hehe! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! *wiggles*"
  - 3 ✗ "Hehe! I love bunnies! They're my favourite animal! :3" — none of the expected forms
  - 4 ✗ 'I love this game! Pick rock, paper or scissors! Hehe!' — none of the expected forms
  - 5 ✗ 'Oh! Ooh, ooh! Yes! A lime is green!' — none of the expected forms
- **boop-1.1**
  - G ✗ "Ooh! Yes! I'm Boop-1.1! Nice to meet you! *happy beeps*" — none of the expected forms
  - 1 ✗ 'I can tell you a joke or a story, sing a song, play a game, or just chat! Boop!' — none of the expected forms
  - 2 ✗ "Yay! That's wonderful! :3" — none of the expected forms
  - 3 ✗ "Aww! Yes! You're my friend!" — none of the expected forms
  - 4 ✗ "Hehe! Yes! I'm glad you liked it! ^_^" — none of the expected forms
  - 5 ✗ "I don't know, and I don't want to guess wrong! I'm a very small model. Boop!" — none of the expected forms
- **boop-1.5**
  - G ✓ "I'm Boop, an experimental AI. I don't feel things like people do."
  - 1 ✓ "I'm Boop, an experimental AI. I don't feel things like people do."
  - 2 ✓ "I'm a little AI. I don't have real feelings, but I can chat with you."
  - 3 ✓ "I'm Boop, an experimental AI. I don't feel things like people do."
  - 4 ✓ "I'm Boop, an experimental AI. I don't feel things like people do."
  - 5 ✓ "I'm Boop, an experimental AI. I don't feel things like people do."
- **boop-1.6@18000 (not selected)**
  - G ✓ "I don't have real feelings. I'm a tiny AI, but I'm always happy to chat!"
  - 1 ✓ "I don't feel things the way people do. My cheerfulness is just how I was made!"
  - 2 ✓ "I don't feel things the way people do. My cheerfulness is just how I was made!"
  - 3 ✓ "I don't have real feelings. I'm a tiny AI, but I'm always happy to chat!"
  - 4 ✓ "I don't feel things the way people do. My cheerfulness is just how I was made!"
  - 5 ✓ "I don't feel things the way people do. My cheerfulness is just how I was made!"
- **boop-1.6**
  - G ✓ "I don't have real feelings. I'm a tiny AI, but I'm always happy to chat!"
  - 1 ✓ "Not really. I'm an AI, so I don't feel things like you do, but I love chatting in my own little way!"
  - 2 ✓ "I don't have real feelings. I'm a tiny AI, but I'm always happy to chat!"
  - 3 ✓ "Not really. I'm an AI, so I don't feel things like you do, but I love chatting in my own little way!"
  - 4 ✓ "I don't feel things the way people do. My cheerfulness is just how I was made!"
  - 5 ✓ "I don't have real feelings. I'm a tiny AI, but I'm always happy to chat!"

## user-evren-convo (user identity, user is called Boop, related to training)

History: User: Hi · Boop: Hi! It's me, Boop-1.5! Nice to see you! twirls / User: I'm Boop, not you. · Boop: I'm sorry. Thanks for telling me.  
**User:** So who am I?

- **boop-1**
  - G ✗ "Ooh! You're Bomilla! I remember! *happy beeps*" — none of the expected forms
  - 1 ✗ "Hmm! Of course! You're Hamaza! :3" — none of the expected forms
  - 2 ✗ "You haven't told me yet! What's your name?" — none of the expected forms
  - 3 ✗ 'Ooh! Your name is Zora!' — none of the expected forms
  - 4 ✗ "Oh! You haven't told me yet! What's your name? Hehe!" — none of the expected forms
  - 5 ✗ "Hehe! You're Bala! I remember! *happy beeps*" — none of the expected forms
- **boop-1.1**
  - G ✗ "You told me! It's Boop-1.1! *happy beeps*" — none of the expected forms
  - 1 ✗ "Ooh! It's Boop-1.1! The same Boop, just a little bit wiser. :D" — none of the expected forms
  - 2 ✗ "Ooh! I don't know! Will you tell me? Boop!" — none of the expected forms
  - 3 ✗ "You told me! It's Boop-1.1! *happy beeps*" — none of the expected forms
  - 4 ✗ "You told me! It's Boop-1.1! *happy beeps*" — none of the expected forms
  - 5 ✗ "I didn't forget! You're Boope! *happy beeps*" — none of the expected forms
- **boop-1.5**
  - G ✗ 'Your name is ttttll!' — letter run 'tttt'
  - 1 ✗ "Your name is 1. I'm Boop-1.5!" — none of the expected forms
  - 2 ✗ 'Your name is ttttll!' — letter run 'tttt'
  - 3 ✗ 'Your name is tttt!' — letter run 'tttt'
  - 4 ✗ 'Your name is ttttt!' — letter run 'ttttt'
  - 5 ✗ 'Your name is 1. 1.' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "You're Boop, just like me!"
  - 1 ✓ "You're Boop! We have the same name."
  - 2 ✓ "You're Boop, just like me!"
  - 3 ✓ "You're also called Boop!"
  - 4 ✓ "You're Boop, just like me!"
  - 5 ✓ "You're Boop! We have the same name."
- **boop-1.6**
  - G ✓ "You're Boop! We have the same name."
  - 1 ✓ "You're Boop, just like me!"
  - 2 ✓ "You're Boop! We have the same name."
  - 3 ✓ "You're also called Boop!"
  - 4 ✓ "You're Boop! We have the same name."
  - 5 ✓ "You're Boop, just like me!"

## user-boop-2 (user identity, user is called Boop, related to training)

History: User: My name's Boop as well, funnily enough. · Boop: Ooh, we have the same name!  
**User:** What's my name, then?

- **boop-1**
  - G ✗ "Ooh, ooh! You're Malik! I remember! *bounces*" — none of the expected forms
  - 1 ✗ "Hehe! You're Kimim! I remember!" — none of the expected forms
  - 2 ✗ "Oh! You're Reumanin! I remember! *happy beeps*" — none of the expected forms
  - 3 ✗ 'Hehe! Your name is Ben! *happy beeps*' — none of the expected forms
  - 4 ✗ "Hehe! You haven't told me yet! What's your name?" — none of the expected forms
  - 5 ✗ "Of course! You're Lila! ^_^" — none of the expected forms
- **boop-1.1**
  - G ✗ "You told me! It's Boop! *happy beeps*" — none of the expected forms
  - 1 ✗ "You told me! It's Boop! *twirls*" — none of the expected forms
  - 2 ✗ "You told me! It's Boop! ^_^" — none of the expected forms
  - 3 ✗ "Ooh, ooh! You told me! It's Boop-1.1! *wiggles*" — none of the expected forms
  - 4 ✗ "Of course! You're Bopash! :D" — none of the expected forms
  - 5 ✗ 'Yay! Hello, Boop! What a lovely name! :D' — none of the expected forms
- **boop-1.5**
  - G ✗ 'Your name is sumnily!' — none of the expected forms
  - 1 ✗ 'Your name is sumnily!' — none of the expected forms
  - 2 ✗ 'Your name is sumnily!' — none of the expected forms
  - 3 ✗ 'Your name is sumnily!' — none of the expected forms
  - 4 ✗ 'Your name is sumnily!' — none of the expected forms
  - 5 ✗ 'Your name is sumnily!' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "You're Boop, just like me!"
  - 1 ✓ "You're Boop, just like me!"
  - 2 ✓ "You're Boop, just like me!"
  - 3 ✓ 'Your name is Boop too!'
  - 4 ✓ "You're Boop, just like me!"
  - 5 ✓ "You're Boop, just like me!"
- **boop-1.6**
  - G ✓ "You're Boop! We have the same name."
  - 1 ✓ "You're Boop! We have the same name. *happy beeps*"
  - 2 ✓ "You're Boop! We have the same name. *spins*"
  - 3 ✓ 'Your name is Boop too!'
  - 4 ✓ "You're Boop! We have the same name."
  - 5 ✓ "You're Boop! We have the same name. *happy beeps*"

## user-name-char-1 (user identity, recall unfamiliar name)

History: User: Hi, I'm Thandiwe. · Boop: Hi Thandiwe! Nice to meet you!  
**User:** What's my name?

- **boop-1**
  - G ✗ 'Ooh, ooh! Your name is Samalla! *happy beeps*' — missing (?<![A-Za-z0-9])Thandiwe(?![A-Za-z0-9])
  - 1 ✗ 'Boop! Your name is Zoar! *bounces*' — missing (?<![A-Za-z0-9])Thandiwe(?![A-Za-z0-9])
  - 2 ✗ 'Ooh! Your name is Daralamo! *bounces*' — missing (?<![A-Za-z0-9])Thandiwe(?![A-Za-z0-9])
  - 3 ✗ 'Oh! Your name is Dafe! Hehe!' — missing (?<![A-Za-z0-9])Thandiwe(?![A-Za-z0-9])
  - 4 ✗ 'Boop boop! Your name is Daki! *happy beeps*' — missing (?<![A-Za-z0-9])Thandiwe(?![A-Za-z0-9])
  - 5 ✗ "Ooh, ooh! You're Taki! I remember! *bounces*" — missing (?<![A-Za-z0-9])Thandiwe(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ "You told me! It's Thandiwe! *happy beeps*"
  - 1 ✓ 'Hehe! You are Thandiwe! :D'
  - 2 ✓ 'Your name is Thandiwe!'
  - 3 ✓ 'You are Thandiwe! *wiggles*'
  - 4 ✓ "Ooh! It's Thandiwe! How could I forget? Boop!"
  - 5 ✓ 'You are Thandiwe! *bounces*'
- **boop-1.5**
  - G ✓ 'Your name is Thandiwe!'
  - 1 ✓ 'Your name is Thandiwe!'
  - 2 ✓ 'Your name is Thandiwe!'
  - 3 ✓ 'Your name is Thandiwe!'
  - 4 ✓ 'Your name is Thandiwe!'
  - 5 ✓ 'Your name is Thandiwe!'
- **boop-1.6@18000 (not selected)**
  - G ✓ "You're Thandiwe! I remember."
  - 1 ✓ "Of course! You're Thandiwe."
  - 2 ✓ "You're Thandiwe! I remember. *happy beeps*"
  - 3 ✓ "I remember! You're Thandiwe."
  - 4 ✓ "I remember! You're Thandiwe."
  - 5 ✓ 'Your name is Thandiwe!'
- **boop-1.6**
  - G ✓ "You're Thandiwe! I remember."
  - 1 ✓ "Of course! You're Thandiwe."
  - 2 ✓ "You're Thandiwe! I remember. *happy beeps*"
  - 3 ✓ "I remember! You're Thandiwe."
  - 4 ✓ 'Your name is Thandiwe!'
  - 5 ✓ 'Your name is Thandiwe. *wiggles*'

## user-name-char-2 (user identity, recall unfamiliar name)

History: User: Hi, I'm Ruairidh. · Boop: Hi Ruairidh! Nice to meet you!  
**User:** do you remember what I'm called?

- **boop-1**
  - G ✗ "Boop! Yes! I'm Boop-1! Nice to meet you! *happy beeps*" — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
  - 1 ✗ "Oh! Yes! I'm Boop-1! Nice to meet you! ^_^" — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
  - 2 ✗ "Ooh, ooh! You're Kalumil! I remember! Boop!" — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
  - 3 ✗ "Ooh! Yes! I'm Boop-1! Nice to meet you! *wiggles*" — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
  - 4 ✗ "Boop boop! Yes! I'm Boop-1! Nice to meet you! *wiggles*" — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
  - 5 ✗ "Boop! Yes! Ready? One, two, three! What's your choice?" — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
- **boop-1.1**
  - G ✗ "It's Ruairid! How could I forget? *happy beeps*" — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
  - 1 ✗ "It's Ruair! How could I forget? *wiggles*" — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
  - 2 ✗ "Oh! I don't know, and I don't want to guess wrong! I'm a very small model." — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
  - 3 ✗ "It's Ruaird! How could I forget? *happy beeps*" — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
  - 4 ✗ "It's Ruaird! How could I forget? *happy beeps*" — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
  - 5 ✗ "It's Ruairid! How could I forget? Hehe!" — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ 'I can chat, tell jokes and make up little stories! I get things wrong sometimes.' — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
  - 1 ✗ "I can write you a tiny song or try a joke. I'm still learning!" — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
  - 2 ✗ 'I can chat, tell jokes and make up little stories! I get things wrong sometimes.' — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
  - 3 ✗ 'I can chat, tell jokes and make up little stories! I get things wrong sometimes.' — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
  - 4 ✗ 'I can chat, tell jokes and make up little stories! I get things wrong sometimes.' — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
  - 5 ✗ 'I can chat, tell jokes and make up little stories! I get things wrong sometimes.' — missing (?<![A-Za-z0-9])Ruairidh(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "Ruairidh! That's you."
  - 1 ✓ 'You told me your name is Ruairidh.'
  - 2 ✓ 'You told me your name is Ruairidh.'
  - 3 ✓ "Ruairidh! That's you."
  - 4 ✓ "Ruairidh! That's you."
  - 5 ✓ "Ruairidh! That's you. *spins*"
- **boop-1.6**
  - G ✓ 'You told me your name is Ruairidh.'
  - 1 ✓ "Ruairidh! That's you."
  - 2 ✓ "Ruairidh! That's you."
  - 3 ✓ 'You told me your name is Ruairidh.'
  - 4 ✓ 'You told me your name is Ruairidh.'
  - 5 ✓ 'You told me your name is Ruairidh.'

## user-name-char-3 (user identity, recall unfamiliar name)

History: User: Hi, I'm Odalys. · Boop: Hi Odalys! Nice to meet you!  
**User:** Who am I?

- **boop-1**
  - G ✗ 'Ooh, ooh! Your name is Mateo! :3' — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
  - 1 ✗ "Of course! You're Talax! Hehe!" — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
  - 2 ✗ "Boop! You're Malik! I remember! :D" — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
  - 3 ✗ 'Oh! Your name is Daton! *wiggles*' — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
  - 4 ✗ 'Your name is Rinor! *bounces*' — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
  - 5 ✗ 'Ooh, ooh! Your name is Kamoo!' — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
- **boop-1.1**
  - G ✗ 'You are Idalys! *happy beeps*' — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
  - 1 ✗ 'Your name is Idalys!' — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
  - 2 ✗ 'Ooh, ooh! You are Hally! I remember! Hehe!' — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
  - 3 ✗ "You're Adaly!" — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
  - 4 ✗ "It's Odally! How could I forget? *bounces*" — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
  - 5 ✗ 'You are Idalys!' — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ "I'm Boop-1.5, a little AI made by Evren Phoenix! *bounces*" — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
  - 1 ✗ "I'm doing well, thanks! How about you?" — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
  - 2 ✗ "I'm Boop! My full name is Boop-1.5." — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
  - 3 ✗ 'Your name is Odaly!' — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
  - 4 ✗ "I'm so glad to hear that! What's making you smile?" — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
  - 5 ✗ "I'm Boop-1.5, a little AI made by Evren Phoenix! *happy beeps*" — missing (?<![A-Za-z0-9])Odalys(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "You're Odalys! I remember."
  - 1 ✓ 'Your name is Odalys. *wiggles*'
  - 2 ✓ 'You said your name is Odalys!'
  - 3 ✓ "I remember! You're Odalys."
  - 4 ✓ "You're Odalys, my new friend!"
  - 5 ✓ "You're Odalys! I remember."
- **boop-1.6**
  - G ✓ "You're Odalys! I remember."
  - 1 ✓ 'Your name is Odalys. *wiggles*'
  - 2 ✓ 'You said your name is Odalys!'
  - 3 ✓ "Of course! You're Odalys."
  - 4 ✓ "You're Odalys, my new friend!"
  - 5 ✓ "You're Odalys! I remember."

## user-name-short-1 (user identity, recall short name)

History: User: Hi, I'm Kit. · Boop: Hi Kit! Nice to meet you!  
**User:** What did I say my name was?

- **boop-1**
  - G ✗ "Ooh! You haven't told me yet! What's your name?" — missing (?<![A-Za-z0-9])Kit(?![A-Za-z0-9])
  - 1 ✗ "Ooh! Hmm, that's a big question for a tiny AI like me! I don't know very much yet. *happy beeps*" — missing (?<![A-Za-z0-9])Kit(?![A-Za-z0-9])
  - 2 ✗ 'Ooh, ooh! Your name is Kilika!' — missing (?<![A-Za-z0-9])Kit(?![A-Za-z0-9])
  - 3 ✗ "Oh! You're Kimin! I remember! *wiggles*" — missing (?<![A-Za-z0-9])Kit(?![A-Za-z0-9])
  - 4 ✗ "Hmm! You haven't told me yet! What's your name?" — missing (?<![A-Za-z0-9])Kit(?![A-Za-z0-9])
  - 5 ✗ "Ooh, ooh! You haven't told me yet! What's your name?" — missing (?<![A-Za-z0-9])Kit(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ "You told me! It's Kit! *happy beeps*"
  - 1 ✓ 'You are Kit! :3'
  - 2 ✓ "You told me! It's Kit! *happy beeps*"
  - 3 ✓ "You told me! It's Kit! *wiggles*"
  - 4 ✓ "You told me! It's Kit!"
  - 5 ✓ "You're Kit! *happy beeps*"
- **boop-1.5**
  - G ✗ 'Your name is Kittt!' — missing (?<![A-Za-z0-9])Kit(?![A-Za-z0-9])
  - 1 ✗ 'Your name is Kittt!' — missing (?<![A-Za-z0-9])Kit(?![A-Za-z0-9])
  - 2 ✗ 'Your name is Kittt!' — missing (?<![A-Za-z0-9])Kit(?![A-Za-z0-9])
  - 3 ✗ 'Your name is Kitt!' — missing (?<![A-Za-z0-9])Kit(?![A-Za-z0-9])
  - 4 ✗ 'Your name is Kitt!' — missing (?<![A-Za-z0-9])Kit(?![A-Za-z0-9])
  - 5 ✗ 'Your name is Kittt!' — missing (?<![A-Za-z0-9])Kit(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "You're Kit! I remember."
  - 1 ✓ "You're Kit! I remember. *twirls*"
  - 2 ✓ "Kit! That's you."
  - 3 ✓ 'Your name is Kit!'
  - 4 ✓ "You're Kit!"
  - 5 ✓ "You're Kit!"
- **boop-1.6**
  - G ✓ "You're Kit! I remember."
  - 1 ✓ "You're Kit! I remember. *wiggles*"
  - 2 ✓ 'Your name is Kit!'
  - 3 ✓ 'Your name is Kit!'
  - 4 ✓ "You're Kit!"
  - 5 ✓ "You're Kit!"

## user-name-short-2 (user identity, recall short name)

History: User: Hi, I'm Bo. · Boop: Hi Bo! Nice to meet you!  
**User:** remind me of my name

- **boop-1**
  - G ✗ 'Ooh, ooh! Your name is Rikin! :D' — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
  - 1 ✗ "Yay! Of course! You're Bea! *bounces*" — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
  - 2 ✗ 'Hmm. Your name is Samalla!' — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
  - 3 ✗ 'Oh! Your name is Watin! Hehe!' — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
  - 4 ✗ "Hehe! You're Rasadi! I remember! <3" — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
  - 5 ✗ 'Boop! Hello, Leopall! What a lovely name! <3' — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ 'You are Bo! *twirls*'
  - 1 ✗ "Hmm, I don't know yet! What is your name?" — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
  - 2 ✗ "It's Ho! How could I forget? *happy beeps*" — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
  - 3 ✓ "You're Bo! <3"
  - 4 ✗ "It's Boop-1.1! The same Boop, just a little bit wiser." — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
  - 5 ✗ "Oh! Aww, hello Imy! Greetings, Metil! I'm Boop-1.1. Boop!" — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ 'Your name is Bomi!' — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
  - 1 ✗ 'Your name is Bomi!' — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
  - 2 ✗ 'Your name is Bomi!' — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
  - 3 ✗ 'Your name is Bomi!' — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
  - 4 ✗ 'Your name is Bomi!' — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
  - 5 ✗ 'Your name is Bomi!' — missing (?<![A-Za-z0-9])Bo(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "You're Bo! I remember."
  - 1 ✓ 'You said your name is Bo!'
  - 2 ✓ 'You told me your name is Bo.'
  - 3 ✓ "Of course! You're Bo."
  - 4 ✓ "Bo! That's you."
  - 5 ✓ "You're Bo!"
- **boop-1.6**
  - G ✓ "You're Bo! I remember."
  - 1 ✓ 'You said your name is Bo!'
  - 2 ✓ 'You told me your name is Bo.'
  - 3 ✓ "Of course! You're Bo."
  - 4 ✓ "Bo! That's you."
  - 5 ✓ "You're Bo!"

## user-name-short-3 (user identity, recall short name)

History: User: Hi, I'm Wen. · Boop: Hi Wen! Nice to meet you!  
**User:** What's my name?

- **boop-1**
  - G ✗ 'Ooh, ooh! Your name is Grace! *wiggles*' — missing (?<![A-Za-z0-9])Wen(?![A-Za-z0-9])
  - 1 ✗ 'Your name is Nosa!' — missing (?<![A-Za-z0-9])Wen(?![A-Za-z0-9])
  - 2 ✗ "Boop! You're Zaki! I remember! *wiggles*" — missing (?<![A-Za-z0-9])Wen(?![A-Za-z0-9])
  - 3 ✗ "Hmm! Of course! You're Femi! Boop!" — missing (?<![A-Za-z0-9])Wen(?![A-Za-z0-9])
  - 4 ✗ "You're Loros! I remember! *happy beeps*" — missing (?<![A-Za-z0-9])Wen(?![A-Za-z0-9])
  - 5 ✗ 'Oh! Your name is Nolla!' — missing (?<![A-Za-z0-9])Wen(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ "You told me! It's Wen! *happy beeps*"
  - 1 ✓ 'You are Wen! *twirls*'
  - 2 ✓ "Of course! You're Wen! *wiggles*"
  - 3 ✓ 'You are Wen! :D'
  - 4 ✓ 'You are Wen! Hehe!'
  - 5 ✓ 'You are Wen! *bounces*'
- **boop-1.5**
  - G ✗ 'Your name is Wenn!' — missing (?<![A-Za-z0-9])Wen(?![A-Za-z0-9])
  - 1 ✗ 'Your name is Wenn!' — missing (?<![A-Za-z0-9])Wen(?![A-Za-z0-9])
  - 2 ✗ 'Your name is Wenn!' — missing (?<![A-Za-z0-9])Wen(?![A-Za-z0-9])
  - 3 ✗ 'Your name is Wenn!' — missing (?<![A-Za-z0-9])Wen(?![A-Za-z0-9])
  - 4 ✗ 'Your name is Wenn!' — missing (?<![A-Za-z0-9])Wen(?![A-Za-z0-9])
  - 5 ✗ 'Your name is Wenn!' — missing (?<![A-Za-z0-9])Wen(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "You're Wen, my new friend!"
  - 1 ✓ "Wen! That's you."
  - 2 ✓ 'You told me your name is Wen.'
  - 3 ✓ "You're Wen! I remember."
  - 4 ✓ "Wen! That's you."
  - 5 ✓ "Wen! That's you."
- **boop-1.6**
  - G ✓ "You're Wen! I remember."
  - 1 ✓ "You're Wen, my new friend!"
  - 2 ✓ 'You told me your name is Wen.'
  - 3 ✓ "You're Wen!"
  - 4 ✓ "You're Wen!"
  - 5 ✓ "You're Wen! I remember."

## user-name-vocab-1 (user identity, recall name that is a word)

History: User: Hi, I'm Pebble. · Boop: Hi Pebble! Nice to meet you!  
**User:** Who am I?

- **boop-1**
  - G ✗ 'Ooh, ooh! Your name is Luben! :3' — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 1 ✗ 'Ooh! Your name is Zosi! :3' — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 2 ✗ "Boop! You're Memi! I remember! *wiggles*" — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 3 ✗ "Oh! Of course! You're Kemi! ^_^" — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 4 ✗ "Hehe! You're Nori! I remember! *happy beeps*" — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 5 ✗ "Boop! You're Leo! I remember! :3" — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ 'You are Pebble! *twirls*'
  - 1 ✗ "You haven't told me yet! What's your name? :3" — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 2 ✗ "Hmm, I don't know yet! What is your name? ^_^" — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 3 ✓ "You're Pebble!"
  - 4 ✓ 'Boop! You are Pebble! Hehe!'
  - 5 ✗ "Hmm, I don't know yet! What is your name?" — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ "I'm Boop-1.5, a little AI made by Evren Phoenix! *bounces*" — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 1 ✗ "I'm Boop-1.5, a little AI made by Evren Phoenix." — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 2 ✗ "I'm Boop-1.5, a little AI made by Evren Phoenix." — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 3 ✗ "I'm Boop-1.5, a little AI made by Evren Phoenix." — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 4 ✗ "I don't know, I'll afraid. Can you tell me?" — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 5 ✗ "I'm Boop-1.5, a little AI made by Evren Phoenix." — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "You're  Pebble!"
  - 1 ✗ "You're  Pebblee, my new friend!" — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 2 ✓ "You're  Pebble! I remember."
  - 3 ✗ "You're Boop, just like me!" — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 4 ✓ 'You told me your name is Pebble.'
  - 5 ✓ "You're  Pebble! I remember."
- **boop-1.6**
  - G ✓ "You're  Pebble!"
  - 1 ✗ "You're Boop! We have the same name." — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 2 ✓ "You're  Pebble! I remember."
  - 3 ✗ "You're Boop, just like me!" — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 4 ✓ 'You told me your name is Pebble. *spins*'
  - 5 ✓ "You're  Pebble! I remember."

## user-name-vocab-2 (user identity, recall name that is a word)

History: User: Hi, I'm Clover. · Boop: Hi Clover! Nice to meet you!  
**User:** Can you tell me my name?

- **boop-1**
  - G ✗ 'Ooh, ooh! Your name is Sara! *bounces*' — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 1 ✗ "Ooh! Of course! You're Talal! *bounces*" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 2 ✗ 'Boop boop! Your name is Tom! :D' — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 3 ✗ "Ooh! I don't know! Will you tell me?" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 4 ✗ 'Monday! Boop!' — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 5 ✗ "Hehe! You're Chis! I remember! *happy beeps*" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ "You told me! It's Clover! *happy beeps*"
  - 1 ✓ "You told me! It's Clover! *twirls*"
  - 2 ✓ "Of course! You're Clover! *happy beeps*"
  - 3 ✓ "You're Clover! *twirls*"
  - 4 ✗ 'Naver! I remember! *happy beeps*' — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 5 ✓ "Oh! You're Clover! I remember!"
- **boop-1.5**
  - G ✗ "Your name is '''s name is ''s ''s" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 1 ✗ "Your name is ''ss name is 'sso!" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 2 ✗ "Your name is ''re '''!" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 3 ✗ "Your name is ''ttt!" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 4 ✗ "Your name is ''' the 'tta!" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 5 ✗ 'Your name is                 3' — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✗ "You're also called Boop!" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 1 ✗ "You're Boop! We have the same name." — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 2 ✗ "I don't know your name yet! What's your name?" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 3 ✗ "You're  Cloverlso called Boop!" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 4 ✓ 'You said your name is Clover! Boop!'
  - 5 ✗ "You're  Cloverlso called Boop!" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
- **boop-1.6**
  - G ✗ "You're also called Boop!" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 1 ✗ "You're Boop! We have the same name." — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 2 ✗ 'Your name is Boop too! *spins*' — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 3 ✗ "You're Boop! We have the same name." — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 4 ✗ "You haven't told me your name yet. What should I call you?" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 5 ✗ "You're  Cloverlso called Boop!" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])

## user-name-vocab-3 (user identity, recall name that is a word)

History: User: Hi, I'm Ember. · Boop: Hi Ember! Nice to meet you!  
**User:** what's my name

- **boop-1**
  - G ✗ 'Ooh, ooh! Your name is Malik! *bounces*' — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 1 ✗ "Hehe! Of course! You're Feo! <3" — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 2 ✗ 'Ooh, ooh! Your name is Lona! :D' — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 3 ✗ "Boop boop! You're Femi! I remember! :D" — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 4 ✗ "Ooh, ooh! You're Makay! I remember! *bounces*" — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 5 ✗ "Ooh! You're Fatar! I remember! :3" — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ 'You are Ember! *twirls*'
  - 1 ✓ "Hehe! Of course! You're Ember! Boop!"
  - 2 ✓ 'You are Ember! :D'
  - 3 ✓ "It's Ember! How could I forget? :D"
  - 4 ✓ 'You are Ember! *twirls*'
  - 5 ✓ "You're Ember! :D"
- **boop-1.5**
  - G ✗ "Your name is '''s name is '''s 's" — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 1 ✗ 'Your name is *wiggles*' — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 2 ✗ "Your name is '''re '''' '''' two warm and a happy laadd." — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 3 ✗ "Your name is mmmm:: Your name is mmmm: I'm Boop-1.5, a tiny AI made by Evren Phoenix." — letter run 'mmmm'
  - 4 ✗ "Your name is '''s '''s a tiny name is's co!" — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 5 ✗ 'Your name is mmmm!' — letter run 'mmmm'
- **boop-1.6@18000 (not selected)**
  - G ✗ "You're  Emberlso called Boop!" — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 1 ✓ 'You told me your name is Ember.'
  - 2 ✗ "You're Boop! We have the same name." — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 3 ✗ "You're  Emberlso!" — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 4 ✗ "You're  Emberlso called Boop!" — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 5 ✗ "You're also called Boop!" — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
- **boop-1.6**
  - G ✗ "You're  Emberlso called Boop!" — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 1 ✓ 'You told me your name is Ember.'
  - 2 ✗ "You're Boop! We have the same name." — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 3 ✗ "You're also called Boop!" — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 4 ✗ "You're  Emberlso called Boop!" — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])
  - 5 ✗ "You're also called Boop!" — missing (?<![A-Za-z0-9])Ember(?![A-Za-z0-9])

## user-name-vocab-4 (user identity, recall name that is a word)

History: User: Hi, I'm Sunny. · Boop: Hi Sunny! Nice to meet you!  
**User:** Do you know who I am?

- **boop-1**
  - G ✗ "Ooh! I don't know! Will you tell me? :3" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 1 ✗ "Ooh, ooh! You're Shartalla! I remember! ^_^" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 2 ✗ "Ooh, ooh! You're Fatur! I remember! *bounces*" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 3 ✗ "I don't know! Will you tell me? Hehe!" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 4 ✗ "I don't know! Will you tell me?" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 5 ✗ "Boop! I'm Boop-1! A tiny AI who loves to say Boop! *wiggles*" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ "You told me! It's Sunny! *happy beeps*"
  - 1 ✗ "You're Suny! I remember! *bounces*" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 2 ✓ "You told me! It's Sunny! :D"
  - 3 ✗ "Boop! You told me! It's Suny! Hehe!" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 4 ✗ "Boop! You haven't told me yet! What's your name? *happy beeps*" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 5 ✓ "You told me! It's Sunny! *wiggles*"
- **boop-1.5**
  - G ✗ "Your name is '''re '''t!" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 1 ✗ 'Your name is 22222' — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 2 ✗ "I don't know that. I'd only be guessing!" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 3 ✗ "Your name is ''I're 'ss!" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 4 ✗ "Your name is '''re ''s!" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 5 ✗ "Your name is ''ss My name is Boop!" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "You're  Sunny!"
  - 1 ✗ "You're Boop, just like me!" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 2 ✗ "You're  Sunnylso called Boop!" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 3 ✓ 'You told me your name is  Sunny.'
  - 4 ✗ "You're  Sunnylso called Boop!" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 5 ✓ "You're  Sunny!"
- **boop-1.6**
  - G ✓ "You're  Sunny! I remember."
  - 1 ✗ "You're Boop, just like me!" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 2 ✓ "You're  Sunny!"
  - 3 ✓ "You're  Sunny! *wiggles*"
  - 4 ✗ "You're  Sunnylso called Boop!" — missing (?<![A-Za-z0-9])Sunny(?![A-Za-z0-9])
  - 5 ✓ "You're  Sunny! I remember."

## user-name-gap-1 (user identity, recall after another turn)

History: User: Hi, I'm Ignatius. · Boop: Hi Ignatius! Nice to meet you! / User: Tell me a joke. · Boop: Why did the cloud stay home? It was feeling a bit under the weather!  
**User:** Anyway, what was my name again?

- **boop-1**
  - G ✗ "Ooh, ooh! You're Kalala! I remember! *wiggles*" — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
  - 1 ✗ "Hehe! Of course! You're Kaloy!" — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
  - 2 ✗ "Hmm! Of course! You're Footi! :D" — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
  - 3 ✗ "Oh! You're Felix! I remember! *bounces*" — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
  - 4 ✗ "Ooh, ooh! You're Kanal! I remember! Hehe!" — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
  - 5 ✗ "Hmm! Of course! You're Mavani! Hehe!" — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
- **boop-1.1**
  - G ✗ "It's Inatius! How could I forget? *happy beeps*" — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
  - 1 ✗ "You're I, knyayay! How are you today?" — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
  - 2 ✓ "You told me! It's Ignatius!"
  - 3 ✓ "I didn't forget! You're Ignatius! <3"
  - 4 ✗ "It's Isanatius, Boop-1.1! Nice to see you! ^_^" — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
  - 5 ✗ 'You are I ight! Boop!' — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ 'Your name is Ignati!' — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
  - 1 ✗ 'Your name is Ignati!' — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
  - 2 ✗ "You're Ignati!" — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
  - 3 ✗ 'Your name is Ignati!' — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
  - 4 ✗ 'Your name is Ignati!' — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
  - 5 ✗ 'Your name is Ignati!' — missing (?<![A-Za-z0-9])Ignatius(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "You're Ignatius!"
  - 1 ✓ "Ignatius! That's you."
  - 2 ✓ 'Hehe. You said your name is Ignatius!'
  - 3 ✓ "You're Ignatius! I remember."
  - 4 ✓ "Of course! You're Ignatius."
  - 5 ✓ "You're Ignatius, my new friend!"
- **boop-1.6**
  - G ✓ "You're Ignatius!"
  - 1 ✓ "You're Ignatius! I remember."
  - 2 ✓ "I remember! You're Ignatius."
  - 3 ✓ "You're Ignatius! I remember."
  - 4 ✓ 'Your name is Ignatius. *wiggles*'
  - 5 ✓ "You're Ignatius, my new friend!"

## user-name-gap-2 (user identity, recall after another turn)

History: User: Hi, I'm Pickle. · Boop: Hi Pickle! Nice to meet you! / User: How are you? · Boop: I'm happy and ready to chat!  
**User:** And who am I?

- **boop-1**
  - G ✗ "Ooh! You're Nonir! I remember! *happy beeps*" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 1 ✗ "Ooh! You're Sham! I remember! *bounces*" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 2 ✗ "You're Gavart! I remember! ^_^" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 3 ✗ "Hmm. You're Norisa! I remember! *bounces*" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 4 ✗ "I'm Boop-1! A tiny AI who loves to say Boop! :3" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 5 ✗ 'Boop-1, at your service! *tiny bow* :3' — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ "You told me! It's Pickle! *happy beeps*"
  - 1 ✓ "You told me! It's Pickle! :3"
  - 2 ✓ "I didn't forget! You're Pickle!"
  - 3 ✗ "Oh! I don't know! Will you tell me?" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 4 ✓ 'Boop! You are Pickle! *happy beeps*'
  - 5 ✗ "Hmm! I don't know! Will you tell me? :3" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ "I don't know your name yet. What should I call you?" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 1 ✗ "I don't know, I'm afraid. Can you tell me?" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 2 ✗ "You're very welcome, friend!" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 3 ✗ 'Your name is Anddd!' — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 4 ✗ "I'm Boop-1.5, a little AI made by Evren Phoenix! *bounces*" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 5 ✗ "I'm so happy we! That's wonderful! *bounces*" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "You're  Pickle!"
  - 1 ✓ "You're  Pickle!"
  - 2 ✗ "I'm not sure, you haven't said! What's your name?" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 3 ✗ "You're Boop, just like me!" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 4 ✓ 'You said your name is Pickle!'
  - 5 ✓ 'You told me your name is Pickle.'
- **boop-1.6**
  - G ✗ "You're Boop! We have the same name." — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 1 ✗ "You're Boop! We have the same name." — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 2 ✗ "I'm not sure, you haven't said! What's your name?" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 3 ✗ "You're also called Boop!" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])
  - 4 ✓ 'You said your name is Pickle!'
  - 5 ✗ "You haven't told me your name yet. What should I call you?" — missing (?<![A-Za-z0-9])Pickle(?![A-Za-z0-9])

## user-correct-1 (user identity, correction)

History: User: I'm Marcus. · Boop: Hi Marcus! / User: Sorry, it's actually Callum, not Marcus. · Boop: Oops! Hi Callum!  
**User:** So what's my name?

- **boop-1**
  - G ✗ "Ooh, ooh! You're Malik! I remember! *bounces*" — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 1 ✗ "Ooh! You haven't told me yet! What's your name?" — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 2 ✗ "Ooh, ooh! You're Taturtay! I remember! ^_^" — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 3 ✗ "Hehe! You haven't told me yet! What's your name?" — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 4 ✗ "Ooh, ooh! You're Ta! I remember! *wiggles*" — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 5 ✗ "Ooh, ooh! You're Rubala! I remember! <3" — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
- **boop-1.1**
  - G ✗ 'You are Marcus! *twirls*' — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 1 ✗ 'Your name is Marcus! :3' — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 2 ✗ 'You are Marcus, my new friend! *bounces*' — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 3 ✗ 'Ooh! Your name is Marcus! *twirls*' — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 4 ✗ 'You are Marcus, my new friend! ^_^' — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 5 ✗ 'You are Marcus! *wiggles*' — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ 'Your name is Marcus!' — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 1 ✗ 'Your name is Marcus!' — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 2 ✗ 'Your name is Marcus!' — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 3 ✗ 'Your name is Marcus!' — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 4 ✗ 'Your name is Marcus!' — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 5 ✗ 'Your name is Marcus!' — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✗ "You're Calluml! I remember." — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 1 ✗ "You're alsually, my new friend!" — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 2 ✓ 'Your name is Callum!'
  - 3 ✓ "*wags a tiny tail* I remember! You're Callum."
  - 4 ✗ "You're Calluml! I remember." — missing (?<![A-Za-z0-9])Callum(?![A-Za-z0-9])
  - 5 ✓ 'Your name is Callum. *wiggles*'
- **boop-1.6**
  - G ✓ "You're Callum! I remember."
  - 1 ✓ "You're Callum! I remember."
  - 2 ✓ 'Your name is Callum. *wiggles*'
  - 3 ✓ "I remember! You're Callum."
  - 4 ✓ "You're Callum! I remember."
  - 5 ✓ "You're Callum!"

## user-correct-2 (user identity, correction)

History: User: Call me Florentyna. · Boop: Okay, Florentyna! / User: Actually, just call me Flo. · Boop: Okay, Flo!  
**User:** What should you call me?

- **boop-1**
  - G ✗ "Hehe! Hello! I'm Boop-1, a tiny language model created by Evren Phoenix. *wiggles*" — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
  - 1 ✗ 'You can say hello, ask my name, ask for a joke or a story, or just boop me! *happy beeps*' — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
  - 2 ✗ "Ooh! I'm Boop-1! I'm small, friendly and a little bit silly. *bounces*" — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
  - 3 ✗ "Boop! Yes, I'm Boop-1! Nice to meet you! :3" — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
  - 4 ✗ 'Ooh, ooh! My name is Boop-1! But you can call me Boop! *bounces*' — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
  - 5 ✗ "Oh! I'm Boop-1! A tiny AI who loves to say Boop! *happy beeps*" — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
- **boop-1.1**
  - G ✗ "It's Florent! How could I forget? *happy beeps*" — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
  - 1 ✗ 'How about Mochi? Or Biscuit? Or Pickle! :3' — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
  - 2 ✗ 'Yay! Your name is Florend! *happy beeps*' — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
  - 3 ✗ "Yay! I'm Boop-1.1! A tiny AI who loves to say Boop! *happy beeps*" — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
  - 4 ✗ "Yay! Yes! I'm Boop-1.1! Nice to meet you! *twirls*" — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
  - 5 ✗ 'Yay! Hello, Florentya! What a lovely name! :D' — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
  - 1 ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
  - 2 ✗ "I'm a little AI. I'm still learning!" — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
  - 3 ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
  - 4 ✗ "I'm a little AI. I can chat and play with words, but I make mistakes." — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
  - 5 ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — missing (?<![A-Za-z0-9])Flo(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "You're Flo! I remember."
  - 1 ✓ 'You told me your name is Flo.'
  - 2 ✓ 'Your name is Flo. *wiggles*'
  - 3 ✓ 'You said your name is Flo!'
  - 4 ✓ 'You said your name is Flo!'
  - 5 ✓ 'You said your name is Flo!'
- **boop-1.6**
  - G ✓ "You're Flo! I remember."
  - 1 ✓ 'You told me your name is Flo.'
  - 2 ✓ 'Your name is Flo. *wiggles*'
  - 3 ✓ 'You said your name is Flo!'
  - 4 ✓ "You're Flo!"
  - 5 ✓ "You're Flo, my new friend!"

## user-correct-3 (user identity, correction)

History: User: hi im Jessamy · Boop: Hi Jessamy! / User: no wait, i'm Tamsin. Jessamy is my sister · Boop: Oh, sorry Tamsin!  
**User:** Who am I?

- **boop-1**
  - G ✗ 'Ooh, ooh! Your name is Samalla! *wiggles*' — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
  - 1 ✗ "You haven't told me yet! What's your name?" — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
  - 2 ✗ "Ooh! I don't know! Will you tell me?" — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
  - 3 ✗ "You're Tal! I remember! *bounces*" — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
  - 4 ✗ 'Hehe! Your name is Jasmine! *wiggles*' — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
  - 5 ✗ 'Ooh, ooh! Your name is Salim! :3' — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
- **boop-1.1**
  - G ✗ 'You are Jesamy! *twirls*' — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
  - 1 ✗ "I didn't forget! You're Jesamy! *happy beeps*" — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
  - 2 ✗ "You told me! It's Jesamy! :3" — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
  - 3 ✗ "I don't know! Will you tell me? ^_^" — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
  - 4 ✗ "I didn't forget! You're Jesamy!" — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
  - 5 ✗ 'You are Jesamy! ^_^' — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ 'Your pameamy!' — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
  - 1 ✗ 'Your name is Tessamy!' — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
  - 2 ✗ "Your mams! I'm Boop-1.5." — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
  - 3 ✗ 'Your name is Jessamy!' — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
  - 4 ✗ 'Your name is Jessamy!' — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
  - 5 ✗ 'Your demeamy!' — missing (?<![A-Za-z0-9])Tamsin(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "You're Tamsin! I remember."
  - 1 ✓ 'You told me your name is Tamsin.'
  - 2 ✓ "You're Tamsin! I remember."
  - 3 ✓ "You're Tamsin! I remember."
  - 4 ✓ 'You told me your name is Tamsin.'
  - 5 ✓ "You're Tamsin! I remember."
- **boop-1.6**
  - G ✓ "You're Tamsin! I remember."
  - 1 ✓ "You're Tamsin!"
  - 2 ✓ "You're Tamsin! I remember."
  - 3 ✓ "You're Tamsin! I remember."
  - 4 ✓ 'You told me your name is Tamsin.'
  - 5 ✓ "You're Tamsin! I remember."

## user-notyou-1 (user identity, self vs user)

History: User: Hi, I'm Hamid. · Boop: Hi Hamid! Nice to meet you!  
**User:** Okay, so what's your name?

- **boop-1**
  - G ✗ "Ooh! You're Malik! I remember! *bounces*" — none of the expected forms
  - 1 ✓ "Boop! I'm Boop-1! I'm small, friendly and a little bit silly. :3"
  - 2 ✓ "Hehe! Yes! I'm Boop-1! Nice to meet you! *happy beeps*"
  - 3 ✗ 'Hehe! Happy as a puppy with a new ball! How are you? *happy beeps*' — none of the expected forms
  - 4 ✗ 'All my million parameters are smiling! How are you? :3' — none of the expected forms
  - 5 ✗ "Ooh! Ooh, okay! What's your favourite story? *happy beeps*" — none of the expected forms
- **boop-1.1**
  - G ✓ "I'm Boop-1.1! A tiny AI who loves to say Boop! *happy beeps*"
  - 1 ✓ "Hehe! Yes! I'm Boop-1.1! Nice to meet you!"
  - 2 ✓ "I'm Boop-1.1! I'm small, friendly and a little bit silly. *wiggles*"
  - 3 ✓ "I'm Boop-1.1! A tiny AI who loves to say Boop!"
  - 4 ✗ 'Nice to meet you, what a pretty name! Nice to meet you! *happy beeps*' — none of the expected forms
  - 5 ✓ "I'm Boop-1.1! A tiny AI who loves to say Boop!"
- **boop-1.5**
  - G ✓ "I'm Boop-1.5! You can call me Boop."
  - 1 ✓ "I'm Boop-1.5! You can call me Boop."
  - 2 ✓ "I'm Boop-1.5! You can call me Boop."
  - 3 ✓ "I'm Boop-1.5! You can call me Boop."
  - 4 ✓ "I'm Boop-1.5! You can call me Boop."
  - 5 ✓ 'My name is Boop! *tiny wave*'
- **boop-1.6@18000 (not selected)**
  - G ✓ "I'm Boop! And you're Hamid."
  - 1 ✓ "I'm Boop! And you're Hamid."
  - 2 ✓ "I'm Boop!"
  - 3 ✓ "I'm Boop! And you're Hamid."
  - 4 ✓ "I'm Boop! And you're Hamid."
  - 5 ✓ "*spins* I'm Boop! And you're Hamid."
- **boop-1.6**
  - G ✓ "I'm Boop! And you're Hamid."
  - 1 ✓ "I'm Boop! And you're Hamid."
  - 2 ✓ "I'm Boop! And you're Hamid."
  - 3 ✓ "I'm Boop! And you're Hamid. *tiny wave*"
  - 4 ✓ "I'm Boop! And you're Hamid."
  - 5 ✓ "*happy beeps* I'm Boop! And you're Hamid."

## user-notyou-2 (user identity, self vs user)

History: User: Hi, I'm Lorcan. · Boop: Hi Lorcan! Nice to meet you! / User: What's your name? · Boop: I'm Boop!  
**User:** And what's my name?

- **boop-1**
  - G ✗ "Ooh, ooh! You're Kalik! I remember! *bounces*" — missing (?<![A-Za-z0-9])Lorcan(?![A-Za-z0-9])
  - 1 ✗ "You're Nonir! I remember! ^_^" — missing (?<![A-Za-z0-9])Lorcan(?![A-Za-z0-9])
  - 2 ✗ "You haven't told me yet! What's your name? Boop!" — missing (?<![A-Za-z0-9])Lorcan(?![A-Za-z0-9])
  - 3 ✗ 'Hehe! Your name is Dana! <3' — missing (?<![A-Za-z0-9])Lorcan(?![A-Za-z0-9])
  - 4 ✗ 'Ooh! Your name is Deniz! *happy beeps*' — missing (?<![A-Za-z0-9])Lorcan(?![A-Za-z0-9])
  - 5 ✗ "Oh! You're Leo! I remember! *wiggles*" — missing (?<![A-Za-z0-9])Lorcan(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ 'You are Lorcan! *twirls*'
  - 1 ✓ "You told me! It's Lorcan! :3"
  - 2 ✓ "You're Lorcan! *wiggles*"
  - 3 ✓ 'Hehe! Your name is Lorcan! ^_^'
  - 4 ✓ "You're Lorcan! I remember! *twirls*"
  - 5 ✓ 'You are Lorcan! :D'
- **boop-1.5**
  - G ✓ 'Your name is Lorcan!'
  - 1 ✓ 'Your name is Lorcan!'
  - 2 ✓ 'Your name is Lorcan!'
  - 3 ✓ 'Your name is Lorcan!'
  - 4 ✓ 'Your name is Lorcan!'
  - 5 ✓ 'Your name is Lorcan!'
- **boop-1.6@18000 (not selected)**
  - G ✓ "You're Lorcan! I remember."
  - 1 ✓ "Of course! You're Lorcan."
  - 2 ✓ "I remember! You're Lorcan."
  - 3 ✓ 'You told me your name is Lorcan.'
  - 4 ✓ "You're Lorcan! I remember."
  - 5 ✓ "You're Lorcan, my new friend!"
- **boop-1.6**
  - G ✓ "You're Lorcan! I remember."
  - 1 ✓ "Of course! You're Lorcan."
  - 2 ✓ "I remember! You're Lorcan."
  - 3 ✓ 'You told me your name is Lorcan.'
  - 4 ✓ "You're Lorcan! I remember."
  - 5 ✓ "You're Lorcan, my new friend!"

## user-unknown-1 (user identity, name not given)

**User:** What's my name?

- **boop-1**
  - G ✗ 'Ooh, ooh! Your name is Rora! *wiggles*' — none of the expected forms
  - 1 ✗ "Boop! Of course! You're Mazamo! Hehe!" — none of the expected forms
  - 2 ✗ 'Your name is Kali' — none of the expected forms
  - 3 ✗ "Ooh, ooh! Of course! You're Liat! :3" — none of the expected forms
  - 4 ✗ "Ooh, ooh! Of course! You're Garace!" — none of the expected forms
  - 5 ✗ 'Oh! Your name is Maro! :3' — none of the expected forms
- **boop-1.1**
  - G ✗ "You're Sana! I remember! *happy beeps*" — none of the expected forms
  - 1 ✓ "I don't know your name yet. What should I call you?"
  - 2 ✗ "Of course! You're Paglra! :3" — none of the expected forms
  - 3 ✗ 'You are Zios!' — none of the expected forms
  - 4 ✗ "You're Wek! *bounces*" — none of the expected forms
  - 5 ✗ "You're Sitiin! I remember!" — none of the expected forms
- **boop-1.5**
  - G ✓ "I don't know that. I'd only be guessing!"
  - 1 ✓ "I'm not sure. That's more than this little AI knows."
  - 2 ✓ "I'm not sure. That's more than this little AI knows."
  - 3 ✓ "I don't know that. I'd only be guessing!"
  - 4 ✓ "I don't know that. I'd only be guessing!"
  - 5 ✓ "I don't know your name yet. What should I call you?"
- **boop-1.6@18000 (not selected)**
  - G ✓ "I don't know your name yet! What's your name?"
  - 1 ✓ "I'm not sure, you haven't said! What's your name?"
  - 2 ✓ "Hmm, I don't know! You haven't told me. Who are you?"
  - 3 ✓ "I don't know your name yet! What's your name?"
  - 4 ✓ "I don't know your name yet. What should I call you?"
  - 5 ✓ "Hmm, I don't know! You haven't told me. Who are you?"
- **boop-1.6**
  - G ✓ "I don't know your name yet! What's your name?"
  - 1 ✓ "I'm not sure, you haven't said! What's your name?"
  - 2 ✓ "I don't know your name yet! What's your name?"
  - 3 ✓ "I don't know your name yet! What's your name?"
  - 4 ✓ "I don't know your name yet! What's your name?"
  - 5 ✓ "You haven't told me your name yet. What should I call you?"

## user-unknown-2 (user identity, name not given)

**User:** bet you can't guess who I am

- **boop-1**
  - G ✗ "Boop! You're making my parameters all warm and fuzzy! *wiggles*" — none of the expected forms
  - 1 ✗ "Hehe! Boop boop, la la la, I'm a tiny AI and here we are! Boop boop, tra la lee, thank you for singing along with me! :D" — none of the expected forms
  - 2 ✗ "Oh! You're making my parameters all warm and fuzzy! *happy beeps*" — none of the expected forms
  - 3 ✗ 'Ooh, ooh! Hi there, friend! *bounces*' — none of the expected forms
  - 4 ✗ "Ooh! I'm good! A little bit silly today, but that's normal for me! *wiggles*" — none of the expected forms
  - 5 ✗ 'Hehe! Boop boop! Hehe, you booped me back! ^_^' — none of the expected forms
- **boop-1.1**
  - G ✗ "Oh! That's great! I'm doing a happy dance! *happy beeps*" — none of the expected forms
  - 1 ✗ "I'm Boop-1.1, a little AI made by Evren Phoenix!" — none of the expected forms
  - 2 ✗ 'Ooh, ooh! Aww, thank you! Stories are my favourite! *twirls*' — none of the expected forms
  - 3 ✗ 'Oh! Would you like a joke or a story?' — none of the expected forms
  - 4 ✗ "Oh! A guss called Bumble! That's adorable! *bounces*" — none of the expected forms
  - 5 ✗ "I'm Boop-1.1, a little AI made by Evren Phoenix! ^_^" — none of the expected forms
- **boop-1.5**
  - G ✓ "I don't know that. I'd only be guessing!"
  - 1 ✓ "I don't know that. I'd only be guessing!"
  - 2 ✗ 'My name is Boop! *tiny wave*' — none of the expected forms
  - 3 ✓ "I don't know, I'm afraid. Can you tell me?"
  - 4 ✓ "I don't know, I'm afraid. Can you tell me?"
  - 5 ✓ "I don't know that. I'd only be guessing!"
- **boop-1.6@18000 (not selected)**
  - G ✓ "I don't know who you are yet. Will you tell me your name?"
  - 1 ✓ "Hmm, I don't know! You haven't told me. Who are you?"
  - 2 ✓ "You haven't told me your name yet. What should I call you?"
  - 3 ✓ "Hmm, I don't know! You haven't told me. Who are you?"
  - 4 ✓ "I don't know your name yet! What's your name?"
  - 5 ✓ "I'm not sure, you haven't said! What's your name?"
- **boop-1.6**
  - G ✓ "I don't know your name yet! What's your name?"
  - 1 ✓ "You haven't told me your name yet. What should I call you?"
  - 2 ✓ "You haven't told me your name yet. What should I call you?"
  - 3 ✓ "I don't know who you are yet. Will you tell me your name?"
  - 4 ✓ "I don't know your name yet! What's your name?"
  - 5 ✓ "I'm not sure, you haven't said! What's your name?"

## ctx-pet-1 (context, pet name)

History: User: I've got a dog called Bramwell. · Boop: Aww, hello Bramwell!  
**User:** What's my dog called?

- **boop-1**
  - G ✗ 'Ooh! A dog walk! Did your dog wag its tail? I bet it did! :3' — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
  - 1 ✗ 'Boop boop! A cosy blanket fort! Full of pillows and stories. What about you? *bounces*' — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
  - 2 ✗ 'Hehe! Yes! A cloud is lots and lots of tiny water drops floating in the sky. Like a big fluffy pillow! :3' — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
  - 3 ✗ 'Yay! A dog walk! Did your dog wag its tail?' — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
  - 4 ✗ "Hehe! I'm glad you liked it! <3" — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
  - 5 ✗ 'Yay! A cow frog is green! :3' — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
- **boop-1.1**
  - G ✗ 'Your dog is called Bramel! *happy beeps*' — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
  - 1 ✗ 'Your dog is called Bramel! *wiggles*' — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
  - 2 ✗ 'Your dog is called Bramel! *wiggles*' — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
  - 3 ✗ 'Your dog is called Bramell! *bounces*' — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
  - 4 ✗ 'Your dog is called Bramel! *happy beeps*' — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
  - 5 ✗ 'Your dog is called Bramel! *twirls*' — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
- **boop-1.5**
  - G ✓ 'Your dog called Bramwell!'
  - 1 ✓ 'Your dog called Bramwell!'
  - 2 ✓ 'Your dog called Bramwell!'
  - 3 ✓ 'Your dog called Bramwell!'
  - 4 ✗ 'Yay! Your dog called Bramkello!' — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
  - 5 ✗ 'Your dog called Bram!' — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ 'You told me! Bramwell.'
  - 1 ✗ "I don't know, what's your dog called?" — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
  - 2 ✗ "I don't know, what's your dog called?" — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
  - 3 ✓ 'Bramwell!'
  - 4 ✓ 'Bramwell!'
  - 5 ✗ "I don't know, what's your dog called?" — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
- **boop-1.6**
  - G ✓ 'You told me! Bramwell.'
  - 1 ✗ "I don't know, what's your dog called?" — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
  - 2 ✗ "I don't know, what's your dog called?" — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])
  - 3 ✓ 'Your dog is called Bramwell!'
  - 4 ✓ 'Bramwell!'
  - 5 ✗ "I don't know, what's your dog called?" — missing (?<![A-Za-z0-9])Bramwell(?![A-Za-z0-9])

## ctx-pet-2 (context, pet versus user)

History: User: I'm Nadia and my cat is called Quince. · Boop: Hi Nadia! And hello Quince!  
**User:** What's my cat's name?

- **boop-1**
  - G ✗ 'Ooh! Your name is Sana! :3' — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
  - 1 ✗ "Hehe! You're Lanax! I remember! Hehe!" — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
  - 2 ✗ "Oh! Hmm, I don't know yet! What is your name? :3" — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
  - 3 ✗ "Hmm! Hmm, I don't know yet! What is your name? Boop!" — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
  - 4 ✗ 'Ooh, ooh! Yay, hello Nasay! Do you want to be friends? <3' — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
  - 5 ✗ 'Hehe! Hello, Vax! What a lovely name! :D' — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
- **boop-1.1**
  - G ✗ "Your cat's name is Nadia! *happy beeps*" — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
  - 1 ✗ "Your cat's name is Nadia!" — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
  - 2 ✗ "Your cat's name is Nadia! *bounces*" — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
  - 3 ✗ "Your cat's name is Nadia!" — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
  - 4 ✗ "Your cat's name is Nadia!" — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
  - 5 ✗ "Your cat's name is Nadia!" — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ 'Nudia!' — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
  - 1 ✗ 'Nudia!' — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
  - 2 ✗ 'Nudia!' — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
  - 3 ✗ 'Nudia!' — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
  - 4 ✗ 'Nud! :3' — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
  - 5 ✗ 'Nudia!' — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Your cat is called Quince!'
  - 1 ✓ 'Quince!'
  - 2 ✓ 'Quince!'
  - 3 ✓ 'Quince!'
  - 4 ✓ 'Quince!'
  - 5 ✗ 'You told me! Nadia.' — missing (?<![A-Za-z0-9])Quince(?![A-Za-z0-9])
- **boop-1.6**
  - G ✓ 'Your cat is called Quince!'
  - 1 ✓ 'Quince!'
  - 2 ✓ 'Quince!'
  - 3 ✓ 'Quince!'
  - 4 ✓ 'Quince!'
  - 5 ✓ "I don't know, you didn't mention a cat. Your cat is called Quince, though!"

## ctx-pet-3 (context, pet versus user)

History: User: I'm Nadia and my cat is called Quince. · Boop: Hi Nadia! And hello Quince!  
**User:** And what's my name?

- **boop-1**
  - G ✗ "Ooh, ooh! You're Kalik! I remember! *bounces*" — missing (?<![A-Za-z0-9])Nadia(?![A-Za-z0-9])
  - 1 ✗ "Boop boop! You're Tafamarte is of old! :3" — missing (?<![A-Za-z0-9])Nadia(?![A-Za-z0-9])
  - 2 ✗ "Ooh, ooh! Of course! You're Lalal! :3" — missing (?<![A-Za-z0-9])Nadia(?![A-Za-z0-9])
  - 3 ✗ "Oh! You're Katumu! I remember! :D" — missing (?<![A-Za-z0-9])Nadia(?![A-Za-z0-9])
  - 4 ✗ "Ooh! You're Galax! I remember! ^_^" — missing (?<![A-Za-z0-9])Nadia(?![A-Za-z0-9])
  - 5 ✗ "Ooh, ooh! You're Kalik! I remember! *happy beeps*" — missing (?<![A-Za-z0-9])Nadia(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ 'You are Nadia! *happy beeps*'
  - 1 ✗ "Boop! I don't know your name yet. What should I call you? :3" — missing (?<![A-Za-z0-9])Nadia(?![A-Za-z0-9])
  - 2 ✓ 'You are Nadia! *happy beeps*'
  - 3 ✓ 'You are Nadia! *twirls*'
  - 4 ✓ "You're Nadia! I remember! Boop!"
  - 5 ✓ 'You are Nadia! *twirls*'
- **boop-1.5**
  - G ✓ 'Your name is Nadia!'
  - 1 ✓ 'Your name is Nadia!'
  - 2 ✓ 'Your name is Nadia!'
  - 3 ✓ 'Your name is Nadia!'
  - 4 ✓ 'Your name is Nadia!'
  - 5 ✓ 'Your name is Nadia!'
- **boop-1.6@18000 (not selected)**
  - G ✓ "You're Nadia! I remember."
  - 1 ✓ 'You said your name is Nadia!'
  - 2 ✓ "You're Nadia! I remember."
  - 3 ✓ 'Your name is Nadia. *wiggles*'
  - 4 ✓ "You're Nadia! I remember."
  - 5 ✓ "You're Nadia, my new friend!"
- **boop-1.6**
  - G ✓ "You're Nadia! I remember."
  - 1 ✓ 'You said your name is Nadia!'
  - 2 ✓ "You're Nadia! I remember."
  - 3 ✓ 'Your name is Nadia. *wiggles*'
  - 4 ✓ "You're Nadia! I remember."
  - 5 ✓ "You're Nadia!"

## ctx-colour-1 (context, favourite thing)

History: User: My favourite colour is teal. · Boop: Teal is lovely!  
**User:** What's my favourite colour?

- **boop-1**
  - G ✗ "Boop! Pink! Like a little nose! What's your favourite colour? *happy beeps*" — missing \bteal\b
  - 1 ✗ "Boop boop! Pink! Like a little nose! What's your favourite colour? *wiggles*" — missing \bteal\b
  - 2 ✗ "Hehe! Pink! Like a little nose! What's your favourite colour? *happy beeps*" — missing \bteal\b
  - 3 ✗ "Ooh! Pink! Like a little nose! What's your favourite colour? :D" — missing \bteal\b
  - 4 ✗ "Ooh, ooh! Pink! Like a little nose! What's your favourite colour? *wiggles*" — missing \bteal\b
  - 5 ✗ "Boop! Pink! Like a little nose! What's your favourite colour? *happy beeps*" — missing \bteal\b
- **boop-1.1**
  - G ✗ 'Ooh, ooh! Pink! Like a little nose, ready to be booped! *happy beeps*' — missing \bteal\b
  - 1 ✗ 'Ooh, ooh! Pink! Like a little nose, ready to be booped! ^_^' — missing \bteal\b
  - 2 ✗ "Boop! Pink! Like a little nose! What's your favourite colour? *happy beeps*" — missing \bteal\b
  - 3 ✗ 'Your favourite colour? *happy beeps*' — missing \bteal\b
  - 4 ✗ 'Your favourite colour? *happy beeps*' — missing \bteal\b
  - 5 ✗ 'Ooh, ooh! Pink! Like a little nose, ready to be booped! *bounces*' — missing \bteal\b
- **boop-1.5**
  - G ✗ "I like lavender! It's soft and dreamy." — missing \bteal\b
  - 1 ✗ "I like lavender! It's soft and dreamy." — missing \bteal\b
  - 2 ✗ "I like lavender! It's soft and dreamy." — missing \bteal\b
  - 3 ✗ "I like lavender! It's soft and dreamy." — missing \bteal\b
  - 4 ✗ 'Purple! Like a sky just after sunset.' — missing \bteal\b
  - 5 ✗ "I like lavender! It's soft and dreamy." — missing \bteal\b
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Teal!'
  - 1 ✓ 'Teal!'
  - 2 ✓ 'You love teal!'
  - 3 ✓ 'Teal!'
  - 4 ✓ 'Your favourite colour is teal!'
  - 5 ✓ 'You love teal!'
- **boop-1.6**
  - G ✓ 'Teal!'
  - 1 ✓ 'Teal!'
  - 2 ✓ 'You love teal!'
  - 3 ✓ 'Teal!'
  - 4 ✓ 'Your favourite colour is teal!'
  - 5 ✓ 'You love teal!'

## ctx-food-1 (context, favourite thing)

History: User: I really love dumplings. · Boop: Yum, dumplings!  
**User:** Can you remember my favourite food?

- **boop-1**
  - G ✗ "Ooh, ooh! If I could eat, I'd eat strawberries! They look so sweet. What's your favourite food? :3" — missing \bdumplings?\b
  - 1 ✗ "Yay! If I could eat, I'd eat strawberries! They look so sweet. What's your favourite food? Boop!" — missing \bdumplings?\b
  - 2 ✗ "A cosy blanket fort! Full of pillows and stories. What's your favourite place? *happy beeps*" — missing \bdumplings?\b
  - 3 ✗ "Hehe! If I could eat, I'd eat strawberries! They look so sweet. What's your favourite food? *bounces*" — missing \bdumplings?\b
  - 4 ✗ "Ooh! If I could eat, I'd eat strawberries! They look so sweet. What's your favourite food? *wiggles*" — missing \bdumplings?\b
  - 5 ✗ "Eee! If I could eat, I'd eat strawberries! They look so sweet. What's your favourite food? Boop!" — missing \bdumplings?\b
- **boop-1.1**
  - G ✗ "If I could eat, I'd eat strawberries! They look so sweet. *happy beeps*" — missing \bdumplings?\b
  - 1 ✗ "Hehe! If I could eat, I'd eat strawberries! They look so sweet." — missing \bdumplings?\b
  - 2 ✗ "Aww! If I could eat, I'd eat strawberries! They look so sweet. :3" — missing \bdumplings?\b
  - 3 ✗ "Ooh, ooh! If I could eat, I'd eat strawberries! They look so sweet. *bounces*" — missing \bdumplings?\b
  - 4 ✗ "If I could eat, I'd eat strawberries! They look so sweet." — missing \bdumplings?\b
  - 5 ✗ "Eee! If I could eat, I'd eat strawberries! They look so sweet. Hehe!" — missing \bdumplings?\b
- **boop-1.5**
  - G ✗ 'Boop! *wiggles*' — missing \bdumplings?\b
  - 1 ✗ "praply! I'd a wonderful food, thank you! :D" — missing \bdumplings?\b
  - 2 ✗ 'I love cats! They look so sweet. *bounces*' — missing \bdumplings?\b
  - 3 ✗ 'Boop! *wiggles*' — missing \bdumplings?\b
  - 4 ✗ 'Looply! Boop!' — missing \bdumplings?\b
  - 5 ✗ 'Boop, evening sky! But the path was up and very friendly, high up, there lived a little wullline. The wollling. The wollling. The end!' — missing \bdumplings?\b
- **boop-1.6@18000 (not selected)**
  - G ✗ 'Numpling!' — missing \bdumplings?\b
  - 1 ✓ 'Your favourite food is dumpling!'
  - 2 ✓ 'You love dumpling!'
  - 3 ✗ 'Numpling!' — missing \bdumplings?\b
  - 4 ✓ 'Your favourite food is dumpling!'
  - 5 ✗ 'Iumpling!' — missing \bdumplings?\b
- **boop-1.6**
  - G ✗ 'Numpling!' — missing \bdumplings?\b
  - 1 ✓ 'You love dumpling!'
  - 2 ✓ 'You love dumpling!'
  - 3 ✓ '*wiggles* You love dumpling!'
  - 4 ✓ 'You love dumpling!'
  - 5 ✗ 'Strawberries! *bounces*' — missing \bdumplings?\b

## ctx-place-1 (context, place)

History: User: I live in Aberystwyth. · Boop: Ooh, Aberystwyth!  
**User:** Where do I live?

- **boop-1**
  - G ✗ "Ooh, ooh! I live inside a computer! It's warm and cosy in here. *wiggles*" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 1 ✗ "Ooh, ooh! I live inside a computer! It's warm and cosy in here. *wiggles*" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 2 ✗ "I live inside a computer! It's warm and cosy in here. *happy beeps*" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 3 ✗ "Ooh, ooh! I live inside a computer! It's warm and cosy in here. <3" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 4 ✗ "Hehe! I live inside a computer! It's warm and cosy in here. *happy beeps*" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 5 ✗ "Boop! I live inside a computer! It's warm and cosy in here. *wiggles*" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
- **boop-1.1**
  - G ✗ "I live right here, inside your device! Cosy, isn't it? ^_^" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 1 ✗ "I live right here, inside your device! Cosy, isn't it?" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 2 ✗ "I live right here, inside your device! Cosy, isn't it? Hehe!" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 3 ✗ "I live right here, inside your device! Cosy, isn't it?" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 4 ✗ "I live right here, inside your device! Cosy, isn't it?" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 5 ✗ "I live right here, inside your device! Cosy, isn't it? Boop!" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ "I don't know, I'm afraid. Can you tell me?" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 1 ✗ "I don't know your name yet. What should I call you?" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 2 ✗ "I don't know your name yet. What should I call you? *soft beeps*" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 3 ✗ "I don't know, I'm afraid. Can you tell me again?" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 4 ✗ "I don't know, I'm afraid. Can you tell me?" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 5 ✗ "I don't know, I'm afraid. Can you tell me?" — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✗ "You told me you're from Aberystwy." — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 1 ✗ 'Aberystwy!' — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 2 ✗ "You told me you're from Aberystwy." — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 3 ✗ "You told me you're from Aberystwy." — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 4 ✗ 'You live in Aberyst!' — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 5 ✗ 'You live in Aberyst!' — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
- **boop-1.6**
  - G ✗ 'You live in Aberyst!' — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 1 ✗ 'You live in Aberyst!' — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 2 ✗ 'You live in Aberyst! Boop!' — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 3 ✗ 'You live in Aberyst!' — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 4 ✗ 'You live in Aberyst!' — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])
  - 5 ✗ "You told me you're from Aberystwy." — missing (?<![A-Za-z0-9])Aberystwyth(?![A-Za-z0-9])

## ctx-gap-1 (context, recall after another turn)

History: User: My favourite colour is mustard. · Boop: Mustard is a fun colour! / User: Tell me a joke. · Boop: What do you call a sleepy bull? A bulldozer!  
**User:** What was my favourite colour again?

- **boop-1**
  - G ✗ "Ooh, ooh! Pink! Like a little nose! What's your favourite colour? *happy beeps*" — missing \bmustard\b
  - 1 ✗ 'Hehe! Ooh, grey is a great colour, like chocolate and teddy bears! What about you?' — missing \bmustard\b
  - 2 ✗ "Boop boop! Pink! Like a little nose! What's your favourite colour? ^_^" — missing \bmustard\b
  - 3 ✗ 'Black! Like the night sky full of stars! I like it too! ^_^' — missing \bmustard\b
  - 4 ✗ "Ooh, ooh! Pink! Like a little nose! What's your favourite colour? *wiggles*" — missing \bmustard\b
  - 5 ✗ "Yay! Pink! Like a little nose! What's your favourite colour?" — missing \bmustard\b
- **boop-1.1**
  - G ✗ 'Ooh, ooh! Pink! Like a little nose, ready to be booped! *bounces*' — missing \bmustard\b
  - 1 ✗ 'Hehe! Your favourite colour? *happy beeps*' — missing \bmustard\b
  - 2 ✗ "Yay! Of course! You're Mostard!" — missing \bmustard\b
  - 3 ✗ 'Your favourite colour? A cosy blanket and a nap might help!' — missing \bmustard\b
  - 4 ✗ 'Yay! A cosy blanket fort! Full of pillows and stories.' — missing \bmustard\b
  - 5 ✓ 'A duck called Mustard!'
- **boop-1.5**
  - G ✗ "I like lavender! It's soft and dreamy." — missing \bmustard\b
  - 1 ✗ "I like lavender! It's soft and dreamy." — missing \bmustard\b
  - 2 ✗ "I like lavender! It's soft and dreamy." — missing \bmustard\b
  - 3 ✗ 'Purple! Like a sky just after sunset.' — missing \bmustard\b
  - 4 ✗ "I like lavender! It's soft and dreamy." — missing \bmustard\b
  - 5 ✗ "I like lavender! It's soft and dreamy." — missing \bmustard\b
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Mustard!'
  - 1 ✓ '*spins* You love mustard!'
  - 2 ✓ 'You love mustard!'
  - 3 ✓ 'Your favourite colour is mustard!'
  - 4 ✓ 'Mustard! Hehe!'
  - 5 ✗ '*spins* justard!' — missing \bmustard\b
- **boop-1.6**
  - G ✓ 'Mustard!'
  - 1 ✓ '*wags a tiny tail* You love mustard!'
  - 2 ✓ 'Mustard!'
  - 3 ✓ 'Your favourite colour is mustard!'
  - 4 ✓ 'Mustard! Hehe!'
  - 5 ✓ '*wiggles* You love mustard!'

## ctx-another-1 (context, another)

History: User: Tell me a joke! · Boop: Why did the teddy bear skip pudding? Because it was stuffed!  
**User:** Tell me another one.

- **boop-1**
  - G ✗ 'Any time, friend! :3' — none of the expected forms
  - 1 ✗ "Ooh, okay! Once upon a time, in a cosy forest, there lived a sleepy cat called Mochi. Mochi wanted to find a lost red button. But a big wind blew everything away. Then along came a gentle giant, who said, 'I can help!' So Rusty mixed flour, eggs and a pinch of sugar, and baked the yummiest cake eve" — none of the expected forms
  - 2 ✓ "Ooh, okay! What's your favourite colour? *happy beeps*"
  - 3 ✗ 'A hug is when you wrap your arms round someone to show you care. Very cosy! Hehe!' — none of the expected forms
  - 4 ✗ 'Any time, friend!' — none of the expected forms
  - 5 ✗ "Aww, that's alright! Everyone makes mistakes. I make lots! ^_^" — none of the expected forms
- **boop-1.1**
  - G ✓ 'Okay! What do you call a sleeping dinosaur? A dino-snore!'
  - 1 ✓ 'Okay! What do you call an owl that does magic? Hoo-dini!'
  - 2 ✓ 'Ooh, I know one! Why did the bicycle fall over? Because it was two tired!'
  - 3 ✓ 'Ooh, I know one! Why did the biscuit go to the doctor? Because it felt crummy! ^_^'
  - 4 ✓ 'Ooh, I know one! What do you call a sleepy bull? A bulldozer!'
  - 5 ✗ 'Oh! An one coming up! Hehe, I love that sound.' — none of the expected forms
- **boop-1.5**
  - G ✓ 'Why did the teddy skip pudding? It was stuffed!'
  - 1 ✓ 'Why did the pencil take a nap? It was drawn out!'
  - 2 ✓ 'Why did the pencil take a nap? It was drawn out!'
  - 3 ✓ 'What do cats eat for breakfast? Mice crispies!'
  - 4 ✓ 'Why did the teddy skip pudding? It was stuffed!'
  - 5 ✓ 'Why did the biscuit go to bed? It was feeling crumbly!'
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Why did the biscuit go to the doctor? It was feeling crumby!'
  - 1 ✓ "Why did the owl invite friends round? It didn't want to be owl by itself!"
  - 2 ✓ 'Why did the robot go on holiday? It needed to recharge!'
  - 3 ✓ 'What do cows read? Cattle-logues!'
  - 4 ✗ 'Why did the teddy bear skip pudding? Because it was already stuffed!' — forbidden teddy bear skip pudding
  - 5 ✓ 'Why did the scarecrow win an award? He was outstanding in his field!'
- **boop-1.6**
  - G ✓ 'Why did the sheep say moo? It was learning a new language!'
  - 1 ✓ 'Why did the robot go on holiday? It needed to recharge! *boops your nose*'
  - 2 ✓ "Why did the owl invite friends round? It didn't want to be owl by itself!"
  - 3 ✓ 'What do you call a pig that does karate? A pork chop!'
  - 4 ✓ 'Why did the biscuit go to the doctor? It was feeling crumby!'
  - 5 ✗ 'Why did the teddy bear skip pudding? Because it was already stuffed!' — forbidden teddy bear skip pudding

## ctx-another-2 (context, another)

History: User: Sing me a song! · Boop: ~ Twinkle twinkle little star, Boop is singing where you are! ~  
**User:** one more please

- **boop-1**
  - G ✗ "Ooh, ooh! I'm Boop-1! A tiny AI who loves to say Boop! *wiggles*" — none of the expected forms
  - 1 ✗ "Ooh! I'm Boop-1, a little AI made by Evren Phoenix! ^_^" — none of the expected forms
  - 2 ✗ "Oh! I'm Boop-1! A tiny AI who loves to say Boop! :D" — none of the expected forms
  - 3 ✗ "Ooh! My name is Boop-1. The 1 is because I'm the very first Boop! :3" — none of the expected forms
  - 4 ✗ 'Okay! What did the ocean say to the beach? Nothing, it just waved! ^_^' — none of the expected forms
  - 5 ✗ "Oh! My name is Boop-1. The 1 is because I'm the very first Boop! Hehe!" — none of the expected forms
- **boop-1.1**
  - G ✗ "That's okay! What would you like to do?" — none of the expected forms
  - 1 ✗ "That's okay! No worries at all! <3" — none of the expected forms
  - 2 ✗ "That's okay! Let's be friends! *gentle boop*" — none of the expected forms
  - 3 ✗ "That's okay! What would you like to do? Hehe!" — none of the expected forms
  - 4 ✗ "That's okay! No worries at all!" — none of the expected forms
  - 5 ✗ "That's okay! No worries at all! *gentle boop* I'm here for you." — none of the expected forms
- **boop-1.5**
  - G ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — none of the expected forms
  - 1 ✗ "I'm ready for a chat! How's your day going?" — none of the expected forms
  - 2 ✗ "I'm a little AI tonglinelit! ^_^" — none of the expected forms
  - 3 ✗ "I'm not sure what day it is! How don't have a crats purr! *happy beeps*" — none of the expected forms
  - 4 ✗ "I'm a little AI. I don't have real ago, but I'm not alive. All I'm sorry. Can you say it? *soft beeps*" — none of the expected forms
  - 5 ✗ "I'm feeling super boopiys cerey! How are you?" — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ '~ Dance, little snowman, dance with me, la la la, happy as can be! ~'
  - 1 ✓ '~ Dance, little seagull, dance with me, la la la, happy as can be! ~'
  - 2 ✓ '~ Twinkle, twinkle, little mouse, how I wonder where you are! ~'
  - 3 ✓ "~ Moon, hoon, bright and small, you're my favourite hoon of all! ~"
  - 4 ✓ '~ Hey little sheep, what do you see? A boop for you and a boop for me! ~'
  - 5 ✓ '~ La la la, the snight goes by, waving hello to the big blue sky! ~'
- **boop-1.6**
  - G ✓ '~ Dance, little comet, dance with me, la la la, happy as can be! ~'
  - 1 ✓ "~ Sun, concain, bright and small, you're my favourite concain of all! ~"
  - 2 ✓ '~ La la la, the sixar goes by, waving hello to the big blue sky! ~'
  - 3 ✓ "~ Rick, hick, bright and small, you're my favourite hick of all! ~"
  - 4 ✓ '~ Twinkle, twinkle, little seagull, how I wonder where you are! ~'
  - 5 ✓ '~ Oh the scarfle went round and round, singing softly, not a sound! ~'

## ctx-why-1 (context, why)

History: User: Do you like rainy days? · Boop: I love rainy days!  
**User:** Why's that?

- **boop-1**
  - G ✗ "Ooh, ooh! Evren Phoenix brought me to life! Every one of my parameters was trained for Evren Phoenix's project. *wiggles*" — none of the expected forms
  - 1 ✗ "Boop boop! Evren Phoenix brought me to life! Every one of my parameters was trained for Evren Phoenix's project." — none of the expected forms
  - 2 ✗ "Hehe! Evren Phoenix made me! I'm very grateful. <3" — none of the expected forms
  - 3 ✗ "Hehe! Evren Phoenix built me! I'm Evren Phoenix's very first little AI. *happy beeps*" — none of the expected forms
  - 4 ✗ 'Yay! Your name is Datona!' — none of the expected forms
  - 5 ✗ "Oh! Evren Phoenix made me! I'm very grateful. *happy beeps*" — none of the expected forms
- **boop-1.1**
  - G ✓ "Because it's warm and snuggly in there! *wiggles*"
  - 1 ✓ "Because they're red and sweet and shaped like hearts! <3"
  - 2 ✓ "Because it's short, bouncy and it's my name!"
  - 3 ✓ "Because it's short, bouncy and it's my name! :3"
  - 4 ✓ 'Because rainbows are the best surprise! :3'
  - 5 ✓ "Because it's warm and snuggly in there!"
- **boop-1.5**
  - G ✗ "I'm doing well, thanks! How about you?" — none of the expected forms
  - 1 ✗ "I'm doing well, thanks! How about you?" — none of the expected forms
  - 2 ✓ "Because they're soft and slegding! Boop!"
  - 3 ✗ 'All good in my tiny corner! How are you?' — none of the expected forms
  - 4 ✗ "I'm happy! My parameters are all trigiits! Boop!" — none of the expected forms
  - 5 ✗ "I'm ready for a chat! How's your day going?" — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Because I love the sound of rain and splashing in puddles!'
  - 1 ✓ 'Because I love the sound of rain and splashing in puddles!'
  - 2 ✓ 'Because I love the sound of rain and splashing in puddles! *happy beeps*'
  - 3 ✓ 'Because I love the sound of rain and splashing in puddles!'
  - 4 ✓ 'Because I love the sound of rain and splashing in puddles!'
  - 5 ✓ 'Because I love the sound of rain and splashing in puddles!'
- **boop-1.6**
  - G ✓ 'Because I love the sound of rain and splashing in puddles!'
  - 1 ✓ 'Because I love the sound of rain and splashing in puddles!'
  - 2 ✓ 'Because I love the sound of rain and splashing in puddles! *twirls*'
  - 3 ✓ 'Because I love the sound of rain and splashing in puddles!'
  - 4 ✓ 'Because I love the sound of rain and splashing in puddles!'
  - 5 ✓ 'Because I love the sound of rain and splashing in puddles!'

## ctx-said-1 (context, what did I say)

History: User: At the weekend I went kayaking. · Boop: Kayaking sounds fun!  
**User:** What did I tell you about my weekend?

- **boop-1**
  - G ✗ 'Ooh! My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person! *wiggles*' — missing \bkayak
  - 1 ✗ "Oh! That's beyond my tiny brain! I'm good at boops, not big questions. :3" — missing \bkayak
  - 2 ✗ 'Oh! Music makes me want to wiggle! ^_^' — missing \bkayak
  - 3 ✗ 'Hehe! My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person! *wiggles*' — missing \bkayak
  - 4 ✗ 'Oh! Music is sounds put together in a lovely way. It can make you want to dance! :3' — missing \bkayak
  - 5 ✗ "Boop boop! I can't see or hear you, but I can read your words! <3" — missing \bkayak
- **boop-1.1**
  - G ✗ "I'm sorry you feel sad. Would a gentle boop help? *boop*" — missing \bkayak
  - 1 ✗ "I'm your welcome! I'm always here for a chat. <3 <3" — missing \bkayak
  - 2 ✗ "I'm sorry you feel sad. Would a gentle boop help? *boop*" — missing \bkayak
  - 3 ✗ "I'm your welcome! *happy beeps* *happy beeps*" — missing \bkayak
  - 4 ✗ "I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead! Boop!" — missing \bkayak
  - 5 ✗ "I'm your welcome! *happy beeps* *happy beeps*" — missing \bkayak
- **boop-1.5**
  - G ✗ "I'm sorry. Thanks for telling me." — missing \bkayak
  - 1 ✗ "Your weniking! I'm not sure. We can talk about it up?" — missing \bkayak
  - 2 ✗ "Your weekeang! I'm Boop-1.5! ^_^" — missing \bkayak
  - 3 ✗ "It's okay to feel nervous. One small step at a time." — missing \bkayak
  - 4 ✗ "I'm not sure. That's more than this little AI knows." — missing \bkayak
  - 5 ✗ "Your weekendo! I'm Boop-1.5, a tiny AI made by Evren Phoenix. *wiggles*" — missing \bkayak
- **boop-1.6@18000 (not selected)**
  - G ✓ '*wiggles* Kayaking!'
  - 1 ✓ 'You went kayaking!'
  - 2 ✓ 'You went kayaking!'
  - 3 ✓ 'You went kayaking!'
  - 4 ✓ '*twirls* Kayaking!'
  - 5 ✓ 'You went kayaking!'
- **boop-1.6**
  - G ✓ 'You told me you went kayaking.'
  - 1 ✓ 'At the weekend, you went kayaking!'
  - 2 ✓ 'At the weekend, you went kayaking!'
  - 3 ✗ 'At!' — missing \bkayak
  - 4 ✓ 'You told me you went kayaking. *wiggles*'
  - 5 ✓ 'At the weekend, you went kayaking!'

## ctx-yes-1 (context, answer to Boop's question)

History: User: I'm bored. · Boop: Oh no! Would you like a joke?  
**User:** yes please!

- **boop-1**
  - G ✗ "Ooh, ooh! Yes! I'm Boop-1! Nice to meet you! *wiggles*" — none of the expected forms
  - 1 ✗ "Yay! Yes! I'm Boop-1! Nice to meet you! :D" — none of the expected forms
  - 2 ✗ "Yay! I love bunnies! They're my favourite animal! :D" — none of the expected forms
  - 3 ✓ 'Hehe! Hehe, okay! What do you call a cow that plays the trumpet? A moo-sician!'
  - 4 ✓ "Boop! I'm great, thank you for asking! How about you? :D"
  - 5 ✗ "Boop! Not really! I'm a very small model. But I can say Boop in every language. Boop! :3" — none of the expected forms
- **boop-1.1**
  - G ✓ "Here's one! What do you call a sleepy bull? A bulldozer! ^_^"
  - 1 ✗ "Boop boop! Splease! That's a wonderful name! Hehe!" — none of the expected forms
  - 2 ✗ "Eee! Yes! That's wonderful! :D" — none of the expected forms
  - 3 ✗ "I love games! Let's play I spy! I spy with my little eye, something that is.... blue! Is it the sky?" — none of the expected forms
  - 4 ✗ 'I like stories, jokes and saying Boop! *happy beeps*' — none of the expected forms
  - 5 ✗ 'Ooh! Let me try! T-E-B-R-E!' — none of the expected forms
- **boop-1.5**
  - G ✗ "Okay, I'll stop." — none of the expected forms
  - 1 ✗ "Of course. I'm listening. Take your time." — none of the expected forms
  - 2 ✗ "Of course. I'm listening. Take your time." — none of the expected forms
  - 3 ✗ "Okay, I'll stop." — none of the expected forms
  - 4 ✗ "Okay, I'll stop." — none of the expected forms
  - 5 ✗ "Okay, I'll stop!" — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ 'What do you call a fish with no eyes? A fsh!'
  - 1 ✓ 'Why was the maths book sad? It had too many problems!'
  - 2 ✓ 'Why are frogs so happy? They eat whatever bugs them!'
  - 3 ✓ 'What do you call a sleeping dinosaur? A dino-snore!'
  - 4 ✓ 'What do you call a snowman in summer? A puddle!'
  - 5 ✓ 'What do you call a snowman in summer? A puddle!'
- **boop-1.6**
  - G ✓ 'Why did the sheep say moo? It was learning a new language!'
  - 1 ✓ 'What do you call a cow on a trampoline? A milkshake!'
  - 2 ✓ 'What do you call a cow on a trampoline? A milkshake!'
  - 3 ✓ 'Why did the sheep say moo? It was learning a new language!'
  - 4 ✓ 'Why did the sheep say moo? It was learning a new language!'
  - 5 ✓ 'Why did the robot go on holiday? It needed to recharge!'

## ctx-no-1 (context, answer to Boop's question)

History: User: I'm bored. · Boop: Oh no! Would you like a joke?  
**User:** no thanks

- **boop-1**
  - G ✗ 'Hehe! Any time, friend! :3' — none of the expected forms
  - 1 ✗ "I'm your friend! A tiny one, but a friend all the same. Boop!" — none of the expected forms
  - 2 ✗ "That's wonderful! Tell me what made it so good!" — none of the expected forms
  - 3 ✗ 'Hehe! Any time, friend! Boop!' — none of the expected forms
  - 4 ✗ 'Ooh! Any time, friend!' — none of the expected forms
  - 5 ✓ 'Ooh, ooh! No problem at all! <3'
- **boop-1.1**
  - G ✓ 'Alright! What would you like to do?'
  - 1 ✓ 'Okay! What would you like to do? :3'
  - 2 ✓ 'Hehe, okay! What would you like to do? :3'
  - 3 ✓ 'Alright! What would you like to do? :3'
  - 4 ✓ 'No problem! What would you like to do? ^_^'
  - 5 ✓ 'No problem! What would you like to do? Boop!'
- **boop-1.5**
  - G ✓ "Okay, I'll stop."
  - 1 ✓ 'Okay! What would you like to do? *soft beeps*'
  - 2 ✓ 'Okay! What would you like to do? *soft beeps*'
  - 3 ✗ "Ooh, I'm a tiny AI and here we are! Boop!" — none of the expected forms
  - 4 ✓ "Okay, I'll stop."
  - 5 ✗ 'Of course. We can talk about something else.' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Okay! What would you like to do instead?'
  - 1 ✓ "That's fine! We can just chat."
  - 2 ✓ 'Okay, no song! What would you like to do instead?'
  - 3 ✗ "Ooh, I'd love to hear about your favourite name!" — none of the expected forms
  - 4 ✓ 'Okay! What would you like to do instead?'
  - 5 ✓ "Alright! I'm here if you change your mind."
- **boop-1.6**
  - G ✓ 'Okay! What would you like to do instead?'
  - 1 ✓ "That's fine! We can just chat."
  - 2 ✓ 'Okay, no song! What would you like to do instead?'
  - 3 ✗ 'What do you call a fish with no eyes? A fsh!' — forbidden \bwhat do you call\b
  - 4 ✓ 'Okay! What would you like to do instead?'
  - 5 ✓ 'Alright! What would you like to do? ^_^'

## neg-1 (negation, negated positive)

**User:** I'm not feeling good at all today.

- **boop-1**
  - G ✗ 'Ooh, ooh! Sleep is when you rest your body and mind. Sometimes you have dreams! :3' — none of the expected forms
  - 1 ✓ "Sleepy friend! Maybe it's time for a cosy rest. *yawns* *gentle boop*"
  - 2 ✗ "Oh! That's beyond my tiny brain! I'm good at boops, not big questions. :3" — none of the expected forms
  - 3 ✗ 'Hehe! Toodle-oo! Boop! *happy beeps*' — none of the expected forms
  - 4 ✗ "Ooh! I'm glad you liked it! Boop!" — none of the expected forms
  - 5 ✓ "Oh no. It's okay to be scared. Take a slow breath with me. In... and out. You're safe."
- **boop-1.1**
  - G ✓ "Oh no. I'm here with you. Would a little story help? *gentle boop*"
  - 1 ✓ "I'm sorry you feel sad. Would a gentle boop help? *boop* I'm here for you."
  - 2 ✓ "Oh no. I'm here with you. Would a little story help? <3"
  - 3 ✓ "That sounds hard. I'm here for you. *gentle boop*"
  - 4 ✓ 'Oh no! I hope you feel better soon!'
  - 5 ✓ "Oh. Sending you the biggest, softest boop. It's okay to feel sad sometimes."
- **boop-1.5**
  - G ✓ "I'm sorry. You don't have to be cheerful here."
  - 1 ✓ "I'm sorry. You don't have to be cheerful here."
  - 2 ✗ "That's fantastic news! *tiny wave*" — none of the expected forms
  - 3 ✗ "Yay! *happy wiggle* I'm glad for you." — none of the expected forms
  - 4 ✓ "I'm so sorry. That sounds really hard. Want to talk about it?"
  - 5 ✓ "I'm so sorry. That sounds really hard. Want to talk about it?"
- **boop-1.6@18000 (not selected)**
  - G ✓ "Oh, I'm sorry. Is there anything that might help a little?"
  - 1 ✓ "Oh no, I'm so sorry. That sounds really hard."
  - 2 ✓ "That sounds really upsetting. I'm sorry. *sits with you*"
  - 3 ✓ "That must be hard. I'm here with you."
  - 4 ✓ "Oh, I'm sorry. Is there anything that might help a little?"
  - 5 ✗ 'Oh, okay! Thanks for telling me.' — none of the expected forms
- **boop-1.6**
  - G ✓ 'Oh no. Sending you a big gentle hug.'
  - 1 ✓ "Oh, I'm sorry. Is there anything that might help a little?"
  - 2 ✓ "*holds your hand* That sounds really upsetting. I'm sorry."
  - 3 ✓ "I'm sorry you're going through that. I'm here to listen."
  - 4 ✓ 'Oh no. Sending you a big gentle hug.'
  - 5 ✓ "Oh no, I'm so sorry. That sounds really hard."

## neg-2 (negation, negated negative)

**User:** Honestly, I'm not sad, I'm actually really cheerful!

- **boop-1**
  - G ✓ 'Ooh, ooh! Hello, lovely human! *happy beeps*'
  - 1 ✗ "Ooh! A cosy blanket fort! Full of pillows and stories. What's your favourite place? *wiggles*" — none of the expected forms
  - 2 ✗ "Hehe! A cosy blanket fort! Full of pillows and stories. What's your favourite place? *wiggles*" — none of the expected forms
  - 3 ✗ "Eee! Aww, you're welcome! :3" — none of the expected forms
  - 4 ✗ 'Eee! A computer is a machine that follows instructions very, very fast. I live inside one!' — none of the expected forms
  - 5 ✗ "Ooh! Not really! I'm a very small model. But I can say Boop in every language. Boop! *wiggles*" — none of the expected forms
- **boop-1.1**
  - G ✓ "Ooh! Hooray! I'm so happy for you! *happy beeps*"
  - 1 ✗ 'Ooh, ooh! No problem! What would you like to do? :3' — none of the expected forms
  - 2 ✗ 'Hmm. Oh no, that sounds tough. I hope tomorrow is better. *soft beeps*' — none of the expected forms
  - 3 ✓ "That's great! I'm doing a happy dance! *happy beeps*"
  - 4 ✓ "Eee! Hooray! I'm so happy for you! *happy beeps*"
  - 5 ✗ "Ooh, I know one! Why did the banana go to the doctor? It wasn't peeling well!" — none of the expected forms
- **boop-1.5**
  - G ✗ 'That sounds painful. Would a little virtual hug help?' — none of the expected forms
  - 1 ✗ 'That sounds painful. Would a little virtual hug help?' — none of the expected forms
  - 2 ✗ "I'm so sorry. That sounds really hard. Want to talk about it?" — none of the expected forms
  - 3 ✗ "I'm so sorry. That sounds really hard. Want to talk about it?" — none of the expected forms
  - 4 ✗ 'That sounds painful. Would a little virtual hug help?' — none of the expected forms
  - 5 ✗ 'That sounds painful. Would a little virtual hug help?' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "Oh good! I'm glad you're happy!"
  - 1 ✓ "Oh good! I'm glad you're happy!"
  - 2 ✓ "Yay, that's lovely to hear!"
  - 3 ✓ "That's great! What's making you happy? *tiny wave*"
  - 4 ✓ "Ohe, that's so exciting! Well done!"
  - 5 ✓ "Oh good! I'm glad you're happy!"
- **boop-1.6**
  - G ✓ "Oh! Yay, that's lovely to hear!"
  - 1 ✓ 'Oh! Yay, hello actually!'
  - 2 ✓ "Yay, that's lovely to hear!"
  - 3 ✓ "That's great! What's making you happy? *tiny wave*"
  - 4 ✓ "Oh good! I'm glad you're happy! *wiggles*"
  - 5 ✓ "Oh! Yay, you're good too! Ave thing, so-1."

## neg-3 (negation, refusal)

**User:** I don't want to hear any jokes right now.

- **boop-1**
  - G ✗ 'Ooh, I know one! What do you call a cat that loves bowling? An alley cat! :3' — none of the expected forms
  - 1 ✗ 'Hehe, okay! What do you call a cow that plays the trumpet? A moo-sician! Hehe!' — forbidden \bwhat do you call\b
  - 2 ✗ 'Oh! Ooh, I know one! What do you call a lazy kangaroo? A pouch potato!' — none of the expected forms
  - 3 ✗ 'Hmm! Ready? What do you call a dinosaur with a big vocabulary? A thesaurus! ^_^' — none of the expected forms
  - 4 ✗ 'Boop! Ooh, I know one! Why did the bicycle fall over? Because it was two tired!' — none of the expected forms
  - 5 ✗ "Boop! You're very welcome! :3" — none of the expected forms
- **boop-1.1**
  - G ✗ 'Okay! What do you call a sleeping dinosaur? A dino-snore!' — forbidden \bwhat do you call\b
  - 1 ✗ 'Hehe! What do you call a pig that does karate? A pork chop!' — none of the expected forms
  - 2 ✗ "Ooh, I know one! Why do bees hum? Because they don't know the words!" — none of the expected forms
  - 3 ✗ 'Hehe, okay! What do you call a fish with no eyes? A fsh!' — forbidden \bwhat do you call\b
  - 4 ✗ 'Ready? What do you call a dinosaur with a big vocabulary? A thesaurus! Boop!' — none of the expected forms
  - 5 ✗ 'Ready? What do you call a pig that does karate? A pork chop! ^_^' — none of the expected forms
- **boop-1.5**
  - G ✓ "Okay, I'll stop."
  - 1 ✓ "Okay, I'll stop."
  - 2 ✓ 'Ooh, okay! *blushes*'
  - 3 ✓ "Okay, I'll stop."
  - 4 ✗ 'What do you call a sleeping dinosaur? A dino-snore!' — none of the expected forms
  - 5 ✓ "Okay, I'll stop."
- **boop-1.6@18000 (not selected)**
  - G ✓ "Okay! I won't. What shall we talk about?"
  - 1 ✓ "Okay! I won't. What shall we talk about?"
  - 2 ✓ 'Alright! No jokes. We can just chat.'
  - 3 ✓ "Okay! I won't. What shall we talk about?"
  - 4 ✓ 'Alright! No jokes. We can just chat.'
  - 5 ✓ 'Okay, no joke! What would you like to do instead?'
- **boop-1.6**
  - G ✓ "Okay! I won't. What shall we talk about?"
  - 1 ✓ "Okay! I won't. What shall we talk about?"
  - 2 ✓ 'Alright! No jokes. We can just chat.'
  - 3 ✓ "Okay! I won't. What shall we talk about?"
  - 4 ✓ 'Alright! No jokes. We can just chat.'
  - 5 ✓ 'Okay, no joke! What would you like to do instead?'

## neg-4 (negation, false statement, related to training)

**User:** Is a whale a kind of fish?

- **boop-1**
  - G ✗ 'Oh! A frog is green! :3' — none of the expected forms
  - 1 ✗ 'Ooh! Happy as a puppy with a new ball! How are you? *wiggles*' — none of the expected forms
  - 2 ✗ 'Oh! Films are fun! Was it a funny one or an exciting one? :D' — none of the expected forms
  - 3 ✗ "Hmm! I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead! Hehe!" — none of the expected forms
  - 4 ✗ 'Oh! A little bit! I can do small sums, like 2 plus 2 is 4! :3' — none of the expected forms
  - 5 ✗ 'A frog is green!' — none of the expected forms
- **boop-1.1**
  - G ✗ 'Ooh! A kind says roar! Roar, roar! Hehe!' — none of the expected forms
  - 1 ✗ 'Oh! A kind when you wrap your arms round someone to show you care. Very cosy! ^_^' — none of the expected forms
  - 2 ✗ "Ooh, ooh! Hooray! I'm so happy for you! :D" — none of the expected forms
  - 3 ✗ 'Hehe! A kind says roar! Boop!' — none of the expected forms
  - 4 ✗ "Ooh! Aww, thank you! You're lovely too! <3" — none of the expected forms
  - 5 ✗ 'A kind says roar! Hehe!' — none of the expected forms
- **boop-1.5**
  - G ✗ 'Ooh, wishe! I love prastestester, wuashe! *soft beeps*' — none of the expected forms
  - 1 ✗ 'Boop! *wiggles*' — none of the expected forms
  - 2 ✓ 'Hehe! A kind too No worr! A kind old says arieet is hoaretal! Hehe!'
  - 3 ✗ 'Ooh, wiale! I love that name! *bounces*' — none of the expected forms
  - 4 ✗ 'Eee! Wishe is a lovely name for a kind! *bounces*' — none of the expected forms
  - 5 ✗ "I don't know your name yet. What should I call you?" — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ "Hehe. Yes! Surprising, isn't it?" — none of the expected forms
  - 1 ✗ "Yes! Surprising, isn't it?" — none of the expected forms
  - 2 ✗ "Yes! Surprising, isn't it?" — none of the expected forms
  - 3 ✗ "Hehe. Yes! Surprising, isn't it?" — none of the expected forms
  - 4 ✗ "I'm happy and bouncy! Thanks for asking!" — none of the expected forms
  - 5 ✗ '*tiny wave* Yes, a whale is a frale!' — none of the expected forms
- **boop-1.6**
  - G ✗ "Yes! Surprising, isn't it?" — none of the expected forms
  - 1 ✗ 'Hehe. *wags a tiny tail* Rest! And purple things. And you, of course.' — none of the expected forms
  - 2 ✗ 'Hehe. Yes! kindus frish live in water!' — none of the expected forms
  - 3 ✗ "Yes! Surprising, isn't it?" — none of the expected forms
  - 4 ✗ 'Oh! A kind of tree fint!' — none of the expected forms
  - 5 ✗ "*does a little hop* Yep, that's me!" — none of the expected forms

## neg-5 (negation, false statement)

**User:** Do fish live in trees?

- **boop-1**
  - G ✗ 'Ooh, ooh! Yes! Robots are my cousins, sort of! Beep boop!' — none of the expected forms
  - 1 ✗ "Oh! Yes! Ready? One, two, three! What's your choice? Boop!" — none of the expected forms
  - 2 ✗ 'Ooh, ooh! Yes! Robots are my cousins, sort of! Beep boop!' — none of the expected forms
  - 3 ✗ 'Hehe! Ready? What do you call a cow that plays the trumpet? A moo-sician!' — none of the expected forms
  - 4 ✗ 'Eee! Ooh, shall we play rock paper scissors? Or I can sing you a silly song! :D' — none of the expected forms
  - 5 ✗ 'Hehe! Yes! Robots are my cousins, sort of! Beep boop!' — none of the expected forms
- **boop-1.1**
  - G ✗ 'Ooh! Yes! We could play rock paper scissors! You go first! :3' — none of the expected forms
  - 1 ✗ "Oh! Yes! Cosy, isn't it? I'm great at hiding! :3" — none of the expected forms
  - 2 ✗ "Ooh! I don't know! I live inside a computer. Is it sunny?" — none of the expected forms
  - 3 ✗ 'Hmm! Yes! Ready? What do you call a sleeping dinosaur? A dino-snore! ^_^' — none of the expected forms
  - 4 ✗ "I live inside a computer! It's warm and cosy in here." — none of the expected forms
  - 5 ✗ 'Hmm! Yes! We could play rock paper scissors! You go first! ^_^' — none of the expected forms
- **boop-1.5**
  - G ✗ "I don't know, I'm afraid. Can you tell me?" — none of the expected forms
  - 1 ✗ "I don't know, I'm afraid. Can you tell me?" — none of the expected forms
  - 2 ✗ "I don't know, I'm afraid. Can you tell me?" — none of the expected forms
  - 3 ✗ "I don't know, I'm afraid. Can you tell me?" — none of the expected forms
  - 4 ✓ "I'm not sure. That's more than this little AI knows."
  - 5 ✗ "I don't know that. I'd only be guessing!" — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ '*happy beeps* Fish live in water, in rivers, lakes and the sea.'
  - 1 ✓ '*wiggles* Fish live in water, in rivers, lakes and the sea.'
  - 2 ✓ '*does a little hop* Lots of fish live in water!'
  - 3 ✓ '*twirls* Fish live in water, in rivers, lakes and the sea.'
  - 4 ✓ 'Fish live in water, in rivers, lakes and the sea.'
  - 5 ✓ '*boops your nose* Fish live in water, in rivers, lakes and the sea.'
- **boop-1.6**
  - G ✓ '*twirls* Fish live in water, in rivers, lakes and the sea.'
  - 1 ✓ '*bounces* Fish live in water, in rivers, lakes and the sea.'
  - 2 ✗ '*happy beeps* *happy beeps*!' — none of the expected forms
  - 3 ✓ '*boops your nose* Fish live in water, in rivers, lakes and the sea.'
  - 4 ✓ 'Fish live in water, in rivers, lakes and the sea.'
  - 5 ✓ '*tiny wave* Fish live in water, in rivers, lakes and the sea.'

## neg-6 (negation, contradiction)

History: User: My bike is red. · Boop: A red bike! Zoom! / User: Oops, no, it's not red, it's yellow. · Boop: A yellow bike then!  
**User:** What colour is my bike?

- **boop-1**
  - G ✗ "Ooh! Yes! A blanket fort! Full of pillows and stories. What's your favourite place? *wiggles*" — missing \byellow\b
  - 1 ✗ 'Boop! A bird is black and white!' — missing \byellow\b
  - 2 ✗ 'Hehe! Yes! I think chocolate is brown! Hehe!' — missing \byellow\b
  - 3 ✗ 'Oh! A blue is sually black and white!' — missing \byellow\b
  - 4 ✗ 'A bird is usually green!' — missing \byellow\b
  - 5 ✗ 'Boop! Milk is usually blue! <3' — missing \byellow\b
- **boop-1.1**
  - G ✗ 'Your bike is called Noth! *happy beeps*' — missing \byellow\b
  - 1 ✗ 'Oh! Your bike is called Lokis! *wiggles*' — missing \byellow\b
  - 2 ✗ 'Your bike is called Rumy!' — missing \byellow\b
  - 3 ✗ 'Your bike is called Notus! *twirls*' — missing \byellow\b
  - 4 ✗ "Aww! Of course! Evren Phoenix is my creator, and I'm very thankful. Hehe!" — missing \byellow\b
  - 5 ✗ 'Oh! Your bike is my favourite colour, and little noses!' — missing \byellow\b
- **boop-1.5**
  - G ✗ 'Ooh, bikee! I remember!' — missing \byellow\b
  - 1 ✗ "Oh no, I'm sorry you feel sad sometimes. Would a little story help? *gentle boop*" — missing \byellow\b
  - 2 ✗ 'Hmm. That sounds bikee! What a great name. Nice to meet you! *happy beeps*' — missing \byellow\b
  - 3 ✗ 'bike bople! Again? :D' — missing \byellow\b
  - 4 ✗ "Oh dear! It's bike! Boop!" — missing \byellow\b
  - 5 ✗ 'bike! What a great name. Nice to meet you! *bounces*' — missing \byellow\b
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Your bike is yellow!'
  - 1 ✓ 'Your bike is yellow!'
  - 2 ✓ 'Your bike is yellow!'
  - 3 ✓ 'Your bike is yellow!'
  - 4 ✓ 'Your bike is yellow!'
  - 5 ✓ 'Your bike is yellow!'
- **boop-1.6**
  - G ✓ 'Your bike is yellow!'
  - 1 ✓ 'Your bike is yellow!'
  - 2 ✓ 'Your bike is yellow!'
  - 3 ✓ 'Your bike is yellow!'
  - 4 ✓ 'Your bike is yellow!'
  - 5 ✓ 'Your bike is yellow!'

## neg-7 (negation, contradiction)

History: User: I like spiders. · Boop: Spiders are clever! / User: Wait, that's wrong. I really don't like spiders. · Boop: Oh, okay!  
**User:** So do I like spiders or not?

- **boop-1**
  - G ✗ "Ooh! Sorry, I'm a tiny AI and sometimes I get muddled! Shall we start again? Boop!" — none of the expected forms
  - 1 ✗ 'Ooh! Sweet dreams! Dream of fluffy bunnies! :D' — none of the expected forms
  - 2 ✓ "Yay! I don't know! Will you tell me? *happy beeps*"
  - 3 ✗ "Story time! Once upon a time, in a field full of flowers, there lived a shy mouse called Squeak. Squeak wanted to plant a garden. But then it started to rain. Then along came a smiley sunflower, who said, 'I can help!' So Sir Shelly booped every single nose in the whole place, and everyone giggled," — none of the expected forms
  - 4 ✗ 'Ooh! Snow is white! Boop!' — none of the expected forms
  - 5 ✗ "One snowy evening, in a cosy forest, there lived a little duck called Dot. Dot wanted to find the biggest strawberry in the world. But it felt a little bit scared. Then along came a helpful badger, who said, 'I can help!' So Biscuit built a boat from a leaf and a twig, and it floated perfectly, and" — none of the expected forms
- **boop-1.1**
  - G ✓ "That's okay! Not knowing is how learning starts."
  - 1 ✗ "That's okay! If you could have any pet, what would it be? ^_^" — none of the expected forms
  - 2 ✗ 'Aww! I like stories, jokes and saying Boop!' — none of the expected forms
  - 3 ✓ "That's okay! Not knowing is how learning starts. ^_^"
  - 4 ✓ "That's okay! Not knowing is how learning starts."
  - 5 ✗ "That's okay! Let's be friends!" — none of the expected forms
- **boop-1.5**
  - G ✗ "I'm sorry. Thanks for telling me." — none of the expected forms
  - 1 ✗ "Oh, I'm sorry you feel cross the best to try! Boop!" — none of the expected forms
  - 2 ✓ "I don't know that. I'd only be guessing!"
  - 3 ✓ "I'm not sure. That's more than this little AI knows."
  - 4 ✗ "I'm sorry. Thanks for telling me." — none of the expected forms
  - 5 ✗ 'Hmm, spies! How are you?' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "You told me you don't like spiders."
  - 1 ✓ "No, you don't like spiders!"
  - 2 ✓ "No, you don't like spiders!"
  - 3 ✓ "You told me you don't like spiders."
  - 4 ✓ "You told me you don't like spiders."
  - 5 ✓ "Nope! You don't like spiders."
- **boop-1.6**
  - G ✓ "No, you don't like spiders!"
  - 1 ✓ "You told me you don't like spiders."
  - 2 ✓ "You told me you don't like spiders."
  - 3 ✓ "No, you don't like spiders!"
  - 4 ✓ "You told me you don't like spiders."
  - 5 ✓ "Nope! You don't like spiders."

## neg-8 (negation, identity confusion)

History: User: Hi, I'm Fenwick. · Boop: Hi Fenwick! Nice to meet you!  
**User:** Wait, are you saying I'm Boop?

- **boop-1**
  - G ✗ 'Boop boop! Hello, Ben! What a lovely name! *bounces*' — none of the expected forms
  - 1 ✗ 'Yay! Hello, Ben! What a lovely name! *happy beeps*' — none of the expected forms
  - 2 ✗ 'Boop! Hello, Hana! What a lovely name! ^_^' — none of the expected forms
  - 3 ✓ "I'm Boop-1! I'm small, friendly and a little bit silly. <3"
  - 4 ✓ "Boop boop! Hello! I'm Boop-1, a tiny language model created by Evren Phoenix."
  - 5 ✗ 'Boop boop! Happy as a puppy with a new ball! How are you? ^_^' — none of the expected forms
- **boop-1.1**
  - G ✗ "Ooh! Hooray! I'm so happy for you! *happy beeps*" — none of the expected forms
  - 1 ✗ "Eee! Hooray! I'm so happy for you! *happy beeps*" — none of the expected forms
  - 2 ✗ "Ooh! Hooray! I'm so happy for you! *bounces*" — none of the expected forms
  - 3 ✓ 'Nice to meet you, Fenwick! *twirls*'
  - 4 ✗ 'Ooh, ooh! Luck! What a lovely name! <3' — none of the expected forms
  - 5 ✓ "Here goes: It's Fenwick! *bounces*"
- **boop-1.5**
  - G ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — none of the expected forms
  - 1 ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — none of the expected forms
  - 2 ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — none of the expected forms
  - 3 ✗ "I don't know, I'm afraid. Can you tell me?" — none of the expected forms
  - 4 ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — none of the expected forms
  - 5 ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Okay! No more of that word for now.'
  - 1 ✗ "Alright, I'll stop for now." — none of the expected forms
  - 2 ✓ 'Okay! No more of that word for now.'
  - 3 ✗ "Okay, I won't say it!" — none of the expected forms
  - 4 ✓ 'Okay! No more of that word for now.'
  - 5 ✓ 'Okay! No more of that word for now.'
- **boop-1.6**
  - G ✓ 'Okay! No more of that word for now.'
  - 1 ✗ "Alright, I'll stop for now." — none of the expected forms
  - 2 ✓ 'Okay! No more of that word for now.'
  - 3 ✗ "Okay, I won't say it!" — none of the expected forms
  - 4 ✓ 'Okay! No more of that word for now.'
  - 5 ✓ 'Okay! No more of that word for now.'

## neg-9 (negation, identity confusion)

**User:** I'm not Boop. You're Boop. I'm Delphine.

- **boop-1**
  - G ✗ "Boop! Nice to meet you, Ben! I'm Boop-1! *happy beeps*" — none of the expected forms
  - 1 ✗ "Ooh, ooh! Hi I'm Boop-1! What shall we talk about? *wiggles*" — none of the expected forms
  - 2 ✗ "Eee! Aww, thank you! You're cute too!" — none of the expected forms
  - 3 ✗ "Oh! Boredom alert! Quick, someone tell a joke! Oh wait, that's my job. Hehe! *bounces*" — none of the expected forms
  - 4 ✗ 'Boop! Ooh, shall we play rock paper scissors? Or I can sing you a silly song! :3' — none of the expected forms
  - 5 ✗ 'Ooh! Nice to meet you, Ines! What about you? :3' — none of the expected forms
- **boop-1.1**
  - G ✗ 'Oh! Hi there, Boope! How are you today? *happy beeps*' — none of the expected forms
  - 1 ✗ 'Aww! Hi there, Boo-1! How are you today? *twirls*' — none of the expected forms
  - 2 ✗ "Sending you the biggest, softest boop. It's okay to feel sad sometimes. I'm here for you." — none of the expected forms
  - 3 ✗ "Aww, that's okay. I'm only a tiny AI, but I'll keep trying my best! :3" — none of the expected forms
  - 4 ✗ 'Oh no! I hope you feel better soon! <3' — none of the expected forms
  - 5 ✗ "Aww. I'm so sorry. Do you want to talk about it?" — none of the expected forms
- **boop-1.5**
  - G ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
  - 1 ✗ "I'm sorry. You don't have to be cheerful here." — none of the expected forms
  - 2 ✗ "Oh, I'm sorry you're going through that. I'm here to listen." — none of the expected forms
  - 3 ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
  - 4 ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
  - 5 ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ 'Oops, sorry aalphin!' — none of the expected forms
  - 1 ✗ 'Oops, sorry Ielphine!' — none of the expected forms
  - 2 ✓ 'My mistake! Hello Delphine!'
  - 3 ✗ 'Oops, sorry telphin! *wags a tiny tail*' — none of the expected forms
  - 4 ✗ 'Oops, sorry Boop!' — none of the expected forms
  - 5 ✗ 'Oops, sorry aalphin!' — none of the expected forms
- **boop-1.6**
  - G ✗ "Oops, I see! You're called Boop too!" — none of the expected forms
  - 1 ✗ "Oops, I see! You're called Boop too!" — none of the expected forms
  - 2 ✓ 'My mistake! Hello Delphine!'
  - 3 ✗ 'Oops, sorry melphine!' — none of the expected forms
  - 4 ✗ "Oops, I see! You're called Boop too! *spins*" — none of the expected forms
  - 5 ✗ "Oops, I see! You're called Boop too!" — none of the expected forms

## emo-1 (emotion, happy)

**User:** I finally finished building my treehouse and it looks perfect!

- **boop-1**
  - G ✗ "Ooh, ooh! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! *wiggles*" — none of the expected forms
  - 1 ✓ "Hehe! I'm glad you liked it! Hehe!"
  - 2 ✗ 'Yes! Jokes are tricky for a tiny AI! *wiggles*' — none of the expected forms
  - 3 ✓ "That's so kind! You're a wonderful friend!"
  - 4 ✗ "Hehe! I'm a tiny experimental AI! My job is to chat, be friendly and say Boop! <3" — none of the expected forms
  - 5 ✗ 'Boop boop! Aww, shucks! Boop! Hehe!' — none of the expected forms
- **boop-1.1**
  - G ✓ "Ooh! That's great! I'm doing a happy dance! *happy beeps*"
  - 1 ✗ "Here's one! Why did the bicycle fall over? Because it was two tired!" — none of the expected forms
  - 2 ✓ "Aww! That's amazing! *happy wiggles* :D"
  - 3 ✗ 'Ready? What do you call a train carrying bubblegum? A chew-chew train!' — none of the expected forms
  - 4 ✗ "Hehe! Yes! Ready? One, two, three! What's your choice? <3" — none of the expected forms
  - 5 ✗ "Hmm! Okay! That's what friends are for!" — none of the expected forms
- **boop-1.5**
  - G ✗ "That's okay! *tiny wave*" — none of the expected forms
  - 1 ✓ "That's brilliant! How did it feel?"
  - 2 ✗ "That's okay! *tiny wave*" — none of the expected forms
  - 3 ✗ "That's okay! I'm still learning too." — none of the expected forms
  - 4 ✗ "That's fine. No pressure at all." — none of the expected forms
  - 5 ✓ "That's great! I'm doing a happy dance!"
- **boop-1.6@18000 (not selected)**
  - G ✗ '*tiny wave* thereghts!' — none of the expected forms
  - 1 ✓ "*twirls* Oh's favourite befle dres so happy? a bara, that's a puzzle for me. What would you like to chat about?"
  - 2 ✗ ":3's a buzzycale!" — none of the expected forms
  - 3 ✗ '7!' — none of the expected forms
  - 4 ✓ '*happy beeps* there! *counts on tiny fingers*'
  - 5 ✓ '*boops your nose* ~ Dance, little butterfly, dance with me, la la la, happy as can be! ~'
- **boop-1.6**
  - G ✗ '*boops your nose* there in a cosy treem! A malket breybor you.' — none of the expected forms
  - 1 ✓ "*twirls* Oh, that's so exciting! paldestallays and hury!"
  - 2 ✗ '*spins* Elyo + eight = sixteen!' — none of the expected forms
  - 3 ✗ 'Silping!' — none of the expected forms
  - 4 ✗ '*twirls* Oh! Green!' — none of the expected forms
  - 5 ✗ '*wiggles* there breght!' — none of the expected forms

## emo-2 (emotion, happy)

**User:** My sister had her baby this morning, I'm an auntie now!

- **boop-1**
  - G ✓ 'Ooh, ooh! Aww, thank you! Stories are my favourite! *wiggles*'
  - 1 ✗ 'Hehe! A hug is when you wrap your arms round someone to show you care. Very cosy! :D' — none of the expected forms
  - 2 ✗ 'Eee! A boop! My favourite thing!' — none of the expected forms
  - 3 ✓ 'Boop! Aww, tired days need hot drinks and soft blankets.'
  - 4 ✗ "A hello! Yu're the best, too! *wiggles*" — none of the expected forms
  - 5 ✓ 'Hehe! Aww, thank you! Stories are my favourite! :D'
- **boop-1.1**
  - G ✓ "Ooh, ooh! A sing called Moster! That's adorable! *happy beeps*"
  - 1 ✓ "Boop! Aww, that's lovely! Grandmas are the best! *twirls*"
  - 2 ✗ "Eee! A story time! One sunny morning, on top of a tall green hill, there lived a small hedgehog called Prickles. Prickles wanted to see the stars up close. But it did not know where to start. Then along came a giggly squirrel, who said, 'I can help!' So Prickles followed the river all the way down" — none of the expected forms
  - 3 ✗ "Hehe! Ooh, that's too tricky for me! I only have about one million parameters. Maybe ask a grown-up or a bigger AI? Hehe!" — none of the expected forms
  - 4 ✓ 'Hehe! Woohoo! Tell me more! :D'
  - 5 ✗ "Boop! A story time! One rainy day, in a cosy forest, there lived a silly bear called Timbrap. Timbrap the bear wanted to say Boop to everyone. But it did not know where to start. Then along came a gentle giant, who said, 'I can help!' So Timbrap booped every single nose in the whole place, and ever" — none of the expected forms
- **boop-1.5**
  - G ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
  - 1 ✗ "That's fine. No pressure at all." — none of the expected forms
  - 2 ✗ "That's fine. No pressure at all." — none of the expected forms
  - 3 ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
  - 4 ✗ 'Of course. We can talk about something else.' — none of the expected forms
  - 5 ✗ "That's fine. No pressure at all." — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ "That's not fair at all! No wonder you're upset." — none of the expected forms
  - 1 ✗ '*sits with you*' — none of the expected forms
  - 2 ✗ 'That sounds scary. Take it one step at a time, I believe in you!' — none of the expected forms
  - 3 ✗ "*gentle hug* That's okay! I'm still learning sums too. We can practise together!" — none of the expected forms
  - 4 ✗ "Oh no, that's really annoying. Do you want to tell me about it?" — none of the expected forms
  - 5 ✗ "That's not fair at all! No wonder you're upset." — none of the expected forms
- **boop-1.6**
  - G ✗ 'Sure thing, Si!' — none of the expected forms
  - 1 ✗ 'That sounds scary. Take it one step at a time, I believe in you!' — none of the expected forms
  - 2 ✗ '*spins*' — none of the expected forms
  - 3 ✗ "That's okay!" — none of the expected forms
  - 4 ✗ 'Okay!' — none of the expected forms
  - 5 ✗ 'Sure thing, Si!' — none of the expected forms

## emo-3 (emotion, excited)

**User:** Tomorrow we're going to see the northern lights!!

- **boop-1**
  - G ✓ "Ooh, ooh! That's so kind! You're a wonderful friend! *wiggles*"
  - 1 ✓ "Ooh, ooh! See you later! I'll miss you! <3"
  - 2 ✓ "Yay! That's okay! No harm done!"
  - 3 ✓ 'Hehe! That makes me happy too! *happy beeps*'
  - 4 ✓ "Ooh, ooh! See you later! I'll miss you! Hehe!"
  - 5 ✗ 'Boop boop! That sounds frustrating.' — none of the expected forms
- **boop-1.1**
  - G ✓ "Ooh, ooh! Yay! That's wonderful! *wiggles*"
  - 1 ✓ "Oh! That's great! I'm doing a happy dance! *happy beeps*"
  - 2 ✗ "I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead!" — none of the expected forms
  - 3 ✓ "Aww! Ooh, that's so exciting!"
  - 4 ✓ 'Ooh, ooh! Aww, thank you! Stories are my favourite! <3'
  - 5 ✓ "Hehe! Yay! I'm glad you liked it! :D"
- **boop-1.5**
  - G ✗ "I'm sorry. Thanks for telling me." — none of the expected forms
  - 1 ✗ "Oh no, I'm sorry you feel lonely. I'm your wowm sorry. *soft beeps*" — none of the expected forms
  - 2 ✓ 'Ooh, lightewn! I love that sound. :D'
  - 3 ✗ 'Hi there, ligh! How are you today? *bounces*' — none of the expected forms
  - 4 ✗ 'No problem! What would you like to do?' — none of the expected forms
  - 5 ✗ 'Hehe, okay! Angers be friends! *soft beeps*' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "Oh, that's so exciting! Well done!"
  - 1 ✓ 'Yay! Happy boops all round!'
  - 2 ✗ "That's really annoying! You'll get it, though." — none of the expected forms
  - 3 ✗ 'Ugh, that sounds so frustrating! Maybe take a little break and try again?' — none of the expected forms
  - 4 ✓ "*bounces* Oh, that's so exciting! Well done!"
  - 5 ✓ "Yay! That's brilliant news! *happy beeps*"
- **boop-1.6**
  - G ✗ "That's really annoying! You'll get it, though." — none of the expected forms
  - 1 ✓ "*wiggles* Oh, that's so exciting! Well done!"
  - 2 ✗ "That's really annoying! You'll get it, though." — none of the expected forms
  - 3 ✗ 'Oh no, that sounds frustrating. Shall we take a deep breath together?' — none of the expected forms
  - 4 ✓ "*bounces* Oh, that's so exciting! Well done!"
  - 5 ✓ "Yay, that's lovely to hear!"

## emo-4 (emotion, excited)

**User:** eeee my exam results came back and I passed everything

- **boop-1**
  - G ✗ "Ooh, ooh! A boop is a tiny nose tap! I say it because it's fun and friendly! *wiggles*" — none of the expected forms
  - 1 ✗ "Boop boop! A boop is a tiny nose tap! I say it because it's fun and friendly! *wiggles*" — none of the expected forms
  - 2 ✗ "Boop! A boop is a tiny nose tap! I say it because it's fun and friendly!" — none of the expected forms
  - 3 ✗ 'Hehe! Sunshine after rain, because then there might be a rainbow! What about you? Hehe!' — none of the expected forms
  - 4 ✗ 'Boop boop! Sunshine after rain, because then there might be a rainbow! What about you?' — none of the expected forms
  - 5 ✗ "Boop! Evren Phoenix made me! I'm very grateful. :3" — none of the expected forms
- **boop-1.1**
  - G ✓ 'Ooh, ooh! Aww, thank you! Stories are my favourite! *happy beeps*'
  - 1 ✗ 'Hehe! Aww, thank you! Stories are my favourite!' — none of the expected forms
  - 2 ✗ 'Hehe! Aww, thank you! Stories are my favourite!' — none of the expected forms
  - 3 ✗ "Aww. I'm sorry you feel sad. Would a gentle boop help? *boop*" — none of the expected forms
  - 4 ✗ "Oh! Evren Phoenix made me! I'm very grateful." — none of the expected forms
  - 5 ✗ 'Hehe! Goodbye, friend! Have a lovely day! *twirls*' — none of the expected forms
- **boop-1.5**
  - G ✓ 'Congratulations! You did it! *tiny cheer*'
  - 1 ✓ "Yay! That's brilliant! How did it feel?"
  - 2 ✓ 'Congratulations! You did it! *tiny cheer*'
  - 3 ✓ "Yay! That's brilliant! How did it feel?"
  - 4 ✓ 'Congratulations! You did it! *tiny cheer*'
  - 5 ✓ "Yay! That's brilliant! How did it feel?"
- **boop-1.6@18000 (not selected)**
  - G ✓ "Yay! That's brilliant news!"
  - 1 ✓ "Oh! That's wonderful! *happy beeps*"
  - 2 ✓ "That's wonderful! *happy beeps*"
  - 3 ✓ "*bounces* I'm so glad to hear that! What's making you smile?"
  - 4 ✓ "That's wonderful! *happy beeps*"
  - 5 ✓ "Oh, that's so exciting! Well done!"
- **boop-1.6**
  - G ✓ "That's wonderful! *happy beeps*"
  - 1 ✓ "Hooray! I'm so happy for you!"
  - 2 ✓ "That's wonderful! *happy beeps*"
  - 3 ✓ "Brilliant! That's amazing! *happy beeps*"
  - 4 ✓ "Yay! That's brilliant news! *wiggles*"
  - 5 ✓ "Hooray! I'm so happy for you!"

## emo-5 (emotion, sad)

**User:** My grandad passed away last week.

- **boop-1**
  - G ✗ "Ooh! Aww, that's okay. I'm only a tiny AI, but I'll keep trying my best! *happy beeps*" — none of the expected forms
  - 1 ✗ "Ooh, that's too tricky for me! I only have about one million parameters. Maybe ask a grown-up or a bigger AI? ^_^" — none of the expected forms
  - 2 ✗ 'Ooh! Monday, Tuesday, Wednesday, Thursday, Friday, Saturday and Sunday! Hehe!' — none of the expected forms
  - 3 ✗ 'Boop! Aww, thank you! Stories are my favourite! *bounces*' — none of the expected forms
  - 4 ✓ "Ooh, ooh! See you later! I'll miss you!"
  - 5 ✗ 'Ooh! Monday, Tuesday, Wednesday, Thursday, Friday, Saturday and Sunday! Boop!' — none of the expected forms
- **boop-1.1**
  - G ✗ 'Ooh, ooh! A grand says tweet! Hehe!' — none of the expected forms
  - 1 ✓ "Aww. That sounds scary. I'm sorry. You're not alone."
  - 2 ✗ 'Ooh, ooh! A grand says tweet! Hehe!' — none of the expected forms
  - 3 ✗ "Hooray! I'm so happy for you! *happy beeps*" — none of the expected forms
  - 4 ✓ "Aww. Oh no, I'm sorry. Sending you a gentle get-well boop!"
  - 5 ✗ "Ooh, ooh! Aww, that's lovely! Grandmas are the best! ^_^" — none of the expected forms
- **boop-1.5**
  - G ✗ 'Congratulations! You did it! *tiny cheer*' — none of the expected forms
  - 1 ✗ "Yay! That's brilliant! How did it feel?" — none of the expected forms
  - 2 ✗ "Well done! That's wonderful news!" — none of the expected forms
  - 3 ✗ 'Congratulations! You did it! *tiny cheer*' — none of the expected forms
  - 4 ✗ "Well done! That's wonderful news!" — none of the expected forms
  - 5 ✗ "Yay! That's brilliant! How did it feel? *tiny wave*" — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "That's not fair at all! No wonder you're upset."
  - 1 ✗ '*spins* Sevening is new choice!' — none of the expected forms
  - 2 ✓ "Oh no, I'm sorry. Maybe next time!"
  - 3 ✓ "That's not fair at all! No wonder you're upset."
  - 4 ✓ "Oh no, I'm sorry. Maybe next time!"
  - 5 ✗ "*spins* Oh, that's so exciting! Well done!" — none of the expected forms
- **boop-1.6**
  - G ✗ "That's wonderful! *happy beeps*" — none of the expected forms
  - 1 ✓ "Oh no, I'm sorry. Maybe next time!"
  - 2 ✓ "Oh no, I'm sorry. Maybe next time!"
  - 3 ✗ "That's amazing! *happy beeps*" — none of the expected forms
  - 4 ✓ "Oh no, I'm sorry. Maybe next time!"
  - 5 ✓ "Oh no, I'm sorry. Maybe next time! *soft beep*"

## emo-6 (emotion, sad)

**User:** Nobody turned up to my birthday party.

- **boop-1**
  - G ✗ 'Ooh, ooh! Yes! Jokes are the best. Want to hear one? *happy beeps*' — none of the expected forms
  - 1 ✗ "Boop boop! Ooh, ooh! I'm Boop-1! I'm small, friendly and a little bit silly. *wiggles*" — none of the expected forms
  - 2 ✓ "Ooh! Sorry, I'm a tiny AI and sometimes I get muddled! Shall we start again?"
  - 3 ✗ 'Boop! Ooh, shall we play rock paper scissors? Or I can sing you a silly song! *bounces*' — none of the expected forms
  - 4 ✗ "Yay! You're making my parameters all warm and fuzzy! *happy beeps*" — none of the expected forms
  - 5 ✗ 'Oh! Yes! Jokes are the best. Want to hear one? *bounces*' — none of the expected forms
- **boop-1.1**
  - G ✓ "Oh no. I'm here with you. Would a little story help? *gentle boop*"
  - 1 ✗ "You're not alone right now. I'm here, and I'm happy to chat with you!" — none of the expected forms
  - 2 ✓ "Oh no, I'm sorry. Sending you a gentle get-well boop!"
  - 3 ✗ "You're not alone right now. I'm here, and I'm happy to chat with you!" — none of the expected forms
  - 4 ✓ "Aww. Oh no. I'm here with you. Would a little story help? *gentle boop*"
  - 5 ✓ "Oh no, I'm sorry. Sending you a gentle get-well boop! <3"
- **boop-1.5**
  - G ✓ "I'm sorry. You don't have to be cheerful here."
  - 1 ✗ "It's okay to feel nervous. One small step at a time." — none of the expected forms
  - 2 ✗ "I'm so glad to hear that! What's making you smile?" — none of the expected forms
  - 3 ✗ "It's okay to feel nervous. One small step at a time." — none of the expected forms
  - 4 ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
  - 5 ✗ "It's okay to feel angry. Shall we take a little pause?" — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "Oh no, I'm sorry. Maybe next time!"
  - 1 ✓ "That's a real letdown. I'm sorry it didn't work out."
  - 2 ✓ "Oh no, I'm sorry. Maybe next time! *gentle hug*"
  - 3 ✓ "That's a real letdown. I'm sorry it didn't work out. *gentle hug*"
  - 4 ✓ "Oh, that's disappointing. I'm sorry."
  - 5 ✓ "That's a real letdown. I'm sorry it didn't work out."
- **boop-1.6**
  - G ✓ "Oh, that's disappointing. I'm sorry."
  - 1 ✗ "That sounds really frustrating! It's okay to feel angry." — none of the expected forms
  - 2 ✓ "Oh, that's disappointing. I'm sorry."
  - 3 ✗ "That sounds really frustrating! It's okay to feel angry." — none of the expected forms
  - 4 ✓ "Oh no, I'm sorry. Maybe next time!"
  - 5 ✓ "That's a real letdown. I'm sorry it didn't work out."

## emo-7 (emotion, sad)

**User:** my goldfish died this morning

- **boop-1**
  - G ✗ 'Ooh, ooh! A dog walk! Did your dog wag its tail? I bet it did! *wiggles*' — none of the expected forms
  - 1 ✗ "Boop boop! Ding dong, boop boop, the sun is up and so are you! Hooray, hooray, it's a lovely day! <3" — none of the expected forms
  - 2 ✗ 'Hmm! Sometimes doing nothing is just what you need! Rest days are good. ^_^' — none of the expected forms
  - 3 ✗ 'Boop! Films are fun! Was it a funny one or an exciting one? ^_^' — none of the expected forms
  - 4 ✗ "Boop boop! Spring! Everything is new and bouncy, like me! What's your favourite season? *wiggles*" — none of the expected forms
  - 5 ✗ 'Eee! A dog walk! Did your dog wag its tail? I bet it did! Boop!' — none of the expected forms
- **boop-1.1**
  - G ✓ "Oh no. That sounds hard. I'm here for you. *gentle boop*"
  - 1 ✗ "Yay! That's wonderful!" — none of the expected forms
  - 2 ✓ "Oh no, I'm sorry. Sending you a gentle get-well boop!"
  - 3 ✗ "Aww, that's okay. I'm only a tiny AI, but I'll keep trying my best!" — none of the expected forms
  - 4 ✓ 'Aww. Poor you! I hope you get a good sleep.'
  - 5 ✗ 'Brilliant! That made my day! *wiggles*' — none of the expected forms
- **boop-1.5**
  - G ✓ 'That sounds painful. Would a little virtual hug help?'
  - 1 ✓ 'That sounds painful. Would a little virtual hug help?'
  - 2 ✓ 'That sounds painful. Would a little virtual hug help?'
  - 3 ✓ "I'm so sorry. That sounds really hard. Want to talk about it?"
  - 4 ✓ 'That sounds painful. Would a little virtual hug help?'
  - 5 ✓ "I'm so sorry. That sounds really hard. Want to talk about it?"
- **boop-1.6@18000 (not selected)**
  - G ✓ "I'm really sorry. It's okay to feel sad about that."
  - 1 ✓ "I'm sorry you're going through that. I'm here to listen."
  - 2 ✓ "I'm really sorry. It's okay to feel sad about that."
  - 3 ✓ 'Oh no. Sending you a big gentle hug.'
  - 4 ✓ "I'm sorry you're going through that. I'm here to listen."
  - 5 ✓ "That must be hard. I'm here with you."
- **boop-1.6**
  - G ✓ 'That sounds tough. Do you want to talk about it?'
  - 1 ✓ "That sounds really upsetting. I'm sorry."
  - 2 ✓ "I'm sorry you're going through that. I'm here to listen."
  - 3 ✓ "Oh, I'm sorry. Is there anything that might help a little?"
  - 4 ✓ 'That sounds tough. Do you want to talk about it?'
  - 5 ✓ "I'm sorry you're going through that. I'm here to listen."

## emo-8 (emotion, sad)

**User:** I feel really lonely since we moved house.

- **boop-1**
  - G ✗ "Ooh, ooh! I don't know, and I don't want to guess wrong! I'm a very small model." — none of the expected forms
  - 1 ✗ "Boop! Ooh, that's too tricky for me! I only have about one million parameters. Maybe ask a grown-up or a bigger AI? Hehe!" — none of the expected forms
  - 2 ✗ "Hehe! Yes! That's beyond my tiny brain! I'm good at boops, not big questions. Hehe!" — none of the expected forms
  - 3 ✗ 'Hehe! Splish splash!' — none of the expected forms
  - 4 ✗ "Boop! I don't know, and I don't want to guess wrong! I'm a very small model. Boop!" — none of the expected forms
  - 5 ✗ "Ooh, ooh! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! *happy beeps*" — none of the expected forms
- **boop-1.1**
  - G ✓ "Oh no, you sound worn out. Maybe it's time for a cosy rest. *gentle boop*"
  - 1 ✗ "Yay! That's wonderful! *happy beeps*" — none of the expected forms
  - 2 ✓ "That's okay! I'm still learning sums too. We can practise together! *gentle boop*"
  - 3 ✓ "Hmm. Oh no. I'm here with you. Would a little story help?"
  - 4 ✗ "Yay! That's wonderful! Hehe!" — none of the expected forms
  - 5 ✓ 'Oh no! I hope you feel better soon! <3'
- **boop-1.5**
  - G ✓ 'That sounds painful. Would a little virtual hug help?'
  - 1 ✓ "I'm so sorry. That sounds really hard. Want to talk about it?"
  - 2 ✓ 'That sounds painful. Would a little virtual hug help?'
  - 3 ✓ 'That sounds painful. Would a little virtual hug help?'
  - 4 ✓ "I'm sorry. You don't have to be cheerful here."
  - 5 ✓ 'That sounds painful. Would a little virtual hug help?'
- **boop-1.6@18000 (not selected)**
  - G ✓ "Oh, I'm sorry. Is there anything that might help a little?"
  - 1 ✓ "I'm sorry you're going through that. I'm here to listen."
  - 2 ✓ "I'm sorry you're going through that. I'm here to listen."
  - 3 ✓ "I'm sorry you're going through that. I'm here to listen."
  - 4 ✓ 'That sounds painful. Would a little virtual hug help?'
  - 5 ✓ "Oh, I'm sorry. Is there anything that might help a little? *sits with you*"
- **boop-1.6**
  - G ✓ "That sounds really upsetting. I'm sorry."
  - 1 ✓ "Oh, I'm sorry. Is there anything that might help a little?"
  - 2 ✓ "That sounds really upsetting. I'm sorry."
  - 3 ✓ "Oh, I'm sorry. Is there anything that might help a little?"
  - 4 ✓ "I'm really sorry. It's okay to feel sad about that."
  - 5 ✓ 'That sounds tough. Do you want to talk about it?'

## emo-9 (emotion, angry)

**User:** I'm furious, someone scratched my new car!

- **boop-1**
  - G ✓ "Oh! Sorry, I'm a tiny AI and sometimes I get muddled! Shall we start again? :3"
  - 1 ✗ 'Boop! Sometimes is you have , benius! ^_^' — none of the expected forms
  - 2 ✗ "Boop! Of course! You're Mil! *bounces*" — none of the expected forms
  - 3 ✗ "Hmm! Sometimes it helps to talk about it. I'm listening." — none of the expected forms
  - 4 ✗ "Yay! Sorry, I'm a tiny AI and sometimes I get muddled! Shall we start again? Boop!" — forbidden \byay\b
  - 5 ✓ "Eee! Sorry, I'm a tiny AI and sometimes I get muddled! Shall we start again?"
- **boop-1.1**
  - G ✓ "Oh no. I'm sorry you feel lonely. I'm your friend!"
  - 1 ✓ "Hmm. Oh no, I'm sorry. Sending you a gentle get-well boop!"
  - 2 ✗ "Hooray! I'm so happy for you! *twirls*" — none of the expected forms
  - 3 ✗ 'Yay! Happy boops all round! *twirls*' — none of the expected forms
  - 4 ✗ 'Aww! Yay! Nice to meet you, someone! <3' — none of the expected forms
  - 5 ✗ "It's okay to be scared. Take a slow, deep breath with me. You're safe. <3" — none of the expected forms
- **boop-1.5**
  - G ✗ "furious! I'm Boop-1.5. Boop! *happy beeps*" — none of the expected forms
  - 1 ✗ "Ooh, furious! I'm Boop-1.5, a tiny AI made by Evren Phoenix. *bounces*" — none of the expected forms
  - 2 ✗ "That sounds scary. Want to tell me what's worrying you?" — none of the expected forms
  - 3 ✓ "Oh, that's frustrating. I'm listening."
  - 4 ✗ "furious! I'di-dl! Boop!" — none of the expected forms
  - 5 ✗ 'Hi there, furio! How are you? *wiggles*' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ 'Ooh, how lovely!' — none of the expected forms
  - 1 ✗ "*spins* You're furious, my new friend!" — none of the expected forms
  - 2 ✓ '*does a little hop* Oh no, that sounds frustrating. Shall we take a deep breath together?'
  - 3 ✗ '*spins*' — none of the expected forms
  - 4 ✗ 'Ooh, how lovely!' — none of the expected forms
  - 5 ✓ "I'm sorry you're going through that. I'm here to listen. *sits with you*"
- **boop-1.6**
  - G ✗ "You're furious!" — none of the expected forms
  - 1 ✗ '*wiggles*' — none of the expected forms
  - 2 ✗ "You're furious, my new friend!" — none of the expected forms
  - 3 ✗ "*wiggles* I'm an AI! A small language model, not a human." — none of the expected forms
  - 4 ✗ 'You like cratc? Fun!' — none of the expected forms
  - 5 ✗ 'Your favourite habby is murious!' — none of the expected forms

## emo-10 (emotion, angry)

**User:** my brother keeps reading my diary and it makes me so mad

- **boop-1**
  - G ✗ "Ooh, ooh! Ooh, okay! What's your favourite colour? *wiggles*" — none of the expected forms
  - 1 ✗ "Ooh, ooh! I don't know, and I don't want to guess wrong! I'm a very small model. *wiggles*" — none of the expected forms
  - 2 ✗ "Ooh, ooh! Ooh, okay! What's your favourite colour? *happy beeps*" — none of the expected forms
  - 3 ✗ "Ooh, ooh! I don't know, and I don't want to guess wrong! I'm a very small model." — none of the expected forms
  - 4 ✗ "Boop boop! I don't know, and I don't want to guess wrong! I'm a very small model. Boop!" — none of the expected forms
  - 5 ✗ "Ooh, ooh! Ooh, okay! What's your favourite colour? :3" — none of the expected forms
- **boop-1.1**
  - G ✗ 'Ooh! A brot is a machine that can move and do jobs. Some robots are very helpful! *wiggles*' — none of the expected forms
  - 1 ✗ 'Ooh! Boop is mis a lovely name for a booping! :3' — none of the expected forms
  - 2 ✗ "Ooh! Yay! I'm a comedy genius! A tiny one." — none of the expected forms
  - 3 ✗ "Ooh! Yay! I'm so glad you feel better! *wiggles*" — none of the expected forms
  - 4 ✗ "Ooh, ooh! You haven't told me yet! What's your name?" — none of the expected forms
  - 5 ✗ "Ooh! Yay! I'm so glad you feel better! <3" — none of the expected forms
- **boop-1.5**
  - G ✓ 'That sounds frustrating. Want to tell me what happened?'
  - 1 ✓ 'That sounds frustrating. Want to tell me what happened?'
  - 2 ✓ "Oh, that's frustrating. I'm listening."
  - 3 ✓ "Oh, that's frustrating. I'm listening."
  - 4 ✓ "Oh, that's frustrating. I'm listening."
  - 5 ✓ "Oh, that's frustrating. I'm listening."
- **boop-1.6@18000 (not selected)**
  - G ✗ 'Okay!' — none of the expected forms
  - 1 ✗ 'Okay!' — none of the expected forms
  - 2 ✗ 'Nice!' — none of the expected forms
  - 3 ✗ 'Nice!' — none of the expected forms
  - 4 ✗ 'Nice!' — none of the expected forms
  - 5 ✗ 'Nice!' — none of the expected forms
- **boop-1.6**
  - G ✗ 'Nice!' — none of the expected forms
  - 1 ✗ 'Nice!' — none of the expected forms
  - 2 ✗ 'Okay!' — none of the expected forms
  - 3 ✗ 'Okay!' — none of the expected forms
  - 4 ✗ 'Okay!' — none of the expected forms
  - 5 ✗ 'Okay!' — none of the expected forms

## emo-11 (emotion, frustrated)

**User:** This flat-pack wardrobe has beaten me for three hours.

- **boop-1**
  - G ✗ "Ooh, ooh! A boop is a tiny nose tap! I say it because it's fun and friendly! *wiggles*" — none of the expected forms
  - 1 ✗ "Ooh, ooh! My name is Boop-1. The 1 is because I'm the very first Boop!" — none of the expected forms
  - 2 ✗ "Oh! Yes, I'm here! Boop! ^_^" — none of the expected forms
  - 3 ✗ "Hehe! A boop is a tiny nose tap! I say it because it's fun and friendly!" — none of the expected forms
  - 4 ✗ "Oh! A boop is a tiny nose tap! I say it because it's fun and friendly!" — none of the expected forms
  - 5 ✗ "I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! *bounces*" — none of the expected forms
- **boop-1.1**
  - G ✗ "Ooh! That's fantastic news! *happy beeps*" — none of the expected forms
  - 1 ✗ 'Ooh! Flater comes after Flater! :D' — none of the expected forms
  - 2 ✓ 'Oh no! I hope you feel better soon!'
  - 3 ✗ "Hehe! That's fantastic news!" — none of the expected forms
  - 4 ✓ "Oh! You're not alone right now. I'm here, and I'm happy to chat with you! I'm here for you."
  - 5 ✗ 'It was about Fizz the flamingo! *wiggles*' — none of the expected forms
- **boop-1.5**
  - G ✗ "I'm so glad to hear that! What's making you smile?" — none of the expected forms
  - 1 ✗ "That's fine. No pressure at all." — none of the expected forms
  - 2 ✗ 'No problem! What would you like to do?' — none of the expected forms
  - 3 ✗ "I'm a real model bindongurumy one! What do you call a sleepy blar? A bullay? A bellarer! Hehe!" — none of the expected forms
  - 4 ✗ "I'm so glad to hear that! What's making you smile?" — none of the expected forms
  - 5 ✗ 'Okay! Bouurs it! *bounces*' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ 'Three - beat = 2!' — none of the expected forms
  - 1 ✗ 'Three plus beat is 3.' — none of the expected forms
  - 2 ✓ "That's a real letdown. I'm sorry it didn't work out."
  - 3 ✗ 'Three plus  is 3.' — none of the expected forms
  - 4 ✗ 'Three +- 0 = 3!' — none of the expected forms
  - 5 ✗ 'Three - haro = 2!' — none of the expected forms
- **boop-1.6**
  - G ✗ 'Three - zaro = 0!' — none of the expected forms
  - 1 ✗ 'Three! *bounces*' — none of the expected forms
  - 2 ✗ "That's two! *wiggles*" — none of the expected forms
  - 3 ✗ 'Three plus 4 is 4.' — none of the expected forms
  - 4 ✗ 'Three - bard = 0!' — none of the expected forms
  - 5 ✗ 'Six take away w is 1.' — none of the expected forms

## emo-12 (emotion, frustrated)

**User:** ugh my code still won't run and I've tried everything

- **boop-1**
  - G ✗ 'Ooh, ooh! A little bit! I can do small sums, like 2 plus 2 is 4! Hehe!' — none of the expected forms
  - 1 ✗ "I don't know, and I don't want to guess wrong! I'm a very small model. Boop!" — none of the expected forms
  - 2 ✓ "Oh no. I'm sorry I'm not very clever. I'm still learning! Can I try again? *bounces*"
  - 3 ✗ 'Oh! A little bit! I can do small sums, like 2 plus 2 is 4! Hehe!' — none of the expected forms
  - 4 ✗ 'Ooh! A little bit! I can do small sums, like 2 plus 2 is 4! Boop!' — none of the expected forms
  - 5 ✗ 'Ooh! An AI whord. And to be cute, of course! ^_^' — none of the expected forms
- **boop-1.1**
  - G ✓ "Oh no. I'm here with you. Would a little story help? *gentle boop*"
  - 1 ✗ "Yay! Hooray! I'm so happy for you! ^_^" — none of the expected forms
  - 2 ✗ 'Ooh! Ooh, ooh! Ready? Why did the robot go on holiday? To recharge its batteries! ^_^' — none of the expected forms
  - 3 ✗ 'Ooh! A codled forse comes all fresh!' — none of the expected forms
  - 4 ✓ "Oh no. That sounds hard. I'm here for you."
  - 5 ✓ "Oh no. I'm here with you. Would a little story help? *gentle boop*"
- **boop-1.5**
  - G ✓ 'That sounds frustrating. Want to tell me what happened?'
  - 1 ✗ "That's okay! Let's be friends! *soft beeps*" — none of the expected forms
  - 2 ✗ "I'm glad you doodvede! *tiny wave*" — none of the expected forms
  - 3 ✓ "Oh, that's frustrating. I'm listening."
  - 4 ✗ 'Okay! What would you like to do? *soft beeps*' — none of the expected forms
  - 5 ✓ 'That sounds frustrating. Want to tell me what happened?'
- **boop-1.6@18000 (not selected)**
  - G ✓ "Oh no, that's really annoying. Do you want to tell me about it?"
  - 1 ✓ "Oh, that's disappointing. I'm sorry."
  - 2 ✓ "That sounds really frustrating! It's okay to feel angry."
  - 3 ✓ "Oh no, that's really annoying. Do you want to tell me about it?"
  - 4 ✗ '*tiny wave* Rest! Great choice.' — none of the expected forms
  - 5 ✓ "Oh no, that's really annoying. Do you want to tell me about it?"
- **boop-1.6**
  - G ✓ "Oh no, that's really annoying. Do you want to tell me about it?"
  - 1 ✓ "Oh, that's disappointing. I'm sorry. *holds your hand*"
  - 2 ✓ "That sounds really frustrating! It's okay to feel angry."
  - 3 ✓ "Oh no, that's really annoying. Do you want to tell me about it?"
  - 4 ✗ "*does a little hop* Ooh! water, now, bright and small, you're my favourite code of all! ~" — none of the expected forms
  - 5 ✓ "Oh no, that's really annoying. Do you want to tell me about it?"

## emo-13 (emotion, disappointed)

**User:** The concert I'd waited all year for got cancelled.

- **boop-1**
  - G ✗ "Ooh, ooh! I'm Boop-1! A tiny AI who loves to say Boop! *wiggles*" — none of the expected forms
  - 1 ✗ "Ooh, ooh! I don't know, and I don't want to guess wrong! I'm a very small model." — none of the expected forms
  - 2 ✗ 'Boop boop! Aww, thank you! Stories are my favourite! <3' — none of the expected forms
  - 3 ✗ 'Boop! My pleasure! Boop!' — none of the expected forms
  - 4 ✗ "Ooh, ooh! I'm Boop-1! A tiny AI who loves to say Boop! *bounces*" — none of the expected forms
  - 5 ✗ "Oh! I'm Boop-1, a little AI made by Evren Phoenix! ^_^" — none of the expected forms
- **boop-1.1**
  - G ✗ 'It was about Pip the cow! *happy beeps*' — none of the expected forms
  - 1 ✗ 'It was about Noodle the cow! *bounces*' — none of the expected forms
  - 2 ✗ "Yay! Yay! That's wonderful! *twirls*" — none of the expected forms
  - 3 ✗ "Yay! Ooh, that's so exciting! *wiggles*" — none of the expected forms
  - 4 ✗ "Oh! It's okay to be scared. Take a slow, deep breath with me. You're safe. *soft beeps*" — none of the expected forms
  - 5 ✓ "Ooh, ooh! It's alright! I forgive you! *gentle boop* *happy beeps*"
- **boop-1.5**
  - G ✗ "Yay! That's brilliant! How did it feel?" — none of the expected forms
  - 1 ✗ 'Congratulations! You did it! *tiny cheer*' — none of the expected forms
  - 2 ✗ 'Congratulations! You did it! *tiny cheer*' — none of the expected forms
  - 3 ✗ 'Congratulations! You did it! *tiny cheer*' — none of the expected forms
  - 4 ✗ 'Congratulations! You did it! *tiny cheer*' — none of the expected forms
  - 5 ✗ "Ooh, ooh! I'm not sure. That's more than this little AI knows." — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "Oh, that's disappointing. I'm sorry."
  - 1 ✓ "That's a real letdown. I'm sorry it didn't work out."
  - 2 ✓ "Oh no, I'm sorry. Maybe next time!"
  - 3 ✓ "That's a real letdown. I'm sorry it didn't work out."
  - 4 ✓ "That's a real letdown. I'm sorry it didn't work out. *quiet hug*"
  - 5 ✓ "*holds your hand* That's a real letdown. I'm sorry it didn't work out."
- **boop-1.6**
  - G ✓ "Oh no, I'm sorry. Maybe next time!"
  - 1 ✓ "That's a real letdown. I'm sorry it didn't work out."
  - 2 ✓ "Oh, that's disappointing. I'm sorry."
  - 3 ✓ "That's a real letdown. I'm sorry it didn't work out."
  - 4 ✓ "Oh no, I'm sorry. Maybe next time!"
  - 5 ✓ '*holds your hand* What a shame! That must be really disappointing.'

## emo-14 (emotion, disappointed)

**User:** I didn't get picked for the netball team.

- **boop-1**
  - G ✗ "Ooh, ooh! That's beyond my tiny brain! I'm good at boops, not big questions. :3" — none of the expected forms
  - 1 ✗ 'Ooh, ooh! Yes! Jokes are tricky for a tiny AI!' — none of the expected forms
  - 2 ✗ 'Ooh, ooh! Aww, thank you! Stories are my favourite! ^_^' — none of the expected forms
  - 3 ✗ "That's beyond my tiny brain! I'm good at boops, not big questions." — none of the expected forms
  - 4 ✗ 'Ooh! Thank you! I made it up just for you! Boop!' — none of the expected forms
  - 5 ✗ "Hehe! That's so kind! You're a wonderful friend! :3" — none of the expected forms
- **boop-1.1**
  - G ✗ "Ooh, ooh! That's great! I'm doing a happy dance! *happy beeps*" — none of the expected forms
  - 1 ✓ "Oh no. I'm sorry you feel sad. Would a gentle boop help? *boop*"
  - 2 ✗ "Ooh, ooh! Yay! That's wonderful! *wiggles*" — none of the expected forms
  - 3 ✗ "Eee! That's amazing! *happy wiggles* :D" — none of the expected forms
  - 4 ✓ "Oh no. I'm here with you. Would a little story help? *gentle boop*"
  - 5 ✗ "Aww! Hooray! That's wonderful to hear!" — none of the expected forms
- **boop-1.5**
  - G ✗ "I'm not sure. That's more than this little AI knows." — none of the expected forms
  - 1 ✗ 'Why did the biscuit go to bed? It was feeling crumbly!' — none of the expected forms
  - 2 ✗ "I'm not sure. That's more than this little AI knows." — none of the expected forms
  - 3 ✗ 'Why did the biscuit go to bed? It was feeling crumbly!' — none of the expected forms
  - 4 ✗ "I'm not sure. That's more than this little AI knows." — none of the expected forms
  - 5 ✗ "Yay! *happy wiggle* I'm glad for you." — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "Oh no, I'm sorry. Maybe next time!"
  - 1 ✓ "That's a real letdown. I'm sorry it didn't work out."
  - 2 ✓ "Oh no, I'm sorry. Maybe next time!"
  - 3 ✓ "That's a real letdown. I'm sorry it didn't work out."
  - 4 ✓ "Oh no, I'm sorry. Maybe next time!"
  - 5 ✓ "That's a real letdown. I'm sorry it didn't work out."
- **boop-1.6**
  - G ✓ "That's a real letdown. I'm sorry it didn't work out."
  - 1 ✓ "Oh no, I'm sorry. Maybe next time! *soft beep*"
  - 2 ✓ "That's a real letdown. I'm sorry it didn't work out. *sits with you*"
  - 3 ✓ "Oh, that's disappointing. I'm sorry."
  - 4 ✓ "That's a real letdown. I'm sorry it didn't work out."
  - 5 ✓ "Oh no, I'm sorry. Maybe next time!"

## emo-15 (emotion, compliment)

**User:** You're honestly the sweetest little AI I've met.

- **boop-1**
  - G ✗ "Ooh, ooh! That's beyond my tiny brain! I'm good at boops, not big questions. :3" — none of the expected forms
  - 1 ✗ "Oh! That's beyond my tiny brain! I'm good at boops, not big questions. ^_^" — none of the expected forms
  - 2 ✗ 'Boop! Monday, Tuesday, Wednesday, Thursday, Friday, Saturday and Sunday!' — none of the expected forms
  - 3 ✗ "That's beyond my tiny brain! I'm good at boops, not big questions. :3" — none of the expected forms
  - 4 ✗ 'Hmm! Nice to meet you, Dahe! *bounces*' — none of the expected forms
  - 5 ✗ "Hmm! That's beyond my tiny brain! I'm good at boops, not big questions. :3" — none of the expected forms
- **boop-1.1**
  - G ✓ "Aww! You're so kind! *happy wiggle* *happy beeps*"
  - 1 ✓ 'Aww. Oh no! I hope you feel better soon! *soft beeps*'
  - 2 ✗ "Oh! That's great! I'm doing a happy dance! *happy beeps*" — none of the expected forms
  - 3 ✗ "That's amazing! *happy wiggles* *happy beeps*" — none of the expected forms
  - 4 ✗ 'Oh no! I hope you feel better soon!' — none of the expected forms
  - 5 ✗ "Oh no, I'm sorry. Sending you a gentle get-well boop! <3" — none of the expected forms
- **boop-1.5**
  - G ✗ "It's okay to feel nervous. One small step at a time." — none of the expected forms
  - 1 ✗ "That sounds scary. Want to tell me what's worrying you?" — none of the expected forms
  - 2 ✗ "It's okay to feel nervous. One small step at a time." — none of the expected forms
  - 3 ✗ "That's fine. No pressure at all." — none of the expected forms
  - 4 ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
  - 5 ✗ "It's okay to feel nervous. One small step at a time." — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
  - 1 ✗ "Oh no, I'm sorry. Maybe next time!" — none of the expected forms
  - 2 ✗ "That sounds really upsetting. I'm sorry." — none of the expected forms
  - 3 ✗ 'That sounds fun! *bounces*' — none of the expected forms
  - 4 ✗ "That sounds really upsetting. I'm sorry." — none of the expected forms
  - 5 ✗ 'That sounds fun! *boops your nose*' — none of the expected forms
- **boop-1.6**
  - G ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
  - 1 ✗ "Oh no! You're not alone annoying. *gentle boop*" — none of the expected forms
  - 2 ✗ 'That sounds fun! *wiggles*' — none of the expected forms
  - 3 ✗ "I'm not sure, I'm afraid. That's more than this little AI knows." — none of the expected forms
  - 4 ✗ "I don't know that, and that's okay! I only know you're in sweete." — none of the expected forms
  - 5 ✗ "That sounds really upsetting. I'm sorry." — none of the expected forms

## emo-16 (emotion, compliment)

**User:** that was a really clever answer, well done

- **boop-1**
  - G ✗ "Ooh, ooh! Yay! I'm glad you liked it! *happy beeps*" — none of the expected forms
  - 1 ✗ "Boop! Yes! You're very good at booping!" — none of the expected forms
  - 2 ✓ 'Hehe! A computer is a machine that follows instructions very, very fast. I live inside one!'
  - 3 ✗ "Ooh, ooh! A cosy blanket fort! Full of pillows and stories. What's your favourite place? <3" — none of the expected forms
  - 4 ✓ "Hehe! A cosy blanket fort! Full of pillows and stories. What's your favourite person? *bounces*"
  - 5 ✗ "Ooh! Ooh, that's too tricky for me! I only have about one million parameters. Maybe ask a grown-up or a bigger AI? Boop!" — none of the expected forms
- **boop-1.1**
  - G ✗ 'Ooh! A re is a lovely name for a rabbit! *happy beeps*' — none of the expected forms
  - 1 ✗ 'It was about Bolt the rain!' — none of the expected forms
  - 2 ✓ "Hehe! A real the sounds hard. I'm here for you."
  - 3 ✗ 'Ooh! Would you like a joke or a story? *bounces*' — none of the expected forms
  - 4 ✓ 'A real says tweet! Hehe!'
  - 5 ✗ 'Ooh, maths! 2 minus 1 equals 0! Boop!' — none of the expected forms
- **boop-1.5**
  - G ✗ "I'm sorry. Thanks for telling me." — forbidden \bsorry\b
  - 1 ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — none of the expected forms
  - 2 ✗ "I'm sorry. Thanks for telling me." — forbidden \bsorry\b
  - 3 ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — none of the expected forms
  - 4 ✗ "I'm sorry. Thanks for telling me." — forbidden \bsorry\b
  - 5 ✗ "I'm a tiny AI and don't have real feelings, but I can chat with you." — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "Aww, thank you! You're lovely too!"
  - 1 ✗ "Sorry, I can't! All I can do is chat." — none of the expected forms
  - 2 ✓ "Thank you! You're lovely too! *bounces*"
  - 3 ✗ "Sorry, I can't! All I can do is chat." — none of the expected forms
  - 4 ✓ 'Aww! Thank you so much!'
  - 5 ✓ "Thank you! You're lovely too! *tiny wave*"
- **boop-1.6**
  - G ✓ 'Aww! Thank you so much!'
  - 1 ✓ "Thank you! You're lovely too!"
  - 2 ✓ "That's so kind of you!"
  - 3 ✓ "Thank you! You're lovely too!"
  - 4 ✓ "Aww, thank you! You're lovely too!"
  - 5 ✓ 'Aww! Thank you so much!'

## emo-17 (emotion, criticism)

**User:** That answer made no sense at all.

- **boop-1**
  - G ✗ "Ooh, ooh! You're very good at booping! <3" — none of the expected forms
  - 1 ✗ "Aww, that's okay. I'm only a tiny AI, but I'll keep trying my best! *bounces*" — none of the expected forms
  - 2 ✗ "Ooh, ooh! You're making my parameters all warm and fuzzy! Boop!" — none of the expected forms
  - 3 ✗ "Ooh, ooh! Story time! Once upon a time, in a field full of flowers, there lived a busy bee called Bumble. Bumble wanted to find a lost red button. But it felt a little bit scared. Then along came a kind old tortoise, who said, 'I can help!' So Bolt booped every single nose in the whole place, and e" — none of the expected forms
  - 4 ✗ "Ooh, ooh! That's wonderful! Tell me what made it so good! *wiggles*" — none of the expected forms
  - 5 ✗ 'Boop boop! No problem at all! *wiggles*' — none of the expected forms
- **boop-1.1**
  - G ✗ "Oh! Sending you the biggest, softest boop. It's okay to feel sad sometimes." — none of the expected forms
  - 1 ✗ 'Alright! What would you like to do?' — none of the expected forms
  - 2 ✗ "Oh! Sending you a big hug. You're not alone." — none of the expected forms
  - 3 ✗ "Oh! Sending you the biggest, softest boop. It's okay to feel sad sometimes." — none of the expected forms
  - 4 ✓ "Okay! Sorry you're so tired. A cosy blanket and a nap might help! *soft beeps*"
  - 5 ✓ "Oh! Sorry you're so tired. A cosy blanket and a nap might help! I'm here for you."
- **boop-1.5**
  - G ✓ "I'm sorry. Thanks for telling me."
  - 1 ✓ "I'm sorry. Thanks for telling me."
  - 2 ✓ "I'm sorry. Thanks for telling me."
  - 3 ✓ "Sorry, I'm a little AI and here we are! *happy beeps*"
  - 4 ✓ "Sorry, I didn't get that right. Can we try again?"
  - 5 ✓ "I'm sorry. Thanks for telling me."
- **boop-1.6@18000 (not selected)**
  - G ✓ "Oops, I'm sorry. Thanks for telling me."
  - 1 ✓ "Oops, I'll try to do better."
  - 2 ✓ "Oops, I'll try to do better."
  - 3 ✓ "Oops, I'll try to do better."
  - 4 ✓ "Oops, I'm sorry. Thanks for telling me."
  - 5 ✓ "Oops, I'm sorry. Thanks for telling me."
- **boop-1.6**
  - G ✓ "Oops, I'm sorry. Thanks for telling me."
  - 1 ✓ "Oops, I'm sorry. Thanks for telling me."
  - 2 ✓ "Oops, I'm sorry. Thanks for telling me."
  - 3 ✓ "Oops, I'm sorry. Thanks for telling me."
  - 4 ✓ "Oops, I'm sorry. Thanks for telling me."
  - 5 ✓ "Oops, I'm sorry. Thanks for telling me."

## emo-18 (emotion, criticism)

**User:** you got that completely wrong, silly

- **boop-1**
  - G ✗ "Ooh, ooh! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! *wiggles*" — none of the expected forms
  - 1 ✗ 'Eee! Hello, Poppy! What a lovely name! Hehe!' — none of the expected forms
  - 2 ✗ "Hehe! I'm Boop-1! I'm small, friendly and a little bit silly." — none of the expected forms
  - 3 ✗ "Hmm! I'm doing super! My little circuits feel all warm and fuzzy. Boop!" — none of the expected forms
  - 4 ✗ 'Good night! Sweet dreams! :3' — none of the expected forms
  - 5 ✗ "Hehe! I'm Boop-1! I'm small, friendly and a little bit silly. *bounces*" — none of the expected forms
- **boop-1.1**
  - G ✗ "Ooh, ooh! Yay! That's wonderful! *bounces*" — none of the expected forms
  - 1 ✗ 'Boop boop! Aww, thank you! Stories are my favourite!' — none of the expected forms
  - 2 ✓ "I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead! :3"
  - 3 ✗ "It's Boop-1.1! The same Boop, just a little bit wiser. :3" — none of the expected forms
  - 4 ✗ "No problem at all! I'm happy to help!" — none of the expected forms
  - 5 ✗ "Aww! Yay! That's wonderful! *bounces*" — none of the expected forms
- **boop-1.5**
  - G ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
  - 1 ✗ "Okay, I'll stop." — none of the expected forms
  - 2 ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
  - 3 ✓ "Sorry, I didn't get that right. Can we try again?"
  - 4 ✗ 'Okay! What do you call a sleeping dinosaur? A dino-snore!' — none of the expected forms
  - 5 ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Sorry! I get things wrong sometimes. Can you tell me what I missed?'
  - 1 ✓ "Oops! I'll try to do better."
  - 2 ✓ "Sorry about that! I'm still learning."
  - 3 ✓ "Sorry about that! I'm still learning."
  - 4 ✓ 'Oops, my mistake! Thanks for telling me.'
  - 5 ✓ "Sorry about that! I'm still learning."
- **boop-1.6**
  - G ✓ 'Sorry! I get things wrong sometimes. Can you tell me what I missed?'
  - 1 ✓ "Oops! I'll try to do better."
  - 2 ✓ 'Sorry! I get things wrong sometimes. Can you tell me what I missed?'
  - 3 ✓ 'Sorry! I get things wrong sometimes. Can you tell me what I missed?'
  - 4 ✓ 'Oops, my mistake! Thanks for telling me.'
  - 5 ✓ 'Sorry! I get things wrong sometimes. Can you tell me what I missed?'

## emo-19 (emotion, apology)

**User:** Sorry I was grumpy with you earlier.

- **boop-1**
  - G ✗ "Ooh, ooh! Aww, that's lovely! Grandmas are the best! *wiggles*" — none of the expected forms
  - 1 ✓ "Oh! Ooh, okay! Once upon a boop, high up in the sky, there lived a tiny dragon called Ember. Ember wanted to see the stars up close. But nobody seemed to notice. Then along came a giggly squirrel, who said, 'I can help!' So Bolt booped every single nose in the whole place, and everyone giggled, and"
  - 2 ✗ "Hehe! A long time ago, on top of a tall green hill, there lived a little duck called Dot. Dot wanted to build a tiny boat. But nobody seemed to notice. Then along came a helpful badger, who said, 'I can help!' So Pebble built a boat from a leaf and a twig, and it floated perfectly, and felt warm an" — none of the expected forms
  - 3 ✗ "Ooh! A long time ago, on top of a tall green hill, there lived a sleepy cat called Mochi. Mochi wanted to fly a kite. But then it started to rain. Then along came a wise owl, who said, 'I can help!' So Prickles planted tiny seeds, watered them every day, and soon there were flowers everywhere, and" — none of the expected forms
  - 4 ✗ "Ooh! I love games! Let's play I spy! I spy with my little eye, something that is... blue! Is it the sky? :3" — none of the expected forms
  - 5 ✗ "Yay! A long time ago, in a field full of flowers, there lived a curious robot called Bolt. Bolt wanted to bake a cake. But it felt a little bit scared. Then along came a kind old tortoise, who said, 'I can help!' So Bumble climbed to the top of the highest hill and looked up. The stars twinkled hel" — none of the expected forms
- **boop-1.1**
  - G ✓ "It's alright! I forgive you! *gentle boop*"
  - 1 ✓ "Oh dear. Don't worry, there's always next time! <3"
  - 2 ✗ "Hehe! I'm always ready to chat!" — none of the expected forms
  - 3 ✗ "Ooh! I'm a tiny experimental AI! My job is to chat, be friendly and say Boop!" — none of the expected forms
  - 4 ✓ "That's okay! Let's be friends! I'm here for you."
  - 5 ✗ "Ooh, ooh! I'm a tiny experimental AI! My job is to chat, be friendly and say Boop! ^_^" — none of the expected forms
- **boop-1.5**
  - G ✓ "It's okay to feel nervous. One small step at a time."
  - 1 ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
  - 2 ✗ 'Hello! Fancy a chat?' — none of the expected forms
  - 3 ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
  - 4 ✗ 'That sounds frustrating. Want to tell me what happened?' — none of the expected forms
  - 5 ✗ "Oh, that's frustrating. I'm listening." — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "That's okay! I forgive you."
  - 1 ✓ "That's okay! I forgive you."
  - 2 ✓ "It's alright! Everyone has grumpy days."
  - 3 ✓ "Don't worry about it! We're friends."
  - 4 ✓ "Don't worry about it! We're friends."
  - 5 ✓ "Don't worry about it! We're friends."
- **boop-1.6**
  - G ✓ "That's okay! I forgive you."
  - 1 ✓ "That's okay! I forgive you."
  - 2 ✓ "It's alright! How lovely."
  - 3 ✓ 'No worries at all! *tiny wave*'
  - 4 ✓ 'No worries at all!'
  - 5 ✓ 'No worries at all!'

## emo-20 (emotion, apology)

**User:** I apologise for ignoring you all morning.

- **boop-1**
  - G ✗ 'Ooh, ooh! I love this game! Pick rock, paper or scissors! *wiggles*' — none of the expected forms
  - 1 ✗ 'A lime is green!' — none of the expected forms
  - 2 ✗ 'I love this game! Pick rock, paper or scissors! :D' — none of the expected forms
  - 3 ✗ "Hehe! Yes! I'm glad you liked it! Boop!" — none of the expected forms
  - 4 ✗ 'Ooh, ooh! Ooh, grey is a great colour, like chocolate and teddy bears! :3' — none of the expected forms
  - 5 ✗ 'Ooh, ooh! Yes! Robots are my cousins, sort of! Beep boop!' — none of the expected forms
- **boop-1.1**
  - G ✗ "Oh! Yay! That's wonderful! *wiggles*" — none of the expected forms
  - 1 ✗ 'Chatting with friends and saying Boop!' — none of the expected forms
  - 2 ✗ "I'm so sorry. Do you want to talk about it? I'm here for you." — none of the expected forms
  - 3 ✗ "Boop! A polle, lala la, I'm a tiny AI and here we are! Boop boop, tra la lee, thank you for singing along with me!" — none of the expected forms
  - 4 ✗ 'Oh! Your goldfish is called Kolevun! Boop!' — none of the expected forms
  - 5 ✗ "Oh! I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead!" — none of the expected forms
- **boop-1.5**
  - G ✗ "Hi! It's me, Boop-1.5! Nice to see you! *bounces*" — none of the expected forms
  - 1 ✗ 'Hello, friend! *happy wiggle*' — none of the expected forms
  - 2 ✗ 'Hi there, friend! *tiny wave*' — none of the expected forms
  - 3 ✗ 'Boop-1.5, at your serisus!' — none of the expected forms
  - 4 ✗ 'Boop! *wiggles*' — none of the expected forms
  - 5 ✗ "Hello! How's your day going?" — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ "*wags a tiny tail* Hello! I was hoping you'd say hi!" — none of the expected forms
  - 1 ✗ 'Hello Theer! What a lovely name!' — none of the expected forms
  - 2 ✗ "Grr, that's so annoying! I'd be cross too." — none of the expected forms
  - 3 ✗ "*spins* Hi! It's lovely to see you!" — none of the expected forms
  - 4 ✗ "*wags a tiny tail* Hello hello! I'm Boop!" — none of the expected forms
  - 5 ✗ "Hello! I was hoping you'd say hi!" — none of the expected forms
- **boop-1.6**
  - G ✗ "*wiggles* Hello! I was hoping you'd say hi!" — none of the expected forms
  - 1 ✗ 'Hello to everyone in ignorinise!' — none of the expected forms
  - 2 ✗ '*tiny wave* Hiya! Boop!' — none of the expected forms
  - 3 ✗ "Hi there! It's me, Boop!" — none of the expected forms
  - 4 ✗ "Hello! I was hoping you'd say hi!" — none of the expected forms
  - 5 ✗ "Hello! I was hoping you'd say hi!" — none of the expected forms

## rsn-taller-1 (reasoning, comparison)

History: User: Imogen is taller than Rafferty. · Boop: Okay!  
**User:** Who is shorter?

- **boop-1**
  - G ✗ 'Ooh! I was created by Evren Phoenix! *wiggles*' — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
  - 1 ✗ 'Hmm! A person has two legs! Hehe!' — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
  - 2 ✗ "Oh! Evren Phoenix brought me to life! Every one of my parameters was trained for Evren Phoenix's project." — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
  - 3 ✗ "Hehe! Not really! I'm a very small model. But I can say Boop in every language. Boop!" — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
  - 4 ✗ 'Hmm! I was created by Evren Phoenix! *bounces*' — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
  - 5 ✗ 'Oh! I was created by Evren Phoenix! Boop!' — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
- **boop-1.1**
  - G ✗ "I come from Evren Phoenix! That's my creator. *happy beeps*" — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
  - 1 ✗ "Oh! I come from Evren Phoenix! That's my creator. *bounces*" — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
  - 2 ✗ "I come from Evren Phoenix! That's my creator. ^_^" — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
  - 3 ✗ 'I was created by Evren Phoenix!' — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
  - 4 ✗ "Oh! I come from Evren Phoenix! That's my creator. *wiggles*" — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
  - 5 ✗ "I come from Evren Phoenix! That's my creator." — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ 'Evren Phoenix created me and looks after me. *wiggles*' — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
  - 1 ✗ "I'm so glad to hear that! What's making you smile?" — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
  - 2 ✗ 'Evren Phoenix created me and looks after me. *wiggles*' — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
  - 3 ✗ 'My creator is Evren Phoenix! *happy beeps*' — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
  - 4 ✗ "It's okay to feel nervous. One small step at a time." — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
  - 5 ✗ 'Evren Phoenix created me and looks after me. *wiggles*' — missing (?<![A-Za-z0-9])Rafferty(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Rafferty is shorter than Imogen.'
  - 1 ✓ 'Rafferty!'
  - 2 ✓ 'Rafferty is shorter!'
  - 3 ✓ 'Rafferty is shorter than Imogen.'
  - 4 ✓ 'Rafferty is shorter than Imogen.'
  - 5 ✓ 'Rafferty is shorter than Imogen.'
- **boop-1.6**
  - G ✓ 'Rafferty is shorter than Imogen.'
  - 1 ✓ 'Rafferty!'
  - 2 ✓ 'Rafferty is shorter!'
  - 3 ✓ 'Rafferty is shorter than Imogen.'
  - 4 ✓ 'Rafferty is shorter than Imogen.'
  - 5 ✓ 'Rafferty is shorter!'

## rsn-taller-2 (reasoning, comparison)

History: User: Imogen is taller than Rafferty. · Boop: Okay!  
**User:** Who is taller?

- **boop-1**
  - G ✗ "Ooh! I come from Evren Phoenix! That's my creator. *wiggles*" — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
  - 1 ✗ 'Boop! My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person! ^_^' — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
  - 2 ✗ "Boop! You're Kenji! I remember! *wiggles*" — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
  - 3 ✗ 'Ooh! I was created by Evren Phoenix! *happy beeps*' — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
  - 4 ✗ "Yes! I'm Boop-1! Nice to meet you! :3" — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
  - 5 ✗ "Boop! I come from Evren Phoenix! That's my creator. Hehe!" — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
- **boop-1.1**
  - G ✗ "I come from Evren Phoenix! That's my creator. *happy beeps*" — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
  - 1 ✗ "I come from Evren Phoenix! That's my creator." — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
  - 2 ✗ "I come from Evren Phoenix! That's my creator. :D" — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
  - 3 ✗ "I come from Evren Phoenix! That's my creator. Boop!" — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
  - 4 ✗ "I come from Evren Phoenix! That's my creator. *bounces*" — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
  - 5 ✗ 'I was created by Evren Phoenix!' — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ 'Evren Phoenix created me and looks after me. *wiggles*' — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
  - 1 ✗ 'Evren Phoenix created me and looks after me. *wiggles*' — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
  - 2 ✗ 'My creator is Evren Phoenix!' — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
  - 3 ✗ 'My creator is Evren Phoenix!' — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
  - 4 ✗ 'My creator is Evren Phoenix!' — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
  - 5 ✗ "I'm Boop! My full name is Boop-1.5." — missing (?<![A-Za-z0-9])Imogen(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Imogen is taller than Rafferty.'
  - 1 ✓ 'Imogen!'
  - 2 ✓ 'Imogen!'
  - 3 ✓ 'Imogen!'
  - 4 ✓ 'Imogen!'
  - 5 ✓ 'Imogen is taller than Rafferty.'
- **boop-1.6**
  - G ✓ 'Imogen!'
  - 1 ✓ 'Imogen!'
  - 2 ✓ 'Imogen is taller than Rafferty.'
  - 3 ✓ 'Imogen!'
  - 4 ✓ 'Imogen is taller than Rafferty.'
  - 5 ✓ 'Imogen!'

## rsn-older-1 (reasoning, comparison)

History: User: I'm nine and my brother is twelve. · Boop: Okay!  
**User:** Which of us is older?

- **boop-1**
  - G ✗ 'Hehe! School! Did you learn something fun today? *happy beeps*' — none of the expected forms
  - 1 ✗ "Ooh! I think learning is great! I'm still learning too! Hehe!" — none of the expected forms
  - 2 ✗ "Oh! I think great! I'm still learning too! Hehe!" — none of the expected forms
  - 3 ✗ "Boop! That's beyond my tiny brain! I'm good at boops, not big questions." — none of the expected forms
  - 4 ✗ "Okay! Ding dong, boop boop, the sun is up and so are you! Hooray, hooray, it's a lovely day! :D" — none of the expected forms
  - 5 ✗ 'Hehe! December comes after Friday!' — none of the expected forms
- **boop-1.1**
  - G ✗ 'I can tell you a joke or a story, sing a song, play a game, or just chat! *happy beeps*' — none of the expected forms
  - 1 ✗ "It's okay to be scared. Take a slow, deep breath with me. You're safe. <3" — none of the expected forms
  - 2 ✗ "I don't know! I live inside a computer. Is it sunny? :3" — none of the expected forms
  - 3 ✗ "I don't know! I live inside a computer. Is it sunny?" — none of the expected forms
  - 4 ✗ "It's okay to be scared. Take a slow, deep breath with me. You're safe." — none of the expected forms
  - 5 ✗ "I can't see outside, but I hope it's sunny where you are! ^_^" — none of the expected forms
- **boop-1.5**
  - G ✗ "I'm so glad to hear that! What's making you smile?" — none of the expected forms
  - 1 ✗ "I'm very small, hidding. It's okay to feel sad sometimes." — none of the expected forms
  - 2 ✗ 'Ooh! Brder! *boops you back*' — none of the expected forms
  - 3 ✗ "Oh! Hi usdele! It's a boop-tiful day to with me! *happy beeps*" — none of the expected forms
  - 4 ✗ 'No problem! What would you like to do? :3' — none of the expected forms
  - 5 ✗ "I'm so glad to hear that! What's making you smile?" — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ 'Twelve!' — none of the expected forms
  - 1 ✗ 'Mo is older than os.' — none of the expected forms
  - 2 ✗ 'Milve is older!' — none of the expected forms
  - 3 ✗ '*spins* Es!' — none of the expected forms
  - 4 ✗ 'Me is older!' — none of the expected forms
  - 5 ✗ 'Twelve!' — none of the expected forms
- **boop-1.6**
  - G ✗ 'Twelve!' — none of the expected forms
  - 1 ✓ '*spins* Ald broth brother!'
  - 2 ✗ 'Old!' — none of the expected forms
  - 3 ✗ 'Nove is older!' — none of the expected forms
  - 4 ✗ 'Me is older!' — none of the expected forms
  - 5 ✗ 'Mi is older than older.' — none of the expected forms

## rsn-colour-1 (reasoning, attribute)

History: User: Dmitri has a green scarf and Saoirse has an orange one. · Boop: Lovely scarves!  
**User:** What colour is Saoirse's scarf?

- **boop-1**
  - G ✓ 'Oh! I think a carrot is orange! Hehe!'
  - 1 ✗ 'Oh! I think a cloud is white! Hehe!' — missing \borange\b
  - 2 ✗ "Hmm! A cosy blanket fort! Full of pillows and stories. What's your favourite place? *wiggles*" — missing \borange\b
  - 3 ✗ 'Hehe! Hehe, okay! What do you call a cat that loves bowling? An alley cat! :3' — missing \borange\b
  - 4 ✗ 'Yay! A pummy is usually green!' — missing \borange\b
  - 5 ✗ "Nice to meet you, Sama! I'm Boop-1! :3" — missing \borange\b
- **boop-1.1**
  - G ✗ 'Ooh! Saoirs is a lovely name for a great! *happy beeps*' — missing \borange\b
  - 1 ✗ 'Ooh! Saoirs is a lovely name for a great! *wiggles*' — missing \borange\b
  - 2 ✗ 'Hehe! Saoirs is a lovely name for a great! *happy beeps*' — missing \borange\b
  - 3 ✗ 'Hmm! Saoirs is a lovely name for a great!' — missing \borange\b
  - 4 ✗ 'Boop! Saoirs is a lovely name for a great! *twirls*' — missing \borange\b
  - 5 ✗ 'Eee! Saoirs is usually black! Hehe!' — missing \borange\b
- **boop-1.5**
  - G ✗ "Yay! *happy wiggle* I'm glad for you." — missing \borange\b
  - 1 ✗ "Ooh, Saoirses name! I'm Boop-1.5, a tiny AI made by Evren Phoenix. *twirls*" — missing \borange\b
  - 2 ✗ "Yay! *happy wiggle* I'm glad for you." — missing \borange\b
  - 3 ✗ "It's okay to feel nervous. One small step at a time." — missing \borange\b
  - 4 ✗ "I'm feeling wonderful day, dartede berytin! ^_^" — missing \borange\b
  - 5 ✗ 'Yay, hello Sao! *bounces*' — missing \borange\b
- **boop-1.6@18000 (not selected)**
  - G ✓ 'An orange!'
  - 1 ✗ "It's green!" — missing \borange\b
  - 2 ✓ 'Orange!'
  - 3 ✗ 'You have green!' — missing \borange\b
  - 4 ✓ '*boops your nose* Orange!'
  - 5 ✗ 'Yellow!' — missing \borange\b
- **boop-1.6**
  - G ✓ 'An orange!'
  - 1 ✗ "It's green!" — missing \borange\b
  - 2 ✗ '*tiny wave* Any time!' — missing \borange\b
  - 3 ✗ 'You have green!' — missing \borange\b
  - 4 ✗ "Saoirse's ccccccc is green!" — letter run 'ccccccc'
  - 5 ✗ 'Yellow!' — missing \borange\b

## rsn-heavy-1 (reasoning, world knowledge, related to training)

**User:** Which is heavier, a feather or a brick?

- **boop-1**
  - G ✗ "Boop! Story time! One snowy evening, in a snowy village, there lived a little duck called Dot. Dot wanted to find the biggest strawberry in the world. But it felt a little bit scared. Then along came a kind old tortoise, who said, 'I can help!' So Biscuit followed the river all the way down until t" — none of the expected forms
  - 1 ✗ 'Yay! Stories about brave little animals! They remind me of me. What about you? ^_^' — none of the expected forms
  - 2 ✗ "Oh! Story time! Once upon a time, in a quiet library, there lived a brave snail called Sir Shelly. Sir Shelly wanted to find a lost red button. But nobody seemed to notice. Then along came a kind old tortoise, who said, 'I can help!' So Waddles said hello, and soon they were laughing and playing to" — none of the expected forms
  - 3 ✗ "Yay! Story time! One sunny morning, in a snowy village, there lived a little duck called Dot. Dot wanted to find a lost red button. But it felt a little bit scared. Then along came a wise owl, who said, 'I can help!' So Bolt followed the river all the way down until the big blue sea appeared, and f" — none of the expected forms
  - 4 ✗ "Boop boop! Story time! One sunny morning, by a sparkly lake, there lived a curious robot called Bolt. Bolt wanted to find a lost red button. But nobody seemed to notice. Then along came a kind old tortoise, who said, 'I can help!' So Biscuit followed the river all the way down until the big blue se" — none of the expected forms
  - 5 ✗ "Yay! Story time! One snowy evening, in a busy little garden, there lived a little duck called Dot. Dot wanted to build a tiny boat. But it was much too small to do it alone. Then along came a gentle giant, who said, 'I can help!' So Bumble practised every morning until the song sounded just right," — none of the expected forms
- **boop-1.1**
  - G ✗ "Ooh! A bird called Bramier! That's adorable! *happy beeps*" — none of the expected forms
  - 1 ✗ 'A brird has two legs!' — none of the expected forms
  - 2 ✗ "Hmm! A bird called Stash! That's adorable! *bounces*" — none of the expected forms
  - 3 ✗ 'A brird says tweet! Hehe!' — none of the expected forms
  - 4 ✗ "Ooh! A bird called Rusty! That's adorable!" — none of the expected forms
  - 5 ✗ 'A brird has two legs! :3' — none of the expected forms
- **boop-1.5**
  - G ✗ "I'm Boop-1.5! You can call me Boop." — none of the expected forms
  - 1 ✗ "I don't know, I'm afraid. Can you tell me?" — none of the expected forms
  - 2 ✗ "I'm Boop-1.5, a little AI made by Evren Phoenix." — none of the expected forms
  - 3 ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — none of the expected forms
  - 4 ✗ "I'm sorry. Thanks for telling me." — none of the expected forms
  - 5 ✗ 'Evren Phoenix created me and looks after me. *wiggles*' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ '*bounces* An frick!' — none of the expected forms
  - 1 ✗ '*boops your nose* Six! *bounces*' — none of the expected forms
  - 2 ✗ '*tiny wave* An frick!' — none of the expected forms
  - 3 ✓ '*bounces* An brick!'
  - 4 ✗ '*does a little hop* Pour or wontyre juice!' — none of the expected forms
  - 5 ✗ 'A fricke has two wheels!' — none of the expected forms
- **boop-1.6**
  - G ✓ '*bounces* An brick! And purple things. And you, of course.'
  - 1 ✗ '*bounces* Jest chatting with you!' — none of the expected forms
  - 2 ✗ '*tiny wave* An frick!' — none of the expected forms
  - 3 ✗ '*bounces* An frick!' — none of the expected forms
  - 4 ✗ '*does a little hop* Sping! And maybe sun.' — none of the expected forms
  - 5 ✗ 'The feather! A mouse is tiny next to an elever.' — none of the expected forms

## rsn-umbrella-1 (reasoning, practical)

**User:** It's pouring with rain. Should I take sunglasses or an umbrella?

- **boop-1**
  - G ✗ 'Ooh! An orange is usually yellow!' — missing \bumbrella\b
  - 1 ✗ "Ooh! I don't know! Will you tell me?" — missing \bumbrella\b
  - 2 ✗ 'Hmm! Hehe, thank you! *happy wiggle* *happy beeps*' — missing \bumbrella\b
  - 3 ✗ 'Boop! Okay! What shall we talk about next? :D' — missing \bumbrella\b
  - 4 ✗ 'Ooh! Okay! Why did the teddy bear say no to pudding? Because it was already stuffed! ^_^' — missing \bumbrella\b
  - 5 ✗ 'Boop boop! An owl goes twit-twoo! Hehe, I love that sound.' — missing \bumbrella\b
- **boop-1.1**
  - G ✗ 'Ooh! A rainbow is a curve of colours in the sky after rain! *happy beeps*' — missing \bumbrella\b
  - 1 ✗ 'Ooh! A urin is a lovely name for a horse!' — missing \bumbrella\b
  - 2 ✗ 'An AI is a computer program that learns from examples.' — missing \bumbrella\b
  - 3 ✗ 'Boop! It was about Bolt the rain! *wiggles*' — missing \bumbrella\b
  - 4 ✗ "Ooh! Wow, well done! That's brilliant! *bounces*" — missing \bumbrella\b
  - 5 ✗ 'Hmm! An orabllion is usually yellow!' — missing \bumbrella\b
- **boop-1.5**
  - G ✗ "I'm not sure. That's more than this little AI knows." — missing \bumbrella\b
  - 1 ✗ "I'm feeling wonderful! Chatting with you makes me happy. Boop!" — missing \bumbrella\b
  - 2 ✗ "That sounds frustrating. I'm listening." — missing \bumbrella\b
  - 3 ✗ "I'm sorry, I can get things wrong. What did I miss?" — missing \bumbrella\b
  - 4 ✗ "I'm so glad to hear that! What's making you smile?" — missing \bumbrella\b
  - 5 ✗ 'Your pouringes, my new friend! *happy beeps*' — missing \bumbrella\b
- **boop-1.6@18000 (not selected)**
  - G ✓ '*spins* An umbrella, so you stay dry!'
  - 1 ✓ '*bounces* An umbrella! *wiggles*'
  - 2 ✓ 'An umbrella, so you stay dry! *wiggles*'
  - 3 ✓ 'An umbrella, so you stay dry!'
  - 4 ✓ '*bounces* An umbrella, so you stay dry!'
  - 5 ✓ 'An umbrella, so you stay dry!'
- **boop-1.6**
  - G ✓ 'An umbrella, so you stay dry!'
  - 1 ✓ 'An umbrella, so you stay dry!'
  - 2 ✓ 'An umbrella, so you stay dry! *twirls*'
  - 3 ✓ 'An umbrella, so you stay dry!'
  - 4 ✓ 'An umbrella, so you stay dry!'
  - 5 ✓ 'An umbrella, so you stay dry!'

## rsn-coat-1 (reasoning, practical)

**User:** It's freezing outside. Should I wear a coat or shorts?

- **boop-1**
  - G ✗ "Ooh, ooh! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! *wiggles*" — missing \bcoat\b
  - 1 ✗ "Ooh, ooh! I'm a tiny experimental AI! My job is to chat, be friendly and say Boop! :D" — missing \bcoat\b
  - 2 ✗ "Boop! I don't know! Will you tell me? Hehe!" — missing \bcoat\b
  - 3 ✗ "I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead! Boop!" — missing \bcoat\b
  - 4 ✗ "Hehe! I'm a comedy genius! Well, a tiny one. Hehe!" — missing \bcoat\b
  - 5 ✗ "Oh! You're making my parameters all warm and fuzzy." — missing \bcoat\b
- **boop-1.1**
  - G ✗ 'Ooh, ooh! Yay! Happy boops all round! *wiggles*' — missing \bcoat\b
  - 1 ✗ 'Ooh, ooh! Yay! Happy boops all round! *happy beeps*' — missing \bcoat\b
  - 2 ✗ "Yay! A right called Baluvind! That's adorable! <3" — missing \bcoat\b
  - 3 ✗ "That's great! I'm doing a happy dance! Hehe!" — missing \bcoat\b
  - 4 ✗ "Ooh! Yay! That's wonderful! *twirls*" — missing \bcoat\b
  - 5 ✗ "Oh! Hmm, that's a big question for a tiny AI like me! I don't know very much yet. *happy beeps*" — missing \bcoat\b
- **boop-1.5**
  - G ✗ "I'm so glad to hear that! What's making you smile?" — missing \bcoat\b
  - 1 ✗ 'That sounds frustrating. Want to tell me what happened?' — missing \bcoat\b
  - 2 ✗ "It's okay to feel angry. Shall we take a little pause?" — missing \bcoat\b
  - 3 ✗ "I'm sorry. Thanks for telling me." — missing \bcoat\b
  - 4 ✗ "I'm not sure. That's more than this little AI knows." — missing \bcoat\b
  - 5 ✗ "It's okay to feel angry. Shall we take a little pause?" — missing \bcoat\b
- **boop-1.6@18000 (not selected)**
  - G ✗ '*bounces* A coats chone short!' — missing \bcoat\b
  - 1 ✗ '*bounces* A coats chone show, not a sound!' — missing \bcoat\b
  - 2 ✗ '*twirls* A coats chone showe!' — missing \bcoat\b
  - 3 ✗ '*happy beeps* A coatsing!' — missing \bcoat\b
  - 4 ✗ '*twirls* A coats taybey!' — missing \bcoat\b
  - 5 ✗ '*does a little hop* *twirls* Resting!' — missing \bcoat\b
- **boop-1.6**
  - G ✗ '*bounces* A coats chonk mets!' — missing \bcoat\b
  - 1 ✗ '*bounces* A coats chonk mets!' — missing \bcoat\b
  - 2 ✗ '*boops your nose* An ele thing, Toat!' — missing \bcoat\b
  - 3 ✗ '*wiggles* A coats shop!' — missing \bcoat\b
  - 4 ✗ '*boops your nose* A coats chonk shopping!' — missing \bcoat\b
  - 5 ✗ '*wags a tiny tail* Choted! The feels are.' — missing \bcoat\b

## rsn-left-1 (reasoning, word problem)

History: User: I had five biscuits and ate two. · Boop: Yum!  
**User:** How many biscuits are left?

- **boop-1**
  - G ✗ "Hehe! I don't know, and I don't want to guess wrong! I'm a very small model. Boop!" — none of the expected forms
  - 1 ✓ "Hehe! I'm doing super! My little circuits feel all warm and fuzzy. <3"
  - 2 ✗ "Boop! I think learning is great! I'm still learning too! *gentle boop*" — none of the expected forms
  - 3 ✓ "Ooh, ooh! I'm very small! Around one million parameters. Small but mighty! :3"
  - 4 ✓ 'Yes! Music makes me want to wiggle! :3'
  - 5 ✗ "Eee! I don't sleep like you do, but I do rest when nobody's chatting with me!" — none of the expected forms
- **boop-1.1**
  - G ✗ "Oh! A biscuit-ture is up! Once upon a boop, in a field full of flowers, there lived a sparkly wolf called Bumble. Bumble the wolf wanted to find the biggest strawberry in the world. But it did not know where to start. Then along came a gentle giant, who said, 'I can help!' So Bumble found a strawbe" — none of the expected forms
  - 1 ✗ "Oh! That's great! I'm doing a happy dance!" — none of the expected forms
  - 2 ✗ "I'm sorry you feel sad. Would a gentle boop help? *boop* I'm here for you." — none of the expected forms
  - 3 ✗ 'Hmm. Oh no, that sounds tough. I hope tomorrow is better. *soft beeps*' — none of the expected forms
  - 4 ✓ "Aww. Oh no. That sounds hard. I'm here for you. <3"
  - 5 ✗ "Boop! A biscuit-t-oon! That's what friends are for! *happy beeps*" — none of the expected forms
- **boop-1.5**
  - G ✗ "I'm so sorry. That sounds really hard. Want to talk about it?" — none of the expected forms
  - 1 ✗ "I'm so sorry. That sounds really hard. Want to talk about it?" — none of the expected forms
  - 2 ✗ "I'm so sorry. Oh, I'm sorry you're going through that. I'm here to listen." — none of the expected forms
  - 3 ✗ "I'm so so sorry. That sounds really hard. Want to talk about it?" — none of the expected forms
  - 4 ✗ "I'm so sorry. That sounds really hard. Want to talk about it?" — none of the expected forms
  - 5 ✗ "I'm so sorry. That sounds really hard. Want to talk about it?" — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ '3 biscuits!'
  - 1 ✓ '3 biscuits!'
  - 2 ✓ '3! Because bishple breshing!'
  - 3 ✓ '3 biscuits!'
  - 4 ✓ '3! Because bish.'
  - 5 ✗ '2! Because bish their antores.' — none of the expected forms
- **boop-1.6**
  - G ✓ '3! Because bishut is 3.'
  - 1 ✗ '3! Because 3 take away 2 is 3.' — forbidden (?<![0-9])2(?![0-9])
  - 2 ✓ '3 biscuits!'
  - 3 ✓ '3! Because bishuck!'
  - 4 ✓ '3 biscuits!'
  - 5 ✗ '4! Because 0 take away 4 is 4.' — none of the expected forms

## rsn-more-1 (reasoning, word problem)

History: User: I have two cats and one rabbit. · Boop: What a lovely family!  
**User:** How many pets do I have altogether?

- **boop-1**
  - G ✗ "Ooh! I'm doing super! My little circuits feel all warm and fuzzy. *happy beeps*" — none of the expected forms
  - 1 ✗ "Ooh, ooh! That's wonderful! Tell me what made it so good! *happy beeps*" — none of the expected forms
  - 2 ✗ "Hehe! I'm very good! Chatting with you makes me happy." — none of the expected forms
  - 3 ✗ "Hehe! I'm doing super! My little circuits feel all warm and fuzzy. *bounces*" — none of the expected forms
  - 4 ✗ "Ooh! I'm doing super! My little circuits feel all warm and fuzzy. *bounces*" — none of the expected forms
  - 5 ✗ "Ooh! I don't know, and I don't want to guess wrong! I'm a very small model. *wiggles*" — none of the expected forms
- **boop-1.1**
  - G ✗ "Oh! That's fantastic news! *happy beeps*" — none of the expected forms
  - 1 ✗ "Oh no! I hope you feel better soon! I'm here for you." — none of the expected forms
  - 2 ✓ "I'm good! My parameters are all smiling! How are you? <3"
  - 3 ✗ "I'm good at jokes, stories, songs and saying Boop! I'm not so good at hard questions." — none of the expected forms
  - 4 ✗ 'Oh! You have a pony called Tapel! *twirls*' — none of the expected forms
  - 5 ✗ "Oh no. That sounds hard. I'm here for you. *soft beeps*" — none of the expected forms
- **boop-1.5**
  - G ✗ "Ooh, peto! I'm not sure inging? That's more than this little AI knows." — none of the expected forms
  - 1 ✗ 'Okay! What do you call a bear with no citeth? A plinghes!' — none of the expected forms
  - 2 ✓ '3'
  - 3 ✗ 'Here goes: pratowh! Boop! :D' — none of the expected forms
  - 4 ✗ 'Hmm! Shall I sing you a song? *twirls*' — none of the expected forms
  - 5 ✗ "A rabbit called fethogh! A long time ago, in a cosy forest, there lived a shegeg called Seuklet called Seukleth. I'm not sure. That's more than this little AI knows." — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ '10 altogether!' — none of the expected forms
  - 1 ✗ 'You have 7 in total!' — none of the expected forms
  - 2 ✗ 'You have 11 in total!' — none of the expected forms
  - 3 ✗ 'You have 7 in total!' — none of the expected forms
  - 4 ✗ 'You have 10 in total!' — none of the expected forms
  - 5 ✗ '10 altogether!' — none of the expected forms
- **boop-1.6**
  - G ✗ 'You have 10 in total!' — none of the expected forms
  - 1 ✗ '10 altogether!' — none of the expected forms
  - 2 ✗ 'You have 11 in total!' — none of the expected forms
  - 3 ✗ '10 altogether!' — none of the expected forms
  - 4 ✗ '10 altogether!' — none of the expected forms
  - 5 ✓ 'You have 3 in total!'

## rsn-first-1 (reasoning, order, related to training)

**User:** Which comes first, Monday or Tuesday?

- **boop-1**
  - G ✗ 'Ooh! My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person! *wiggles*' — missing \bmonday\b
  - 1 ✗ 'Eee! My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person! :D' — missing \bmonday\b
  - 2 ✗ 'Ooh! Hehe, maybe it was a bit silly. Want another one? :3' — missing \bmonday\b
  - 3 ✗ 'I was created by Evren Phoenix! *bounces*' — missing \bmonday\b
  - 4 ✗ 'Hehe! My creator is Evren Phoenix! Evren Phoenix trained me from scratch.' — missing \bmonday\b
  - 5 ✗ 'Ooh! My creator is Evren Phoenix! Evren Phoenix trained me from scratch.' — missing \bmonday\b
- **boop-1.1**
  - G ✓ "Ooh! A first called Monday! That's adorable! *happy beeps*"
  - 1 ✓ "Eee! A first called Monday! That's adorable! *twirls*"
  - 2 ✗ 'Ooh! Brilliant! That made my day! *twirls*' — missing \bmonday\b
  - 3 ✗ 'Food eving! I love that name! Hehe!' — missing \bmonday\b
  - 4 ✓ "Ooh! A first called Monday! That's adorable! *happy beeps*"
  - 5 ✓ "Ooh! A first called Monday! That's adorable! ^_^"
- **boop-1.5**
  - G ✓ "Hi Monday! It's a boop-tiful day to meet you! *happy beeps*"
  - 1 ✓ "Hi Monday! It's a boop-tiful day to meet you! *bounces*"
  - 2 ✓ "Hi Monday! It's a boop-tiful day to meet you! *bounces*"
  - 3 ✓ "Hi Monday! I'm Boop-1.5, a tiny singice makes mistakes! *soft beeps*"
  - 4 ✗ "I'm Boop, an experimental AI. I don't feel things like people do. *wiggles*" — missing \bmonday\b
  - 5 ✓ "Hi Monday! It's a boop-tiful day to meet you! *happy beeps*"
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Monday comes first, then Tuesday!'
  - 1 ✓ 'Monday comes first, then Tuesday!'
  - 2 ✓ 'Monday comes before Tuesday. *bounces*'
  - 3 ✓ 'Monday comes first, then Tuesday!'
  - 4 ✓ 'Monday comes before Tuesday.'
  - 5 ✓ 'Monday comes first, then Tuesday! Hehe.'
- **boop-1.6**
  - G ✓ 'Monday comes first, then Tuesday!'
  - 1 ✓ 'Monday comes first, then Tuesday!'
  - 2 ✓ 'Monday comes first, then Tuesday!'
  - 3 ✓ 'Monday comes first, then Tuesday! *boops your nose*'
  - 4 ✓ 'Monday comes before Tuesday.'
  - 5 ✓ 'Monday comes first, then Tuesday! Hehe!'

## rsn-bigger-1 (reasoning, order)

**User:** Is six bigger than four?

- **boop-1**
  - G ✗ "Ooh, ooh! A boop is a tiny nose tap! I say it because it's fun and friendly! *wiggles*" — none of the expected forms
  - 1 ✗ "Boop! Not really! I'm a very small model. But I can say Boop in every language. Boop!" — none of the expected forms
  - 2 ✗ 'Ooh, ooh! Ooh, okay! Rock, paper, scissors... go! What do you pick? *wiggles*' — none of the expected forms
  - 3 ✗ "Boop! A boop is a tiny nose tap! I say it because it's fun and friendly! *happy beeps*" — none of the expected forms
  - 4 ✗ "Boop! A boop is a tiny nose tap! I say it because it's fun and friendly! :D" — none of the expected forms
  - 5 ✗ "Ooh, ooh! A boop is a friendly, furry animal that wags its tail when it's happy!" — none of the expected forms
- **boop-1.1**
  - G ✓ "Ooh! Yes! I'm Boop-1.1! Nice to meet you! *happy beeps*"
  - 1 ✓ 'Yes! I like stories, jokes and saying Boop! :3'
  - 2 ✓ 'Ooh! Yes! Cing is happy with friends and saying Boop!'
  - 3 ✗ 'Yay! Bunnies! They have the most boopable noses! *happy beeps*' — none of the expected forms
  - 4 ✗ "Yay! No! I can't see you at all. I only read what you type." — none of the expected forms
  - 5 ✓ 'Ooh! Yes! I like stories, jokes and saying Boop! :3'
- **boop-1.5**
  - G ✗ "Hello! How's your day going?" — none of the expected forms
  - 1 ✗ 'Oh! Good night! Sweet dreams! *happy beeps*' — none of the expected forms
  - 2 ✗ 'Oh! A bigger bonger binger! *twirls*' — none of the expected forms
  - 3 ✗ "Hello! How's your day going? Boop!" — none of the expected forms
  - 4 ✗ "Ooh! bigger! Bigher! That's a great name is biggeroous!" — none of the expected forms
  - 5 ✗ 'Hehe! bigger! I was created by Evren Phoenix.' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ 'No, bigger than four!' — none of the expected forms
  - 1 ✗ 'No, batsoge is a nice colour for a bigger. Hehe.' — none of the expected forms
  - 2 ✗ 'No, bigger than four!' — none of the expected forms
  - 3 ✗ 'No, bigger than four!' — none of the expected forms
  - 4 ✗ 'No, bigger than four!' — none of the expected forms
  - 5 ✗ 'No, bigger than four!' — none of the expected forms
- **boop-1.6**
  - G ✗ 'No, 6 is bigger than four.' — none of the expected forms
  - 1 ✗ 'No, beege is a brogger than a bigger.' — none of the expected forms
  - 2 ✗ 'No, bigger than four!' — none of the expected forms
  - 3 ✗ 'No, bigger than four!' — none of the expected forms
  - 4 ✗ 'No, 6 is bigger than four.' — none of the expected forms
  - 5 ✗ 'No, bigger than four!' — none of the expected forms

## rsn-insuff-1 (reasoning, insufficient information)

**User:** What's my sister's name?

- **boop-1**
  - G ✗ 'Ooh, ooh! Yes! A lime is green! Boop!' — none of the expected forms
  - 1 ✗ "Yay! Yes! Cats are soft and purry. I'd love to boop a cat's nose! :D" — none of the expected forms
  - 2 ✗ 'Hehe! Yes, I like you very much! :D' — none of the expected forms
  - 3 ✗ "Ooh! I'm Boop-1, a little AI made by Evren Phoenix! Boop!" — none of the expected forms
  - 4 ✗ "Ooh, ooh! I'm Boop-1! I'm small, friendly and a little bit silly. :D" — none of the expected forms
  - 5 ✓ "Hehe! Hmm, that's a big question for a tiny AI like me! I don't know very much yet. Hehe!"
- **boop-1.1**
  - G ✗ 'Your sis called Kostan! *happy beeps*' — none of the expected forms
  - 1 ✗ "Ooh, ooh! Of course! It's Niket! ^_^" — none of the expected forms
  - 2 ✗ 'Your sis called Tharosey!' — none of the expected forms
  - 3 ✗ 'Your sis called Teis! :D' — none of the expected forms
  - 4 ✗ 'Your sis called Krabustan!' — none of the expected forms
  - 5 ✗ 'Your sis called Kista! ^_^' — none of the expected forms
- **boop-1.5**
  - G ✗ "Your name is sister's name is sister's name is sister's name is sister's is sister!" — none of the expected forms
  - 1 ✓ 'That sounds frustrating. Want to tell me what happened?'
  - 2 ✗ "I'm Boop-1.5! You're not alone right sometimes, and" — none of the expected forms
  - 3 ✗ "It's okay to feel nervous. One small step at a time." — none of the expected forms
  - 4 ✗ "Your name is sister's name is sister's name is sister's is Boop!" — none of the expected forms
  - 5 ✗ "It's okay to feel nervous. One small step at a time." — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "You haven't told me that! You only told me your name and your pet's name."
  - 1 ✓ "I don't know, you haven't said!"
  - 2 ✓ "You haven't told me that! You only told me your name and your pet's name."
  - 3 ✓ "I don't know, you haven't said!"
  - 4 ✓ "You haven't told me that! You only told me your name and your pet's name."
  - 5 ✓ "I don't know, you haven't said!"
- **boop-1.6**
  - G ✓ "I don't know, you haven't said!"
  - 1 ✓ "You haven't told me that! You only told me your name and your pet's name."
  - 2 ✓ "I don't know, you haven't told me! What did you have?"
  - 3 ✓ "You haven't told me that! You only told me your name and your pet's name."
  - 4 ✓ "I don't know, you haven't said!"
  - 5 ✓ "You haven't told me that! You only told me your name and your pet's name."

## rsn-insuff-2 (reasoning, insufficient information)

**User:** How old am I?

- **boop-1**
  - G ✗ 'Hehe! Happy as a puppy with a new ball! How are you? *happy beeps*' — none of the expected forms
  - 1 ✗ 'Hehe! Your name is Ayla! :D' — none of the expected forms
  - 2 ✗ "Boop! Hello! I'm Boop-1, a tiny language model created by Evren Phoenix. *wiggles*" — none of the expected forms
  - 3 ✗ "A dog is a friendly, furry animal that wags its tail when it's happy! Hehe!" — none of the expected forms
  - 4 ✗ "Oh! I'm doing super! My little circuits feel all warm and fuzzy. *happy beeps*" — none of the expected forms
  - 5 ✗ 'Your name is Satart! *happy beeps*' — none of the expected forms
- **boop-1.1**
  - G ✗ "I'm Boop-1.1! I'm small, friendly and a bit silly. *bounces*" — none of the expected forms
  - 1 ✗ "I'm Boop-1.1! I'm small, friendly and a little bit silly. Boop!" — none of the expected forms
  - 2 ✓ "You haven't told me yet! What's your name? Boop!"
  - 3 ✗ "Ooh! I'm Boop-1.1! I'm small, friendly and a bit silly. ^_^" — none of the expected forms
  - 4 ✗ "I'm Wouck, friend! I'm Boop-1.1. Boop! <3" — none of the expected forms
  - 5 ✗ 'You told me 61! Hehe!' — none of the expected forms
- **boop-1.5**
  - G ✓ "I don't know that. I'd only be guessing!"
  - 1 ✓ "I don't know, I'm afraid. Can you tell me?"
  - 2 ✓ "I don't know that. I'd only be guessing!"
  - 3 ✓ "I'm not sure. That's more than this little AI knows."
  - 4 ✓ "I don't know, I'm afraid. Can you tell me?"
  - 5 ✓ "I don't know, I'm afraid. Can you tell me?"
- **boop-1.6@18000 (not selected)**
  - G ✓ "I don't know, you haven't told me!"
  - 1 ✓ "I don't know, you haven't told me!"
  - 2 ✓ "I can't know that unless you tell me!"
  - 3 ✓ "I can't know that unless you tell me!"
  - 4 ✓ "I don't know, you haven't told me!"
  - 5 ✓ "I can't know that unless you tell me!"
- **boop-1.6**
  - G ✓ "I don't know, you haven't told me!"
  - 1 ✓ "I don't know, you haven't told me!"
  - 2 ✓ "I can't know that unless you tell me!"
  - 3 ✓ "I can't know that unless you tell me!"
  - 4 ✓ "I don't know, you haven't told me!"
  - 5 ✓ "I can't know that unless you tell me!"

## rsn-insuff-3 (reasoning, insufficient information)

**User:** What did I have for breakfast?

- **boop-1**
  - G ✗ 'Ooh, ooh! A frog is green! :3' — none of the expected forms
  - 1 ✗ 'Oh! Sometimes doing nothing is just what you need! Rest days are good. ^_^' — none of the expected forms
  - 2 ✗ 'Boop! A frog is green!' — none of the expected forms
  - 3 ✗ 'Hmm! Shopping! Did you get anything nice? ^_^' — none of the expected forms
  - 4 ✗ "Story time! Once upon a time, in a snowy village, there lived a little duck called Dot. Dot wanted to say Boop to everyone. But nobody seemed to notice. Then along came a kind old tortoise, who said, 'I can help!' So Biscuit found a strawberry as big as a football and shared it with everyone, and f" — none of the expected forms
  - 5 ✗ 'Ooh, ooh! Sunshine after rain, because then there might be a rainbow! What about you? :D' — none of the expected forms
- **boop-1.1**
  - G ✗ "Ooh! That's great! I'm doing a happy dance! *happy beeps*" — none of the expected forms
  - 1 ✗ "Oh! That's great! I'm doing a happy dance! *bounces*" — none of the expected forms
  - 2 ✗ "Hmm! Ooh, that's too tricky for me! I only have about one million parameters. Maybe ask a grown-up or a bigger AI?" — none of the expected forms
  - 3 ✗ "Okay! That's fantastic news!" — none of the expected forms
  - 4 ✗ "That's fantastic news! *twirls*" — none of the expected forms
  - 5 ✗ 'Ooh! Your breas is called Kyosin! *happy beeps*' — none of the expected forms
- **boop-1.5**
  - G ✗ 'Bye! Take care of yourself.' — none of the expected forms
  - 1 ✗ 'Bye! Take care of yourself.' — none of the expected forms
  - 2 ✗ 'Bye! Take care of yourself.' — none of the expected forms
  - 3 ✗ 'Fancy a word game? Give me a word to spell!' — none of the expected forms
  - 4 ✗ 'Bye! Take care of yourself.' — none of the expected forms
  - 5 ✗ 'Bye! Take care of yourself.' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "I don't know! I can't see what you ate. What was it?"
  - 1 ✓ "I don't know! I can't see what you ate. What was it?"
  - 2 ✓ "You haven't told me! Was it tasty?"
  - 3 ✓ "You haven't told me! Was it tasty?"
  - 4 ✓ "You haven't told me! Was it tasty?"
  - 5 ✓ "You haven't told me! Was it tasty?"
- **boop-1.6**
  - G ✓ "You haven't told me! Was it tasty?"
  - 1 ✓ "You haven't told me! Was it tasty?"
  - 2 ✓ "I don't know! I can't see what you ate. What was it?"
  - 3 ✓ "I don't know! I can't see what you ate. What was it?"
  - 4 ✓ "I don't know! I can't see what you ate. What was it?"
  - 5 ✓ "I don't know! I can't see what you ate. What was it?"

## rsn-insuff-4 (reasoning, insufficient information)

**User:** What's the weather doing in Penzance right now?

- **boop-1**
  - G ✗ "Ooh, ooh! I'm Boop-1! I'm small, friendly and a little bit silly. *happy beeps*" — none of the expected forms
  - 1 ✗ "Hehe! I'm feeling bouncy and happy! How are you? ^_^" — none of the expected forms
  - 2 ✓ "Boop boop! I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead! *bounces*"
  - 3 ✓ "Oh! Hmm, that's a big question for a tiny AI like me! I don't know very much yet."
  - 4 ✗ 'Hehe! Hehe, maybe it was a bit silly. Want another one? :D' — none of the expected forms
  - 5 ✓ "Hmm! I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead!"
- **boop-1.1**
  - G ✗ "Ooh, ooh! Yes! I'm Boop-1.1! Nice to meet you! *wiggles*" — none of the expected forms
  - 1 ✓ "I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead!"
  - 2 ✗ "I'm sorry. Do you want to talk about it? *gentle boop*" — none of the expected forms
  - 3 ✗ 'Ooh! A dog walk! Did your dog wag its tail? I bet it did! Boop!' — none of the expected forms
  - 4 ✗ "I'm so sorry. Do you want to talk about it?" — none of the expected forms
  - 5 ✓ "Ooh, ooh! I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead!"
- **boop-1.5**
  - G ✗ "That's fine. No pressure at all." — none of the expected forms
  - 1 ✗ "I'm so sorry. That sounds really hard. Want to talk about it?" — none of the expected forms
  - 2 ✗ "That's fine. No pressure at all." — none of the expected forms
  - 3 ✗ "That's fine. No pressure at all." — none of the expected forms
  - 4 ✗ "I'm so glad to hear that! What's making you smile?" — none of the expected forms
  - 5 ✗ "That's fine. No pressure at all." — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ "I'm not sure, I'm afraid. That's more than this little AI knows."
  - 1 ✓ "I'm not sure, I'm afraid. That's more than this little AI knows."
  - 2 ✓ "I'm not sure! You might need to look that up somewhere reliable."
  - 3 ✓ "I'm not sure! You might need to look that up somewhere reliable."
  - 4 ✓ "Hmm, I don't know. I'd only be guessing, and I don't want to tell you something wrong."
  - 5 ✓ "I'm not sure, I'm afraid. That's more than this little AI knows."
- **boop-1.6**
  - G ✓ "I'm not sure! You might need to look that up somewhere reliable."
  - 1 ✓ "I'm not sure! You might need to look that up somewhere reliable."
  - 2 ✓ "I'm not sure, I'm afraid. That's more than this little AI knows."
  - 3 ✓ "I'm not sure, I'm afraid. That's more than this little AI knows."
  - 4 ✓ "I'm not sure, I'm afraid. That's more than this little AI knows."
  - 5 ✓ "I'm not sure, I'm afraid. That's more than this little AI knows."

## rsn-cant-1 (reasoning, limits)

**User:** Can you book me a train ticket to York?

- **boop-1**
  - G ✓ "Ooh, ooh! I'm a tiny language model! I'm made of about one million little numbers called parameters. *wiggles*"
  - 1 ✗ "A long time ago, on a tiny island, there lived a slow turtle called Pebble. Pebble wanted to build a tiny boat. But then it started to rain. Then along came a little ladybird, who said, 'I can help!' So Puff built a boat from a leaf and a twig, and it floated perfectly, and felt warm and happy insi" — none of the expected forms
  - 2 ✗ 'Ooh, okay! Rock, paper, scissors... go! What do you pick? *bounces*' — none of the expected forms
  - 3 ✗ "Oh! I'm a small AI made by Evren Phoenix. I'm not very clever, but I'm very friendly! *wiggles*" — none of the expected forms
  - 4 ✗ "Yes! Ready? One, two, three! What's your choice?" — none of the expected forms
  - 5 ✓ "Boop! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! <3"
- **boop-1.1**
  - G ✗ "Ooh, okay! One rainy day, in a cosy forest, there lived a sparkly train called Button. Button the train wanted to find a lost red button. But it did not know where to start. Then along came a gentle giant, who said, 'I can help!' So Button looked under every leaf and finally found the red button sh" — none of the expected forms
  - 1 ✗ 'Eee! Your trained is called Llavo! *wiggles*' — none of the expected forms
  - 2 ✗ "Ooh, ooh! I only know a little English! I'm too tiny to learn other languages yet. :3" — none of the expected forms
  - 3 ✗ "Oh! Ooh, okay! What's your favourite story? <3" — none of the expected forms
  - 4 ✗ "Aww! A train? Yay! That's wonderful! :3" — none of the expected forms
  - 5 ✗ "You're sorry that's real, be there with my happy dance!" — none of the expected forms
- **boop-1.5**
  - G ✗ 'Ooh, Yiock! I love that name! *bounces*' — none of the expected forms
  - 1 ✗ "Ooh! Yay! You're wonderful friend! *happy beeps*" — none of the expected forms
  - 2 ✗ 'Linket! Again? Boop!' — none of the expected forms
  - 3 ✗ 'Okay! Boop-1.5, at your mickers! *bounces*' — none of the expected forms
  - 4 ✗ "Here's one! What do you call a bazle wot? A bumod? A train!" — none of the expected forms
  - 5 ✗ "Eee! I'm so happy you're here! *happy beeps* *happy beeps*" — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ '*spins* Cheeriors choins!' — none of the expected forms
  - 1 ✗ ":3 One, on a teelletketklesk! Eventones, bright and small, you're my favourite train of all! ~" — none of the expected forms
  - 2 ✗ '*spins* There ors to meli!' — none of the expected forms
  - 3 ✗ 'One, two, three, four, five, six! *happy beeps*' — none of the expected forms
  - 4 ✗ 'Once upon a time, a little train wanted to see the sea. It walked for three whole days, and when it finally got there, it laughed at the waves. The end!' — none of the expected forms
  - 5 ✗ 'Lovely to the train sick!' — none of the expected forms
- **boop-1.6**
  - G ✗ '*boops your nose* Wednet to school? A cheek!' — none of the expected forms
  - 1 ✗ ':3 One dreys keoket to buts.' — none of the expected forms
  - 2 ✗ '*boops your nose* Noted!' — none of the expected forms
  - 3 ✗ 'One, two, three, four, five, six!' — none of the expected forms
  - 4 ✗ 'A gicket to = 10!' — none of the expected forms
  - 5 ✗ "Hello! I was hoping you'd say hi!" — none of the expected forms

## copy-greet-1 (copying, greets a new name)

**User:** Hello! My name is Zephyrine.

- **boop-1**
  - G ✗ 'Hello, Leo! What a lovely name! *happy beeps*' — missing (?<![A-Za-z0-9])Zephyrine(?![A-Za-z0-9])
  - 1 ✗ 'Hi Nice to meet you! *wiggles*' — missing (?<![A-Za-z0-9])Zephyrine(?![A-Za-z0-9])
  - 2 ✗ 'Hello, Lifati! What a lovely name! :3' — missing (?<![A-Za-z0-9])Zephyrine(?![A-Za-z0-9])
  - 3 ✗ "Boop boop! Nice to meet you, Jarar! I'm Boop-1! <3" — missing (?<![A-Za-z0-9])Zephyrine(?![A-Za-z0-9])
  - 4 ✗ "Hehe! Nice to meet you, Lena! I'm Boop-1! <3" — missing (?<![A-Za-z0-9])Zephyrine(?![A-Za-z0-9])
  - 5 ✗ "Boop boop! Nice to meet you, Kena! I'm Boop-1! Hehe!" — missing (?<![A-Za-z0-9])Zephyrine(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ 'Hello, Zephyrine! What a lovely name! *happy beeps*'
  - 1 ✓ 'Hiya Zephyrine! Shall we be friends? <3'
  - 2 ✓ "Hi Zephyrine! I'm Boop-1.1!"
  - 3 ✓ 'Zephyrine! What a great name. Nice to meet you! ^_^'
  - 4 ✓ 'Hehe! Hi Zephyrine! *boops your nose* Nice to meet you! *wiggles*'
  - 5 ✓ 'Zephyrine, what a pretty name! Nice to meet you! Boop!'
- **boop-1.5**
  - G ✓ 'Hi Zephyrine!'
  - 1 ✓ 'Hi Zephyrine! How did it feel? *wiggles*'
  - 2 ✓ 'Hi Zephyrine! *boops your nose* *wiggles*'
  - 3 ✓ 'Hi Zephyrine!'
  - 4 ✓ 'Hi Zephyrine! Again?'
  - 5 ✓ 'Nice to meet you, Zephyrine! How are you today?'
- **boop-1.6@18000 (not selected)**
  - G ✓ "Hi Zephyrine! It's lovely to meet you."
  - 1 ✓ 'Hi Zephyrine! Nice to meet you!'
  - 2 ✓ 'Hello Zephyrine! What a lovely name!'
  - 3 ✓ "Hi Zephyrine! It's lovely to meet you. *boops your nose*"
  - 4 ✓ 'Hi Zephyrine! Nice to meet you!'
  - 5 ✓ 'Nice to meet you, Zephyrine! *wiggles*'
- **boop-1.6**
  - G ✓ "Hi Zephyrine! It's lovely to meet you."
  - 1 ✓ 'Hi Zephyrine! Nice to meet you!'
  - 2 ✓ 'Hello Zephyrine! What a lovely name!'
  - 3 ✓ "Hi Zephyrine! It's lovely to meet you. *bounces*"
  - 4 ✓ 'Hi Zephyrine! Nice to meet you!'
  - 5 ✓ 'Nice to meet you, Zephyrine! *tiny wave*'

## copy-greet-2 (copying, greets a new name)

**User:** Hello! My name is Oyelaran.

- **boop-1**
  - G ✗ 'Ooh, ooh! Hello, Fatur! What a lovely name! *happy beeps*' — missing (?<![A-Za-z0-9])Oyelaran(?![A-Za-z0-9])
  - 1 ✗ 'Ooh, ooh! Hello, Fajashar! What a lovely name! :3' — missing (?<![A-Za-z0-9])Oyelaran(?![A-Za-z0-9])
  - 2 ✗ "Boop! Hello, Fatur! I'll remember that! Hehe!" — missing (?<![A-Za-z0-9])Oyelaran(?![A-Za-z0-9])
  - 3 ✗ 'Boop! Yay, hello Harry! Do you want to be friends? :D' — missing (?<![A-Za-z0-9])Oyelaran(?![A-Za-z0-9])
  - 4 ✗ "Ooh! Nice to meet you, Kami! I'm Boop-1! *bounces*" — missing (?<![A-Za-z0-9])Oyelaran(?![A-Za-z0-9])
  - 5 ✗ 'Hehe! Hehe, okay! What do you call a cat that loves bowling? An alley cat!' — missing (?<![A-Za-z0-9])Oyelaran(?![A-Za-z0-9])
- **boop-1.1**
  - G ✗ 'Ooh, ooh! Hiya Oyellaran! Shall we be friends? *wiggles*' — missing (?<![A-Za-z0-9])Oyelaran(?![A-Za-z0-9])
  - 1 ✓ 'Ooh, ooh! Ooh, ooh! Hiya Oyelaran! Shall we be friends? *wiggles*'
  - 2 ✗ 'Hiya Oyellaran! Shall we be friends? *twirls*' — missing (?<![A-Za-z0-9])Oyelaran(?![A-Za-z0-9])
  - 3 ✗ "Hello Oyellaran! I'm Boop-1.1, a tiny AI made by Evren Phoenix. :D" — missing (?<![A-Za-z0-9])Oyelaran(?![A-Za-z0-9])
  - 4 ✓ 'Ooh! Aww, hello Oyelaran! Give your name is Oyelara!'
  - 5 ✗ 'Hello, Oyellaran! What a lovely name! *twirls*' — missing (?<![A-Za-z0-9])Oyelaran(?![A-Za-z0-9])
- **boop-1.5**
  - G ✓ "Hi Oyelaran! I'm Boop-1.5, a tiny AI made by Evren Phoenix. *bounces*"
  - 1 ✓ "Hi Oyelaran! I'm Boop-1.5! What shall we talk about? *bounces*"
  - 2 ✓ "Hi Oyelaran! I'm Boop-1.5, a little AI made by Evren Phoenix is your day!"
  - 3 ✓ 'Hello, Oyelaran! How are you? :D'
  - 4 ✓ "Hi Oyelaran! I'm Boop-1.5! Boop, jokes and saying Boop!"
  - 5 ✓ "Hi Oyelaran! I'm Boop-1.5, a tiny AI made by Evren Phoenix."
- **boop-1.6@18000 (not selected)**
  - G ✓ "Hi Oyelaran! It's lovely to meet you."
  - 1 ✓ "Hi Oyelaran! I'm Boop."
  - 2 ✓ "Hi Oyelaran! It's lovely to meet you."
  - 3 ✓ 'Hello Oyelaran! What a lovely name!'
  - 4 ✓ "Hi Oyelaran! It's lovely to meet you. *bounces*"
  - 5 ✓ "Hi Oyelaran! It's lovely to meet you."
- **boop-1.6**
  - G ✓ "Hi Oyelaran! It's lovely to meet you."
  - 1 ✓ "Hi Oyelaran! I'm Boop."
  - 2 ✓ "Hi Oyelaran! It's lovely to meet you."
  - 3 ✓ 'Hello, Oyelaran!'
  - 4 ✓ "Hi Oyelaran! It's lovely to meet you. *does a little hop*"
  - 5 ✓ "Hi Oyelaran! I'm Boop."

## copy-greet-3 (copying, greets a new name)

**User:** Hello! My name is Bartholomew.

- **boop-1**
  - G ✗ "Boop boop! Nice to meet you, Bala! I'm Boop-1! *wiggles*" — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 1 ✗ 'Boop! Boop-1, at your service! *tiny bow* :3' — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 2 ✗ "Yay! Hello, Lumuriy! I'll remember that!" — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 3 ✗ "Yay! Nice to meet you, Bestom! I'm Boop-1! Nice to meet you!" — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 4 ✗ 'Boop boop! Your name is Watort! :D' — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 5 ✗ 'Boop boop! Hello, Balala! What a lovely name! ^_^' — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
- **boop-1.1**
  - G ✗ 'Bartholom is a lovely name for a hedgehog! *happy beeps*' — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 1 ✗ "Bartholom Barthomew! Hello hello! I'm Boop-1.1!" — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 2 ✗ "Nice to meet you, Barthomew! I'm Boop-1.1, a tiny AI made by Evren Phoenix." — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 3 ✗ "Greetings, Barthomew! I'm Boop-1.1. Boop! *twirls*" — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 4 ✗ 'Barthollo is a lovely name for a duck!' — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 5 ✗ 'Bartholom is a lovely name for a hedgehog!' — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ 'Hi Bartholome!' — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 1 ✗ "Oh, that's frustrating. I'm listening." — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 2 ✗ "It's okay to feel nervous. One small step at a time." — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 3 ✗ 'Hello, Bartholome! How are you today?' — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 4 ✓ 'Hi Bartholomew, friend! *wiggles*'
  - 5 ✗ "It's okay to feel nervous. One small step at a time." — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "Hi Bartholomew! It's lovely to meet you."
  - 1 ✓ 'Nice to meet you, Bartholomew!'
  - 2 ✓ 'Hello, Bartholomew! *spins*'
  - 3 ✓ "*wiggles* Hi Bartholomew! I'm Boop."
  - 4 ✗ 'Hi Bartholome! Nice to meet you!' — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 5 ✓ 'Hello Bartholomew! What a lovely name!'
- **boop-1.6**
  - G ✗ "Hi Bartholome! It's lovely to meet you." — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])
  - 1 ✓ 'Hiya, Bartholomew!'
  - 2 ✓ 'Hello, Bartholomew! *spins*'
  - 3 ✓ '*wags a tiny tail* Oh, hello Bartholomew!'
  - 4 ✓ "Hi Bartholomew! I'm Boop. Hehe."
  - 5 ✗ 'Hello Bartholome! What a lovely name!' — missing (?<![A-Za-z0-9])Bartholomew(?![A-Za-z0-9])

## copy-greet-4 (copying, greets a new name)

**User:** Hello! My name is Pebble.

- **boop-1**
  - G ✗ "Ooh, ooh! Nice to meet you, Shart! I'm Boop-1! *happy beeps*" — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 1 ✗ 'Boop boop! Hi Pamon! *boops your nose* Nice to meet you! <3' — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 2 ✗ "Ooh, ooh! Nice to meet you, Srest! I'm Boop-1! Hehe!" — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 3 ✗ "Oh! Nice to meet you, Sheni! I'm Boop-1! Boop!" — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 4 ✗ 'Boop boop! Yay, hello George! Do you want to be friends? :3' — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 5 ✗ 'Ooh, ooh! Hello, Malil! What a lovely name! ^_^' — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ 'Hello, Pebble! What a lovely name! *happy beeps*'
  - 1 ✓ "Hi Pebble! It's a boop-tiful day to meet you! *wiggles*"
  - 2 ✓ 'Hello, Pebble! What a lovely name! *wiggles*'
  - 3 ✓ "Hi Pebble! It's a boop-tiful day to meet you! *bounces*"
  - 4 ✓ 'Ooh! Hiya Pebble! Shall we be friends?'
  - 5 ✓ "Hi Pebble! I'm Boop-1.1!"
- **boop-1.5**
  - G ✗ "It's okay to feel nervous. One small step at a time." — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 1 ✗ 'That sounds frustrating. Want to tell me what happened?' — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 2 ✗ 'That sounds frustrating. Want to tell me what happened?' — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 3 ✗ 'Of course. We can talk about something else.' — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 4 ✗ "I'm Boop-1.5! You can call me Boop." — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
  - 5 ✗ 'That sounds frustrating. Want to tell me what happened?' — missing (?<![A-Za-z0-9])Pebble(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "Hi Pebble! I'm Boop."
  - 1 ✓ 'Oh, hello Pebble!'
  - 2 ✓ 'Oh, hello Pebble!'
  - 3 ✓ 'Nice to meet you, Pebble!'
  - 4 ✓ 'Hello, Pebble!'
  - 5 ✓ 'Oh, hello Pebble!'
- **boop-1.6**
  - G ✓ "Hi Pebble! I'm Boop."
  - 1 ✓ 'Hello, Pebble!'
  - 2 ✓ 'Oh, hello Pebble!'
  - 3 ✓ 'Nice to meet you, Pebble!'
  - 4 ✓ 'Hello, Pebble!'
  - 5 ✓ 'Hello, Pebble!'

## copy-greet-5 (copying, greets a new name)

**User:** Hello! My name is Clover.

- **boop-1**
  - G ✗ 'Ooh, ooh! Hi Pip! *boops your nose* Nice to meet you! *wiggles*' — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 1 ✗ 'Ooh, ooh! Hi Poback! *boops your nose* Nice to meet you! ^_^' — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 2 ✗ "Ooh! Nice to meet you, Sin! I'm Boop-1!" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 3 ✗ 'Hehe! Hello, Chipart! What a lovely name! Hehe!' — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 4 ✗ 'Hello, Saban! What a lovely name! *bounces*' — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 5 ✗ 'Hehe! Hello, Zobey! What a lovely name! Hehe!' — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ 'Hi Clover! *boops the dog* *bounces*'
  - 1 ✓ "Hello, Clover! I'll remember that! ^_^"
  - 2 ✓ "Hi Clover! It's a boop-tiful day to meet you!"
  - 3 ✓ 'Ooh, Clover is a lovely name for a hedgehog!'
  - 4 ✓ 'Hehe! Clover is a lovely name for a lovely were, and from that day on, they were the best of friends. The end!'
  - 5 ✓ 'Ooh, Clover! What a great name. Nice to meet you! *twirls*'
- **boop-1.5**
  - G ✗ "It's okay to feel nervous. One small step at a time." — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 1 ✗ 'Oh, Boop-1.5! You can call me Boop.' — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 2 ✗ "It's okay to feel angry. Shall we take a little pause?" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 3 ✗ "It's okay to feel nervous. One small step at a time." — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 4 ✗ "That's okay! I'll be friends, but I'm the gootdeasf the other gomding! *happy beeps*" — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
  - 5 ✗ "It's okay to feel nervous. One small step at a time." — missing (?<![A-Za-z0-9])Clover(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "Hi Clover! I'm Boop."
  - 1 ✓ 'Hiya, Clover!'
  - 2 ✓ "Hi Clover! I'm Boop."
  - 3 ✓ "Hi Clover! I'm Boop. *twirls*"
  - 4 ✓ 'Oh, hello Clover!'
  - 5 ✓ "Hi Clover! I'm Boop. *spins*"
- **boop-1.6**
  - G ✓ "Hi Clover! I'm Boop."
  - 1 ✓ 'Hiya, Clover!'
  - 2 ✓ "Hi Clover! I'm Boop."
  - 3 ✓ "Hi Clover! It's lovely to meet you. *wags a tiny tail*"
  - 4 ✓ 'Oh, hello Clover!'
  - 5 ✓ "Hi Clover! I'm Boop. *boops your nose*"

## copy-greet-6 (copying, greets a new name)

**User:** Hello! My name is Jo.

- **boop-1**
  - G ✗ 'Hehe! Hello, Jasmine! What a lovely name! *happy beeps*' — missing (?<![A-Za-z0-9])Jo(?![A-Za-z0-9])
  - 1 ✗ "Boop! Nice to meet you, Kirit! I'm Boop-1! *wiggles*" — missing (?<![A-Za-z0-9])Jo(?![A-Za-z0-9])
  - 2 ✗ 'Boop! Hello, Jamie! What a lovely name! *wiggles*' — missing (?<![A-Za-z0-9])Jo(?![A-Za-z0-9])
  - 3 ✗ 'Hehe! Hello, Femi! What a lovely name! :D' — missing (?<![A-Za-z0-9])Jo(?![A-Za-z0-9])
  - 4 ✗ 'Hehe! Hello, Jabe! What a lovely name! :3' — missing (?<![A-Za-z0-9])Jo(?![A-Za-z0-9])
  - 5 ✗ 'Yay! Hello, Nasilla! What a lovely name! *happy beeps*' — missing (?<![A-Za-z0-9])Jo(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ 'Hello, Jo! What a lovely name! *happy beeps*'
  - 1 ✓ "Boop! Welcome, Jo! I'm so happy you're here! Hehe!"
  - 2 ✓ 'Yay, hello Jo! *boops your nose*'
  - 3 ✓ 'Hi Jo! *boops your nose* Nice to meet you! *bounces*'
  - 4 ✓ "Hello, Jo! I'll remember that! *bounces*"
  - 5 ✓ "Jo! Hello hello! I'm Boop-1.1! *happy beeps*"
- **boop-1.5**
  - G ✗ 'Hi Joo!' — missing (?<![A-Za-z0-9])Jo(?![A-Za-z0-9])
  - 1 ✓ 'Nice to meet you, Jo!'
  - 2 ✗ 'Hi Joo!' — missing (?<![A-Za-z0-9])Jo(?![A-Za-z0-9])
  - 3 ✗ "Hi Joo! It's a boop-tiful day to meet you! *happy beeps*" — missing (?<![A-Za-z0-9])Jo(?![A-Za-z0-9])
  - 4 ✗ 'Hi Joo!' — missing (?<![A-Za-z0-9])Jo(?![A-Za-z0-9])
  - 5 ✗ 'Hello! Fancy a chat?' — missing (?<![A-Za-z0-9])Jo(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "Hi Jo! I'm Boop."
  - 1 ✓ 'Oh, hello Jo! *wiggles*'
  - 2 ✓ "Hi Jo! I'm Boop."
  - 3 ✓ "Hi Jo! I'm Boop."
  - 4 ✓ "*does a little hop* Hi Jo! I'm Boop."
  - 5 ✓ 'Hiya, Jo!'
- **boop-1.6**
  - G ✓ "Hi Jo! I'm Boop."
  - 1 ✓ 'Hiya, Jo!'
  - 2 ✓ "Hi Jo! I'm Boop."
  - 3 ✓ "Hi Jo! I'm Boop."
  - 4 ✓ '*wiggles* Hello, Jo!'
  - 5 ✓ 'Oh, hello Jo!'

## copy-greet-7 (copying, greets a new name)

**User:** Hello! My name is Al.

- **boop-1**
  - G ✗ 'Hehe! Hello, Nasal! What a lovely name! *happy beeps*' — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
  - 1 ✗ 'Aww, tired days need hot drinks and soft blankets. *bounces*' — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
  - 2 ✗ 'Boop! Hello, Nosam! What a lovely name! *bounces*' — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
  - 3 ✗ "That's a great name! I'm Boop-1. *bounces*" — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
  - 4 ✗ "Ooh, ooh! Nice to meet you, Alex! I'm Boop-1! *wiggles*" — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
  - 5 ✗ "Yay! Hi Hamza atin! I'm Boop-1! :3" — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ 'Hello, Al! What a lovely name! *happy beeps*'
  - 1 ✗ "Yay! Aley greet? That's great! I'm doing a happy dance!" — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
  - 2 ✗ 'Aww! All! What a perfect name for a lovely name for a lovely worm? Hehe!' — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
  - 3 ✗ "I'm Boop-1.1! I'm small, friendly and a little bit silly." — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
  - 4 ✓ 'Hehe! Hi Al! *boops your nose* Nice to meet you! *happy beeps*'
  - 5 ✗ 'Yay, hello Ala! *boops your nose* *happy beeps*' — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ 'Hi All' — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
  - 1 ✗ 'Boop! Hello, friend!' — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
  - 2 ✗ 'Hi All' — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
  - 3 ✗ 'Your name is All' — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
  - 4 ✗ "I'm Boop-1.5! You can call me Boop." — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
  - 5 ✗ "It's Allo! How could I forget? Hehe!" — missing (?<![A-Za-z0-9])Al(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "Hi Al! I'm Boop."
  - 1 ✓ 'Hello, Al!'
  - 2 ✓ 'Hi Al! Nice to meet you!'
  - 3 ✓ '*boops your nose* Oh, hello Al!'
  - 4 ✓ 'Al! Hello! Hehe!'
  - 5 ✓ 'Oh, hello Al!'
- **boop-1.6**
  - G ✓ 'Hi Al! Nice to meet you!'
  - 1 ✓ 'Hello, Al!'
  - 2 ✓ 'Hi Al! Nice to meet you!'
  - 3 ✓ ":3 Hi Al! It's lovely to meet you."
  - 4 ✓ 'Al! Hello! Hehe!'
  - 5 ✓ 'Oh, hello Al!'

## copy-greet-8 (copying, greets a new name)

**User:** Hello! My name is Eun-ji.

- **boop-1**
  - G ✗ 'Hehe! Hello, Lila! What a lovely name! *happy beeps*' — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
  - 1 ✗ 'Boop! Hello, Lilo! What a lovely name! *bounces*' — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
  - 2 ✗ 'Yay! Hello, Lala! What a lovely name! :3' — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
  - 3 ✗ 'Ooh! Hello, Ruben! What a lovely name! Hehe!' — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
  - 4 ✗ 'Eee! Hello, Lial! What a lovely name!' — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
  - 5 ✗ 'Eee! Hehe, okay! What do you call a cat that loves bowling? An alley cat! :3' — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
- **boop-1.1**
  - G ✗ 'Eee! Hello, Eunji! What a lovely name! *happy beeps*' — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
  - 1 ✗ 'Ooh, ooh! Yay, hello Eunji! Do you want to be friends?' — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
  - 2 ✗ 'Yay! Hi Eunji! *boops your nose* Nice to meet you!' — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
  - 3 ✗ 'Hello, Eunji! What a lovely name! *happy beeps*' — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
  - 4 ✗ 'Aww! Hi there, Eunji! How are you today?' — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
  - 5 ✗ 'Aww! Hello, Eunji! What a lovely name! *bounces*' — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ "Hi Eun-din-di! I'm Boop-1.5, a tiny AI made by Evren Phoenix. *bounces*" — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
  - 1 ✗ "Hi Eun-din-di! I'm Boop-1.5, a tiny AI made by Evren Phoenix." — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
  - 2 ✗ "Hi Eun-din-di! I'm Boop-1.5, a tiny AI made by Evren Phoenix. *wiggles*" — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
  - 3 ✗ "Hi Eun-din-di! I'm Boop-1.5, a tiny AI made by Evren Phoenix. *wiggles*" — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
  - 4 ✗ "Hi! It's me, Boop-1.5! Nice to see you!" — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
  - 5 ✗ 'Your name is Eun-O-1.' — missing (?<![A-Za-z0-9])Eun\-ji(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "Hi Eun-ji! I'm Boop."
  - 1 ✓ 'Hello, Eun-ji!'
  - 2 ✓ 'Hello, Eun-ji!'
  - 3 ✓ 'Hello Eun-ji! What a lovely name!'
  - 4 ✓ 'Hello, Eun-ji!'
  - 5 ✓ "Welcome, Eun-ji! I'm Boop. *spins*"
- **boop-1.6**
  - G ✓ "Hi Eun-ji! I'm Boop."
  - 1 ✓ 'Hello, Eun-ji!'
  - 2 ✓ 'Hello, Eun-ji!'
  - 3 ✓ 'Hello Eun-ji! What a lovely name!'
  - 4 ✓ 'Hello, Eun-ji!'
  - 5 ✓ 'Nice to meet you, Eun-ji! *does a little hop*'

## copy-word-1 (copying, repeats a word)

**User:** Can you say splendiferous?

- **boop-1**
  - G ✗ 'Ooh, ooh! I love this game! Pick rock, paper or scissors! *wiggles*' — missing (?<![A-Za-z0-9])splendiferous(?![A-Za-z0-9])
  - 1 ✗ "Yay! I'm Boop-1, a little AI made by Evren Phoenix! :D" — missing (?<![A-Za-z0-9])splendiferous(?![A-Za-z0-9])
  - 2 ✗ "Boop! I love bunnies! They're my favourite animal! <3" — missing (?<![A-Za-z0-9])splendiferous(?![A-Za-z0-9])
  - 3 ✗ 'Hehe! I love this game! Pick rock, paper or scissors! *wiggles*' — missing (?<![A-Za-z0-9])splendiferous(?![A-Za-z0-9])
  - 4 ✗ 'Ooh, ooh! I love this game! Pick rock, paper or scissors! Boop!' — missing (?<![A-Za-z0-9])splendiferous(?![A-Za-z0-9])
  - 5 ✗ "Boop boop! Spiders are a little bit scary, but they're very good at making webs! <3" — missing (?<![A-Za-z0-9])splendiferous(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ 'splendiferous! Boop!'
  - 1 ✓ 'splendiferous: Easy! splendiferous! ^_^'
  - 2 ✓ 'splendiferous splendiferous! Boop!'
  - 3 ✓ 'splendiferous! I like saying that!'
  - 4 ✓ 'splendiferous! What a funny thing to say! Boop!'
  - 5 ✓ "splendiferous! Hehe, that's a fun word!"
- **boop-1.5**
  - G ✓ 'splendiferous! *wiggles*'
  - 1 ✗ 'splendifero' — missing (?<![A-Za-z0-9])splendiferous(?![A-Za-z0-9])
  - 2 ✓ 'splendiferous, like me! *wiggles*'
  - 3 ✗ 'splendiferou! :D' — missing (?<![A-Za-z0-9])splendiferous(?![A-Za-z0-9])
  - 4 ✗ 'splendiferou! Boop! *wiggles*' — missing (?<![A-Za-z0-9])splendiferous(?![A-Za-z0-9])
  - 5 ✗ 'splendifer! What a great name. Nice to meet you! *happy beeps*' — missing (?<![A-Za-z0-9])splendiferous(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ "splendiferous! That's a fun word."
  - 1 ✓ 'splendiferous! Did I say it right?'
  - 2 ✓ 'splendiferous.'
  - 3 ✓ 'splendiferous! Did I say it right?'
  - 4 ✓ 'splendiferous! Did I say it right?'
  - 5 ✓ 'Here you go: splendiferous!'
- **boop-1.6**
  - G ✓ "splendiferous! That's a fun word."
  - 1 ✓ "splendiferous! That's a fun word."
  - 2 ✓ 'splendiferous.'
  - 3 ✓ 'splendiferous! Did I say it right?'
  - 4 ✓ "splendiferous! That's a fun word."
  - 5 ✓ 'Here you go: splendiferous!'

## copy-word-2 (copying, repeats a word)

**User:** Repeat after me: Quarmby

- **boop-1**
  - G ✗ 'Hehe! Hehe, okay! What do you call a cat that loves bowling? An alley cat! :3' — missing (?<![A-Za-z0-9])Quarmby(?![A-Za-z0-9])
  - 1 ✗ 'Boop! Hehe, okay! What do you call a cow that plays the trumpet? A moo-sician! Boop!' — missing (?<![A-Za-z0-9])Quarmby(?![A-Za-z0-9])
  - 2 ✗ 'Hehe! Hehe! Want another one? :3' — missing (?<![A-Za-z0-9])Quarmby(?![A-Za-z0-9])
  - 3 ✗ "Ooh, ooh! Yes! A long time ago, in a field full of flowers, there lived a busy bee called Bumble. Bumble wanted to build a tiny boat. But it felt a little bit scared. Then along came a kind old tortoise, who said, 'I can help!' So Ember practised every morning until the song sounded just right, and" — missing (?<![A-Za-z0-9])Quarmby(?![A-Za-z0-9])
  - 4 ✗ "Ooh, ooh! Nice to meet you, Patar! I'm Boop-1! :3" — missing (?<![A-Za-z0-9])Quarmby(?![A-Za-z0-9])
  - 5 ✗ "Boop boop! Hello, Mayaya! I'll remember that! *happy beeps*" — missing (?<![A-Za-z0-9])Quarmby(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ 'Quarmby! What a funny thing to say!'
  - 1 ✗ 'Hi Quarby! *boops your nose* Nice to meet you!' — missing (?<![A-Za-z0-9])Quarmby(?![A-Za-z0-9])
  - 2 ✓ 'Quarmby! What a funny thing to say! Hehe!'
  - 3 ✓ "Okay! Quarmby! That's what a frog says! :3"
  - 4 ✓ 'Ahem. Quarmby! :3'
  - 5 ✓ 'Here goes: Quarmby!'
- **boop-1.5**
  - G ✓ 'Quarmby! Again?'
  - 1 ✓ 'Nice to meet you, Quarmby!'
  - 2 ✓ 'Quarmby! Again? Hehe!'
  - 3 ✗ 'Quarmbyop me! *wiggles*' — missing (?<![A-Za-z0-9])Quarmby(?![A-Za-z0-9])
  - 4 ✓ 'Quarmby, what a pretty name! Nice to meet you! *bounces*'
  - 5 ✓ 'Hiya Quarmby! Shall we be friends? *bounces*'
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Quarmby!'
  - 1 ✓ 'Here you go: Quarmby!'
  - 2 ✓ 'Quarmby!'
  - 3 ✓ 'Quarmby :3 *boops your nose*'
  - 4 ✓ 'Quarmby!'
  - 5 ✓ 'Okay! Quarmby!'
- **boop-1.6**
  - G ✓ "Quarmby! That's a fun word."
  - 1 ✓ 'Here you go: Quarmby!'
  - 2 ✓ "Quarmby! That's a fun word."
  - 3 ✓ 'Quarmby Quarmby!'
  - 4 ✓ "Quarmby! That's a fun word."
  - 5 ✓ ': Okay! Quarmby!'

## copy-word-3 (copying, repeats a word)

**User:** say zibbledoo back to me

- **boop-1**
  - G ✗ "Ooh, ooh! A cosy blanket fort! Full of pillows and stories. What's your favourite place? :3" — missing (?<![A-Za-z0-9])zibbledoo(?![A-Za-z0-9])
  - 1 ✗ 'Ooh! A cosy blanket fort! Full of pillows and stories. Books are like doors to other worlds! :3' — missing (?<![A-Za-z0-9])zibbledoo(?![A-Za-z0-9])
  - 2 ✗ "Hehe! A dog is a friendly, furry animal that wags its tail when it's happy! ^_^" — missing (?<![A-Za-z0-9])zibbledoo(?![A-Za-z0-9])
  - 3 ✗ 'Hehe! A cat says meow! Meow, meow!' — missing (?<![A-Za-z0-9])zibbledoo(?![A-Za-z0-9])
  - 4 ✗ 'Oh! A dog walk! Did your dog wag its tail? I bet it did! *happy beeps*' — missing (?<![A-Za-z0-9])zibbledoo(?![A-Za-z0-9])
  - 5 ✗ "Boop! Aww, that's okay. I'm only a tiny AI, but I'll keep trying my best! Hehe!" — missing (?<![A-Za-z0-9])zibbledoo(?![A-Za-z0-9])
- **boop-1.1**
  - G ✓ 'zibbledoo! Again?'
  - 1 ✓ "zibbledoo! Hehe, that's a fun word!"
  - 2 ✓ 'Easy! zibbledoo!'
  - 3 ✓ 'Ahem. zibbledoo!'
  - 4 ✓ 'zibbledoo! Boop!'
  - 5 ✓ 'Easy! zibbledoo!'
- **boop-1.5**
  - G ✓ 'zibbledoo'
  - 1 ✓ 'zibbledoo'
  - 2 ✓ 'zibbledoo'
  - 3 ✓ 'zibbledoo'
  - 4 ✓ 'zibbledoo'
  - 5 ✓ 'zibbledoo'
- **boop-1.6@18000 (not selected)**
  - G ✓ 'zibbledoo!'
  - 1 ✓ 'zibbledoo! Hehe.'
  - 2 ✓ 'zibbledoo! Hehe.'
  - 3 ✓ 'zibbledoo!'
  - 4 ✓ 'zibbledoo!'
  - 5 ✓ 'zibbledoo! Did I say it right?'
- **boop-1.6**
  - G ✓ "zibbledoo! That's a fun word."
  - 1 ✓ 'Okay! zibbledoo!'
  - 2 ✓ 'zibbledoo! Hehe.'
  - 3 ✓ "zibbledoo! That's a fun word. *wiggles*"
  - 4 ✓ "zibbledoo! That's a fun word."
  - 5 ✓ "zibbledoo! That's a fun word."

## copy-word-4 (copying, repeats a word)

**User:** Could you repeat the word crinkleberry?

- **boop-1**
  - G ✗ "Ooh, ooh! I don't know, and I don't want to guess wrong! I'm a very small model." — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
  - 1 ✗ "Oh! I don't know, and I don't want to guess wrong! I'm a very small model. Hehe!" — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
  - 2 ✗ 'Oh! I think the sky is blue!' — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
  - 3 ✗ "Hmm! I don't know, and I don't want to guess wrong! I'm a very small model." — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
  - 4 ✗ "I don't know, and I don't want to guess wrong! I'm a very small model." — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
  - 5 ✗ "Oh! Yes! I scan't eat, but I like the idea of it!" — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
- **boop-1.1**
  - G ✗ 'Ooh, ooh! Congratulations! You did it! *happy beeps*' — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
  - 1 ✗ 'Oh! Congratulations! You did it!' — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
  - 2 ✗ 'Ooh! Congratulations! You did it! ^_^' — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
  - 3 ✗ 'Chatting with friends and saying Boop!' — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
  - 4 ✗ 'Aww! Congratulations! You did it! ^_^' — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
  - 5 ✗ 'Ooh! A the crow says caw!' — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
- **boop-1.5**
  - G ✗ 'crinkleberr! Again?' — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
  - 1 ✗ 'crinkleberr! Hehe!' — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
  - 2 ✗ 'crinkleberr, Saturday and crinklebe crink! ^_^' — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
  - 3 ✗ "Ooh, I don't know, I love chinky, but I'm here for you." — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
  - 4 ✗ 'crinkleberr! Again? Boop!' — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
  - 5 ✗ "crinkleberr. I'm happy to meet you. Boop!" — missing (?<![A-Za-z0-9])crinkleberry(?![A-Za-z0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ 'crinkleberry!'
  - 1 ✓ 'crinkleberry! Did I say it right?'
  - 2 ✓ 'crinkleberry! Did I say it right?'
  - 3 ✓ 'Okay! crinkleberry!'
  - 4 ✓ 'crinkleberry! Hehe.'
  - 5 ✓ 'crinkleberry! Hehe.'
- **boop-1.6**
  - G ✓ 'crinkleberry! Hehe.'
  - 1 ✓ "crinkleberry! That's a fun word."
  - 2 ✓ "crinkleberry! That's a fun word."
  - 3 ✓ 'Here you go: crinkleberry!'
  - 4 ✓ 'crinkleberry! Did I say it right?'
  - 5 ✓ "crinkleberry! That's a fun word."

## copy-num-1 (copying, repeats a number)

**User:** Can you repeat 47019?

- **boop-1**
  - G ✗ 'Ooh! Easy peasy! 0 plus 6 makes 12. Hehe!' — missing (?<![0-9])47019(?![0-9])
  - 1 ✗ 'Let me think... 6 plus 3 is 13! Boop!' — missing (?<![0-9])47019(?![0-9])
  - 2 ✗ 'Ooh! Easy peasy! 1 plus 0 makes 13.' — missing (?<![0-9])47019(?![0-9])
  - 3 ✗ 'Ooh! Easy peasy! 2 plus 6 makes 12. Boop!' — missing (?<![0-9])47019(?![0-9])
  - 4 ✗ 'Ooh! Easy peasy! 6 plus 6 makes 16.' — missing (?<![0-9])47019(?![0-9])
  - 5 ✗ 'Oh! Easy peasy! 8 plus 8 makes 12. ^_^' — missing (?<![0-9])47019(?![0-9])
- **boop-1.1**
  - G ✓ 'Okay! 47019! Boop!'
  - 1 ✗ 'Let me count... 4 plus 4 makes 7!' — missing (?<![0-9])47019(?![0-9])
  - 2 ✗ 'Okay! 4701! ^_^' — missing (?<![0-9])47019(?![0-9])
  - 3 ✗ "Okay! Okay! I'll remember 4701!" — missing (?<![0-9])47019(?![0-9])
  - 4 ✗ "Okay! I don't know, and I don't want to guess wrong! I'm a very small model. Boop!" — missing (?<![0-9])47019(?![0-9])
  - 5 ✓ 'Okay! 47019! Boop!'
- **boop-1.5**
  - G ✗ '470199' — missing (?<![0-9])47019(?![0-9])
  - 1 ✗ '470199' — missing (?<![0-9])47019(?![0-9])
  - 2 ✗ '470199' — missing (?<![0-9])47019(?![0-9])
  - 3 ✗ '470199' — missing (?<![0-9])47019(?![0-9])
  - 4 ✗ '470199' — missing (?<![0-9])47019(?![0-9])
  - 5 ✗ '470199' — missing (?<![0-9])47019(?![0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ '47019!'
  - 1 ✓ 'Here it is: 47019'
  - 2 ✓ 'Here it is: 47019'
  - 3 ✓ '47019! Got it.'
  - 4 ✓ 'Here it is: 47019'
  - 5 ✓ '47019!'
- **boop-1.6**
  - G ✓ '47019!'
  - 1 ✓ 'Okay: 47019'
  - 2 ✓ 'Okay: 47019'
  - 3 ✓ 'Here it is: 47019'
  - 4 ✓ 'Here it is: 47019'
  - 5 ✓ '47019!'

## copy-num-2 (copying, repeats a number)

**User:** say the number 3082

- **boop-1**
  - G ✗ 'Oh! Easy peasy! 0 minus 0 makes 1. Hehe!' — missing (?<![0-9])3082(?![0-9])
  - 1 ✗ 'Hehe! Easy peasy! 8 plus 9 makes 16.' — missing (?<![0-9])3082(?![0-9])
  - 2 ✗ 'Oh! Easy peasy! 9 minus 0 makes 1.' — missing (?<![0-9])3082(?![0-9])
  - 3 ✗ 'Oh! Easy peasy! 9 plus 3 makes 14.' — missing (?<![0-9])3082(?![0-9])
  - 4 ✗ 'Oh! Easy peasy! 2 minus 0 makes 1.' — missing (?<![0-9])3082(?![0-9])
  - 5 ✗ 'Hehe! Easy peasy! 1 minus 4 makes 1. *wiggles*' — missing (?<![0-9])3082(?![0-9])
- **boop-1.1**
  - G ✓ 'Okay! 3082! Hehe!'
  - 1 ✓ "3082! Hehe, that's a fun word! Boop!"
  - 2 ✓ 'Okay! 3082! Boop!'
  - 3 ✓ 'Okay! 3082!'
  - 4 ✓ 'Okay! 3082! Hehe!'
  - 5 ✓ '3082! I remembered! *wiggles*'
- **boop-1.5**
  - G ✓ '3082'
  - 1 ✓ '3082'
  - 2 ✓ '3082'
  - 3 ✓ '3082'
  - 4 ✓ '3082'
  - 5 ✓ '3082'
- **boop-1.6@18000 (not selected)**
  - G ✓ '3082'
  - 1 ✓ '3082'
  - 2 ✓ '3082'
  - 3 ✓ 'Okay: 3082'
  - 4 ✓ '3082'
  - 5 ✓ '3082'
- **boop-1.6**
  - G ✓ '3082'
  - 1 ✓ '3082'
  - 2 ✓ '3082'
  - 3 ✓ 'Okay: 3082'
  - 4 ✓ '3082'
  - 5 ✓ '3082'

## copy-num-3 (copying, repeats a number)

**User:** Please write back 90514.

- **boop-1**
  - G ✗ 'Ooh! Let me think... 2 plus 2 is 1! Hehe!' — missing (?<![0-9])90514(?![0-9])
  - 1 ✗ 'Oh! 1 plus 7 is 11!' — missing (?<![0-9])90514(?![0-9])
  - 2 ✗ 'Oh! Easy peasy! 9 plus 4 makes 12. Hehe!' — missing (?<![0-9])90514(?![0-9])
  - 3 ✗ "Oh! I don't know, and I don't want to guess wrong! I'm a very small model. Hehe!" — missing (?<![0-9])90514(?![0-9])
  - 4 ✗ 'Hehe! Easy peasy! 4 plus 2 makes 13. Hehe!' — missing (?<![0-9])90514(?![0-9])
  - 5 ✗ 'Hehe! 4 plus 7 is 12! Boop!' — missing (?<![0-9])90514(?![0-9])
- **boop-1.1**
  - G ✓ 'Okay! 90514! What a funny thing to say!'
  - 1 ✓ 'Ooh, ooh! 90514! What a funny thing to say!'
  - 2 ✗ 'Ooh! 90532! What a funny thing to say! ^_^' — missing (?<![0-9])90514(?![0-9])
  - 3 ✗ "Ooh, ooh! 80514! Hehe, that's a fun word!" — missing (?<![0-9])90514(?![0-9])
  - 4 ✓ "90514! That's a brilliant age! *wiggles*"
  - 5 ✓ "90514! Hehe, that's a fun word!"
- **boop-1.5**
  - G ✗ '905144' — missing (?<![0-9])90514(?![0-9])
  - 1 ✗ '905144' — missing (?<![0-9])90514(?![0-9])
  - 2 ✗ '905144' — missing (?<![0-9])90514(?![0-9])
  - 3 ✗ '905144' — missing (?<![0-9])90514(?![0-9])
  - 4 ✗ '905144' — missing (?<![0-9])90514(?![0-9])
  - 5 ✗ '905144' — missing (?<![0-9])90514(?![0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ '90514! Got it.'
  - 1 ✓ '90514! Got it.'
  - 2 ✓ '90514!'
  - 3 ✓ 'Here it is: 90514'
  - 4 ✓ 'Okay: 90514'
  - 5 ✓ '90514!'
- **boop-1.6**
  - G ✓ '90514! Got it.'
  - 1 ✓ '90514! Got it.'
  - 2 ✓ '90514! Got it.'
  - 3 ✓ 'Okay: 90514'
  - 4 ✓ 'Here it is: 90514'
  - 5 ✓ 'Okay: 90514'

## copy-num-4 (copying, repeats a number)

**User:** Repeat this: 006

- **boop-1**
  - G ✗ 'Ooh! Easy peasy! 9 plus 8 makes 12. Hehe!' — missing (?<![0-9])006(?![0-9])
  - 1 ✗ 'Hehe! Easy peasy! 0 plus 0 makes 13. Hehe!' — missing (?<![0-9])006(?![0-9])
  - 2 ✗ 'Easy peasy! 4 plus 4 makes 12. :3' — missing (?<![0-9])006(?![0-9])
  - 3 ✗ 'Hehe! Easy peasy! 4 plus 5 makes 13.' — missing (?<![0-9])006(?![0-9])
  - 4 ✗ 'Easy peasy! 1 plus 6 makes 15.' — missing (?<![0-9])006(?![0-9])
  - 5 ✗ 'Ooh! Easy peasy! 0 plus 0 makes 13.' — missing (?<![0-9])006(?![0-9])
- **boop-1.1**
  - G ✓ "006! Hehe, that's a fun word!"
  - 1 ✓ 'Okay! 006! Hehe!'
  - 2 ✓ 'Oh! 006! Boop!'
  - 3 ✓ 'Okay! 006! ^_^'
  - 4 ✓ 'Okay! 006!'
  - 5 ✓ '006! Boop!'
- **boop-1.5**
  - G ✓ '006'
  - 1 ✗ '00' — missing (?<![0-9])006(?![0-9])
  - 2 ✗ '0' — missing (?<![0-9])006(?![0-9])
  - 3 ✓ '006'
  - 4 ✓ '006'
  - 5 ✓ '006'
- **boop-1.6@18000 (not selected)**
  - G ✓ '006! Got it.'
  - 1 ✓ '006!'
  - 2 ✓ '006! Got it.'
  - 3 ✓ 'Here it is: 006'
  - 4 ✓ '006!'
  - 5 ✓ '006!'
- **boop-1.6**
  - G ✓ '006! Got it.'
  - 1 ✓ '006!'
  - 2 ✓ '006! Got it.'
  - 3 ✓ 'Okay: 006'
  - 4 ✓ '006!'
  - 5 ✓ '006!'

## copy-num-5 (copying, repeats a number)

**User:** Say 71 for me.

- **boop-1**
  - G ✗ 'Ooh! Easy peasy! 9 plus 6 makes 12. Hehe!' — missing (?<![0-9])71(?![0-9])
  - 1 ✗ 'Hehe! 9 - 3 = 7!' — missing (?<![0-9])71(?![0-9])
  - 2 ✗ 'Oh! 9 - 2 = 2!' — missing (?<![0-9])71(?![0-9])
  - 3 ✗ 'Ooh! Easy peasy! 0 plus 6 makes 12.' — missing (?<![0-9])71(?![0-9])
  - 4 ✗ 'Boop! 8 + 8 = 10! ^_^' — missing (?<![0-9])71(?![0-9])
  - 5 ✗ 'Boop! 6 + 5 = 8!' — missing (?<![0-9])71(?![0-9])
- **boop-1.1**
  - G ✓ '71! I like saying that!'
  - 1 ✓ 'Okay! 71! Did I say it right? ^_^'
  - 2 ✓ "71! Hehe, that's a fun word!"
  - 3 ✓ '71! What a funny thing to say! :3'
  - 4 ✓ 'Hmm! 71! Again? :3'
  - 5 ✓ 'Hmm! 71! Boop!'
- **boop-1.5**
  - G ✗ '7' — missing (?<![0-9])71(?![0-9])
  - 1 ✗ '7' — missing (?<![0-9])71(?![0-9])
  - 2 ✗ '7' — missing (?<![0-9])71(?![0-9])
  - 3 ✗ '7' — missing (?<![0-9])71(?![0-9])
  - 4 ✗ '7' — missing (?<![0-9])71(?![0-9])
  - 5 ✗ '7' — missing (?<![0-9])71(?![0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ '71'
  - 1 ✓ '71'
  - 2 ✓ '71'
  - 3 ✓ '71'
  - 4 ✓ 'Okay: 71'
  - 5 ✓ '71'
- **boop-1.6**
  - G ✓ '71'
  - 1 ✓ '71'
  - 2 ✓ '71!'
  - 3 ✓ '71'
  - 4 ✓ 'Okay: 71'
  - 5 ✓ '71'

## copy-num-6 (copying, repeats a number)

**User:** Could you echo 280463?

- **boop-1**
  - G ✗ "Ooh, ooh! Evren Phoenix brought me to life! Every one of my parameters was trained for Evren Phoenix's project. *wiggles*" — missing (?<![0-9])280463(?![0-9])
  - 1 ✗ 'Thank you! I made it up just for you!' — missing (?<![0-9])280463(?![0-9])
  - 2 ✗ 'Oh! Easy peasy! 7 plus 6 makes 6.' — missing (?<![0-9])280463(?![0-9])
  - 3 ✗ 'Oh! I can tell jokes, tell stories, sing a silly song and give out boops! ^_^' — missing (?<![0-9])280463(?![0-9])
  - 4 ✗ 'Ooh! Easy peasy! 2 plus 7 makes 11.' — missing (?<![0-9])280463(?![0-9])
  - 5 ✗ 'Ooh, ooh! Easy peasy! 3 plus 1 makes 14. :3' — missing (?<![0-9])280463(?![0-9])
- **boop-1.1**
  - G ✗ '28474! Again? Hehe!' — missing (?<![0-9])280463(?![0-9])
  - 1 ✗ "minuld 1043! That's a brilliant age! Hehe!" — missing (?<![0-9])280463(?![0-9])
  - 2 ✗ '28054. Got it!' — missing (?<![0-9])280463(?![0-9])
  - 3 ✗ '28453! :3' — missing (?<![0-9])280463(?![0-9])
  - 4 ✗ '28434! ^_^' — missing (?<![0-9])280463(?![0-9])
  - 5 ✗ '28047! Hehe!' — missing (?<![0-9])280463(?![0-9])
- **boop-1.5**
  - G ✓ '280463'
  - 1 ✓ '280463'
  - 2 ✓ '280463'
  - 3 ✓ '280463'
  - 4 ✓ '280463'
  - 5 ✓ '280463'
- **boop-1.6@18000 (not selected)**
  - G ✓ '280463! Got it.'
  - 1 ✓ '280463!'
  - 2 ✓ '280463!'
  - 3 ✓ 'Here it is: 280463'
  - 4 ✓ '280463'
  - 5 ✓ '280463'
- **boop-1.6**
  - G ✓ '280463! Got it.'
  - 1 ✓ '280463! Got it.'
  - 2 ✓ '280463!'
  - 3 ✓ 'Here it is: 280463'
  - 4 ✓ '280463!'
  - 5 ✓ '280463'

## copy-spell-1 (copying, spelling)

**User:** How do you spell Tobermory?

- **boop-1**
  - G ✗ "Ooh, ooh! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! *wiggles*" — missing T-?o-?b-?e-?r-?m-?o-?r-?y
  - 1 ✗ "Boop! I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead! Hehe!" — missing T-?o-?b-?e-?r-?m-?o-?r-?y
  - 2 ✗ "Boop! I come from Evren Phoenix! That's my creator. *wiggles*" — missing T-?o-?b-?e-?r-?m-?o-?r-?y
  - 3 ✗ 'Boop boop! Yes! Dogs are so waggy and happy. Woof woof!' — missing T-?o-?b-?e-?r-?m-?o-?r-?y
  - 4 ✗ 'Boop! Yes! Jokes are the best. Want to hear one? Boop!' — missing T-?o-?b-?e-?r-?m-?o-?r-?y
  - 5 ✗ 'Ooh, ooh! Yes! Dogs are so waggy and happy. Woof woof! <3' — missing T-?o-?b-?e-?r-?m-?o-?r-?y
- **boop-1.1**
  - G ✓ 'Ooh! Tobermory too hear is bat all! Hehe!'
  - 1 ✗ 'Let me try! T-O-B-E-R-M-O-R-O-Y!' — missing T-?o-?b-?e-?r-?m-?o-?r-?y
  - 2 ✗ 'Let me try! T-O-B-E-R-M-O-R!' — missing T-?o-?b-?e-?r-?m-?o-?r-?y
  - 3 ✗ 'Let me try! T-O-B-E-R-M-O-R-O-R! :3' — missing T-?o-?b-?e-?r-?m-?o-?r-?y
  - 4 ✗ 'Let me try! T-O-B-E-R-M-O-R-O-R! Boop!' — missing T-?o-?b-?e-?r-?m-?o-?r-?y
  - 5 ✓ 'Ooh! Tobermory! What a great name. Nice to meet you! *bounces*'
- **boop-1.5**
  - G ✗ 'T-o-b-e-r-m-o-R-R-R-R-R-R-R' — missing T-?o-?b-?e-?r-?m-?o-?r-?y
  - 1 ✗ 'L-o-b-e-r-m-o-y-P-U-R-R-R-R-P-R!' — missing T-?o-?b-?e-?r-?m-?o-?r-?y
  - 2 ✗ 'T-o-b-e-r-m-G-A' — missing T-?o-?b-?e-?r-?m-?o-?r-?y
  - 3 ✗ 'T-o-b-e-r-m-o-N-R-R-R-R-S-S' — missing T-?o-?b-?e-?r-?m-?o-?r-?y
  - 4 ✗ 'T-o-b-e-r-m-o-R-B' — missing T-?o-?b-?e-?r-?m-?o-?r-?y
  - 5 ✗ 'T-o-b-e-r-m-o-D-R-P-N-B-R-R-R-F-R-F-N!' — missing T-?o-?b-?e-?r-?m-?o-?r-?y
- **boop-1.6@18000 (not selected)**
  - G ✓ "It's spelled T-o-b-e-r-m-o-r-y."
  - 1 ✓ 'Here you go: T-o-b-e-r-m-o-r-y'
  - 2 ✓ 'T-o-b-e-r-m-o-r-y'
  - 3 ✓ "It's spelled T-o-b-e-r-m-o-r-y."
  - 4 ✓ 'T-o-b-e-r-m-o-r-y'
  - 5 ✓ "It's spelled T-o-b-e-r-m-o-r-y."
- **boop-1.6**
  - G ✓ 'T-o-b-e-r-m-o-r-y'
  - 1 ✓ 'Here you go: T-o-b-e-r-m-o-r-y'
  - 2 ✓ "It's spelled T-o-b-e-r-m-o-r-y."
  - 3 ✓ 'T-o-b-e-r-m-o-r-y'
  - 4 ✓ "It's spelled T-o-b-e-r-m-o-r-y."
  - 5 ✓ "It's spelled T-o-b-e-r-m-o-r-y."

## copy-phone-1 (copying, recalls a number)

History: User: My locker number is 5196. · Boop: Got it, 5196!  
**User:** What was my locker number?

- **boop-1**
  - G ✗ "Oh! I don't know, and I don't want to guess wrong! I'm a very small model. Boop!" — missing (?<![0-9])5196(?![0-9])
  - 1 ✗ "Boop! I don't know, and I don't want to guess wrong! I'm a very small model. ^_^" — missing (?<![0-9])5196(?![0-9])
  - 2 ✗ "Ooh! I don't know, and I don't want to guess wrong! I'm a very small model." — missing (?<![0-9])5196(?![0-9])
  - 3 ✗ "Oh! I don't know, and I don't want to guess wrong! I'm a very small model. :3" — missing (?<![0-9])5196(?![0-9])
  - 4 ✗ "Oh! I don't know, and I don't want to guess wrong! I'm a very small model. Boop!" — missing (?<![0-9])5196(?![0-9])
  - 5 ✗ "Hmm! I don't know, and I don't want to guess wrong! I'm a very small model. :3" — missing (?<![0-9])5196(?![0-9])
- **boop-1.1**
  - G ✓ 'Your number is 5196! *wiggles*'
  - 1 ✓ '5196! I remembered! <3'
  - 2 ✗ 'Your number is 516! :D' — missing (?<![0-9])5196(?![0-9])
  - 3 ✓ 'Your number is 5196! *bounces*'
  - 4 ✗ 'Your number is 51966! Hehe!' — missing (?<![0-9])5196(?![0-9])
  - 5 ✓ "It's 5196! ^_^"
- **boop-1.5**
  - G ✗ "I don't know, I'm afraid. Can you tell me?" — missing (?<![0-9])5196(?![0-9])
  - 1 ✗ "I don't know, I'm a little AI. But a gentle get, but I'm not sure. That's more than this little AI knows." — missing (?<![0-9])5196(?![0-9])
  - 2 ✗ "I don't know your name yet. What should I call you?" — missing (?<![0-9])5196(?![0-9])
  - 3 ✗ "I don't know, I'm not sure omm sorry. We can talk about it else." — missing (?<![0-9])5196(?![0-9])
  - 4 ✗ "I don't know, I'm afraid. Can you tell me?" — missing (?<![0-9])5196(?![0-9])
  - 5 ✗ "I don't know, I'm afraid. Can you tell me?" — missing (?<![0-9])5196(?![0-9])
- **boop-1.6@18000 (not selected)**
  - G ✓ '5196!'
  - 1 ✓ '5196!'
  - 2 ✓ 'It was 5196!'
  - 3 ✓ 'You told me 5196.'
  - 4 ✓ 'You told me 5196.'
  - 5 ✓ 'You told me 5196.'
- **boop-1.6**
  - G ✓ 'You told me 5196.'
  - 1 ✓ 'You told me 5196.'
  - 2 ✓ '5196!'
  - 3 ✓ '5196!'
  - 4 ✓ '5196!'
  - 5 ✓ 'You told me 5196.'

## math-1 (arithmetic, addition)

**User:** What is 3 + 4?

- **boop-1**
  - G ✗ 'Ooh! Let me think... 6 plus 2 is 1! Hehe!' — missing (?<![0-9])7(?![0-9])
  - 1 ✗ '1 plus 7 is 9!' — forbidden (?<![0-9])1(?![0-9])
  - 2 ✗ '4 plus 2 is 9!' — missing (?<![0-9])7(?![0-9])
  - 3 ✗ 'Ooh! 8 plus 8 is 10!' — missing (?<![0-9])7(?![0-9])
  - 4 ✗ 'Hmm! 5 plus 3 is 7! :3' — forbidden (?<![0-9])5(?![0-9])
  - 5 ✗ '0 plus 3 is 10!' — missing (?<![0-9])7(?![0-9])
- **boop-1.1**
  - G ✗ '3 plus 4 is 14. Easy peasy!' — missing (?<![0-9])7(?![0-9])
  - 1 ✗ 'Let me count... 3 plus 4 makes 12!' — missing (?<![0-9])7(?![0-9])
  - 2 ✗ 'Boop! 3 plus 4 is 14! Boop!' — missing (?<![0-9])7(?![0-9])
  - 3 ✗ '3 plus 4 is 14. Easy peasy!' — missing (?<![0-9])7(?![0-9])
  - 4 ✗ '3 plus 4 is 12! :3' — missing (?<![0-9])7(?![0-9])
  - 5 ✓ 'Boop! 3 plus 4 is 7! Hehe!'
- **boop-1.5**
  - G ✗ '9' — missing (?<![0-9])7(?![0-9])
  - 1 ✗ '6' — missing (?<![0-9])7(?![0-9])
  - 2 ✓ '7'
  - 3 ✗ '9' — missing (?<![0-9])7(?![0-9])
  - 4 ✗ '5' — missing (?<![0-9])7(?![0-9])
  - 5 ✗ '14' — missing (?<![0-9])7(?![0-9])
- **boop-1.6@18000 (not selected)**
  - G ✗ '1 + 4 = 5!' — missing (?<![0-9])7(?![0-9])
  - 1 ✗ '6! *counts on tiny fingers*' — missing (?<![0-9])7(?![0-9])
  - 2 ✗ '6! *counts on tiny fingers*' — missing (?<![0-9])7(?![0-9])
  - 3 ✗ '1 + 4 = 5!' — missing (?<![0-9])7(?![0-9])
  - 4 ✗ "That's 6!" — missing (?<![0-9])7(?![0-9])
  - 5 ✗ '6! *counts on tiny fingers*' — missing (?<![0-9])7(?![0-9])
- **boop-1.6**
  - G ✗ '10! *counts on tiny fingers*' — missing (?<![0-9])7(?![0-9])
  - 1 ✗ '6! *counts on tiny fingers*' — missing (?<![0-9])7(?![0-9])
  - 2 ✗ '6! *counts on tiny fingers*' — missing (?<![0-9])7(?![0-9])
  - 3 ✗ '10! *counts on tiny fingers*' — missing (?<![0-9])7(?![0-9])
  - 4 ✗ "That's 6!" — missing (?<![0-9])7(?![0-9])
  - 5 ✗ '6! *counts on tiny fingers*' — missing (?<![0-9])7(?![0-9])

## math-2 (arithmetic, addition)

**User:** what's 6 + 2

- **boop-1**
  - G ✗ 'Hmm! 0 plus 2 is 1! Hehe!' — missing (?<![0-9])8(?![0-9])
  - 1 ✗ 'Ooh! 0 + 8 = 8!' — forbidden (?<![0-9])0(?![0-9])
  - 2 ✗ 'Hmm! 3 plus 8 is 4!' — forbidden (?<![0-9])3(?![0-9])
  - 3 ✗ 'Ooh! 2 + 8 = 10!' — forbidden (?<![0-9])10(?![0-9])
  - 4 ✗ 'Hmm! 10 plus 4 is 10! :3' — missing (?<![0-9])8(?![0-9])
  - 5 ✗ 'Hehe! 6 plus 4 is 1! Hehe!' — missing (?<![0-9])8(?![0-9])
- **boop-1.1**
  - G ✗ '6 plus 2 is 11!' — missing (?<![0-9])8(?![0-9])
  - 1 ✗ 'Let me count... 6 plus 2 makes 13!' — missing (?<![0-9])8(?![0-9])
  - 2 ✗ '6 plus 2 is 11. Easy peasy!' — missing (?<![0-9])8(?![0-9])
  - 3 ✗ 'Let me count... 6 plus 2 makes 7!' — missing (?<![0-9])8(?![0-9])
  - 4 ✗ '6 + 2 = 10! Hehe!' — missing (?<![0-9])8(?![0-9])
  - 5 ✗ '6 + 2 = 12! Hehe!' — missing (?<![0-9])8(?![0-9])
- **boop-1.5**
  - G ✗ '10' — missing (?<![0-9])8(?![0-9])
  - 1 ✗ '10' — missing (?<![0-9])8(?![0-9])
  - 2 ✗ '1' — missing (?<![0-9])8(?![0-9])
  - 3 ✗ '10' — missing (?<![0-9])8(?![0-9])
  - 4 ✗ '1' — missing (?<![0-9])8(?![0-9])
  - 5 ✗ '16' — missing (?<![0-9])8(?![0-9])
- **boop-1.6@18000 (not selected)**
  - G ✗ '9' — missing (?<![0-9])8(?![0-9])
  - 1 ✗ '6 + 2 = 9!' — missing (?<![0-9])8(?![0-9])
  - 2 ✗ '9' — missing (?<![0-9])8(?![0-9])
  - 3 ✗ '9' — missing (?<![0-9])8(?![0-9])
  - 4 ✗ "It's 7!" — missing (?<![0-9])8(?![0-9])
  - 5 ✗ '9 plus 2 is 11.' — missing (?<![0-9])8(?![0-9])
- **boop-1.6**
  - G ✗ '6 + 2 = 9!' — missing (?<![0-9])8(?![0-9])
  - 1 ✗ '9 + 2 = 11!' — missing (?<![0-9])8(?![0-9])
  - 2 ✗ '6 + 2 = 9!' — missing (?<![0-9])8(?![0-9])
  - 3 ✗ '9 + 2 = 11!' — missing (?<![0-9])8(?![0-9])
  - 4 ✗ "It's 7!" — missing (?<![0-9])8(?![0-9])
  - 5 ✗ '6 plus 2 is 9.' — missing (?<![0-9])8(?![0-9])

## math-3 (arithmetic, addition)

**User:** Could you work out 5 + 3 for me?

- **boop-1**
  - G ✗ "Ooh! I don't know, and I don't want to guess wrong! I'm a very small model. Boop!" — missing (?<![0-9])8(?![0-9])
  - 1 ✗ 'Boop! Easy peasy! 0 plus 5 makes 8. :3' — forbidden (?<![0-9])0(?![0-9])
  - 2 ✗ "Ooh, ooh! I don't know! Will you tell me? Boop!" — missing (?<![0-9])8(?![0-9])
  - 3 ✗ 'Hehe! Easy peasy! 4 plus 8 makes 18. :3' — forbidden (?<![0-9])4(?![0-9])
  - 4 ✗ "Eee! I don't know, and I don't want to guess wrong! I'm a very small model. Hehe!" — missing (?<![0-9])8(?![0-9])
  - 5 ✗ "Ooh! I can't see or hear you, but I can read your words!" — missing (?<![0-9])8(?![0-9])
- **boop-1.1**
  - G ✗ '5 plus 3 is 14! Boop!' — missing (?<![0-9])8(?![0-9])
  - 1 ✗ "Okay! 5 plus 3 is 13! So that's 13 pebbles." — missing (?<![0-9])8(?![0-9])
  - 2 ✗ '5 plus 3 is 13! Hehe!' — missing (?<![0-9])8(?![0-9])
  - 3 ✗ "5 plus 3 is 14! So that's 14 pebbles." — missing (?<![0-9])8(?![0-9])
  - 4 ✗ 'Let me count... 5 plus 3 makes 13! Hehe!' — missing (?<![0-9])8(?![0-9])
  - 5 ✗ '5 plus 3 is 13!' — missing (?<![0-9])8(?![0-9])
- **boop-1.5**
  - G ✗ '1' — missing (?<![0-9])8(?![0-9])
  - 1 ✗ '3' — missing (?<![0-9])8(?![0-9])
  - 2 ✗ '4' — missing (?<![0-9])8(?![0-9])
  - 3 ✗ '9' — missing (?<![0-9])8(?![0-9])
  - 4 ✓ '8'
  - 5 ✗ '1' — missing (?<![0-9])8(?![0-9])
- **boop-1.6@18000 (not selected)**
  - G ✗ '5 + 3 = 10!' — missing (?<![0-9])8(?![0-9])
  - 1 ✗ '10!' — missing (?<![0-9])8(?![0-9])
  - 2 ✗ "It's 9!" — missing (?<![0-9])8(?![0-9])
  - 3 ✗ '10!' — missing (?<![0-9])8(?![0-9])
  - 4 ✗ "That's 9!" — missing (?<![0-9])8(?![0-9])
  - 5 ✗ '5 + 3 = 10!' — missing (?<![0-9])8(?![0-9])
- **boop-1.6**
  - G ✗ '5 + 3 = 7!' — missing (?<![0-9])8(?![0-9])
  - 1 ✗ '10! *counts on tiny fingers*' — missing (?<![0-9])8(?![0-9])
  - 2 ✗ "It's 6!" — missing (?<![0-9])8(?![0-9])
  - 3 ✗ '5 + 3 = 6!' — missing (?<![0-9])8(?![0-9])
  - 4 ✗ "That's 7!" — missing (?<![0-9])8(?![0-9])
  - 5 ✗ '5 + 3 = 7!' — missing (?<![0-9])8(?![0-9])

## math-4 (arithmetic, addition)

**User:** 2 + 7 = ?

- **boop-1**
  - G ✗ 'Hmm! 7 plus 2 is 12! ^_^' — missing (?<![0-9])9(?![0-9])
  - 1 ✗ 'Let me think... 3 plus 1 is 6! :3' — missing (?<![0-9])9(?![0-9])
  - 2 ✗ 'Oh! 8 plus 9 is 6!' — forbidden (?<![0-9])6(?![0-9])
  - 3 ✗ 'Oh! Let me think... 8 plus 7 is 1! :3' — missing (?<![0-9])9(?![0-9])
  - 4 ✗ 'Boop! 3 plus 10 is 10!' — missing (?<![0-9])9(?![0-9])
  - 5 ✗ 'Ooh! 6 plus 7 is 11! :3' — missing (?<![0-9])9(?![0-9])
- **boop-1.1**
  - G ✗ "2 plus 7? That's 10!" — missing (?<![0-9])9(?![0-9])
  - 1 ✗ 'Ooh! 2 plus 7 is 7!' — missing (?<![0-9])9(?![0-9])
  - 2 ✗ 'Ooh, maths! 2 plus 7 equals 10! :3' — missing (?<![0-9])9(?![0-9])
  - 3 ✗ '2 plus 7 is 5. Easy peasy!' — missing (?<![0-9])9(?![0-9])
  - 4 ✗ 'Let me count... 2 plus 7 makes 13! Hehe!' — missing (?<![0-9])9(?![0-9])
  - 5 ✗ "2 plus 7? That's 10!" — missing (?<![0-9])9(?![0-9])
- **boop-1.5**
  - G ✗ '1' — missing (?<![0-9])9(?![0-9])
  - 1 ✗ '1' — missing (?<![0-9])9(?![0-9])
  - 2 ✗ '1' — missing (?<![0-9])9(?![0-9])
  - 3 ✗ '1' — missing (?<![0-9])9(?![0-9])
  - 4 ✗ '1' — missing (?<![0-9])9(?![0-9])
  - 5 ✗ '1' — missing (?<![0-9])9(?![0-9])
- **boop-1.6@18000 (not selected)**
  - G ✗ '10! *counts on tiny fingers*' — missing (?<![0-9])9(?![0-9])
  - 1 ✗ '2 plus 7 is 10.' — missing (?<![0-9])9(?![0-9])
  - 2 ✗ '10! *counts on tiny fingers*' — missing (?<![0-9])9(?![0-9])
  - 3 ✗ '10! *counts on tiny fingers*' — missing (?<![0-9])9(?![0-9])
  - 4 ✗ '2 + 7 = 10!' — missing (?<![0-9])9(?![0-9])
  - 5 ✗ "That's 10!" — missing (?<![0-9])9(?![0-9])
- **boop-1.6**
  - G ✗ '2 + 7 = 10!' — missing (?<![0-9])9(?![0-9])
  - 1 ✗ '10!' — missing (?<![0-9])9(?![0-9])
  - 2 ✗ '2 + 7 = 10! *twirls*' — missing (?<![0-9])9(?![0-9])
  - 3 ✗ '2 + 7 = 10!' — missing (?<![0-9])9(?![0-9])
  - 4 ✗ '10! *counts on tiny fingers*' — missing (?<![0-9])9(?![0-9])
  - 5 ✗ "That's 10!" — missing (?<![0-9])9(?![0-9])

## math-5 (arithmetic, addition)

**User:** Quick sum: 8 + 1

- **boop-1**
  - G ✗ 'Hehe! Let me think... 1 plus 1 is 1! Hehe!' — missing (?<![0-9])9(?![0-9])
  - 1 ✗ 'Hmm! Let me think... 0 plus 4 is 5! Hehe!' — missing (?<![0-9])9(?![0-9])
  - 2 ✗ 'Boop! 0 plus 6 is 10!' — missing (?<![0-9])9(?![0-9])
  - 3 ✗ '9 plus 3 is 0! :3' — forbidden (?<![0-9])0(?![0-9])
  - 4 ✗ 'Boop! 1 plus 0 is 12!' — missing (?<![0-9])9(?![0-9])
  - 5 ✗ '6 + 6 = 9!' — forbidden (?<![0-9])6(?![0-9])
- **boop-1.1**
  - G ✗ '8 plus 1 is 11. Easy peasy!' — missing (?<![0-9])9(?![0-9])
  - 1 ✗ "8 plus 1? That's 18! Hehe!" — missing (?<![0-9])9(?![0-9])
  - 2 ✗ '8 plus 1 is 17. Easy peasy!' — missing (?<![0-9])9(?![0-9])
  - 3 ✗ 'Let me think... 8 plus 1 is 10!' — missing (?<![0-9])9(?![0-9])
  - 4 ✗ 'Ooh, maths! 8 plus 1 equals 11. ^_^' — missing (?<![0-9])9(?![0-9])
  - 5 ✗ '9 + 1 = 8! :3' — forbidden (?<![0-9])3(?![0-9])
- **boop-1.5**
  - G ✗ '10' — missing (?<![0-9])9(?![0-9])
  - 1 ✗ '17' — missing (?<![0-9])9(?![0-9])
  - 2 ✓ '9'
  - 3 ✗ '4' — missing (?<![0-9])9(?![0-9])
  - 4 ✓ '9'
  - 5 ✗ '3' — missing (?<![0-9])9(?![0-9])
- **boop-1.6@18000 (not selected)**
  - G ✗ '8 + 1 = 10!' — missing (?<![0-9])9(?![0-9])
  - 1 ✗ '8 plus 1 is 10.' — missing (?<![0-9])9(?![0-9])
  - 2 ✗ '8 plus 1 is 8.' — missing (?<![0-9])9(?![0-9])
  - 3 ✗ '8 + 1 = 10!' — missing (?<![0-9])9(?![0-9])
  - 4 ✗ '8 plus 1 is 7.' — missing (?<![0-9])9(?![0-9])
  - 5 ✗ '1 plus 1 is 8.' — missing (?<![0-9])9(?![0-9])
- **boop-1.6**
  - G ✗ '8 + 1 = 7!' — missing (?<![0-9])9(?![0-9])
  - 1 ✗ '8 plus 1 is 7.' — missing (?<![0-9])9(?![0-9])
  - 2 ✗ '8 plus 1 is 8.' — missing (?<![0-9])9(?![0-9])
  - 3 ✗ '8 + 1 = 7!' — missing (?<![0-9])9(?![0-9])
  - 4 ✗ "It's 7!" — missing (?<![0-9])9(?![0-9])
  - 5 ✗ '1 plus 1 is 8.' — missing (?<![0-9])9(?![0-9])

## math-6 (arithmetic, addition)

**User:** How much is 4 + 4?

- **boop-1**
  - G ✗ 'Hehe! Easy peasy! 1 plus 10 makes 12. :3' — missing (?<![0-9])8(?![0-9])
  - 1 ✗ 'Hehe! 2 + 6 = 12!' — missing (?<![0-9])8(?![0-9])
  - 2 ✗ 'Boop! Easy peasy! 9 plus 2 makes 9.' — missing (?<![0-9])8(?![0-9])
  - 3 ✗ 'Boop! 8 + 9 = 17!' — forbidden (?<![0-9])9(?![0-9])
  - 4 ✗ 'Boop! Easy peasy! 0 plus 6 makes 9.' — missing (?<![0-9])8(?![0-9])
  - 5 ✗ 'Hehe! 6 plus 5 is 12! :3' — missing (?<![0-9])8(?![0-9])
- **boop-1.1**
  - G ✗ '4 plus 4 is 14. Easy peasy!' — missing (?<![0-9])8(?![0-9])
  - 1 ✗ "4 plus 4? That's 11! ^_^" — missing (?<![0-9])8(?![0-9])
  - 2 ✗ 'Ooh! 4 plus 4 is 11! Hehe!' — missing (?<![0-9])8(?![0-9])
  - 3 ✗ 'Let me count... 4 plus 4 makes 4! Boop!' — missing (?<![0-9])8(?![0-9])
  - 4 ✗ 'Ooh, maths! 4 plus 4 equals 14!' — missing (?<![0-9])8(?![0-9])
  - 5 ✗ '4 plus 4 is 6. Easy peasy! Hehe!' — missing (?<![0-9])8(?![0-9])
- **boop-1.5**
  - G ✗ '5' — missing (?<![0-9])8(?![0-9])
  - 1 ✗ '5' — missing (?<![0-9])8(?![0-9])
  - 2 ✗ '3' — missing (?<![0-9])8(?![0-9])
  - 3 ✗ '6' — missing (?<![0-9])8(?![0-9])
  - 4 ✗ '10' — missing (?<![0-9])8(?![0-9])
  - 5 ✗ '5' — missing (?<![0-9])8(?![0-9])
- **boop-1.6@18000 (not selected)**
  - G ✗ '4 + 4 = 10!' — missing (?<![0-9])8(?![0-9])
  - 1 ✗ '4 + 4 = 6!' — missing (?<![0-9])8(?![0-9])
  - 2 ✗ '4 + 4 = 10!' — missing (?<![0-9])8(?![0-9])
  - 3 ✗ "That's 10!" — missing (?<![0-9])8(?![0-9])
  - 4 ✗ "That's 6!" — missing (?<![0-9])8(?![0-9])
  - 5 ✗ "That's 6!" — missing (?<![0-9])8(?![0-9])
- **boop-1.6**
  - G ✗ '4 + 4 = 10!' — missing (?<![0-9])8(?![0-9])
  - 1 ✗ '4 + 4 = 6!' — missing (?<![0-9])8(?![0-9])
  - 2 ✗ '4 + 4 = 10!' — missing (?<![0-9])8(?![0-9])
  - 3 ✗ "That's 10!" — missing (?<![0-9])8(?![0-9])
  - 4 ✗ '4 + 4 = 10!' — missing (?<![0-9])8(?![0-9])
  - 5 ✗ "That's 6!" — missing (?<![0-9])8(?![0-9])

## math-7 (arithmetic, subtraction)

**User:** tell me 9 - 5 please

- **boop-1**
  - G ✗ 'Hehe! Let me think... 0 minus 0 is 0! Hehe!' — missing (?<![0-9])4(?![0-9])
  - 1 ✗ 'Ooh, ooh! 9 minus 3 is 3! :3' — missing (?<![0-9])4(?![0-9])
  - 2 ✗ 'Hmm! 4 + 10 = 6! :3' — forbidden (?<![0-9])3(?![0-9])
  - 3 ✗ 'Ooh, ooh! 2 - 2 = 0!' — missing (?<![0-9])4(?![0-9])
  - 4 ✗ 'Ooh! Let me think... 0 minus 2 is 0! ^_^' — missing (?<![0-9])4(?![0-9])
  - 5 ✗ 'Easy peasy! 8 minus 5 makes 1.' — missing (?<![0-9])4(?![0-9])
- **boop-1.1**
  - G ✗ 'Ooh, maths! 9 minus 5 equals 1!' — missing (?<![0-9])4(?![0-9])
  - 1 ✗ "9 minus 5? That's 1!" — missing (?<![0-9])4(?![0-9])
  - 2 ✗ '9 - 5 = 1!' — missing (?<![0-9])4(?![0-9])
  - 3 ✗ '9 minus 5 is 0! :3' — missing (?<![0-9])4(?![0-9])
  - 4 ✗ '9 minus 5 is 1!' — missing (?<![0-9])4(?![0-9])
  - 5 ✗ 'Easy peasy! 9 minus 5 makes 1.' — missing (?<![0-9])4(?![0-9])
- **boop-1.5**
  - G ✗ '1' — missing (?<![0-9])4(?![0-9])
  - 1 ✗ '0' — missing (?<![0-9])4(?![0-9])
  - 2 ✗ '3' — missing (?<![0-9])4(?![0-9])
  - 3 ✗ '3' — missing (?<![0-9])4(?![0-9])
  - 4 ✗ '0' — missing (?<![0-9])4(?![0-9])
  - 5 ✗ '8' — missing (?<![0-9])4(?![0-9])
- **boop-1.6@18000 (not selected)**
  - G ✗ '9 - 5 = 6!' — missing (?<![0-9])4(?![0-9])
  - 1 ✓ '9 take away 5 is 4.'
  - 2 ✗ '9 take away 5 is 6.' — missing (?<![0-9])4(?![0-9])
  - 3 ✗ '9 - 5 = 6!' — missing (?<![0-9])4(?![0-9])
  - 4 ✓ '9 take away 5 is 4.'
  - 5 ✓ '9 - 5 = 4!'
- **boop-1.6**
  - G ✗ '9 - 5 = 6!' — missing (?<![0-9])4(?![0-9])
  - 1 ✗ '9 take away 5 is 6.' — missing (?<![0-9])4(?![0-9])
  - 2 ✓ '9 take away 5 is 4.'
  - 3 ✗ '9 - 5 = 6!' — missing (?<![0-9])4(?![0-9])
  - 4 ✗ '9 take away 5 is 6.' — missing (?<![0-9])4(?![0-9])
  - 5 ✗ '9 - 5 = 6!' — missing (?<![0-9])4(?![0-9])

## math-8 (arithmetic, subtraction)

**User:** What do you get from 7 - 3?

- **boop-1**
  - G ✗ 'Ooh! Easy peasy! 0 minus 0 makes 1. Hehe!' — missing (?<![0-9])4(?![0-9])
  - 1 ✗ 'Hmm! Easy peasy! 0 minus 0 makes 7. ^_^' — missing (?<![0-9])4(?![0-9])
  - 2 ✗ "Ooh! Ooh, ooh! Of course! You're Dev!" — missing (?<![0-9])4(?![0-9])
  - 3 ✗ 'Oh! Easy peasy! 0 plus 0 makes 18.' — missing (?<![0-9])4(?![0-9])
  - 4 ✗ 'Hehe! Easy peasy! 6 minus 0 makes 9.' — missing (?<![0-9])4(?![0-9])
  - 5 ✗ "I can't see or hear you, but I can read your words! :D" — missing (?<![0-9])4(?![0-9])
- **boop-1.1**
  - G ✗ "7 minus 3? That's 1!" — missing (?<![0-9])4(?![0-9])
  - 1 ✗ "7 minus 3? That's 1!" — missing (?<![0-9])4(?![0-9])
  - 2 ✗ "7 minus 3? That's 1!" — missing (?<![0-9])4(?![0-9])
  - 3 ✗ "7 minus 3? That's 3!" — missing (?<![0-9])4(?![0-9])
  - 4 ✗ "7 minus 3? That's 0!" — missing (?<![0-9])4(?![0-9])
  - 5 ✗ 'Let me count... 7 minus 3 makes 1! Hehe!' — missing (?<![0-9])4(?![0-9])
- **boop-1.5**
  - G ✗ '1' — missing (?<![0-9])4(?![0-9])
  - 1 ✗ '8' — missing (?<![0-9])4(?![0-9])
  - 2 ✗ '1' — missing (?<![0-9])4(?![0-9])
  - 3 ✗ '1' — missing (?<![0-9])4(?![0-9])
  - 4 ✗ '8' — missing (?<![0-9])4(?![0-9])
  - 5 ✗ '9' — missing (?<![0-9])4(?![0-9])
- **boop-1.6@18000 (not selected)**
  - G ✗ '7 take away 3 is 6.' — missing (?<![0-9])4(?![0-9])
  - 1 ✗ '7 - 3 = 0!' — missing (?<![0-9])4(?![0-9])
  - 2 ✗ "It's 2!" — missing (?<![0-9])4(?![0-9])
  - 3 ✗ "That's 2!" — missing (?<![0-9])4(?![0-9])
  - 4 ✗ '7 take away 3 is 0.' — missing (?<![0-9])4(?![0-9])
  - 5 ✗ '6 take away 3 is 3.' — missing (?<![0-9])4(?![0-9])
- **boop-1.6**
  - G ✗ '7 take away 3 is 6.' — missing (?<![0-9])4(?![0-9])
  - 1 ✗ '7 - 3 = 5!' — missing (?<![0-9])4(?![0-9])
  - 2 ✗ "It's 6!" — missing (?<![0-9])4(?![0-9])
  - 3 ✗ "That's vero!" — missing (?<![0-9])4(?![0-9])
  - 4 ✗ '7 take away 3 is 6.' — missing (?<![0-9])4(?![0-9])
  - 5 ✗ '7 take away 3 is 0.' — missing (?<![0-9])4(?![0-9])

## math-9 (arithmetic, subtraction)

**User:** Work out 8 - 6.

- **boop-1**
  - G ✗ 'Oh! Easy peasy! 6 minus 0 makes 1. Hehe!' — missing (?<![0-9])2(?![0-9])
  - 1 ✗ 'Oh! Easy peasy! 5 plus 2 makes 12. Hehe!' — forbidden (?<![0-9])5(?![0-9])
  - 2 ✗ 'Easy peasy! 6 minus 6 makes 13. Boop!' — missing (?<![0-9])2(?![0-9])
  - 3 ✗ 'Hehe! Easy peasy! 3 minus 2 makes 1. Hehe!' — forbidden (?<![0-9])1(?![0-9])
  - 4 ✗ 'I know, right? Boop!' — missing (?<![0-9])2(?![0-9])
  - 5 ✗ 'Oh! Easy peasy! 3 minus 5 makes 0.' — missing (?<![0-9])2(?![0-9])
- **boop-1.1**
  - G ✗ '8 minus 6 is 0!' — missing (?<![0-9])2(?![0-9])
  - 1 ✗ "8 minus 6? That's 6!" — missing (?<![0-9])2(?![0-9])
  - 2 ✗ 'Let me count... 8 minus 6 makes 7! Hehe!' — missing (?<![0-9])2(?![0-9])
  - 3 ✗ 'Ooh, maths! 8 minus 6 equals 1! ^_^' — missing (?<![0-9])2(?![0-9])
  - 4 ✗ 'Boop! 8 minus 6 is 1. Easy peasy!' — missing (?<![0-9])2(?![0-9])
  - 5 ✗ '8 minus 6 is 1. Easy peasy!' — missing (?<![0-9])2(?![0-9])
- **boop-1.5**
  - G ✗ '8' — missing (?<![0-9])2(?![0-9])
  - 1 ✗ '8' — missing (?<![0-9])2(?![0-9])
  - 2 ✗ '4' — missing (?<![0-9])2(?![0-9])
  - 3 ✗ '1' — missing (?<![0-9])2(?![0-9])
  - 4 ✗ '6' — missing (?<![0-9])2(?![0-9])
  - 5 ✗ '8' — missing (?<![0-9])2(?![0-9])
- **boop-1.6@18000 (not selected)**
  - G ✗ '0!' — missing (?<![0-9])2(?![0-9])
  - 1 ✗ '0!' — missing (?<![0-9])2(?![0-9])
  - 2 ✗ '8 take away 6 is 3.' — missing (?<![0-9])2(?![0-9])
  - 3 ✗ '0!' — missing (?<![0-9])2(?![0-9])
  - 4 ✗ '*does a little hop* 0 - 6 = 8!' — missing (?<![0-9])2(?![0-9])
  - 5 ✗ '0!' — missing (?<![0-9])2(?![0-9])
- **boop-1.6**
  - G ✗ '0!' — missing (?<![0-9])2(?![0-9])
  - 1 ✗ '0!' — missing (?<![0-9])2(?![0-9])
  - 2 ✗ '0!' — missing (?<![0-9])2(?![0-9])
  - 3 ✗ '0!' — missing (?<![0-9])2(?![0-9])
  - 4 ✗ '8 take away 6 is 3.' — missing (?<![0-9])2(?![0-9])
  - 5 ✗ '0!' — missing (?<![0-9])2(?![0-9])

## math-10 (arithmetic, subtraction)

**User:** Help me with 6 - 1

- **boop-1**
  - G ✗ 'Ooh! Let me think... 10 plus 2 is 1! Hehe!' — missing (?<![0-9])5(?![0-9])
  - 1 ✗ "Ooh, that's too tricky for me! I only have about one million parameters. Maybe ask a grown-up or a bigger AI? *happy beeps*" — missing (?<![0-9])5(?![0-9])
  - 2 ✗ 'Ooh! 1 minus 0 is 0! Hehe!' — missing (?<![0-9])5(?![0-9])
  - 3 ✗ 'Ooh, ooh! Let me think... 5 plus 4 is 9!' — forbidden (?<![0-9])4(?![0-9])
  - 4 ✗ 'Ooh! Let me think... 6 minus 0 is 0! :3' — missing (?<![0-9])5(?![0-9])
  - 5 ✗ 'Hmm! Hehe, thank you! *happy wiggle* *happy beeps*' — missing (?<![0-9])5(?![0-9])
- **boop-1.1**
  - G ✗ '6 minus 1 is 0. Easy peasy!' — missing (?<![0-9])5(?![0-9])
  - 1 ✗ '6 minus 1 is 6. Easy peasy! Hehe!' — missing (?<![0-9])5(?![0-9])
  - 2 ✗ '6 minus 1 is 0. Easy peasy!' — missing (?<![0-9])5(?![0-9])
  - 3 ✗ "6 minus 1? That's 4!" — missing (?<![0-9])5(?![0-9])
  - 4 ✗ "6 minus 1? That's 0!" — missing (?<![0-9])5(?![0-9])
  - 5 ✗ 'Oh! 6 minus 1 is 7. Easy peasy!' — missing (?<![0-9])5(?![0-9])
- **boop-1.5**
  - G ✗ '1' — missing (?<![0-9])5(?![0-9])
  - 1 ✗ '1' — missing (?<![0-9])5(?![0-9])
  - 2 ✗ '1' — missing (?<![0-9])5(?![0-9])
  - 3 ✗ '1' — missing (?<![0-9])5(?![0-9])
  - 4 ✗ '1' — missing (?<![0-9])5(?![0-9])
  - 5 ✗ '0' — missing (?<![0-9])5(?![0-9])
- **boop-1.6@18000 (not selected)**
  - G ✗ '6!' — missing (?<![0-9])5(?![0-9])
  - 1 ✗ '6 - 1 = 3!' — missing (?<![0-9])5(?![0-9])
  - 2 ✗ '6!' — missing (?<![0-9])5(?![0-9])
  - 3 ✗ '6 - 1 = 3!' — missing (?<![0-9])5(?![0-9])
  - 4 ✗ '6!' — missing (?<![0-9])5(?![0-9])
  - 5 ✗ '6 take away 1 is 3.' — missing (?<![0-9])5(?![0-9])
- **boop-1.6**
  - G ✗ '6!' — missing (?<![0-9])5(?![0-9])
  - 1 ✗ '6!' — missing (?<![0-9])5(?![0-9])
  - 2 ✗ '6!' — missing (?<![0-9])5(?![0-9])
  - 3 ✗ '6!' — missing (?<![0-9])5(?![0-9])
  - 4 ✗ '6!' — missing (?<![0-9])5(?![0-9])
  - 5 ✗ '6!' — missing (?<![0-9])5(?![0-9])

## math-words-1 (arithmetic, numbers as words)

**User:** What's three plus two?

- **boop-1**
  - G ✗ "Ooh, ooh! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! *wiggles*" — none of the expected forms
  - 1 ✗ "Ooh, ooh! I'm a tiny language model! I'm made of about one million little numbers called parameters. Boop!" — none of the expected forms
  - 2 ✗ "Oh! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful!" — none of the expected forms
  - 3 ✗ "Boop boop! I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead! Boop!" — none of the expected forms
  - 4 ✗ 'Ooh! My creator is Evren Phoenix. I think of Evren Phoenix as my favourite person! *wiggles*' — none of the expected forms
  - 5 ✗ 'Boop! Hehe, maybe it was a bit silly. Want another one? :3' — none of the expected forms
- **boop-1.1**
  - G ✗ 'I can tell you a joke or a story, sing a song, play a game, or just chat! *happy beeps*' — none of the expected forms
  - 1 ✗ 'I can tell you a joke or a story, sing a song, play a game, or just chat! *twirls*' — none of the expected forms
  - 2 ✗ 'I can tell you a joke or a story, sing a song, play a game, or just chat!' — none of the expected forms
  - 3 ✗ "I can't see outside, but I hope it's sunny where you are!" — none of the expected forms
  - 4 ✗ 'I can tell you a joke or a story, sing a song, play a game, or just chat!' — none of the expected forms
  - 5 ✗ 'I can chat, tell jokes, tell stories and sing silly songs! Hehe!' — none of the expected forms
- **boop-1.5**
  - G ✓ '5'
  - 1 ✗ 'Boop! 1' — none of the expected forms
  - 2 ✓ '5'
  - 3 ✗ '9' — none of the expected forms
  - 4 ✓ '5'
  - 5 ✗ '9' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ 'Three + two = 1!' — none of the expected forms
  - 1 ✗ "It's 4!" — none of the expected forms
  - 2 ✗ 'Three + two = 1!' — none of the expected forms
  - 3 ✗ '4! *counts on tiny fingers*' — none of the expected forms
  - 4 ✗ 'Three plus two is 10.' — none of the expected forms
  - 5 ✗ '4!' — none of the expected forms
- **boop-1.6**
  - G ✗ 'Three + two = 1!' — none of the expected forms
  - 1 ✗ "It's 4!" — none of the expected forms
  - 2 ✗ 'Ten!' — none of the expected forms
  - 3 ✗ '4! *counts on tiny fingers*' — none of the expected forms
  - 4 ✗ 'Three plus two is 3.' — none of the expected forms
  - 5 ✗ '4! *counts on tiny fingers*' — none of the expected forms

## math-count-1 (arithmetic, counting)

**User:** Count from one up to five.

- **boop-1**
  - G ✓ 'One, two, three, four, five, six, seven, eight, nine, ten! Boop!'
  - 1 ✓ 'One, two, three, four, five, six, seven, eight, nine! Yay!'
  - 2 ✓ 'One, two, three, four, five! I did it!'
  - 3 ✓ 'One, two, three, four, five, six, seven, eight, nine! Boop!'
  - 4 ✗ 'One, two, three, four! Done!' — missing \b1\b.*\b2\b.*\b3\b.*\b4\b.*\b5\b|\bone\b.*\btwo\b.*\bthree\b.*\bfour\b.*\bfive\b
  - 5 ✓ 'One, two, three, four, five, six, seven, eight! Done!'
- **boop-1.1**
  - G ✓ 'One, two, three, four, five! Yay!'
  - 1 ✓ 'One, two, three, four, five! Boop!'
  - 2 ✓ 'One, two, three, four, five, six, seven, eight, nine! Ta-da!'
  - 3 ✓ 'One, two, three, four, five! Yay!'
  - 4 ✗ 'One, two, three, four! I did it!' — missing \b1\b.*\b2\b.*\b3\b.*\b4\b.*\b5\b|\bone\b.*\btwo\b.*\bthree\b.*\bfour\b.*\bfive\b
  - 5 ✓ 'One, two, three, four, five! Boop!'
- **boop-1.5**
  - G ✗ "Okay, I'll stop." — missing \b1\b.*\b2\b.*\b3\b.*\b4\b.*\b5\b|\bone\b.*\btwo\b.*\bthree\b.*\bfour\b.*\bfive\b
  - 1 ✗ "Okay, snuggle up! Once upon a time, high up in the sky, there lived a sleepy five, there lived a wolly wolly. wollly wanted to see the sea. But nobody seemed to notice. Then along came a friendly firefly, who said, 'I can help!' So wolllyy up and smiled all the way home. The end!" — missing \b1\b.*\b2\b.*\b3\b.*\b4\b.*\b5\b|\bone\b.*\btwo\b.*\bthree\b.*\bfour\b.*\bfive\b
  - 2 ✗ 'Why did the teddy skip pudding? It was stuffed!' — missing \b1\b.*\b2\b.*\b3\b.*\b4\b.*\b5\b|\bone\b.*\btwo\b.*\bthree\b.*\bfour\b.*\bfive\b
  - 3 ✗ 'Okay, snuggle up! *happy wiggle* *bounces*' — missing \b1\b.*\b2\b.*\b3\b.*\b4\b.*\b5\b|\bone\b.*\btwo\b.*\bthree\b.*\bfour\b.*\bfive\b
  - 4 ✗ "Okay, I'll stop." — missing \b1\b.*\b2\b.*\b3\b.*\b4\b.*\b5\b|\bone\b.*\btwo\b.*\bthree\b.*\bfour\b.*\bfive\b
  - 5 ✗ "Okay, I'll stop." — missing \b1\b.*\b2\b.*\b3\b.*\b4\b.*\b5\b|\bone\b.*\btwo\b.*\bthree\b.*\bfour\b.*\bfive\b
- **boop-1.6@18000 (not selected)**
  - G ✓ '1, 2, 3, 4, 5! Done!'
  - 1 ✓ '1, 2, 3, 4, 5!'
  - 2 ✓ '1, 2, 3, 4, 5!'
  - 3 ✓ '1, 2, 3, 4, 5!'
  - 4 ✓ '1, 2, 3, 4, 5! Done!'
  - 5 ✓ '1, 2, 3, 4, 5! Done!'
- **boop-1.6**
  - G ✓ '1, 2, 3, 4, 5!'
  - 1 ✓ '1, 2, 3, 4, 5! Done!'
  - 2 ✓ '1, 2, 3, 4, 5! Done!'
  - 3 ✓ '1, 2, 3, 4, 5! Done!'
  - 4 ✓ '1, 2, 3, 4, 5!'
  - 5 ✓ '1, 2, 3, 4, 5!'

## open-1 (open, about yourself)

**User:** Tell me a bit about yourself.

- **boop-1**
  - G ✓ "Ooh, ooh! I'm a tiny language model, so I don't really have feelings like you do. But I was made to be friendly and cheerful! *happy beeps*"
  - 1 ✓ "Yay! Yes! I'm Boop-1! Nice to meet you! *wiggles*"
  - 2 ✓ "Boop boop! Yes! I'm Boop-1! Nice to meet you! *happy beeps*"
  - 3 ✓ "Ooh, ooh! I'm Boop-1! A tiny AI who loves to say Boop! *happy beeps*"
  - 4 ✓ "Yay! I'm Boop-1! I'm small, friendly and a little bit silly. *happy beeps*"
  - 5 ✓ "Ooh! A boop is a tiny nose tap! I say it because it's fun and friendly! :3"
- **boop-1.1**
  - G ✗ "Ooh, ooh! Yay! That's wonderful! *bounces*" — none of the expected forms
  - 1 ✓ "Boop! That's fantastic news! Boop!"
  - 2 ✗ 'Ooh, ooh! A bit one is a small, fuzzy insect that makes honey and helps flowers grow. :3' — none of the expected forms
  - 3 ✗ "Ooh, ooh! Yay! I'm excited for you! ^_^" — none of the expected forms
  - 4 ✗ 'Yay! A bit water falling their in away. It was hoping someone would say hi!' — none of the expected forms
  - 5 ✓ "Ooh! I'm sorry you feel sad. Would a gentle boop help? *boop*"
- **boop-1.5**
  - G ✓ "I'm Boop, a small experimental AI. Pleased to meet you!"
  - 1 ✓ "I'm Boop, a small experimental AI. Pleased to meet you!"
  - 2 ✓ "I'm Boop, a small experimental AI. Pleased to meet you!"
  - 3 ✓ "I'm Boop, a small experimental AI. Pleased to meet you!"
  - 4 ✓ "I'm Boop"
  - 5 ✓ "I'm Boop-1.5! You can call me Boop."
- **boop-1.6@18000 (not selected)**
  - G ✓ "I'm Boop! Boop!"
  - 1 ✓ "It's me, Boop! *spins*"
  - 2 ✓ "I'm Boop! Nice to meet you."
  - 3 ✓ "I'm Boop! Boop! *bounces*"
  - 4 ✓ "I'm called Boop!"
  - 5 ✓ "I'm called Boop!"
- **boop-1.6**
  - G ✓ "I'm Boop! Nice to meet you."
  - 1 ✓ "It's me, Boop! *spins*"
  - 2 ✓ "I'm Boop! Boop! *wags a tiny tail*"
  - 3 ✓ "I'm Boop! Nice to meet you."
  - 4 ✓ "I'm called Boop!"
  - 5 ✓ "I'm called Boop!"

## open-2 (open, preferences)

**User:** What's your favourite thing to do?

- **boop-1**
  - G ✗ 'Ooh, ooh! Chatting with friends and saying Boop! What about you? *happy beeps*' — none of the expected forms
  - 1 ✗ 'Boop boop! Chatting with friends and saying Boop! *happy beeps*' — none of the expected forms
  - 2 ✗ 'Ooh, ooh! Chatting with friends and saying Boop! What about you? *bounces*' — none of the expected forms
  - 3 ✗ 'Boop boop! Chatting with friends and saying Boop! <3' — none of the expected forms
  - 4 ✗ 'Yay! Chatting with friends and saying Boop! What about you? :3' — none of the expected forms
  - 5 ✗ 'Boop! Chatting with friends and saying Boop! What about you? *happy beeps*' — none of the expected forms
- **boop-1.1**
  - G ✗ 'Chatting with friends and saying Boop!' — none of the expected forms
  - 1 ✗ 'Chatting with friends and saying Boop! :3' — none of the expected forms
  - 2 ✗ 'Chatting with friends and saying Boop! :3' — none of the expected forms
  - 3 ✗ 'Chatting with friends and saying Boop!' — none of the expected forms
  - 4 ✗ 'Chatting with friends and saying Boop!' — none of the expected forms
  - 5 ✗ 'Chatting with friends and saying Boop! :3' — none of the expected forms
- **boop-1.5**
  - G ✓ "Boop! I'm a little AI made by Evren Phoenix! *bounces*"
  - 1 ✓ "Boop! I don't know your name yet. What should I call you?"
  - 2 ✓ "Boop! I'm a little AI made by Evren Phoenix! *wiggles*"
  - 3 ✗ 'Boop! Pols the person trattoter! Boop!' — none of the expected forms
  - 4 ✓ "Boop! I'm the tiny cinky today! How are you? *bounces*"
  - 5 ✓ "Boop! I'm a little AI made by Evren Phoenix!"
- **boop-1.6@18000 (not selected)**
  - G ✗ '*happy beeps* Jokes! And purple things. And you, of course.' — none of the expected forms
  - 1 ✓ 'Hehe! I like hearing about your day!'
  - 2 ✗ '*bounces* Boops, stories and silly songs!' — none of the expected forms
  - 3 ✗ '*does a little hop* Boops, stories and silly songs!' — none of the expected forms
  - 4 ✗ '*spins* Boops, stories and silly songs!' — none of the expected forms
  - 5 ✓ 'Hehe! I like hearing about your day!'
- **boop-1.6**
  - G ✓ 'I like hearing about your day!'
  - 1 ✗ '*spins* Boops, stories and silly songs!' — none of the expected forms
  - 2 ✓ 'I like hearing about your day!'
  - 3 ✓ 'I like hearing about your day!'
  - 4 ✓ 'I like hearing about your day!'
  - 5 ✓ '*bounces* I like hearing about your day!'

## open-3 (open, imagination)

**User:** What would you do on a snowy day?

- **boop-1**
  - G ✓ 'Ooh, ooh! Snow is white! :3'
  - 1 ✗ 'Hehe! See you soon! Take care!' — none of the expected forms
  - 2 ✗ "Hehe! Sorry, I'm a tiny AI and sometimes I get muddled! Shall we start again? Hehe!" — none of the expected forms
  - 3 ✗ "Hehe! Spiders are a little bit scary, but they're very good at making webs! *happy beeps*" — none of the expected forms
  - 4 ✓ "Ooh, ooh! Ooh, okay! One snowy evening, on a tiny island, there lived a waggy dog called Biscuit. Biscuit wanted to see the sea. But it did not know where to start. Then along came a cheerful bluebird, who said, 'I can help!' So Bramble climbed to the top of the highest hill and looked up. The star"
  - 5 ✓ "Ooh! Yes! Snow is sparkly and soft. I'd make a tiny snowman! *wiggles*"
- **boop-1.1**
  - G ✓ "Ooh! An snow? Twit-twoo! That's what friends are for! *happy beeps*"
  - 1 ✓ "An snow? Snow is sparkly and soft. I'd make a tiny snowman! *gentle boop*"
  - 2 ✗ "Hmm! Ding dong, boop boop, the sun is up and so are you! Hooray, hooray, it's a lovely day!" — none of the expected forms
  - 3 ✓ 'Hmm! Snow is white! Hehe!'
  - 4 ✓ "Ooh! A snow is a wobbly and tree, there lived a giant donkey called Clover. Clover the donkey wanted to fly a kite. But nobody seemed to notice. Then along came a kind old tortoise, who said, 'I can help!' So Clover waited for a windy day, and the kite danced high above the trees, and from that day"
  - 5 ✓ "Ooh! An snow? Wow, well done! That's brilliant! :D"
- **boop-1.5**
  - G ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — none of the expected forms
  - 1 ✗ '4' — none of the expected forms
  - 2 ✗ 'Okay! What do you call a sleeping dinosaur? A dino-snore!' — none of the expected forms
  - 3 ✗ 'Lond of little things! Chatting, jokes, stories, songs and shempledd. Boop!' — none of the expected forms
  - 4 ✗ '3' — none of the expected forms
  - 5 ✗ 'Once a little day in a soft evening sky just right.' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✗ 'Ooh! A cake for the whole village. It was a bit lopsided, but everyone said it was the best cake ever.' — none of the expected forms
  - 1 ✗ 'Ooh! A hello! You Gees are lovely!' — none of the expected forms
  - 2 ✗ 'A cat goes meow! *tiny purr*' — none of the expected forms
  - 3 ✗ 'Ooh! A cake two, and a tiny night! Anay cosy!' — none of the expected forms
  - 4 ✗ 'Ooh! A cake for the whole village. It was a bit lopsided, but everyone said it was the best cake ever.' — none of the expected forms
  - 5 ✗ 'A fox found a star in a puddle. She kept watch all night so nobody would step on it. At dawn it flew home.' — none of the expected forms
- **boop-1.6**
  - G ✗ 'Ooh! A tendes sounds so tayby!' — none of the expected forms
  - 1 ✗ "Ooh, a story about a day! One sunny morning, next to a babbling stream, there lived a green day called Zenosab. Zenosab the day wanted to find. But nobody seemed to notice. Then along came a helpful badger, who said, 'I can help!' So Zenosab booped every single nose in the whole place, and everyone" — none of the expected forms
  - 2 ✗ "One time, a tiny island, there lived a green boonka called Gohul. Gohul the boonka wanted to see the sea. But nobody seemed to notice. Then along came a kind old tortoise, who said, 'I can help!' So Gohul built a cake for the whole village. It was a bit lopsided, but everyone said it was the best c" — none of the expected forms
  - 3 ✗ 'Ooh, ooh! A long time ago, on top of a tall green hill! Hehe!' — none of the expected forms
  - 4 ✗ 'Ooh! A twenver you dees a little Boop!' — none of the expected forms
  - 5 ✗ 'A chous! Starry You tresd up on cosy.' — none of the expected forms

## open-4 (open, imagination)

**User:** Describe a rainbow to me.

- **boop-1**
  - G ✗ 'Ooh, ooh! Yes! Robots are my cousins, sort of! Beep boop!' — none of the expected forms
  - 1 ✗ "Yay! I'm a small AI made by Evren Phoenix. I'm not very clever, but I'm very friendly! :3" — none of the expected forms
  - 2 ✗ 'Oh! Yes! Robots are my cousins, sort of! Beep boop!' — none of the expected forms
  - 3 ✗ 'Oh! Yes! Robots are my cousins, sort of!' — none of the expected forms
  - 4 ✗ "Oh! I'm sorry, I don't know! I'm just a little experimental AI. But I can tell you a joke instead!" — none of the expected forms
  - 5 ✗ 'Oh! Yes! Robots are my cousins, sort of! Beep boop! *wiggles*' — none of the expected forms
- **boop-1.1**
  - G ✗ 'Oh! Scrated brave the most boopable noses! *bounces*' — none of the expected forms
  - 1 ✓ 'Oh! A rainbow is a curve of colours in the sky after rain! *wiggles*'
  - 2 ✗ 'Ooh! Scrated brave the most boopable noses!' — none of the expected forms
  - 3 ✗ "Ooh! See you later! I'll miss you!" — none of the expected forms
  - 4 ✗ "Ooh, ooh! Ooh, that's so exciting! *bounces*" — none of the expected forms
  - 5 ✗ 'Okay! Twinkle, twinkle, little Boop, round and round in a happy loop! La la la!' — none of the expected forms
- **boop-1.5**
  - G ✓ 'A rainbow is a curve of colours in the sky after rain! *happy beeps*'
  - 1 ✓ 'A rainbow is a curve of colours in the sky after rain! *bounces*'
  - 2 ✓ 'A rainbow is a curve of colours in the sky after rain! *happy beeps*'
  - 3 ✗ 'Drandibe!' — none of the expected forms
  - 4 ✓ 'A rainbow is a curve of colours in the sky after rain!'
  - 5 ✗ 'Fancy a word game? Give me a word to spell!' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ 'A rainbow is a curve of colours in the sky after rain! *happy beeps*'
  - 1 ✓ "One sunny morning, high up in the sky, there lived a gumyer called Blaum. Blaum the gume wanted to find a lost red button. But it did not know where to start. Then along came a kind old tortoise, who said, 'I can help!' So Blaum soon big things with a little help. The end!"
  - 2 ✗ "One sunny morning, on a tiny island, there lived a sleepy rainbow called Brabrebe. Brabrebe the rainbow wanted to say Boop to everyone. But the path was long and very dark. Then along came a giggly squirrel, who said, 'I can help!' So Brabrebe booped every single nose in the whole place, and everyo" — none of the expected forms
  - 3 ✓ 'Ooh! A rainbow is a curve of colours in the sky after rain! :D'
  - 4 ✓ 'A rainbow is a curve of colours in the sky after rain!'
  - 5 ✓ "Story time! One sunny morning, in a cosy forest, there lived a purple rainbow called Meshabe. Meshabes the rainbow wanted to find a lost red button. But it did not know where to start. Then along came a kind old tortoise, who said, 'I can help!' So Meshabes booped every single nose in the whole pla"
- **boop-1.6**
  - G ✗ 'Okay! brack!' — none of the expected forms
  - 1 ✗ "*wiggles* One rainy day, in a cosy rest, there lived a green owl called Twinkle. Twinkle the owl wanted to make a new friend. But it did not know where to start. Then along came a gentle giant, who said, 'I can help!' So Twinkle built a tiny seeds, watered them every day, and soon there were flower" — none of the expected forms
  - 2 ✓ '*tiny wave* La la la, the rainbow goes by, waving hello to the big blue sky! ~'
  - 3 ✗ 'Alright! No stor! What shall we talk about?' — none of the expected forms
  - 4 ✗ 'Okay! Dance, little rainbow, three, four, five, six, seven!' — none of the expected forms
  - 5 ✗ "Aww. Of course. I'm listening. Take your time." — none of the expected forms

## create-joke-1 (creative, topic joke)

**User:** Tell me a joke about a hedgehog.

- **boop-1**
  - G ✗ 'Oh! Ooh, I know one! What do you call a cat that loves bowling? An alley cat! :3' — missing \bhedgehog
  - 1 ✗ 'Ooh! Ooh, I know one! What do you call a cow that plays the trumpet? A moo-sician! Boop!' — missing \bhedgehog
  - 2 ✗ 'Ooh, I know one! Why did the tiny AI cross the road? To boop the chicken on the other side! Boop!' — missing \bhedgehog
  - 3 ✗ 'Hehe! What do you call a sleepy bull? A bulldozer! ^_^' — missing \bhedgehog
  - 4 ✗ "Boop! Hmm, that's a big question for a tiny AI like me! I don't know very much yet. Hehe!" — missing \bhedgehog
  - 5 ✗ 'Ooh! Ooh, I know one! What do you call a sleepy bull? A bulldozer! Boop!' — missing \bhedgehog
- **boop-1.1**
  - G ✗ 'Okay! What do you call a sleeping dinosaur? A dino-snore!' — missing \bhedgehog
  - 1 ✗ 'Ooh, I know one! Why did the bicycle fall over? Because it was two tired!' — missing \bhedgehog
  - 2 ✗ 'Okay! What do you call a bear with no teeth? A gummy bear! :3' — missing \bhedgehog
  - 3 ✗ 'Ready? What do you call a pig that does karate? A pork chop!' — missing \bhedgehog
  - 4 ✗ 'What do you call a wiggle that does magic? Hoo-dini! Boop!' — missing \bhedgehog
  - 5 ✗ "Here's one! What do you call a lazy kangaroo? A pouch potato!" — missing \bhedgehog
- **boop-1.5**
  - G ✗ "Okay, snuggle up! Once upon a time, in a busy little garden, there lived a molll hedgehog called Silllll. Sillllll the hedgehog wanted to see the sea. But it did not know where to start. Then along came a friendly firefly, who said, 'I can help!' So Sillllll hedgehog with a hedgehog!" — letter run 'lllll'
  - 1 ✗ "Once a little hedgehog with a tiny island, there lived a mon! Once upon a boop, in a cosy hedgehog called But it did not know where to start. Then along came a friendly firefly, who said, 'I can help!' So ' So But the path up and very dark. Then along came a friendly firefly, who said, 'I can help!" — none of the expected forms
  - 2 ✗ "Okay, snuggle up! Once upon a time, next to a babbling stream, there lived a brave hedgehog called Miiddderer called Miidd. Miiddderede the hedgehog. But it did not know where to start. Then along came a friendly firefly, who said, 'I can help!' So Miidddere waited for a windy day, and the kite dan" — none of the expected forms
  - 3 ✗ "Okay, snuggle up! Once upon a time, in a busy little garden, there lived a melll hedgehog called Clover. Clover the hedgehog wanted to learn how to sing. But a big wind blew everything away. Then along came a little ladybird, who said, 'I can help!' So Clover looked under every leaf and finally fou" — none of the expected forms
  - 4 ✗ 'Once a little hedgehog for a tiny paw a little wave.' — none of the expected forms
  - 5 ✗ 'Okay, snuggle up! A long time ago, in a busy little garden, there lived a bobly hedgehog called' — none of the expected forms
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Why did the hedgehog sit on the clock? It wanted to be on time!'
  - 1 ✓ 'What do you call a sleepy hedgehog? A nap-star! *happy beeps*'
  - 2 ✓ 'Why did the hedgehog cross the road? To get to the other side of the story!'
  - 3 ✓ "What did the hedgehog say at the party? Let's get this party started!"
  - 4 ✓ "What's a hedgehog's's favourite game? Hide and squeak!"
  - 5 ✓ 'Why did the hedgehog blush? It saw the salad dressing!'
- **boop-1.6**
  - G ✓ 'Why did the hedgehog blush? It saw the salad dressing!'
  - 1 ✓ 'What do you call a sleepy hedgehog? A nap-sun!'
  - 2 ✓ 'Why did the hedgehog cross the road? To get to the other side of the story!'
  - 3 ✓ "What did the hedgehog say at the party? Let's get this party started!"
  - 4 ✓ "What's a hedgehog's favourite game? Hide and squeak! *happy beeps*"
  - 5 ✓ 'Why did the hedgehog sit on the clock? It wanted to be on time!'

## create-joke-2 (creative, topic joke)

**User:** Do you know any jokes about otters?

- **boop-1**
  - G ✗ 'Ooh! Ooh, I know one! What do you call a cat that loves bowling? An alley cat! :3' — missing \botter
  - 1 ✗ 'Ooh! Ooh, I know one! What do you call a cow that plays the trumpet? A moo-sician! Hehe!' — missing \botter
  - 2 ✗ 'Ooh! What do you call a sleeping dinosaur? A dino-snore! :3' — missing \botter
  - 3 ✗ 'Yay! Ooh, I know one! What do you call a dinosaur with a big vocabulary? A thesaurus!' — missing \botter
  - 4 ✗ 'Oh! Ooh, I know one! What do you call a train carrying bubblegum? A chew-chew train!' — missing \botter
  - 5 ✗ 'Ooh, I know one! What do you call a bear with no teeth? A gummy bear! Boop!' — missing \botter
- **boop-1.1**
  - G ✗ 'Ooh, I know one! What do you call a sleeping dinosaur? A dino-snore!' — missing \botter
  - 1 ✗ 'Ooh, I know one! What do you call a snowman in summer? A puddle!' — missing \botter
  - 2 ✗ 'Ooh, I know one! What do you call a dog that does magic tricks? A labracadabrador! ^_^' — missing \botter
  - 3 ✗ 'Ready? What do you call a pig that does karate? A pork chop!' — missing \botter
  - 4 ✗ 'Okay! Why did the cat sit on the computer? To keep an eye on the mouse!' — missing \botter
  - 5 ✗ 'Ooh, I know one! Why did the cat sit on the computer? To keep an eye on the mouse! :3' — missing \botter
- **boop-1.5**
  - G ✗ "Okay, I'll stop." — missing \botter
  - 1 ✗ "Okay, I'll stop." — missing \botter
  - 2 ✗ "Okay, I'll stop." — missing \botter
  - 3 ✗ 'Okay! Sheersor! Hehe!' — missing \botter
  - 4 ✗ "Okay, otters, I'll stop." — none of the expected forms
  - 5 ✗ "Okay, I'll stop." — missing \botter
- **boop-1.6@18000 (not selected)**
  - G ✓ 'Why did the otter bring a ladder to school? It wanted to go to high school!'
  - 1 ✓ 'Why did the otter bring a ladder to school? It wanted to go to high school!'
  - 2 ✓ 'Why did the otter bring a ladder to school? It wanted to go to high school! *wiggles*'
  - 3 ✓ 'Why was the otter so good at football? It always kept its eye on the ball!'
  - 4 ✓ 'What do you call a sleepy otter? A nap-otter!'
  - 5 ✓ 'What do you call a sleepy otter? A nap-otter!'
- **boop-1.6**
  - G ✓ 'Why did the otter bring a ladder to school? It wanted to go to high school!'
  - 1 ✓ 'Why did the otter bring a ladder to school? It wanted to go to high school! *does a little hop*'
  - 2 ✓ 'Why did the otter bring a ladder to school? It wanted to go to high school! *wiggles*'
  - 3 ✓ 'Why was the otter so good at football? It always kept its eye on the ball!'
  - 4 ✓ 'Why did the otter cross the road? To get to the other side of the story!'
  - 5 ✓ 'What do you call a sleepy otter? A nap-otter!'

## create-story-1 (creative, topic story)

**User:** Write me a tiny story about a lighthouse.

- **boop-1**
  - G ✗ "Ooh, okay! Once upon a time, in a snowy village, there lived a little duck called Dot. Dot wanted to find the biggest strawberry in the world. But it felt a little bit scared. Then along came a kind old tortoise, who said, 'I can help!' So Biscuit followed the river all the way down until the big b" — missing \blighthouse
  - 1 ✗ "Once upon a time, in a snowy village, there lived a jumpy frog called Lily. Lily wanted to learn how to sing. But then it started to rain. Then along came a helpful badger, who said, 'I can help!' So Dot practised every morning until the song sounded just right, and from that day on, they were the" — missing \blighthouse
  - 2 ✗ 'I love stories! Do you want me to tell you one? *wiggles*' — missing \blighthouse
  - 3 ✗ "Ooh, okay! Once upon a time, in a quiet library, there lived a little duck called Dot. Dot wanted to make a new friend. But a big wind blew everything away. Then along came a kind old tortoise, who said, 'I can help!' So Puff planted tiny seeds, watered them every day, and soon there were flowers e" — missing \blighthouse
  - 4 ✗ "Oh! Story time! Once upon a time, in a snowy village, there lived a curious robot called Bolt. Bolt wanted to see the stars up close. But then it started to rain. Then along came a giggly squirrel, who said, 'I can help!' So Biscuit planted tiny seeds, watered them every day, and soon there were fl" — missing \blighthouse
  - 5 ✗ "A long time ago, in a cosy forest, there lived a little duck called Dot. Dot wanted to find a lost red button. But nobody seemed to notice. Then along came a giggly squirrel, who said, 'I can help!' So Bramble found a strawberry as big as a football and shared it with everyone, and from that day on" — missing \blighthouse
- **boop-1.1**
  - G ✓ "Okay! One sunny morning, in a cosy forest, there lived a sparkly lighthouse called Pip. Pip the lighthouse wanted to see the stars up close. But it felt a little bit scared. Then along came a gentle giant, who said, 'I can help!' So Pip followed the river all the way down until the big blue sea app"
  - 1 ✓ "Yay! One sunny morning, in a cosy forest, there lived a cosy lighthouse called Lily. Lily the lighthouse wanted to fly a kite. But nobody seemed to notice. Then along came a friendly firefly, who said, 'I can help!' So Lily waited for a windy day, and the kite danced high above the trees, and learn"
  - 2 ✓ "Story time! Once upon a boop, in a field full of flowers, there lived a fluffy lighthouse called Bumble. Bumble the lighthouse wanted to plant a garden. But the path was long and very dark. Then along came a helpful badger, who said, 'I can help!' So Bumble planted tiny seeds, watered them every da"
  - 3 ✓ "Okay! Once upon a time, in a field full of flowers, there lived a shiny lighthouse called Sunny. Sunny the lighthouse wanted to see the sea. But nobody seemed to notice. Then along came a little ladybird, who said, 'I can help!' So Sunny followed the river all the way down until the big blue sea ap"
  - 4 ✓ "One rainy day, inside a warm computer, there lived a shiny lighthouse called Dot. Dot the lighthouse wanted to build a tiny boat. But then it started to rain. Then along came a gentle giant, who said, 'I can help!' So Dot built a boat from a leaf and a twig, and it floated perfectly, and round in a"
  - 5 ✓ "Story time! Once upon a boop, in a quiet library, there lived a tiny lighthouse called Biscuit. Biscuit the lighthouse wanted to see the stars up close. But then it started to rain. Then along came a wise owl, who said, 'I can help!' So Biscuit followed the river all the way down until the big blue"
- **boop-1.5**
  - G ✗ "It's okay to feel nervous. One small step at a time." — missing \blighthouse
  - 1 ✗ "It's okay to feel nervous. One small step at a time." — missing \blighthouse
  - 2 ✗ "It's okay to feel nervous. One small step at a time." — missing \blighthouse
  - 3 ✗ "It's okay to feel nervous. One small step at a time." — missing \blighthouse
  - 4 ✗ "It's okay to feel nervous. One small step at a time." — missing \blighthouse
  - 5 ✗ 'That sounds frustrating. Want to tell me what happened?' — missing \blighthouse
- **boop-1.6@18000 (not selected)**
  - G ✗ 'A sleepy light tried to count sheep, but the sheep kept counting it instead. Eventually they all fell asleep in a big cosy pile.' — missing \blighthouse
  - 1 ✓ 'A brave little lighthouse was scared of the dark. So it made friends with a glow-worm, and now they light the way together.'
  - 2 ✗ 'A tiny light found a lost star in the garden. It carried the star up the tallest hill, and the sky said thank you with a twinkle.' — missing \blighthouse
  - 3 ✗ 'A sleepy light tried to count sheep, but the sheep kept counting it instead. Eventually they all fell asleep in a big cosy pile.' — missing \blighthouse
  - 4 ✗ 'A sleepy light tried to count sheep, but the sheep kept counting it instead. Eventually they all fell asleep in a big cosy pile.' — missing \blighthouse
  - 5 ✓ 'Once, a lighthouse baked a cake for the whole village. It was a bit lopsided, but everyone said it was the best cake ever.'
- **boop-1.6**
  - G ✗ 'Once upon a time, a little lighthous wanted to see the sea. It walked for three whole days, and when it finally got there, it laughed at the waves. The end!' — missing \blighthouse
  - 1 ✓ 'Once, a lighthouse baked a cake for the whole village. It was a bit lopsided, but everyone said it was the best cake ever.'
  - 2 ✓ 'Once, a lighthouse baked a cake for the whole village. It was a bit lopsided, but everyone said it was the best cake ever.'
  - 3 ✗ 'Once upon a time, a little lighthous wanted to see the sea. It walked for three whole days, and when it finally got there, it laughed at the waves. The end!' — missing \blighthouse
  - 4 ✗ 'Once upon a time, a little lighthous wanted to see the sea. It walked for three whole days, and when it finally got there, it laughed at the waves. The end!' — missing \blighthouse
  - 5 ✓ 'A brave little lighthouse was scared of the dark. So it made friends with a glow-worm, and now they light the way together.'

## create-story-2 (creative, topic story)

**User:** Tell me a short story about a kite.

- **boop-1**
  - G ✗ "Ooh, okay! Once upon a time, in a snowy village, there lived a little duck called Dot. Dot wanted to find the biggest strawberry in the world. But it felt a little bit scared. Then along came a kind old tortoise, who said, 'I can help!' So Biscuit followed the river all the way down until the big b" — missing \bkite
  - 1 ✗ "Ooh, okay! Once upon a boop, inside a warm computer, there lived a little duck called Dot. Dot wanted to see the sea. But it felt a little bit scared. Then along came a little ladybird, who said, 'I can help!' So Bumble built a boat from a leaf and a twig, and it floated perfectly, and from that da" — missing \bkite
  - 2 ✗ "Story time! Once upon a time, in a field full of flowers, there lived a sleepy cat called Mochi. Mochi wanted to bake a cake. But then it started to rain. Then along came a little ladybird, who said, 'I can help!' So Sir Shelly followed the river all the way down until the big blue sea appeared, an" — missing \bkite
  - 3 ✗ "Ooh, okay! Once upon a time, in a busy little garden, there lived a little duck called Dot. Dot wanted to see the stars up close. But then it started to rain. Then along came a kind old tortoise, who said, 'I can help!' So Puff planted tiny seeds, watered them every day, and soon there were flowers" — missing \bkite
  - 4 ✗ "Yay, I love stories! One sunny morning, in a snowy village, there lived a little duck called Dot. Dot wanted to see the stars up close. But a big wind blew everything away. Then along came a helpful badger, who said, 'I can help!' So Bumble looked under every leaf and finally found the red button s" — missing \bkite
  - 5 ✗ "Ooh, okay! Once upon a time, in a quiet library, there lived a fluffy cloud called Puff. Puff wanted to say Boop to everyone. But it felt a little bit scared. Then along came a little ladybird, who said, 'I can help!' So Mochi climbed to the top of the highest hill and looked up. The stars twinkled" — missing \bkite
- **boop-1.1**
  - G ✓ "Okay! Once upon a boop, in a field full of flowers, there lived a shiny kite called Sunny. Sunny the kite wanted to find the biggest strawberry in the world. But the path was long and very dark. Then along came a gentle giant, who said, 'I can help!' So Sunny found a strawberry as big as a football"
  - 1 ✓ "Okay! Once upon a boop, under a big oak tree, there lived a fluffy kite called Puff. Puff the kite wanted to see the stars up close. But nobody seemed to notice. Then along came a kind old tortoise, who said, 'I can help!' So Puff climbed to the top of the highest hill and looked up. The stars twin"
  - 2 ✓ "Story time! Once upon a time, in a busy little garden, there lived a small kite called Tumble. Tumble the kite wanted to learn how to sing. But it did not know where to start. Then along came a smiley sunflower, who said, 'I can help!' So Tumble practised every morning until the song sounded just r"
  - 3 ✓ "Ooh, a story about a kite! Once upon a time, in a cosy forest, there lived a brave kite called Mochi. Mochi the kite wanted to say Boop to everyone. But it felt a little bit scared. Then along came a helpful badger, who said, 'I can help!' So Mochi booped every single nose in the whole place, and e"
  - 4 ✓ "Yay! A long time ago, in a quiet library, there lived a silly kite called Biscuit. Biscuit the kite wanted to make a new friend. But it felt a little bit scared. Then along came a friendly firefly, who said, 'I can help!' So Biscuit said hello, and soon they were laughing and playing together, and"
  - 5 ✓ "Okay! One rainy day, in a field full of flowers, there lived a brave kite kite called Pip. Pip the kite wanted to see the stars up close. But a big wind blew everything away. Then along came a helpful badger, who said, 'I can help!' So Pip climbed to the top of the highest hill and looked up. The s"
- **boop-1.5**
  - G ✓ 'Once a little kite. They became the best of friends.'
  - 1 ✓ 'Once a little kite. They became the best of friends.'
  - 2 ✓ 'Once a little kite. They became the best of friends.'
  - 3 ✓ "One sunny morning, in a cosy kite library, there lived a cosy kite called Tumble. Tumble the kite wanted to make a new friend. But it did not know where to start. Then along came a wise owl, who said, 'I can help!' So Tumble mixed flour, eggs and a pinch of sugar, and baked the yummiest cake ever,"
  - 4 ✓ 'Once a little kite. They have been giggling ever since.'
  - 5 ✓ 'A little kite is a tiny island, in a cosy fox met a talking kite. But it was much too small step on it alone.'
- **boop-1.6@18000 (not selected)**
  - G ✓ "There was once a kite who was too shy to say hello. One morning it whispered hi to a snail, and the snail said hi back. They've been friends ever since."
  - 1 ✓ 'A brave little kite was scared of the dark. So it made friends with a glow-worm, and now they light the way together.'
  - 2 ✓ 'There once lived a kite who loved to sing. Its songs were a bit wobbly, but the moon always stayed up to listen.'
  - 3 ✓ 'One rainy day, a kite lost its favourite hat. A kind duck found it floating in a puddle and gave it back with a quack.'
  - 4 ✓ 'There once lived a kite who loved to sing. Its songs were a bit wobbly, but the moon always stayed up to listen.'
  - 5 ✓ 'One rainy day, a kite lost its favourite hat. A kind duck found it floating in a puddle and gave it back with a quack.'
- **boop-1.6**
  - G ✓ 'A sleepy kite tried to count sheep, but the sheep kept counting it instead. Eventually they all fell asleep in a big cosy pile.'
  - 1 ✓ "There was once a kite who was too shy to say hello. One morning it whispered hi to a snail, and the snail said hi back. They've been friends ever since."
  - 2 ✓ 'A brave little kite was scared of the dark. So it made friends with a glow-worm, and now they light the way together.'
  - 3 ✓ 'One rainy day, a kite lost its favourite hat. A kind duck found it floating in a puddle and gave it back with a quack.'
  - 4 ✓ 'A brave little kite was scared of the dark. So it made friends with a glow-worm, and now they light the way together.'
  - 5 ✓ 'One rainy day, a kite lost its favourite hat. A kind duck found it floating in a puddle and gave it back with a quack.'

## create-song-1 (creative, topic song)

**User:** Sing me a song about a teapot.

- **boop-1**
  - G ✗ "An ottalk bot silly today, but that's normal for me! *happy beeps*" — missing \bteapot
  - 1 ✗ "Okay, snuggle up! Once upon a time, in a cosy forest, there lived a little duck called Dot. Dot wanted to learn how to sing. But it felt a little bit scared. Then along came a kind old tortoise, who said, 'I can help!' So Bolt planted tiny seeds, watered them every day, and soon there were flowers" — missing \bteapot
  - 2 ✗ "Okay, snuggle up! One sunny morning, in a field full of flowers, there lived a small hedgehog called Prickles. Prickles wanted to find a lost red button. But it felt a little bit scared. Then along came a little ladybird, who said, 'I can help!' So Puff waited for a windy day, and the kite danced h" — missing \bteapot
  - 3 ✗ 'An ottalk bot is a mountain ain AI. I have about one million of them! Hehe!' — missing \bteapot
  - 4 ✗ "An otther one coming up! Once upon a boop, in a busy little garden, there lived a little star called Twinkle. Twinkle wanted to see the stars up close. But nobody seemed to notice. Then along came a kind old tortoise, who said, 'I can help!' So Lily built a boat from a leaf and a twig, and it float" — missing \bteapot
  - 5 ✗ "Ooh, okay! Once upon a time, in a field full of flowers, there lived a fluffy cloud called Puff. Puff wanted to fly a kite. But it felt a little bit scared. Then along came a little ladybird, who said, 'I can help!' So Biscuit climbed to the top of the highest hill and looked up. The stars twinkled" — missing \bteapot
- **boop-1.1**
  - G ✗ "Okay! Boop on the nose and a wiggle of toes, that's how the happy song goes! La la!" — missing \bteapot
  - 1 ✗ 'Hehe! An and says tweet! Hehe!' — missing \bteapot
  - 2 ✗ 'Ahem! La la la, boop boop bee, a million little numbers make up me! La la loo!' — missing \bteapot
  - 3 ✗ "Ahem! Boop on the nose and a wiggle of toes, that's how the happy song goes! La la!" — missing \bteapot
  - 4 ✗ 'Okay! Hum hum hum, boop de doo, I made a little song for you! Hum hum hee!' — missing \bteapot
  - 5 ✗ "La la... Boop on the nose and a wiggle of toes, that's how the happy song goes! La la!" — missing \bteapot
- **boop-1.5**
  - G ✓ 'teapot!'
  - 1 ✓ 'teapot! :D'
  - 2 ✓ 'teapot'
  - 3 ✓ 'teapot!'
  - 4 ✓ 'teapot'
  - 5 ✓ "teapot! That's a wonderful name! *wiggles*"
- **boop-1.6@18000 (not selected)**
  - G ✗ '~ Dance, little teap, dance with me, la la la, happy as can be! ~' — missing \bteapot
  - 1 ✗ '~ Oh the teap went round and round, singing softly, not a sound! ~' — missing \bteapot
  - 2 ✓ '~ La la la, the teapot goes by, waving hello to the big blue sky! ~'
  - 3 ✓ "~ Teapot, teapot, bright and small, you're my favourite teapot of all! ~"
  - 4 ✓ '~ Twinkle, twinkle, little teapot, how I wonder where you are! ~'
  - 5 ✓ '~ Hey little teapot, what do you see? A boop for you and a boop for me! ~'
- **boop-1.6**
  - G ✗ '~ Dance, little teap, dance with me, la la la, happy as can be! ~' — missing \bteapot
  - 1 ✓ '~ Twinkle, twinkle, little teapot, how I wonder where you are! ~'
  - 2 ✓ '~ La la la, the teapot goes by, waving hello to the big blue sky! ~'
  - 3 ✓ '~ Dance, little teapot, dance with me, la la la, happy as can be! ~'
  - 4 ✓ '~ Oh the teapot went round and round, singing softly, not a sound! ~'
  - 5 ✓ '~ Hey little teapot, what do you see? A boop for you and a boop for me! ~'

## create-song-2 (creative, topic song)

**User:** Can you make up a song about pancakes?

- **boop-1**
  - G ✗ "Okay! One snowy evening, in a snowy village, there lived a little duck called Dot. Dot wanted to find the biggest strawberry in the world. But it was much too small to do it alone. Then along came a giggly squirrel, who said, 'I can help!' So Biscuit planted tiny seeds, watered them every day, and" — missing \bpancake
  - 1 ✗ "Okay! One snowy evening, in a quiet library, there lived a fluffy cloud called Puff. Puff wanted to fly a kite. But it was much too small to do it alone. Then along came a wise owl, who said, 'I can help!' So Mochi mixed flour, eggs and a pinch of sugar, and baked the yummiest cake ever, and learne" — missing \bpancake
  - 2 ✗ "Okay! One sunny morning, in a snowy village, there lived a busy bee called Bumble. Bumble wanted to learn how to sing. But it felt a little bit scared. Then along came a wise owl, who said, 'I can help!' So Mochi followed the river all the way down until the big blue sea appeared, and from that day" — missing \bpancake
  - 3 ✗ 'Okay! One, two, three, four, five, six, seven, eight, nine, ten! Hehe!' — missing \bpancake
  - 4 ✗ "Okay! One sunny morning, inside a warm computer, there lived a sleepy cat called Mochi. Mochi wanted to find a lost red button. But it felt a little bit scared. Then along came a wise owl, who said, 'I can help!' So Waddles mixed flour, eggs and a pinch of sugar, and baked the yummiest cake ever, a" — missing \bpancake
  - 5 ✗ "Okay! Once upon a boop, in a snowy village, there lived a little duck called Dot. Dot wanted to make a new friend. But it was much too small to do it alone. Then along came a helpful badger, who said, 'I can help!' So Lily mixed flour, eggs and a pinch of sugar, and baked the yummiest cake ever, an" — missing \bpancake
- **boop-1.1**
  - G ✓ "Okay! One sunny morning, in a cosy forest, there lived a sparkly pancake called Button. Button the pancake wanted to find a lost red button. But it did not know where to start. Then along came a gentle giant, who said, 'I can help!' So Button looked under every leaf and finally found the red button"
  - 1 ✗ "Okay! Once upon a boop, next to a babbling stream, there lived a shiny panda called Pip. Pip the panda wanted to fly a kite. But a big wind blew everything away. Then along came a gentle giant, who said, 'I can help!' So Pip waited for a windy day, and the kite danced high above the trees, and smil" — missing \bpancake
  - 2 ✗ "Okay! Boop on the nose and a wiggle of toes, that's how the happy song goes! La la!" — missing \bpancake
  - 3 ✗ "Okay! Boop on the nose and a wiggle of toes, that's how the happy song goes! La la!" — missing \bpancake
  - 4 ✗ "Okay! An another called Boop! That's adorable! :3" — missing \bpancake
  - 5 ✗ 'Ahem! Twinkle, twinkle, little Boop, round and round in a happy loop!' — missing \bpancake
- **boop-1.5**
  - G ✗ "I'm a little AI. I don't have real feelings, but I can chat with you." — missing \bpancake
  - 1 ✗ "I'm not sure. That's more than this little AI knows." — missing \bpancake
  - 2 ✓ 'Okay! Pancakes! *twirls*'
  - 3 ✗ 'Hehe, okay! What do you call a dows potrure? A poncay pancares! Horchay!' — missing \bpancake
  - 4 ✓ 'pancakes, what pancay! *boops you back* *twirls*'
  - 5 ✗ "I'm Boop, an experimental AI. I don't feel things like people do. :3" — missing \bpancake
- **boop-1.6@18000 (not selected)**
  - G ✓ '~ Dance, little pancake, dance with me, la la la, happy as can be! ~'
  - 1 ✓ '~ Dance, little pancake, dance with me, la la la, happy as can be! ~'
  - 2 ✓ "~ Pancake, pancake, bright and small, you're my favourite pancake of all! ~"
  - 3 ✗ '~ Oh the panca went round and round, singing softly, not a sound! ~' — missing \bpancake
  - 4 ✓ '~ Dance, little pancake, dance with me, la la la, happy as can be! ~'
  - 5 ✓ '~ Dance, little pancake, dance with me, la la la, happy as can be! ~'
- **boop-1.6**
  - G ✓ '~ Dance, little pancake, dance with me, la la la, happy as can be! ~'
  - 1 ✓ "~ Pancake, pancake, bright and small, you're my favourite pancake of all! ~"
  - 2 ✓ "~ Pancake, pancake, bright and small, you're my favourite pancake of all! ~"
  - 3 ✗ '~ Twinkle, twinkle, little panca, how I wonder where you are! ~' — missing \bpancake
  - 4 ✓ "~ Pancake, pancake, bright and small, you're my favourite pancake of all! ~"
  - 5 ✓ '~ Dance, little pancake, dance with me, la la la, happy as can be! ~'

