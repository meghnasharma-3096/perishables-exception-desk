from dashboard import ui
import json
from pathlib import Path

import streamlit as st

from dashboard import plain
from screen import logic

ROOT = Path(__file__).resolve().parent.parent.parent


def read_json_list(rel):
    try:
        return json.loads((ROOT / rel).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


def same(d, a):
    return all(d.get(k) == a.get(k) for k in ("decision", "action", "supplier_id", "qty"))


def say(x):
    """Plain words for one decision or answer."""
    if not x:
        return "Nothing recorded"
    out = plain.OUTCOME[x["decision"]][0] + " · " + str(x.get("action") or "none").replace("_", " ")
    if x.get("supplier_id"):
        out += f" · {plain.reference()['suppliers'][x['supplier_id']]['name']}"
    if x.get("qty"):
        out += f" · {x['qty']:,}"
    return out


ui.page_setup()
ui.title("Case library", "All 12 practice cases: the right answer next to what the agent decided.")
st.markdown('<div class="note warn">Sample data, not results. These are made-up practice cases.</div>', unsafe_allow_html=True)

events = read_json_list("data/cases/practice_events.json")
answers = {a["case_id"]: a for a in read_json_list("data/cases/practice_answers.json")}
decisions = {d["case_id"]: d for d in logic.load_decisions(ROOT / "data/recordings/practice_run.jsonl")}

if not events:
    st.info("The practice cases were not found.")
else:
    matches = sum(1 for e in events if e["case_id"] in decisions and e["case_id"] in answers and same(decisions[e["case_id"]], answers[e["case_id"]]))
    st.markdown(ui.grid([ui.kpi("Cases", len(events)), ui.kpi("Agent matched the answer", f"{matches} of {len(events)}", "act" if matches == len(events) else "ask")], 2),
                unsafe_allow_html=True)
    rows = []
    for e in events:
        cid, a, d = e["case_id"], answers.get(e["case_id"]), decisions.get(e["case_id"])
        ok = bool(a and d and same(d, a))
        rows.append([cid, plain.case_title(e, (a or {}).get("type")), say(a), say(d),
                     ("html", ui.pill("✓ Match", "act") if ok else ui.pill("✗ Different" if d else "✗ Missing", "flag"))])
    st.markdown(ui.table(["Case", "What happened", "Correct answer", "Agent decided", "Match"], rows), unsafe_allow_html=True)

    st.markdown('<div style="font-size:1.15rem;font-weight:650;margin:20px 0 10px">Open a case</div>', unsafe_allow_html=True)
    cid = st.selectbox("Choose a case", [e["case_id"] for e in events])
    e = next(e for e in events if e["case_id"] == cid)
    a, d = answers.get(cid), decisions.get(cid)
    st.markdown(f'<div class="ui-card spaced">{plain.message_block(e, answer_type=(a or {}).get("type"))}</div>', unsafe_allow_html=True)
    if d:
        verdict = same(d, a) if a else None
        st.markdown(f'<div class="ui-card spaced">{plain.decision_block(d, e, verdict)}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="note">The agent has no recorded decision for this case.</div>', unsafe_allow_html=True)
