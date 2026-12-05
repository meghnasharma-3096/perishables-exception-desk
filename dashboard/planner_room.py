"""Planner v2: Anticipate -> Decide -> Coordinate -> Learn, replayed from real logged runs. Synthetic data only."""
import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dashboard import ui
from planner.world import load
from planner.anticipate import warnings
from planner.episodes import build, HOLDOUT

D = ROOT / "data"
OPTION = {"wait": "Wait for the supplier", "transfer": "Move stock from the other warehouse",
          "rush_one_day": "Rush one day of stock", "rush_bridge": "Rush stock to bridge the gap",
          "transfer_plus_rush": "Move stock and rush the rest", "cancel_and_rush": "Cancel and buy elsewhere"}
STATUS = {"act": ("ok", "Acted within the mandate"), "ask": ("warn", "Asked the Planning Manager"),
          "flag": ("bad", "Flagged, did nothing")}
RULES = {"arithmetic_once": "Arithmetic, once", "always_wait": "Always wait", "always_rush": "Always rush",
         "best_single_decision_in_hindsight": "Best single decision, in hindsight", "agent": "Our agent"}


def jl(path):
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.is_file() else []


def js(path):
    return json.loads(path.read_text()) if path.is_file() else {}


ui.page_setup()
ui.title("Planning desk", "The agent plans for the day, inside a mandate that a named person signs.")
ui.data_note("All data is synthetic and written by the team. Every decision shown here is from a real logged model run.")

world, ref = load(), js(D / "reference.json")
mandate, playbook = js(D / "mandate.json"), js(D / "playbook.json")
tab_a, tab_d, tab_r, tab_l, tab_m = st.tabs(["1 Anticipate", "2 Decide and coordinate", "3 Results", "4 Learn", "The mandate"])

with tab_a:
    ui.intro("Before anything goes wrong, the desk looks a week ahead using the calendar, each supplier's track record and the forecast.")
    today = st.slider("Today is day", 1, 50, 8)
    w = warnings(world, ref, today)
    if not w:
        st.info("No warnings for the coming week.")
    for x in w:
        kind = {"demand_spike": ("warn", "Demand spike"), "supply_risk": ("bad", "Supply risk"),
                "unreliable_estimates": ("mute", "Supplier habit")}[x["kind"]]
        cost = f" If we only react on the day, the rush premium is about Rs {x['cost_if_we_react_late_inr']:,}." \
            if x.get("cost_if_we_react_late_inr") else ""
        st.markdown(f'<div class="ui-card" style="margin-bottom:8px">{ui.pill(kind[1], kind[0])} '
                    f'<b>{ui.esc(x["suggested_action"])}</b><div style="color:var(--muted)">{ui.esc(x["why"] + cost)}</div></div>',
                    unsafe_allow_html=True)

with tab_d:
    sets = {"Practice episodes E1 to E8": ("", None), "Held-back episodes F1 to F3 (never tuned on)": ("_holdout_playbook", HOLDOUT)}
    pick = st.radio("Episodes", list(sets), horizontal=True)
    tag, specs = sets[pick]
    runs = {r["episode_id"]: r for r in jl(D / "planner" / f"episode_runs{tag}.jsonl")}
    _, eps = build(specs)
    eps = {e["episode_id"]: e for e in eps}
    rows = {r["episode_id"]: r for r in js(D / "planner" / f"episode_results{tag}.json").get("rows", [])}
    if not runs:
        st.warning("No logged run for this set yet.")
        st.stop()
    eid = st.selectbox("Episode", list(runs), index=len(runs) - 1)
    ep, run = eps[eid], runs[eid]
    st.caption(f"Day {ep['day']} · {ep['warehouse']} · {ep['product_id']} · supplier {ep['supplier_id']} "
               f"· order {ep['order_qty']} units")
    if eid in rows:
        r = rows[eid]
        m1, m2, m3 = st.columns(3)
        m1.metric("Agent (simulated cost)", f"{r['agent']:,}")
        m2.metric("Fixed rules, decided once", f"{r['arithmetic_once']:,}")
        diff = round(100 * (r["arithmetic_once"] - r["agent"]) / r["arithmetic_once"]) if r["arithmetic_once"] else 0
        m3.metric("Agent vs fixed rules", f"{diff}% lower" if diff > 0 else f"{-diff}% higher" if diff < 0 else "same")
    for msg, step in zip(ep["steps"], run["steps"]):
        st.markdown(f"#### Day {msg['day']}: the supplier writes")
        st.markdown(f'<div class="ui-card" style="font-size:1.15rem;font-style:italic;margin-bottom:10px">'
                    f'"{ui.esc(msg["message"]["text"])}"<div style="font-size:0.8rem;font-style:normal;color:var(--muted)">'
                    f'from {ui.esc(msg["message"]["from"])}</div></div>', unsafe_allow_html=True)
        kind, label = STATUS[step["status"]]
        choice = OPTION.get(step.get("option_id"), step.get("option_id") or "")
        st.markdown(f'<div class="ui-card">{ui.pill(label, kind)} <b>{ui.esc(choice)}</b>'
                    f'<div style="margin-top:8px;font-size:1.05rem;line-height:1.5">{ui.esc(step["reason"])}</div></div>', unsafe_allow_html=True)
        if step.get("mandate_breaches"):
            st.caption("Why it asked: " + "; ".join(step["mandate_breaches"]))
        with st.expander("Drafted messages"):
            st.markdown(f"**To the supplier:** {step.get('supplier_message') or '-'}")
            st.markdown(f"**To outlets:** {step.get('outlet_message') or '-'}")
    if eid in rows:
        r = rows[eid]
        ui.section("What it cost when the real arrival played out (simulated cost score: extra spend + shortage + waste)")
        st.markdown(ui.table(["Approach", "Simulated cost"], [[RULES[k], f"{r[k]:,}"] for k in RULES if k in r], right=(1,)),
                    unsafe_allow_html=True)

with tab_r:
    for label, tag in [("Practice episodes E1 to E8", ""), ("Held-back episodes F1 to F3", "_holdout"),
                       ("Held-back, with approved lessons", "_holdout_playbook")]:
        tot = js(D / "planner" / f"episode_results{tag}.json").get("total_cost_inr")
        if tot:
            ui.section(label + " · simulated cost score, lower is better")
            st.markdown(ui.table(["Approach", "Simulated cost"], [[RULES[k], f"{tot[k]:,}"] for k in RULES if k in tot],
                                 right=(1,)), unsafe_allow_html=True)
    st.caption("Each total is one run. The model can choose differently from run to run. Costs use the team's assumptions.")

with tab_l:
    ui.intro("After each episode the agent writes an after-action review and proposes a lesson. "
             "A lesson only enters the playbook when the Planning Manager approves it.")
    for l in playbook.get("lessons", []):
        kind = "ok" if l.get("status") == "approved" else "mute"
        who = f" · decided by {l['decided_by']}" if l.get("decided_by") else ""
        st.markdown(f'<div class="ui-card" style="margin-bottom:8px">{ui.pill(l.get("status", ""), kind)} '
                    f'<b>{ui.esc(l["id"])}</b> {ui.esc(l["text"])}<div style="color:var(--muted)">'
                    f'Proposed by {ui.esc(l.get("proposed_by", ""))} from {ui.esc(l.get("from_episode", ""))}{ui.esc(who)}</div></div>',
                    unsafe_allow_html=True)
    st.caption("On the three held-back episodes, the lessons changed some choices but not the total cost.")

with tab_m:
    st.json(mandate)
