# Boop-1.8: decision rules fixed before training

Written on 17 December 2026, after the test set was frozen and while the size pilot was running, before any of its results (or any other Boop-1.8 result) had been seen. Every rule below uses only development data, except the default rule, which uses the frozen test set once.

## Size: grow or not

Boop-1.8 starts from Boop-1.7's weights. It may grow from 8 to 12 layers (15,900,929 parameters) by inserting four new layers whose output projections start at zero, so the grown model starts out computing exactly what Boop-1.7 computes.

The pilot trains both shapes side by side on this project's CPU for the same 70 minutes (two threads each), with the same data mix, learning rate and schedule. The grown model is used only if both of these hold:

1. its loss on the validation dialogue (dataset v7, dev items only) is lower than the same-size model's;
2. its sampled pass rate on the development probes is no lower than the same-size model's.

Otherwise Boop-1.8 keeps Boop-1.7's size.

### Amendment, 17 December 2026: the pilot moves to Kaggle GPUs

Written before the GPU pilot started. The CPU pilot above was stopped after 377 steps (8 layers) and 266 steps (12 layers), about 3 million and 2 million tokens, when training moved to Kaggle at the owner's request. It never ran a validation or probe evaluation; only its training-batch losses were printed. Its runs are discarded.

The pilot is repeated on Kaggle's GPU T4 x2 (two NVIDIA T4s, DistributedDataParallel, float16 with loss scaling). Equal compute now means equal time on the same machine: each shape gets the same number of minutes of training (20), and its token budget is that time multiplied by its own speed, measured for three minutes in the same Kaggle session just before, with the same settings (torch.compile, 32 windows of 1,024 tokens per GPU), so each completes the same warm-up/stable/decay schedule in about that time. Both shapes use the same data windows in the same order (window i is the same for both), the same learning rate, schedule, 1,024-token sequences and batch. The decision rule is unchanged: the two conditions above, measured on the final weights of each run, with dev data only.

## Checkpoint

The same rule as Boop-1.7 ([select_checkpoint.py](../../training/boop-1.8/select_checkpoint.py)):
1. the highest sampled pass rate on the development probes;
2. then the greedy pass rate;
3. then the lower bits per byte on the validation dialogue.

## Int8 browser download

The same rule as Boop-1.7. Offer int8 only if all of these hold, on development data:
1. the sampled pass rate on the development probes is no more than 1.5 points below the 32-bit weights';
2. bits per byte on the validation dialogue is no more than 1% higher;
3. the greedy replies match the 32-bit weights' on at least 90% of the development probes.

## Default model

Boop-1.8 becomes the website's default only if all of the following hold.

1. **Better than Boop-1.7 on the frozen test set.** Take the difference in sampled pass rate (Boop-1.8 minus Boop-1.7), paired by probe, on the core test probes: every Boop-1.8 test probe except the long-memory ones. Its 95% paired bootstrap interval (10,000 resamples) must lie above zero. Long-memory probes need more than 512 tokens of context, which Boop-1.7 does not have, so they are reported separately and do not count here.
2. **No large regression.** No family with 20 or more test probes falls by more than 10 points (sampled pass rate) from Boop-1.7's.
3. **Still small and fast enough for the browser:**
   - at most 25M parameters;
   - a download of at most 30 MB;
   - a cached generation step, in the same headless Chromium benchmark, no more than twice Boop-1.7's.

Otherwise Boop-1.8 is released as a non-default model, and the release notes say why.

Boop-1.8 is also scored on Boop-1.7's test set for continuity. Boop-1.7's test results were used only as family counts when designing dataset v7; its individual test probes were not read.
