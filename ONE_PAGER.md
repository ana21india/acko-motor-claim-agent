# One pager: Acko motor claim voice agent

Ananta Khandelwal, Section A. 23 December 2026.

**What it does:** answers motor claim calls in Hindi, English or both. It checks the caller's identity, registers a new claim or gives a claim's status, and hands injuries and disputes to a person (simulated in this prototype).

**In this folder:** [prompt](agent/prompt.md) | [tool JSON](agent/tools) | [test log](evals/results.md) | [test cases](evals/cases.json) | [try a call](https://ana21india.github.io/acko-motor-claim-agent/)

## Latency

| Measure | Result |
|---|---|
| Median reply time | 0.66 seconds |
| Slowest reply | 1.82 seconds |

From the caller's words being transcribed to the first audio, over 27 replies in one web call (12:51, 4 min 18 s). It leaves out the time taken to detect that the caller has stopped. After this call the listening pause went from 450 to 1000 ms so the agent stops cutting people off, so replies will feel slower. Not remeasured yet.

## Cost

| Web call | Length | Cost |
|---|---|---|
| 12:24 | 1 min 11 s | $0.052 |
| 12:28 | 3 min 3 s | $0.122 |
| 12:51 | 4 min 18 s | $0.158 |
| **Total** | **8 min 32 s** | **$0.332** |

That is about **$0.039 a minute, or Rs 3.60** at Rs 92 per dollar. A 5-minute call costs about Rs 18. Phone charges are not included.

## Business case (estimates)

| | If a human call costs Rs 34 | If it costs Rs 114 |
|---|---|---|
| Cost today, a month | Rs 4.6 lakh | Rs 15.4 lakh |
| Cost with the agent | Rs 3.9 lakh | Rs 7.1 lakh |
| Monthly saving | Rs 73,000 | Rs 8.3 lakh |

Assumes 13,500 claim calls a month, 5 minutes each, with the agent finishing 70% alone. The main goal is customer satisfaction: 161 of 204 Acko complaints in April to June 2025 were about claims (all products, form NL-45). The proposed 4-week pilot succeeds if satisfaction is 5 points higher than for staff calls.

## Test results and what is still open

- 21 of 31 chat test cases pass, 8 are partly right, 2 need a spoken call. These ran before the latest prompt changes.
- The three voice calls did not complete a claim. They showed the agent cutting callers off, mishearing digits and ending late after a transfer. All three were changed. Replays pass in chat, but voice has not been retested.
- The transfer is simulated. A real, staffed number is needed before launch.
