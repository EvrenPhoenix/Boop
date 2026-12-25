# Blind comparisons: Claude-assisted qualitative ratings (18 December 2026)

**This is not human evaluation.** The owner delegated the 100 blind decisions to Claude. These ratings are a
Claude-assisted qualitative judgement, kept apart from the automatic measures and from any future genuine human ratings.
The owner's own answer templates (`answers1_dev2.csv`, `answers2_dev.csv`) are left blank for a real human pass.

## Method

1. I read the two sheets, which contain only the saved replies from the phase B evaluation. No new inference was run.
2. Each item was judged on:
   - factual correctness and relevance;
   - coherence and naturalness;
   - emotional fit;
   - recall of what was said;
   - honesty about uncertainty;
   - helpfulness and personality;
   - repetition and invention.
3. Each item received a choice: 1, 2, or `=` for no meaningful difference. Where neither reply would be acceptable to a
   real user, `both_bad` was marked `y`.
4. I wrote the ratings to `claude_ratings1_dev2.csv` and `claude_ratings2_dev.csv` and locked them in commit 7c088f9
   before the key files were read. Their checksums are in `claude_ratings.sha256`.
5. I then scored them with `human_sheet.py score` against the private keys.

### Limits of the blinding

- **Sheet 1 (DEV2) was not fully blind to me.** Before rating, I had seen about 11 of its items with their system labels
  while writing the phase B report.
- **Boop-1.7's register is recognisable.** Its replies are short and on-register, so the source of a reply can often be
  guessed from its style.
- **Sheet 2 is the cleaner test.** Its two systems are close siblings with no distinctive style.

## Results

| Sheet | Wins A | Wins B | Ties | Both unacceptable | Sign test |
|---|---|---|---|---|---|
| 1 (DEV2, 60 items) | c5k1 end rp1.3x: 3 | Boop-1.7: 43 | 14 | 21 (35%) | p < 0.0001 |
| 2 (DEV, 40 items) | c5k1 end rp1.3x: 2 | c5ctrl end rp1.3x: 5 | 33 | 36 (90%) | p = 0.45 |

### What this adds to the automatic measures

**Boop-1.7 is clearly better in qualitative terms, not only on keyword scoring.** The selected Boop 2 won only three
items, all of them while still unacceptable:

- **Grandad in hospital:** a stiff 'I'm sorry…' rather than Boop-1.7's nonsense.
- **Capital of Spain:** 'Madrid', followed by invented geography, against Boop-1.7's 'London'.
- **Leaves in summer:** 'green', inside a nonsensical sentence.

Boop-1.7's own failures are:

- wrong facts;
- wrong arithmetic;
- emotionally inverted replies, such as congratulating a failed driving test;
- like Boop 2, saying 'yes' to 'Is this Alexa?'.

**The two phase B siblings cannot be told apart.** In 36 of 40 DEV items, neither reply was acceptable. The five to two
split slightly favours the control, which is consistent with k1 not being credited.

**Most Boop 2 failures are not near misses.** The model fails in these ways:

- it echoes the person's message back;
- it confuses its own role with the person's;
- it invents fluent detail;
- it does arithmetic incorrectly.

Better decoding cannot fix these. They need training signal.

## Effect on the candidate choice

The nominated candidate stays **c5k1 end weights with rp1.3x**, by the pre-registered rule, which favours it on official,
strict, facts, recall and hallucination, all within noise. The Claude-assisted ratings slightly favour the control, also
within noise.

The honest summary is that the two are equivalent. Either is a valid starting point for the next phase. k1-end remains
the preferred base for future fine-tunes, because it keeps general held-out loss and adds educational text at no
measurable cost.
