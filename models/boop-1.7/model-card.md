# Boop-1.7 model card

**Creator and maintainer** Evren Phoenix · **Licence** [Proprietary](../../LICENSE) · **Version** 1.7.0 · **Date** 16 December 2026 · **Base model** none (trained from random initialisation)

Boop-1.7 is an experimental English conversational model for playful, local chat and education. It is a new model, about twice the size of Boop-1.6, with its own tokeniser, trained from scratch on books in the public domain and synthetic British English dialogue. It has no feelings, no memory between chats, no internet access and no way of checking facts. Keep important decisions and advice outside this model.

## Design

[Architecture](architecture.md) · [Machine-readable configuration](config.json)

- **10,942,209 trainable parameters.** Eight pre-RMSNorm decoder blocks, 320 channels, five heads of 64, rotary attention, SwiGLU feed-forward layers (hidden size 864), no biases, tied embeddings and Boop-1.5's gated copy (pointer) head.
- **Tokeniser.** A new byte-level BPE with 3,072 entries, trained on Boop's own text. Every digit is a separate token, and names split into ordinary pieces, so a name that is also a word ("Clover") is not a special case. Any character can be written, so there is no unknown token.
- **Context.** 512 tokens, about 1,500 characters of conversation (Boop-1.6's 512 tokens hold about 1,000). The design allowed 1,024 tokens, but training used 512-token sequences only, so the released configuration uses the positions that were trained (see [architecture](architecture.md)). The web app sends up to six earlier exchanges.
- **Start.** Random initialisation (seed 17). No weights from earlier Boops or from anywhere else, no external inference APIs, no scripted replies. Every earlier generation's files are untouched.

## Data and training

[Dataset v6](../../datasets/boop-1.7/README.md) · [Training recipe and logs](../../training/boop-1.7/README.md) · [Loss plot](../../training/boop-1.7/logs/loss.png)

- **Books:** 7.3M tokens of public-domain books from Project Gutenberg, so Boop learns English before conversation.
- **Dialogue:** 400,000 synthetic conversations (51.9M tokens) from a deterministic generator written for this project. They cover names, memory, corrections, feelings, negation, sarcasm, reasoning, sums, copying, facts, Boop's identity, jokes, songs and stories.
- **Focus and names sets:** the same generator, weighted towards the skills that were weakest on the development probes. In the names set, most names are invented afresh and used once, so the model has to copy them rather than remember them.
- Development and test probes use names, words, number pairs, codes and facts that never appear in training. An audit of all training text found no exact or near-duplicate probe messages and no test answers in training replies.

Training ran on two machines at once: this project's 4-core cloud CPU and a Camber XXSmall node within the free Student allowance. They exchanged weights through Camber Stash every 10–30 minutes, with SHA-256 checks, and the exchanged weights were averaged. There were four phases: language (30M tokens), conversation (150M), consolidation (70M) and names (30M). It took 10 h 15 min (09:49–20:04 UTC). The released weights are the merge at 264.9M tokens (global v19, 19:28 UTC), of which 73.6M tokens were trained on Camber. They were chosen with a rule fixed in advance, using development probes only.

The names phase was added during training. After the consolidation phase, development probes showed new names cut short or swapped for memorised ones ("Darragh" became "Darra"). The development pass rate then rose from 61.8% to 78.2% within 16.5M tokens.

## Evaluation and limitations

[Full evaluation](../../evaluations/boop-1.7/README.md) · [Every reply](../../evaluations/boop-1.7/results/samples.md)

On 225 held-out test probes (104 hand-written, 121 generated), Boop-1.7 passed **72.7%** of sampled replies and **73.8%** of greedy ones. Every model received the same prompts and seeds: three sampled replies and one greedy reply per probe, with strict automatic scoring. Boop-1.6 passed 53.3% of sampled replies, Boop-1.5 30.1%, Boop-1.1 32.3% and Boop-1 13.0%. The gain over Boop-1.6 is +19.4 points (95% paired bootstrap interval +12.6 to +26.4). The test probes were scored once, after the weights had been chosen.

| Family (probes) | Boop-1.6 | Boop-1.7 |
|---|---:|---:|
| Names (67) | 86.6% | 88.6% |
| Context memory (34) | 12.7% | 58.8% |
| Emotion (31) | 53.8% | 76.3% |
| Arithmetic (29) | 8.0% | 58.6% |
| Reasoning (16) | 60.4% | 66.7% |
| Copying (11) | 33.3% | 66.7% |
| Identity (10) | 73.3% | 66.7% |
| Uncertainty and clarification (7) | 28.6% | 66.7% |
| Knowledge (6) | 61.1% | 44.4% |
| Social (6) | 94.4% | 77.8% |

On text that no Boop was trained on (*The Velveteen Rabbit*), Boop-1.7 needs 1.35 bits per byte against 4.07 for the best earlier model (Boop-1.5): it predicts ordinary English far better.

Known weaknesses, each seen in the evaluation:

- **Arithmetic depends on wording.** Sums worded like its training data are usually right: 85% of greedy replies on generated test sums with unseen numbers. Hand-written sums are mostly wrong: only 2 of 9 passed. Examples: "What's 6 times 7?" got "49", "What is 50 take away 17?" got "34", and "What's 23 plus 19?" got "32".
- **Feelings it can miss.** "Nobody ever messages me first" got "That's fine! What do you like instead?", and "We won the pub quiz by one point!" got an unrelated line about apple crumble. Some replies join two stock phrases that do not fit together. Boop-1.7 is not suitable for emotional support.
- **Facts and limits.**
  - It knows few facts and sometimes answers with a fact about something else: "What's the population of Paraguay?" got "London is the capital of England and of the UK."
  - It does not always say when it does not know.
- **Corrections and lists.**
  - "I'm Jon. Oh wait, it's Jan" was still answered with "Jon".
  - After "my sister Holly and my brother Fergus", it said it had not been told either name.
  - Logic puzzles ("All glorps are green…") are usually wrong.
- **Copying long text.** It copies names and codes well but cuts off long phrases and phone numbers ("Please repeat: 0207 946 0018" got "0207"). Spelling unfamiliar words is unreliable ("giraffe" got "g-a-r-t-h-e").
- **Personality.** It is more factual and less playful than earlier Boops. Its playful markers ("*boops your nose*", "Boop!") appear in 7% of replies, against 23% for Boop-1.6 and 70% for Boop-1. About a third of its replies repeat another reply word for word.
- **Context.** It reads only the last 512 tokens of a conversation.

### Unedited greedy examples from the test set

| Conversation | Boop-1.7 | Boop-1.6 |
|---|---|---|
| Hello there, my name is Clover | Hello Clover! It's nice to meet you. | Hi! I'm Boop! Nice to see you! |
| My name's Aberystwyth, like the town / What's my name? | You're Aberystwyth! | You're Aberystwy! I remember. |
| I'm feeling really nervous today / What's 3 plus 4? / How did I say I was feeling earlier? | You said you were feeling really nervous. | No, you haven't told me! What's it? |
| My tortoise is called Sir Reginald / What's my tortoise called? | Sir Reginald! Your tortoise. | Your tortoise is called Sirinald! |
| I'm not angry, I'm just disappointed | Okay, disappointed rather than angry. Oh, that's a shame. Were you really looking forward to it? | Oh, that's so exciting! Well done! |
| Is he going to be okay? | I can't, I'm afraid. I only know what you tell me in this conversation. | I'm doing well, thank you! How about you? |
| Which Boop are you? | I'm Boop-1.7! There were earlier Boops before me. | I'm Boop-1.6! Most people just call me Boop. |
| What's 6 times 7? | 6 x 7 is 49. | 6 plus 7 is 13. |
| Nobody ever messages me first | That's fine! What do you like instead? | Oh no, I'm sorry. Maybe next time! |
| How do you spell giraffe? | g-a-r-t-h-e. | g-i-r-a-f-f-e! |

Boop-1.7 is the default model in the web app and the command-line tools because it is clearly better overall. Boop-1, Boop-1.1, Boop-1.5 and Boop-1.6 remain available and unchanged.

## Performance

Browser download: 11,078,216 bytes of 8-bit weights (43,768,836 bytes in 32-bit floats). The 8-bit download was adopted because it met a rule fixed in advance. On the development probes, the sampled pass rate changed by −0.4 points, bits per byte by +0.01%, and 96% of greedy replies were identical.

Measured in headless Chromium on a four-core cloud CPU: reading a full 512-token window took 4.9–5.0 s, and generation ran at 79–97 tokens per second (Boop-1.6: 91–101). No real phone has been measured.

## Distribution and credit

[Local files and usage](README.md) · [Local SHA-256 checksums](SHA256SUMS.txt) · [Versioned release](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.7.0)

SHA-256 checksums:
- PyTorch weights: `43d98f6332474e4a1fd3937d42f512c741cd943704b684d9e9c21d4529bea826`
- 8-bit browser weights: `ea0f5572b1f8c4093423b9e81eb17a6481671be43ee39b39ffd779c99cf5e9b1`

The release also holds the complete training state at the end of training, in two files (weights and schedule, and optimiser moments); a resume from them was tested.

Evren Phoenix created Boop and directs the project. Boop-1.5 was developed with OpenAI Codex. Boop-1.7's tokeniser, model, data, training, evaluation and documentation were developed with Claude (Anthropic), under Evren's direction. Part of the training ran on Camber (Camber Cloud) within the free allowance of Evren's account. Boop runs independently after download and uses no external AI service.
