# Boop-1.7

Boop-1.7 is a new 10,942,209-parameter language model by **Evren Phoenix**, trained from scratch with its own byte-level tokeniser. It is now the default at [Chat with Boop](https://evrenphoenix.github.io/Boop/). Generation runs entirely on the visitor's device, and Boop-1, Boop-1.1, Boop-1.5 and Boop-1.6 are all still in the selector.

On 225 held-out test probes, with the same prompts and seeds for every model, Boop-1.7 passed 72.7% of sampled replies. Boop-1.6 passed 53.3%, Boop-1.5 30.1%, Boop-1.1 32.3% and Boop-1 13.0%. The gain over Boop-1.6 is +19.4 points (95% interval +12.6 to +26.4). The largest gains are in:
- sums, from 8% to 59%;
- remembering details from earlier turns, from 13% to 59%;
- noticing feelings, including negation and sarcasm, from 54% to 76%;
- saying when it doesn't know, from 29% to 67%.

It still gets naturally worded sums wrong more often than right: 2 of 9 hand-written sums passed. It can still miss a feeling, knows few facts, and is less playful than earlier Boops.

Four unedited greedy replies to test probes, which neither model was trained on. The first is one case only: across all 8 test probes with names that are ordinary words, the two models do about equally well.

> **User:** Hello there, my name is Clover
>
> **Boop-1.7:** Hello Clover! It's nice to meet you.
>
> *(Boop-1.6: "Hi! I'm Boop! Nice to see you!")*

> **User:** I'm feeling really nervous today
>
> **User:** What's 3 plus 4?
>
> **User:** How did I say I was feeling earlier?
>
> **Boop-1.7:** You said you were feeling really nervous.
>
> *(Boop-1.6: "No, you haven't told me! What's it?")*

> **User:** I'm not angry, I'm just disappointed
>
> **Boop-1.7:** Okay, disappointed rather than angry. Oh, that's a shame. Were you really looking forward to it?

> **User:** What's 6 times 7?
>
> **Boop-1.7:** 6 x 7 is 49.

Boop can misread distress, give incorrect answers and repeat stock phrases. Use it for experiments and light chat. See:
- the [model card](https://github.com/EvrenPhoenix/Boop/blob/main/models/boop-1.7/model-card.md);
- the [evaluation with every reply](https://github.com/EvrenPhoenix/Boop/blob/main/evaluations/boop-1.7/README.md);
- the [training recipe](https://github.com/EvrenPhoenix/Boop/blob/main/training/boop-1.7/README.md).

## What is new

- **A new tokeniser.** A byte-level BPE with 3,072 entries:
  - every digit is its own token;
  - names split into ordinary pieces;
  - any character can be written.
- **A larger network.** Eight SwiGLU blocks, 320 wide, with rotary attention and Boop-1.5's copy head. Its 512-token window holds about half as much conversation again as Boop-1.6's.
- **Training on two machines.** This project's cloud CPU and a Camber XXSmall node, within Camber's free Student allowance, trained the same model at once and merged their weights every 30 minutes. 73.6M of the released model's 264.9M training tokens came from Camber.
- **A names phase.** Training showed the model memorising names instead of copying them. A final phase used names invented afresh and seen once. The development pass rate rose from 61.8% to 78.2%.
- **An 8-bit download.** 11.1 MB instead of 43.8 MB, adopted because it met a quality rule fixed in advance.

## Files

- `boop-1.7.pt`: full-precision weights, the merged weights at 264.9M tokens (global v19).
- `boop-1.7.weights.bin` and `boop-1.7.manifest.json`: the same model with 8-bit weights for the version 3 browser engine.
- `boop-1.7-tokenizer.json` and `boop-1.7-config.json`: the tokeniser and the model description.
- `boop-1.7-checkpoint-step24928.pt` and `boop-1.7-optimiser-step24928.pt`: the complete training state at the end of training, in two files. Resuming from them was tested.
- `boop-1.7-datasets.zip`: dataset v6 with its splits and probes, the focus and names sets, and the book text.
- `boop-1.7-evaluation.zip`:
  - the probes, the scorer, and every reply from all five models;
  - development and selection results, the 8-bit study and the parity fixture;
  - both machines' training logs.
- `boop-1.7-training-loss.png`: training loss of both machines and held-out bits per byte across the four phases.
- `SHA256SUMS.txt`: run `sha256sum -c SHA256SUMS.txt` to verify the release files.

After cloning the tagged source, install CPU PyTorch and run `python -m pip install -e .`, then `boop-chat`.

Under the project's proprietary terms. Created and maintained by Evren Phoenix. Boop-1.5 was developed with OpenAI Codex. Boop-1.6 and Boop-1.7 were developed with Claude (Anthropic).
