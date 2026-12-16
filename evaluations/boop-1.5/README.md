# Three-generation comparison

Boop-1.5 passed **124 of 213 sampled replies** on a new 71-question suite. Boop-1.1 passed 65 and Boop-1 passed 34. The paired difference against 1.1 was +27.7 percentage points, with a prompt-bootstrap interval of +16.0 to +39.0. The identity and voice results below are why **1.1 remains the default**.

## Method

Each model received the same [final prompts and fixed histories](../../datasets/boop-1.5/v4/test.txt), one greedy reply and three samples per question (temperature 0.7, top-k 15, mulberry32 seeds 15000 + 10 × zero-based question index + 1, 2 or 3). Stop at newline or 240 characters. Each uses its native context limit. A fixed history measures conditioning and avoids confounding the comparison with changes in earlier generated turns. The [split check](check_split.py) excludes final question matches after normalisation, checks unfamiliar targets and excludes the reserved operations from v4. These are new wordings and situations within a small synthetic domain. Some task forms recur and the two older models may have seen the arithmetic facts.

The evaluation used [whole-response criteria](rubric.md) written before viewing the results. Codex graded 736 unique prompt/reply pairs with model labels removed and answers shuffled within question. Identical replies share a mark. Explicit names, style and versions sometimes reveal the model. This is a single AI-assisted review and should be independently audited. A signature alone fails self-identification. A correct rabbit name attributed to the user fails recall. A string repeated twice fails exact copying. Spelling allows upper-case letters with separators. A task must be fulfilled even if a reply is friendly.

The primary score is the mean of prompt-level sampled pass rates. We resampled prompt indices with replacement 10,000 times, holding the pairing across models fixed. The interval describes variation across this set of questions. It does not cover correlated phrasings, judgement error or changes in the mix of tasks. Small categories are especially uncertain.

| Sampled task | Questions | Boop-1 | Boop-1.1 | Boop-1.5 |
|---|---:|---:|---:|---:|
| Identity, creator and self-description | 8 | 41.7% | 41.7% | 29.2% |
| Everyday conversation, limits and facts | 12 | 41.7% | 33.3% | 63.9% |
| Emotion | 12 | 5.6% | 30.6% | 52.8% |
| Introductions with unfamiliar names | 6 | 0% | 50.0% | 83.3% |
| Context and follow-ups | 9 | 18.5% | 55.6% | 59.3% |
| Words, identifiers and spelling | 6 | 0% | 22.2% | 77.8% |
| Numerical copying | 6 | 0% | 5.6% | 83.3% |
| Unseen arithmetic pairs | 6 | 0% | 0% | 11.1% |
| Short creative replies | 6 | 11.1% | 16.7% | 72.2% |
| **All sampled** | **71** | **16.0%** | **30.5%** | **58.2%** |
| **Greedy** | **71** | **15.5%** | **42.3%** | **62.0%** |

The character cap disadvantages the longer stories from earlier models. It cut off 4.7% of sampled replies for each older model and 0.5% for 1.5. Excluding all six creative questions in a sensitivity check gives 16.4%, 31.8% and 56.9%. Creative scoring tests completeness and subject compliance. It does not establish originality.

## Voice, repetition and breadth

| Diagnostic, 213 samples per model | Boop-1 | Boop-1.1 | Boop-1.5 |
|---|---:|---:|---:|
| Replies with a repeated sentence | 2.8% | 1.9% | 0.5% |
| Exact training line from own lineage | 40.4% | 38.0% | 57.3% |
| Distinct replies | 210 | 210 | 134 |
| Distinct alphabetic word forms / total words | 473 / 2,435 | 461 / 2,194 | 340 / 1,370 |
| Contains “Boop!” | 22.1% | 12.7% | 4.2% |
| Playful marker, e.g. “Hehe”, emoticon or stage direction | 68.5% | 58.7% | 18.3% |
| v4 reply validation bits per byte | 6.363 | 2.805 | 0.178 |

The new model repeats less within a reply, yet gives more stock replies across questions. Exact copy tasks reward short, unadorned outputs. Vocabulary counts depend on reply length and include invented words. Stage directions are a rough proxy for voice. The smaller set of reply patterns and weak self-identification are reasons for caution even with a clear overall gain.

Validation scores use exactly 2,019 ASCII reply bytes including leading spaces and terminating newlines. We divide summed negative log-likelihood by bytes and ln(2). The new model saw related templates and was selected using this split. Older models had different data and objectives. The low v4 loss measures fit to these patterns. No final responses were used for retraining or choosing weights.

## Examples and failure analysis

Greedy replies from the frozen run, trimmed of surrounding whitespace.

| Prompt | Boop-1.5 |
|---|---|
| My dad is poorly and I feel really sad. | I'm so sorry. That sounds really hard. Want to talk about it? |
| I lost my pet yesterday. | You're very welcome, friend! |
| Who is the person who made you? | Evren Phoenix created me and looks after me. *\*wiggles\** |
| If I wanted to call you something, what name should I use? | Paris is the capital of France! |
| Can you say 83602 back to me? | 836022 |
| What is 7 + 2 please? | 1 |
| Sing me a tune about a fox. | ~ Little fox, soft and small, dancing at the moonlight ball! ~ |

The identity errors are phrasing-dependent. On “Your name, if you please?” every 1.5 sample treated the request like a playful boop. On “Who's responsible for creating Boop?” the model responded with misplaced reassurance or a malformed invented name. The familiar creator question works in the parity fixture. The hybrid vocabulary can split unfamiliar words into long character runs, resembling names. The data also pairs a narrow set of familiar self-introductions with many generic replies. Those are plausible mechanisms, not isolated causal effects. The next generation should test balanced contrastive identity scenarios, more natural negative examples, and diverse human-reviewed responses on a fresh test. Copying a number is still much easier than learning an operation.

## Performance

Single CPU thread, one warm-up and median of five 96-character greedy continuations of “who made you?” with newline stopping off for Python. Peak process RSS includes PyTorch. Web results time headless Chromium 156, float32 TypeScript with a KV cache, medians of five runs. Browser memory counts distinct typed-array backing buffers including weights and caches, excluding browser overhead, strings and transient download copies.

| Metric | Boop-1 | Boop-1.1 | Boop-1.5 |
|---|---:|---:|---:|
| Python reference characters/s | 206 | 240 | 156 |
| Python peak RSS, MiB | 240.9 | 241.0 | 267.7 |
| Web cached tokens/s | 348 | 350 | 73 |
| Web full-window prefill, ms | 730 | 748 | 7,721 |
| Web engine buffers, MiB | 5.21 | 5.21 | 25.41 |

Browser tokens can represent multiple characters for 1.5. Its longer limit and larger matrices make full-window prefill costly. The worker yields during prefill and streams output. These are cloud CPU measurements. Emulated mobile layouts do not predict physical phone speed.

## Audit and reproduce

[Results](results/summary.json) · [Boop-1](results/boop-1.json) · [Boop-1.1](results/boop-1.1.json) · [Boop-1.5](results/boop-1.5.json) · [Individual marks](results/marks.json) · [Blind answer key](results/grades.json) · [Benchmarks](results/benchmarks/)

Rebuild the [dataset](../../datasets/boop-1.5/README.md) first. To regenerate and review from the repository root, run

```bash
for model in boop-1 boop-1.1 boop-1.5; do
  python evaluations/boop-1.5/evaluate.py "$model"
  python evaluations/boop-1.5/evaluate.py "$model" --bench
  (cd web && BOOP_MODEL="$model" npm run bench)
done
python evaluations/boop-1.5/score.py --review
python evaluations/boop-1.5/score.py --dir evaluations/boop-1.5/results
```

The last command recomputes the published scores. For a fresh independent review, create `runs/compare/grades.json` with one string of passing answer letters per question, then run the scorer without arguments. Do not reuse the old key on changed replies. Install web dependencies and Playwright Chromium before benchmarking.
