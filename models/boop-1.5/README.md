# Boop-1.5

A small, independently trained conversational transformer by Evren Phoenix. See the [model card](model-card.md), [architecture](architecture.md), [evaluation](../../evaluations/boop-1.5/README.md) and [training instructions](../../training/boop-1.5/README.md).

Select Boop-1.5 on the [website](https://evrenphoenix.github.io/Boop/) or use the local CLI from the repository root.

```bash
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -e .
boop-chat --model boop-1.5
boop-generate --model boop-1.5 --message "who made you?" --temperature 0
(cd models/boop-1.5 && sha256sum -c SHA256SUMS.txt)
python scripts/download_assets.py boop-1.5 --all
```

[config.json](config.json) identifies the [PyTorch weights](boop-1.5.pt), [vocabulary](tokenizer.json), [browser export](browser/) and release assets. [SHA256SUMS.txt](SHA256SUMS.txt) covers all five local model files. The [versioned release](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.5.0) includes the complete checkpoint, dataset, scripts, logs, evaluation and loss plot. The [asset branch](https://github.com/EvrenPhoenix/Boop/tree/assets/boop-1.5) is the download fallback.
