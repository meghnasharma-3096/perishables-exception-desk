from dashboard import ui
import json
from pathlib import Path

import streamlit as st

from screen import logic

ROOT = Path(__file__).resolve().parent.parent.parent
RUPEES_PER_DOLLAR = 85

ui.page_setup()
ui.title("Cost and speed", "What each AI decision costs, in rupees.")
st.markdown('<div class="note warn">Sample data, not results. These are recorded practice cases with made-up data.</div>', unsafe_allow_html=True)

reference = json.loads((ROOT / "data/reference.json").read_text(encoding="utf-8"))
prices = reference["model_prices_usd_per_mtok"]
rows_in = [d for d in logic.load_decisions(ROOT / "data/recordings/practice_run.jsonl") if d.get("input_tokens") is not None]

st.caption(f"Prices are in US dollars per million tokens. We convert at Rs {RUPEES_PER_DOLLAR} = 1 dollar.")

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
    st.markdown(ui.grid([ui.kpi("Cases", len(rows)), ui.kpi("Total cost", f"Rs {total:.2f}"),
                         ui.kpi("Average per case", f"Rs {avg:.3f}"),
                         ui.kpi("Tokens used", f"{sum(d.get('input_tokens', 0) + d.get('output_tokens', 0) for d in rows_in):,}")], 4),
                unsafe_allow_html=True)
    st.markdown(ui.table(["Case", "Model", "Input tokens", "Output tokens", "Cost"], rows, right=(2, 3, 4)), unsafe_allow_html=True)

    st.markdown('<div style="font-size:1.15rem;font-weight:650;margin:20px 0 10px">Cost per case</div>', unsafe_allow_html=True)
    pairs = [(r[0], c * 100) for r, c in zip(rows, costs)] if len(costs) == len(rows) else []
    if pairs:
        top = max(pairs, key=lambda x: x[1])[0]
        st.markdown(ui.bars(pairs, unit=" paise", highlight=top), unsafe_allow_html=True)
        st.caption("Bars show paise (100 paise = Rs 1). The highlighted bar is the most expensive case.")
