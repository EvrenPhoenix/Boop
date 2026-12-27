# Boop 2 status

**27 December 2026: finishing Boop 2.** The owner has asked for Boop 2 to be completed, with the full Kaggle GPU
quota and free Colab.

| | |
|---|---|
| Phase | B, final cycle. Six times more conversation data than before |
| Live default model | Boop-1.7 (`boop-1-v1.7.0`), unchanged |
| Boop 2 public weights | None |
| Strongest Boop 2 so far | c10a (cycle 6) with rp1.3x. Official dev 0.487, strict 0.309 (Boop-1.7: 0.528 and 0.401) |
| FINAL benchmark | Never opened or run |
| Data | `boop2-chat-data-c14`: 36 million tokens (6 million before) |
| Kaggle jobs | `boop2-phaseb-c9` (c14a, c14b), `boop2-open-gen-gpu`, `boop-tpu-trainer` version 8 (k2) |
| Colab | A free T4 writing conversations with Qwen3-14B |
| Working branch | `claude/boop-2-chat` (draft PR #19, stacked on draft PR #7). Nothing merged to `main` |

## Targets and where Boop 2 stands (DEV and DEV2, best candidate)

| Target | Goal | Now | Boop-1.7 |
|---|---|---|---|
| Main benchmark | ≥ 55% | 48.7% | 52.8% |
| Identity | ≥ 90% | 80% | 71% |
| Emotion | ≥ 80% | 54% official, 30% strict | 58% official, 33% strict |
| Multi-turn recall | ≥ 35% | 40% | 43% |
| Repetitive replies | < 5% | 1% | 0% |

The targets are measured on DEV and DEV2 during development. The release decision uses the frozen sets once, as set out
in [RELEASE-PLAN.md](RELEASE-PLAN.md).

## What is needed from the owner

Nothing at present.
