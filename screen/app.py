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

from dashboard import ui
from screen import logic

SAMPLE_DECISIONS = "data/samples/decisions.jsonl"
# "auto" picks the newest real source that exists: a real log, a live run, then the recorded agent run, then the sample.
DECISION_SOURCES = ["data/logs/decisions.jsonl", "data/logs/live_run.jsonl", "data/recordings/practice_run.jsonl", SAMPLE_DECISIONS]
EVENT_SOURCES = ["data/samples/events.json", "data/cases/practice_events.json", "heldback/heldback_events.json"]
KIND = {"act": "Handled", "ask": "Needs approval", "flag": "Flagged"}
DONE_LABEL = {"approve": "Approved", "reject": "Rejected", "investigated": "Investigated"}

try:
    st.set_page_config(page_title="Approval screen", layout="wide", initial_sidebar_state="collapsed")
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


def pick_decisions():
    for rel in DECISION_SOURCES:
        if (ROOT / rel).is_file() and (ROOT / rel).stat().st_size > 0:
            return rel
    return SAMPLE_DECISIONS


def load_all_events():
    events = {}
    for rel in EVENT_SOURCES:
        events.update(load_events(ROOT / rel))
    return events


def case_html(d, event):
    kind = d["decision"]
    if event:
        m = event["message"]
        left = (f'<div class="eyebrow">Message received</div><div class="quote"><div class="from">From {ui.esc(m["from"])}</div>{ui.esc(m["text"])}</div>'
                f'<div class="facts"><div><b>{ui.esc(event["stock_on_hand"])}</b>in stock</div>'
                f'<div><b>{ui.esc(event["daily_demand"])}</b>demand per day</div></div>{ui.quotes(event)}')
    else:
        left = '<div class="eyebrow">Message received</div><div style="color:var(--muted)">Details not found for this case.</div>'
    if d.get("supplier_id"):
        order = (f'<div style="font-weight:600;margin-bottom:6px">{ui.esc(d["action"].replace("_", " ").title())} · supplier {ui.esc(d["supplier_id"])} · '
                 f'{d["qty"]:,} units · Rs {d["order_value"]:,.0f}</div>')
    else:
        order = '<div style="font-weight:600;margin-bottom:6px">No order proposed</div>'
    clauses = "".join(f'<span class="chip">{ui.esc(c)}</span>' for c in d.get("cited_clauses", []))
    shield = "".join(f'<div class="note shield">Guardrail: {ui.esc(n)}</div>' for n in d.get("guardrail_notes", []))
    right = (f'<div class="eyebrow">What the desk proposes</div>{order}<p style="margin:0 0 10px;line-height:1.5">{ui.esc(d.get("reason", ""))}</p>'
             f'{clauses}{shield}')
    meta = f'{ui.esc(event["warehouse"])} · {ui.esc(event["product_id"].title())}' if event else ""
    return (f'<div class="ui-card spaced accent-bar {kind}"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px">'
            f'<div style="font-weight:650;font-size:1.05rem">{ui.esc(d["case_id"])} <span style="color:var(--muted);font-weight:500;font-size:.9rem">· {meta}</span></div>'
            f'{ui.pill(KIND.get(kind, kind), kind)}</div>'
            f'<div class="ui-grid g2" style="margin:0"><div>{left}</div><div>{right}</div></div></div>')


def show_case(d, event, approvals_path, approver):
    st.markdown(case_html(d, event), unsafe_allow_html=True)
    ready = bool(approver.strip())
    if d["decision"] == "ask":
        buttons = [("Approve order", "approve", "primary"), ("Reject", "reject", "secondary")]
        help_text = "Approving places the proposed order. Rejecting cancels it."
    else:
        buttons = [("Mark as investigated", "investigated", "primary")]
        help_text = "Do not act on this message. Click once someone has looked into it."
    note_col, *btn_cols = st.columns([3.4] + [1.3] * len(buttons), vertical_alignment="bottom")
    note = note_col.text_input("Note (optional)", key=f"note-{d['case_id']}", placeholder="Add a short note", label_visibility="collapsed")
    for col, (label, action, kind) in zip(btn_cols, buttons):
        if col.button(label, key=f"{action}-{d['case_id']}", type=kind, disabled=not ready, use_container_width=True):
            try:
                logic.record_approval(approvals_path, d["case_id"], action, approver, note)
                st.toast(f'{d["case_id"]}: {DONE_LABEL[action].lower()} by {approver.strip()}')
                st.rerun()
            except ValueError as err:
                st.error(str(err))
    st.caption(help_text if ready else "Enter your name above to unlock these buttons.")
    st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)


def main():
    ui.page_setup()
    ui.title("Approvals", "Cases the desk would not close on its own. A person decides.")

    decisions_path = st.session_state.get("src_decisions", "auto")
    events_path = st.session_state.get("src_events", "auto")
    approvals_path = st.session_state.get("src_approvals", "data/logs/approvals.jsonl")

    resolve = lambda p: p if Path(p).is_absolute() else str(ROOT / p)
    if decisions_path.strip() == "auto":
        decisions_path = pick_decisions()
    decisions = logic.load_decisions(resolve(decisions_path))
    approvals = logic.load_approvals(resolve(approvals_path))
    events = load_all_events() if events_path.strip() == "auto" else load_events(resolve(events_path))

    if decisions_path == SAMPLE_DECISIONS:
        st.warning("Sample data, not results.")
    if not decisions:
        st.info("No decisions found yet. Run the desk first, or check the data source at the bottom.")
        return

    waiting = logic.pending(decisions, approvals)
    done = {a["case_id"]: a for a in approvals}
    auto = sum(d["decision"] == "act" for d in decisions)

    st.markdown(ui.grid([
        ui.kpi("Waiting for you", len(waiting), "ask" if waiting else "act"),
        ui.kpi("Approved", sum(a["human_action"] == "approve" for a in approvals), "act"),
        ui.kpi("Rejected", sum(a["human_action"] == "reject" for a in approvals), "flag"),
        ui.kpi("Investigated", sum(a["human_action"] == "investigated" for a in approvals)),
        ui.kpi("Handled by the desk", auto)], 5), unsafe_allow_html=True)

    st.markdown('<div class="eyebrow" style="margin-top:6px">Step 1 · Who is deciding?</div>', unsafe_allow_html=True)
    approver = st.text_input("Your name", key="approver_name", placeholder="Type your name (required to approve or reject)",
                             label_visibility="collapsed")
    if not approver.strip():
        st.markdown('<div class="note warn" style="margin-top:0">Your name is required. It is saved with every decision.</div>', unsafe_allow_html=True)

    st.markdown(f'<div class="eyebrow" style="margin-top:22px">Step 2 · Review {len(waiting)} case{"" if len(waiting) == 1 else "s"}</div>', unsafe_allow_html=True)
    if not waiting:
        st.markdown('<div class="note good">All clear. Every case that needed a person has a recorded decision.</div>', unsafe_allow_html=True)
    for d in waiting:
        show_case(d, events.get(d["case_id"]), resolve(approvals_path), approver)

    st.markdown('<div class="eyebrow" style="margin-top:22px">All decisions</div>', unsafe_allow_html=True)
    rows = []
    for d in decisions:
        a = done.get(d["case_id"])
        status = (ui.pill(f'{DONE_LABEL[a["human_action"]]} by {a["approver"]}', "accent") if a
                  else ui.pill("Waiting", "ask") if d["decision"] != "act" else ui.pill("Auto", "act"))
        rows.append([d["case_id"], ("html", ui.pill(KIND.get(d["decision"], d["decision"]), d["decision"])),
                     (d.get("action") or "").replace("_", " "), d.get("supplier_id") or "—",
                     f'{d["qty"]:,}' if d.get("qty") else "—", f'{d["order_value"]:,.0f}' if d.get("order_value") else "—",
                     ("html", status)])
    st.markdown(ui.table(["Case", "Outcome", "Action", "Supplier", "Qty", "Value (Rs)", "Status"], rows, right=(4, 5)), unsafe_allow_html=True)

    with st.expander("Data source (for the team)"):
        st.text_input("Decisions file ('auto' picks the newest real run)", "auto", key="src_decisions")
        st.text_input("Events file ('auto' loads every case file)", "auto", key="src_events")
        st.text_input("Approvals log", "data/logs/approvals.jsonl", key="src_approvals")
        st.caption(f"Showing: {decisions_path}. On the hosted page, clicks are not kept after a restart; use the laptop for the real log.")


main()
