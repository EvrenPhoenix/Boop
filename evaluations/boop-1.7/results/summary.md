# Boop comparison

Strict scoring; greedy and 3 sampled replies per probe at temperature 0.7, top-k 15.

| | boop-1 | boop-1.1 | boop-1.5 | boop-1.6 | boop-1.7 |
|---|---|---|---|---|---|
| All probes, sampled | 13.0% | 32.3% | 30.1% | 53.3% | 72.7% |
| All probes, greedy | 16.4% | 39.1% | 33.8% | 54.7% | 73.8% |
| Hand-written, sampled | 16.0% | 29.8% | 26.0% | 49.0% | 61.9% |
| Hand-written, greedy | 21.2% | 39.4% | 28.8% | 50.0% | 61.5% |
| Generated, greedy | 12.4% | 38.8% | 38.0% | 58.7% | 84.3% |

## By family (sampled pass rate; greedy in brackets)

| Family | probes | boop-1 | boop-1.1 | boop-1.5 | boop-1.6 | boop-1.7 |
|---|---|---|---|---|---|---|
| arithmetic | 29 | 6.9% (6.9%) | 0.0% (0.0%) | 1.1% (6.9%) | 8.0% (6.9%) | 58.6% (65.5%) |
| context memory | 34 | 4.9% (11.8%) | 11.8% (17.6%) | 6.9% (2.9%) | 12.7% (11.8%) | 58.8% (61.8%) |
| copying | 11 | 0.0% (0.0%) | 3.0% (9.1%) | 12.1% (18.2%) | 33.3% (45.5%) | 66.7% (63.6%) |
| creativity | 4 | 33.3% (25.0%) | 50.0% (75.0%) | 66.7% (50.0%) | 91.7% (100.0%) | 100.0% (100.0%) |
| emotion | 31 | 33.3% (41.9%) | 41.9% (61.3%) | 55.9% (64.5%) | 53.8% (58.1%) | 76.3% (74.2%) |
| feelings vs names | 4 | 41.7% (50.0%) | 66.7% (75.0%) | 33.3% (100.0%) | 75.0% (75.0%) | 75.0% (75.0%) |
| identity | 10 | 53.3% (60.0%) | 66.7% (70.0%) | 50.0% (50.0%) | 73.3% (70.0%) | 66.7% (70.0%) |
| knowledge | 6 | 16.7% (16.7%) | 22.2% (16.7%) | 0.0% (0.0%) | 61.1% (66.7%) | 44.4% (50.0%) |
| names | 67 | 2.0% (1.5%) | 54.2% (61.2%) | 46.3% (52.2%) | 86.6% (86.6%) | 88.6% (88.1%) |
| reasoning | 16 | 2.1% (6.2%) | 16.7% (6.2%) | 2.1% (0.0%) | 60.4% (62.5%) | 66.7% (62.5%) |
| social | 6 | 55.6% (83.3%) | 50.0% (83.3%) | 77.8% (66.7%) | 94.4% (100.0%) | 77.8% (83.3%) |
| uncertainty and clarification | 7 | 14.3% (14.3%) | 9.5% (14.3%) | 19.0% (14.3%) | 28.6% (28.6%) | 66.7% (71.4%) |

## Style

| | boop-1 | boop-1.1 | boop-1.5 | boop-1.6 | boop-1.7 |
|---|---|---|---|---|---|
| mean_chars | 60.41 | 52.21 | 37.80 | 29.38 | 39.66 |
| repeated_sentence | 2.9% | 1.0% | 0.3% | 0.0% | 0.1% |
| distinct_replies | 92.7% | 92.0% | 46.2% | 66.2% | 65.2% |
| personality_marker | 70.2% | 58.9% | 24.6% | 23.4% | 6.8% |
| greeting_after_bad_news | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

## Bits per byte on shared held-out text (lower is better)

| Text | boop-1 | boop-1.1 | boop-1.5 | boop-1.6 | boop-1.7 |
|---|---|---|---|---|---|
| books | 8.769 | 9.065 | 4.368 | 6.322 | 1.472 |
| dialogue_v5 | 4.094 | 5.038 | 3.389 | 2.136 | 2.121 |
| dialogue_v6 | 4.715 | 5.324 | 3.485 | 3.580 | 0.682 |
| unseen_book | 7.994 | 8.168 | 4.066 | 5.633 | 1.346 |

## Differences: boop-1.7 minus each other model (paired by probe, 95% bootstrap interval)

| Versus | Sampled difference | 95% interval | Greedy difference | 95% interval |
|---|---:|---|---:|---|
| boop-1 | +59.7 pts | +53.0 to +66.2 | +57.3 pts | +49.8 to +64.9 |
| boop-1.1 | +40.4 pts | +33.6 to +47.0 | +34.7 pts | +26.7 to +42.7 |
| boop-1.5 | +42.7 pts | +35.7 to +49.3 | +40.0 pts | +32.4 to +47.6 |
| boop-1.6 | +19.4 pts | +12.6 to +26.4 | +19.1 pts | +11.6 to +26.7 |
