from dashboard import ui
import json
from pathlib import Path

import streamlit as st

from screen import logic

ROOT = Path(__file__).resolve().parent.parent.parent
RUPEES_PER_DOLLAR = 85

ui.page_setup()
ui.title("Cost and speed", "What each AI decision costs, in rupees.")
ui.intro("Every time the AI reads a message it uses tokens (small pieces of text), and the model provider charges per token. "
         "We logged the tokens for each of the 12 practice decisions and turned them into rupees.",
         steps=["Read the headline cost per case.", "See which cases cost most, and why: longer messages and more suppliers to compare."])

reference = json.loads((ROOT / "data/reference.json").read_text(encoding="utf-8"))
prices = reference["model_prices_usd_per_mtok"]
rows_in = [d for d in logic.load_decisions(ROOT / "data/recordings/practice_run.jsonl") if d.get("input_tokens") is not None]
ui.data_note(f"Real token counts from the logged practice run (synthetic business). Prices are the provider's US dollar list prices, converted at Rs {RUPEES_PER_DOLLAR} = 1 dollar.")

if not rows_in:
    st.info("No recorded AI decisions with token counts were found yet.")
else:
    rows, costs = [], []
    for d in rows_in:
        p = prices.get(d.get("model"))
        t_in, t_out = d.get("input_tokens", 0), d.get("output_tokens", 0)
        cost = (t_in * p["input"] + t_out * p["output"]) / 1_000_000 * RUPEES_PER_DOLLAR if p else None
        if cost is not None:
            costs.append(cost)
        rows.append([d["case_id"], d.get("model", "unknown"), f"{t_in:,}", f"{t_out:,}", f"Rs {cost:.3f}" if cost is not None else "No price listed"])
    total = sum(costs)
    avg = total / len(costs) if costs else 0
    tokens = sum(d.get("input_tokens", 0) + d.get("output_tokens", 0) for d in rows_in)
    st.markdown(ui.grid([ui.hero("Average cost per case", f"{avg * 100:.0f} paise", "act", f"Rs {avg:.3f} per case on {str(rows_in[0].get('model', 'the model')).replace('claude-haiku-5-5', 'Claude Haiku').replace('claude-sonnet-5-5', 'Claude Sonnet')}"),
                         ui.kpi("All 12 cases", f"Rs {total:.2f}"),
                         ui.kpi("At 200 cases a month", f"Rs {avg * 200:,.0f}", detail="the volume used on the ROI page"),
                         ui.kpi("Tokens used", f"{tokens:,}")], 4), unsafe_allow_html=True)

    ui.section("Cost per case")
    pairs = [(r[0], c * 100) for r, c in zip(rows, costs)] if len(costs) == len(rows) else []
    if pairs:
        top = max(pairs, key=lambda x: x[1])[0]
        st.markdown(ui.bars(pairs, unit=" p", highlight=top), unsafe_allow_html=True)
        st.caption("In paise (100 paise = Rs 1). The highlighted bar is the most expensive case.")
    with st.expander("Show the token counts for every case"):
        st.markdown(ui.table(["Case", "Model", "Input tokens", "Output tokens", "Cost"], rows, right=(2, 3, 4)), unsafe_allow_html=True)
    st.markdown('<div class="note shield">Not included: building, hosting and monitoring the desk, and the cost of a wrong decision.</div>',
                unsafe_allow_html=True)
