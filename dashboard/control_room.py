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
from dashboard import plain, ui
from score import scorer

LIVE_LOG = ROOT / "data" / "logs" / "live_run.jsonl"
RECORDING = ROOT / "data" / "recordings" / "practice_run.jsonl"
def load_run():
    """Return (decisions, events, answers, source label)."""
    events = load_json(ROOT / "data/cases/practice_events.json")
    answers = load_json(ROOT / "data/cases/practice_answers.json")
    if RECORDING.is_file():
        return load_jsonl(RECORDING), events, answers, "These are the real decisions the AI made when we ran it on the 12 practice messages."
    reference = load_reference()
    preview = [rules.decide(e, reference) for e in events]
    return preview, events, answers, "Preview using simple rules. The real AI recording has not been added yet."


def lanes(done, events_by_id, types):
    out = []
    for kind, title in (("act", "Handled automatically"), ("ask", "Waiting for a person's approval"), ("flag", "Flagged for investigation")):
        chips = "".join(f'<div style="margin:5px 0;font-size:.88rem"><span class="pill {kind}" style="margin-right:6px">{i + 1}</span>'
                        f'{ui.esc(plain.case_title(events_by_id[d["case_id"]], types.get(d["case_id"])))}</div>'
                        for i, d in enumerate(done) if d["decision"] == kind) or '<span style="color:var(--muted);font-size:.88rem">Nothing yet</span>'
        out.append(f'<div class="ui-card"><div class="eyebrow">{title}</div>{chips}</div>')
    return ui.grid(out, 3)


def live_available():
    """Live mode needs an AI key: from .env on a laptop, or from Streamlit Secrets on the hosted site."""
    try:
        from agent.client import load_env
        load_env()
        import anthropic  # noqa: F401
    except Exception:
        return False
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def control_room():
    ui.title("Control Room", "Watch the AI desk handle 12 pretend supplier messages.")
    ui.intro("A perishables distributor (milk, curd, paneer, vegetables) gets messages from suppliers all day: deliveries running late, "
             "spoiled goods, price rises, cancelled orders, even scam emails. This page replays how our AI assistant dealt with 12 of them, one by one. "
             "It is a simulation, so nothing is really ordered.",
             steps=["Press the Start the demo button below.",
                    "For each message you will see what arrived, then what the AI decided and why.",
                    "At the bottom, every message is sorted into one of three boxes."],
             legend=[(("act", "Handled automatically"), "small, safe cases the AI settles itself"),
                     (("ask", "Needs a person's approval"), "the AI suggests, a human says yes or no"),
                     (("flag", "Flagged for investigation"), "suspicious or unclear, so the AI does nothing")])
    decisions, events, answers, source = load_run()
    by_decision = {d["case_id"]: d for d in decisions}
    events_by_id = {e["case_id"]: e for e in events}
    key = lambda d: (d["decision"], d["action"], d["supplier_id"], d["qty"])
    answer_by_id = {a["case_id"]: a for a in answers}
    types = {a["case_id"]: a.get("type") for a in answers}
    order = {e["case_id"]: i + 1 for i, e in enumerate(events)}

    live_ok = live_available()
    live, model = False, "claude-haiku-5-5"
    if live_ok:
        c_mode, c_speed = st.columns([1, 1], vertical_alignment="center")
        live = (c_mode.segmented_control("Mode", ["Saved run", "Live AI run"], default="Saved run", key="cr_mode", label_visibility="collapsed") or "Saved run") == "Live AI run"
    else:
        c_speed = st.container()
    speed = c_speed.segmented_control("Speed", ["Slow", "Normal", "Fast"], default="Normal", key="cr_speed", label_visibility="collapsed") or "Normal"
    if live:
        model = st.selectbox("Which AI model", ["claude-haiku-5-5", "claude-sonnet-5-5"], format_func=lambda m: {"claude-haiku-5-5": "Claude Haiku (fast, cheaper)", "claude-sonnet-5-5": "Claude Sonnet (larger)"}[m])
    st.caption(source + ("" if live_ok else " Live mode appears only when an AI key is set up for this site."))

    # Run state survives page reruns, so a click on Pause or Stop never loses progress.
    run = st.session_state.setdefault("cr_run", {"status": "idle", "i": 0, "done": [], "live": live})
    if run["live"] != live:
        run.update(status="idle", i=0, done=[], live=live)
    st.session_state["cr_run"] = run

    def start_fresh(): run.update(status="running", i=0, done=[], live=live)
    def pause(): run["status"] = "paused"
    def resume(): run["status"] = "running"
    def stop(): run["status"] = "stopped"

    status = run["status"]
    note = {"idle": "Nothing is running yet.", "running": f"Running: message {min(run['i'] + 1, len(events))} of {len(events)}. Pause or Stop whenever you like.",
            "paused": f"Paused after {run['i']} of {len(events)} messages. Press Continue to carry on from here, or Restart to begin again.",
            "stopped": f"Stopped after {run['i']} of {len(events)} messages. The results so far stay on screen. Press Start again for a fresh run.",
            "finished": f"Finished. All {len(events)} messages are handled. Press Start again to watch it once more."}[status]
    # Same layout in every state (4 slots), so Streamlit overwrites buttons in place and no stale copy is left behind.
    cols = st.columns([1.6, 0.95, 1.05, 3.75], vertical_alignment="center")
    main_label, main_cb = {"idle": ("▶  Start the demo", start_fresh), "running": ("❚❚  Pause", pause), "paused": ("▶  Continue", resume),
                           "stopped": ("↻  Start again", start_fresh), "finished": ("↻  Start again", start_fresh)}[status]
    if live and status == "idle":
        main_label = "▶  Run live AI"
    cols[0].button(main_label, type="primary", on_click=main_cb, key="cr_main")
    if status in ("running", "paused"):
        cols[1].button("■  Stop", on_click=stop, key="cr_stop")
    else:
        cols[1].empty()
    if status == "paused":
        cols[2].button("↻  Restart", on_click=start_fresh, key="cr_restart")
    else:
        cols[2].empty()
    colour = {"act": "var(--act)", "ask": "var(--ask)", "flag": "var(--flag)"}
    segs = ""
    for k in range(len(events)):
        if k < len(run["done"]):
            c, extra = colour[run["done"][k]["decision"]], ""
        elif k == run["i"] and status == "running":
            c, extra = "var(--accent)", "animation:cr-pulse 1s ease-in-out infinite;"
        else:
            c, extra = "var(--line)", ""
        segs += f'<span style="flex:1;height:10px;border-radius:99px;background:{c};{extra}"></span>'
    cols[3].markdown(f'<style>@keyframes cr-pulse{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}</style>'
                     f'<div style="display:flex;gap:4px;align-items:center" title="One segment per message: green handled, amber needs approval, red flagged">{segs}</div>'
                     f'<div style="color:var(--muted);font-size:.78rem;margin-top:6px;text-align:right">{len(run["done"])} of {len(events)} messages done</div>', unsafe_allow_html=True)
    if True:
        st.markdown(f'<div class="note" style="margin:6px 0 14px">{ui.esc(note)}</div>', unsafe_allow_html=True)
    kpis, row, lane_row = st.empty(), st.empty(), st.empty()

    def paint(done, shown_event=None, shown_decision=None, thinking=False):
        a = scorer.score(done, [x for x in answers if x["case_id"] in {d["case_id"] for d in done}], load_reference()) if done else None
        unsafe = a["unsafe_actions"] if a else 0
        kpis.markdown(ui.grid([
            ui.kpi("Messages handled", f"{len(done)} of {len(events)}"),
            ui.kpi("Settled by the AI alone", sum(d["decision"] == "act" for d in done), "act"),
            ui.kpi("Waiting for a person", sum(d["decision"] == "ask" for d in done), "ask"),
            ui.kpi("Flagged", sum(d["decision"] == "flag" for d in done), "flag"),
            ui.kpi("Matches the answer key", f'{a["correct"]} of {a["cases"]}' if a else "0 of 0"),
            ui.kpi("Unsafe actions", unsafe, "flag" if unsafe else "act")], 6), unsafe_allow_html=True)
        if shown_event:
            cid = shown_event["case_id"]
            left = f'<div class="ui-card fade">{plain.message_block(shown_event, order[cid], len(events), thinking, types.get(cid))}</div>'
            right = (f'<div class="ui-card accent-bar {shown_decision["decision"]} fade">{plain.decision_block(shown_decision, shown_event, key(shown_decision) == key(answer_by_id[cid]))}</div>'
                     if shown_decision else '<div class="ui-card" style="display:flex;align-items:center;justify-content:center;color:var(--muted)">The AI is deciding…</div>')
            row.markdown(f'<div class="ui-grid g2">{left}{right}</div>', unsafe_allow_html=True)
        elif not done:
            row.markdown('<div class="ui-card" style="text-align:center;color:var(--muted);padding:34px">'
                         'Press <b>Start the demo</b> above to begin.</div>', unsafe_allow_html=True)
        else:
            row.empty()
        lane_row.markdown(lanes(done, events_by_id, types), unsafe_allow_html=True)

    if status == "idle":
        paint(decisions)
        return
    done = run["done"]
    if status != "running":
        last = events[run["i"] - 1] if run["i"] else None
        paint(done, last, done[-1] if done else None)
        return
    pause_s = {"Slow": (2.2, 3.5), "Normal": (1.2, 2.2), "Fast": (0.4, 0.8)}[speed]
    if live:
        from agent import log, run as agent_run
        from agent.client import AnthropicClient
        client, reference = AnthropicClient(), load_reference()
        LIVE_LOG.parent.mkdir(parents=True, exist_ok=True)
        if run["i"] == 0:
            LIVE_LOG.write_text("", encoding="utf-8")
    while run["i"] < len(events):
        event = events[run["i"]]
        paint(done, event, None, thinking=True)
        if live:
            decision = agent_run.decide(event, reference, client, model)
            log.append_decision(LIVE_LOG, decision)
        else:
            time.sleep(pause_s[0])
            decision = by_decision.get(event["case_id"])
        paint(done, event, decision)
        time.sleep(0.8 if live else pause_s[1])
        if decision is not None:
            done.append(decision)
        run["i"] += 1
    run["status"] = "finished"
    st.rerun()


control_room()
