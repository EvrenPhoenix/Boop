# Boop 2.1

Released under the project's [proprietary terms](../../LICENSE).

Boop 2.1 is [Boop 2](../boop-2/README.md) trained further by Evren Phoenix's Boop project: the same 100,682,496
parameters, architecture and tokeniser, carried on from the 2.0.0 weights. See the [model card](model-card.md),
[architecture](../boop-2/architecture.md) and [training guide](../../docs/training.md).

It is the default on the [website](https://evrenphoenix.github.io/Boop/) and in the local tools. The PyTorch weights
(403 MB) are too large for git, so fetch them from the release first. From the repository root:

```bash
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -e .
python scripts/download_assets.py boop-2.1      # boop-2.1.pt, checksum verified
boop-chat                                       # Boop 2.1 is the default
boop-generate --model boop-2.1 --message "who made you?" --temperature 0
(cd models/boop-2.1 && sha256sum -c SHA256SUMS.txt)
```

[config.json](config.json) identifies the weights, the [tokeniser](tokenizer.json), the [browser export](browser/) and
the release assets. The browser export holds 8-bit weights and can be rebuilt from `boop-2.1.pt`:

```bash
python -m boop.export2 --weights models/boop-2.1/checkpoints/boop-2.1.pt --tokenizer models/boop-2.1/tokenizer.json \
    --format int8 --out runs/boop-2.1/browser --model-id boop-2.1 --system-prompt v1 \
    --decoding '{"temperature":0.3,"top_k":15,"rep_penalty":1.3,"rep_exempt":true}'
```
