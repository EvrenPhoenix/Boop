# Boop-1.7

A new Boop, trained from scratch by Evren Phoenix's Boop project with its own byte-level tokeniser: 10,942,209 parameters and a 512-token context. See the [model card](model-card.md), [architecture](architecture.md), [evaluation](../../evaluations/boop-1.7/README.md) and [training recipe](../../training/boop-1.7/README.md).

Boop-1.7 is the default on the [website](https://evrenphoenix.github.io/Boop/) and in the local tools. From the repository root:

```bash
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -e .
boop-chat                       # Boop-1.7 is the default
boop-generate --model boop-1.7 --message "who made you?" --temperature 0
(cd models/boop-1.7 && sha256sum -c SHA256SUMS.txt)
python scripts/download_assets.py boop-1.7 --all
```

[config.json](config.json) identifies the [PyTorch weights](boop-1.7.pt), the [tokeniser](tokenizer.json), the [browser export](browser/) and the release assets. [SHA256SUMS.txt](SHA256SUMS.txt) covers the five local model files.

The browser export holds 8-bit weights (one scale per matrix row), which met the quality rule in the [evaluation](../../evaluations/boop-1.7/README.md). It can be rebuilt exactly from `boop-1.7.pt`, and a 32-bit export made the same way:

```bash
python training/boop-1.7/package.py --selected runs/boop-1.7/exchange/global-v19.pt \
    --checkpoint runs/boop-1.7/coordinator/checkpoint.pt --int8 --also-fp32 browser-fp32
```

The [versioned release](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.7.0) adds:

- the complete training state at the end of training, in two files:
  - `boop-1.7-checkpoint-step24928.pt` (weights, merge base, schedule position, data and random states, history);
  - `boop-1.7-optimiser-step24928.pt` (AdamW moments);
- dataset v6 with the focus and names sets and the book text;
- the evaluation with every reply from all five models, development and selection results, and both machines' training logs;
- the loss plot.

To continue training from the release, put the two training-state files together as described in the [training recipe](../../training/boop-1.7/README.md#resuming). The [asset branch](https://github.com/EvrenPhoenix/Boop/tree/assets/boop-1.7) is the download fallback.
