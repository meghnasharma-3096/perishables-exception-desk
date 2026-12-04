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


def timeline(d, ev, a):
    """Four steps from message to person, each with a coloured dot."""
    outcome, kind = plain.OUTCOME.get(d["decision"], (d["decision"], "mute"))
    notes = d.get("guardrail_notes") or []
    if a:
        person = (DONE.get(a["human_action"], a["human_action"]), f'by {a["approver"]}, {str(a.get("timestamp", ""))[:16].replace("T", " ")}', "accent")
    elif d["decision"] == "act":
        person = ("Not needed", "The desk settled it alone. A person can review the log later.", "act")
    else:
        person = ("Waiting for a person", "Open Approvals to decide.", "ask")
    steps = [("Message arrived", plain.case_title(ev, types.get(d["case_id"])) if ev else d["case_id"], "accent"),
             ("AI proposed", outcome, kind),
             ("Code checked it", f"{len(notes)} safety note(s) added" if notes else "No limit was crossed", "flag" if notes else "act"),
             person]
    return '<div class="ui-card spaced"><div class="tl">' + "".join(
        f'<div class="st"><div class="dot {k}"></div><div class="t">{ui.esc(t)}</div><div class="s">{ui.esc(s)}</div></div>' for t, s, k in steps) + "</div></div>"


ui.page_setup()
ui.title("Why it decided", "Pick any case and follow it from the supplier's message to the final say.")
ui.intro("Every decision the desk makes keeps its reason. This page shows one case at a time: what arrived, what the AI proposed, "
         "which policy rules it used, what the code checks did, and whether a person signed off.",
         steps=["Choose a case below.", "Read the timeline from left to right.", "Compare the message with the decision and the rules it cites."])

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
        out = plain.OUTCOME.get(by_case[cid]["decision"], ("", ""))[0]
        return f"{cid} · {plain.case_title(ev, types.get(cid))}  ({out})" if ev else cid

    sample = source == "data/samples/decisions.jsonl"
    ui.data_note("Sample decisions, not results." if sample else
                 "Synthetic business, real AI decisions: these were logged when the agent ran on the practice messages.")
    cid = st.selectbox("Choose a case", list(by_case), format_func=label)
    d, ev = by_case[cid], events.get(cid)
    a = approvals.get(cid)
    outcome, kind = plain.OUTCOME.get(d["decision"], (d["decision"], "mute"))

    st.markdown(timeline(d, ev, a), unsafe_allow_html=True)
    value = plain.money(d["order_value"]) if d.get("order_value") else "No order"
    st.markdown(ui.grid([ui.hero("Decision", outcome, kind),
                         ui.kpi("Action", str(d.get("action", "none")).replace("_", " ").capitalize()),
                         ui.kpi("Order value", value),
                         ui.kpi("Policy rules cited", len(d.get("cited_clauses", [])))], 4), unsafe_allow_html=True)
    left, right = st.columns(2, gap="medium")
    if ev:
        left.markdown(f'<div class="ui-card">{plain.message_block(ev, answer_type=types.get(cid))}</div>', unsafe_allow_html=True)
        right.markdown(f'<div class="ui-card accent-bar {kind}">{plain.decision_block(d, ev)}</div>', unsafe_allow_html=True)
    else:
        left.markdown('<div class="note">The original supplier message was not found for this case.</div>', unsafe_allow_html=True)
        right.markdown(f'<div class="ui-card"><div class="eyebrow">Rules it applied</div>{plain.rule_chips(d)}</div>', unsafe_allow_html=True)

    ui.section("Who signed off")
    if a:
        when = str(a.get("timestamp", "")).replace("T", " ")[:19]
        st.markdown(f'<div class="ui-card">{ui.pill(DONE.get(a["human_action"], a["human_action"]), "accent")} '
                    f'by <b>{ui.esc(a["approver"])}</b> at {ui.esc(when)}<div style="color:var(--muted);margin-top:6px">'
                    f'Note: {ui.esc(a.get("note") or "No note")}</div></div>', unsafe_allow_html=True)
    elif d["decision"] == "act":
        st.markdown('<div class="note good">No person was needed. The desk handled this case alone, inside its limits.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="note warn">Still waiting for a person. Open Approvals to approve, reject or mark it investigated.</div>', unsafe_allow_html=True)
    st.caption(f"Decisions read from {source}.")
