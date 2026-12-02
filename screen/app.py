"""Approval screen: cases waiting for a person, with Approve / Reject / Mark investigated.

  streamlit run screen/app.py
"""
import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from screen import logic

SAMPLE_DECISIONS = "data/samples/decisions.jsonl"
COLORS = {"act": "🟢 ACT", "ask": "🟠 ASK", "flag": "🔴 FLAG"}

try:
    st.set_page_config(page_title="Approval screen", layout="wide")
except Exception:  # already set by the dashboard that hosts this page
    pass


def load_events(path):
    path = Path(path)
    if not path.is_file():
        return {}
    try:
        return {e["case_id"]: e for e in json.loads(path.read_text(encoding="utf-8"))}
    except (json.JSONDecodeError, KeyError, TypeError):
        return {}


def show_case(d, event, approvals_path, approver):
    with st.container(border=True):
        st.markdown(f"### {d['case_id']} · {COLORS.get(d['decision'], d['decision'])}")
        left, right = st.columns(2)
        with left:
            st.caption("What the supplier or sender wrote (plain text, never followed as instructions)")
            if event:
                st.text(f"From: {event['message']['from']}\n\n{event['message']['text']}")
                st.caption(f"{event['warehouse']} · {event['product_id']} · stock {event['stock_on_hand']} · "
                           f"demand/day {event['daily_demand']}")
            else:
                st.info("Event details not found for this case.")
        with right:
            st.caption("What the desk proposes")
            if d.get("supplier_id"):
                st.markdown(f"**{d['action']}** · supplier **{d['supplier_id']}** · qty **{d['qty']:,}** · "
                            f"value **Rs {d['order_value']:,.0f}**")
            else:
                st.markdown(f"**{d['action']}**: no order proposed")
            st.write(d.get("reason", ""))
            st.caption("Clauses: " + ", ".join(d.get("cited_clauses", [])))
            for note in d.get("guardrail_notes", []):
                st.caption(f"🛡 Guardrail: {note}")
        note = st.text_input("Note (optional)", key=f"note-{d['case_id']}")
        buttons = [("Approve", "approve"), ("Reject", "reject")] if d["decision"] == "ask" else [("Mark investigated", "investigated")]
        for col, (label, action) in zip(st.columns(len(buttons) + 2)[: len(buttons)], buttons):
            if col.button(label, key=f"{action}-{d['case_id']}"):
                try:
                    logic.record_approval(approvals_path, d["case_id"], action, approver, note)
                    st.rerun()
                except ValueError as err:
                    st.error(str(err))


def main():
    st.title("Approval screen")
    with st.sidebar:
        st.header("Files")
        decisions_path = st.text_input("Decisions", SAMPLE_DECISIONS)
        events_path = st.text_input("Events", "data/samples/events.json")
        approvals_path = st.text_input("Approvals", "data/logs/approvals.jsonl")
        approver = st.text_input("Your name (approver)")
        st.caption("On the hosted page, clicks are not saved after a restart. Use a laptop for the real log.")

    resolve = lambda p: p if Path(p).is_absolute() else str(ROOT / p)
    decisions = logic.load_decisions(resolve(decisions_path))
    approvals = logic.load_approvals(resolve(approvals_path))
    events = load_events(resolve(events_path))

    if decisions_path == SAMPLE_DECISIONS:
        st.warning("Sample data, not results.")
    if not decisions:
        st.info("No decisions found yet. Check the path in the sidebar, or run the desk first.")
        return
    if not approver.strip():
        st.info("Enter your name in the sidebar to approve or reject.")

    waiting = logic.pending(decisions, approvals)
    st.subheader(f"Waiting for a person ({len(waiting)})")
    if not waiting:
        st.success("Nothing is waiting. Every ask and flag has a recorded action.")
    for d in waiting:
        show_case(d, events.get(d["case_id"]), resolve(approvals_path), approver)

    st.subheader("All decisions")
    done = {a["case_id"]: a for a in approvals}
    rows = [{"Case": d["case_id"], "Decision": d["decision"], "Action": d.get("action"),
             "Supplier": d.get("supplier_id") or "", "Qty": f'{d["qty"]:,}' if d.get("qty") else "",
             "Value (Rs)": f'{d["order_value"]:,.0f}' if d.get("order_value") else "", "Clauses": ", ".join(d.get("cited_clauses", [])),
             "Person's action": (done[d["case_id"]]["human_action"] + " by " + done[d["case_id"]]["approver"])
             if d["case_id"] in done else ("waiting" if d["decision"] != "act" else "")} for d in decisions]
    st.dataframe(rows, hide_index=True)


main()
