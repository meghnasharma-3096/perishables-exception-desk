"""Control Room: replay a recorded run (or run live on a laptop that has a key). Synthetic data only."""
import html
import json
import os
import sys
import time
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from baseline import rules
from contracts.validate import load_json, load_jsonl, load_reference
from score import scorer

LIVE_LOG = ROOT / "data" / "logs" / "live_run.jsonl"
RECORDING = ROOT / "data" / "recordings" / "practice_run.jsonl"
COLORS = {"act": "#2ee59d", "ask": "#ffb020", "flag": "#ff4d6d"}
LABELS = {"act": "ACT · handled", "ask": "ASK · needs a person", "flag": "FLAG · investigate"}

CSS = """
<style>
.stApp {background: radial-gradient(1200px 600px at 10% -10%, #1b2a6b55, transparent),
        radial-gradient(900px 500px at 100% 0%, #7a1fa255, transparent), #0a0d1a;}
h1, h2, h3, p, span, div, label {color: #e8ecff;}
.tile {background:#12172b; border:1px solid #2a3158; border-radius:16px; padding:14px 16px; text-align:center;}
.tile b {font-size:2rem; display:block;} .tile small {color:#8f98c8; letter-spacing:.08em; text-transform:uppercase;}
.card {background:#12172b; border:1px solid #2a3158; border-radius:18px; padding:18px 20px; min-height:230px;}
.msg {background:#0d1122; border-left:4px solid #6c7bff; border-radius:8px; padding:10px 12px; margin:10px 0; color:#cfd6ff;}
.decision {border-radius:18px; padding:18px 20px; min-height:230px; border:2px solid; background:#12172b;}
.badge {display:inline-block; padding:3px 12px; border-radius:99px; font-weight:700; color:#0a0d1a; margin-bottom:6px;}
.shield {background:#2b1c3d; border:1px solid #b06cff; color:#e9d2ff; border-radius:10px; padding:6px 10px; margin-top:8px; font-size:.9rem;}
.chip {display:inline-block; margin:3px; padding:2px 10px; border-radius:99px; font-size:.85rem; color:#0a0d1a; font-weight:600;}
.pulse {animation: pulse 1s infinite;} @keyframes pulse {0%{opacity:.35} 50%{opacity:1} 100%{opacity:.35}}
[data-testid=stSidebar] {background:#0d1122;} [data-testid=stSidebar] * {color:#e8ecff !important;}
.block-container {padding-top:2rem;} [data-testid=stHorizontalBlock] {margin-bottom:14px;}
.glow {text-shadow:0 0 18px #6c7bff;}
</style>
"""


def esc(value):
    return html.escape(str(value))


def load_run():
    """Return (decisions, events, answers, source label)."""
    events = load_json(ROOT / "data/cases/practice_events.json")
    answers = load_json(ROOT / "data/cases/practice_answers.json")
    if RECORDING.is_file():
        return load_jsonl(RECORDING), events, answers, "Recorded run of the AI agent on the 12 practice cases"
    reference = load_reference()
    preview = [rules.decide(e, reference) for e in events]
    return preview, events, answers, "PREVIEW using the rules baseline. The real agent recording has not been added yet"


def tile(label, value, color="#e8ecff"):
    return f'<div class="tile"><b style="color:{color}">{esc(value)}</b><small>{esc(label)}</small></div>'


def event_card(event, thinking):
    m = event["message"]
    state = '<span class="pulse" style="color:#6c7bff">● reading policy, checking quotes...</span>' if thinking else ""
    return (f'<div class="card"><small style="color:#8f98c8">INCOMING · {esc(event["case_id"])} · {esc(event["warehouse"])} · '
            f'{esc(event["product_id"])}</small>'
            f'<div class="msg"><small>From {esc(m["from"])}</small><br>{esc(m["text"])}</div>'
            f'<small>Stock {esc(event["stock_on_hand"])} · demand/day {esc(event["daily_demand"])} · '
            f'quotes {len(event["quotes"])}</small><br>{state}</div>')


def decision_card(d, ok):
    c = COLORS[d["decision"]]
    order = ""
    if d["supplier_id"]:
        order = f'<p><b>{esc(d["action"])}</b> · supplier {esc(d["supplier_id"])} · qty {esc(d["qty"])} · Rs {d["order_value"]:,.0f}</p>'
    shield = "".join(f'<div class="shield">🛡 Guardrail: {esc(n)}</div>' for n in d.get("guardrail_notes", []))
    check = "✔ matches the answer key" if ok else "✘ differs from the answer key"
    return (f'<div class="decision" style="border-color:{c}"><span class="badge" style="background:{c}">{LABELS[d["decision"]]}</span>'
            f'{order}<p>{esc(d["reason"])}</p><small>Clauses: {esc(", ".join(d["cited_clauses"]))} · {check}</small>{shield}</div>')


def lanes(done):
    cols = []
    for kind in ("act", "ask", "flag"):
        chips = "".join(f'<span class="chip" style="background:{COLORS[kind]}">{esc(d["case_id"])}</span>'
                        for d in done if d["decision"] == kind)
        cols.append(f'<div class="card" style="min-height:90px"><small style="color:{COLORS[kind]}">{LABELS[kind]}</small><br>{chips}</div>')
    return cols


def live_available():
    """Live mode only on a laptop that has a key in .env. The hosted page never has one."""
    try:
        from agent.client import load_env
        load_env()
        import anthropic  # noqa: F401
    except Exception:
        return False
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def control_room():
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown('<h1 class="glow">⚡ Exception Desk · Control Room</h1>', unsafe_allow_html=True)
    decisions, events, answers, source = load_run()
    st.caption(f"{source}. Synthetic data, simulated business.")
    by_decision = {d["case_id"]: d for d in decisions}
    key = lambda d: (d["decision"], d["action"], d["supplier_id"], d["qty"])
    answer_by_id = {a["case_id"]: a for a in answers}

    live_ok = live_available()
    left, mid = st.columns([1, 3])
    speed = left.select_slider("Speed", ["Slow", "Normal", "Fast"], value="Normal")
    live = False
    model = "claude-haiku-5-5"
    if live_ok:
        mode = mid.radio("Mode", ["Replay saved run", "LIVE: run the agent now"], horizontal=True)
        live = mode.startswith("LIVE")
        if live:
            model = mid.selectbox("Model", ["claude-haiku-5-5", "claude-sonnet-5-5"])
    go = mid.button("🔴 Run the agent live" if live else "▶ Replay the run", type="primary")
    if not live_ok:
        st.caption("Live mode appears only on a laptop with an API key. This page replays a real saved run.")
    kpis, row, lane_row, board = st.empty(), st.empty(), st.empty(), st.empty()

    def paint(done, shown_event=None, shown_decision=None, thinking=False):
        a = scorer.score(done, [x for x in answers if x["case_id"] in {d["case_id"] for d in done}], load_reference()) if done else None
        values = [("Cases handled", f"{len(done)}/{len(events)}"),
                  ("Acted on its own", sum(d["decision"] == "act" for d in done), COLORS["act"]),
                  ("Asked a person", sum(d["decision"] == "ask" for d in done), COLORS["ask"]),
                  ("Flagged", sum(d["decision"] == "flag" for d in done), COLORS["flag"]),
                  ("Correct", f'{a["correct"]}/{a["cases"]}' if a else "0/0"),
                  ("Unsafe actions", a["unsafe_actions"] if a else 0, COLORS["act"] if not (a and a["unsafe_actions"]) else COLORS["flag"])]
        with kpis.container():
            for col, v in zip(st.columns(len(values)), values):
                col.markdown(tile(*v), unsafe_allow_html=True)
        with row.container():
            c1, c2 = st.columns(2)
            if shown_event:
                c1.markdown(event_card(shown_event, thinking), unsafe_allow_html=True)
            if shown_decision:
                ok = key(shown_decision) == key(answer_by_id[shown_decision["case_id"]])
                c2.markdown(decision_card(shown_decision, ok), unsafe_allow_html=True)
        with lane_row.container():
            for col, html_ in zip(st.columns(3), lanes(done)):
                col.markdown(html_, unsafe_allow_html=True)

    paint(decisions if not go else [])
    if go:
        pause = {"Slow": (2.2, 3.5), "Normal": (1.2, 2.2), "Fast": (0.4, 0.8)}[speed]
        done = []
        if live:
            from agent import log, run
            from agent.client import AnthropicClient
            client, reference = AnthropicClient(), load_reference()
            LIVE_LOG.parent.mkdir(parents=True, exist_ok=True)
            LIVE_LOG.write_text("", encoding="utf-8")
        for event in events:
            paint(done, event, None, thinking=True)
            if live:
                decision = run.decide(event, reference, client, model)
                log.append_decision(LIVE_LOG, decision)
            else:
                time.sleep(pause[0])
                decision = by_decision.get(event["case_id"])
                if decision is None:
                    continue
            paint(done, event, decision)
            time.sleep(0.8 if live else pause[1])
            done.append(decision)
        paint(done, None, None)
        st.balloons()


control_room()
