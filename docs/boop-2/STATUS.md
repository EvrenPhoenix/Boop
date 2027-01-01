# Boop 2 status

**1 January 2027: Boop 2.1.0 is the current release and the default on the website. Boop 2.0.0 stays available.**

| | |
|---|---|
| Model | c17f (2.0.0 trained further) with a repetition penalty of 1.3 at temperature 0.3 |
| probes_v3 TEST, macro | 68.7% against 2.0.0's 63.5% and GPT-1's 34.0% (gain over 2.0.0 within chance) |
| Browser | int8, 101 MB; 18 tokens a second and 559 MiB peak memory on two cloud CPUs; replies identical to Python's |
| Release | [`boop-2-v2.1.0`](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-2-v2.1.0); large files on `assets/boop-2.1` |
| Licence | the project's [proprietary terms](../../LICENSE); third-party training material keeps its own |

The targets and FINAL results below are Boop 2.0.0's.

## Targets

| Target | Goal | FINAL |
|---|---|---|
| Main benchmark | above 55% | 74.2% (met) |
| Identity | above 90% | 86.2% (missed) |
| Emotion | above 80% | 77.8% (missed) |
| Five-turn recall | above 35% | 98.9% (met) |
| Repetition within a reply | below 5% | 0.5% (met) |

The full report is in [evaluations/boop-2/README.md](../../evaluations/boop-2/README.md). FINAL has been used and must
not be used to choose anything from now on.

## Current work

The owner's requests of 28 December 2026, in order:

1. A plain chat page without the mascot, and a tidy repository (done: live on 28 December, 14 live-site browser tests
   passed with real Boop 2).
2. All of the owner's own material under the proprietary terms, with no open-source licence text (done on 28 December:
   third-party notices stay; files already attached to the 1.x releases, the `assets/` branches, tags and git history
   are unchanged and still show what was published then).
3. A better Boop 2 that beats GPT-1: done on 1 January 2027 as Boop 2.1.0, with limits: ahead of GPT-1 at chat,
   HellaSwag and ARC-Easy, level on three benchmarks and far behind on LAMBADA. Nothing else is queued.

The superseded TPU run that was still queued at release has been removed, and the TPU notebook saved again without
running it.

## Next, if there is ever another version

- Kaggle was cleared on 1 January 2027 at the owner's request. Only the released weights survive, so a new version
  starts from 2.1.0 or 2.0.0, or from a new base ([RECOVERY.md](RECOVERY.md)).
- Identity and emotion fell short; instructions (4% on FINAL) and who-did-what are the weakest areas.
- WebGPU speed on real graphics hardware and speed on phones have not been measured.
