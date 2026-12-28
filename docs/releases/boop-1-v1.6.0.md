# Boop-1.6

Boop-1.6 is a 5,034,369-parameter language model by **Evren Phoenix**. It is Boop-1.5 trained further to understand conversations better. It is now the default at [Chat with Boop](https://evrenphoenix.github.io/Boop/). Generation runs entirely on the visitor's device, and Boop-1, Boop-1.1 and Boop-1.5 are all still in the selector.

On 154 held-out probes, Boop-1.6 passed 70.5% of sampled replies. Boop-1.1 passed 37.7%, Boop-1.5 32.9% and Boop-1 17.1%. The largest gains are in:
- telling the user and Boop apart;
- following corrections;
- recalling details from earlier turns;
- exact copying;
- negation;
- saying "I don't know" instead of guessing.

Arithmetic is still wrong almost every time. Boop sometimes takes "I'm furious" for a name, misses anger, and mixes up names that are ordinary words with her own.

The conversation that started this release, as Evren had it with Boop-1.5:

> **User:** Hi
>
> **Boop-1.5:** Hi! It's me, Boop-1.5! Nice to see you! twirls
>
> **User:** I'm Boop, not you.
>
> **Boop-1.5:** I'm sorry. Thanks for telling me.
>
> **User:** So who am I?
>
> **Boop-1.5:** Sunddddond!

Given exactly the same conversation, Boop-1.6 answers: **"You're Boop! We have the same name."**

That is its unedited greedy reply, and all five sampled replies were also right. Boop can misread distress, give incorrect answers and invent words. Use it for experiments and light chat. See the [model card](https://github.com/EvrenPhoenix/Boop/blob/main/models/boop-1.6/model-card.md), [evaluation with every reply](https://github.com/EvrenPhoenix/Boop/blob/main/evaluations/boop-1.6/README.md) and [training recipe](https://github.com/EvrenPhoenix/Boop/blob/main/training/boop-1.6/README.md).

The web app also reads long conversations about twice as fast before replying, for every model. Its new default memory for Boop-1.6 is six earlier exchanges.

## Files

- `boop-1.6.pt`: full-precision weights, selected at update 15,300 (end of phase 3).
- `boop-1.6.weights.bin` and `boop-1.6.manifest.json`: the same model for the version 2 browser engine.
- `boop-1.6-tokenizer.json` and `boop-1.6-config.json`: the vocabulary (unchanged from Boop-1.5) and the model description.
- `boop-1.6-checkpoint-step15300.pt`: the complete training state at the released step, which resumes into phase 4.
- `boop-1.6-datasets.zip`: dataset v5 with its splits, tags, builder, development checks and checksums.
- `boop-1.6-evaluation.zip`: the probes, scorer, results and every reply from all four models, plus training code, logs, selection and the parity fixture.
- `boop-1.6-training-loss.png`: loss and development checks across all four phases.
- `SHA256SUMS.txt`: run `sha256sum -c SHA256SUMS.txt` to verify the release files.

After cloning the tagged source, install CPU PyTorch and run `python -m pip install -e .`, then `boop-chat`.

Under the project's proprietary terms. Created and maintained by Evren Phoenix. Boop-1.5 was developed with OpenAI Codex. Boop-1.6 was developed with Claude (Anthropic).
