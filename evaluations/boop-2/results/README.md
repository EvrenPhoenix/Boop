# Boop 2 evaluation results

Records of past runs. The [evaluation page](../README.md) explains the scores and the [rules](../RULES.md) how models
were compared.

| Path | What it holds |
|---|---|
| `final-cycle/` | The release candidate: DEV2 runs, quantisation, browser checks and the single FINAL run (`eval_final.json`) |
| `phaseB2/` | Fine-tuning cycles 1 to 7 |
| `round2/` | Round two: first fine-tunes, the decoding penalty study and continued pre-training |
| `eval_dev.json`, `eval_test.json`, `eval_quant.json`, `*.manifest.json` | Round one, the first pre-training and fine-tune |
