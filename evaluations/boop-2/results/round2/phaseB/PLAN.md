# Round two, phase B: plan written before launch (18 December 2026)

Approved by the owner on 18 December 2026. The FINAL set is not used in this phase.

## Runs (one Kaggle T4 x2 session, plan `training/kaggle/plans/round2-b.json`)

1. **Boop-1.7 baseline** on DEV and DEV2, in its own format, with the same sampler and seeds.
2. **k1:** continued pre-training from `boop-2-pretrain-end`.
   - 515 updates, about 67M tokens.
   - Forgetting guard at 1.5%. If it stops k1, c5k1 is skipped, not run on the guarded weights.
3. **c5k1:** c5 fine-tune on the k1 end weights.
4. **c5ctrl:** the identical c5 fine-tune (same recipe fingerprint) on `boop-2-pretrain-end`.

Each c5 run is evaluated on DEV and DEV2:

- Its end weights and its best snapshot (chosen on non-task `sft.dev`), deduplicated.
- Two decodings: baseline, and rp1.3x (penalty 1.3, punctuation and function words exempt).
- Self NLL, plus NLL under a fixed reference model (`boop-2-sft-end`) for all systems, Boop-1.7 included.

## GPU budget (round-two authorisation: 10 h; used before this phase: 3.6 h)

| Item | Estimate |
|---|---|
| Start-up and Boop-1.7 baseline | 0.1 h |
| k1 (515 updates at about 4 s, reference and 6 evaluations) | 0.75 h |
| c5k1: train (268 updates) and evaluate (up to 4 passes) | 0.7 h |
| c5ctrl: train and evaluate | 0.7 h |
| **Expected** | **about 2.3 h (total about 5.9 of 10)** |
| Worst case under the per-run time limits | about 4.2 h (total about 7.8 of 10) |

## How the strongest checkpoint and decoding will be chosen

1. **The official dev score** (RULES.md round two: mean of the DEV and DEV2 macro sampled pass rates) is reported for every
   checkpoint and decoding.
2. **Differences of 0.05 or less are treated as ties.** That is the measured paired 95% interval.
3. **Among tied options, the choice uses the complementary measures together:**
   - strict diagnostic score;
   - fact and maths categories;
   - recall categories;
   - hallucination rate on unknowable questions;
   - loops (must be at most 5%);
   - naturalness (reference NLL).

   None of these overrides a clear official difference.
4. **Is continued pre-training worth it?** Compare c5k1 with c5ctrl on the same measures. Credit k1 only if c5k1 is ahead
   on the official score or on the strict score by more than the noise, and not behind on the others.
5. **Owner check.** Blind side-by-side sheets go to the owner:
   - the chosen checkpoint against Boop-1.7 (DEV2);
   - c5k1 against c5ctrl (DEV).

   Their verdict is reported as it comes, separately from the automatic measures.
