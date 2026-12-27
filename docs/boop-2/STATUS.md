# Boop 2 status

**27 December 2026: finishing Boop 2.** The owner has asked for Boop 2 to be completed, with the full Kaggle GPU
quota and free Colab.

| | |
|---|---|
| Phase | B, final cycle. Six times more conversation data than before |
| Live default model | Boop-1.7 (`boop-1-v1.7.0`), unchanged |
| Boop 2 public weights | None |
| Strongest Boop 2 so far | c14b with rp1.3x. Official dev 0.660, strict 0.524 (Boop-1.7: 0.528 and 0.401). Development sets only |
| FINAL benchmark | Never opened or run |
| Data | `boop2-chat-data-c15` building: c14 plus about 118,000 more open-model conversations and computed sums |
| Kaggle jobs | `boop2-chat-data-c15`, `boop2-cpt-k3` (more pre-training), `boop2-quant-c14b`, `boop-tpu-trainer` version 8 (queued) |
| Working branch | `claude/boop-2-chat` (draft PR #19, stacked on draft PR #7). Nothing merged to `main` |

## Targets and where Boop 2 stands (DEV and DEV2, best candidate)

| Target | Goal | Now | Boop-1.7 |
|---|---|---|---|
| Main benchmark | ≥ 55% | 66.0% | 52.8% |
| Identity | ≥ 90% | 91% | 71% |
| Emotion | ≥ 80% | 77% | 58% |
| Multi-turn recall | ≥ 35% | 68% | 43% |
| Repetitive replies | < 5% | 1% | 0% |

The targets are measured on DEV and DEV2 during development. The release decision uses the frozen sets once, as set out
in [RELEASE-PLAN.md](RELEASE-PLAN.md).

## What is needed from the owner

Nothing at present.
