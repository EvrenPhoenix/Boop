# Blind comparisons: Claude-assisted qualitative ratings (28 December 2026)

**This is not human evaluation.** It is a Claude-assisted qualitative judgement, used for gate 1 of
[RELEASE-PLAN.md](../../../../../docs/boop-2/RELEASE-PLAN.md). No new inference was run.

## Method

- The candidate (c16k, rp1.3x at temperature 0.5) was compared with Boop-1.7 on the first sampled reply to every DEV2
  and DEV probe, shown in random order with `human_sheet.py make`. The keys were kept outside the repository.
- Claude read only the sheets, chose 1, 2 or `=` for each item and marked `y` where neither reply would be acceptable.
- The ratings (`claude_ratings_dev2.csv`, `claude_ratings_dev.csv`) were committed (commit 78a992d) before the keys were
  read. Their checksums are in `claude_ratings.sha256`.

## Limits of the blinding

- Claude wrote part of the training material and has seen many earlier replies from Boop-1.7, so a reply's source can
  sometimes be guessed from its style.
- The candidate's replies to these probes had not been read before rating.

## Results

| Sheet | Candidate wins | Boop-1.7 wins | Ties | Both unacceptable | Sign test |
|---|---|---|---|---|---|
| DEV2 (60 items) | 23 | 4 | 33 | 5 | p = 0.0003 |
| DEV (40 items) | 17 | 4 | 19 | 9 | p = 0.007 |

Gate 1 is passed: on DEV and DEV2 the candidate is ahead of Boop-1.7 on the official score (0.773 against 0.528), the
strict score (0.609 against 0.401) and these ratings.

## Weaknesses seen

- Emotional replies are sometimes wrong or garbled, for example congratulating someone whose friend has moved away.
- Questions outside its knowledge can get a confident, irrelevant or invented answer.
- Questions about who did what to whom, and some corrections, still fail.
