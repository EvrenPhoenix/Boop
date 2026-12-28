# Boop-1.6 model card

**Creator and maintainer** Evren Phoenix · **Licence** [Proprietary](../../LICENSE) · **Version** 1.6.0 · **Date** 16 December 2026 · **Base model** [Boop-1.5](../boop-1.5/model-card.md)

Boop-1.6 is an experimental English conversational model for playful, local chat and education. It is Boop-1.5 trained further, so that it tells the user and itself apart, remembers what it is told, notices feelings and says when it does not know. It has no feelings, persistent memory between chats, internet access or factual verification. Keep important decisions and advice outside this model.

## Design

[Architecture](architecture.md) · [Machine-readable configuration](config.json)

- **5,034,369 trainable parameters.** Boop-1.5's architecture, unchanged: six pre-LayerNorm decoder blocks, 256 channels, eight heads, rotary attention, 1,024-wide GELU feed-forward layers, tied embeddings and a gated copy head.
- **Context.** 512 tokens and the same 1,024-entry word/character vocabulary. The web app sends up to six earlier exchanges by default; earlier models get three.
- **Start.** Training began from Boop-1.5's released weights. Those weights and Boop-1.5's files are untouched. No pretrained components from elsewhere, external inference APIs, scripted responses or quantisation.

## Data and training

[Dataset v5](../../datasets/boop-1.6/README.md) holds 104,000 synthetic conversations (24.5 MB). 95,000 are new. They cover:
- names, including names that are ordinary words;
- corrections and remembered details;
- negation, emotions, reasoning, missing information, copying, sums and Boop's identity.

The other 9,000 are kept from Boop-1.5's data. Every name, word, number, sum and conversation in the evaluation probes is excluded from training.

[Training recipe and logs](../../training/boop-1.6/README.md) · [Loss and development checks](../../training/boop-1.6/logs/loss.png)

Training ran 18,000 AdamW updates in four phases: comprehension; context and copying; general refinement; personality and consolidation. The loss covered Boop's replies only. It used a four-core Intel Xeon cloud CPU and took 2 h 10 min. The released weights are the end of phase 3 (update 15,300, after 1 h 51 min and 53.7 million tokens). A rule fixed in advance chose them using development checks on reserved names and sums. Validation loss on new reserved names and values fell from 3.400 to 0.163 nats per reply token.

## Evaluation and limitations

[Full evaluation](../../evaluations/boop-1.6/README.md) · [Every reply](../../evaluations/boop-1.6/results/samples.md)

On 154 held-out probes, Boop-1.6 passed **70.5%** of sampled replies. Each model gave five sampled replies and one greedy reply per probe, with the same seeds and settings. Scoring used strict automatic rules. Boop-1.5 passed 32.9%, Boop-1.1 37.7% and Boop-1 17.1%. The gain over Boop-1.5 is +37.7 points (95% interval +30.1 to +45.1).

| Category | Boop-1.5 | Boop-1.6 |
|---|---:|---:|
| Who is who: user versus Boop, corrections, names not given | 22.9% | 83.8% |
| Context: details recalled after other turns | 26.2% | 81.5% |
| Copying names, words, numbers and spellings | 35.0% | 99.0% |
| Negation and contradiction | 24.4% | 73.3% |
| Emotion, compliments, criticism and apologies | 32.0% | 60.0% |
| Reasoning, including "I don't know" | 13.8% | 56.2% |
| Arithmetic | 10.0% | 10.0% |

Known weaknesses, each seen in the evaluation:

- **Arithmetic.** Sums are almost always wrong: "What is 3 + 4?" gets "10!".
- **Over-learned introductions.** "I'm furious…" gets "You're furious!", as though it were a name. Numbers in a message can trigger a sum.
- **Feelings it can miss.**
  - Anger was missed in every test reply.
  - Some happy news gets an odd reply.
  - "My grandad passed away last week." got "That's wonderful!" in the greedy reply, although four of five sampled replies were kind. Boop-1.6 is not suitable for emotional support.
- **Names that are ordinary words.** Names such as Clover or Ember are often mixed up with "Boop" (35% recall, against Boop-1.1's 65%). Long new names can be cut short ("Aberyst").
- **Personality.** Boop-1.6 is more playful than Boop-1.5 but less than Boop-1 or Boop-1.1. Half of its replies are lines from its training data.
- **Facts and limits.** It knows few facts. It invents words when a request is unfamiliar, and it does not reliably say what it cannot do ("book me a train ticket").

### Unedited greedy examples

| Conversation | Boop-1.6 |
|---|---|
| Hi / I'm Boop, not you. / So who am I? | You're Boop! We have the same name. |
| I'm Marcus. / Sorry, it's actually Callum, not Marcus. / So what's my name? | You're Callum! I remember. |
| I'm Nadia and my cat is called Quince. / What's my cat's name? | Your cat is called Quince! |
| What's my sister's name? | I don't know, you haven't said! |
| Honestly, I'm not sad, I'm actually really cheerful! | Oh! Yay, that's lovely to hear! |
| Who's the one that built you? | Evren Phoenix made me! |
| I'm furious, someone scratched my new car! | You're furious! |
| What is 3 + 4? | 10! \*counts on tiny fingers\* |

Boop-1.6 is the default model in the web app and the command-line tools because it is clearly better overall. Boop-1, Boop-1.1 and Boop-1.5 remain available and unchanged.

## Performance

Browser download: 20,137,476 bytes of float32 weights. In headless Chromium on a four-core cloud CPU, reading a full 512-token window took 4.2 s, with the new chunked prompt reading; it took 7.5 s one token at a time. Generation ran at 70 tokens per second. No real phone has been measured.

## Distribution and credit

[Local files and usage](README.md) · [Local SHA-256 checksums](SHA256SUMS.txt) · [Versioned release](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.6.0)

The PyTorch weights have SHA-256 `10e726bb94dde4bb9fe2debc6d4827c3c034ab0635f28648fd1316001c06496f`. The browser weights have SHA-256 `62c6f6074773d959b958147749b896be445baee9dd1cd48c179be50543b72e53`. The complete training checkpoint at the released step has SHA-256 `df69bf1f559b80fd54d0d12c32842577a64a23fc61d72ef4113c3712824d3b53`.

Evren Phoenix created Boop and directs the project. Boop-1.5 was developed with OpenAI Codex. Boop-1.6's data, training, evaluation and documentation were developed with Claude (Anthropic), under Evren's direction. Boop runs independently after download and uses no external AI service.
