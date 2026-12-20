# Boop 2 status

**20 December 2026: phase B active since the owner's `Start`.**

| | |
|---|---|
| Phase | B (development) active. Cycle 4 running on Kaggle |
| Live default model | Boop-1.7 (`boop-1-v1.7.0`), unchanged |
| Boop 2 public weights | None |
| Strongest Boop 2 | s8 (average of two 9,000-SQuAD runs) with rp1.3x. Official dev 0.380, strict 0.183 (Boop-1.7: 0.528 and 0.401) |
| FINAL benchmark | Never opened or run |
| GPU use | Phase B: 3.32 of 10 GPU hours after cycle 3. Round two: about 6.0 (closed) |
| Kaggle jobs | `boop2-phaseb-c4` running. TPU not used |
| Backups | `boop2-checkpoints-backup` (17 weight files, verified), `boop2-private-records` |
| Working branch | `claude/boop-2-chat` (draft PR #19, stacked on draft PR #7). Nothing merged to `main` |
| Next task | See `state.json` → `next_task` |

## Targets and where Boop 2 stands (DEV and DEV2, best candidate)

| Target | Goal | Now | Boop-1.7 |
|---|---|---|---|
| Main benchmark | ≥ 55% | 38.0% | 52.8% |
| Identity | ≥ 90% | 2% | 71% |
| Emotion | ≥ 80% | 23% official, 2% strict | 58% official, 33% strict |
| Multi-turn recall | ≥ 35% | 39% | 43% |
| Repetitive replies | < 5% | 4% | 0% |

The targets are measured on DEV and DEV2 during development. The release decision uses the frozen sets once, as set out
in [RELEASE-PLAN.md](RELEASE-PLAN.md).
