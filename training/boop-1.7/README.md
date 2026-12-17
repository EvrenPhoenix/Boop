# Training Boop-1.7

Boop-1.7 (10,942,209 parameters, [architecture](../../models/boop-1.7/architecture.md)) was trained from random initialisation on two machines at once, on 16 December 2026, from 09:49 to 20:04 UTC. The released weights are the merged weights at 264.9M tokens (global v19, 19:28 UTC), chosen by the rule in [select_checkpoint.py](select_checkpoint.py) on development probes only.

| Machine | Role | Precision | Threads | Throughput | Tokens in the released weights |
|---|---|---|---:|---:|---:|
| This project's cloud CPU (4-core Intel Xeon, Sapphire Rapids, no GPU) | Coordinator: trains, merges, evaluates, saves | bfloat16 autocast | 3 | about 5,500 tokens/s | 191.3M |
| Camber XXSmall notebook node (AMD EPYC 7R13, 3.5 CPUs, 14 GiB), free Student allowance | Worker: trains | float32 (this CPU has no bfloat16) | 4 | about 2,600 tokens/s | 73.6M |

![Training loss and held-out bits per byte](logs/loss.png)

## Method: local SGD with checkpoint exchange

Both machines run the same [train.py](train.py) with the same [plan](plan.json), data and tokeniser (all checked by SHA-256):

1. Every 10 minutes (30 at first), the worker saves two files:
   - its weights and the number of tokens it has trained since its base version (`worker-vNNNN-sNNNN.pt`);
   - a SHA-256 sidecar.
2. [sync.sh](camber/sync.sh) copies new files between the machines through Camber Stash every minute. It accepts a file only when its SHA-256 matches its sidecar.
3. Every 30 minutes the coordinator merges. For each base version not yet merged, it:
   - takes the newest worker file;
   - subtracts the base the worker started from (or the part already merged);
   - averages its own change and the worker's change, weighted by the tokens behind each (outer learning rate 1, no momentum).

   The result is `global-vN.pt`.
4. The worker adopts the newest global version and carries on.

Each side keeps its own AdamW state. Both save a complete checkpoint every round (weights, optimiser moments, step, token counts, merge history, random states), so either can stop and resume. A resume was tested on Camber before training started.

**Keeping the Camber node running.** The Camber notebook node stops when its session is idle, which also stops the worker. Free accounts cannot start Camber jobs, so the worker runs on the notebook node itself. A small Camber agent runs the launcher there on request, and every 12 minutes [keepalive.sh](camber/keepalive.sh) asks it to run [launch_worker.sh](camber/launch_worker.sh). The launcher:
- starts the worker only if it is not already running;
- never runs it past a fixed end time;
- has the node write its own status file, which is downloaded and recorded.

The agent's reply is not trusted: once, it described output that the node never produced.

## Schedule

| Phase | Tokens | Data mix | Learning rate |
|---|---:|---|---|
| A: language | 30M | Books 100% | Warm-up over 2M tokens to 1.5 × 10⁻³ |
| B: conversation | 150M | Dialogue 85%, books 15% | 1.5 × 10⁻³ |
| C: consolidation | 70M | Dialogue 70%, focus 20%, books 10% | Linear decay over 200M–250M to 1.5 × 10⁻⁴ |
| D: names | 30M | Names 45%, dialogue 35%, focus 10%, books 10% | 3 × 10⁻⁴ falling linearly to 1.5 × 10⁻⁴ |

- AdamW, β = (0.9, 0.95), weight decay 0.1 on matrices only, gradient clipping 1.0.
- Batches of 16 sequences of 512 tokens. Each sequence starts at the beginning of a conversation or book paragraph.
- In dialogue, Boop's tokens have full weight and the user's tokens weight 0.3. Boop learns mainly to reply, but still models what people say.

Two changes were made during training. Both were decided from the development probes; the test probes were not read until the weights had been chosen.

1. **Focus set, from phase C.** By 114M tokens (v9), names and sums had stopped improving on the development probes: 40% and 10%. The plan, which `train.py` re-reads every round, gained a [focus set](../../datasets/boop-1.7/README.md#focus-and-names-sets) for phase C. It comes from the same generator, weighted towards names, copying and sums. Phase C started at 180M tokens with it.
2. **Phase D, names.** After phase C the development pass rate was 61.8%, but names were at 50%.
   - The model cut new names short or swapped them for names it had memorised: "Darragh" became "Darra", then "Darren".
   - A check of the copy head showed why. It found the right next piece, but its gate (about 0.65) lost to the language model's confident guess that the name had ended.
   - Dataset v6 draws names from a fixed pool of about 1,700, each seen thousands of times. The [names set](../../datasets/boop-1.7/README.md#focus-and-names-sets) invents most names afresh and uses each once, so a name can only be repeated by copying.
   - Phase D was added as a new phase with its own learning rate, so the schedule up to 250M tokens is unchanged and nothing warms up again. After 16.5M tokens of it, the copy gate was about 0.9, names were at 75% and the overall development rate was 78.2%.

## Merges

| Global | Time (UTC) | Tokens | Coordinator tokens | Worker tokens |
|---|---|---:|---:|---:|
| v1 | 10:18 | 7.8M | 7.50M | 0.34M |
| v2 | 10:52 | 20.1M | 7.56M | 4.71M |
| v3 | 11:23 | 34.7M | 9.85M | 4.72M |
| v4 | 11:53 | 45.0M | 10.29M | 0 |
| v5 | 12:23 | 56.2M | 10.20M | 1.02M |
| v6 | 12:53 | 69.8M | 10.49M | 3.15M |
| v7 | 13:23 | 84.5M | 10.02M | 4.71M |
| v8 | 13:54 | 99.2M | 9.92M | 4.71M |
| v9 | 14:24 | 113.7M | 9.85M | 4.62M |
| v10 | 14:54 | 128.7M | 10.52M | 4.55M |
| v11 | 15:24 | 143.5M | 10.10M | 4.70M |
| v12 | 15:54 | 158.5M | 10.28M | 4.74M |
| v13 | 16:24 | 173.1M | 9.87M | 4.72M |
| v14 | 16:54 | 188.0M | 10.09M | 4.73M |
| v15 | 17:24 | 202.5M | 9.98M | 4.55M |
| v16 | 17:54 | 216.5M | 10.51M | 3.52M |
| v17 | 18:24 | 232.7M | 11.42M | 4.74M |
| v18 | 18:54 | 248.4M | 11.03M | 4.69M |
| **v19** | **19:28** | **264.9M** | **11.80M** | **4.69M** |
| v20 | 19:58 | 277.3M | 10.85M | 1.56M |

The coordinator stopped at its 280M-token mark at 20:04. Its last 2.1M tokens are in the training state but not in a global version.

Camber's node stopped several times when its session went idle:
- **Twice in the late morning, before the keepalive existed.** v4 received nothing from Camber, and v5 only 1.0M tokens. One worker file (`worker-v0002-s0005.pt`, about 1.0M tokens) arrived after its base version had dropped out of the merge window, so it was not merged.
- **Twice in phase D (about 19:37–19:49 and after 19:58).** Each time the worker resumed from its own checkpoint, or the run ended.

In all, 75.2M of the 277.3M merged tokens (27%) were trained on Camber.

## Checkpoint selection

The rule was fixed before any candidate was scored:
1. the highest sampled pass rate on the 173 development probes;
2. then the greedy pass rate;
3. then the lower bits per byte on held-out dialogue.

Candidates were every global version from the start of the decay (v15) to the last (v20). The [selection record](../../evaluations/boop-1.7/results/selection.json) gives:

| Global | Tokens | Sampled | Greedy |
|---|---:|---:|---:|
| v15 | 202.5M | 53.8% | 56.6% |
| v16 | 216.5M | 53.8% | 54.3% |
| v17 | 232.7M | 60.9% | 57.8% |
| v18 (end of phase C) | 248.4M | 61.8% | 62.4% |
| **v19** | **264.9M** | **78.2%** | **79.2%** |
| v20 | 277.3M | 75.5% | 78.0% |

Boop-1.6 scores 66.1% sampled on the same development probes. Earlier checks during training gave:

| Global | Sampled |
|---|---:|
| v3 | 25.8% |
| v5 | 44.3% |
| v7 | 48.2% |
| v9 | 45.1% |
| v12 | 55.7% |

## Packaging and context length

[package.py](package.py) writes the model folder from the selected global version. It sets the released context to **512 tokens**, the training sequence length, because positions 512–1,023 were never trained. On held-out dialogue, scored inside a 1,024-token window, the loss is:

| Positions | Nats per token |
|---|---:|
| 256–512 | 0.95 |
| 512–768 | 2.76 |
| 768–1,024 | 5.69 |

The development replies are identical either way: all 173 probes fit in 512 tokens.

## Compute

| | Hardware | Wall-clock | Used for |
|---|---|---|---|
| This project's cloud CPU | 4-core Intel Xeon | 10 h 15 min of training (3 threads) | Coordinator: 202.2M tokens; also tokeniser, data, evaluation, browser export |
| Camber, Student plan (free) | XXSmall notebook node | About 8 h 20 min this run (11:38–about 19:58 UTC, when the node was up), plus 2.0 h earlier for set-up and benchmarks | Worker: 75.2M tokens |

Camber's usage page counts session time against a free allowance of 40 hours a month. It showed 2.02 hours before this training session. The training session itself had not been counted when last seen, so the total of about 10.4 hours is an estimate. Nothing was bought, no plan was upgraded, and no billable resource was created.

## Reproducing

```
python datasets/boop-1.7/v6/books.py --raw RAW --out books.txt
python datasets/boop-1.7/v6/build_dataset.py --out v6
python datasets/boop-1.7/v6/build_focus.py --out focus --probes-dir v6
python datasets/boop-1.7/v6/build_names.py --out names --probes-dir v6
python training/boop-1.7/prepare_data.py --tokeniser models/boop-1.7/tokenizer.json --out data17 \
    --text books=books.txt --dialogue dialogue=v6/train.txt,v6/val.txt \
    --dialogue focus=focus/train.txt,focus/val.txt --dialogue names=names/train.txt,names/val.txt
python training/boop-1.7/train.py --role solo --data data17 --run runs/boop-1.7 --bf16 --threads 4
```

`--role coordinator` and `--role worker` with a shared `--exchange` folder split the same run across machines, as here. A single machine sees the same data mix but not the same batches, so its weights will differ.

## Resuming

The release holds the training state at the end of training, in two files under GitHub's 100 MB limit. Together they resume the coordinator; this was tested from the released files, and step 24,928 continued with the loss and learning rate where they left off.

```python
import torch
state = torch.load("boop-1.7-checkpoint-step24928.pt", weights_only=False)
state["opt"] = torch.load("boop-1.7-optimiser-step24928.pt", weights_only=False)["opt"]
torch.save(state, "run/checkpoint.pt")   # then: sha256sum checkpoint.pt > checkpoint.pt.sha256 (inside run/)
```

```
python training/boop-1.7/train.py --role solo --data data17 --run run --plan PLAN_WITH_MORE_TOKENS
```

The merge bookkeeping (`prev_bases`, `worker_prev`) is left out of the released state: it only serves worker files made before the last merge.

## Logs

[logs/loss.png](logs/loss.png) is drawn by [plot_loss.py](plot_loss.py) from the logs in the release's evaluation archive:
- the coordinator's log;
- the worker's logs (Camber overwrote one log on restart, so the worker's record from about 12:15 to 17:25 is missing);
- the sync and keepalive logs.

The plot's held-out bits per byte comes from 24 fixed 512-token windows of each validation source.
