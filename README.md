# CallLens: product intelligence for voice AI agents

**Live demo:** https://calllens-dgzlaemlsudwfrj5go8ajk.streamlit.app/

## Problem
A cash-on-delivery (COD) confirmation call can end with "order confirmed" and still be wrong: a new address is never captured, or a requested date is ignored. Call status alone does not show this. CallLens finds these calls and shows what to fix first.

## The two agent versions
| | v1 (existing agent) | v2 (improved agent) |
|---|---|---|
| Language | Speaks mainly English | Mirrors the customer's language |
| Requests | Follows a rigid script, often misses anything beyond yes or no | Handles date and address changes |
| Confirmation | Confirms without reading details back | Reads back date, address and amount, then asks for a clear yes |
| When stuck | May repeat questions | Offers a human |

These are simulated behaviours, written as instructions to the model that generated the calls.

## Test setup
- 30 scenarios, each run on both versions (60 calls)
- Customer goals: simple confirmation, new delivery date, address change, cancellation, price question, asking for a human
- Languages: English, Hinglish, Kannada-English
- Customer patience: low, medium or high

## How to use the dashboard
1. **Did the update help?** shows completion, abandonment and escalation for v2, with the change from v1. It always compares both versions.
2. **Switch versions** using the **Agent version** buttons (v1 or v2) under "What to fix first". This changes everything below them.
3. **What to fix first** ranks failures by priority.
4. **Where calls fail** shows completion by scenario and language.
5. **Read the calls**: pick a failure type and open a case to see the transcript and evidence.

## How it works
1. `generate_data.py` writes the calls (`openai/gpt-oss-20b`)
2. `evaluate.py` has a second model (`openai/gpt-oss-120b`) judge each transcript without being told the version
3. `app.py` calculates the metrics and priorities

**Priority = number of failed calls x business impact (1 to 5).** A rare but costly failure can outrank a frequent minor one.

## Metrics
- **Completion:** the customer's real need was handled correctly
- **Abandonment:** the customer hung up or gave up first
- **Escalation:** the call was handed or promised to a human

## Results (synthetic data)
| Metric | v1 | v2 |
|---|---|---|
| Completion | 53% | 93% |
| Abandonment | 20% | 3% |
| Escalation | 10% | 17% |

Higher escalation is not necessarily worse: some customers should reach a human.

| v1 failure | Calls (of 30) | Impact | Priority |
|---|---|---|---|
| No read-back before confirming | 6 | 4 | 24 |
| No human handoff | 4 | 3 | 12 |
| Date misunderstood | 2 | 5 | 10 |
| Other | 3 | 2 | 6 |
| Address not handled | 1 | 5 | 5 |
| Repeated question | 1 | 2 | 2 |

v2 still had 2 calls flagged for human handoff.

## Product recommendation
- **Fix:** read back date, address and amount, and get a clear yes before confirming.
- **Primary metric:** share of calls where the customer's real request is handled correctly.
- **Guardrails:** abandonment rate and call length, since a read-back makes calls longer.
- **Experiment:** A/B test the read-back step alone on real calls.

## Can the judge be trusted?
I reviewed 15 verdicts and agreed with 12. The judge was inconsistent: it flagged a missing office address in one call (case 8) but passed a similar mistake in another (case 20). It needs a stricter rubric and a larger human-labelled test set.

## Limitations
- Calls are synthetic and v1's weaknesses were added on purpose, so this shows a method, not real performance.
- Text only: no audio, speech recognition errors or latency.
- Impact weights are my assumptions.
- The sample is small.

## Next steps
Real call logs, latency tracking, a stricter judge, and weights based on the actual cost of each failure.

## Run locally
    pip install -r requirements.txt
    # set LLM_API_KEY, LLM_BASE_URL, LLM_MODEL
    python generate_data.py
    python evaluate.py
    streamlit run app.py

The repo already includes results, so `streamlit run app.py` works on its own.