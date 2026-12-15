# Boop-1

The first Boop model: a 1,036,672-parameter character-level transformer created by Evren Phoenix
and trained from scratch on a CPU in December 2026. Read the **[model card](model-card.md)** for
what it can and cannot do.

| File | Purpose |
|---|---|
| [`model-card.md`](model-card.md) | Model card: data, training, evaluation, limitations |
| [`config.json`](config.json) | Machine-readable description: architecture, sampling defaults, training figures, every asset with its SHA-256 and download links |
| [`boop-1.pt`](boop-1.pt) | Final trained weights (PyTorch, `{"model": state_dict, "config": ...}`) |
| [`tokenizer.json`](tokenizer.json) | The 96-character vocabulary |
| [`browser/`](browser) | The same weights exported for the web app ([format](../../docs/exporting-weights.md)) |
| [`ORIGINAL-SHA256SUMS.txt`](ORIGINAL-SHA256SUMS.txt) | Checksums of the original project, as it was when training finished |
| `checkpoints/` | Not in git. `python scripts/download_assets.py` downloads the phase-1 weights and the resumable training checkpoint here |

## Use it

```bash
pip install -e .                       # from the repository root
boop-chat --model boop-1
boop-generate --model boop-1 --message "tell me a joke" --samples 3
```

```python
from boop.inference import load_boop, reply

model, tok = load_boop("boop-1")
print(reply(model, tok, [], "who made you?", temperature=0.7, top_k=15))
```

Sampling defaults (temperature 0.7, top-k 15, at most 300 characters, the last 3 exchanges as
context) are in `config.json`.

## Release

[`boop-1-v1.0.0`](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-1-v1.0.0) holds every
Boop-1 file: the weights, the phase-1 weights, the training checkpoint, both datasets, the
evaluation, the loss graph, the browser export and the original project archive, with
`SHA256SUMS.txt`. The same large files are kept on the
[`assets/boop-1`](https://github.com/EvrenPhoenix/Boop/tree/assets/boop-1) branch, which is never rewritten.

## Reproduce it

- Data: [`datasets/boop-1`](../../datasets/boop-1/README.md)
- Training: [`training/boop-1`](../../training/boop-1/README.md)
- Evaluation: [`evaluations/boop-1`](../../evaluations/boop-1/README.md)

These files are released and checksummed. Scripts refuse to write inside `models/`; new training
runs go to `runs/`.
