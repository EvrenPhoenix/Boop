# Training Boop-1.7

> Training is in progress. This page describes the method; results, logs and the loss plot are added when training finishes.

Boop-1.7 (10,942,209 parameters, [architecture](../../models/boop-1.7/architecture.md)) is trained from random initialisation on two machines at once:

| Machine | Role | Precision | Threads | Throughput |
|---|---|---|---:|---:|
| This project's cloud CPU (4-core Intel Xeon, Sapphire Rapids) | Coordinator: trains, merges, evaluates, saves | bfloat16 autocast | 3 | about 5,500 tokens/s |
| Camber XXSmall node (AMD EPYC 7R13, 3.5 CPUs, free Student allowance) | Worker: trains | float32 (no bfloat16 support on this CPU) | 4 | about 2,600 tokens/s |

## Method: local SGD with checkpoint exchange

Both machines run the same [train.py](train.py) with the same [plan](plan.json), data and tokeniser (checked by SHA-256). Every 30 minutes:

1. the worker writes its weights and how many tokens it has trained since its base version (`worker-vNNNN-sNNNN.pt`), then a SHA-256 sidecar;
2. [sync.sh](camber/sync.sh) copies new files between the two machines through Camber Stash, and accepts a file only when its SHA-256 matches its sidecar;
3. the coordinator merges: for every base version not yet merged it takes the newest worker file, subtracts the base the worker started from (or the part already merged), and averages the coordinator's and the worker's changes weighted by the tokens behind each (outer learning rate 1, no momentum); the result is `global-vN.pt`;
4. the worker adopts the newest global version and carries on.

Each side keeps its own AdamW state. Each machine also saves a complete checkpoint (weights, optimiser moments, step, token counts, merge history, random states) every round, so either can be stopped and resumed; a resume test ran on Camber before training started.

## Schedule

| Phase | Tokens | Data mix |
|---|---:|---|
| A: language | 30M | Books 100% |
| B: conversation | 150M | Dialogue 85%, books 15% |
| C: consolidation | 70M | Dialogue 90%, books 10% |

- Learning rate: warm-up over 2M tokens to 1.5 × 10⁻³, constant, then linear decay to 10% over the last 20% of tokens (a warm-up–stable–decay schedule, so any checkpoint before the decay is a good starting point for more training).
- AdamW, β = (0.9, 0.95), weight decay 0.1 on matrices only, gradient clipping 1.0.
- Batches of 16 sequences of 512 tokens, each starting at the beginning of a conversation or book paragraph.
- In dialogue, Boop's tokens have full weight and the user's tokens weight 0.3: Boop learns mainly to reply, but still models what people say.

## Reproducing

```
python datasets/boop-1.7/v6/books.py --raw RAW --out books.txt
python datasets/boop-1.7/v6/build_dataset.py --out v6
python training/boop-1.7/prepare_data.py --tokeniser models/boop-1.7/tokenizer.json --out data17 \
    --text books=books.txt --dialogue dialogue=v6/train.txt,v6/val.txt
python training/boop-1.7/train.py --role solo --data data17 --run runs/boop-1.7 --bf16 --threads 4
```

`--role coordinator` and `--role worker` with a shared `--exchange` folder split the same run across machines.
