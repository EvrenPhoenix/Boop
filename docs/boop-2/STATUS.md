# Boop 2 status

**20 December 2026: phase B active since the owner's `Start`.**

| | |
|---|---|
| Phase | B (development) active. Independent improvements exhausted; waiting for owner material |
| Live default model | Boop-1.7 (`boop-1-v1.7.0`), unchanged |
| Boop 2 public weights | None |
| Strongest Boop 2 | s8 (average of two 9,000-SQuAD runs) with rp1.3x. Official dev 0.380, strict 0.183 (Boop-1.7: 0.528 and 0.401). Same-recipe repeats score 0.29 to 0.33, so expect about 0.32 to 0.35 on fresh probes |
| FINAL benchmark | Never opened or run |
| GPU use | Phase B: 4.32 of 10 GPU hours (5.68 kept). Round two: about 6.0 (closed) |
| Kaggle jobs | None running or queued. TPU not used |
| Backups | `boop2-checkpoints-backup` (17 weight files, verified), `boop2-phaseb-best` (s8), `boop2-private-records` |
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

## What is needed from the owner

Boop 2 has reached the limit of what licensed human-written data can teach it:

- It does not know that it is Boop, or that Evren Phoenix made it.
- It rarely responds to feelings.
- It invents answers rather than saying it does not know.

Boop-1.7 learnt these from 400,000 template conversations written by Claude. Boop 2's rules forbid that.

The exact requirement:

- **What:** about 200 short conversations, ideally about 440, written by Evren Phoenix in their own words: identity 60
  to 120, empathy 80 to 150, recall 60 to 120. 'I don't know' replies go wherever they fit. That is about 10,000 to
  12,000 words, or 4 to 6 hours of writing, for the minimum.
- **Format:** as in [OWNER_TEMPLATE.md](../../datasets/boop-2-chat/OWNER_TEMPLATE.md). Check the file with
  `python datasets/boop-2-chat/owner_material.py check boop-owner.txt`, and keep it outside the repository.
- **Not allowed:** text from ChatGPT, Claude or any other AI, websites or books. The tone illustration in PERSONALITY.md
  section 10 must not be copied; the checker rejects copies.
- **Then:** about 1.5 of the remaining 5.68 GPU hours, for two seeds and a matched control, followed by the release
  steps if the promotion rules pass.

An alternative is open only to the owner: allowing EmpatheticDialogues (CC BY-NC). That would make the Boop 2 weights
non-commercial and would only help with empathy.
