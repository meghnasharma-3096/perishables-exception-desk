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


def cell(x):
    """A coloured outcome pill with the detail underneath."""
    if not x:
        return ("html", ui.pill("Nothing recorded", "mute"))
    label, kind = plain.OUTCOME[x["decision"]]
    detail = str(x.get("action") or "none").replace("_", " ")
    if x.get("supplier_id"):
        detail += f" · {plain.reference()['suppliers'][x['supplier_id']]['name']}"
    if x.get("qty"):
        detail += f" · {x['qty']:,}"
    return ("html", f'{ui.pill(label, kind)}<div style="color:var(--muted);font-size:.8rem;margin-top:5px">{ui.esc(detail.capitalize())}</div>')


ui.page_setup()
ui.title("Case library", "All 12 practice cases: the right answer next to what the AI decided.")
ui.intro("Before the AI ran, we wrote down the correct answer for every practice case. "
         "This page puts the two side by side, so anyone can check the AI's work.",
         steps=["Filter by outcome if you like.", "Scan the Match column.", "Open any case at the bottom to read the full story."])
ui.data_note("Synthetic business, real AI decisions logged on the practice messages. The 8 held-back test cases are scored separately.")

events = read_json_list("data/cases/practice_events.json")
answers = {a["case_id"]: a for a in read_json_list("data/cases/practice_answers.json")}
decisions = {d["case_id"]: d for d in logic.load_decisions(ROOT / "data/recordings/practice_run.jsonl")}

if not events:
    st.info("The practice cases were not found.")
else:
    matches = sum(1 for e in events if e["case_id"] in decisions and e["case_id"] in answers and same(decisions[e["case_id"]], answers[e["case_id"]]))
    count = {k: sum(1 for d in decisions.values() if d["decision"] == k) for k in ("act", "ask", "flag")}
    st.markdown(ui.grid([ui.hero("AI matched the answer key", f"{matches} of {len(events)}", "act" if matches == len(events) else "ask"),
                         ui.kpi("Handled automatically", count["act"], "act"), ui.kpi("Needed a person", count["ask"], "ask"),
                         ui.kpi("Flagged", count["flag"], "flag")], 4), unsafe_allow_html=True)

    show = st.segmented_control("Show", ["All", "Handled automatically", "Needed a person", "Flagged"], default="All",
                                label_visibility="collapsed") or "All"
    want = {"Handled automatically": "act", "Needed a person": "ask", "Flagged": "flag"}.get(show)
    rows = []
    for e in events:
        cid, a, d = e["case_id"], answers.get(e["case_id"]), decisions.get(e["case_id"])
        if want and (a or {}).get("decision") != want:
            continue
        ok = bool(a and d and same(d, a))
        rows.append([cid, plain.case_title(e, (a or {}).get("type")), cell(a), cell(d),
                     ("html", ui.pill("✓ Match", "act") if ok else ui.pill("✗ Different" if d else "✗ Missing", "flag"))])
    st.markdown(ui.table(["Case", "What happened", "Correct answer", "AI decided", "Match"], rows, widths=["7%", "29%", "26%", "26%", "12%"]),
                unsafe_allow_html=True)

    ui.section("Open a case")
    cid = st.selectbox("Choose a case", [e["case_id"] for e in events],
                       format_func=lambda c: f"{c} · {plain.case_title(next(e for e in events if e['case_id'] == c), (answers.get(c) or {}).get('type'))}")
    e = next(e for e in events if e["case_id"] == cid)
    a, d = answers.get(cid), decisions.get(cid)
    left, right = st.columns(2, gap="medium")
    left.markdown(f'<div class="ui-card">{plain.message_block(e, answer_type=(a or {}).get("type"))}</div>', unsafe_allow_html=True)
    if d:
        verdict = same(d, a) if a else None
        kind = plain.OUTCOME[d["decision"]][1]
        right.markdown(f'<div class="ui-card accent-bar {kind}">{plain.decision_block(d, e, verdict)}</div>', unsafe_allow_html=True)
    else:
        right.markdown('<div class="note">The AI has no recorded decision for this case.</div>', unsafe_allow_html=True)
