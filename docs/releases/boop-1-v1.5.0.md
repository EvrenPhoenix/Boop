# Boop-1.5

Boop-1.5 is an independent 5,034,369-parameter language model by **Evren Phoenix**. Choose it in the selector at [Chat with Boop](https://evrenphoenix.github.io/Boop/). Generation runs entirely on the visitor's device.

On 71 new prompts, Boop-1.5 passed 124 of 213 sampled replies (58.2%), compared with 65 for Boop-1.1 and 34 for Boop-1. The largest gains were in exact copying and short creative responses. Identity accuracy fell and more replies repeat training lines. Boop-1.1 stays the default. All generations remain available.

Here are two unedited greedy examples, with surrounding whitespace removed.

| User | Boop-1.5 |
|---|---|
| Write me a short story about a snail. | Once a little snail met a talking teacup. They became the best of friends. |
| What is 7 + 2 please? | 1 |

Boop can misread distress, give incorrect answers and invent names. Use it for experiments and light chat. See the [model card](https://github.com/EvrenPhoenix/Boop/blob/main/models/boop-1.5/model-card.md), [all responses](https://github.com/EvrenPhoenix/Boop/tree/main/evaluations/boop-1.5/results) and [training recipe](https://github.com/EvrenPhoenix/Boop/blob/main/training/boop-1.5/README.md).

## Files

- `boop-1.5.pt` contains full-precision weights selected at step 2,200.
- `boop-1.5.weights.bin` and `boop-1.5.manifest.json` are the same model for the version 2 browser engine.
- `boop-1.5-tokenizer.json` and `boop-1.5-config.json` describe the vocabulary and model.
- `boop-1.5-checkpoint-step2200.pt` includes optimiser, random and training state.
- `boop-1.5-datasets.zip` includes the synthetic training and refinement data, held-out splits and builders.
- `boop-1.5-evaluation.zip` includes evaluation results, scripts, training logs and parity fixtures.
- `boop-1.5-training-loss.png` plots the selected training path.
- `SHA256SUMS.txt` verifies the release files with `sha256sum -c SHA256SUMS.txt`.

After cloning the tagged source, install CPU PyTorch and run `python -m pip install -e .`, then `boop-chat --model boop-1.5`. This release uses the project's model tag convention. It needs the updated loader and browser engine.

Under the project's proprietary terms. Created and maintained by Evren Phoenix with AI-assisted implementation and synthetic dialogue development by OpenAI Codex.
