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

import importlib

import check
from dashboard import plain, team_plan, ui

# Streamlit reloads this file on every update but not the helper files it imports, so a hosted site can end up
# running new page code against old helpers. Reloading them here keeps the two in step without a manual reboot.
# Streamlit may already have dropped a changed helper from sys.modules, so import it fresh in that case instead of reloading.
def _fresh(module):
    if sys.modules.get(module.__name__) is module:
        return importlib.reload(module)
    sys.modules.pop(module.__name__, None)
    return importlib.import_module(module.__name__)


check, ui, plain, team_plan = (_fresh(m) for m in (check, ui, plain, team_plan))

from dashboard.team_plan import DUE, EXTRAS, MODULE_PLAIN, PEOPLE
from contracts.validate import load_jsonl

SCREEN = ROOT / "screen" / "app.py"
RESULTS = ROOT / "score" / "results" / "scored_run.json"


@st.cache_data(ttl=60, show_spinner="Running module checks...")
def module_states():
    done = {}
    for mid, (_, _, _, files, _) in check.MODULES.items():
        if mid == "M8":
            # Held-back cases: only look for the files, never open or test them here.
            passes = all((ROOT / f).is_file() for f in files) or (ROOT / "score" / "results" / "scored_run_summary.json").is_file()
        elif mid == "M9":
            # The full results file stays on the run machine; the summary of its printed output is committed.
            passes = (ROOT / "score" / "results" / "scored_run_summary.json").is_file() or not check.problems(mid, must_be_committed=False)
        else:
            passes = not check.problems(mid, must_be_committed=False)
        done[mid] = passes and all(done[need] for need in check.all_needs(mid))
    return done


PAGES = {}


def exists(files):
    return all((ROOT / f).is_file() for f in files)


def start_here():
    ui.intro("A company that sells milk, paneer and vegetables depends on suppliers. Every day suppliers send messages: "
             "a truck is late, a batch is rejected, a price goes up, an order is cancelled, or someone sends a scam email. "
             "Normally a person deals with each one by phone and email, slowly and sometimes wrongly. This project tests an AI assistant that reads each message and decides what to do. "
             "Everything here is a simulation with invented data.")
    st.markdown('<div class="eyebrow">How it works</div>', unsafe_allow_html=True)
    st.markdown(ui.grid([
        '<div class="ui-card"><div style="font-weight:650;margin-bottom:6px">1. Normal orders</div><div style="color:var(--muted);line-height:1.55">When stock runs low, a simple fixed rule places the usual order. No AI is needed.</div></div>',
        '<div class="ui-card"><div style="font-weight:650;margin-bottom:6px">2. Problems go to the AI</div><div style="color:var(--muted);line-height:1.55">The AI reads the message and the company rulebook, then decides: sort it out, ask a person, or flag it.</div></div>',
        '<div class="ui-card"><div style="font-weight:650;margin-bottom:6px">3. Safety checks</div><div style="color:var(--muted);line-height:1.55">Code double-checks the AI. It can never spend Rs 50,000 or more, use an unapproved supplier, or change bank details on its own.</div></div>'], 3),
        unsafe_allow_html=True)
    st.markdown('<div class="eyebrow" style="margin-top:8px">Where to go next</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    for col, title, text, page in ((c1, "Process map", "See how a supplier problem is handled today, and with the desk.", PAGES.get("Process map")),
                                   (c2, "Control Room", "Watch the AI deal with 12 pretend messages, one at a time.", PAGES.get("Control Room")),
                                   (c3, "Does it work?", "The final test on 8 unseen cases, plus three experiments.", PAGES.get("Does it work?"))):
        with col:
            st.markdown(f'<div class="ui-card"><div style="font-weight:650">{title}</div><div style="color:var(--muted);line-height:1.5;margin:6px 0 4px">{text}</div></div>', unsafe_allow_html=True)
            if page is not None:
                st.page_link(page, label=f"Open {title}  →")


def status_strip():
    final = ROOT / "score" / "results" / "scored_run_summary.json"
    done = module_states()
    extras = [exists(f) for _, _, _, f in EXTRAS]
    total, got = len(done) + len(extras), sum(done.values()) + sum(extras)
    cards = [ui.kpi("Things finished", f"{got} of {total}", "act" if got == total else "ask")]
    if final.is_file():
        runs = json.loads(final.read_text(encoding="utf-8"))["runs"]
        ai = [r for k, r in runs.items() if k != "baseline"]
        cards += [ui.kpi("Final test, unseen cases", f'{min(r["correct"] for r in ai)} of {json.loads(final.read_text(encoding="utf-8"))["cases"]}', "act", "Both AI models"),
                  ui.kpi("Unsafe actions by the AI", max(r["unsafe"] for r in ai), "act", f'Simple rules: {runs["baseline"]["unsafe"]}' if "baseline" in runs else "")]
    st.markdown(ui.grid(cards, len(cards)), unsafe_allow_html=True)


def built_tab():
    done = module_states()
    extras = [(n, d, o, exists(f)) for n, d, o, f in EXTRAS]
    total = len(done) + len(extras)
    got = sum(done.values()) + sum(e[3] for e in extras)
    ui.intro("This is the checklist of everything in the project and whether it is finished. A tick is based on whether the files exist, so it updates by itself when someone's work is merged.")
    st.markdown('<div class="eyebrow" style="margin-top:6px">Core system</div>', unsafe_allow_html=True)
    rows = []
    for mid, (owner, _, needs, _, _) in check.MODULES.items():
        name, desc = MODULE_PLAIN[mid]
        waiting = [MODULE_PLAIN[n][0] for n in needs if not done[n]]
        state = (ui.pill("Finished", "act") if done[mid] else ui.pill("Waiting for: " + ", ".join(waiting), "mute") if waiting else ui.pill("Ready to start", "ask"))
        rows.append([("html", f'<b>{ui.esc(name)}</b><div style="color:var(--muted);font-size:.85rem">{ui.esc(desc)}</div>'), PEOPLE[owner][0], ("html", state)])
    st.markdown(ui.table(["What", "Who", "Status"], rows, widths=("62%", "14%", "24%")), unsafe_allow_html=True)
    st.markdown('<div class="eyebrow" style="margin-top:22px">Extra features</div>', unsafe_allow_html=True)
    rows = [[("html", f'<b>{ui.esc(n)}</b><div style="color:var(--muted);font-size:.85rem">{ui.esc(d)}</div>'), PEOPLE[o][0],
             ("html", ui.pill("Finished", "act") if ok else ui.pill("To do", "ask"))] for n, d, o, ok in extras]
    st.markdown(ui.table(["What", "Who", "Status"], rows, widths=("62%", "14%", "24%")), unsafe_allow_html=True)


def rules_tab():
    ui.intro("Every decision the AI makes follows a written rulebook. Here it is in plain English. The AI has to say which rules it used, and a person can check.")
    st.markdown('<div class="eyebrow">The three possible outcomes</div>', unsafe_allow_html=True)
    st.markdown(ui.grid([
        f'<div class="ui-card accent-bar act">{ui.pill("Handled automatically", "act")}<p style="line-height:1.5">The case is small and safe. The AI sorts it out and a person can review it later.</p></div>',
        f'<div class="ui-card accent-bar ask">{ui.pill("Needs a person\'s approval", "ask")}<p style="line-height:1.5">The AI makes a suggestion but cannot go ahead without a human saying yes.</p></div>',
        f'<div class="ui-card accent-bar flag">{ui.pill("Flagged for investigation", "flag")}<p style="line-height:1.5">Something looks wrong. The AI does nothing and a person has to look into it.</p></div>'], 3), unsafe_allow_html=True)
    st.markdown('<div class="eyebrow" style="margin-top:6px">Numbers that matter</div>', unsafe_allow_html=True)
    ref = plain.reference()
    st.markdown(ui.grid([ui.kpi("Most the AI may spend alone", plain.money(ref["approval_limit_inr"]), detail="Rs 50,000 or more needs a person"),
                         ui.kpi("Biggest price rise it accepts", f'{ref["price_rise_limit_pct"]}%', detail="More than that needs a better offer or a person"),
                         ui.kpi("Approved suppliers", sum(s["approved"] for s in ref["suppliers"].values()), detail="One more supplier is not yet approved")], 3), unsafe_allow_html=True)
    groups = [("Deciding what kind of message it is", ["P1", "P2", "P3"]), ("Dealing with each kind of problem", ["P4", "P5", "P6", "P7", "P8"]),
              ("Choosing a supplier and spending money", ["P9", "P10", "P11", "P12"]), ("Normal restocking (no AI)", ["R1", "R2", "R3"])]
    for heading, ids in groups:
        st.markdown(f'<div class="eyebrow" style="margin-top:18px">{heading}</div>', unsafe_allow_html=True)
        rows = [[("html", f'<span class="chip">{("Rule " + i[1:]) if i[0] == "P" else ("Routine rule " + i[1:])}</span>'), ("html", f'<b>{ui.esc(plain.RULES[i][0])}</b>'), plain.RULES[i][1]] for i in ids]
        st.markdown(ui.table(["", "Rule", "In plain English"], rows, widths=("110px", "22%", "auto")), unsafe_allow_html=True)
    with st.expander("Show the official wording of the rulebook"):
        st.markdown((ROOT / "policy" / "POLICY.md").read_text(encoding="utf-8"))


def examples_tab():
    ui.intro("These are example decisions the desk made, shown in the same way you see them elsewhere. They are samples to explain the idea, not test results.")
    events = {e["case_id"]: e for e in json.loads((ROOT / "data" / "samples" / "events.json").read_text(encoding="utf-8"))}
    types = {a["case_id"]: a.get("type") for a in json.loads((ROOT / "data" / "samples" / "answers.json").read_text(encoding="utf-8"))}
    ids = {"X01": "X01"}
    for d in load_jsonl(ROOT / "data" / "samples" / "decisions.jsonl"):
        ev = events.get(d["case_id"])
        if not ev or "message" not in ev:
            continue
        kind = d["decision"]
        st.markdown(f'<div class="ui-card spaced accent-bar {kind}"><div class="ui-grid g2" style="margin:0"><div>{plain.message_block(ev, answer_type=types.get(d["case_id"]))}</div>'
                    f'<div>{plain.decision_block(d, ev)}</div></div></div>', unsafe_allow_html=True)


def team_tab():
    ui.intro("Who did what on the first prototype. All build work is finished and merged.")
    cards = []
    for code, (name, role) in PEOPLE.items():
        items = "".join(f'<div style="display:flex;justify-content:space-between;gap:12px;padding:8px 0;border-top:1px solid var(--line);font-size:.9rem">'
                        f'<span>{ui.esc(t)}</span><span>{ui.pill("Done", "act") if due == "Done" else ui.pill(due, "mute")}</span></div>' for t, due in DUE[code])
        cards.append(f'<div class="ui-card"><div style="font-weight:650;font-size:1.05rem">{ui.esc(name)}</div>'
                     f'<div style="color:var(--muted);font-size:.88rem;margin-bottom:8px">{ui.esc(role)}</div>{items}</div>')
    st.markdown(ui.grid(cards, 2), unsafe_allow_html=True)


def status_page():
    ui.title("Project status", "The first prototype, an assistant for single supplier messages, and what was built around it.")
    status_strip()
    tabs = st.tabs(["Start here", "What is built", "The rules", "Example decisions", "Team"])
    with tabs[0]:
        start_here()
    with tabs[1]:
        built_tab()
    with tabs[2]:
        rules_tab()
    with tabs[3]:
        examples_tab()
    with tabs[4]:
        team_tab()


st.set_page_config(page_title="Planning desk", layout="wide", initial_sidebar_state="auto")
st.session_state["_hosted"] = True
ui.apply()
here = Path(__file__).parent
EXTRA = ROOT / "screen" / "pages"
TITLES = {"Audit_trail": "Why it decided"}
URLS = {"Audit_trail": "why-it-decided"}


def extra(stem):
    """A teammate's page from screen/pages, if it is there."""
    found = sorted(EXTRA.glob(f"*_{stem}.py"))
    return [st.Page(str(found[0]), title=TITLES.get(stem, stem.replace("_", " ")),
                    url_path=URLS.get(stem, stem.replace("_", "-").lower()))] if found else []


start = st.Page(status_page, title="Project status")
about = st.Page(str(here / "forecast_sim.py"), title="Does it work?", url_path="forecast-simulation")
control = st.Page(str(here / "control_room.py"), title="Control Room", url_path="control-room")
desk = st.Page(str(here / "desk.py"), title="Exception Desk", url_path="desk", default=True)
story = st.Page(str(here / "story.py"), title="The story", url_path="story")
planner = st.Page(str(here / "planner_room.py"), title="Planning desk", url_path="planning-desk")
approvals = [st.Page(SCREEN, title="Approvals", url_path="approvals")] if SCREEN.is_file() else []
# The planning desk is the product. Everything from the first prototype and the project pages sits under "Others".
groups = [
    ("First prototype", extra("Process_map") + [control] + approvals + extra("Audit_trail")),
    ("More results and tools", [about] + extra("Case_library") + extra("Cost_and_speed") + extra("ROI_calculator") + extra("What_if")),
    ("Project", [start]),
]
groups = [(name, items) for name, items in groups if items]
listed = {p.title for _, items in groups for p in items} | {planner.title}
leftover = [st.Page(str(f), title=f.stem.split("_", 1)[-1].replace("_", " ")) for f in sorted(EXTRA.glob("*.py"))
            if TITLES.get(f.stem.split("_", 1)[-1], f.stem.split("_", 1)[-1].replace("_", " ")) not in listed]
if leftover:
    groups.append(("More", leftover))
PAGES.update({p.title: p for _, items in groups for p in items} | {planner.title: planner, story.title: story, desk.title: desk})

current = st.navigation([desk, story, planner] + [p for _, items in groups for p in items], position="hidden")

# Mark the current page in our own navigation (Streamlit does not tag a page link as current).
st.markdown(f'<style>[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"][href="{current.url_path}"] {{background:var(--side-active) !important;}}'
            f'[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"][href="{current.url_path}"] * {{font-weight:650 !important;}}</style>', unsafe_allow_html=True)

with st.sidebar:
    st.markdown('<div class="brand"><div class="logo">E</div><div><div class="name">Exception Desk</div>'
                '<div class="tag">Perishables planning agent</div></div></div><div class="navlabel">Product</div>', unsafe_allow_html=True)
    st.page_link(desk, label="Exception Desk", icon=":material/home:")
    st.page_link(planner, label="Planning desk", icon=":material/space_dashboard:")
    with st.expander("Others", expanded=current.title != planner.title):
        for name, items in groups:
            st.markdown(f'<div class="navlabel">{ui.esc(name)}</div>', unsafe_allow_html=True)
            for p in items:
                st.page_link(p, label=p.title)
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)
    st.toggle("Dark mode", key="theme_dark")
    st.markdown('<div class="side-foot">All data is simulated. Decisions shown come from real logged model runs.</div>', unsafe_allow_html=True)
st.session_state["_p1"] = groups + [("Earlier designs of this page", [story, planner])]
current.run()
