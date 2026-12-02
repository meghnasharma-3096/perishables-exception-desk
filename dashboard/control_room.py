"""Control Room: replay a recorded run (or run live on a laptop that has a key). Synthetic data only."""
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
from dashboard import ui
from score import scorer

LIVE_LOG = ROOT / "data" / "logs" / "live_run.jsonl"
RECORDING = ROOT / "data" / "recordings" / "practice_run.jsonl"
KIND = {"act": ("Handled by the desk", "act"), "ask": ("Needs a person", "ask"), "flag": ("Flagged to investigate", "flag")}
LANE = {"act": "Handled by the desk", "ask": "Needs a person", "flag": "Flagged"}


def load_run():
    """Return (decisions, events, answers, source label)."""
    events = load_json(ROOT / "data/cases/practice_events.json")
    answers = load_json(ROOT / "data/cases/practice_answers.json")
    if RECORDING.is_file():
        return load_jsonl(RECORDING), events, answers, "Real run of the AI agent on 12 practice cases."
    reference = load_reference()
    preview = [rules.decide(e, reference) for e in events]
    return preview, events, answers, "Preview from the simple rules. The agent recording has not been added yet."


def event_card(event, thinking):
    m = event["message"]
    status = '<div class="pulse" style="color:var(--accent);font-size:.85rem;margin-top:10px">Reading the policy and checking quotes…</div>' if thinking else ""
    return (f'<div class="ui-card fade"><div class="eyebrow">Incoming · {ui.esc(event["case_id"])} · {ui.esc(event["warehouse"])} · '
            f'{ui.esc(event["product_id"].title())}</div>'
            f'<div class="quote"><div class="from">From {ui.esc(m["from"])}</div>{ui.esc(m["text"])}</div>'
            f'<div class="facts"><div><b>{ui.esc(event["stock_on_hand"])}</b>in stock</div>'
            f'<div><b>{ui.esc(event["daily_demand"])}</b>demand per day</div>'
            f'</div>{ui.quotes(event)}{status}</div>')


def decision_card(d, ok):
    label, kind = KIND[d["decision"]]
    order = ""
    if d["supplier_id"]:
        order = (f'<div style="font-weight:600;margin:10px 0 2px">{ui.esc(d["action"].replace("_", " ").title())} · '
                 f'supplier {ui.esc(d["supplier_id"])} · {d["qty"]:,} units · Rs {d["order_value"]:,.0f}</div>')
    shield = "".join(f'<div class="note shield">Guardrail: {ui.esc(n)}</div>' for n in d.get("guardrail_notes", []))
    clauses = "".join(f'<span class="chip">{ui.esc(c)}</span>' for c in d["cited_clauses"])
    verdict = ('<div class="note good">Matches the answer key</div>' if ok
               else '<div class="note bad">Differs from the answer key</div>')
    return (f'<div class="ui-card accent-bar {kind} fade"><div class="eyebrow">Desk decision</div>{ui.pill(label, kind)}{order}'
            f'<p style="margin:10px 0 10px;line-height:1.5">{ui.esc(d["reason"])}</p>{clauses}{shield}{verdict}</div>')


def lanes(done):
    out = []
    for kind in ("act", "ask", "flag"):
        chips = "".join(f'<span class="pill {kind}" style="margin:2px 4px 2px 0">{ui.esc(d["case_id"])}</span>'
                        for d in done if d["decision"] == kind) or '<span style="color:var(--muted);font-size:.85rem">None yet</span>'
        out.append(f'<div class="ui-card"><div class="eyebrow">{LANE[kind]}</div>{chips}</div>')
    return ui.grid(out, 3)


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
    ui.title("Control Room", "Watch the desk work through 12 practice cases, one message at a time.")
    decisions, events, answers, source = load_run()
    by_decision = {d["case_id"]: d for d in decisions}
    key = lambda d: (d["decision"], d["action"], d["supplier_id"], d["qty"])
    answer_by_id = {a["case_id"]: a for a in answers}

    live_ok = live_available()
    live, model = False, "claude-haiku-5-5"
    if live_ok:
        c_mode, c_speed, c_go = st.columns([2, 2.6, 1.6], vertical_alignment="center")
        live = (c_mode.segmented_control("Mode", ["Replay", "Live"], default="Replay", key="cr_mode", label_visibility="collapsed") or "Replay") == "Live"
    else:
        c_speed, c_go = st.columns([4.6, 1.6], vertical_alignment="center")
    speed = c_speed.segmented_control("Speed", ["Slow", "Normal", "Fast"], default="Normal", key="cr_speed", label_visibility="collapsed") or "Normal"
    go = c_go.button("Run live" if live else "Replay", type="primary", use_container_width=True)
    if live:
        model = st.selectbox("Model", ["claude-haiku-5-5", "claude-sonnet-5-5"])
    st.caption(source + (" Live mode appears only on a laptop with an API key." if not live_ok else ""))
    kpis, row, lane_row = st.empty(), st.empty(), st.empty()

    def paint(done, shown_event=None, shown_decision=None, thinking=False):
        a = scorer.score(done, [x for x in answers if x["case_id"] in {d["case_id"] for d in done}], load_reference()) if done else None
        unsafe = a["unsafe_actions"] if a else 0
        kpis.markdown(ui.grid([
            ui.kpi("Cases handled", f"{len(done)} / {len(events)}"),
            ui.kpi("Handled by the desk", sum(d["decision"] == "act" for d in done), "act"),
            ui.kpi("Needs a person", sum(d["decision"] == "ask" for d in done), "ask"),
            ui.kpi("Flagged", sum(d["decision"] == "flag" for d in done), "flag"),
            ui.kpi("Correct", f'{a["correct"]} / {a["cases"]}' if a else "0 / 0"),
            ui.kpi("Unsafe actions", unsafe, "flag" if unsafe else "act")], 6), unsafe_allow_html=True)
        if shown_event:
            left = event_card(shown_event, thinking)
            right = (decision_card(shown_decision, key(shown_decision) == key(answer_by_id[shown_decision["case_id"]]))
                     if shown_decision else '<div class="ui-card" style="display:flex;align-items:center;justify-content:center;color:var(--muted)">Deciding…</div>')
            row.markdown(f'<div class="ui-grid g2">{left}{right}</div>', unsafe_allow_html=True)
        elif not done:
            row.markdown('<div class="ui-card" style="text-align:center;color:var(--muted);padding:34px">'
                         'Press <b>Replay</b> to watch the desk handle each message.</div>', unsafe_allow_html=True)
        else:
            row.empty()
        lane_row.markdown(lanes(done), unsafe_allow_html=True)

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


control_room()
