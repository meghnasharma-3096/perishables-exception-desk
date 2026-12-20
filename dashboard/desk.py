"""Exception Desk: five screens that match the report. Replayed from real logged runs. Synthetic data only."""
import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from planner.world import load
from planner.anticipate import warnings
from planner.episodes import build, HOLDOUT, _structured
from planner.episode import situation_at
from planner.options import build_options

D = ROOT / "data"
OPTION = {"wait": "Wait", "transfer": "Move stock", "rush_one_day": "Rush 1 day", "rush_bridge": "Rush to bridge",
          "transfer_plus_rush": "Move stock and rush", "cancel_and_rush": "Cancel, buy elsewhere"}
TITLE = {"E1": "Inspection delay", "E2": "Tanker breakdown", "E3": "Toll strike", "E4": "Rejected batch", "E5": "Wedding demand",
         "E6": "Truck on its way", "E7": "Flooded roads", "E8": "Chilling unit fails", "F1": "Replacement truck",
         "F2": "Auction stock", "F3": "Packing line down"}
ICON = {"MILK": "🥛", "PANEER": "🧀", "TOMATO": "🍅", "SPINACH": "🥬", "CURD": "🍶"}
RULES = {"agent": "Our agent", "arithmetic_once": "Fixed rules, decided once", "always_wait": "Always wait", "always_rush": "Always rush"}

CSS = """<style>
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"] {display:none !important;}
[data-testid="stApp"], .stApp {background:linear-gradient(#1e1b4b,#1e1b4b) top/100% 68px no-repeat, #f6f7fb !important;}
[data-testid="stHeader"] {display:none !important;}
[data-testid="stMainBlockContainer"], .block-container {max-width:none !important; padding:0 0 3rem !important;}
[data-testid="stVerticalBlock"] {gap:16px;}
[data-testid="stMarkdownContainer"] {margin:0;}
.dx, .dx * {color:#1e293b;}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stTabs"] {margin-top:calc(-3rem - 12px);}
[role="tablist"] {background:#1e1b4b !important; padding:14px 24px !important; gap:6px !important; border:none !important; align-items:center;}
.bdg {position:fixed; top:20px; right:24px; z-index:999; color:#a5b4fc !important; font-size:.82rem;}
[role="tablist"]::before {content:"Exception Desk"; color:#fff; font-weight:700; font-size:1.05rem; margin-right:28px;}
[role="tab"] {background:transparent !important; border-radius:99px !important; padding:8px 16px !important; height:auto !important;}
[role="tab"] p {color:#c7d2fe !important; font-weight:600 !important; font-size:.95rem !important;}
[role="tab"][aria-selected="true"] {background:#4f46e5 !important;}
[role="tab"][aria-selected="true"] p {color:#fff !important;}
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] {display:none !important;}
[data-testid="stAppViewContainer"], [data-testid="stMain"] {padding-top:0 !important;}
[data-testid="stAppViewContainer"] > section, .stApp > div {padding-top:0 !important;}
[role="tabpanel"] {padding:16px 24px 0 !important;}
.dx h1 {font-size:1.4rem; font-weight:700; margin:0; padding:0; line-height:1.3;}
.dx .sub {color:#64748b !important; font-size:.85rem;}
.st-key-card_detail [role="tablist"] {background:transparent !important; padding:0 !important; gap:4px !important; border-bottom:1px solid #e2e8f0 !important;}
.st-key-card_detail [role="tablist"]::before, .st-key-card_detail [role="tablist"]::after {content:none;}
.st-key-card_detail [role="tab"] {border-radius:0 !important; padding:8px 10px !important;}
.st-key-card_detail [role="tab"] p {color:#64748b !important; font-size:.88rem !important;}
.st-key-card_detail [role="tab"][aria-selected="true"] {background:transparent !important; box-shadow:inset 0 -3px 0 #6366f1;}
.st-key-card_detail [role="tab"][aria-selected="true"] p {color:#4338ca !important;}
.st-key-card_detail [role="tabpanel"] {padding:10px 0 0 !important;}
/*K*/.kp {display:grid; grid-template-columns:repeat(4,1fr); gap:16px; margin:0;}
.kp.three {grid-template-columns:repeat(3,1fr);} .kp.two {grid-template-columns:repeat(2,1fr);} .kp.auto {grid-template-columns:repeat(auto-fit,minmax(220px,1fr));}
.k {background:#fff; border-radius:12px; padding:14px 20px; box-shadow:0 0 0 1px #e2e8f0; border-top:4px solid var(--c);}
.k small {display:block; color:#64748b !important; font-size:.85rem;} .k b {display:block; font-size:1.8rem; font-weight:700; line-height:1.3;} .k i {display:block; font-style:normal; color:#64748b !important; font-size:.85rem;}
.g {--c:#16a34a;} .g b {color:#15803d !important;} .a {--c:#f59e0b;} .a b {color:#b45309 !important;} .p {--c:#6366f1;}
.hint {display:inline-block; background:#eef2ff; color:#4338ca !important; padding:4px 12px; border-radius:99px; font-size:.85rem; font-weight:600;}
.dh h2 {font-size:1.15rem; margin:0; padding:0;} .dh p {color:#64748b !important; margin:2px 0 0;}
.steps {display:flex; gap:8px; align-items:center; margin:0;}
.stp {flex:1; text-align:center; background:#f8fafc; border-radius:10px; padding:8px 4px; font-size:.85rem; color:#475569 !important; box-shadow:inset 0 0 0 1px #e2e8f0;}
.stp span {display:block; font-size:1.5rem; line-height:1.4;} .stp.on {background:#e0e7ff; font-weight:700; color:#312e81 !important;} .ar {color:#94a3b8 !important;}
.opt {display:grid; grid-template-columns:170px 1fr 70px; gap:12px; align-items:center; padding:8px 12px; border-radius:8px;}
.opt .tr {height:12px; background:#f1f5f9; border-radius:6px; overflow:hidden;} .opt .tr i {display:block; height:12px; border-radius:6px; background:#cbd5e1;}
.opt.pick {background:#f0fdf4;} .opt.pick .tr i {background:#16a34a;} .opt.pick * {color:#166534 !important; font-weight:700;} .opt .v {text-align:right; font-variant-numeric:tabular-nums; font-weight:600;}
.ev {display:grid; grid-template-columns:56px 1fr; gap:12px; padding:12px 0; border-bottom:1px solid #eef2f7;}
.ev small {color:#6366f1 !important; font-weight:700; text-transform:uppercase; font-size:.85rem; letter-spacing:.04em; padding-top:2px;}
.ev .q {font-size:1rem;} .tag {display:inline-block; font-size:.85rem; font-weight:600; padding:2px 9px; border-radius:99px; background:#dcfce7; color:#166534 !important; margin-right:8px;}
.tag.w {background:#fef3c7; color:#92400e !important;}
.chk div {padding:6px 0; border-bottom:1px solid #eef2f7;} .ok {color:#16a34a !important; font-weight:700; margin-right:8px;} .no {color:#dc2626 !important; font-weight:700; margin-right:8px;}
.row {display:grid; grid-template-columns:260px 1fr 120px; gap:16px; align-items:center; padding:8px 0;}
.lane {position:relative; height:12px; background:#f1f5f9; border-radius:3px;} .lane:before {content:''; position:absolute; left:50%; top:-2px; bottom:-2px; width:1px; background:#64748b;}
.lane i {position:absolute; top:2px; height:8px; border-radius:2px;} .row .pc {text-align:right; font-weight:600;}
.lst {display:grid; gap:16px;}
.les {display:grid; grid-template-columns:52px 1fr; gap:16px; background:#fff; border-radius:12px; box-shadow:0 0 0 1px #e2e8f0; padding:16px 20px; line-height:1.55;}
.lid {width:44px; height:44px; border-radius:12px; background:#e0e7ff; color:#3730a3 !important; font-weight:700; display:flex; align-items:center; justify-content:center;}
.les p {margin:0 0 12px;}
.chips {display:flex; flex-wrap:wrap; gap:8px;} .chip {background:#f1f5f9; color:#475569 !important; font-size:.85rem; padding:3px 10px; border-radius:99px;}
.chip.okc {background:#dcfce7; color:#166534 !important; font-weight:600;} .chip.wc {background:#fef3c7; color:#92400e !important;}
.card.pad {padding:16px 20px; margin-bottom:0;} .card .k2 {font-weight:700; font-size:1.1rem; margin-bottom:12px;}
.tl {position:relative; display:grid; grid-template-columns:1fr !important; gap:16px; padding-left:4px;}
.tl:before {content:''; position:absolute; left:17px; top:18px; bottom:18px; width:2px; background:#c7d2fe;}
.tl > div {position:relative; display:flex; gap:14px; align-items:center;}
.tl b {width:28px; height:28px; border-radius:50%; background:#4f46e5; color:#fff !important; display:flex; align-items:center; justify-content:center; font-size:.85rem; flex:none; z-index:1;}
.qt {border-left:3px solid #6366f1; padding:2px 0 2px 14px; margin-bottom:12px;} .qt small {color:#6366f1 !important; font-weight:700; font-size:.85rem;} .qt p {margin:4px 0 0; line-height:1.55;}
.mg {display:grid; grid-template-columns:repeat(3,1fr); gap:16px;}
.mc {background:#fff; border-radius:12px; box-shadow:0 0 0 1px #e2e8f0; padding:16px 20px; border-top:4px solid var(--c); min-height:280px;}
.mc .k2 {font-weight:700; font-size:1.2rem; margin-bottom:8px;} .mc ul {margin:0; padding-left:20px;} .mc li {padding:8px 0;}
.mc.a1 {--c:#16a34a;} .mc.a2 {--c:#f59e0b;} .mc.a3 {--c:#dc2626;}
.card {background:#fff; border-radius:12px; box-shadow:0 0 0 1px #e2e8f0; padding:8px 20px;}
div[class*="st-key-card"] {background:#fff; border-radius:12px; box-shadow:0 0 0 1px #e2e8f0; padding:16px 20px;}
.st-key-card_slide {border-top:4px solid #6366f1; padding-top:12px; min-height:113px;}
.st-key-card_slide p {font-size:.85rem; color:#64748b;}
.st-key-p1 {gap:12px !important;} .st-key-p1 [data-testid="stElementContainer"], .st-key-p1 [data-testid="stPageLink"] {width:100% !important;} .st-key-p1 a[data-testid="stPageLink-NavLink"] {display:flex !important;} .st-key-p1 [data-testid="stPageLink"], .st-key-p1 a[data-testid="stPageLink-NavLink"] {width:100%;}
.st-key-p1 .hint {margin-top:8px;}
.st-key-p1 a[data-testid="stPageLink-NavLink"] {background:#fff; box-shadow:0 0 0 1px #e2e8f0; border-radius:10px; padding:14px 16px; font-weight:600;}
.st-key-p1 a[data-testid="stPageLink-NavLink"]:hover {box-shadow:0 0 0 2px #6366f1; background:#f5f6ff;}
.st-key-p1 a[data-testid="stPageLink-NavLink"] p {font-size:1rem; font-weight:600;}
[class*="st-key-card"] a[data-testid="stPageLink-NavLink"] {font-size:1rem; padding:8px 10px; border-radius:8px;} [class*="st-key-card"] a[data-testid="stPageLink-NavLink"]:hover {background:#eef2ff;}
[data-testid="stExpander"] details {background:#fff; border:none !important; border-radius:12px; box-shadow:0 0 0 1px #e2e8f0;}
.st-key-cases {gap:8px !important;}
.st-key-cases button {width:100%; background:#fff !important; border:none !important; box-shadow:0 0 0 1px #e2e8f0 !important; border-radius:10px !important; padding:9px 14px !important; min-height:0 !important;}
.st-key-cases button > div {justify-content:flex-start !important; width:100%;}
.st-key-cases button [data-testid="stMarkdownContainer"], .st-key-cases button p {text-align:left !important; width:100%;}
.st-key-cases button p {font-weight:500; color:#1e293b !important;}
.st-key-cases button:hover {box-shadow:0 0 0 2px #6366f1 !important; background:#f5f6ff !important;}
.st-key-cases button[data-testid="stBaseButton-primary"] {background:#e0e7ff !important; box-shadow:0 0 0 2px #6366f1 !important;}
.st-key-cases button[data-testid="stBaseButton-primary"] p {font-weight:700; color:#312e81 !important;}
.paper {background:#fff; border-radius:12px; box-shadow:0 0 0 1px #e2e8f0; padding:6px 20px 16px;}
.cl {display:grid; grid-template-columns:130px 1fr; gap:10px; padding:12px 0; border-bottom:1px solid #eef2f7;} .cl .k2 {font-weight:700;}
.cl.a1 .k2 {color:#15803d !important;} .cl.a2 .k2 {color:#b45309 !important;} .cl.a3 .k2 {color:#dc2626 !important;}
.sign {margin-top:16px; color:#64748b !important; font-size:.85rem;}
.foot {margin:18px 24px 0; color:#64748b !important; font-size:.8rem;}
</style>"""


def jl(p):
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.is_file() else []


def js(p):
    return json.loads(p.read_text()) if p.is_file() else {}


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def html(s):
    st.markdown(s, unsafe_allow_html=True)


def kpis(items, cls=""):
    return (f'<div class="dx"><div class="kp {cls}">' + "".join(
        f'<div class="k {c}"><small>{esc(a)}</small><b>{esc(b)}</b><i>{esc(d)}</i></div>' for a, b, d, c in items) + "</div></div>")


def load_runs(tag, specs):
    runs = {r["episode_id"]: r for r in jl(D / "planner" / f"episode_runs{tag}.jsonl")}
    _, eps = build(specs)
    rows = {r["episode_id"]: r for r in js(D / "planner" / f"episode_results{tag}.json").get("rows", [])}
    return runs, {e["episode_id"]: e for e in eps}, rows


def change(r):
    return round(100 * (r["arithmetic_once"] - r["agent"]) / r["arithmetic_once"]) if r.get("arithmetic_once") else 0


def say(r):
    c = change(r)
    return "Same" if c == 0 else f"{abs(c)}% cheaper" if c > 0 else f"{abs(c)}% dearer"


@st.cache_data(show_spinner=False)
def day0_options(eid, step_facts, step_day0_eta):
    try:
        ep = EPS[eid]
        sit = situation_at(WORLD, ep, [], ep["truth"], 0)
        s = _structured(ep, sit, step_day0_eta or 0)
        if step_facts.get("demand_factor"):
            s["demand_factor"] = step_facts["demand_factor"]
        out = {}
        for o in build_options(WORLD, REF, s)["options"]:
            out[o["id"]] = o["scenarios"]["likely"]["total_cost_inr"]
        return out
    except Exception:
        return {}


WORLD, REF = load(), js(D / "reference.json")
MANDATE = js(D / "mandate.json")
R1, E1_, W1 = load_runs("", None)
R2, E2_, W2 = load_runs("_holdout_playbook", HOLDOUT)
RUNS, EPS, ROWS = {**R1, **R2}, {**E1_, **E2_}, {**W1, **W2}
IDS = [i for i in sorted(ROWS, key=lambda i: (i[0] == "F", i)) if i in RUNS and i in EPS]
tot = {t: js(D / "planner" / f"episode_results{t}.json").get("total_cost_inr", {}) for t in ("", "_holdout")}
usd = js(D / "planner" / "episode_results.json").get("model_cost_usd", 0)

html(CSS)
html('<div class="dx"><div class="bdg">Invented data · costs are simulated points</div></div>')
t_ant, t_dec, t_res, t_learn, t_man, t_p1 = st.tabs(["Anticipate", "Decide and coordinate", "Results", "Learn", "The mandate", "Phase 1 pages"])

# ======================================================= Anticipate
with t_ant:
    html('<div class="dx"><h1>What could go wrong this week</h1></div>')
    cs, ck = st.columns([1, 2.6], gap="medium")
    with cs:
        with st.container(key="card_slide"):
            today = st.slider("Pretend today is day", 1, 50, 8)
    w = warnings(WORLD, REF, today)
    coming = sorted([x for x in w if x["kind"] != "unreliable_estimates"], key=lambda x: (x["event_day"], x["kind"]))
    habits = [x for x in w if x["kind"] == "unreliable_estimates"]
    spikes = len({(x["event_day"], x["product"]) for x in coming if x["kind"] == "demand_spike"})
    risks = len({(x["event_day"], x["product"]) for x in coming if x["kind"] == "supply_risk"})
    with ck:
        html(kpis([("Demand spikes", str(spikes), "coming up", "a" if spikes else "g"), ("Supply risks", str(risks), "coming up" if risks else "none coming", "a" if risks else "g"),
                   ("Late suppliers", str(len(habits)), "agent adds a buffer", "p")], "three"))
    if coming:
        grp = {}
        for x in coming:
            g = grp.setdefault((x["kind"], x.get("event", ""), x["event_day"], x["product"]), {"wh": [], "u": 0, "c": 0, "by": x["order_by_day"]})
            g["wh"].append(x["warehouse"]); g["u"] += x.get("extra_units") or 0; g["c"] += x.get("cost_if_we_react_late_inr") or 0; g["by"] = min(g["by"], x["order_by_day"])
        df = pd.DataFrame([{"Warning": ("📈 Demand spike" if k[0] == "demand_spike" else "⚠️ Supply risk"), "Event": k[1], "Event day": k[2], "Product": k[3].title(),
                            "Warehouses": ", ".join(sorted(g["wh"])), "Extra units": g["u"] or None, "Order by day": g["by"], "Cost if we react late": g["c"] or None} for k, g in grp.items()])
        st.dataframe(df, hide_index=True, use_container_width=True, height=35 * (len(df) + 1) + 3,
                     column_config={"Cost if we react late": st.column_config.NumberColumn(format="localized")})
    else:
        st.info("Nothing on the calendar for the next seven days.")
    if habits:
        import re as _re
        def _plus(t):
            m = _re.search(r"about (\d+) more", t)
            n = int(m.group(1)) if m else 0
            return f"+{n} day{'s' if n != 1 else ''}" if m else "buffer added"
        html('<div class="dx"><span class="hint">Suppliers who run late</span></div>')
        html(kpis([(f"Supplier {x['supplier']}", _plus(x["suggested_action"]), "buffer the agent adds", "p") for x in habits], "auto"))

# ======================================================= Decide and coordinate
with t_dec:
    html('<div class="dx"><h1>Supplier problems, and what the agent did</h1></div>')
    pp = {t: round(100 * (v["arithmetic_once"] - v["agent"]) / v["arithmetic_once"]) for t, v in tot.items() if v}
    lost = [i for i in IDS if change(ROWS[i]) < 0]
    html(kpis([("Practice cases", f"{pp.get('', 0)}% cheaper", "than fixed rules · 8 cases", "g"),
               ("Kept aside cases", f"{pp.get('_holdout', 0)}% cheaper", "never tuned on · 3 cases", "g"),
               ("Agent did worse", f"{len(lost)} of {len(IDS)}", ", ".join(TITLE[i] for i in lost), "a"),
               ("Model cost", f"${usd:.3f}" if isinstance(usd, (int, float)) else "about $0.02", "all practice cases", "p")]))
    left, right = st.columns([1, 1.5], gap="medium")
    cur = st.session_state.get("case") if st.session_state.get("case") in IDS else ("E8" if "E8" in IDS else IDS[0])
    with left:
        html('<div class="dx"><span class="hint">👆 Click a case to open it</span></div>')
        with st.container(key="cases"):
            for i in IDS:
                c = change(ROWS[i])
                dot = "🟢" if c > 0 else "🔴" if c < 0 else "⚪"
                first = "" if RUNS[i]["steps"][0]["status"] == "act" else " · ✋ checked first"
                label = f"{ICON.get(EPS[i]['product_id'], '')} {TITLE[i]}{' · kept aside' if i in R2 else ''} · {dot} {say(ROWS[i])}{first}"
                if st.button(label, key=f"c_{i}", type="primary" if i == cur else "secondary", use_container_width=True):
                    st.session_state["case"] = i
                    st.rerun()
    eid = cur
    ep, run, row = EPS[eid], RUNS[eid], ROWS[eid]
    with right:
        with st.container(key="card_detail"):
            html(f'<div class="dx"><div class="dh"><h2>{ICON.get(ep["product_id"], "")} {esc(TITLE[eid])}</h2>'
                 f'<p>{esc(ep["product_id"].title())} · Supplier {esc(ep["supplier_id"])} · {ep["order_qty"]} units · {esc(ep["warehouse"])}</p></div>'
                 '<div class="steps"><div class="stp"><span>💬</span>Supplier writes</div><div class="ar">›</div><div class="stp on"><span>🧠</span>Agent decides</div>'
                 '<div class="ar">›</div><div class="stp"><span>✍️</span>Notes drafted</div><div class="ar">›</div><div class="stp"><span>📦</span>Delivered</div></div></div>')
            p1, p2, p3, p4 = st.tabs(["What happened", "Options compared", "Rules check", "Cost"])
            with p1:
                out = ""
                for m, s in zip(ep["steps"], run["steps"]):
                    tag = '<span class="tag">Handled</span>' if s["status"] == "act" else '<span class="tag w">Checked first</span>' if s["status"] == "ask" else '<span class="tag w">Stopped</span>'
                    out += (f'<div class="ev"><small>Day {m["day"]}</small><div><div class="q">“{esc(m["message"]["text"])}”</div>'
                            f'<div style="margin-top:6px">{tag}<b>{esc(OPTION.get(s.get("option_id"), "No action"))}</b></div></div></div>')
                html(f'<div class="dx">{out}</div>')
                with st.expander("Notes the agent drafted"):
                    for m, s in zip(ep["steps"], run["steps"]):
                        st.caption(f"Day {m['day']}, to the supplier")
                        st.write(s.get("supplier_message") or "Nothing to send.")
                        if s.get("outlet_message"):
                            st.caption(f"Day {m['day']}, to the outlets")
                            st.write(s["outlet_message"])
            with p2:
                s0 = run["steps"][0]
                opts = day0_options(eid, s0.get("facts") or {}, (s0.get("facts") or {}).get("arrives_in_days"))
                if opts:
                    mx = max(opts.values()) or 1
                    h = ""
                    for oid, v in sorted(opts.items(), key=lambda kv: kv[1]):
                        pick = oid == s0.get("option_id")
                        h += (f'<div class="opt{" pick" if pick else ""}"><div>{"✓ " if pick else ""}{esc(OPTION.get(oid, oid))}</div>'
                              f'<div class="tr"><i style="width:{v / mx * 100:.0f}%"></i></div><div class="v">{v:,}</div></div>')
                    html(f'<div class="dx">{h}<div class="sub" style="margin-top:8px">Day 0 cost of each option. ✓ is what the agent chose.</div></div>')
                else:
                    st.caption("Option costs are not available for this case.")
            with p3:
                h = ""
                for m, s in zip(ep["steps"], run["steps"]):
                    br = s.get("mandate_breaches") or []
                    lines = (f'<div><span class="ok">✓</span>Within the spend cap, Rs {MANDATE.get("spend_cap_inr", 50000):,}</div>'
                             '<div><span class="ok">✓</span>Protected outlet not short</div><div><span class="ok">✓</span>Approved supplier</div><div><span class="ok">✓</span>Waste within the limit</div>'
                             ) if not br else "".join(f'<div><span class="no">✗</span>{esc(b)}</div>' for b in br)
                    h += f'<div class="ev"><small>Day {m["day"]}</small><div class="chk">{lines}</div></div>'
                html(f'<div class="dx">{h}</div>')
            with p4:
                c = run.get("cost", {})
                sh = c.get("units_short", {})
                arr = ep.get("truth", {}).get("actual_arrival_day")
                html(kpis([("Agent", f"{row['agent']:,}", "simulated cost", "g" if change(row) >= 0 else "a"), ("Fixed rules", f"{row['arithmetic_once']:,}", "decided once", "p")], "two")
                     + f'<div class="dx"><div class="sub" style="margin-top:12px">{say(row)} than fixed rules. '
                       f'{"Delivery arrived day " + str(arr) if arr is not None else "Part of the order was rejected"}. '
                       f'Units short {sh.get("A", 0)} / {sh.get("B", 0)} / {sh.get("C", 0)}. Expired {c.get("units_expired", 0)}.</div></div>')

# ======================================================= Results
with t_res:
    html('<div class="dx"><h1>Does the agent beat fixed rules?</h1></div>')
    html(kpis([("Practice, 8 cases", f"{pp.get('', 0)}% cheaper", f"{tot[''].get('agent', 0):,} vs {tot[''].get('arithmetic_once', 0):,}", "g"),
               ("Kept aside, 3 cases", f"{pp.get('_holdout', 0)}% cheaper", f"{tot['_holdout'].get('agent', 0):,} vs {tot['_holdout'].get('arithmetic_once', 0):,}", "g"),
               ("Agent did worse", f"{len(lost)} of {len(IDS)}", "shown in red below", "a")], "three"))
    order = sorted(IDS, key=lambda i: -change(ROWS[i]))
    mx = max(abs(change(ROWS[i])) for i in order) or 1
    h = ""
    for i in order:
        c = change(ROWS[i])
        bar = (f'<i style="right:50%;width:{abs(c) / mx * 50:.1f}%;background:#16a34a"></i>' if c > 0 else f'<i style="left:50%;width:{abs(c) / mx * 50:.1f}%;background:#dc2626"></i>')
        col = "#15803d" if c > 0 else "#dc2626" if c < 0 else "#64748b"
        h += f'<div class="row"><div>{ICON.get(EPS[i]["product_id"], "")} {esc(TITLE[i])}{" · kept aside" if i in R2 else ""}</div><div class="lane">{bar}</div><div class="pc" style="color:{col} !important">{say(ROWS[i])}</div></div>'
    html(f'<div class="dx"><div class="card">{h}</div><div class="sub" style="margin-top:8px">Left of the line: agent cheaper. Right: dearer.</div></div>')
    sens = js(D / "planner" / "sensitivity.json").get("sets", {})
    if sens:
        with st.expander("What if our cost assumptions are wrong?"):
            names = list(sens)
            rows_ = []
            for k in sens[names[0]]:
                r = {"Assumption": k}
                for n, lab in zip(names, ("Practice", "Kept aside")):
                    v = sens[n][k]
                    r[f"{lab}: agent"], r[f"{lab}: fixed rules"] = v["agent"], v["arithmetic_once"]
                    r[f"{lab}: change"] = f"{abs(v['agent_vs_arithmetic_pct'])}% " + ("cheaper" if v["agent_vs_arithmetic_pct"] < 0 else "dearer")
                rows_.append(r)
            st.dataframe(pd.DataFrame(rows_), hide_index=True, use_container_width=True)
            st.caption("The agent is cheaper when shortages cost as assumed or more, or when rushing is cheaper. It is dearer when shortages are cheap or rushing is dear.")

# ======================================================= Learn
with t_learn:
    import re as _re2
    from datetime import datetime
    html('<div class="dx"><h1>What the agent learned, and who approved it</h1></div>')
    pb = js(D / "playbook.json")
    les = pb.get("lessons", [])
    by_agent = sum(1 for l in les if "agent" in l.get("proposed_by", "").lower())
    k = tot.get("_holdout", {}).get("agent")
    html(kpis([("Lessons in the playbook", str(len([l for l in les if l["status"] == "approved"])), "all approved by a person", "g"),
               ("Proposed by the agent", str(by_agent), "after reviewing a case", "p"),
               ("Written by the manager", str(len(les) - by_agent), "added by hand", "p"),
               ("Kept aside cost with lessons", f"{k:,}" if k else "n/a", "same total as without them", "a")]))

    def day(t):
        try:
            d = datetime.fromisoformat(t)
            return f"{d.day} {d:%b %Y}"
        except Exception:
            return ""

    quotes = []
    for i in IDS:
        if i in R2:
            for m, st_ in zip(EPS[i]["steps"], RUNS[i]["steps"]):
                for sent in _re2.split(r"(?<=[.!?])\s+", st_.get("reason", "")):
                    if "playbook" in sent.lower():
                        quotes.append((i, m["day"], sent.strip()))
    left, right = st.columns([1.25, 1], gap="medium")
    with left:
        h = ""
        for l in les:
            ok = l["status"] == "approved"
            who = "Written by the Planning Manager" if "agent" not in l.get("proposed_by", "").lower() else "Proposed by the agent"
            h += (f'<div class="les"><div class="lid">{esc(l["id"])}</div><div><p>{esc(l["text"])}</p>'
                  f'<div class="chips"><span class="chip">From {esc(TITLE.get(l["from_episode"], l["from_episode"]))}</span><span class="chip">{who}</span>'
                  f'<span class="chip {"okc" if ok else "wc"}">{"Approved" if ok else l["status"].title()} · {esc(l.get("decided_by") or "waiting")}'
                  f'{" · " + day(l.get("decided_on", "")) if ok else ""}</span></div></div></div>')
        html(f'<div class="dx"><div class="lst">{h}</div></div>')
    with right:
        html('<div class="dx"><div class="card pad"><div class="k2">How a lesson reaches the agent</div><div class="tl">'
             '<div><b>1</b><div>A case ends</div></div>'
             '<div><b>2</b><div>The agent reviews it and proposes one lesson</div></div>'
             '<div><b>3</b><div>The Planning Manager approves or rejects it</div></div>'
             '<div><b>4</b><div>Only approved lessons reach the agent</div></div></div></div></div>')
        if quotes:
            q = "".join(f'<div class="qt"><small>{esc(TITLE[i])} · day {d}</small><p>“{esc(t)}”</p></div>' for i, d, t in quotes[:2])
            html(f'<div class="dx"><div class="card pad"><div class="k2">The agent using the playbook</div>{q}'
                 '<div class="sub">From logged runs on the three kept aside cases.</div></div></div>')

# ======================================================= The mandate
with t_man:
    html('<div class="dx"><h1>The rules the agent works under</h1></div>')
    cap = MANDATE.get("spend_cap_inr", 50000)
    html(kpis([("Spend cap", f"Rs {cap:,}", "per decision", "g"), ("Waste limit", "8%", "at most", "a"),
               ("Always protected", "Hospital canteen", "milk and curd", "p"), ("Suppliers", "Approved only", "no new ones", "g")], "four"))
    html('<div class="dx"><div class="mg">'
         f'<div class="mc a1"><div class="k2">✅ Handles alone</div><ul><li>Spends up to Rs {cap:,} a decision</li><li>Keeps the hospital canteen supplied</li><li>Wastes under 8%</li><li>Approved suppliers only</li></ul></div>'
         '<div class="mc a2"><div class="k2">🟡 Checks first</div><ul><li>Spend above the cap</li><li>A protected outlet at risk</li><li>Missing or conflicting data</li><li>A suspicious message</li></ul></div>'
         '<div class="mc a3"><div class="k2">⛔ Never does</div><ul><li>Payments</li><li>Bank detail changes</li><li>New suppliers</li><li>Contract changes</li></ul></div></div>'
         '<div class="sign">Signed by the Planning Manager. Synthetic mandate, a real company sets its own.</div></div>')

# ======================================================= Phase 1 pages
with t_p1:
    html('<div class="dx"><h1>Phase 1: the first prototype and project pages</h1></div>')
    groups = st.session_state.get("_p1") or []
    if groups:
        with st.container(key="p1"):
            for name, items in groups:
                html(f'<div class="dx"><span class="hint">{esc(name)}</span></div>')
                for r in range(0, len(items), 5):
                    cols = st.columns(5, gap="small")
                    for col, pg in zip(cols, items[r:r + 5]):
                        with col:
                            st.page_link(pg, label=pg.title, icon=":material/arrow_outward:")
    else:
        st.info("Open this page from the main app to see the earlier pages.")
