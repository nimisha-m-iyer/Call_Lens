# CallLens
Product intelligence for voice AI agents: why do COD confirmation calls fail, and what should be fixed first?

## Run
    pip install -r requirements.txt
    # set LLM_API_KEY, LLM_BASE_URL, LLM_MODEL
    python generate_data.py
    python evaluate.py
    streamlit run app.py

## How it works
Synthetic calls for two agent versions on the same scenarios, judged blind by an LLM, then ranked by frequency x business impact.

## Limitations
Calls are synthetic text and v1's weaknesses were seeded, so results show the method, not real performance.
No audio or latency data. Impact weights are assumptions. The LLM judge needs checking against human labels.
