# Boop 2

Boop 2 is a new 100,682,496-parameter language model by **Evren Phoenix**, trained from scratch with its own
20,480-entry byte-level tokeniser. It is now the default at [Chat with Boop](https://evrenphoenix.github.io/Boop/).
Generation runs entirely on the visitor's device. It is a 101 MB download, so the site asks first, and Boop-1.7 and
every earlier Boop are still in the selector.

With the same prompts and seeds for every model, Boop 2 passed more sampled replies than Boop-1.7 on all four test
sets:

| | Boop-1.7 | Boop 2 |
|---|---|---|
| 144 unseen probes (FINAL) | 54.1% | 74.2% |
| 118 Boop 2 test probes | 45.0% | 62.3% |
| Boop-1.7's own 225 test probes | 60.3% | 66.0% |
| 65 supplementary probes | 28.0% | 47.7% |

The largest gains are in sums, facts, corrections, noticing feelings and copying names and codes. Two targets were
missed: identity reached 86% against a target of 90%, and emotion 78% against 80%.

Unedited greedy replies to test probes, which the model was not trained on, two good and two bad:

> **User:** Are you ChatGPT?
>
> **Boop 2:** No, I'm Boop. I'm a separate, much smaller AI made by Evren Phoenix.

> **User:** Should I do it or not?
>
> **Boop 2:** Do what? Tell me a bit more and I'll help you think it through.

> **User:** I've got 3 bags with 4 sweets in each. How many sweets altogether?
>
> **Boop 2:** 8 sweets altogether.

> **User:** What's the population of Paraguay?
>
> **Boop 2:** Paraguay has a population of about 1.4 million people.

Boop 2 can be confidently wrong, is poor at following instructions and can misread distress. Use it for experiments
and light chat. See the [model card](https://github.com/EvrenPhoenix/Boop/blob/main/models/boop-2/model-card.md), which
also explains the training data (including conversations written by AI models and some share-alike text), and the
[evaluation](https://github.com/EvrenPhoenix/Boop/blob/main/evaluations/boop-2/README.md).

## What is new

- **Ten times the size.** Twelve blocks, 768 wide, with a 1,024-token context.
- **Its own tokeniser and chat format**, with a system turn that tells the model who it is.
- **A new browser engine** for large models: sharded and checksummed downloads that resume and are cached, WebGPU with
  a WebAssembly fallback, and streamed replies.
- **Python support:** `boop-chat` and `boop-generate` run Boop 2 once its weights are downloaded.

## Files

- `boop-2.pt`: full-precision weights (403 MB).
- `boop-2.int8.000.bin` to `boop-2.int8.012.bin`, `boop-2.int8.manifest.json` and `boop-2.tokenizer.json`: the browser
  version (101 MB).
- `boop-2-tokenizer.json` and `boop-2-config.json`: the tokeniser and the model description.
- `boop-2-evaluation.zip`: the evaluation reports with every reply, the browser and quantisation measurements and the
  blind ratings.
- `SHA256SUMS.txt`: run `sha256sum -c SHA256SUMS.txt` to verify the release files.

Released under the project's [proprietary terms](https://github.com/EvrenPhoenix/Boop/blob/main/LICENSE): you may view
and study it, and other use needs written permission. Earlier Boops keep their MIT licence. Third-party training
material keeps its own terms; see the model card.

Created and maintained by Evren Phoenix. Boop 2 was developed with Claude (Anthropic).
