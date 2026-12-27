# Boop 2 status

**27 December 2026: finishing Boop 2.** The owner has asked for Boop 2 to be completed, with the full Kaggle GPU
quota and free Colab.

| | |
|---|---|
| Phase | B, final cycle. Six times more conversation data than before |
| Live default model | Boop-1.7 (`boop-1-v1.7.0`), unchanged |
| Boop 2 public weights | None |
| Strongest Boop 2 so far | c15b with rp1.3x at temperature 0.5. Official dev 0.739, strict 0.540 (Boop-1.7: 0.528 and 0.401). Development sets only |
| FINAL benchmark | Never opened or run |
| Data | `boop2-chat-data-c16` built: c15 without the generated 'feelings' conversations, with more of Boop's own voice |
| Kaggle jobs | `boop2-cpt-k3` (more pre-training, running), `boop2-phaseb-c12` (c16 fine-tune), `boop-tpu-trainer` version 8 (queued, not needed) |
| Working branch | `claude/boop-2-chat` (draft PR #19, stacked on draft PR #7). Nothing merged to `main` |

## Targets and where Boop 2 stands (DEV and DEV2, best candidate)

| Target | Goal | Now | Boop-1.7 |
|---|---|---|---|
| Main benchmark | ≥ 55% | 73.9% | 52.8% |
| Identity | ≥ 90% | 91% | 71% |
| Emotion | ≥ 80% | 58% | 58% |
| Multi-turn recall | ≥ 35% | 73% | 43% |
| Repetitive replies | < 5% | 0.3% | 0% |

The targets are measured on DEV and DEV2 during development. The release decision uses the frozen sets once, as set out
in [RELEASE-PLAN.md](RELEASE-PLAN.md).

## What is needed from the owner

Nothing at present.
