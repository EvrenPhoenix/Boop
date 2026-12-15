# Boop-1 evaluation

| Path | Contents |
|---|---|
| [`evaluate.py`](evaluate.py) | Validation loss over the full v2 validation set, behaviour probes and sample generation |
| [`final/`](final/samples.md) | Results for the released weights: `results.json` (every number and reply) and `samples.md` (readable report) |
| [`phase1/`](phase1/samples.md) | The same for the phase-1 weights |

```bash
python datasets/boop-1/v2/build_dataset.py      # the validation split is needed
python evaluations/boop-1/evaluate.py           # writes to runs/eval/boop-1/
python evaluations/boop-1/evaluate.py --weights models/boop-1/checkpoints/boop-1-phase1.pt --out runs/eval/phase1
```

The published results in this folder are only rewritten with `--allow-overwrite-published`.
Probes sample each prompt 10 times at temperature 0.7, so a re-run gives similar but not identical
counts. A summary is in the [model card](../../models/boop-1/model-card.md#evaluation); the method is
described in [Evaluating models](../../docs/evaluating-models.md).
