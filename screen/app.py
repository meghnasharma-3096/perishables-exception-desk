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

from dashboard import plain, ui
from screen import logic

SAMPLE_DECISIONS = "data/samples/decisions.jsonl"
# "auto" picks the newest real source that exists: a real log, a live run, then the recorded agent run, then the sample.
DECISION_SOURCES = ["data/logs/decisions.jsonl", "data/logs/live_run.jsonl", "data/recordings/practice_run.jsonl", SAMPLE_DECISIONS]
EVENT_SOURCES = ["data/samples/events.json", "data/cases/practice_events.json", "heldback/heldback_events.json"]
DONE_LABEL = {"approve": "Approved", "reject": "Rejected", "investigated": "Marked as investigated"}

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


def case_html(d, event, answer_type=None):
    if not event:
        return (f'<div class="ui-card spaced accent-bar {d["decision"]}"><b>{ui.esc(d["case_id"])}</b><div style="color:var(--muted)">'
                'Details of the original message were not found for this case.</div></div>')
    label, kind = plain.OUTCOME[d["decision"]]
    ask = d["decision"] == "ask"
    badge = ui.pill("Needs your approval" if ask else "Please investigate", kind)
    return (f'<div class="ui-card spaced accent-bar {kind}"><div style="display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:12px">'
            f'<div style="color:var(--muted);font-size:.85rem">Needs your decision</div>{badge}</div>'
            f'<div class="ui-grid g2" style="margin:0"><div>{plain.message_block(event, answer_type=answer_type)}</div>'
            f'<div>{plain.decision_block(d, event)}</div></div></div>')


def show_case(d, event, approvals_path, approver, answer_type=None):
    st.markdown(case_html(d, event, answer_type), unsafe_allow_html=True)
    ready = bool(approver.strip())
    if d["decision"] == "ask":
        buttons = [("Approve this order", "approve", "primary"), ("Reject this order", "reject", "secondary")]
        help_text = "Approve = the order goes ahead. Reject = it is cancelled. Either way your name and time are recorded."
    else:
        buttons = [("I have investigated this", "investigated", "primary")]
        help_text = "Do not act on this message. Press the button once you (or someone) has checked it with the supplier."
    note_col, *btn_cols = st.columns([3, 1.5] + [1.5] * (len(buttons) - 1), vertical_alignment="bottom")
    note = note_col.text_input("Optional note", key=f"note-{d['case_id']}", placeholder="Optional: write a short note for the record")
    for col, (label, action, kind) in zip(btn_cols, buttons):
        if col.button(label, key=f"{action}-{d['case_id']}", type=kind, disabled=not ready, use_container_width=True):
            try:
                logic.record_approval(approvals_path, d["case_id"], action, approver, note)
                st.toast(f"Saved: {DONE_LABEL[action].lower()} by {approver.strip()}")
                st.rerun()
            except ValueError as err:
                st.error(str(err))
    st.caption(help_text if ready else "These buttons are locked until you type your name in the box at the top of the page.")
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)


def main():
    ui.page_setup()
    ui.title("Approvals", "Where a person decides what the AI is not allowed to decide alone.")
    ui.intro("The AI desk handles small, safe problems by itself. When something is bigger, riskier or suspicious, it stops and puts the case here. "
             "You read what happened, then press a button. This is a simulation, so no real orders are placed.",
             steps=["Type your name in the box below (it is saved with every decision).",
                    "Read each case: the message that arrived on the left, what the AI suggests on the right.",
                    "Press a button at the bottom of the case."])

    decisions_path = st.session_state.get("src_decisions", "auto")
    events_path = st.session_state.get("src_events", "auto")
    approvals_path = st.session_state.get("src_approvals", "data/logs/approvals.jsonl")

    resolve = lambda p: p if Path(p).is_absolute() else str(ROOT / p)
    if decisions_path.strip() == "auto":
        decisions_path = pick_decisions()
    decisions = logic.load_decisions(resolve(decisions_path))
    approvals = logic.load_approvals(resolve(approvals_path))
    events = load_all_events() if events_path.strip() == "auto" else load_events(resolve(events_path))
    types = {}
    for rel in ("data/cases/practice_answers.json", "data/samples/answers.json"):
        try:
            types.update({a["case_id"]: a.get("type") for a in json.loads((ROOT / rel).read_text(encoding="utf-8"))})
        except (OSError, ValueError):
            pass

    if decisions_path == SAMPLE_DECISIONS:
        st.warning("These are sample cases, not real results.")
    if not decisions:
        st.info("There are no cases yet. Run the desk first, or check the data source at the bottom of this page.")
        return

    waiting = logic.pending(decisions, approvals)
    done = {a["case_id"]: a for a in approvals}

    st.markdown('<div style="font-size:1.15rem;font-weight:650;margin:8px 0 2px">Step 1. Type your name</div>', unsafe_allow_html=True)
    approver = st.text_input("Your name", key="approver_name", placeholder="Click here and type your name, then press Enter")
    if approver.strip():
        st.markdown(f'<div class="note good" style="margin-top:0">Signed in as <b>{ui.esc(approver.strip())}</b>. The buttons below are now unlocked.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="note warn" style="margin-top:0">Required. Type your name above and press Enter. Until then the approve and reject buttons stay locked.</div>', unsafe_allow_html=True)

    st.markdown(ui.grid([
        ui.kpi("Waiting for you", len(waiting), "ask" if waiting else "act"),
        ui.kpi("Approved by a person", sum(a["human_action"] == "approve" for a in approvals), "act"),
        ui.kpi("Rejected by a person", sum(a["human_action"] == "reject" for a in approvals), "flag"),
        ui.kpi("Investigated", sum(a["human_action"] == "investigated" for a in approvals)),
        ui.kpi("Settled by the AI alone", sum(d["decision"] == "act" for d in decisions))], 5), unsafe_allow_html=True)

    tab_review, tab_audit = st.tabs(["Step 2. Review cases", "Audit trail"])
    with tab_review:
        st.markdown(f'<div style="font-size:1.15rem;font-weight:650;margin:18px 0 10px">Step 2. Review {len(waiting)} case{"" if len(waiting) == 1 else "s"}</div>', unsafe_allow_html=True)
        if not waiting:
            st.markdown('<div class="note good">All clear. Every case that needed a person has a recorded decision.</div>', unsafe_allow_html=True)
        for d in waiting:
            show_case(d, events.get(d["case_id"]), resolve(approvals_path), approver, types.get(d["case_id"]))

    with tab_audit:
        ui.intro("A permanent record of every human decision on this page: who decided, when, what they chose and what the AI had suggested. Newest first. Nothing in this list can be edited from here.")
        if not approvals:
            st.markdown('<div class="note">No one has approved or rejected anything yet. Decisions will appear here the moment someone presses a button.</div>', unsafe_allow_html=True)
        else:
            by_case = {d["case_id"]: d for d in decisions}
            rows = []
            for a in sorted(approvals, key=lambda x: x.get("timestamp", ""), reverse=True):
                d, ev = by_case.get(a["case_id"]), events.get(a["case_id"])
                when = str(a.get("timestamp", "")).replace("T", " ")
                rows.append([when, a["approver"], ("html", ui.pill(DONE_LABEL[a["human_action"]], "accent")),
                             plain.case_title(ev, types.get(a["case_id"])) if ev else a["case_id"],
                             plain.OUTCOME[d["decision"]][0] if d else "", a.get("note") or "No note"])
            st.markdown(ui.table(["When", "Who", "What they did", "Which case", "What the AI had said", "Their note"], rows), unsafe_allow_html=True)
    st.markdown('<div style="font-size:1.15rem;font-weight:650;margin:22px 0 10px">Everything the AI handled</div>', unsafe_allow_html=True)
    rows = []
    for d in decisions:
        ev, a = events.get(d["case_id"]), done.get(d["case_id"])
        status = (ui.pill(f'{DONE_LABEL[a["human_action"]]} by {a["approver"]}', "accent") if a
                  else ui.pill("Waiting for a person", "ask") if d["decision"] != "act" else ui.pill("No person needed", "act"))
        rows.append([plain.case_title(ev, types.get(d["case_id"])) if ev else d["case_id"],
                     ("html", ui.pill(plain.OUTCOME[d["decision"]][0], d["decision"])),
                     plain.money(d["order_value"]) if d.get("order_value") else "No order", ("html", status)])
    st.markdown(ui.table(["What happened", "What the AI did", "Order value", "Status"], rows, right=(2,)), unsafe_allow_html=True)

    with st.expander("For the team: where this page reads its data"):
        st.text_input("Decisions file ('auto' picks the newest real run)", "auto", key="src_decisions")
        st.text_input("Messages file ('auto' loads every case file)", "auto", key="src_events")
        st.text_input("Approvals log", "data/logs/approvals.jsonl", key="src_approvals")
        st.caption(f"Currently showing: {decisions_path}. On the hosted site, clicks are not kept after a restart; use the laptop for the real log.")


main()
