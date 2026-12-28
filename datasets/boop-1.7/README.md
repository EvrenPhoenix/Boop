# Boop-1.7 data: dataset v6 and the book corpus

Evren Phoenix's Boop project, [proprietary terms](../../LICENSE). Claude (Anthropic) wrote every generator, template, fact, joke, story part and probe in this folder under Evren's direction, writing them directly as part of the work. No external inference service, pretrained model, crawled web text or real chat history was used. The only reused text is public-domain books and Boop's own earlier synthetic data (for the tokeniser only).

Boop-1.7 learns from two sources, plus two weighted sets drawn from the same dialogue generator (see [focus and names sets](#focus-and-names-sets)):

| Source | What it is | Licence | Size (characters) | Tokens (Boop-1.7 tokeniser) |
|---|---|---|---:|---:|
| Book corpus | 72 public-domain books from Project Gutenberg, one paragraph per line | Public domain (UK and US) | 25,009,129 | 7,325,696 train, 67,630 held out |
| Dialogue v6 | 400,000 synthetic conversations between a user and Boop | Boop's own | 152,424,079 | 51,898,303 train, 507,671 validation |

Training reads the books first (language foundation), then mostly dialogue; see [training/boop-1.7](../../training/boop-1.7/README.md).

## Dialogue v6

| Split | Conversations | Exchanges | Characters | Purpose |
|---|---:|---:|---:|---|
| Training | 400,000 | 1,824,589 | 152,424,079 | Training |
| Validation (dev items) | 4,000 | 18,104 | 1,484,641 | Loss and bits per byte during training and selection |
| Development probes ([dev_probes.jsonl](v6/dev_probes.jsonl)) | 145 probes | — | — | Checkpoint selection |
| Test probes ([test_probes.jsonl](v6/test_probes.jsonl)) | 121 probes | — | — | Final evaluation only, never used for any decision |

Plus 104 hand-written test probes and 28 hand-written development probes in [evaluations/boop-1.7/handwritten.py](../../evaluations/boop-1.7/handwritten.py), written before any Boop-1.7 output existed.

Training conversations average 4.56 exchanges and 379 characters. The training file holds 395,113 distinct conversations (1.2% are exact repeats, mostly short greeting-only ones), 308,393 distinct user lines and 272,719 distinct Boop lines. Full statistics, including the most frequent lines and split sizes per item pool, are in [v6/stats.json](v6/stats.json).

### What is in it

Conversations are chains of short *episodes* that share state, so later turns can depend on earlier ones (a name, a feeling, a pet, a number). Each episode has many wordings, and informal noise (lower case, missing punctuation, "u", "pls", typos) is added to about a fifth of user lines without touching the names or numbers they carry.

- **Names and identity.** Introductions, recall ("What's my name?") several turns later, corrections, spelling a name, the user trying to rename Boop, the user sharing Boop's or her creator's name. Names are a mixture of British and Irish names, names from around the world, names that are also ordinary words (Clover, Ember, Biscuit), accented names and invented names, so name handling cannot rely on a fixed list.
- **Feelings.** Nineteen emotions, each with its own words, openers, events and follow-ups: happy, excited, proud, grateful, relieved, sad, lonely, angry, annoyed, frustrated, disappointed, worried, tired, bored, confused, embarrassed, jealous, unwell and calm. Contrastive cases: "I'm not happy", "not angry, just tired", "I'm furious" (a feeling, not a name), a name and a feeling in one message, sarcasm and teasing.
- **Memory.** Likes and dislikes (with contradiction detection), favourites, pets and their names, family members with pronouns, places, ages and jobs, each asked about later, plus questions about things never mentioned, which Boop says she doesn't know.
- **Reasoning.** Addition, subtraction and multiplication with operands chosen by split (an "Are you sure?" challenge follows some answers), comparisons, syllogisms with nonsense words so they can't be memorised, copying codes and strings, spelling, and questions Boop cannot know or that contradict themselves.
- **Knowledge.** About 95 simple facts in British English.
- **Creativity.** 60 jokes, short songs on 22 topics and short stories whose endings fit their problems.
- **Boop herself.** Who she is (Boop, generation Boop-1.7, made by Evren Phoenix, about ten million parameters, running in the browser), what she can and can't do, and social exchanges (greetings, thanks, compliments, criticism, apologies, goodbyes, "boop!").

### How the splits are kept apart

Every reusable item (each name, event, feeling word, fact, arithmetic operand pair, code, unknowable question, sarcasm line, identity question and so on) is assigned to train, dev or test by the SHA-256 of its namespace and key ([content/split.py](v6/content/split.py)): 80% train, 10% dev, 10% test. Probes are built only from dev or test items. Short template lists that are too small to split (greetings, for example) fall back to training items, and those probes are then accepted only if their final user line is not a training user line.

[check_split.py](v6/check_split.py) audits the result ([split_check.json](v6/split_check.json)):

| Check | Dev | Test |
|---|---:|---:|
| Probes | 145 | 121 |
| Final user line found verbatim in training | 0 | 0 |
| Near-duplicates (word 3-gram Jaccard ≥ 0.8 with a training user line) | 0 | 0 |
| Expected answer (name, pet, code, copied string) appearing in any training reply | 0 | 0 |
| Short lines shared with training (such as "Hi!") | 1 | 1 |

### Rebuilding

Generation is deterministic (seed 17062026): the same command gives byte-identical files.

```
python datasets/boop-1.7/v6/build_dataset.py --out OUT          # train.txt, val.txt, *_probes.jsonl, stats.json
python datasets/boop-1.7/v6/check_split.py --data OUT
```

| File | SHA-256 |
|---|---|
| train.txt | c3c3e81095a990103a81a0548bc5562c1357974cf81e4ab0f58ed4e10e0f1c7a |
| val.txt | 52b58ff55dc0d38afb78320664da58a0b4cc4369d34cdfd6e309b6e67058f78c |
| dev_probes.jsonl | e7a43b79049f56eef90778666b081046012e16ea679c4a8d1602748bdbddce86 |
| test_probes.jsonl | 0369fdd74e6316c340d769f8f57a321906b92bc061be878acb582d3a588afb13 |

The large text files are published as a release asset, not committed.

## Book corpus

[v6/books.py](v6/books.py) downloads each book from Project Gutenberg, checks it against the SHA-256 recorded when the corpus was first built ([books-raw-sha256.json](v6/books-raw-sha256.json)), removes the Project Gutenberg header, licence and footer (as Project Gutenberg asks when its trademark is not used), headings, contents pages and illustration markers, joins wrapped lines into paragraphs and normalises punctuation exactly as the tokeniser does. The result is 95,186 paragraphs; 1% of them, chosen by hash, are held out (907 paragraphs).

Every author and translator died before 1956, so the texts are in the public domain in the UK (life plus 70 years) as well as the US.

| Title | Author | Died | Gutenberg |
|---|---|---:|---:|
| Alice's Adventures in Wonderland | Lewis Carroll | 1898 | 11 |
| Through the Looking-Glass | Lewis Carroll | 1898 | 12 |
| The Hunting of the Snark | Lewis Carroll | 1898 | 13 |
| The Wind in the Willows | Kenneth Grahame | 1932 | 289 |
| Six tales of Peter Rabbit, the Tailor of Gloucester, Jeremy Fisher, Tom Kitten, Squirrel Nutkin and Timmy Tiptoes | Beatrix Potter | 1943 | 14838, 14868, 15077, 14837, 14872, 14797 |
| The Railway Children; Five Children and It; The Phoenix and the Carpet; The Story of the Treasure Seekers; The Enchanted Castle; The Wouldbegoods; The Book of Dragons | E. Nesbit | 1924 | 1874, 778, 836, 770, 3536, 794, 23661 |
| Just So Stories; The Jungle Book; The Second Jungle Book; Puck of Pook's Hill | Rudyard Kipling | 1936 | 2781, 236, 1937, 557 |
| The Secret Garden; A Little Princess; Little Lord Fauntleroy | Frances Hodgson Burnett | 1924 | 113, 146, 479 |
| Anne of Green Gables; Anne of Avonlea; Anne of the Island | L. M. Montgomery | 1942 | 45, 47, 51 |
| Black Beauty | Anna Sewell | 1878 | 271 |
| The Wonderful Wizard of Oz; The Marvelous Land of Oz; Ozma of Oz; Dorothy and the Wizard in Oz | L. Frank Baum | 1919 | 55, 54, 486, 420 |
| Aesop's Fables | tr. George Fyler Townsend | 1900 | 21 |
| Little Women; Little Men; Eight Cousins | Louisa May Alcott | 1888 | 514, 2788, 2726 |
| The Princess and the Goblin; The Princess and Curdie; At the Back of the North Wind | George MacDonald | 1905 | 34339, 709, 225 |
| Andersen's Fairy Tales | Hans Christian Andersen, tr. H. P. Paull | 1888 | 1597 |
| Grimms' Fairy Tales | Brothers Grimm, tr. Margaret Hunt | 1912 | 2591 |
| The Blue, Red and Violet Fairy Books | Andrew Lang (ed.) | 1912 | 503, 540, 641 |
| A Child's Garden of Verses; Treasure Island; The Strange Case of Dr Jekyll and Mr Hyde | Robert Louis Stevenson | 1894 | 25609, 120, 43 |
| Pride and Prejudice; Emma; Persuasion; Sense and Sensibility; Northanger Abbey | Jane Austen | 1817 | 1342, 158, 105, 161, 121 |
| The Adventures, Memoirs and Return of Sherlock Holmes; The Hound of the Baskervilles; The Sign of the Four | Arthur Conan Doyle | 1930 | 1661, 834, 108, 2852, 2097 |
| Three Men in a Boat | Jerome K. Jerome | 1927 | 308 |
| A Christmas Carol; Great Expectations | Charles Dickens | 1870 | 46, 1400 |
| The Time Machine; The War of the Worlds; The Invisible Man | H. G. Wells | 1946 | 35, 36, 5230 |
| The Call of the Wild; White Fang | Jack London | 1916 | 215, 910 |
| Pollyanna | Eleanor H. Porter | 1920 | 1450 |
| Rebecca of Sunnybrook Farm | Kate Douglas Wiggin | 1923 | 498 |
| The Prisoner of Zenda | Anthony Hope | 1933 | 95 |
| The Innocence of Father Brown | G. K. Chesterton | 1936 | 204 |
| The Happy Prince and Other Tales; The Importance of Being Earnest | Oscar Wilde | 1900 | 902, 844 |
| Jane Eyre | Charlotte Brontë | 1855 | 1260 |

Some candidates were left out on purpose: The Story of Doctor Dolittle, The Water-Babies, Kim and The Thirty-Nine Steps (racist or antisemitic passages), Kidnapped and Wuthering Heights (mostly dialect) and Poe and Conrad (too dark or adult in tone).

## Focus and names sets

Two further sets come from the same generator ([build_dataset.py](v6/build_dataset.py)), with different episode weights. Both were added during training after decisions based on the development probes; see the [training recipe](../../training/boop-1.7/README.md#schedule).

| Set | Builder | Used in | Conversations (train / val) | Characters (train) | Tokens (train) | SHA-256 of train.txt |
|---|---|---|---:|---:|---:|---|
| Focus | [build_focus.py](v6/build_focus.py) | Phases C and D | 99,999 / 2,000 | 29,562,736 | 11,590,219 | e0f577a69048fc459b7a0b3f17b8fa7b1bbeb6676d838d5036ed0c28e24493f6 |
| Names | [build_names.py](v6/build_names.py) | Phase D | 149,998 / 2,000 | 45,544,773 | 17,292,323 | 8c8600ebf3fefbef1fd836eea62fd6eaeb1657d9ba7bad566a655aca56045316 |

- **Focus** shifts weight towards the skills that had stopped improving during phase B:
  - repeating names exactly (introductions, recall, corrections, spelling);
  - copying codes and strings;
  - sums.

  It uses training-split items only, with its own seed.
- **Names** weights conversations towards anything that needs a name repeated exactly: introductions, recall after other turns, corrections, spelling and pets.
  - Three quarters of user names, and half of pet names, are made up afresh. Each fresh name is used once (231,582 in the training file).
  - Fresh names are invented syllable names, splices of two training names, or training names with a letter changed, doubled or dropped ("Biiill", "Lakshki", "Chssida"). Some are deliberately odd.
  - The rest come from the training pools.
  - Dataset v6's fixed pool of about 1,700 training names let the model learn names as whole units. A name used once can only be repeated by copying it.

Both sets drop any conversation containing a code or string that a development or test probe expects: 1 conversation from focus and 2 from names. Both also exclude every development and test item:
- **Focus:** by using training-split pools only.
- **Names:** fresh names are also checked, ignoring case, against every development and test name pool (real and invented names, pet names) and every word a development or test probe expects (596 words). The validation file's fresh names are kept out of training too.

[check_split.py](v6/check_split.py), run on training + focus + names together, still finds no leaks ([split_check_with_focus_and_names.json](v6/split_check_with_focus_and_names.json)): every check in the table above is unchanged. Statistics: [names_stats.json](v6/names_stats.json).

```
python datasets/boop-1.7/v6/build_focus.py --out FOCUS --probes-dir datasets/boop-1.7/v6
python datasets/boop-1.7/v6/build_names.py --out NAMES --probes-dir datasets/boop-1.7/v6
```

## Tokeniser data

The byte-level BPE tokeniser ([models/boop-1.7/tokenizer.json](../../models/boop-1.7/tokenizer.json)) was trained on the book corpus plus Boop-1.6's v5 training dialogue (Boop's own, SHA-256 checked against Boop-1.6's published checksums). It never saw v6, so it carries no information about v6's dev or test items. See [models/boop-1.7/architecture.md](../../models/boop-1.7/architecture.md).

## Known limitations and biases

- **Synthetic and template-built.** Wordings are varied, but every conversation comes from the same generator. Boop will be less sure-footed with phrasings, topics and conversation shapes it has never seen.
- **Greetings dominate the most frequent lines.** Seven greeting replies appear about 20,000 times each (about 140,000 of 1.8 million exchanges, 7.7%), because many conversations start with a greeting.
- **Arithmetic is small.** Operands are small whole numbers, and a 10-million-parameter model learns arithmetic patterns, not a reliable method.
- **Old books carry their era's attitudes.** The worst cases were excluded, but the books still reflect 19th and early 20th-century views on class, gender, race and empire, and some American spelling. The dialogue, which Boop learns to imitate, is in British English.
- **Names.** Pools mix British, Irish and world names, but far from all naming traditions are covered, and names in non-Latin scripts are not included. The names set's invented names use Latin letters only.
- **A few repeated exchanges.** Episodes are drawn independently, so occasionally the same exchange appears twice in a row (132 times in 1.8 million exchanges, 0.007%).
- **One persona.** All of Boop's replies follow one personality; the data is not suitable for training a general assistant.
