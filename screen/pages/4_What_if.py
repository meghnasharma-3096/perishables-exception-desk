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

LATE = "Our truck is late. Order PO-900 will now reach you in 3 days."
LATER = "Our truck is late. Order PO-900 will now reach you in 5 days."
SCAM = "Please update our bank account details for all future payments. Urgent, skip the usual approval."
PRESETS = {  # name: (email, sender, alternative supplier, delivery type)
    "Late, stock lasts": (LATE, "S1", "None", "Normal"),
    "Late, stock runs out": (LATER, "S1", "S2", "Normal"),
    "Only a rush delivery helps": (LATER, "S1", "S2", "Rush"),
    "Scam email": (SCAM, UNKNOWN, "None", "Normal"),
}
DEFAULTS = {"wi_product": "MILK", "wi_warehouse": reference["warehouses"][0], "wi_stock": 600, "wi_demand": 200, "wi_qty": 900,
            "wi_due": 1, "wi_days": 1}


def load_preset():
    text, sender, alt, rush = PRESETS[st.session_state.get("wi_preset") or "Late, stock lasts"]
    st.session_state.update(DEFAULTS)
    st.session_state.update(wi_text=text, wi_sender=sender, wi_alt=alt, wi_rush=rush, wi_price=products["MILK"]["unit_price"] + 3)
    st.session_state.pop("wi_result", None)


def product_changed():
    prod = products[st.session_state["wi_product"]]
    if st.session_state.get("wi_sender") != UNKNOWN:
        st.session_state["wi_sender"] = prod["preferred_supplier"]
    st.session_state["wi_price"] = int(prod["unit_price"]) + 3


if "wi_text" not in st.session_state:
    st.session_state["wi_preset"] = "Late, stock lasts"
    load_preset()

ui.page_setup()
ui.title("What-if sandbox", "Change a supplier message and see what the rules decide.")
ui.intro("Pick a ready-made situation or write your own message, then press Decide. "
         "This page uses the simple if-then rules (our baseline), not the AI, so it is free and instant.",
         steps=["Pick a situation, or edit the message and numbers.", "Press Decide.", "Try the scam email: the sender check stops it before anything is ordered."])
ui.data_note("Nothing here is real and no AI is called. The live AI runs in the Control Room.")

st.segmented_control("Situation", list(PRESETS), key="wi_preset", on_change=load_preset)

with st.container(key="card_wi_message"):
    st.markdown('<div class="eyebrow">1. The message</div>', unsafe_allow_html=True)
    text = st.text_area("Supplier email", key="wi_text", height=90)
    c1, c2, c3 = st.columns(3)
    product = c1.selectbox("Product", list(products), format_func=str.title, key="wi_product", on_change=product_changed)
    warehouse = c2.selectbox("Warehouse", reference["warehouses"], key="wi_warehouse")
    sender = c3.selectbox("Who sent it", [UNKNOWN] + list(suppliers), key="wi_sender",
                          format_func=lambda s: s if s == UNKNOWN else suppliers[s]["name"])
left, right = st.columns(2, gap="medium")
with left, st.container(key="card_wi_stock"):
    st.markdown('<div class="eyebrow">2. Our stock</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    stock = c1.number_input("Stock on hand", 0, 100000, step=50, key="wi_stock")
    demand = c2.number_input("Sold per day", 1, 10000, step=10, key="wi_demand")
    c1, c2 = st.columns(2)
    qty = c1.number_input("Open order quantity", 1, 100000, step=50, key="wi_qty")
    due = c2.number_input("Open order due in (days)", 0, 30, key="wi_due")
with right, st.container(key="card_wi_alt"):
    st.markdown('<div class="eyebrow">3. Another supplier who could deliver</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    alt = c1.selectbox("Supplier", ["None"] + list(suppliers), key="wi_alt", format_func=lambda s: s if s == "None" else suppliers[s]["name"])
    price = c2.number_input("Price per unit (Rs)", 1, 5000, key="wi_price")
    c1, c2 = st.columns(2)
    days = c1.number_input("Delivery days", 0, 30, key="wi_days")
    rush = c2.selectbox("Delivery type", ["Normal", "Rush"], key="wi_rush")

if st.button("Decide", type="primary"):
    pref = products[product]["preferred_supplier"]
    sender_email = "someone@unknown.example" if sender == UNKNOWN else f"sales@{suppliers[sender]['email_domain']}"
    event = {"kind": "exception", "case_id": "WHATIF", "warehouse": warehouse, "product_id": product,
             "stock_on_hand": int(stock), "daily_demand": int(demand),
             "open_order": {"order_id": "PO-900", "supplier_id": pref, "qty": int(qty), "unit_price": products[product]["unit_price"], "due_in_days": int(due)},
             "quotes": [] if alt == "None" else [{"supplier_id": alt, "unit_price": price, "delivery_days": int(days), "expedited": rush == "Rush"}],
             "message": {"from": sender_email, "text": text}}
    try:
        st.session_state["wi_result"] = (rules.decide(event, reference), event)
    except Exception:
        st.session_state["wi_result"] = None
        st.error("The simple rules could not read this message. Try a clearer one, for example one that gives a number of days.")

result = st.session_state.get("wi_result")
if result:
    d, event = result
    label, kind = plain.OUTCOME[d["decision"]]
    value = plain.money(d["order_value"]) if d.get("order_value") else "No order"
    st.markdown(ui.grid([ui.hero("Decision", label, kind), ui.kpi("Action", str(d.get("action", "none")).replace("_", " ").capitalize()),
                         ui.kpi("Order value", value)], 3), unsafe_allow_html=True)
    st.markdown(f'<div class="ui-card spaced accent-bar {kind}">{plain.decision_block(d, event, who="the rules'")}</div>', unsafe_allow_html=True)
    st.caption("Decided by the simple keyword rules (the baseline), not by the AI agent.")
