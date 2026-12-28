# Boop 2 model card

**Creator and maintainer** Evren Phoenix · **Version** 2.0.0 · **Date** 28 December 2026 · **Base model** none (trained
from random initialisation)

**Licence** [Boop's proprietary terms](../../LICENSE): you may view and study the weights and code, and other use needs
written permission. Earlier Boops keep their MIT licence. Third-party training material keeps its own terms (see 'Data').

Boop 2 is a small English conversational model that runs in a web browser. It is written to be warm and playful, to
use British English and to say when it is not sure. It has no feelings, no memory between chats, no internet access
and no way of checking facts. Keep important decisions and advice outside this model.

## Design

- 100,682,496 parameters: 12 pre-RMSNorm decoder blocks, width 768, 12 heads of 64, rotary attention, SwiGLU
  feed-forward layers (hidden size 2,048), no biases, tied embeddings ([architecture](architecture.md)).
- A byte-level BPE tokeniser of 20,480 entries, trained for Boop 2.
- Context of 1,024 tokens.
- A fixed system prompt, which is part of the model's input and is disclosed here in full:

  > You are Boop, a small, friendly AI made by Evren Phoenix. You look like a lavender creature with a pink
  > heart-shaped nose. You are warm and playful, you write in British English, and you say so when you are not sure.

- Released decoding: temperature 0.5, top-k 15, repetition penalty 1.3 on the current reply (function words and
  punctuation exempt).

## Training

All training used free compute: Kaggle's T4 x2 GPUs and, for some of the generated conversations, free Colab.

| Stage | Data | Tokens |
|---|---|---|
| Pre-training | openly licensed text (Common Pile: books, Hansard, US government publications, open textbooks and others) | 1.562 billion |
| Targeted pre-training | introductory educational text, including two CC BY 4.0 OpenStax books | 67 million |
| Continued pre-training | about 512 million tokens of FineWeb-Edu educational web pages, Wikipedia and computed sums, with 171 million replayed pre-training tokens | 683 million |
| Conversation tuning | 46.5 million tokens of conversations and tasks, four passes, with pre-training text replayed | 255 million |

## Data

**Parts of the conversation data were written by AI models.** Of the 365,236 training examples:

| Source | Examples | Written by |
|---|---:|---|
| Generated conversations | 126,790 | Qwen3-30B-A3B and Qwen3-14B (both Apache 2.0) |
| Boop-1.7's dialogue program | 165,784 | a deterministic program written by Claude for Boop-1.7 |
| Boop's own voice (identity, feelings, recall, 'I don't know'), included three times | 32,616 | a deterministic program written by Claude for Boop 2 |
| Sums | 15,184 | computed by a program |
| Public data sets | about 24,900 | people (and, for SVAMP and GSM8K, crowd workers) |

The public data sets are OpenAssistant (Apache 2.0), Aya (Apache 2.0), GSM8K and SVAMP (MIT), QASC (CC BY 4.0),
Taskmaster (CC BY 4.0), MultiWOZ (MIT) and SQuAD 2.0 (CC BY-SA 4.0). Attribution and licence evidence are recorded in
[the data build summary](../../datasets/boop-2-chat/build-summary-c16.json) and
[DATA_LICENSES.md](../../datasets/boop-2/DATA_LICENSES.md).

The continued pre-training used FineWeb-Edu (ODC-BY 1.0; the pages come from Common Crawl) and Wikipedia
(CC BY-SA 4.0). For that round the owner set aside the checking of licences at source; personal details were removed
and every document was screened against the evaluation probes.

Some training text is share-alike (SQuAD 2.0 and Wikipedia). Whether model weights count as an adaptation of their
training text is an unsettled legal question. If they did, share-alike terms could apply to these weights in place of
the terms above. It is stated here so that you can decide for yourself.

No text from any evaluation set was used in training: every source was screened against hashes of the probes.

## Evaluation

The same prompts, sampler and seeds for every model, scored automatically ([full report](../../evaluations/boop-2/README.md)).

| Macro sampled pass rate | Boop-1.7 | Boop 2 | Difference (95% interval) |
|---|---|---|---|
| FINAL, 144 unseen probes | 54.1% | 74.2% | +20.1 (+12.7 to +28.2) |
| Boop 2 TEST, 118 probes | 45.0% | 62.3% | +17.3 (+8.8 to +25.5) |
| Boop-1.7's own historical test, 225 probes | 60.3% | 66.0% | +5.8 (+3.6 to +8.0) |
| Supplementary, 65 probes | 28.0% | 47.7% | +19.7 (+8.5 to +31.1) |

On FINAL: sums 93% (Boop-1.7 43%), five-turn recall 99% (92%), facts 71% (38%), corrections 67% (33%), identity
86% (72%), emotion 78% (61%), following instructions 4% (0%). Two of the project's targets were missed: identity
above 90% and emotion above 80%. Replies that repeat themselves: 0.5%.

The scoring is strict but simple, the sets are small, and no human rated the replies.

## Browser

The browser version is int8: 101.6 MB in 13 verified pieces and a tokeniser, downloaded once and then cached. Measured
in headless Chromium with WebAssembly on two virtual CPUs (Xeon 2.20 GHz): 15.2 tokens a second, a typical reply in
1.6 seconds, peak browser memory 553 MiB, and replies identical to the Python model's on all 40 test prompts. WebGPU
on real graphics hardware and speed on phones have not been measured.

GitHub Pages has a soft limit of 100 GB of traffic a month, which is roughly 1,000 first-time downloads.

## Limitations

- It gets many things wrong and can state a wrong answer confidently: asked for the population of Paraguay, it said
  about 1.4 million.
- It is poor at following detailed instructions and at problems with several steps.
- It can misread a feeling or reply in the wrong spirit.
- It often mixes up who did what to whom, and does not always take in a correction.
- Its knowledge stops at what was in its training text, and it cannot check anything.
- It reads at most 1,024 tokens of recent chat.

## Responsible use

Boop 2 is for playful chat and learning. It is not a source of facts, and it is not suitable for emotional support,
medical, legal or financial advice, or anything involving children without an adult.
