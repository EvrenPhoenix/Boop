# Boop 2 status

**21 December 2026: phase B. Boop 2 much improved, but not yet level with Boop-1.7. Owner decision needed.**

| | |
|---|---|
| Phase | B. Boop's own material (written by Claude at the owner's request) added in cycles 5–7. Gate 1 not met |
| Live default model | Boop-1.7 (`boop-1-v1.7.0`), unchanged |
| Boop 2 public weights | None |
| Strongest Boop 2 | c10a (cycle 6) with rp1.3x. Official dev 0.487, strict 0.309 (Boop-1.7: 0.528 and 0.401). DEV2 level with Boop-1.7; DEV 0.11 behind |
| FINAL benchmark | Never opened or run |
| GPU use | Phase B: 7.93 of 10 GPU hours. Round two: about 6.0 (closed) |
| Kaggle jobs | 25 December: TPU k2 training (boop-tpu-trainer version 7) queued; five CPU conversation runs (boop2-open-gen-s8 to s12) running |
| Backups | `boop2-checkpoints-backup` (17 weight files, verified), `boop2-phaseb-best` (s8, c10a), `boop2-private-records` |
| Working branch | `claude/boop-2-chat` (draft PR #19, stacked on draft PR #7). Nothing merged to `main` |
| Next task | See `state.json` → `next_task` |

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
