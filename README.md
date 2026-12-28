# CallLens: product intelligence for voice AI agents

**Live demo:** https://calllens-dgzlaemlsudwfrj5go8ajk.streamlit.app/

## Problem
A COD confirmation call can end "successfully" and still be wrong: a new address is never captured, or a requested date is ignored. Call status alone does not show this.

## What it does
1. Generates calls for two agent versions on the same 30 scenarios (`openai/gpt-oss-20b`)
2. A second model (`openai/gpt-oss-120b`) labels completion, abandonment, escalation and failure type, without being told the version
3. Ranks failures by frequency x business impact
4. Compares the two versions

## Results (synthetic data)
| Metric | v1 | v2 |
|---|---|---|
| Completion | 53% | 93% |
| Abandonment | 20% | 3% |
| Escalation | 10% | 17% |

Higher escalation is not necessarily worse: some customers should reach a human.

## What to fix first (v1)
| Failure | Calls (of 30) | Impact (1-5) | Priority |
|---|---|---|---|
| No read-back before confirming | 6 | 4 | 24 |
| No human handoff | 4 | 3 | 12 |
| Date misunderstood | 2 | 5 | 10 |
| Other | 3 | 2 | 6 |
| Address not handled | 1 | 5 | 5 |
| Repeated question | 1 | 2 | 2 |

v2 still had 2 calls flagged for human handoff.

## Product recommendation
- **Fix:** read back date, address and amount, and get an explicit yes before confirming.
- **Primary metric:** share of calls where the customer's real request is correctly handled.
- **Guardrails:** abandonment rate and call length, since a read-back makes calls longer.
- **Experiment:** A/B test the read-back step alone on real calls.

## Can the judge be trusted?
I reviewed 15 verdicts and agreed with 12. The judge was inconsistent: it flagged a missing office address in one call (case 8) but passed the same mistake in another (case 20). Before real use, it needs a stricter rubric and a larger human-labelled test set.

## Limitations
- Calls are synthetic, and v1's weaknesses were added on purpose. This shows the method, not real performance.
- Text only: no audio, speech recognition errors or latency.
- Impact weights are my assumptions.

## Next steps
Real call logs, latency tracking, a larger sample, and weights based on cost per failure.

## Run locally
    pip install -r requirements.txt
    # set LLM_API_KEY, LLM_BASE_URL, LLM_MODEL
    python generate_data.py
    python evaluate.py
    streamlit run app.py
