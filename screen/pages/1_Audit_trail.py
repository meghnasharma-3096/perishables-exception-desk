from dashboard import ui
import json
from pathlib import Path

import streamlit as st

from dashboard import plain
from screen import logic

ROOT = Path(__file__).resolve().parent.parent.parent
DECISION_FILES = ["data/logs/decisions.jsonl", "data/recordings/practice_run.jsonl", "data/samples/decisions.jsonl"]
EVENT_FILES = ["data/samples/events.json", "data/cases/practice_events.json"]
ANSWER_FILES = ["data/samples/answers.json", "data/cases/practice_answers.json"]
DONE = {"approve": "Approved", "reject": "Rejected", "investigated": "Marked as investigated"}


def read_json_list(rel):
    try:
        return json.loads((ROOT / rel).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


def first_decisions():
    for rel in DECISION_FILES:
        rows = logic.load_decisions(ROOT / rel)
        if rows:
            return rel, rows
    return "", []


ui.page_setup()
ui.title("Why it decided", "Pick a case and see exactly what happened and why.")
st.markdown('<div class="note warn">Sample data, not results. All cases are made up.</div>', unsafe_allow_html=True)

source, decisions = first_decisions()
events = {e["case_id"]: e for rel in EVENT_FILES for e in read_json_list(rel) if isinstance(e, dict) and "case_id" in e}
types = {a["case_id"]: a.get("type") for rel in ANSWER_FILES for a in read_json_list(rel) if isinstance(a, dict) and "case_id" in a}
approvals = {a["case_id"]: a for a in logic.load_approvals(ROOT / "data/logs/approvals.jsonl")}

if not decisions:
    st.info("There are no decisions to show yet.")
else:
    by_case = {d["case_id"]: d for d in decisions}


    def label(cid):
        ev = events.get(cid)
        return f"{cid} · {plain.case_title(ev, types.get(cid))}" if ev else cid


    cid = st.selectbox("Choose a case", list(by_case), format_func=label)
    d, ev = by_case[cid], events.get(cid)
    st.caption(f"Reading decisions from {source}")

    if ev:
        st.markdown(f'<div class="ui-card spaced">{plain.message_block(ev, answer_type=types.get(cid))}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="note">The original supplier message was not found for this case.</div>', unsafe_allow_html=True)

    outcome, kind = plain.OUTCOME.get(d["decision"], (d["decision"], "mute"))
    value = plain.money(d["order_value"]) if d.get("order_value") else "No order"
    st.markdown(ui.grid([ui.kpi("Decision", outcome, kind), ui.kpi("Action", str(d.get("action", "none")).replace("_", " ").title()),
                         ui.kpi("Order value", value)], 3), unsafe_allow_html=True)
    if ev:
        st.markdown(f'<div class="ui-card spaced accent-bar {kind}">{plain.decision_block(d, ev)}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="ui-card spaced"><div class="eyebrow">Rules it applied</div>{plain.rule_chips(d)}</div>', unsafe_allow_html=True)

    notes = d.get("guardrail_notes") or []
    if not notes:
        st.markdown('<div class="note good">No safety notes. The code guardrails changed nothing.</div>', unsafe_allow_html=True)

    st.markdown('<div style="font-size:1.15rem;font-weight:650;margin:18px 0 10px">Who approved it</div>', unsafe_allow_html=True)
    a = approvals.get(cid)
    if a:
        when = str(a.get("timestamp", "")).replace("T", " ")
        st.markdown(f'<div class="ui-card">{ui.pill(DONE.get(a["human_action"], a["human_action"]), "accent")} '
                    f'by <b>{ui.esc(a["approver"])}</b> at {ui.esc(when)}<div style="color:var(--muted);margin-top:6px">'
                    f'Note: {ui.esc(a.get("note") or "No note")}</div></div>', unsafe_allow_html=True)
    elif not (ROOT / "data/logs/approvals.jsonl").is_file():
        st.markdown('<div class="note">No approvals have been recorded yet, so there is nothing to show here.</div>', unsafe_allow_html=True)
    elif d["decision"] == "act":
        st.markdown('<div class="note good">No person was needed. The desk handled this case alone.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="note warn">Still waiting for a person to decide.</div>', unsafe_allow_html=True)
