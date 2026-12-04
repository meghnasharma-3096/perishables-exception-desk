from dashboard import ui
import json
from pathlib import Path

import streamlit as st

from baseline import rules
from dashboard import plain

ROOT = Path(__file__).resolve().parent.parent.parent
reference = json.loads((ROOT / "data/reference.json").read_text(encoding="utf-8"))
suppliers, products = reference["suppliers"], reference["products"]
UNKNOWN = "Unknown sender"

ui.page_setup()
ui.title("What-if sandbox", "Type a supplier email, change the details, and see what a simple rule decides.")
st.markdown('<div class="note warn">Sample data, not results. Nothing here is real.</div>', unsafe_allow_html=True)
st.markdown('<div class="note shield">This uses simple rules, not the AI agent. No AI is called and no key is needed.</div>', unsafe_allow_html=True)

text = st.text_area("Supplier email", "Our truck is late. Order PO-900 will now reach you in 3 days.", height=100)
c1, c2, c3 = st.columns(3)
product = c1.selectbox("Product", list(products), format_func=str.title)
warehouse = c2.selectbox("Warehouse", reference["warehouses"])
senders = [UNKNOWN] + list(suppliers)
sender = c3.selectbox("Who sent it", senders, index=senders.index(products[product]["preferred_supplier"]),
                      format_func=lambda s: s if s == UNKNOWN else suppliers[s]["name"])
c1, c2, c3, c4 = st.columns(4)
stock = c1.number_input("Stock on hand", 0, 100000, 600, 50)
demand = c2.number_input("Sold per day", 1, 10000, 200, 10)
qty = c3.number_input("Open order quantity", 1, 100000, 900, 50)
due = c4.number_input("Open order due in (days)", 0, 30, 1)
st.markdown('<div style="font-size:1.05rem;font-weight:650;margin:8px 0 0">Another supplier who could deliver</div>', unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)
alt = c1.selectbox("Supplier", ["None"] + list(suppliers), format_func=lambda s: s if s == "None" else suppliers[s]["name"])
price = c2.number_input("Price per unit (Rs)", 1, 5000, int(products[product]["unit_price"]) + 3)
days = c3.number_input("Delivery days", 0, 30, 1)
rush = c4.selectbox("Delivery type", ["Normal", "Rush"])

if st.button("Decide", type="primary"):
    pref = products[product]["preferred_supplier"]
    sender_email = "someone@unknown.example" if sender == UNKNOWN else f"sales@{suppliers[sender]['email_domain']}"
    event = {"kind": "exception", "case_id": "WHATIF", "warehouse": warehouse, "product_id": product,
             "stock_on_hand": int(stock), "daily_demand": int(demand),
             "open_order": {"order_id": "PO-900", "supplier_id": pref, "qty": int(qty), "unit_price": products[product]["unit_price"], "due_in_days": int(due)},
             "quotes": [] if alt == "None" else [{"supplier_id": alt, "unit_price": price, "delivery_days": int(days), "expedited": rush == "Rush"}],
             "message": {"from": sender_email, "text": text}}
    try:
        d = rules.decide(event, reference)
    except Exception:
        st.error("The simple rules could not read this message. Try a clearer one, for example one that gives a number of days.")
    else:
        label, kind = plain.OUTCOME[d["decision"]]
        value = plain.money(d["order_value"]) if d.get("order_value") else "No order"
        st.markdown(ui.grid([ui.kpi("Decision", label, kind), ui.kpi("Action", str(d.get("action", "none")).replace("_", " ").title()),
                             ui.kpi("Order value", value)], 3), unsafe_allow_html=True)
        st.markdown(f'<div class="ui-card spaced accent-bar {kind}">{plain.decision_block(d, event)}</div>', unsafe_allow_html=True)
        st.caption("Decided by simple keyword rules (the baseline), not by the AI agent.")
