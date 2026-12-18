# Boop 2, round two: research report (second phase)

18 December 2026. Research, scripts and data preparation only. **No training has been launched.**
FINAL has not been run or inspected, nothing is released, Boop-1.7 stays the default and TPU quota
is untouched.

## 1. Where we are

| | Dev score (mean of DEV and DEV2) |
|---|---|
| Original SFT | 0.289 (0.309 with repetition penalty 1.3) |
| c1 best snapshot | 0.310 |
| c3 best snapshot | 0.311 |
| Boop-1.7 on TEST (round one) | 45.0% (different set, for scale only) |

The fine-tuning experiments moved the score by about two points, which is within noise (section 5).
The failures sit in the base model and in the data, not in decoding:

- **Knowledge:** it says an insect has 2 legs and a day has 100 hours.
- **Identity:** it says 'Yes, I am ChatGPT'.
- **Empathy:** it often answers bad news like a booking agent.
- **Recall:** it rarely recalls a detail from five turns back.

The base model saw 1.56 billion tokens, about 15.5 per parameter. 60% of that was pre-1929 books,
Hansard and Gutenberg. Modern everyday educational text was about 12% (190M tokens).

<!-- sections 2-8 are filled in below -->
