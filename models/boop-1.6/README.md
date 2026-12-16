# Boop-1.6

Boop-1.5, trained further by Evren Phoenix's Boop project to understand conversations better. See the [model card](model-card.md), [architecture](architecture.md), [evaluation](../../evaluations/boop-1.6/README.md) and [training recipe](../../training/boop-1.6/README.md).

Boop-1.6 is the default on the [website](https://evrenphoenix.github.io/Boop/) and in the local tools. From the repository root:

```bash
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -e .
boop-chat                       # Boop-1.6 is the default
boop-generate --model boop-1.6 --message "who made you?" --temperature 0
(cd models/boop-1.6 && sha256sum -c SHA256SUMS.txt)
python scripts/download_assets.py boop-1.6 --all
```

[config.json](config.json) identifies the [PyTorch weights](boop-1.6.pt), [vocabulary](tokenizer.json) (identical to Boop-1.5's), [browser export](browser/) and release assets. [SHA256SUMS.txt](SHA256SUMS.txt) covers the five local model files.

The [versioned release](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.6.0) adds:
- the complete training checkpoint at the released step;
- dataset v5;
- the evaluation with every reply;
- the training logs and the loss plot.

The [asset branch](https://github.com/EvrenPhoenix/Boop/tree/assets/boop-1.6) is the download fallback, and it also keeps the training state at the end of each of the four phases.
