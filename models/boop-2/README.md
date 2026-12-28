# Boop 2

Released under the project's [proprietary terms](../../LICENSE); earlier Boops keep their MIT licence.

The first Boop 2, trained from scratch by Evren Phoenix's Boop project: 100,682,496 parameters, its own byte-level
tokeniser and a 1,024-token context. See the [model card](model-card.md), [architecture](architecture.md),
[evaluation](../../evaluations/boop-2/README.md) and [training guide](../../docs/training.md).

Boop 2 is the default on the [website](https://evrenphoenix.github.io/Boop/) and in the local tools. The PyTorch weights
(403 MB) are too large for git, so fetch them from the release first. From the repository root:

```bash
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -e .
python scripts/download_assets.py boop-2        # boop-2.pt, checksum verified
boop-chat                                       # Boop 2 is the default
boop-generate --model boop-2 --message "who made you?" --temperature 0
(cd models/boop-2 && sha256sum -c SHA256SUMS.txt)
```

The Python sampler has no quantisation and reads the whole model into memory (about 1 GB). Boop-1.7 and earlier Boops
remain available with `--model`.

[config.json](config.json) identifies the weights, the [tokeniser](tokenizer.json), the [browser export](browser/) and
the release assets. The browser export holds 8-bit weights (one scale per matrix row), which met the quality rule fixed
before training. It can be rebuilt from `boop-2.pt`:

```bash
python -m boop.export2 --weights models/boop-2/checkpoints/boop-2.pt --tokenizer models/boop-2/tokenizer.json \
    --format int8 --out runs/boop-2/browser --system-prompt v1 \
    --decoding '{"temperature":0.5,"top_k":15,"rep_penalty":1.3,"rep_exempt":true}'
```

The [versioned release](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-2-v2.0.0) holds the weights, the browser
files, the tokeniser, the configuration and the evaluation reports with every reply.
