"""Team status page: what is built, the policy and the sample decisions. No API key needed.

  streamlit run dashboard/app.py
"""
import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import check
from dashboard import ui
from dashboard.team_plan import PLAN
from contracts.validate import load_jsonl

SCREEN = ROOT / "screen" / "app.py"
RESULTS = ROOT / "score" / "results" / "scored_run.json"


@st.cache_data(ttl=60, show_spinner="Running module checks...")
def module_states():
    done = {}
    for mid, (_, _, _, files, _) in check.MODULES.items():
        if mid == "M8":
            # Held-back cases: only look for the files, never open or test them here.
            passes = all((ROOT / f).is_file() for f in files)
        else:
            passes = not check.problems(mid, must_be_committed=False)
        done[mid] = passes and all(done[need] for need in check.all_needs(mid))
    return done


def status_page():
    ui.title("Overview", "Perishables Exception Desk. A routine rule handles normal orders; an AI agent handles the exceptions.")
    names = ["Progress", "Team", "Policy", "Sample decisions"] + (["Results"] if RESULTS.is_file() else [])
    tabs = st.tabs(names)

    with tabs[0]:
        done = module_states()
        total = len(done)
        st.markdown(ui.grid([ui.kpi("Modules done", f"{sum(done.values())} of {total}"),
                             ui.kpi("Still to do", total - sum(done.values()), "ask" if sum(done.values()) < total else "act")], 4),
                    unsafe_allow_html=True)
        rows = []
        for mid, (owner, name, needs, _, _) in check.MODULES.items():
            waiting = [need for need in needs if not done[need]]
            state = (ui.pill("Done", "act") if done[mid] else ui.pill("Waiting for " + ", ".join(waiting), "mute") if waiting
                     else ui.pill("Can start", "ask"))
            rows.append([mid, name, owner, ("html", state)])
        st.markdown(ui.table(["", "Module", "Owner", "Status"], rows), unsafe_allow_html=True)

    with tabs[1]:
        st.caption("Presentation Fri 4 Dec, 4 pm. 12 minutes plus 5 for questions.")
        cards = []
        for person, role, tasks in PLAN:
            items = ""
            for task, due, mid in tasks:
                ok = due == "Done" or (mid is not None and module_states().get(mid))
                items += (f'<div style="display:flex;justify-content:space-between;gap:12px;padding:7px 0;border-top:1px solid var(--line);font-size:.88rem">'
                          f'<span>{ui.esc(task)}</span><span>{ui.pill("Done", "act") if ok else ui.pill(due, "mute")}</span></div>')
            cards.append(f'<div class="ui-card"><div style="font-weight:650">{ui.esc(person)}</div>'
                         f'<div style="color:var(--muted);font-size:.85rem;margin-bottom:8px">{ui.esc(role)}</div>{items}</div>')
        st.markdown(ui.grid(cards, 2), unsafe_allow_html=True)

    with tabs[2]:
        st.markdown((ROOT / "policy" / "POLICY.md").read_text(encoding="utf-8"))

    with tabs[3]:
        st.markdown('<div class="note warn" style="margin-top:0">Sample data, not results.</div>', unsafe_allow_html=True)
        cards = []
        for d in load_jsonl(ROOT / "data" / "samples" / "decisions.jsonl"):
            order = (f'<div style="font-weight:600;margin:8px 0 2px">Supplier {ui.esc(d["supplier_id"])} · {d["qty"]:,} units · Rs {d["order_value"]:,}</div>'
                     if d["supplier_id"] else "")
            cards.append(f'<div class="ui-card accent-bar {d["decision"]}"><div style="font-weight:650">{ui.esc(d["case_id"])} '
                         f'{ui.pill(d["decision"].upper(), d["decision"])}</div>{order}'
                         f'<p style="margin:8px 0;line-height:1.5">{ui.esc(d["reason"])}</p>'
                         + "".join(f'<span class="chip">{ui.esc(c)}</span>' for c in d["cited_clauses"]) + '</div>')
        st.markdown(ui.grid(cards, 2), unsafe_allow_html=True)

    if RESULTS.is_file():
        with tabs[4]:
            st.caption("From score/results/scored_run.json. Synthetic data.")
            st.json(json.loads(RESULTS.read_text(encoding="utf-8")))


st.set_page_config(page_title="Exception Desk", layout="wide", initial_sidebar_state="collapsed")
st.session_state["_hosted"] = True
ui.apply()
ui.brand_bar()
pages = [st.Page(status_page, title="Overview", default=True),
         st.Page(str(Path(__file__).parent / "control_room.py"), title="Control Room", url_path="control-room"),
         st.Page(str(Path(__file__).parent / "forecast_sim.py"), title="Does it work?", url_path="forecast-simulation")]
if SCREEN.is_file():
    pages.append(st.Page(SCREEN, title="Approvals", url_path="approvals"))
for extra in sorted((ROOT / "screen" / "pages").glob("*.py")) if (ROOT / "screen" / "pages").is_dir() else []:
    pages.append(st.Page(str(extra), title=extra.stem.split("_", 1)[-1].replace("_", " ")))
st.navigation(pages, position="top").run()
