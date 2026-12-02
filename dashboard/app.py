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
    st.title("Perishables Exception Desk")
    st.caption("MAAO term project. All data is synthetic. This page shows what is merged into main.")
    names = ["Progress", "Who does what", "Sample decisions", "Policy"] + (["Results"] if RESULTS.is_file() else [])
    tabs = st.tabs(names)

    with tabs[0]:
        done = module_states()
        st.progress(sum(done.values()) / len(done), text=f"{sum(done.values())} of {len(done)} modules done")
        rows = ["| Module | Owner | Status |", "|---|---|---|"]
        for mid, (owner, name, needs, _, _) in check.MODULES.items():
            waiting = [need for need in needs if not done[need]]
            if done[mid]:
                state = "✅ Done"
            elif waiting:
                state = "⏳ Waiting for " + ", ".join(waiting)
            else:
                state = "🟢 Can start"
            rows.append(f"| **{mid}** {name} | {owner} | {state} |")
        st.markdown("\n".join(rows))
        st.caption("Before coding, still run: python check.py start <module>")

    with tabs[1]:
        st.caption("Presentation Fri 4 Dec, 4 pm. 12 minutes plus 5 minutes of questions. Ticks come from the module checks.")
        for person, role, tasks in PLAN:
            with st.container(border=True):
                st.subheader(f"{person} · {role}")
                rows = ["| Task | Due | Status |", "|---|---|---|"]
                for task, due, mid in tasks:
                    state = "" if mid is None else ("✅ Done" if module_states().get(mid) else "⏳ To do")
                    if due == "Done":
                        state = "✅ Done"
                    rows.append(f"| {task} | {due} | {state} |")
                st.markdown("\n".join(rows))

    with tabs[2]:
        st.warning("Sample data, not results.")
        for d in load_jsonl(ROOT / "data" / "samples" / "decisions.jsonl"):
            with st.container(border=True):
                st.markdown(f"**{d['case_id']}: {d['decision'].upper()}** ({d['action']})")
                if d["supplier_id"]:
                    st.write(f"Supplier {d['supplier_id']}, quantity {d['qty']:,}, value Rs {d['order_value']:,}")
                st.write(d["reason"])
                st.caption("Clauses: " + ", ".join(d["cited_clauses"]))

    with tabs[3]:
        st.markdown((ROOT / "policy" / "POLICY.md").read_text(encoding="utf-8"))

    if RESULTS.is_file():
        with tabs[4]:
            st.caption("From score/results/scored_run.json. Synthetic data.")
            st.json(json.loads(RESULTS.read_text(encoding="utf-8")))


st.set_page_config(page_title="Exception Desk")
pages = [st.Page(status_page, title="Status", default=True),
         st.Page(str(Path(__file__).parent / "control_room.py"), title="Control Room", url_path="control-room"),
         st.Page(str(Path(__file__).parent / "forecast_sim.py"), title="Forecast and simulation", url_path="forecast-simulation")]
if SCREEN.is_file():
    pages.append(st.Page(SCREEN, title="Approval screen", url_path="approvals"))
current = st.navigation(pages)
if current.title == "Approval screen":
    st.sidebar.info("Online copy: clicks saved here can be lost. Live runs happen on Meghna's laptop.")
current.run()
