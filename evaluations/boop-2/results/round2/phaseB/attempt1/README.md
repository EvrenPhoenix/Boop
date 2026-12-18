# Phase B, attempt 1 (boop2-round2b v1, 15:09 to 15:47 UTC, 0.61 GPU h)

**What happened**
- k1 stopped on the trainer's deadline at update 440 of 515.
- c5ctrl stopped on the same deadline at update 20.
- c5k1 was therefore skipped.

**Why.** The plan's per-run limits (1.2 h and 0.6 h) were passed as `--max-hours`. The trainer subtracts the T4
configuration's 40-minute safety margin, meant for 12-hour sessions, from that figure. The runner then deleted k1's
resume checkpoint because it checked only that weights existed, not that training had finished.

**Fixed in the runner.**
- The safety margin is now added to each run's limit.
- Checkpoints are kept unless training finished.
- Each run records `finished` and `stopped_because`.

**Kept from this attempt**
- Boop-1.7's DEV/DEV2 baseline (`../dev2_boop17.json`).
- k1's logs to update 440: general held-out bits per byte peaked at +0.95% (update 200) and was +0.42% at update 400;
  focus held-out fell from 0.964 to 0.893.
