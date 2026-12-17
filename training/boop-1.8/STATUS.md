# Boop-1.8: paused research experiment

**Status: paused on 17 December 2026 at the owner's request, to prioritise Boop 2.** Boop-1.8 is not released. Its weights are not published, the website still serves Boop-1.7 as the default, and Boop-1, 1.1, 1.5, 1.6 and 1.7 are unchanged (all 50 of their files were checked against their recorded SHA-256 checksums when it was paused).

## What was finished

- Dataset v7 ([datasets/boop-1.8/v7](../../datasets/boop-1.8/v7)), the leakage check, and a new test set frozen by SHA-256 ([evaluations/boop-1.8/FROZEN.json](../../evaluations/boop-1.8/FROZEN.json)). **The test set was never used**: no Boop-1.8 weights have been scored on it.
- Decision rules fixed before training ([evaluations/boop-1.8/RULES.md](../../evaluations/boop-1.8/RULES.md)).
- A two-GPU trainer ([train.py](train.py)): DistributedDataParallel, float16 with loss scaling on the T4, rolling checkpoints. Save and resume were tested on the CPU (bit-identical) and on Kaggle.
- The size pilot on Kaggle's GPU T4 x2 ([evaluations/boop-1.8/pilot](../../evaluations/boop-1.8/pilot)): **Boop-1.8 keeps Boop-1.7's size, 8 layers and 10,942,209 parameters**. On development probes the pilot weights scored 75.0% sampled, against Boop-1.7's 60.8%.
- The main training run ([plan.json](plan.json), [kaggle/main.py](kaggle/main.py)): 4,608 steps, 301,989,888 tokens of 1,024-token windows, 26.5 minutes on two T4s, finished as planned. Logs: [logs/main-train.log](logs/main-train.log).

## What was not done

- Choosing a checkpoint from the 15 weight snapshots by the fixed rule. None of the snapshots or the final weights have been scored on development probes.
- Test evaluation against earlier generations, the int8 decision, browser parity fixtures and benchmark, packaging, docs and release.

## Main-run metrics (from the training log; not a selection result)

Validation loss on 40 fixed windows of each source (dev items), measured during training:

| Step | Tokens | Dialogue | Long conversations | Names | Books |
|---|---|---|---|---|---|
| 430 | 28.2M | 1.5234 | 1.4268 | 1.1085 | 3.3331 |
| 980 | 64.2M | 1.5548 | 1.4537 | 1.0966 | 3.3135 |
| 1,540 | 100.9M | 1.5788 | 1.4728 | 1.1043 | 3.3188 |
| 2,100 | 137.6M | 1.6054 | 1.4900 | 1.1164 | 3.3326 |
| 2,660 | 174.3M | 1.6115 | 1.5011 | 1.1045 | 3.3627 |
| 3,220 | 211.0M | 1.6169 | 1.5046 | 1.1103 | 3.3772 |
| 3,780 | 247.7M | 1.6417 | 1.5291 | 1.1281 | 3.3773 |
| 4,340 | 284.4M | 1.6640 | 1.5477 | 1.1298 | 3.3807 |

The training loss fell to 0.459 by step 4,600. Validation loss was lowest at the first measurement and rose afterwards, as in the pilot: the model fits dataset v7's training phrasings more closely than its held-out ones. If the work resumes, choose the checkpoint from the snapshots by the fixed rule (development probes), and consider a shorter or lower-rate run or more varied data.

Throughput: about 200,000 tokens/s on both T4s, compiled, at 5.0 GB peak memory per GPU.

## Where the weights are

Kept privately on the owner's Kaggle account. Nothing is in this repository or in a release.

- The `boop18-main` notebook's output (version 1).
- A copy in the private Kaggle dataset `boop18-checkpoints`:
  - two resumable checkpoints, steps 4,440 and 4,608: weights, AdamW state, loss scaler, step, tokens, next data window, plan and log;
  - the final weights;
  - 15 weight snapshots, one every 20M tokens;
  - the logs.
- SHA-256 checksums: [logs/main-SHA256SUMS.txt](logs/main-SHA256SUMS.txt).

The step-4,608 checkpoint was downloaded back from the dataset, matched its checksum, and loaded into the model, optimiser and loss scaler with the trainer's own loader. The learning-rate schedule is a function of the plan and the token count, both stored in the checkpoint.

To continue training, attach the dataset to a Kaggle notebook and pass `--resume-from` with its `checkpoints` folder. To score the snapshots, run [select_checkpoint.py](select_checkpoint.py) on them.

## Compute used

Kaggle GPU T4 x2 sessions on 17 December 2026, from push to completion:

| Session | Minutes |
|---|---|
| Smoke test | 19 |
| Size pilot | 49 |
| Main run | 28 |
| **Total** | **about 1.6 hours** |

There was also a one-minute GPU check before these. Camber was not used for Boop-1.8 compute; an earlier CPU pilot ran on this project's machine and was discarded.
