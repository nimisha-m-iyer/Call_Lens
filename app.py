"""Phases 3 and 4: metrics, priorities and version comparison."""
import pandas as pd
import plotly.express as px
import streamlit as st

# Business impact of each failure (1 to 5). These are assumptions: edit and defend them.
IMPACT = {"date_misunderstood": 5, "address_not_handled": 5, "no_confirmation_readback": 4,
          "no_human_handoff": 3, "language_mismatch": 3, "repeated_question": 2, "other": 2}
FIXES = {
    "date_misunderstood": "Read the delivery date back and get an explicit yes before confirming.",
    "address_not_handled": "Add an address-change step with read-back.",
    "no_confirmation_readback": "Summarise date, address and amount before placing the order.",
    "no_human_handoff": "Offer a human after a complaint or two failed turns.",
    "language_mismatch": "Detect the customer's language and reply in it.",
    "repeated_question": "Track answered fields so they are not asked again.",
    "other": "Review these calls by hand and name the pattern.",
}

st.set_page_config(page_title="CallLens", layout="wide")
st.title("CallLens")
st.write("Why do order confirmation calls fail, and what should be fixed first?")
st.caption("Synthetic calls for demonstration. v1 was given weaknesses on purpose.")

try:
    df = pd.read_json("results.jsonl", lines=True)
except (FileNotFoundError, ValueError):
    st.error("No results yet. Run generate_data.py, then evaluate.py.")
    st.stop()

# Compare only scenarios that both versions have been judged on
paired = df.groupby("case")["version"].nunique()
df = df[df["case"].isin(paired[paired == 2].index)]
if df.empty:
    st.error("No scenario has both v1 and v2 results yet. Finish running evaluate.py.")
    st.stop()

st.subheader("Did the update help?")
rates = df.groupby("version")[["task_completed", "abandoned", "escalated"]].mean() * 100
labels = {"task_completed": "Completion", "abandoned": "Abandonment", "escalated": "Escalation"}
for col, (key, name) in zip(st.columns(3), labels.items()):
    old, new = rates.loc["v1", key], rates.loc["v2", key]
    col.metric(f"{name} (v2)", f"{new:.0f}%", f"{new - old:+.0f} points vs v1",
               delta_color="inverse" if key == "abandoned" else "off" if key == "escalated" else "normal")
st.caption(f"{df['case'].nunique()} paired scenarios. A small sample: read differences as directional.")

st.subheader("What to fix first")
version = st.radio("Agent version", ["v1", "v2"], horizontal=True)
view = df[df["version"] == version]
failed = view[view["failure"] != "none"]
if failed.empty:
    st.success("No failures found for this version.")
else:
    top = failed.groupby("failure").agg(calls=("case", "size"), abandoned=("abandoned", "sum"))
    top["share of calls %"] = (top["calls"] / len(view) * 100).round()
    top["impact"] = top.index.map(IMPACT)
    top["priority"] = top["calls"] * top["impact"]
    top = top.sort_values("priority", ascending=False)
    st.plotly_chart(px.bar(top.reset_index(), x="priority", y="failure", orientation="h")
                    .update_yaxes(autorange="reversed"), width="stretch")
    st.dataframe(top, width="stretch")
    st.info(f"Fix first: {top.index[0]}. {FIXES[top.index[0]]}")

st.subheader("Where calls fail")
st.dataframe((view.pivot_table(index="scenario", columns="language", values="task_completed",
                               aggfunc="mean") * 100).round(), width="stretch")
st.caption("Completion rate (%) by scenario and language. Cells hold very few calls.")

st.subheader("Read the calls")
choice = st.selectbox("Failure type", sorted(view["failure"].unique()))
for _, row in view[view["failure"] == choice].iterrows():
    with st.expander(f"Case {row['case']}: {row['intent']}"):
        st.write(f"Evidence: {row['evidence'] or 'none'}")
        st.text(row["transcript"])
