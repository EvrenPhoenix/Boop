# Boop comparison

Strict scoring; greedy and 3 sampled replies per probe at temperature 0.7, top-k 15.

| | boop-1.7 | same-8 | grown-12 |
|---|---|---|---|
| Core (all but long memory), sampled | 63.8% | 75.6% | 75.3% |
| Core, greedy | 65.4% | 76.5% | 78.5% |
| All probes, sampled | 60.8% | 75.0% | 74.7% |
| All probes, greedy | 62.3% | 76.2% | 78.0% |
| Hand-written, sampled | 54.9% | 74.2% | 70.4% |
| Hand-written, greedy | 54.9% | 73.2% | 74.6% |
| Generated, greedy | 64.9% | 77.2% | 79.2% |

## By family (sampled pass rate; greedy in brackets)

| Family | probes | boop-1.7 | same-8 | grown-12 |
|---|---|---|---|---|
| arithmetic | 45 | 30.4% (35.6%) | 55.6% (53.3%) | 52.6% (60.0%) |
| context memory | 57 | 49.7% (56.1%) | 55.6% (61.4%) | 57.9% (63.2%) |
| copying | 11 | 57.6% (54.5%) | 100.0% (100.0%) | 93.9% (100.0%) |
| creativity | 2 | 50.0% (50.0%) | 66.7% (50.0%) | 100.0% (50.0%) |
| emotion | 51 | 68.6% (64.7%) | 83.0% (84.3%) | 85.6% (84.3%) |
| feelings vs names | 3 | 100.0% (100.0%) | 88.9% (66.7%) | 77.8% (66.7%) |
| identity | 5 | 26.7% (20.0%) | 60.0% (60.0%) | 60.0% (80.0%) |
| knowledge | 1 | 33.3% (0.0%) | 0.0% (0.0%) | 0.0% (100.0%) |
| long memory | 13 | 0.0% (0.0%) | 61.5% (69.2%) | 64.1% (69.2%) |
| names | 69 | 90.8% (91.3%) | 96.1% (95.7%) | 92.8% (94.2%) |
| reasoning | 11 | 84.8% (90.9%) | 75.8% (81.8%) | 81.8% (81.8%) |
| social | 1 | 100.0% (100.0%) | 100.0% (100.0%) | 100.0% (100.0%) |
| uncertainty and clarification | 4 | 100.0% (100.0%) | 100.0% (100.0%) | 91.7% (100.0%) |

## Style

| | boop-1.7 | same-8 | grown-12 |
|---|---|---|---|
| mean_chars | 38.45 | 38.82 | 38.85 |
| repeated_sentence | 0.6% | 0.4% | 0.0% |
| distinct_replies | 63.6% | 68.9% | 69.7% |
| personality_marker | 3.2% | 4.1% | 5.1% |
| greeting_after_bad_news | 0.0% | 0.0% | 0.0% |

## Bits per byte on shared held-out text (lower is better)

| Text | boop-1.7 | same-8 | grown-12 |
|---|---|---|---|
