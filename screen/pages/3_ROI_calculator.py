from dashboard import ui
import json
from pathlib import Path

import streamlit as st

from screen import logic

ROOT = Path(__file__).resolve().parent.parent.parent
RUPEES_PER_DOLLAR = 85


def model_cost_per_case():
    """Average cost of one recorded AI decision, in rupees (same sums as the Cost and speed page)."""
    try:
        prices = json.loads((ROOT / "data/reference.json").read_text(encoding="utf-8"))["model_prices_usd_per_mtok"]
    except (OSError, ValueError, KeyError):
        return 0.0
    costs = []
    for d in logic.load_decisions(ROOT / "data/recordings/practice_run.jsonl"):
        p = prices.get(d.get("model"))
        if p and d.get("input_tokens") is not None:
            costs.append((d["input_tokens"] * p["input"] + d.get("output_tokens", 0) * p["output"]) / 1_000_000 * RUPEES_PER_DOLLAR)
    return sum(costs) / len(costs) if costs else 0.0


ui.page_setup()
ui.title("ROI calculator", "Move the sliders to see what the desk might save each month.")
st.markdown('<div class="note warn">Sample data, not results. Every number here is an assumption you can change.</div>', unsafe_allow_html=True)

cost_case = model_cost_per_case()
left, right = st.columns([1, 1], gap="large")
with left:
    n = st.slider("Exceptions per month", 20, 1000, 200, 10)
    st.caption("How many supplier problems arrive in a month. Assumption.")
    today = st.slider("Planner minutes per exception today", 5, 60, 20)
    st.caption("How long a person takes to handle one problem by hand. Assumption.")
    review = st.slider("Planner minutes to review a desk decision", 1, 30, 5)
    st.caption("How long a person takes to check what the desk suggests. Assumption.")
    share = st.slider("Share of exceptions needing a person (%)", 0, 100, 100)
    st.caption("The rest are handled by the desk alone. Assumption. 100% matches slide 11, where a person checks every case; lower it to see more saving.")
    rate = st.slider("Planner cost per hour (Rs)", 100, 2000, 500, 50)
    st.caption("What one planner hour costs. Assumption.")
    st.caption(f"Model cost per case: Rs {cost_case:.3f}, the average from the Cost and speed page.")

hours = n * (today - share / 100 * review) / 60
value = hours * rate
model_total = n * cost_case
saving = value - model_total

with right:
    st.markdown(ui.grid([ui.kpi("Monthly saving", f"Rs {saving:,.0f}", "act" if saving >= 0 else "flag"),
                         ui.kpi("Planner hours saved", f"{hours:,.1f}"),
                         ui.kpi("Value of those hours", f"Rs {value:,.0f}"),
                         ui.kpi("Model cost per month", f"Rs {model_total:,.0f}")], 2), unsafe_allow_html=True)
    st.markdown('<div class="ui-card"><div class="eyebrow">How it is worked out</div>'
                '<div style="line-height:1.6">Hours saved = exceptions × (minutes today − share needing a person × review minutes) ÷ 60.<br>'
                'Value = hours saved × cost per hour. Saving = value − model cost.</div></div>', unsafe_allow_html=True)

st.markdown('<div class="note shield">All numbers are assumptions.</div>', unsafe_allow_html=True)
st.markdown('<div class="note shield">Not included: build and upkeep, monitoring, cost of a wrong decision.</div>', unsafe_allow_html=True)
