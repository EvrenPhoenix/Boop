# Evaluating models

Boop's evaluations aim to show what a model really does, including what it gets wrong.

## What to measure

1. **Validation loss** on the full held-out split, in nats per character (or per token), with the
   random-guessing baseline (ln of the vocabulary size) for scale. If the validation data comes from
   the same templates as the training data, say so: the number then measures fit to that small world,
   not general language ability.
2. **Behaviour probes.** For each skill, a set of prompts each sampled several times (Boop-1 used 10
   samples at temperature 0.7), scored strictly by a rule written before the results are seen.
   Include *unseen* phrasings and test values (such as names) that never occur in the training data,
   so that the probes measure generalisation rather than memory.
3. **Samples.** A readable report of real outputs, good and bad, with the sampling settings.
4. **Comparison** with the previous checkpoint or generation on the same probes.

## Rules

- Keep the scoring strict. A lenient check that counts lucky matches inflates results; Boop-1's
  probes were tightened for this reason before any numbers were published.
- Never edit outputs. Report every probe, including those that score 0.
- Record seeds and settings so that a run can be repeated.
- Write new results to `runs/`. Published results under `evaluations/` change only on purpose, with
  `--allow-overwrite-published`.

## Boop-1

```bash
python datasets/boop-1/v2/build_dataset.py
python evaluations/boop-1/evaluate.py --out runs/eval/boop-1
```

The script reports validation loss over the whole v2 validation split, ten behaviour probes and
sample replies, and writes `results.json` and `samples.md`. Published results:
[final weights](../evaluations/boop-1/final/samples.md) and
[phase-1 weights](../evaluations/boop-1/phase1/samples.md).

## Boop-1.1

```bash
python datasets/boop-1/v2/build_dataset.py && python datasets/boop-1.1/v3/build_dataset.py
python evaluations/boop-1.1/evaluate.py --model boop-1=models/boop-1/boop-1.pt \
    --model boop-1.1=models/boop-1.1/boop-1.1.pt --out runs/eval/boop-1.1
```

This compares any number of models on held-out probes with identical prompts, settings and seeds,
and reports each difference with a 95% bootstrap interval. It is the template for comparing a new
model with the one before it. Published results:
[report](../evaluations/boop-1.1/README.md) and [samples](../evaluations/boop-1.1/results/samples.md).

## Automated checks

The test suite (`python -m pytest`) is not an evaluation of quality. It checks that the released
files are intact and behave identically everywhere: checksums, parameter count, deterministic
generation, the browser export and engine parity, dataset regeneration and checkpoint resume.
