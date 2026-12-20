"""The story page: one milk delay, told day by day, then the whole record. Replayed from real logged runs. Synthetic data."""
import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from planner.episodes import build, HOLDOUT

D, HERE = ROOT / "data", Path(__file__).parent
OPTION = {"wait": "Wait for the supplier", "transfer": "Move stock from the other warehouse",
          "rush_one_day": "Rush one day of stock", "rush_bridge": "Rush stock to bridge the gap",
          "transfer_plus_rush": "Move stock and rush the rest", "cancel_and_rush": "Cancel and buy elsewhere"}
STATUS = {"act": "handled it", "ask": "checked first", "flag": "stopped and raised it"}
TITLE = {"E1": "Paneer, inspection delay", "E2": "Milk, tanker breakdown", "E3": "Tomatoes, toll strike", "E4": "Spinach, rejected batch",
         "E5": "Curd, wedding demand", "E6": "Paneer, truck on its way", "E7": "Tomatoes, flooded roads", "E8": "Milk, chilling unit fails",
         "F1": "Tomatoes, replacement truck", "F2": "Spinach, auction stock", "F3": "Curd, packing line down"}

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700&display=swap');
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapseButton"] {display:none !important;}
[data-testid="stApp"], .stApp {background:#f3eee4 !important;}
[data-testid="stHeader"] {background:transparent !important;}
[data-testid="stMainBlockContainer"], .block-container {max-width:720px !important; padding:4.5rem 1.4rem 5rem !important;}
.s, .s * {font-family:'Manrope',system-ui,sans-serif; color:#1f1b16;}
div.s h1, div.s h2, [data-testid="stMarkdownContainer"] div.s h1, [data-testid="stMarkdownContainer"] div.s h2 {font-family:'Manrope',system-ui,sans-serif !important; font-weight:600 !important;}
.s .serif, .s h1, .s h2, .s h3, .s .quote, .s .big {font-family:'Manrope',system-ui,sans-serif !important; font-weight:600; letter-spacing:-.02em; padding:0 !important; text-wrap:balance;}
.s .quote, .s .quote * {background:transparent !important; font-weight:400 !important;}
.s h1 {font-size:clamp(2.2rem,6vw,3.4rem); line-height:1.08; margin:0 0 18px; color:#1f1b16;}
.s h2 {font-size:1.7rem; line-height:1.2; margin:64px 0 8px; color:#1f1b16;}
.s .kick {font-size:.75rem; letter-spacing:.14em; text-transform:uppercase; color:#b5412b; font-weight:600; margin-bottom:14px;}
.s .lead {text-wrap:pretty; font-size:1.12rem; line-height:1.55; color:#4a443b; max-width:34em;}
.s .note {font-size:.82rem; color:#7a7266; margin-top:10px;}
.s .pair {display:grid; grid-template-columns:1fr 1fr; gap:36px; margin:28px 0 8px;}
.s .big {font-family:'Manrope',system-ui,sans-serif; font-size:3.6rem; line-height:1; font-weight:600;}
.s .big.hi {color:#b5412b;}
.s .cap {font-size:.85rem; color:#6b6358; margin:6px 0 10px;}
.s .rule {height:6px; border-radius:3px; background:#1f1b16;}
.s .rule.hi {background:#b5412b;}
.s .step {display:grid; grid-template-columns:70px 1fr; gap:14px; padding:22px 0; border-top:1px solid #d9d1c2;}
.s .day {font-size:.75rem; letter-spacing:.12em; text-transform:uppercase; color:#b5412b; font-weight:600; padding-top:6px;}
.s .quote {font-size:1.25rem; line-height:1.4; font-weight:500;}
.s .do {margin-top:12px; font-size:1rem;}
.s .do b {font-weight:600;}
.s .tag {display:inline-block; font-size:.74rem; padding:2px 9px; border-radius:99px; border:1px solid #1f1b16; margin-right:8px; vertical-align:2px;}
.s .end {border-top:2px solid #1f1b16; padding-top:18px; font-size:1.05rem; line-height:1.5;}
.s .row {display:grid; grid-template-columns:190px 1fr 74px; gap:12px; align-items:center; padding:4px 0; font-size:.9rem;}
.s .lane {position:relative; height:12px;}
.s .lane:before {content:''; position:absolute; left:50%; top:-3px; bottom:-3px; width:1px; background:#1f1b16;}
.s .bar {position:absolute; top:1px; height:10px; border-radius:2px;}
.s .pct {text-align:right; font-variant-numeric:tabular-nums; font-weight:600;}
.s .axis {display:grid; grid-template-columns:190px 1fr 74px; gap:12px; font-size:.75rem; color:#7a7266; margin-top:6px;}
.s .axis div:nth-child(2) {display:flex; justify-content:space-between;}
.s .paper {background:#fbf8f1; border:1px solid #1f1b16; outline:1px solid #1f1b16; outline-offset:4px; padding:30px 32px; margin:26px 4px 8px;}
.s .paper h3 {font-family:'Manrope',system-ui,sans-serif; font-size:1.25rem; margin:0 0 14px; font-weight:600; color:#1f1b16;}
.s .clause {display:grid; grid-template-columns:130px 1fr; gap:10px; padding:9px 0; border-top:1px solid #d9d1c2; font-size:.97rem; line-height:1.45;}
.s .clause .k {font-weight:600; color:#b5412b;}
.s .sign {margin-top:26px; display:flex; align-items:flex-end; gap:12px; font-size:.82rem; color:#6b6358;}
.s .sign i {flex:0 0 200px; border-bottom:1px solid #1f1b16; height:1px;}
.s .foot {margin-top:72px; padding-top:18px; border-top:1px solid #d9d1c2; font-size:.85rem; color:#7a7266;}
[data-testid="stSelectbox"] label p, [data-testid="stExpander"] summary p {color:#1f1b16 !important; font-family:'Manrope',sans-serif;}
[data-testid="stExpander"] {border:none !important; background:transparent !important;}
[data-testid="stExpander"] summary {padding-left:0 !important;}
[data-testid="stExpander"] p {color:#4a443b !important;}
@media (max-width:640px) {
  .s .pair {grid-template-columns:1fr; gap:22px;}
  .s .row, .s .axis {grid-template-columns:1fr 74px;}
  .s .row .lane {grid-column:1 / 3; order:3;} .s .axis div:first-child {display:none;}
  .s .step {grid-template-columns:1fr; gap:4px;}
  .s .paper {padding:22px 20px;} .s .clause {grid-template-columns:1fr; gap:2px;}
}
[data-baseweb="tab-list"] {gap:28px; border-bottom:1px solid #d9d1c2 !important;}
button[data-baseweb="tab"] {padding:10px 0 !important; background:transparent !important; height:auto !important;}
button[data-baseweb="tab"] p {font-family:'Manrope',sans-serif !important; font-size:1rem !important; font-weight:600 !important; color:#7a7266 !important; transition:color .3s cubic-bezier(.22,1,.36,1);}
button[data-baseweb="tab"]:hover p, button[data-baseweb="tab"][aria-selected="true"] p {color:#1f1b16 !important;}
[data-baseweb="tab-highlight"] {background:#b5412b !important; height:2px !important;}
[data-baseweb="tab-border"] {display:none !important;}
.s .lead {margin-top:22px;} .s .paper {margin-top:18px;}
</style>"""


def jl(p):
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.is_file() else []


def js(p):
    return json.loads(p.read_text()) if p.is_file() else {}


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def html(s):
    st.markdown(s, unsafe_allow_html=True)


def load(tag, specs):
    runs = {r["episode_id"]: r for r in jl(D / "planner" / f"episode_runs{tag}.jsonl")}
    _, eps = build(specs)
    rows = {r["episode_id"]: r for r in js(D / "planner" / f"episode_results{tag}.json").get("rows", [])}
    return runs, {e["episode_id"]: e for e in eps}, rows


def diff(r):
    return round(100 * (r["arithmetic_once"] - r["agent"]) / r["arithmetic_once"]) if r.get("arithmetic_once") else 0


R1, E1_, W1 = load("", None)
R2, E2_, W2 = load("_holdout_playbook", HOLDOUT)
RUNS, EPS, ROWS = {**R1, **R2}, {**E1_, **E2_}, {**W1, **W2}
tot = {t: js(D / "planner" / f"episode_results{t}.json").get("total_cost_inr", {}) for t in ("", "_holdout")}
pct = {t: round(100 * (v["arithmetic_once"] - v["agent"]) / v["arithmetic_once"]) for t, v in tot.items() if v}

html(CSS)
html('<div class="s"><div class="kick">Perishables Exception Desk</div>'
     '<h1>A milk tanker was one day late. Here is what the agent did about it.</h1>'
     '<p class="lead">A supplier writes in. The agent decides what to do, inside limits a named manager has signed. '
     'Everything below replays a real saved run on invented data. Costs are simulated points, not rupees.</p></div>')

tab_case, tab_all, tab_man = st.tabs(["The case", "All cases", "The mandate"])

# ---- the case
with tab_case:
    choices = [i for i in ["E8"] + sorted(R1) + sorted(R2) if i in RUNS and i in EPS]
    choices = list(dict.fromkeys(choices))
    eid = st.selectbox("Watch another case", choices, format_func=lambda i: TITLE.get(i, i) + (" (kept aside)" if i in R2 else ""))
    ep, run, row = EPS[eid], RUNS[eid], ROWS.get(eid)

    out = ""
    for m, s in zip(ep["steps"], run["steps"]):
        choice = OPTION.get(s.get("option_id"), "Do nothing")
        out += (f'<div class="step"><div class="day">Day {m["day"]}</div><div>'
                f'<div class="quote">&ldquo;{esc(m["message"]["text"])}&rdquo;</div>'
                f'<div class="do"><span class="tag">{STATUS[s["status"]]}</span><b>{esc(choice)}</b></div></div></div>')
    arr = ep.get("truth", {}).get("actual_arrival_day")
    c = run.get("cost", {})
    short = c.get("units_short", {})
    end = (f'Delivery arrived on day {arr}.' if arr is not None else 'No late delivery arrived, because part of the order was rejected.')
    end += f' Units short: {short.get("A", 0)} in tier A, {short.get("B", 0)} in B, {short.get("C", 0)} in C. Units that expired: {c.get("units_expired", 0)}.'
    html(f'<div class="s">{out}<div class="end">{end}</div></div>')
    for m, s in zip(ep["steps"], run["steps"]):
        with st.expander(f"Why, on day {m['day']}"):
            st.write(s["reason"])
            if s.get("supplier_message"):
                st.caption("Drafted for the supplier")
                st.write(s["supplier_message"])
            if s.get("outlet_message"):
                st.caption("Drafted for the outlets")
                st.write(s["outlet_message"])

    if row:
        d = diff(row)
        word = f"{abs(d)}% cheaper" if d > 0 else f"{abs(d)}% dearer" if d < 0 else "the same cost"
        html(f'<div class="s"><div class="pair"><div><div class="big hi">{row["agent"]:,}</div><div class="cap">The agent</div>'
             f'<div class="rule hi" style="width:{row["agent"] / max(row["agent"], row["arithmetic_once"]) * 100:.0f}%"></div></div>'
             f'<div><div class="big">{row["arithmetic_once"]:,}</div><div class="cap">Fixed rules, decided once</div>'
             f'<div class="rule" style="width:{row["arithmetic_once"] / max(row["agent"], row["arithmetic_once"]) * 100:.0f}%"></div></div></div>'
             f'<p class="lead" style="margin-top:18px"><b>{word}</b> in this case.</p></div>')

# ---- all cases
with tab_all:
    html('<div class="s">'
         f'<p class="lead">On the 8 practice cases the agent cost <b>{pct.get("", 0)}% less</b> than fixed rules. '
         f'On 3 cases kept aside and never tuned on, <b>{pct.get("_holdout", 0)}% less</b>. It did lose twice, and the bars show where.</p>')
    order = sorted(ROWS, key=lambda i: -diff(ROWS[i]))
    mx = max(abs(diff(ROWS[i])) for i in order) or 1
    rows = ""
    for i in order:
        d = diff(ROWS[i])
        w = abs(d) / mx * 50
        bar = (f'<div class="bar" style="right:50%;width:{w:.1f}%;background:#1f1b16"></div>' if d > 0
               else f'<div class="bar" style="left:50%;width:{w:.1f}%;background:#b5412b"></div>')
        rows += (f'<div class="row"><div>{esc(TITLE.get(i, i))}{" *" if i in R2 else ""}</div><div class="lane">{bar}</div>'
                 f'<div class="pct">{"same" if d == 0 else f"{abs(d)}% less" if d > 0 else f"{abs(d)}% more"}</div></div>')
    html(f'<div class="s">{rows}<div class="axis"><div></div><div><span>agent cheaper</span><span>agent dearer</span></div><div></div></div>'
         '<div class="note">* kept aside. Cost against fixed rules, decided once. Simulated points.</div></div>')

# ---- mandate
with tab_man:
    html('<div class="s">'
         '<p class="lead">The agent works under a mandate. A named Planning Manager signs it and answers for the results.</p>'
         '<div class="paper"><h3>The mandate</h3>'
         '<div class="clause"><div class="k">Handles alone</div><div>Spends up to Rs 50,000 a decision. Keeps the hospital canteen supplied. Wastes under 8%. Uses approved suppliers only.</div></div>'
         '<div class="clause"><div class="k">Checks first</div><div>Spend above the cap. A protected outlet at risk. Missing or conflicting data. A suspicious message.</div></div>'
         '<div class="clause"><div class="k">Never does</div><div>Payments. Bank detail changes. New suppliers. Contract changes.</div></div>'
         '<div class="sign"><span>Signed</span><i></i><span>Planning Manager</span></div></div>'
         '<div class="note">Synthetic mandate for the simulation. A real company sets its own.</div></div>')

# ---- footer
html('<div class="s"><div class="foot">More from the project</div></div>')
for f, label in [("planner_room.py", "The detailed desk: week ahead warnings, results, learning"), ("control_room.py", "The first prototype")]:
    if (HERE / f).is_file():
        st.page_link(str(HERE / f), label=label)
