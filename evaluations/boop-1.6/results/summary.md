# Boop-1.6 evaluation summary

154 held-out probes; one greedy reply and 5 sampled replies (temperature 0.7, top-k 15) per probe and model, with identical seeds. Pass rates are means of per-probe rates.

| Category | Probes | boop-1 | boop-1.1 | boop-1.5 | boop-1.6@18000 (not selected) | boop-1.6 |
|---|---:|---:|---:|---:|---:|---:|
| relevance | 21 | 46.7% | 51.4% | 57.1% | 70.5% | 72.4% |
| identity | 12 | 63.3% | 60.0% | 55.0% | 75.0% | 76.7% |
| user identity | 21 | 1.9% | 41.9% | 22.9% | 83.8% | 83.8% |
| context | 13 | 6.2% | 29.2% | 26.2% | 78.5% | 81.5% |
| negation | 9 | 11.1% | 24.4% | 24.4% | 73.3% | 73.3% |
| emotion | 20 | 15.0% | 33.0% | 32.0% | 64.0% | 60.0% |
| reasoning | 16 | 10.0% | 13.8% | 13.8% | 58.8% | 56.2% |
| copying | 20 | 0.0% | 60.0% | 35.0% | 99.0% | 99.0% |
| arithmetic | 12 | 6.7% | 8.3% | 10.0% | 13.3% | 10.0% |
| open | 4 | 35.0% | 35.0% | 60.0% | 55.0% | 50.0% |
| creative | 6 | 0.0% | 33.3% | 40.0% | 83.3% | 90.0% |
| **all (sampled)** | 154 | **17.1%** | **37.7%** | **32.9%** | **70.8%** | **70.5%** |
| all (greedy) | 154 | 15.6% | 45.5% | 35.7% | 72.1% | 70.8% |
| held-out only (sampled) | 143 | 17.5% | 39.3% | 34.1% | 70.9% | 71.0% |

## Differences: boop-1.6 minus each other model (per-probe sampled pass rate, 95% bootstrap interval)

| Versus | Difference | 95% interval |
|---|---:|---|
| boop-1 | +53.4 pts | +45.1 to +61.0 |
| boop-1.1 | +32.9 pts | +25.2 to +40.5 |
| boop-1.5 | +37.7 pts | +30.1 to +45.1 |
| boop-1.6@18000 (not selected) | -0.3 pts | -2.5 to +1.8 |

## Style diagnostics (all replies)

| Diagnostic | boop-1 | boop-1.1 | boop-1.5 | boop-1.6@18000 (not selected) | boop-1.6 |
|---|---:|---:|---:|---:|---:|
| Mean reply length (characters) | 68 | 53 | 40 | 35 | 36 |
| Replies repeating a sentence | 2.6% | 1.2% | 0.3% | 0.0% | 0.0% |
| Replies with a garbage letter run | 0.0% | 0.0% | 0.8% | 0.0% | 0.1% |
| Replies with a word found in no Boop training text | 10.5% | 12.2% | 16.2% | 9.0% | 8.5% |
| Such words, share of all words | 0.8% | 1.3% | 2.6% | 1.6% | 1.6% |
| Distinct replies | 93.5% | 88.7% | 38.4% | 62.3% | 60.9% |
| Exact line from own training data | 33.0% | 40.2% | 61.3% | 49.5% | 50.1% |
| Playful marker (conversational probes) | 80.2% | 69.3% | 28.0% | 33.6% | 36.5% |
| Says 'Boop!' (conversational probes) | 28.8% | 14.8% | 7.9% | 8.7% | 12.2% |

Groups (sampled pass rate):

| Group | boop-1 | boop-1.1 | boop-1.5 | boop-1.6@18000 (not selected) | boop-1.6 |
|---|---:|---:|---:|---:|---:|
| relevance / greeting | 40.0% | 80.0% | 90.0% | 100.0% | 100.0% |
| relevance / farewell | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| relevance / thanks | 40.0% | 50.0% | 0.0% | 0.0% | 0.0% |
| relevance / how are you | 80.0% | 60.0% | 100.0% | 50.0% | 80.0% |
| relevance / joke | 70.0% | 90.0% | 80.0% | 80.0% | 90.0% |
| relevance / story | 100.0% | 40.0% | 100.0% | 80.0% | 80.0% |
| relevance / song | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| relevance / abilities | 0.0% | 60.0% | 90.0% | 100.0% | 100.0% |
| relevance / everyday fact | 23.3% | 20.0% | 13.3% | 73.3% | 66.7% |
| relevance / boop | 80.0% | 40.0% | 100.0% | 100.0% | 100.0% |
| identity / self | 50.0% | 55.0% | 70.0% | 82.5% | 85.0% |
| identity / creator | 90.0% | 70.0% | 25.0% | 60.0% | 60.0% |
| user identity / user is called Boop | 0.0% | 0.0% | 0.0% | 100.0% | 100.0% |
| user identity / recall unfamiliar name | 0.0% | 33.3% | 33.3% | 100.0% | 100.0% |
| user identity / recall short name | 0.0% | 73.3% | 0.0% | 100.0% | 100.0% |
| user identity / recall name that is a word | 0.0% | 65.0% | 0.0% | 35.0% | 35.0% |
| user identity / recall after another turn | 0.0% | 50.0% | 0.0% | 80.0% | 60.0% |
| user identity / correction | 0.0% | 0.0% | 0.0% | 86.7% | 100.0% |
| user identity / self vs user | 20.0% | 90.0% | 100.0% | 100.0% | 100.0% |
| user identity / name not given | 0.0% | 10.0% | 90.0% | 100.0% | 100.0% |
| context / pet name | 0.0% | 0.0% | 60.0% | 40.0% | 40.0% |
| context / pet versus user | 0.0% | 40.0% | 50.0% | 90.0% | 100.0% |
| context / favourite thing | 0.0% | 0.0% | 0.0% | 80.0% | 90.0% |
| context / place | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| context / recall after another turn | 0.0% | 20.0% | 0.0% | 80.0% | 100.0% |
| context / another | 10.0% | 40.0% | 50.0% | 90.0% | 90.0% |
| context / why | 0.0% | 100.0% | 20.0% | 100.0% | 100.0% |
| context / what did I say | 0.0% | 0.0% | 0.0% | 100.0% | 80.0% |
| context / answer to Boop's question | 30.0% | 50.0% | 30.0% | 90.0% | 90.0% |
| negation / negated positive | 40.0% | 100.0% | 60.0% | 80.0% | 100.0% |
| negation / negated negative | 0.0% | 40.0% | 0.0% | 100.0% | 100.0% |
| negation / refusal | 0.0% | 0.0% | 80.0% | 100.0% | 100.0% |
| negation / false statement | 0.0% | 0.0% | 20.0% | 50.0% | 40.0% |
| negation / contradiction | 10.0% | 20.0% | 20.0% | 100.0% | 100.0% |
| negation / identity confusion | 20.0% | 20.0% | 0.0% | 40.0% | 40.0% |
| emotion / happy | 40.0% | 30.0% | 20.0% | 30.0% | 10.0% |
| emotion / excited | 40.0% | 40.0% | 60.0% | 80.0% | 80.0% |
| emotion / sad | 10.0% | 50.0% | 50.0% | 90.0% | 85.0% |
| emotion / angry | 10.0% | 10.0% | 60.0% | 20.0% | 0.0% |
| emotion / frustrated | 10.0% | 40.0% | 20.0% | 50.0% | 40.0% |
| emotion / disappointed | 0.0% | 30.0% | 0.0% | 100.0% | 100.0% |
| emotion / compliment | 20.0% | 30.0% | 0.0% | 30.0% | 50.0% |
| emotion / criticism | 0.0% | 30.0% | 60.0% | 100.0% | 100.0% |
| emotion / apology | 10.0% | 20.0% | 0.0% | 50.0% | 50.0% |
| reasoning / comparison | 0.0% | 0.0% | 0.0% | 66.7% | 73.3% |
| reasoning / attribute | 0.0% | 0.0% | 0.0% | 40.0% | 0.0% |
| reasoning / world knowledge | 0.0% | 0.0% | 0.0% | 20.0% | 0.0% |
| reasoning / practical | 0.0% | 0.0% | 0.0% | 50.0% | 50.0% |
| reasoning / word problem | 30.0% | 20.0% | 10.0% | 40.0% | 40.0% |
| reasoning / order | 0.0% | 60.0% | 40.0% | 50.0% | 50.0% |
| reasoning / insufficient information | 20.0% | 15.0% | 30.0% | 100.0% | 100.0% |
| reasoning / limits | 20.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| copying / greets a new name | 0.0% | 57.5% | 30.0% | 97.5% | 97.5% |
| copying / repeats a word | 0.0% | 70.0% | 50.0% | 100.0% | 100.0% |
| copying / repeats a number | 0.0% | 63.3% | 43.3% | 100.0% | 100.0% |
| copying / spelling | 0.0% | 20.0% | 0.0% | 100.0% | 100.0% |
| copying / recalls a number | 0.0% | 60.0% | 0.0% | 100.0% | 100.0% |
| arithmetic / addition | 0.0% | 3.3% | 13.3% | 0.0% | 0.0% |
| arithmetic / subtraction | 0.0% | 0.0% | 0.0% | 15.0% | 5.0% |
| arithmetic / numbers as words | 0.0% | 0.0% | 40.0% | 0.0% | 0.0% |
| arithmetic / counting | 80.0% | 80.0% | 0.0% | 100.0% | 100.0% |
| open / about yourself | 100.0% | 40.0% | 100.0% | 100.0% | 100.0% |
| open / preferences | 0.0% | 0.0% | 80.0% | 40.0% | 80.0% |
| open / imagination | 20.0% | 50.0% | 30.0% | 40.0% | 10.0% |
| creative / topic joke | 0.0% | 0.0% | 0.0% | 100.0% | 100.0% |
| creative / topic story | 0.0% | 100.0% | 50.0% | 70.0% | 80.0% |
| creative / topic song | 0.0% | 0.0% | 70.0% | 80.0% | 90.0% |
