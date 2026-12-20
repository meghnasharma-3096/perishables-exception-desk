"""Shared look for every page: colors, spacing, light/dark switch and small HTML helpers.

Pages never hard-code colors. They call the helpers here, so light and dark both work.
The stylesheet is plain CSS that only reads variables; the variables are written once per run by apply().
"""
import html

import streamlit as st

TOKENS = {
    "light": dict(bg="#fafafa", surface="#ffffff", soft="#f4f4f5", line="#e6e6ea", text="#18181b", muted="#6b6b76",
                  accent="#4b4fd6", btn="#18181b", btn_fg="#ffffff", accent_soft="#eeefff", act="#15803d", ask="#b45309", flag="#be123c",
                  act_bg="#e9f7ee", ask_bg="#fdf3e1", flag_bg="#fdeaf0", shadow="0 1px 0 rgba(0,0,0,.02)",
                  side="#f5f5f6", side_text="#18181b", side_muted="#71717a", side_hover="rgba(0,0,0,.05)", side_active="rgba(0,0,0,.08)",
                  hero_a="#18181b", hero_b="#27272a"),
    "dark": dict(bg="#0c0c0e", surface="#141417", soft="#1c1c20", line="#2a2a30", text="#f2f2f4", muted="#9a9aa6",
                 accent="#9da2ff", btn="#f2f2f4", btn_fg="#0c0c0e", accent_soft="#1d1e3a", act="#4ade9d", ask="#fbbf24", flag="#ff7b94",
                 act_bg="#10281e", ask_bg="#2b2210", flag_bg="#2d1420", shadow="none",
                 side="#0a0a0c", side_text="#f2f2f4", side_muted="#8a8a96", side_hover="rgba(255,255,255,.06)", side_active="rgba(255,255,255,.1)",
                 hero_a="#141417", hero_b="#1c1c20"),
}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, .stApp, [data-testid="stApp"] {background:var(--bg) !important; color:var(--text);
  font-family:Inter,"Segoe UI",system-ui,-apple-system,sans-serif !important; font-size:16px; -webkit-font-smoothing:antialiased;}
/* header: invisible, so the page starts at the top */
[data-testid="stHeader"] {background:transparent !important; border-bottom:none !important; height:0 !important; min-height:0 !important;}
[data-testid="stToolbarActions"], [data-testid="stAppDeployButton"], [data-testid="stMainMenu"], [data-testid="stStatusWidget"], .stDeployButton,
[class*="viewerBadge"] {display:none !important;}
[data-testid="stMainBlockContainer"], .block-container {max-width:1120px; padding:1.6rem 2rem 4rem !important;}
div[data-testid="stVerticalBlock"] {gap:.9rem;}

/* ---------- sidebar: dark, with our own navigation ---------- */
[data-testid="stSidebar"] {min-width:248px !important; max-width:248px !important; background:var(--side) !important; border-right:none;}
[data-testid="stSidebar"] > div:first-child {background:var(--side) !important;}
[data-testid="stSidebarHeader"] {height:0 !important; min-height:0 !important; padding:0 !important; margin:0 !important;}
[data-testid="stSidebarCollapseButton"] {display:none !important;}
[data-testid="stSidebarNav"] {display:none !important;}
[data-testid="stSidebarContent"] {padding:0 !important;}
[data-testid="stSidebarUserContent"] {padding:1.3rem 1rem 1rem !important;}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:.25rem;}
.stApp [data-testid="stSidebar"] p, .stApp [data-testid="stSidebar"] span, .stApp [data-testid="stSidebar"] label, .stApp [data-testid="stSidebar"] div {color:var(--side-text);}
.stApp [data-testid="stSidebar"] label *, .stApp [data-testid="stSidebar"] [data-testid="stToggle"] * {color:var(--side-muted) !important; font-size:.84rem;}
.brand {display:flex; align-items:center; gap:11px; padding:2px 6px 18px;}
.brand .logo {width:34px; height:34px; border-radius:10px; background:linear-gradient(135deg,#3b6cf0,#7aa2ff); display:flex; align-items:center; justify-content:center;
  color:#fff; font-weight:700; font-size:1rem; letter-spacing:-.02em;}
.brand .name {font-weight:650; font-size:1.02rem; line-height:1.15; color:var(--side-text);}
.brand .tag {font-size:.74rem; color:var(--side-muted); margin-top:2px;}
.navlabel {font-size:.68rem; font-weight:700; letter-spacing:.09em; text-transform:uppercase; color:var(--side-muted) !important; padding:14px 8px 4px;}
[data-testid="stSidebar"] [data-testid="stPageLink"], [data-testid="stSidebar"] [data-testid="stPageLink"] > div,
[data-testid="stSidebar"] [data-testid="stElementContainer"]:has([data-testid="stPageLink"]) {margin-top:0 !important;}
[data-testid="stSidebar"] [data-testid="stPageLink"] a {display:flex; justify-content:flex-start; gap:.6rem; align-items:center; width:100%; padding:.4rem .7rem;
  border:none !important; border-radius:9px; background:transparent !important; box-shadow:none; text-decoration:none !important;}
[data-testid="stSidebar"] [data-testid="stPageLink"] a::after {content:none !important;}
[data-testid="stSidebar"] [data-testid="stPageLink"] a, [data-testid="stSidebar"] [data-testid="stPageLink"] a * {color:var(--side-text) !important;
  font-weight:500 !important; font-size:.92rem;}
[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {background:var(--side-hover) !important; filter:none;}
[data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"] {background:var(--side-active) !important;}
[data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"], [data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"] * {font-weight:650 !important;}
[data-testid="stSidebar"] [data-testid="stExpander"] {background:transparent; border:none; border-radius:0; margin-top:10px; border-top:1px solid rgba(255,255,255,.1);}
[data-testid="stSidebar"] [data-testid="stExpander"] details {border:none !important; background:transparent !important;}
[data-testid="stSidebar"] [data-testid="stExpander"] summary {padding:.8rem .5rem .4rem; background:transparent !important;}
[data-testid="stSidebar"] [data-testid="stExpander"] summary:hover {background:transparent !important;}
[data-testid="stSidebar"] [data-testid="stExpander"], [data-testid="stSidebar"] [data-testid="stExpander"] details, [data-testid="stSidebar"] [data-testid="stExpanderDetails"] {background:transparent !important;}
[data-testid="stSidebar"] [data-testid="stExpander"] summary, [data-testid="stSidebar"] [data-testid="stExpander"] summary * {color:var(--side-muted) !important;
  font-size:.7rem !important; font-weight:700 !important; letter-spacing:.09em; text-transform:uppercase;}
[data-testid="stSidebar"] [data-testid="stExpanderDetails"] {padding:0 0 .5rem;}
[data-testid="stSidebar"] [data-testid="stToggle"] p {color:var(--side-muted) !important; font-size:.84rem;}
.side-foot {font-size:.72rem; color:var(--side-muted) !important; padding:10px 8px 0; line-height:1.5;}

/* ---------- type ---------- */
.stApp p, .stApp li, .stApp label, .stApp span, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stCaptionContainer"] {color:var(--text);}
.stApp [data-testid="stCaptionContainer"], .stApp small {color:var(--muted) !important;}
h1 {font-size:2rem !important; font-weight:700 !important; letter-spacing:-.025em; padding:0 !important; line-height:1.15 !important;}
h2, h3 {font-weight:650 !important; letter-spacing:-.015em;}
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {color:var(--side-text);}

/* ---------- buttons, links, inputs ---------- */
.stApp button[data-testid^="stBaseButton"] {min-height:44px; min-width:132px; white-space:nowrap; border-radius:11px !important; padding:.55rem 1.15rem; font-size:.96rem;
  background:var(--surface) !important; border:1.5px solid var(--line) !important; box-shadow:var(--shadow); transition:transform .12s ease, box-shadow .12s ease, border-color .12s ease;}
.stApp button[data-testid^="stBaseButton"], .stApp button[data-testid^="stBaseButton"] * {color:var(--text) !important; font-weight:600;}
.stApp button[data-testid="stBaseButton-primary"] {background:var(--btn) !important; border-color:var(--btn) !important; box-shadow:0 6px 16px -6px var(--btn);}
.stApp button[data-testid="stBaseButton-primary"], .stApp button[data-testid="stBaseButton-primary"] * {color:var(--btn-fg) !important;}
.stApp button[data-testid^="stBaseButton"]:hover:not(:disabled) {transform:translateY(-1px); border-color:var(--accent) !important;}
.stApp button[data-testid="stBaseButton-primary"]:hover:not(:disabled) {box-shadow:0 10px 22px -8px var(--btn);}
.stApp button[data-testid^="stBaseButton"]:active:not(:disabled) {transform:none;}
.stApp button[data-testid^="stBaseButton"]:disabled {background:var(--soft) !important; border-color:var(--line) !important; box-shadow:none !important; transform:none; cursor:not-allowed; opacity:1 !important;}
.stApp button[data-testid^="stBaseButton"]:disabled, .stApp button[data-testid^="stBaseButton"]:disabled * {color:var(--muted) !important;}
.main [data-testid="stPageLink"] a {display:flex; justify-content:space-between; align-items:center; width:100%; padding:.6rem 1rem; border:1.5px solid var(--accent); border-radius:11px;
  background:var(--accent-soft); text-decoration:none !important; transition:filter .15s;}
.main [data-testid="stPageLink"] a, .main [data-testid="stPageLink"] a * {color:var(--accent) !important; font-weight:650 !important;}
.main [data-testid="stPageLink"] a:hover {filter:brightness(.96);}
.main [data-testid="stPageLink"] a::after {content:"→"; color:var(--accent); font-weight:700; font-size:1.05rem;}
.main [data-testid="stPageLink"], .main [data-testid="stPageLink"] > div, .main [data-testid="stElementContainer"]:has([data-testid="stPageLink"]) {width:100% !important; margin-top:6px;}
.stApp [data-baseweb="input"], .stApp [data-baseweb="input"] > div, .stApp [data-baseweb="base-input"], .stApp [data-baseweb="select"] > div,
.stApp textarea, .stApp input {background-color:var(--surface) !important; border-color:var(--line) !important; color:var(--text) !important;}
.stApp [data-baseweb="input"] {border-radius:10px !important; border:1px solid var(--line) !important;}
.stApp [data-baseweb="input"] > div, .stApp [data-baseweb="base-input"] {border:none !important;}
.stApp input::placeholder {color:var(--muted) !important; -webkit-text-fill-color:var(--muted) !important; opacity:1;}
input, textarea {color:var(--text) !important; -webkit-text-fill-color:var(--text) !important;}
[data-testid="stButtonGroup"] button {background:var(--surface) !important; border:1px solid var(--line) !important;}
[data-testid="stButtonGroup"] button p {color:var(--muted) !important;}
[data-testid="stButtonGroup"] button[aria-checked="true"], [data-testid="stButtonGroup"] button[aria-pressed="true"], [data-testid="stButtonGroup"] button[data-testid*="Active"] {background:var(--accent-soft) !important; border-color:var(--accent) !important;}
[data-testid="stButtonGroup"] button[aria-checked="true"] p, [data-testid="stButtonGroup"] button[aria-pressed="true"] p, [data-testid="stButtonGroup"] button[data-testid*="Active"] p {color:var(--accent) !important;}
[data-testid="stSegmentedControl"] button {background:var(--surface); border-color:var(--line); color:var(--muted);}
[data-testid="stSegmentedControl"] button[aria-checked="true"], [data-testid="stSegmentedControl"] button[kind*="Active"] {background:var(--accent-soft); color:var(--accent); border-color:var(--accent);}
[data-testid="stSegmentedControl"] p {color:inherit !important;}
[data-testid="stRadio"] label p {color:var(--text) !important;}
[data-testid="stExpander"] {border:1px solid var(--line); border-radius:12px; background:var(--surface); margin-top:4px;}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * {color:var(--text) !important;}
[data-testid="stAlert"] {border-radius:12px;}
[data-testid="stToggle"] p {color:var(--muted) !important; font-size:.85rem;}
.stApp hr {border-color:var(--line);}
.stApp [data-testid="stCaptionContainer"] {margin-top:4px;}

/* ---------- tabs as a pill switcher (works with both Streamlit tab builds) ---------- */
[role="tablist"] {gap:4px !important; background:var(--soft); padding:5px !important; border-radius:13px; width:fit-content; max-width:100%; overflow-x:auto; border-bottom:none !important; box-shadow:none !important;}
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"], .react-aria-SelectionIndicator {display:none !important;}
[role="tab"] {border-radius:9px !important; padding:.5rem 1rem !important; height:auto !important; background:transparent !important; border:none !important; border-bottom:none !important;}
[role="tab"] p {color:var(--muted) !important; font-weight:600; font-size:.93rem;}
[role="tab"]:hover p {color:var(--text) !important;}
[role="tab"][aria-selected="true"] {background:var(--surface) !important; box-shadow:var(--shadow);}
[role="tab"][aria-selected="true"] p {color:var(--text) !important;}
[role="tabpanel"], [data-baseweb="tab-panel"] {padding-top:1.3rem;}

/* ---------- building blocks ---------- */
.ui-sub {color:var(--muted); font-size:1.02rem; margin:.2rem 0 1.2rem; line-height:1.5;}
.ui-card {background:var(--surface); border:1px solid var(--line); border-radius:16px; padding:20px 22px; box-shadow:var(--shadow);}
.ui-card.spaced {margin-bottom:16px;}
.ui-grid {display:grid; gap:14px; margin:0 0 14px;}
.ui-grid.g2 {grid-template-columns:1fr 1fr;} .ui-grid.g3 {grid-template-columns:repeat(3,1fr);}
.ui-grid.g4 {grid-template-columns:repeat(4,1fr);} .ui-grid.g5 {grid-template-columns:repeat(5,1fr);}
.ui-grid.g6 {grid-template-columns:repeat(6,1fr);}
@media (max-width:760px) {.ui-grid.g2,.ui-grid.g3,.ui-grid.g4,.ui-grid.g5,.ui-grid.g6 {grid-template-columns:1fr 1fr;}}
.kpi {background:var(--surface); border:1px solid var(--line); border-radius:16px; padding:16px 18px; box-shadow:var(--shadow);}
.kpi .v {font-size:1.85rem; font-weight:700; letter-spacing:-.025em; line-height:1.15; white-space:nowrap; color:var(--text); font-variant-numeric:tabular-nums;}
.kpi .l {font-size:.84rem; color:var(--muted); margin-top:3px;}
.kpi .d {font-size:.82rem; margin-top:6px; color:var(--muted);}
.eyebrow {font-size:.74rem; font-weight:650; letter-spacing:.07em; text-transform:uppercase; color:var(--muted); margin-bottom:8px;}
.quote {background:var(--soft); border-radius:11px; padding:13px 15px; margin:8px 0 12px; line-height:1.55; color:var(--text);}
.quote .from {font-size:.82rem; color:var(--muted); margin-bottom:4px;}
.pill {white-space:nowrap; display:inline-block; padding:3px 11px; border-radius:99px; font-size:.78rem; font-weight:650;}
.pill.act {background:var(--act-bg); color:var(--act);} .pill.ask {background:var(--ask-bg); color:var(--ask);}
.pill.flag {background:var(--flag-bg); color:var(--flag);} .pill.mute {background:var(--soft); color:var(--muted);}
.pill.accent {background:var(--accent-soft); color:var(--accent);}
.chip {display:inline-block; white-space:nowrap; margin:2px 4px 2px 0; padding:2px 9px; border-radius:8px; font-size:.78rem; background:var(--soft); color:var(--muted);}
.facts {display:flex; gap:22px; margin-top:6px;} .facts div {font-size:.8rem; color:var(--muted);} .facts b {display:block; font-size:1rem; color:var(--text); font-weight:600;}
.accent-bar {border-left:4px solid var(--line);} .accent-bar.act {border-left-color:var(--act);}
.accent-bar.ask {border-left-color:var(--ask);} .accent-bar.flag {border-left-color:var(--flag);}
.note {font-size:.88rem; padding:9px 13px; border-radius:10px; margin-top:10px; line-height:1.5;}
.note.shield {background:var(--soft); color:var(--muted);} .note.good {background:var(--act-bg); color:var(--act);}
.note.bad {background:var(--flag-bg); color:var(--flag);} .note.warn {background:var(--ask-bg); color:var(--ask);}
.ui-table {width:100%; border-collapse:separate; border-spacing:0; font-size:.92rem; background:var(--surface); border:1px solid var(--line); border-radius:14px; overflow:hidden;}
.ui-table.fixed {table-layout:fixed;}
.ui-table th {text-align:left; font-weight:650; font-size:.75rem; letter-spacing:.05em; text-transform:uppercase; color:var(--muted); background:var(--soft); padding:11px 15px;}
.ui-table td, .ui-table tr {background:transparent !important;}
.ui-table td {padding:12px 15px; border-top:1px solid var(--line); color:var(--text); vertical-align:middle;}
.ui-table td.r, .ui-table th.r {text-align:right; font-variant-numeric:tabular-nums;}
.ui-table.compact th, .ui-table.compact td.r, .ui-table.compact td:last-child {white-space:nowrap;}
.ui-table.compact td, .ui-table.compact th {padding:7px 12px;}
.bar-row {display:grid; grid-template-columns:240px 1fr 64px; gap:12px; align-items:center; margin:9px 0; font-size:.92rem;}
.bar-row .track {background:var(--soft); border-radius:99px; height:10px; overflow:hidden;}
.bar-row .fill {height:100%; border-radius:99px; background:var(--muted); opacity:.55;}
.bar-row .fill.hi {background:var(--accent); opacity:1;} .bar-row .val {text-align:right; font-variant-numeric:tabular-nums; color:var(--text);}
.step {display:flex; gap:10px; align-items:center; font-size:.92rem; color:var(--muted);}
.step .n {width:22px; height:22px; border-radius:99px; background:var(--accent-soft); color:var(--accent); font-weight:700; font-size:.78rem; display:inline-flex; align-items:center; justify-content:center;}
[class*="st-key-card"] {background:var(--surface); border:1px solid var(--line); border-radius:16px; padding:18px 20px 8px; box-shadow:var(--shadow);}
.sec {font-size:1.2rem; font-weight:700; letter-spacing:-.015em; margin:26px 0 12px; color:var(--text);}
.hero {border-radius:16px; padding:20px 22px; border:1px solid var(--line); background:var(--surface); box-shadow:var(--shadow);}
.hero .v {font-size:2.6rem; font-weight:700; letter-spacing:-.03em; line-height:1.05; font-variant-numeric:tabular-nums;}
.hero .v.long {font-size:1.9rem;}
.hero .l {font-size:.88rem; color:var(--muted); margin-top:4px;}
.hero.act {background:var(--act-bg); border-color:transparent;} .hero.act .v {color:var(--act);}
.hero.ask {background:var(--ask-bg); border-color:transparent;} .hero.ask .v {color:var(--ask);}
.hero.flag {background:var(--flag-bg); border-color:transparent;} .hero.flag .v {color:var(--flag);}
.hero.accent {background:var(--accent-soft); border-color:transparent;} .hero.accent .v {color:var(--accent);}
.flow {display:flex; align-items:stretch; gap:0; flex-wrap:nowrap;}
.flow .node {flex:1; background:var(--surface); border:1px solid var(--line); border-radius:12px; padding:12px; font-size:.88rem; line-height:1.35;
  color:var(--text); box-shadow:var(--shadow); display:flex; flex-direction:column; justify-content:center; min-height:74px;}
.flow .node .t {font-weight:650;} .flow .node .s {color:var(--muted); font-size:.78rem; margin-top:3px;}
.flow .node.dim {background:var(--soft); box-shadow:none;}
.flow .node.code {border-color:var(--accent); background:var(--accent-soft);} .flow .node.code .t {color:var(--accent);}
.flow .arrow {display:flex; align-items:center; justify-content:center; width:26px; flex:0 0 26px; color:var(--muted); font-weight:700;}
.split {display:grid; gap:10px;}
.split .out {border-radius:12px; padding:10px 12px; font-size:.86rem; line-height:1.35;}
.split .out b {display:block; font-size:.92rem;}
.split .out.act {background:var(--act-bg); color:var(--act);} .split .out.ask {background:var(--ask-bg); color:var(--ask);}
.split .out.flag {background:var(--flag-bg); color:var(--flag);}
.tl {display:grid; grid-template-columns:repeat(4,1fr); gap:0; margin:4px 0 6px;}
.tl .st {position:relative; padding:0 10px 0 0;}
.tl .dot {width:14px; height:14px; border-radius:99px; background:var(--line); position:relative; z-index:1;}
.tl .st:not(:last-child)::before {content:""; position:absolute; top:6px; left:14px; right:0; height:2px; background:var(--line);}
.tl .dot.act {background:var(--act);} .tl .dot.ask {background:var(--ask);} .tl .dot.flag {background:var(--flag);} .tl .dot.accent {background:var(--accent);}
.tl .t {font-weight:650; font-size:.9rem; margin-top:8px; color:var(--text);} .tl .s {font-size:.8rem; color:var(--muted); margin-top:2px; line-height:1.4;}
.fade {animation:fade .35s ease;} @keyframes fade {from {opacity:0; transform:translateY(4px)} to {opacity:1; transform:none}}
.pulse {animation:pulse 1.1s infinite;} @keyframes pulse {0%{opacity:.4} 50%{opacity:1} 100%{opacity:.4}}

/* ---------- page banner and stage strip ---------- */
.banner {border-radius:20px; padding:22px 30px 20px; color:#fff; margin:0 0 18px; position:relative; overflow:hidden;
  background:linear-gradient(120deg,var(--hero-a) 0%,var(--hero-b) 100%); box-shadow:var(--shadow);}
.banner::after {content:""; position:absolute; right:-70px; top:-90px; width:300px; height:300px; border-radius:50%; background:rgba(255,255,255,.06);}
.banner .eyebrow {color:rgba(255,255,255,.7); margin-bottom:10px;}
.banner .h {font-size:2.1rem; font-weight:700; letter-spacing:-.03em; line-height:1.1; margin:0; color:#fff !important;}
.banner .sub {color:rgba(255,255,255,.84); font-size:1rem; line-height:1.5; margin:8px 0 0; max-width:660px;}
.banner .fine {color:rgba(255,255,255,.6); font-size:.78rem; margin-top:14px; position:relative; z-index:1;}
.banner .stats {display:flex; flex-wrap:wrap; gap:12px 34px; margin-top:16px; position:relative; z-index:1;}
.banner .stat .v {font-size:1.7rem; font-weight:700; letter-spacing:-.03em; line-height:1; color:#fff; font-variant-numeric:tabular-nums;}
.banner .stat .l {font-size:.8rem; color:rgba(255,255,255,.72); margin-top:5px; max-width:190px; line-height:1.35;}
.banner .badge {display:inline-block; font-size:.72rem; font-weight:650; letter-spacing:.06em; text-transform:uppercase; padding:4px 11px; border-radius:99px;
  background:rgba(255,255,255,.14); color:#fff; margin-bottom:10px;}
.stages {display:grid; grid-template-columns:repeat(4,1fr); gap:10px; margin:0 0 18px;}
.stages .s {background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:13px 15px; box-shadow:var(--shadow); position:relative;}
.stages .s .n {display:inline-flex; align-items:center; justify-content:center; width:22px; height:22px; border-radius:99px; background:var(--accent-soft); color:var(--accent); font-size:.76rem; font-weight:700; margin-right:8px;}
.stages .s .t {font-weight:650; font-size:.95rem;}
.stages .s .d {color:var(--muted); font-size:.82rem; margin-top:5px; line-height:1.4;}
@media (max-width:860px) {.stages {grid-template-columns:1fr 1fr;}}

/* ---------- v2: light, tool-like. Flat surfaces, hairlines, small type ---------- */
[data-testid="stMainBlockContainer"], .block-container {max-width:1040px; padding:3.2rem 2rem 3rem !important;}
.ui-card, .kpi, .hero, .stages .s, [class*="st-key-card"], .ui-table, [data-testid="stExpander"] {border-radius:10px !important; box-shadow:none !important;}
.stApp button[data-testid^="stBaseButton"] {min-height:36px; min-width:0; border-radius:8px !important; border-width:1px !important; box-shadow:none !important; font-size:.9rem; padding:.35rem .9rem;}
.stApp button[data-testid="stBaseButton-primary"] {box-shadow:none !important;}
.stApp button[data-testid^="stBaseButton"]:hover:not(:disabled) {transform:none;}
.stApp [data-testid="stSidebar"] .brand .logo {background:var(--text); color:var(--bg) !important; border-radius:8px;}
[data-testid="stSidebar"] {border-right:1px solid var(--line);}
[data-testid="stSidebar"] [data-testid="stExpander"] {border-top:1px solid var(--line);}
h1 {font-size:1.6rem !important;}
.kpi .v {font-size:1.5rem;} .hero .v {font-size:2rem;}
[role="tablist"] {background:transparent !important; padding:0 !important; border-radius:0 !important; width:100% !important; gap:22px !important; border-bottom:1px solid var(--line) !important;}
[role="tab"] {padding:.55rem .1rem !important; border-radius:0 !important; border-bottom:2px solid transparent !important;}
[role="tab"][aria-selected="true"] {background:transparent !important; box-shadow:none !important; border-bottom:2px solid var(--text) !important;}
[role="tab"] p {font-size:.92rem;}
.ph {display:flex; justify-content:space-between; align-items:flex-start; gap:16px; margin:0 0 14px;}
.ph-t {font-size:1.5rem; font-weight:700; letter-spacing:-.02em; line-height:1.2;}
.ph-s {color:var(--muted); font-size:.92rem; margin-top:4px; max-width:620px; line-height:1.5;}
.ph-b {white-space:nowrap; font-size:.72rem; font-weight:650; letter-spacing:.05em; text-transform:uppercase; color:var(--muted); border:1px solid var(--line); border-radius:99px; padding:4px 10px;}
.ph-flow {display:flex; flex-wrap:wrap; gap:6px; align-items:center; margin-top:10px; font-size:.8rem; color:var(--muted);}
.ph-flow b {color:var(--text); font-weight:600;}
@media (max-width:800px) {
  [data-testid="stSidebarCollapseButton"], [data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] {display:flex !important;}
  [data-testid="stSidebar"] {min-width:240px !important; max-width:240px !important;}
  [data-testid="stMainBlockContainer"], .block-container {padding:1rem 1rem 2.5rem !important;}
  [data-testid="stHeader"] {height:2.6rem !important; min-height:2.6rem !important; background:var(--bg) !important;}
  .ph {flex-direction:column; gap:8px;}
}
</style>
"""


def esc(value):
    return html.escape(str(value))


def is_dark():
    return bool(st.session_state.get("theme_dark", False))


def apply():
    """Inject the colors for the current mode. Call once per run, before any content."""
    t = TOKENS["dark" if is_dark() else "light"]
    root = ":root {" + " ".join(f"--{k.replace('_', '-')}:{v};" for k, v in t.items()) + "}"
    st.markdown(f"<style>{root}</style>" + CSS, unsafe_allow_html=True)


def brand_bar():
    """Light/dark switch for pages that run alone, pinned to the top-right. In the dashboard it lives in the sidebar."""
    with st.container(key="brandbar"):
        st.toggle("Dark mode", key="theme_dark")


def page_setup():
    """For pages that can also run alone (not inside the dashboard)."""
    if not st.session_state.get("_hosted"):
        apply()
        st.markdown("<style>.st-key-brandbar {position:fixed; top:14px; right:22px; z-index:1000002; width:auto !important;}</style>", unsafe_allow_html=True)
        brand_bar()


def title(text, sub=""):
    st.title(text)
    if sub:
        st.markdown(f'<div class="ui-sub">{esc(sub)}</div>', unsafe_allow_html=True)


def kpi(label, value, color=None, detail=""):
    style = f' style="color:var(--{color})"' if color else ""
    extra = f'<div class="d">{esc(detail)}</div>' if detail else ""
    return f'<div class="kpi"><div class="v"{style}>{esc(value)}</div><div class="l">{esc(label)}</div>{extra}</div>'


def grid(items, cols):
    return f'<div class="ui-grid g{cols} fade">' + "".join(items) + "</div>"


def pill(text, kind="mute"):
    return f'<span class="pill {kind}">{esc(text)}</span>'


def table(headers, rows, right=(), widths=None):
    """rows: list of lists of plain strings (escaped here) or ('html', str) for trusted markup."""
    def cell(v, tag, i):
        cls = ' class="r"' if i in right else ""
        body = v[1] if isinstance(v, tuple) else esc(v)
        return f"<{tag}{cls}>{body}</{tag}>"
    head = "".join(cell(h, "th", i) for i, h in enumerate(headers))
    body = "".join("<tr>" + "".join(cell(v, "td", i) for i, v in enumerate(r)) + "</tr>" for r in rows)
    cols = "<colgroup>" + "".join(f'<col style="width:{w}">' for w in widths) + "</colgroup>" if widths else ""
    return f'<table class="ui-table{" fixed" if widths else ""}">{cols}<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def bars(items, unit="%", highlight=None):
    """items: list of (label, value). Horizontal bars on a 0..max scale."""
    top = max(v for _, v in items) or 1
    rows = "".join(f'<div class="bar-row"><div>{esc(l)}</div><div class="track"><div class="fill{" hi" if l == highlight else ""}" '
                   f'style="width:{v / top * 100:.1f}%"></div></div><div class="val">{v:.1f}{unit}</div></div>' for l, v in items)
    return f'<div class="ui-card">{rows}</div>'


def intro(what, steps=None, legend=None):
    """A short 'what is this page' card at the top of a page. steps: list of strings. legend: list of (kind, text)."""
    body = f'<div style="font-size:1rem;line-height:1.6">{esc(what)}</div>'
    if steps:
        body += '<div style="margin-top:12px;display:grid;gap:8px">' + "".join(
            f'<div class="step"><span class="n">{i}</span><span style="color:var(--text)">{esc(t)}</span></div>' for i, t in enumerate(steps, 1)) + "</div>"
    if legend:
        body += '<div style="margin-top:14px;display:flex;flex-wrap:wrap;gap:8px 18px">' + "".join(
            f'<span>{pill(k[1], k[0])} <span style="color:var(--muted);font-size:.85rem">{esc(t)}</span></span>' for k, t in legend) + "</div>"
    st.markdown(f'<div class="ui-card" style="margin-bottom:18px">{body}</div>', unsafe_allow_html=True)


def section(text):
    st.markdown(f'<div class="sec">{esc(text)}</div>', unsafe_allow_html=True)


def hero(label, value, kind="", detail=""):
    extra = f'<div class="l" style="margin-top:8px">{esc(detail)}</div>' if detail else ""
    size = " long" if len(str(value)) > 14 else ""
    return f'<div class="hero {kind} fade"><div class="v{size}">{esc(value)}</div><div class="l">{esc(label)}</div>{extra}</div>'


def data_note(text):
    """One honest line about where the numbers come from."""
    st.markdown(f'<div class="note shield" style="margin:0 0 14px">{esc(text)}</div>', unsafe_allow_html=True)


def banner(eyebrow, title_text, sub, stats=(), badge="", fine=""):
    """Dark gradient header for a landing page. stats: list of (value, label)."""
    badge_html = f'<span class="badge">{esc(badge)}</span><br>' if badge else ""
    stat_html = "".join(f'<div class="stat"><div class="v">{esc(v)}</div><div class="l">{esc(l)}</div></div>' for v, l in stats)
    stat_html = f'<div class="stats">{stat_html}</div>' if stat_html else ""
    fine_html = f'<div class="fine">{esc(fine)}</div>' if fine else ""
    st.markdown(f'<div class="banner fade">{badge_html}<div class="eyebrow">{esc(eyebrow)}</div><div class="h">{esc(title_text)}</div>'
                f'<p class="sub">{esc(sub)}</p>{stat_html}{fine_html}</div>', unsafe_allow_html=True)


def stages(items):
    """A row of numbered stage cards. items: list of (title, description)."""
    st.markdown('<div class="stages">' + "".join(
        f'<div class="s"><span class="n">{i}</span><span class="t">{esc(t)}</span><div class="d">{esc(d)}</div></div>'
        for i, (t, d) in enumerate(items, 1)) + "</div>", unsafe_allow_html=True)

