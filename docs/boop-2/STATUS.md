# Boop 2 status

**18 December 2026: BOOP 2 — SAFELY PAUSED. AWAITING EXPLICIT START COMMAND.**

| | |
|---|---|
| Phase | A (preservation) complete. Phase B waits for the owner's standalone `Start` |
| Live default model | Boop-1.7 (`boop-1-v1.7.0`), unchanged |
| Boop 2 public weights | None |
| Strongest Boop 2 | c5k1 end weights with rp1.3x. Official dev 0.323, strict 0.157 (Boop-1.7: 0.528 and 0.401) |
| FINAL benchmark | Never opened or run |
| Round-two GPU use | About 6.0 of 10 GPU hours (closed). `Start` grants 10 new hours |
| Kaggle jobs | None running or queued. TPU never used in round two |
| Backups | `boop2-checkpoints-backup` (17 weight files, verified), `boop2-private-records` |
| Working branch | `claude/boop-2-chat` (draft PR #19, stacked on draft PR #7). Nothing merged to `main` |
| Next task | See `state.json` → `next_task` |

## Targets and where Boop 2 stands (DEV and DEV2, best candidate)

| Target | Goal | Now | Boop-1.7 |
|---|---|---|---|
| Main benchmark | ≥ 55% | 32.3% | 52.8% |
| Identity | ≥ 90% | 3% | 71% |
| Emotion | ≥ 80% | 43% official, 0% strict | 58% official, 33% strict |
| Multi-turn recall | ≥ 35% | 30% | 43% |
| Repetitive replies | < 5% | 2% | 0% |

The targets are measured on DEV and DEV2 during development. The release decision uses the frozen sets once, as set out
in [RELEASE-PLAN.md](RELEASE-PLAN.md).
