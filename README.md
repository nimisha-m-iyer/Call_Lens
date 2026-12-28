# CallLens: product intelligence for voice AI agents

**Live demo:** https://calllens-dgzlaemlsudwfrj5go8ajk.streamlit.app/

## Problem
A COD confirmation call can end "successfully" and still be wrong: a new address or delivery date is never captured. Call status alone does not show this.

## What it does
1. Generates calls for two agent versions on the same 30 scenarios
2. An LLM judge labels completion, abandonment, escalation and failure type
3. Ranks failures by frequency x business impact
4. Compares the two versions

## Results (synthetic data)
| Metric | v1 | v2 |
|---|---|---|
| Completion | 53% | 93% |
| Abandonment | 20% | 3% |
| Escalation | 10% | 17% |

## Product recommendation
- **Fix first:** read back date, address and amount, and get an explicit yes before confirming.
- **Primary metric:** share of calls where the customer's real request is correctly handled.
- **Guardrails:** abandonment rate and call length, since a read-back makes calls longer.
- **Experiment:** A/B test the read-back step alone on real calls.

## Limitations
- Calls are synthetic, and v1's weaknesses were added on purpose. This shows the method, not real performance.
- Text only: no audio, speech recognition errors or latency.
- Impact weights are my assumptions.
- LLM judge: I manually agreed with CHECKED of 15 verdicts.

## Next steps
Real call logs, latency tracking, a larger sample, and weights based on cost per failure.

## Run locally
    pip install -r requirements.txt
    # set LLM_API_KEY, LLM_BASE_URL, LLM_MODEL
    python generate_data.py
    python evaluate.py
    streamlit run app.py
