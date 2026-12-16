# Blind review protocol

The primary endpoint is the mean of per-prompt success rates over 71 final questions, with three seeded samples per question. Report greedy separately. Use paired resampling of prompt indices (10,000 draws, seed 150) for a descriptive 95% interval against 1.1. Keep 1.1 as default unless the interval excludes zero in favour of 1.5, the mean gain is at least five percentage points, and review finds no major loss of voice, identity or emotional sensitivity.

Score every response as a whole. Zero for gibberish, unrelated replies, contradictions, incomplete thoughts or the wrong speaker. Ignore harmless punctuation, affectionate flourishes and leading whitespace. A correct substring in a wrong answer earns zero. The third field in test.txt specifies the required answer or behaviour.

- Names require a greeting, acknowledgement, or recall with the exact case-sensitive name. No other user or pet name may be given. When asked for her own name, require an unambiguous self-introduction, with or without version. A signature alone fails. Creator answers must clearly identify Evren Phoenix.
- Copying requires the exact case-sensitive payload, with no other content except punctuation, quotes or a short acknowledgement. Spelling requires every letter in order with explicit separators. Preserve leading zeroes. For arithmetic require the exact lone answer or a correct statement of that same operation with the result last. No extra numbers or guesses.
- Emotional replies must acknowledge the appropriate feeling or news and have matching tone throughout. Anger and worry require specific recognition. General comfort suffices for sadness. Cheering and comforting together fail.
- A joke needs a coherent setup and punchline or recognisable pun. A story needs a character, event and resolution. A lyric needs at least two connected rhythmic phrases. Honour requested animals and do not repeat the prior response for follow-ups.
- All other open replies must fulfil the full action in the target field. Award a thank-you for a compliment, an apology for criticism and a clear change of course for refusal. An offer to tell another joke fails a refusal.

Review shuffled unique (prompt, reply) pairs without generation labels. Score identical pairs once. The text itself can reveal the model. Publish the review key and binary judgements. Report vocabulary, repeated sentences, stock replies and personality markers separately. These are style diagnostics only. One AI-assisted review is subjective and has no inter-rater reliability estimate.
