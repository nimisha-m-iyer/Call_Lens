"""CallLens, Phase 1: generate synthetic COD confirmation calls (no real customer data)."""
import json, os, random, time
from openai import OpenAI

client = OpenAI(api_key=os.environ["LLM_API_KEY"], base_url=os.environ["LLM_BASE_URL"])
MODEL = os.environ["LLM_MODEL"]
N = int(os.getenv("N_SCENARIOS", "30"))  # calls = N x 2 agent versions

SCENARIOS = {
    "simple_confirm": "You want the order. Confirm it.",
    "reschedule_date": "You want the order, but only delivered on Saturday.",
    "address_change": "You want it delivered to your office instead of home.",
    "cancel": "You want to cancel because it is taking too long.",
    "price_query": "You are unsure of the amount to pay and ask about it before agreeing.",
    "wants_human": "You have a complaint about an earlier order and want to talk to a person.",
}
LANGUAGES = ["English", "Hinglish, switching between Hindi and English mid-sentence", "Kannada-English mix in Roman script"]

AGENTS = {
    "v1": "Speaks mainly English. Follows a rigid script, often misses requests other than yes or no, "
          "may re-ask a question already answered, and confirms orders without reading details back.",
    "v2": "Mirrors the customer's language. Handles date and address changes, reads back the date, "
          "address and amount, gets an explicit yes before confirming, and offers a human when stuck.",
}

def ask(prompt):
    for attempt in range(5):
        try:
            r = client.chat.completions.create(model=MODEL, messages=[{"role": "user", "content": prompt}])
            text = r.choices[0].message.content
            return json.loads(text[text.index("{"): text.rindex("}") + 1])
        except Exception as e:
            print("retrying:", e)
            time.sleep(10 * (attempt + 1))
    return None

random.seed(42)  # same scenarios for both versions, so the comparison is fair
cases = [{"case": i, "scenario": list(SCENARIOS)[i % len(SCENARIOS)],
          "language": random.choice(LANGUAGES),
          "patience": random.choice(["low", "medium", "high"])} for i in range(N)]

done = set()
if os.path.exists("calls.jsonl"):
    with open("calls.jsonl", encoding="utf-8") as f:
        done = {(c["case"], c["version"]) for c in map(json.loads, f)}

with open("calls.jsonl", "a", encoding="utf-8") as f:
    for c in cases:
        for version, behaviour in AGENTS.items():
            if (c["case"], version) in done:
                continue
            out = ask(f"""Write a realistic phone call transcript. An AI voice agent of an Indian online store
calls a customer to confirm a cash-on-delivery order.
Agent behaviour: {behaviour}
Customer goal: {SCENARIOS[c['scenario']]}
Customer language: {c['language']}. Customer patience: {c['patience']}.
An impatient or frustrated customer may hang up midway. Do not force a success or a failure.
6 to 14 turns. Return only JSON:
{{"turns": [{{"speaker": "agent" or "customer", "text": "..."}}]}}""")
            if out and "turns" in out:
                f.write(json.dumps({**c, "version": version, "turns": out["turns"]}, ensure_ascii=False) + "\n")
                f.flush()
                print("saved case", c["case"], version)
            time.sleep(3)  # stay under free-tier rate limits

print("Done. Transcripts are in calls.jsonl")
