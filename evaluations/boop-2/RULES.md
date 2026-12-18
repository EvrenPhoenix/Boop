# Boop 2 evaluation rules (fixed on 17 December 2026, before any Boop 2 weights existed)

These rules decide which checkpoint becomes the candidate, which browser format ships, and whether
Boop 2 replaces Boop-1.7 as the default. They are committed before training starts and are not
changed after results are seen. Anything not covered here is reported as an observation, not used
to choose.

## Probe sets

| Set | Use | Size |
|---|---|---|
| Boop 2 DEV (`probes.py`) | checkpoint, decoding and format choices | 40 |
| Boop 2 TEST (`probes.py`, frozen by SHA-256 in `FROZEN.json`) | scored once, on the frozen candidate and on Boop-1.7 | 118 |
| Boop-1.7 historical TEST (hand-written and generated) | scored once, same time as the Boop 2 TEST set | 225 |

No probe text is used for training. The data build receives only hashes of probe user messages and
drops any training text that overlaps them.

## Generation

Every model gets identical conversation content, in its own chat format, tokeniser and context:
one greedy reply and three sampled replies per probe (temperature 0.7, top-k 15, seeds
`20260000 + 10 * probe number + sample`), the reference sampler (`src/boop/reference.py`), at most
300 characters. Boop 2 receives the disclosed system turn (`bpe2.SYSTEM_PROMPT`); Boop-1.7 its own
`User:`/`Boop:` format. All generation runs on the Kaggle TPU.

## Scoring

Strict and automatic (`score.py`): every `all` string, at least one `any` string, no `none` string,
every `re` regex and no `nre` regex, at least `min_words` words, no empty reply, no run of six
identical letters. Whole words are matched on word boundaries, so "no" does not match "know" and
"42" does not match "142". The same scorer is applied to every model, including the historical set,
so Boop-1.7's numbers here can differ from its published ones.

## Primary metric

**Macro-averaged sampled pass rate on the Boop 2 TEST set**: for each probe the fraction of its three
sampled replies that pass, averaged within each category, then across categories. Greedy pass rate
is reported alongside.

Uncertainty: a paired bootstrap over probes (conversations, not seeds), 10,000 resamples with a fixed
seed, stratified by category; the 95% interval of (Boop 2 − Boop-1.7). Repeated samples of one probe
are never treated as independent.

## Checkpoint selection (development data only)

Among the saved weights (phase ends and periodic snapshots), choose the highest macro sampled pass
rate on the DEV probes; ties within 1 point go to the lower dialogue dev loss. Bits per byte on
held-out prose is reported, not used to choose.

## Browser format

Formats are compared with the selected weights on the TPU against the float32 reference, on DEV
data only. A format is acceptable if, against float32:

| | int8 | int4 (int8 embedding) |
|---|---|---|
| held-out bits per byte, relative increase | ≤ 1% | ≤ 3% |
| identical greedy DEV replies | ≥ 90% | ≥ 75% |
| DEV macro sampled pass rate change | ≥ −3 points | ≥ −5 points |

Ship the smallest acceptable format. If int4 fails, ship int8.

## Promotion to default

Boop 2 becomes the web app's default only if all of these hold:

1. TEST macro sampled pass rate is higher than Boop-1.7's and the paired 95% interval lies above 0.
2. No critical category (correction, copying, identity, emotion) is more than 10 points below Boop-1.7.
3. The browser export loads, verifies and generates correctly in automated browser tests, with
   measured speed and memory reported for the devices actually tested.
4. Data licences, privacy filtering and file checksums are verified.

Otherwise Boop-1.7 stays the default and Boop 2 is offered as a labelled candidate. A larger parameter
count alone never justifies promotion.

## Round two (added 18 December 2026, before any round-two data, training or decoding result)

The first evaluation's results have been seen, so round two adds two frozen sets in `probes_v2.py`:
**DEV2** (60 probes) for development and **FINAL** (144 probes, disjoint word lists) as the unseen
final test. Everything above still applies; in addition:

- **Development score** = mean of the DEV and DEV2 macro sampled pass rates. It chooses the data
  mixture, learning rate, duration, checkpoint and decoding settings. TEST, the historical set, the
  supplementary set and FINAL are never used to choose.
- **Decoding** settings must be ones the browser sampler can reproduce exactly (temperature, top-k, a
  repetition penalty on tokens of the current reply, a ban on repeating an n-token sequence of the
  current reply). Every model in the final comparison, Boop-1.7 included, is also reported with the
  baseline decoding above.
- **Final comparison:** each final candidate, the original Boop 2 (end of fine-tuning, update 313)
  and Boop-1.7 on TEST, the historical set, the supplementary set and FINAL, scored once. FINAL is
  the primary set for round two; differences use the same paired bootstrap.
- **Owner's development targets** (reported, never used to tune on FINAL): FINAL macro sampled pass
  rate above 55%; within-reply repetition (`self_repetition_rate`) below 5%; identity above 90%;
  emotion above 80%; five-turn recall (`recall5`) above 35%.
- The promotion rules above are unchanged.
