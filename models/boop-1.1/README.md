# Boop-1.1

Boop-1, refined: the same 1,036,672-parameter character-level transformer and the same personality,
created by Evren Phoenix. It was trained further, from Boop-1's released checkpoint, to remember
names, notice feelings and follow up. Read the **[model card](model-card.md)** for what improved and
what did not. Boop-1 itself is unchanged, in [`models/boop-1`](../boop-1/README.md).

| File | Purpose |
|---|---|
| [`model-card.md`](model-card.md) | Model card: data, training, evaluation against Boop-1, limitations |
| [`config.json`](config.json) | Machine-readable description: architecture, base model, sampling defaults, training figures, every asset with its SHA-256 and download links |
| [`boop-1.1.pt`](boop-1.1.pt) | Final weights (PyTorch, `{"model": state_dict, "config": ...}`, the same format as Boop-1) |
| [`tokenizer.json`](tokenizer.json) | The 96-character vocabulary (identical to Boop-1's) |
| [`browser/`](browser) | The same weights exported for the web app ([format](../../docs/exporting-weights.md)) |
| `checkpoints/` | Not in git. `python scripts/download_assets.py boop-1.1` downloads the resumable training checkpoint here |

## Use it

```bash
pip install -e .                       # from the repository root
boop-chat --model boop-1.1
boop-generate --model boop-1.1 --message "hi, i'm Juniper" --samples 3
```

```python
from boop.inference import load_boop, reply

model, tok = load_boop("boop-1.1")
print(reply(model, tok, [], "my name is Juniper", temperature=0.7, top_k=15))
```

The sampling defaults are the same as Boop-1's: temperature 0.7, top-k 15, at most 300 characters,
and the last 3 exchanges as context.

## Release

[`boop-1-v1.1.0`](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.1.0) holds every
Boop-1.1 file, with `SHA256SUMS.txt`:
- the weights;
- the training checkpoint;
- the dataset;
- the evaluation;
- the loss graph;
- the browser export.

The same large files are kept on the
[`assets/boop-1.1`](https://github.com/EvrenPhoenix/Boop/tree/assets/boop-1.1) branch, which is never
rewritten. That branch also holds the checkpoint saved at the end of each training phase.

## Reproduce it

- Data: [`datasets/boop-1.1`](../../datasets/boop-1.1/README.md)
- Training: [`training/boop-1.1`](../../training/boop-1.1/README.md)
- Evaluation: [`evaluations/boop-1.1`](../../evaluations/boop-1.1/README.md)

These files are released and checksummed. Scripts refuse to write inside `models/`. New training
runs go to `runs/`.
