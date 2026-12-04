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
ui.title("ROI calculator", "What could the desk save a month? Change the assumptions and watch the answer move.")
ui.intro("Planners spend time on every supplier problem. With the desk, the AI does the first pass and a person only reviews. "
         "The saving is the planner time freed up, minus what the AI costs to run.",
         steps=["Start from the defaults: they match slide 11.", "Move any slider: the answer on the right updates at once."])
ui.data_note("Every number on this page is an assumption, except the AI cost per case, which comes from the logged practice run.")

cost_case = model_cost_per_case()
left, right = st.columns([1.05, 1], gap="large")
with left:
    with st.container(key="card_roi_inputs"):
        st.markdown('<div class="eyebrow">Your assumptions</div>', unsafe_allow_html=True)
        n = st.slider("Exceptions per month", 20, 1000, 200, 10, help="How many supplier problems arrive in a month.")
        a, b = st.columns(2)
        today = a.slider("Minutes per case today", 5, 60, 20, help="How long a planner takes to handle one problem by hand.")
        review = b.slider("Minutes to review the desk", 1, 30, 5, help="How long a planner takes to check what the desk suggests.")
        share = st.slider("Share of cases a person still checks (%)", 0, 100, 100,
                          help="100% matches slide 11: a person checks every case. Lower it to see the saving if the desk settles some cases alone.")
        rate = st.slider("Planner cost per hour (Rs)", 100, 2000, 500, 50, help="What one planner hour costs the business.")

hours_now = n * today / 60
hours_desk = n * share / 100 * review / 60
hours = hours_now - hours_desk
value = hours * rate
model_total = n * cost_case
saving = value - model_total

with right:
    st.markdown(ui.hero("Monthly saving", f"Rs {saving:,.0f}", "act" if saving >= 0 else "flag",
                        f"{hours:,.1f} planner hours freed, worth Rs {value:,.0f}, minus Rs {model_total:,.0f} of AI cost"), unsafe_allow_html=True)
    st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)
    st.markdown(ui.grid([ui.kpi("Planner hours today", f"{hours_now:,.1f}"), ui.kpi("With the desk", f"{hours_desk:,.1f}", "act"),
                         ui.kpi("Effort cut", f"{(hours / hours_now * 100) if hours_now else 0:,.0f}%", "act"),
                         ui.kpi("AI cost per case", f"Rs {cost_case:.3f}")], 2), unsafe_allow_html=True)
    st.markdown(ui.bars([("Planner hours today", hours_now), ("With the desk", hours_desk)], unit=" h", highlight="With the desk"),
                unsafe_allow_html=True)

with st.expander("How it is worked out"):
    st.markdown("Hours today = exceptions × minutes per case ÷ 60.  \n"
                "Hours with the desk = exceptions × share a person checks × review minutes ÷ 60.  \n"
                "Saving = (hours today − hours with the desk) × cost per hour − AI cost.")
st.markdown('<div class="note shield">Not included: building and upkeep, monitoring, and the cost of a wrong decision (the reason we keep limits).</div>',
            unsafe_allow_html=True)
