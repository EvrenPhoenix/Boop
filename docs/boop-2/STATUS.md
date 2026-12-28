# Boop 2 status

**28 December 2026: Boop 2.0.0 is released and is the default on the website.**

| | |
|---|---|
| Model | c16k with a repetition penalty of 1.3 at temperature 0.5 |
| FINAL (one run) | 74.2% against Boop-1.7's 54.1% (+20.1, 95% interval +12.7 to +28.2) |
| Boop 2 TEST | 62.3% against 45.0% (+17.3, +8.8 to +25.5) |
| Browser | int8, 101 MB; 15 tokens a second and 553 MiB peak memory on two cloud CPUs; replies identical to Python's |
| Release | [`boop-2-v2.0.0`](https://github.com/EvrenPhoenix/Boop/releases/tag/boop-2-v2.0.0); large files on `assets/boop-2` |
| Licence | the project's [proprietary terms](../../LICENSE); third-party training material keeps its own |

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
3. A better Boop 2 that beats GPT-1: the existing model improved, not a new one (after that).

The superseded TPU run that was still queued at release has been removed, and the TPU notebook saved again without
running it.

## Next, if there is ever another version

- Identity and emotion fell short; instructions (4% on FINAL) and who-did-what are the weakest areas.
- WebGPU speed on real graphics hardware and speed on phones have not been measured.
