# Adding a new model generation

Each generation (Boop-1, Boop-2, Boop-3…) is a self-contained experiment with its own data,
training recipe, evaluation and release. Released generations are never modified; improvements go
into a new model version or a new generation. Boop-1.1 is the worked example of a new version: Boop-1
trained further from its released checkpoint, in its own folders (`models/boop-1.1`,
`datasets/boop-1.1`, `training/boop-1.1`, `evaluations/boop-1.1`), and released as `boop-1-v1.1.0`.
Boop-1.6 is a second example: Boop-1.5 trained further in phases, chosen by development checks that
never touch the final probes, and compared with every earlier model on the same probes and seeds.
Boop-1.7 is the example of a new model trained from scratch with its own tokeniser and architecture,
which needed a new browser format (version 3), and of training split across two machines.

## Layout

Create one folder per area, named after the model id:

```
models/boop-2/            config.json, model-card.md, README.md, tokenizer.json, weights, browser/
datasets/boop-2/          dataset scripts and SHA256SUMS.txt
configs/models/boop-2.json  the training recipe for the shared trainer (training/common, gpu, tpu)
evaluations/boop-2/       evaluate.py and the published results
docs/releases/boop-2-v1.0.0.md
```

Shared code belongs in `src/boop/`. If Boop-2 changes the architecture, add it as a new module or a
new configuration option. Do not change the behaviour of code that loads an existing generation:
`tests/` must keep passing for every released model.

## Steps

1. **Data.** Write a deterministic dataset script (fixed random seed, no network access). Record
   checksums in `datasets/boop-2/SHA256SUMS.txt` and add the version to `tests/test_datasets.py`.
2. **Benchmark.** Measure throughput on the training hardware first
   (`benchmarks/cpu_training.py` is a template) and plan the number of steps from it.
3. **Train** with the shared training system ([Training Boop](training.md)): a model config in
   `configs/models/`, then Notebook A (GPU) or B (TPU). Checkpoints resume across sessions and back-ends.
   Keep the final resumable checkpoint: it is a release asset. (Boop 1.x models used their own
   `training/boop-1*/train.py` scripts, kept as they were.)
4. **Evaluate** on held-out data and behaviour probes, including prompts that do not appear in the
   training data. Report failures as well as successes ([Evaluating models](evaluating-models.md)).
5. **Publish the files.**
   - Copy the final weights into `models/boop-2/` (weights over about 20 MB go only in the release
     and the `assets/boop-2` branch; set `"in_repository": false` in `config.json`).
   - Write `config.json` with every asset's SHA-256, size and download URLs (copy Boop-1.1's as a template).
   - Export for the browser: `boop-export --model boop-2` ([format](exporting-weights.md)).
   - Generate parity fixtures for the web engine: `python scripts/make_parity_fixtures.py --model boop-2`.
6. **Register** the model in `models/registry.json` with `"status": "available"`. The web app's
   model selector and the Python tools pick it up from there. Move `"default": true` only when the
   new model is better for most people.
7. **Document**: model card (data, training, evaluation, limitations, intended use), model README,
   training recipe, release notes, and a line in `CHANGELOG.md` and in the main README's generation table.
8. **Release** with the *Release a model* workflow ([Releasing](releasing.md)).

## Model card checklist

- Who made it, when, and the licence
- Architecture, parameter count (measured, not estimated), tokeniser and context length
- Training data: where it came from, its size, how it was split, and its known biases
- Training: hardware, steps, time, optimiser, learning-rate schedule, and the loss curve
- Evaluation: method, numbers, sample outputs, and comparison with the previous generation
- Limitations and risks, stated plainly
- Checksums of the released files
