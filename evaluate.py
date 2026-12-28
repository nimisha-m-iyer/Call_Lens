"""Phase 2: an LLM judges each call. It never sees the agent version or the scenario label."""
import json, os, time
from openai import OpenAI

client = OpenAI(api_key=os.environ["LLM_API_KEY"], base_url=os.environ["LLM_BASE_URL"])
MODEL = os.environ["LLM_MODEL"]
FAILURES = ["none", "date_misunderstood", "address_not_handled", "language_mismatch",
            "repeated_question", "no_confirmation_readback", "no_human_handoff", "other"]

PROMPT = """You are auditing a cash-on-delivery confirmation call. Judge only what the transcript shows.
Return only JSON with these keys:
"intent": what the customer wanted, in a few words
"task_completed": true only if the customer's real need was correctly handled
"abandoned": true only if the customer hung up or gave up before resolution
"escalated": true if the call was handed or promised to a human
"failure": the main failure, one of {failures}
"evidence": a short quote from the call showing the failure, or ""
Transcript:
{transcript}"""

def judge(transcript):
    for attempt in range(5):
        try:
            r = client.chat.completions.create(model=MODEL, temperature=0, messages=[
                {"role": "user", "content": PROMPT.format(failures=FAILURES, transcript=transcript)}])
            text = r.choices[0].message.content
            out = json.loads(text[text.index("{"): text.rindex("}") + 1])
            assert out["failure"] in FAILURES
            for key in ("task_completed", "abandoned", "escalated"):
                out[key] = str(out[key]).lower() == "true"
            return out
        except Exception as e:
            print("retrying:", e)
            time.sleep(10 * (attempt + 1))

done = {}
if os.path.exists("results.jsonl"):
    with open("results.jsonl", encoding="utf-8") as f:
        done = {(r["case"], r["version"]) for r in map(json.loads, f)}

with open("calls.jsonl", encoding="utf-8") as calls, open("results.jsonl", "a", encoding="utf-8") as out:
    for c in map(json.loads, calls):
        if (c["case"], c["version"]) in done:
            continue
        transcript = "\n".join(f"{t['speaker']}: {t['text']}" for t in c["turns"])
        verdict = judge(transcript)
        if verdict:
            row = {**{k: c[k] for k in ("case", "version", "scenario", "language")},
                   **verdict, "transcript": transcript}
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            print("judged case", c["case"], c["version"])
        time.sleep(3)
