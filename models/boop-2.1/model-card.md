# Boop 2.1 model card

**Creator and maintainer** Evren Phoenix · **Version** 2.1.0 · **Date** 1 January 2027 · **Base model**
[Boop 2.0.0](../boop-2/model-card.md)

**Licence** [Boop's proprietary terms](../../LICENSE): you may view and study the weights and code, and other use needs
written permission. Third-party training material keeps its own terms (see 'Data').

Boop 2.1 is Boop 2 trained further, not a new model. It is a small English conversational model that runs in a web
browser. It has no feelings, no memory between chats, no internet access and no way of checking facts.

## What changed from 2.0.0

- One more pass of conversation tuning from the 2.0.0 weights: 1,055 updates on 69 million input positions, on
  Kaggle's free T4 x2 (about 43 minutes).
- The conversation data was rebuilt with 4,768 new conversations written by Qwen3-14B (Apache 2.0) for skills 2.0.0 was
  weak at (recall, corrections, who did what, checking a statement), filtered for shape and included three times.
- Released temperature 0.3 instead of 0.5. Top-k 15 and the repetition penalty of 1.3 are unchanged, and so are the
  architecture, tokeniser and system prompt.

## Results

**Chat**, 55 held-out probes (`probes_v3.py` TEST), scored automatically, three sampled replies and one greedy reply
each ([results](../../evaluations/boop-2/gpt1/results/chat-test-2.1.0.json)):

| System | Macro | Per probe | Greedy (macro) |
|---|---|---|---|
| **Boop 2.1.0**, temperature 0.3 | 0.687 | 0.675 | 0.721 |
| Boop 2.0.0, as released (0.5) | 0.635 | 0.648 | 0.630 |
| Boop 2.0.0, temperature 0.3 | 0.666 | 0.673 | 0.630 |
| GPT-1, best prompt format found | 0.340 | 0.281 | 0.303 |

**The gain over 2.0.0 is small and within chance on a set this size**: per probe, +0.027 with a 95% interval of −0.019
to +0.073 against 2.0.0 as released, and +0.002 (−0.037 to +0.046) against 2.0.0 at the same temperature. Most of the
sampled gain comes from the lower temperature. Greedy replies, which temperature does not affect, rose by +0.044 per
probe (−0.013 to +0.100).

By category, 2.1.0 is better than 2.0.0 at everyday chat (0.61 to 0.81), keeping track of who did what (0.17 to 0.72)
and negation (0.44 to 0.78). It is **worse at taking in a correction** (0.62 to 0.33), and a little worse at noticing
feelings (0.76 to 0.69) and admitting it does not know (0.93 to 0.83). Each category has only a handful of probes.

**Language benchmarks** (zero-shot, a seeded sample of at most 1,500 questions, evaluation only;
[results](../../evaluations/boop-2/gpt1/results/benchmarks-2.1.0.json)):

| Benchmark | Boop 2.1.0 | Boop 2.0.0 | GPT-1 | 2.1.0 minus GPT-1, 95% interval (points) |
|---|---|---|---|---|
| HellaSwag | 29.1% | 29.5% | 23.7% | +3.0 to +7.8 |
| ARC-Easy | 39.4% | 39.1% | 35.3% | +1.4 to +6.8 |
| OpenBookQA | 25.2% | 24.6% | 25.4% | −4.0 to +3.6 |
| PIQA | 57.0% | 57.3% | 57.9% | −4.1 to +2.3 |
| WinoGrande | 49.2% | 49.3% | 52.8% | −7.3 to +0.1 |
| LAMBADA | 19.2% | 19.2% | 51.5% | −35.2 to −29.5 |

So Boop is far ahead of GPT-1 at chat, ahead on two language benchmarks, level on three and far behind on LAMBADA,
whose passages come from the book collection GPT-1 was trained on. It does not beat GPT-1 at everything. The further
training did not move the benchmarks.

The probes were written by Claude and the scoring is automatic and strict: treat small differences with caution. No
human rated the replies. Boop 2.0.0's larger test sets were not re-run for 2.1.0.

## Data

**Parts of the conversation data were written by AI models** (Qwen3-30B-A3B and Qwen3-14B, both Apache 2.0, and
deterministic programs written by Claude). The public data sets and their licences are as in the
[2.0.0 model card](../boop-2/model-card.md#data), which also covers the pre-training text and the note on share-alike
text. The exact mix is in the [data build summary](../../datasets/boop-2-chat/build-summary-c17.json). No text from
any evaluation set was used in training.

## Browser

The browser version is int8: 101.2 MB of weights in 13 verified pieces and a tokeniser. The compressed weights scored
0.680 on the held-out chat probes, against 0.687 for the full ones. Measured on free Colab in headless Chromium with
WebAssembly on two virtual CPUs (Xeon 2.00 GHz): 18.1 tokens a second, a typical reply in 1.3 seconds, peak browser
memory 559 MiB, and greedy replies identical to the Python model's on all 40 test prompts
([report](../../evaluations/boop-2/gpt1/results/browser-2.1.0.json)). WebGPU on real graphics hardware and speed on
phones have not been measured.

## Limitations

- It gets many things wrong and can state a wrong answer confidently.
- It often does not take in a correction.
- It is poor at following detailed instructions and at problems with several steps.
- It can misread a feeling or reply in the wrong spirit.
- Its knowledge stops at what was in its training text, and it cannot check anything.
- It reads at most 1,024 tokens of recent chat.

## Responsible use

Boop 2.1 is for playful chat and learning. It is not a source of facts, and it is not suitable for emotional support,
medical, legal or financial advice, or anything involving children without an adult.
