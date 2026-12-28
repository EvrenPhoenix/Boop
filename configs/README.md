# Training configurations

Recipes for the shared training system ([guide](../docs/training.md)). Each run records the hash of the recipe it used,
so finished recipes are never edited; a new experiment gets a new file.

| Files | What they are |
|---|---|
| `models/boop-2.json` | Boop 2's architecture, tokeniser and first pre-training |
| `models/boop-2-cpt-k1.json` to `k3` | Continued pre-training; **k3** is the base of the released model |
| `models/boop-2-chat-c1.json` to `c16k` | Conversational fine-tuning experiments; **c16k** is the released one |
| `gpu/t4x1.json`, `gpu/t4x2.json` | One or two Kaggle T4 GPUs |
| `tpu/v5e-8.json` | Kaggle TPU v5e-8 |
