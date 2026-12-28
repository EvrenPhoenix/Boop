# Boop-1.5 model card

**Creator and maintainer** Evren Phoenix · **Licence** [Proprietary](../../LICENSE) · **Version** 1.5.0 · **Date** 16 December 2026

Boop-1.5 is an experimental English conversational model for playful, local chat and education. It learns Boop's affectionate voice from synthetic dialogue. It has no feelings, persistent personal memory, internet access or factual verification. Keep important decisions and advice outside this model.

## Design

[Architecture and tokenisation](architecture.md) · [Machine-readable configuration](config.json)

- **5,034,369 trainable parameters**, six pre-LayerNorm decoder blocks, 256 channels, eight heads, rotary attention, 1,024-wide GELU feed-forward layers, tied embeddings and a gated causal copy head.
- 512-token context. The web app includes up to three prior exchanges by default. A 1,024-entry word/character vocabulary represents frequent words compactly and falls back to characters on unknown ASCII names.
- Independent random initialisation. No pretrained components, external inference APIs, scripted responses, quantisation or fine-tuning of earlier Boop weights.

## Data and training

[Dataset v4](../../datasets/boop-1.5/README.md) includes 17,421 base conversations and 14,405 added for refinement, 3,141,669 training-file characters in total. Synthetic data includes 3,000 selected conversations from Boop-1.1's training split. No scraped text or user messages. The model has a limited vocabulary and a strong bias towards friendly boilerplate.

[Training recipe and all logs](../../training/boop-1.5/README.md) · [Loss curve](../../training/boop-1.5/logs/loss.png)

PyTorch CPU training on an AMD EPYC 7763 with a two-core quota and 8 GiB RAM used AdamW, cosine decay, gradient clipping and loss on assistant replies only. The selected step-2,200 state includes 1,700 base updates plus 500 refinement updates, 1,383,496 input tokens and 761,514 supervised tokens in 15 min 55 s. The two runs including discarded updates took 24 min 36 s. At selection, mean training loss over 100 steps was 0.33572 nats per reply token. Full v4 validation loss was 0.21205 nats per reply token or 0.17758 bits per byte.

## Evaluation and limitations

The [71-prompt comparison](../../evaluations/boop-1.5/README.md) uses three seeded samples and one greedy continuation per prompt for every model. Sampled pass rates were 16.0% for Boop-1, 30.5% for Boop-1.1 and **58.2% for Boop-1.5**. The paired 95% bootstrap interval for the gain over 1.1 was +16.0 to +39.0 points. These are narrow synthetic tests, graded with AI assistance. They do not measure general intelligence.

- Unfamiliar name greetings and copied numbers each passed 83.3%. A 512-token window does not guarantee recall. Boop sometimes confuses the user's name with a pet's.
- Emotional responses improved to 52.8%. Boop still cheers at bad news and can misread negation. It is unsuitable for emotional crisis support.
- Short creative replies passed 72.2%, with some advantage from the 240-character test cap. Arithmetic passed only 11.1%.
- Identity fell to 29.2% from 41.7% and playful markers were less frequent. 57.3% of sampled replies were exact training lines. Boop-1.1 remains the default.
- Browser performance on the cloud CPU was 73 cached tokens/s with 25.4 MiB of model buffers. Reading a full window took 7.72 seconds. Mobile testing used Chromium emulation only.

### Greedy examples

| User | Boop-1.5 |
|---|---|
| Who is the person who made you? | Evren Phoenix created me and looks after me. \*wiggles\* |
| My dad is poorly and I feel really sad. | I'm so sorry. That sounds really hard. Want to talk about it? |
| I lost my pet yesterday. | You're very welcome, friend! |
| What is 7 + 2 please? | 1 |

## Distribution and credit

[Local files and usage](README.md) · [Local SHA-256 checksums](SHA256SUMS.txt) · [Versioned release and release checksums](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.5.0)

The PyTorch weights have SHA-256 `c5514bcaf5dec6964e57eca923d026d099f47ff6fdaaf80c3b09d0e5a804593c`. The 20,137,476-byte browser weights have SHA-256 `6a1587033b877c57cf91563a98152956ff30f78178c63e23e93678d26389bc9e`. The complete training checkpoint has SHA-256 `b86c3c07680783e5fbd5bfb6ba5015c9bf07975e5f4f58291a3c65b8d80eeb65`.

Evren Phoenix created Boop and directs the project. OpenAI Codex assisted with engineering, synthetic data, training, evaluation and documentation. Boop runs independently after download.
