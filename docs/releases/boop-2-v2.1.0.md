# Boop 2.1

Boop 2.1 is Boop 2 trained further by **Evren Phoenix**: the same 100,682,496-parameter model, carried on from the 2.0.0
weights with new conversations. It is now the default at [Chat with Boop](https://evrenphoenix.github.io/Boop/). It is a
101 MB download, and Boop 2.0 and every earlier Boop are still in the selector.

On 55 held-out chat probes, scored automatically:

| | Passed (macro) |
|---|---|
| Boop 2.1 | 68.7% |
| Boop 2.0 | 63.5% |
| GPT-1, best prompt format found | 34.0% |

The gain over 2.0 is small and within chance on a set this size, and much of it comes from a lower temperature (0.3).
It is better at everyday chat, negation and keeping track of who did what, and **worse at taking in a correction**.

Against GPT-1 on public language tests it is ahead on HellaSwag and ARC-Easy, level on OpenBookQA, PIQA and WinoGrande,
and far behind on LAMBADA. The [model card](https://github.com/EvrenPhoenix/Boop/blob/main/models/boop-2.1/model-card.md)
gives every number, the data and the limitations.

## Files

- `boop-2.1.pt`: full-precision weights (403 MB).
- `boop-2.1.int8.000.bin` to `boop-2.1.int8.012.bin`, `boop-2.1.int8.manifest.json` and `boop-2.1.tokenizer.json`: the
  browser version (101 MB).
- `boop-2.1-tokenizer.json` and `boop-2.1-config.json`: the tokeniser and the model description.
- `boop-2.1-evaluation.zip`: the evaluation results with every reply.
- `SHA256SUMS.txt`: run `sha256sum -c SHA256SUMS.txt` to verify the release files.

Released under the project's [proprietary terms](https://github.com/EvrenPhoenix/Boop/blob/main/LICENSE): you may view
and study it, and other use needs written permission. Third-party training material keeps its own terms; see the model
card.

Created and maintained by Evren Phoenix. Boop 2.1 was developed with Claude (Anthropic).
