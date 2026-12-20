"""Planning desk: Anticipate -> Decide -> Coordinate -> Learn, replayed from real logged runs. Synthetic data only."""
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
STATUS = {"act": ("act", "Acted within the mandate"), "ask": ("ask", "Asked the Planning Manager"),
          "flag": ("flag", "Flagged, did nothing")}
RULES = {"agent": "Our agent", "best_single_decision_in_hindsight": "Best single decision, in hindsight",
         "arithmetic_once": "Fixed rules, decided once", "always_wait": "Always wait", "always_rush": "Always rush"}
KIND = {"demand_spike": ("ask", "Demand spike"), "supply_risk": ("flag", "Supply risk"),
        "unreliable_estimates": ("mute", "Supplier habit")}

CSS = """<style>
.pd-quote {font-size:1.12rem; font-style:italic; line-height:1.5; color:var(--text);}
.pd-from {font-size:.8rem; color:var(--muted); margin-top:8px;}
.pd-choice {font-size:1.15rem; font-weight:700; color:var(--text); margin:8px 0 6px;}
.pd-reason {font-size:1rem; line-height:1.55; color:var(--text);}
.pd-label {font-size:.72rem; letter-spacing:.08em; text-transform:uppercase; color:var(--muted); font-weight:700; margin-bottom:6px;}
.pd-day {display:inline-block; background:var(--accent); color:#fff; border-radius:999px; padding:3px 12px; font-weight:700; font-size:.85rem; margin:18px 0 10px;}
.pd-chips span {display:inline-block; background:var(--soft); border:1px solid var(--line); border-radius:999px; padding:3px 10px; margin:0 6px 6px 0; font-size:.85rem; color:var(--text);}
.pd-bar {display:grid; grid-template-columns:210px 1fr 80px; align-items:center; gap:12px; margin:8px 0; font-size:.92rem;}
.pd-bar .t {background:var(--soft); border-radius:6px; height:22px; overflow:hidden;}
.pd-bar .f {height:100%; background:var(--line); border-radius:6px;}
.pd-bar.hi .f {background:var(--accent);}
.pd-bar.hi {font-weight:700;}
.pd-bar .v {text-align:right; font-variant-numeric:tabular-nums;}
.pd-warn {display:grid; grid-template-columns:1fr auto; gap:12px; align-items:start;}
.pd-flow {display:flex; flex-wrap:wrap; align-items:center; gap:8px; margin:4px 0 18px;}
.pd-flow .s {background:var(--soft); border:1px solid var(--line); border-radius:10px; padding:10px 14px; font-weight:600; font-size:.92rem;}
.pd-flow .s.hi {background:var(--accent); color:#fff; border-color:var(--accent);}
.pd-flow .a {color:var(--muted); font-weight:700;}
.pd-list {margin:8px 0 0 18px; padding:0; line-height:1.6;}
</style>"""


def jl(path):
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.is_file() else []


def js(path):
    return json.loads(path.read_text()) if path.is_file() else {}


def html(s):
    st.markdown(s, unsafe_allow_html=True)


def card(body, extra=""):
    return f'<div class="ui-card" style="margin-bottom:12px;{extra}">{body}</div>'


def cost_bars(values, highlight="agent"):
    keys = [k for k in RULES if k in values]
    top = max(values[k] for k in keys) or 1
    rows = "".join(f'<div class="pd-bar{" hi" if k == highlight else ""}"><div>{ui.esc(RULES[k])}</div>'
                   f'<div class="t"><div class="f" style="width:{values[k] / top * 100:.1f}%"></div></div>'
                   f'<div class="v">{values[k]:,}</div></div>' for k in keys)
    return card(rows)


ui.page_setup()
html(CSS)

world, ref = load(), js(D / "reference.json")
mandate, playbook = js(D / "mandate.json"), js(D / "playbook.json")
_prac, _hold = (js(D / "planner" / f"episode_results{t}.json") for t in ("", "_holdout"))


def _lower(r):
    c = r.get("total_cost_inr", {})
    return round(100 * (c["arithmetic_once"] - c["agent"]) / c["arithmetic_once"]) if c.get("arithmetic_once") else None


stats = []
if _lower(_prac) is not None and _lower(_hold) is not None:
    stats = [(f"{_lower(_prac)}%", f"lower simulated cost than fixed rules, {_prac['episodes']} practice episodes"),
             (f"{_lower(_hold)}%", f"lower on {_hold['episodes']} held-back episodes it was never tuned on"),
             (str(sum(1 for l in playbook.get("lessons", []) if l.get("status") == "approved")), "lessons, each approved by a person before use")]
ui.banner("A simulated perishables distributor", "Planning desk",
          "When a supplier is late, rejects a batch or cancels, the agent works out the options, picks one, and drafts the messages. "
          "It acts alone only inside limits that a named Planning Manager signs.", stats, badge="Synthetic data, real model runs",
          fine="Costs are a simulated score from our stated assumptions, not real money. Every decision shown is from a logged run of the agent.")
ui.stages([("Anticipate", "Spot trouble a week ahead from the calendar, supplier history and forecast."),
           ("Decide", "Weigh costed options against what the numbers miss and pick one."),
           ("Coordinate", "Draft the supplier and outlet messages. Ask a person if the mandate says so."),
           ("Learn", "Propose a lesson after each episode. A person approves it before use.")])
tab_a, tab_d, tab_r, tab_l, tab_m = st.tabs(["Anticipate", "Decide and coordinate", "Results", "Learn", "The mandate"])

# ---------------- Anticipate
with tab_a:
    html('<div class="pd-label">Before anything goes wrong</div>'
         '<div style="margin-bottom:12px">The desk looks a week ahead using the event calendar, each supplier\'s '
         'track record and the forecast.</div>')
    today = st.slider("Pretend today is day", 1, 50, 8, help="Move the slider to see what the desk would warn about on another day.")
    w = warnings(world, ref, today)
    coming = sorted([x for x in w if x["kind"] != "unreliable_estimates"], key=lambda x: (x["event_day"], x["kind"]))
    habits = [x for x in w if x["kind"] == "unreliable_estimates"]
    html(ui.grid([ui.kpi("demand spikes ahead", str(len({(x["event_day"], x["product"]) for x in coming if x["kind"] == "demand_spike"})), "ask"),
                  ui.kpi("supply risks ahead", str(len({(x["event_day"], x["product"]) for x in coming if x["kind"] == "supply_risk"})), "flag"),
                  ui.kpi("suppliers who run late", str(len(habits)))], 3))
    ui.section("Coming up this week")
    if not coming:
        st.info("Nothing on the calendar for the next seven days.")
    groups = {}
    for x in coming:                                   # one card per event and product, warehouses merged
        groups.setdefault((x["event_day"], x["kind"], x["product"]), []).append(x)
    for (_, k, product), xs in groups.items():
        kind, label = KIND[k]
        x0, units = xs[0], sum(x["extra_units"] for x in xs)
        split = ", ".join(f'{x["warehouse"]} {x["extra_units"]}' for x in xs)
        if k == "demand_spike":
            action = f"Raise {product} orders by {units} units ({split}), from {world['products'][product]['preferred_supplier']}."
        elif x0.get("backup_supplier"):
            action = f"Book {units} units of {product} ({split}) from {x0['backup_supplier']} as a standby."
        else:
            action = f"Bring {units} units of the next {x0['supplier']} {product} order forward ({split}), and line up a second supplier."
        late = sum(x.get("cost_if_we_react_late_inr") or 0 for x in xs)
        late = f'<div class="pd-from">Reacting on the day instead would add a rush premium of about {late:,} (simulated).</div>' if late else ""
        html(card(f'<div class="pd-warn"><div>{ui.pill(label, kind)} '
                  f'<div class="pd-choice">{ui.esc(action)}</div>'
                  f'<div style="color:var(--muted)">{ui.esc(x0["why"])}</div>{late}</div>'
                  f'<div>{ui.pill("Act by day " + str(x0["order_by_day"]), "accent")}</div></div>'))
    if habits:
        ui.section("Standing supplier habits")
        html(ui.grid([card(f'{ui.pill("Supplier habit", "mute")}<div class="pd-choice">{ui.esc(x["suggested_action"])}</div>'
                           f'<div style="color:var(--muted)">{ui.esc(x["why"])}</div>') for x in habits], 2))

# ---------------- Decide and coordinate
with tab_d:
    sets = {"Practice episodes E1 to E8": ("", None), "Held-back episodes F1 to F3 (never tuned on)": ("_holdout_playbook", HOLDOUT)}
    c1, c2 = st.columns([2, 1])
    pick = c1.radio("Episodes", list(sets), horizontal=True)
    tag, specs = sets[pick]
    runs = {r["episode_id"]: r for r in jl(D / "planner" / f"episode_runs{tag}.jsonl")}
    _, eps = build(specs)
    eps = {e["episode_id"]: e for e in eps}
    rows = {r["episode_id"]: r for r in js(D / "planner" / f"episode_results{tag}.json").get("rows", [])}
    if not runs:
        st.warning("No logged run for this set yet.")
        st.stop()
    eid = c2.selectbox("Episode", list(runs), index=len(runs) - 1)
    ep, run = eps[eid], runs[eid]
    html('<div class="pd-chips">' + "".join(f"<span>{ui.esc(t)}</span>" for t in [
        f"Day {ep['day']}", ep["warehouse"], ep["product_id"], f"Supplier {ep['supplier_id']}", f"Order {ep['order_qty']} units"]) + "</div>")
    if eid in rows:
        r = rows[eid]
        diff = round(100 * (r["arithmetic_once"] - r["agent"]) / r["arithmetic_once"]) if r["arithmetic_once"] else 0
        verdict = (f"{diff}% lower", "act") if diff > 0 else (f"{-diff}% higher", "flag") if diff < 0 else ("the same", "")
        html(ui.grid([ui.hero("Agent · simulated cost", f"{r['agent']:,}", "accent"),
                      ui.hero("Fixed rules, decided once", f"{r['arithmetic_once']:,}"),
                      ui.hero("Agent vs fixed rules", verdict[0], verdict[1])], 3))
    for msg, step in zip(ep["steps"], run["steps"]):
        html(f'<div class="pd-day">Day {msg["day"]}</div>')
        left, right = st.columns([1, 1.5])
        with left:
            html(card(f'<div class="pd-label">The supplier writes</div><div class="pd-quote">"{ui.esc(msg["message"]["text"])}"</div>'
                      f'<div class="pd-from">from {ui.esc(msg["message"]["from"])}</div>'))
        with right:
            kind, label = STATUS[step["status"]]
            choice = OPTION.get(step.get("option_id"), step.get("option_id") or "No action")
            why = f'<div class="pd-from">Why it asked: {ui.esc("; ".join(step["mandate_breaches"]))}</div>' if step.get("mandate_breaches") else ""
            html(card(f'<div class="pd-label">The agent decides</div>{ui.pill(label, kind)}<div class="pd-choice">{ui.esc(choice)}</div>'
                      f'<div class="pd-reason">{ui.esc(step["reason"])}</div>{why}'))
            with st.expander("Messages it drafted"):
                st.markdown(f"**To the supplier:** {step.get('supplier_message') or '-'}")
                st.markdown(f"**To outlets:** {step.get('outlet_message') or '-'}")
    if eid in rows:
        ui.section("What it cost once the real arrival played out (simulated: extra spend + shortage + waste)")
        html(cost_bars(rows[eid]))

# ---------------- Results
with tab_r:
    res = {t: js(D / "planner" / f"episode_results{t}.json").get("total_cost_inr", {}) for t in ("", "_holdout")}
    if res[""] and res["_holdout"]:
        pct = lambda t: round(100 * (res[t]["arithmetic_once"] - res[t]["agent"]) / res[t]["arithmetic_once"])
        html(ui.grid([ui.hero("lower than fixed rules · practice", f"{pct('')}%", "act", "8 episodes"),
                      ui.hero("lower than fixed rules · held-back", f"{pct('_holdout')}%", "act", "3 episodes, never tuned on"),
                      ui.hero("model cost, all 8 practice episodes", "about $0.02", "", "measured from real token counts")], 3))
        c1, c2 = st.columns(2)
        with c1:
            ui.section("Practice episodes E1 to E8")
            html(cost_bars(res[""]))
        with c2:
            ui.section("Held-back episodes F1 to F3")
            html(cost_bars(res["_holdout"]))
        st.caption("Simulated cost score, lower is better. Base assumptions: shortage penalty by outlet tier, 18% rush premium, "
                   "Rs 4 per unit transfer. One run each; the model can choose differently from run to run.")
    sens = js(D / "planner" / "sensitivity.json")
    if sens:
        ui.section("Stress test: what if our cost assumptions are wrong? (practice episodes)")
        live = sens.get("live", {}).get("practice E1-E8", {})
        trows = []
        for name, r in sens["sets"]["practice E1-E8"].items():
            r = {**r, **live.get(name, {})}
            d = round(100 * (r["agent"] - r["arithmetic_once"]) / r["arithmetic_once"])
            res_pill = ui.pill(f"agent {-d}% lower", "act") if d < 0 else ui.pill(f"agent {d}% higher", "flag")
            trows.append([name + (" (agent re-decided live)" if name in live else ""), f"{r['agent']:,}", f"{r['arithmetic_once']:,}", ("html", res_pill)])
        html(ui.table(["Setting", "Agent", "Fixed rules", "Result"], trows, right=(1, 2)))
        html('<div class="note warn" style="margin-top:12px">The agent leans towards protecting outlets. It wins when running short '
             'is costly and loses when shortages are cheap or rushing is expensive.</div>')

# ---------------- Learn
with tab_l:
    flow = ["Episode ends", "Agent reviews it", "Proposes a lesson", "Planning Manager approves", "Next run follows it"]
    html('<div class="pd-flow">' + '<span class="a">→</span>'.join(
        f'<span class="s{" hi" if i == 3 else ""}">{ui.esc(s)}</span>' for i, s in enumerate(flow)) + "</div>")
    ui.section("The playbook")
    for l in playbook.get("lessons", []):
        kind = "act" if l.get("status") == "approved" else "mute"
        who = f" · {l.get('status', '')} by {l['decided_by']}" if l.get("decided_by") else ""
        html(card(f'{ui.pill(l["id"] + " · " + l.get("status", ""), kind)}<div class="pd-choice">{ui.esc(l["text"])}</div>'
                  f'<div class="pd-from">Proposed by {ui.esc(l.get("proposed_by", ""))} after {ui.esc(l.get("from_episode", ""))}{ui.esc(who)}</div>'))
    html('<div class="note warn">On the three held-back episodes, the approved lessons changed some choices but not the '
         'simulated cost. A lesson stays only if results move: approving is not the same as checking.</div>')

# ---------------- Mandate
with tab_m:
    html(card(f'<div class="pd-label">Signed and owned by</div><div class="pd-choice">{ui.esc(mandate.get("owner", ""))}</div>'
              f'<div class="pd-from">{ui.esc(mandate.get("note", ""))}</div>'))
    prot = "; ".join(f'{p["outlet_id"]} {"/".join(p["products"])}: {p["rule"]}' for p in mandate.get("protect", []))
    act = [f"Spend up to Rs {mandate.get('max_spend_inr_per_decision', 0):,} per decision",
           f"Protected outlets covered ({prot})", f"Waste under {round(mandate.get('max_waste_share', 0) * 100)}% of the order",
           "Approved suppliers only" if mandate.get("approved_suppliers_only") else "Any supplier",
           "Serve outlets in tier order: " + ", ".join(mandate.get("tier_order", []))]
    lst = lambda xs: '<ul class="pd-list">' + "".join(f"<li>{ui.esc(x)}</li>" for x in xs) + "</ul>"
    html(ui.grid([card(f'{ui.pill("ACT", "act")}<div class="pd-choice">Decides alone when all hold</div>{lst(act)}'),
                  card(f'{ui.pill("ASK", "ask")}<div class="pd-choice">The named person approves first when</div>{lst(mandate.get("escalate_when", []))}'),
                  card(f'{ui.pill("FLAG", "flag")}<div class="pd-choice">Does nothing, a person investigates</div>'
                       f'{lst(["A sender that is not on file", "A request to change bank details"])}')], 3))
    html(f'<div class="note bad">Never autonomous: {ui.esc(", ".join(mandate.get("never_autonomous", [])))}.</div>')
