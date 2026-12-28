# Boop 2 model card (draft)

Unreleased draft. Values in `{{braces}}` are filled from measured results of the release candidate. This file moves to
`models/boop-2/model-card.md` only when a candidate passes the gates in [RELEASE-PLAN.md](../RELEASE-PLAN.md).

**Creator and maintainer** Evren Phoenix · **Licence** MIT (weights and code; see 'Data' below) · **Version** 2.0.0 ·
**Date** {{date}} · **Base model** none (trained from random initialisation)

Boop 2 is a small English conversational model that runs in a web browser. It is written to be warm and playful, to
use British English and to say when it is not sure. It has no feelings, no memory between chats, no internet access
and no way of checking facts. Keep important decisions and advice outside this model.

## Design

- 100,682,496 parameters: 12 pre-RMSNorm decoder blocks, width 768, 12 heads of 64, rotary attention, SwiGLU
  feed-forward layers (hidden size 2,048), no biases, tied embeddings.
- A byte-level BPE tokeniser of 20,480 entries, trained for Boop 2.
- Context of 1,024 tokens.
- A fixed system prompt, which is part of the model's input and is disclosed here in full:

  > You are Boop, a small, friendly AI made by Evren Phoenix. You look like a lavender creature with a pink
  > heart-shaped nose. You are warm and playful, you write in British English, and you say so when you are not sure.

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
[the data build summary](../../../datasets/boop-2-chat/build-summary-c16.json) and
[DATA_LICENSES.md](../../../datasets/boop-2/DATA_LICENSES.md).

The continued pre-training used FineWeb-Edu (ODC-BY 1.0; the pages come from Common Crawl) and Wikipedia
(CC BY-SA 4.0). For that round the owner set aside the checking of licences at source; personal details were removed
and every document was screened against the evaluation probes.

Some training text is share-alike (SQuAD 2.0 and Wikipedia). Whether model weights count as an adaptation of their
training text is an unsettled legal question. It is stated here so that you can decide for yourself.

No text from any evaluation set was used in training: every source was screened against hashes of the probes.

## Evaluation

{{evaluation}}

## Browser

The browser version is int8, about 101 MB in 13 verified pieces, downloaded once and then cached. Measured:
{{browser}}

GitHub Pages has a soft limit of 100 GB of traffic a month, which is roughly 1,000 first-time downloads.

## Limitations

{{limitations}}

## Responsible use

Boop 2 is for playful chat and learning. It is not a source of facts, and it is not suitable for emotional support,
medical, legal or financial advice, or anything involving children without an adult.
