"""Shared look for every page: colors, spacing, light/dark switch and small HTML helpers.

Pages never hard-code colors. They call the helpers here, so light and dark both work.
"""
import html

import streamlit as st

TOKENS = {
    "light": dict(bg="#f5f6f8", surface="#ffffff", soft="#f0f2f5", line="#e4e7ec", text="#101828", muted="#667085",
                  accent="#1d4ed8", btn="#1d4ed8", btn_fg="#ffffff", accent_soft="#e8effd", act="#067647", ask="#b54708", flag="#c0262d",
                  act_bg="#e8f7ef", ask_bg="#fff4e0", flag_bg="#fdecec", shadow="0 1px 2px rgba(16,24,40,.06)"),
    "dark": dict(bg="#0c0e13", surface="#14171e", soft="#1a1e27", line="#262b36", text="#eceef3", muted="#8c94a6",
                 accent="#8ab4ff", btn="#8ab4ff", btn_fg="#0b1220", accent_soft="#14233f", act="#4ade9d", ask="#fbbf24", flag="#ff7b86",
                 act_bg="#10281e", ask_bg="#2b2210", flag_bg="#2d1417", shadow="none"),
}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
:root {--bg:%(bg)s; --surface:%(surface)s; --soft:%(soft)s; --line:%(line)s; --text:%(text)s; --muted:%(muted)s;
  --accent:%(accent)s; --btn:%(btn)s; --btn-fg:%(btn_fg)s; --accent-soft:%(accent_soft)s; --act:%(act)s; --ask:%(ask)s; --flag:%(flag)s;
  --act-bg:%(act_bg)s; --ask-bg:%(ask_bg)s; --flag-bg:%(flag_bg)s; --shadow:%(shadow)s;}
html, body, .stApp, [data-testid="stApp"] {background:var(--bg) !important; color:var(--text);
  font-family:Inter,"Segoe UI",system-ui,sans-serif !important;}
[data-testid="stHeader"] {background:var(--bg) !important; border-bottom:1px solid var(--line);}
[data-testid="stAppDeployButton"], [data-testid="stMainMenu"], [data-testid="stStatusWidget"] {display:none !important;}
/* slim left navigation, numbered in demo order */
[data-testid="stSidebar"] {min-width:224px !important; max-width:224px !important; background:var(--surface) !important; border-right:1px solid var(--line);}
[data-testid="stSidebar"] > div:first-child {background:var(--surface) !important;}
[data-testid="stSidebarHeader"] {height:0 !important; min-height:0 !important; padding:0 !important; margin:0 !important;}
[data-testid="stSidebarCollapseButton"] {display:none !important;}
[data-testid="stSidebarUserContent"] {display:none;}
[data-testid="stSidebarContent"] {padding:0 !important;}
[data-testid="stSidebarNav"] {padding-top:0 !important; margin:0 !important; width:100%% !important;}
[data-testid="stSidebarNavItems"] {counter-reset:demo; padding:0 0 .4rem !important; max-height:none !important;}
[data-testid="stSidebarNav"]::before {content:"Exception Desk"; display:block; padding:1rem 1.2rem .1rem; font-weight:700; font-size:1rem; letter-spacing:-.01em; color:var(--text);}
[data-testid="stSidebarNav"]::after {content:"Simulated data"; display:block; padding:.4rem 1.2rem 1rem; font-size:.7rem; color:var(--muted);}
[data-testid="stNavSectionHeader"] {margin:.55rem 0 .1rem !important; padding:0 1.2rem !important; min-height:0 !important; pointer-events:none;}
[data-testid="stNavSectionHeader"], [data-testid="stNavSectionHeader"] * {font-size:.64rem !important; font-weight:700 !important; letter-spacing:.09em;
  text-transform:uppercase; color:var(--muted) !important;}
[data-testid="stNavSectionHeader"] [data-testid="stIconMaterial"] {display:none !important;}
[data-testid="stSidebarNavItems"] li {margin:0 !important; padding:0 !important; width:100%%;}
[data-testid="stSidebarNavItems"] > div {width:100%%;}
[data-testid="stSidebarNavLinkContainer"] {width:100%% !important;}
[data-testid="stSidebarNavLink"] [data-testid="stMarkdownContainer"] {max-width:none !important;}
[data-testid="stSidebarNavLink"] {border-radius:8px; margin:0 8px !important; width:calc(100%% - 16px) !important; box-sizing:border-box; padding:.26rem .65rem !important; min-height:0 !important; line-height:1.25 !important; counter-increment:demo;}
[data-testid="stSidebarNavLink"]::before {content:counter(demo); flex:0 0 auto; width:1.25rem; height:1.25rem; margin-right:.55rem; border-radius:50%%;
  display:inline-flex; align-items:center; justify-content:center; font-size:.66rem; font-weight:700; background:var(--soft); color:var(--muted);}
[data-testid="stSidebarNavItems"] > div:last-child [data-testid="stSidebarNavLink"]::before {content:"i"; font-style:italic; font-family:Georgia,serif;}
[data-testid="stSidebarNavLink"] span {color:var(--text) !important; font-weight:500; font-size:.88rem;}
[data-testid="stSidebarNavLink"]:hover {background:var(--soft) !important;}
[data-testid="stSidebarNavLink"][aria-current="page"] {background:var(--accent-soft) !important;}
[data-testid="stSidebarNavLink"][aria-current="page"]::before {background:var(--accent); color:#fff;}
[data-testid="stSidebarNavLink"][aria-current="page"] span {color:var(--accent) !important; font-weight:650;}
[data-testid="stSidebarNavSeparator"], [data-testid="stSidebarNavViewButton"] {display:none;}
[data-testid="stMainBlockContainer"], .block-container {max-width:1080px; padding:3.4rem 1.6rem 4rem !important;}
[data-testid="stToolbarActions"], [data-testid="stAppDeployButton"], [data-testid="stMainMenu"], [data-testid="stStatusWidget"], .stDeployButton, .viewerBadge_container__r5tak, [class*="viewerBadge"] {display:none !important;}
.st-key-brandbar {position:fixed; top:70px; right:22px; z-index:1000002; width:auto !important;}
div[data-testid="stVerticalBlock"] {gap:.85rem;}
.stApp p, .stApp li, .stApp label, .stApp span, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stCaptionContainer"] {color:var(--text);}
.stApp [data-testid="stCaptionContainer"], .stApp small {color:var(--muted) !important;}
h1 {font-size:1.7rem !important; font-weight:650 !important; letter-spacing:-.02em; padding:0 !important;}
h2, h3 {font-weight:600 !important; letter-spacing:-.01em;}
/* header nav links */
[data-testid="stHeader"] a, [data-testid="stHeader"] button, [data-testid="stHeader"] span {color:var(--muted) !important; font-weight:500;}
[data-testid="stHeader"] a[aria-current="page"], [data-testid="stHeader"] [aria-current="page"] * {color:var(--text) !important;}
/* buttons: solid, high contrast, same in every Streamlit version */
.stApp button[data-testid^="stBaseButton"], .stApp .stButton button {border-radius:10px; font-weight:600; padding:.55rem 1.1rem; box-shadow:var(--shadow);
  background:var(--surface) !important; border:1px solid var(--line) !important;}
.stApp button[data-testid^="stBaseButton"], .stApp button[data-testid^="stBaseButton"] *, .stApp .stButton button * {color:var(--text) !important; font-weight:600;}
.stApp button[data-testid="stBaseButton-primary"] {background:var(--btn) !important; border-color:var(--btn) !important;}
.stApp button[data-testid="stBaseButton-primary"], .stApp button[data-testid="stBaseButton-primary"] * {color:var(--btn-fg) !important;}
[data-testid="stPageLink"] a {display:flex; justify-content:space-between; align-items:center; width:100%%; padding:.55rem 1rem; border:1.5px solid var(--accent); border-radius:10px;
  background:var(--accent-soft); text-decoration:none !important; transition:filter .15s;}
[data-testid="stPageLink"] a, [data-testid="stPageLink"] a * {color:var(--accent) !important; font-weight:650 !important;}
[data-testid="stPageLink"] a:hover {filter:brightness(.96);}
[data-testid="stPageLink"] a::after {content:"→"; color:var(--accent); font-weight:700; font-size:1.05rem;}
[data-testid="stPageLink"], [data-testid="stPageLink"] > div, [data-testid="stElementContainer"]:has([data-testid="stPageLink"]) {width:100%% !important; margin-top:6px;}
.stApp button[data-testid^="stBaseButton"]:hover:not(:disabled) {filter:brightness(1.15);}
.stApp button[data-testid^="stBaseButton"] {min-height:44px; min-width:132px; white-space:nowrap; border-radius:12px !important; font-size:.98rem; letter-spacing:.01em;
  transition:transform .12s ease, box-shadow .12s ease, filter .12s ease;}
.stApp button[data-testid="stBaseButton-primary"] {box-shadow:0 4px 12px -2px rgba(29,78,216,.45);}
.stApp button[data-testid="stBaseButton-secondary"] {border:1.5px solid var(--line) !important;}
.stApp button[data-testid^="stBaseButton"]:hover:not(:disabled) {transform:translateY(-1px); filter:none;}
.stApp button[data-testid="stBaseButton-secondary"]:hover:not(:disabled) {border-color:var(--accent) !important;}
.stApp button[data-testid="stBaseButton-primary"]:hover:not(:disabled) {box-shadow:0 8px 18px -4px rgba(29,78,216,.55);}
.stApp button[data-testid^="stBaseButton"]:active:not(:disabled) {transform:translateY(0);}
.stApp button[data-testid^="stBaseButton"]:disabled {box-shadow:none !important; transform:none;}

.stApp button[data-testid^="stBaseButton"]:disabled {background:var(--soft) !important; border-color:var(--line) !important; cursor:not-allowed; opacity:1 !important;}
.stApp button[data-testid^="stBaseButton"]:disabled, .stApp button[data-testid^="stBaseButton"]:disabled * {color:var(--muted) !important;}
/* inputs */
.stApp [data-baseweb="input"], .stApp [data-baseweb="input"] > div, .stApp [data-baseweb="base-input"], .stApp [data-baseweb="select"] > div,
.stApp textarea, .stApp input {background-color:var(--surface) !important; border-color:var(--line) !important; color:var(--text) !important;}
.stApp [data-baseweb="input"] {border-radius:10px !important; border:1px solid var(--line) !important;}
.stApp [data-baseweb="input"] > div, .stApp [data-baseweb="base-input"] {border:none !important;}
.stApp input::placeholder {color:var(--muted) !important; -webkit-text-fill-color:var(--muted) !important; opacity:1;}
[data-testid="stButtonGroup"] button {background:var(--surface) !important; border:1px solid var(--line) !important;}
[data-testid="stButtonGroup"] button p {color:var(--muted) !important;}
[data-testid="stButtonGroup"] button[aria-checked="true"], [data-testid="stButtonGroup"] button[aria-pressed="true"], [data-testid="stButtonGroup"] button[data-testid*="Active"] {background:var(--accent-soft) !important; border-color:var(--accent) !important;}
[data-testid="stButtonGroup"] button[aria-checked="true"] p, [data-testid="stButtonGroup"] button[aria-pressed="true"] p, [data-testid="stButtonGroup"] button[data-testid*="Active"] p {color:var(--accent) !important;}
.ui-card.spaced {margin-bottom:16px;}
.ui-table.fixed {table-layout:fixed;}
.stApp [data-testid="stVerticalBlock"] {gap:.85rem;}
.stApp [data-testid="stCaptionContainer"] {margin-top:4px;}
.stApp .note {margin:0 0 4px;}
.stApp [data-testid="stExpander"] {margin-top:4px;}
.ui-table.compact th, .ui-table.compact td.r, .ui-table.compact td:last-child {white-space:nowrap;}
.ui-table.compact td, .ui-table.compact th {padding:7px 12px;}
input, textarea {color:var(--text) !important; -webkit-text-fill-color:var(--text) !important;}
[data-testid="stSegmentedControl"] button {background:var(--surface); border-color:var(--line); color:var(--muted);}
[data-testid="stSegmentedControl"] button[aria-checked="true"], [data-testid="stSegmentedControl"] button[kind*="Active"] {background:var(--accent-soft); color:var(--accent); border-color:var(--accent);}
[data-testid="stSegmentedControl"] p {color:inherit !important;}
[data-testid="stExpander"] {border:1px solid var(--line); border-radius:12px; background:var(--surface);}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * {color:var(--text) !important;}
[data-testid="stTabs"] button p {color:var(--muted) !important; font-weight:550;}
[data-testid="stTabs"] button[aria-selected="true"] p {color:var(--text) !important;}
[data-testid="stAlert"] {border-radius:12px;}
[data-testid="stToggle"] p {color:var(--muted) !important; font-size:.85rem;}
.stApp hr {border-color:var(--line);}
/* building blocks */
.ui-sub {color:var(--muted); font-size:.95rem; margin:.15rem 0 1.1rem;}
.ui-card {background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:18px 20px; box-shadow:var(--shadow);}
.ui-grid {display:grid; gap:14px; margin:0 0 14px;}
.ui-grid.g2 {grid-template-columns:1fr 1fr;} .ui-grid.g3 {grid-template-columns:repeat(3,1fr);}
.ui-grid.g4 {grid-template-columns:repeat(4,1fr);} .ui-grid.g5 {grid-template-columns:repeat(5,1fr);}
.ui-grid.g6 {grid-template-columns:repeat(6,1fr);}
@media (max-width:760px) {.ui-grid.g2,.ui-grid.g3,.ui-grid.g4,.ui-grid.g5,.ui-grid.g6 {grid-template-columns:1fr 1fr;}}
.kpi {background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:14px 16px; box-shadow:var(--shadow);}
.kpi .v {font-size:1.7rem; font-weight:650; letter-spacing:-.02em; line-height:1.15; white-space:nowrap; color:var(--text);}
.kpi .l {font-size:.78rem; color:var(--muted); margin-top:2px;}
.kpi .d {font-size:.78rem; margin-top:6px; color:var(--muted);}
.eyebrow {font-size:.74rem; font-weight:600; letter-spacing:.06em; text-transform:uppercase; color:var(--muted); margin-bottom:8px;}
.quote {background:var(--soft); border-radius:10px; padding:12px 14px; margin:8px 0 12px; line-height:1.5; color:var(--text);}
.quote .from {font-size:.8rem; color:var(--muted); margin-bottom:4px;}
.pill {white-space:nowrap; display:inline-block; padding:3px 11px; border-radius:99px; font-size:.78rem; font-weight:600;}
.pill.act {background:var(--act-bg); color:var(--act);} .pill.ask {background:var(--ask-bg); color:var(--ask);}
.pill.flag {background:var(--flag-bg); color:var(--flag);} .pill.mute {background:var(--soft); color:var(--muted);}
.pill.accent {background:var(--accent-soft); color:var(--accent);}
.chip {display:inline-block; white-space:nowrap; margin:2px 4px 2px 0; padding:2px 9px; border-radius:8px; font-size:.78rem; background:var(--soft); color:var(--muted);}
.facts {display:flex; gap:22px; margin-top:6px;} .facts div {font-size:.78rem; color:var(--muted);} .facts b {display:block; font-size:1rem; color:var(--text); font-weight:600;}
.accent-bar {border-left:4px solid var(--line);} .accent-bar.act {border-left-color:var(--act);}
.accent-bar.ask {border-left-color:var(--ask);} .accent-bar.flag {border-left-color:var(--flag);}
.note {font-size:.85rem; padding:8px 12px; border-radius:10px; margin-top:10px;}
.note.shield {background:var(--soft); color:var(--muted);} .note.good {background:var(--act-bg); color:var(--act);}
.note.bad {background:var(--flag-bg); color:var(--flag);} .note.warn {background:var(--ask-bg); color:var(--ask);}
.ui-table {width:100%%; border-collapse:separate; border-spacing:0; font-size:.9rem; background:var(--surface);
  border:1px solid var(--line); border-radius:12px; overflow:hidden;}
.ui-table th {text-align:left; font-weight:600; font-size:.76rem; letter-spacing:.04em; text-transform:uppercase; color:var(--muted);
  background:var(--soft); padding:10px 14px;}
.ui-table td, .ui-table tr {background:transparent !important;}
.ui-table td {padding:11px 14px; border-top:1px solid var(--line); color:var(--text); vertical-align:middle;}
.ui-table td.r, .ui-table th.r {text-align:right; font-variant-numeric:tabular-nums;}
.bar-row {display:grid; grid-template-columns:240px 1fr 64px; gap:12px; align-items:center; margin:9px 0; font-size:.9rem;}
.bar-row .track {background:var(--soft); border-radius:99px; height:10px; overflow:hidden;}
.bar-row .fill {height:100%%; border-radius:99px; background:var(--muted); opacity:.55;}
.bar-row .fill.hi {background:var(--accent); opacity:1;} .bar-row .val {text-align:right; font-variant-numeric:tabular-nums; color:var(--text);}
.step {display:flex; gap:10px; align-items:center; font-size:.9rem; color:var(--muted);}
.step .n {width:22px; height:22px; border-radius:99px; background:var(--accent-soft); color:var(--accent); font-weight:700; font-size:.78rem;
  display:inline-flex; align-items:center; justify-content:center;}
/* cards made from Streamlit containers: st.container(key="card_...") */
[class*="st-key-card"] {background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:18px 20px 8px; box-shadow:var(--shadow);}
.sec {font-size:1.15rem; font-weight:650; margin:22px 0 10px; color:var(--text);}
.hero {border-radius:16px; padding:20px 22px; border:1px solid var(--line); background:var(--surface); box-shadow:var(--shadow);}
.hero .v {font-size:2.6rem; font-weight:700; letter-spacing:-.03em; line-height:1.05;}
.hero .v.long {font-size:1.9rem;}
.hero .l {font-size:.85rem; color:var(--muted); margin-top:4px;}
.hero.act {background:var(--act-bg); border-color:transparent;} .hero.act .v {color:var(--act);}
.hero.ask {background:var(--ask-bg); border-color:transparent;} .hero.ask .v {color:var(--ask);}
.hero.flag {background:var(--flag-bg); border-color:transparent;} .hero.flag .v {color:var(--flag);}
.hero.accent {background:var(--accent-soft); border-color:transparent;} .hero.accent .v {color:var(--accent);}
.flow {display:flex; align-items:stretch; gap:0; flex-wrap:nowrap;}
.flow .node {flex:1; background:var(--surface); border:1px solid var(--line); border-radius:12px; padding:12px 12px; font-size:.86rem; line-height:1.35;
  color:var(--text); box-shadow:var(--shadow); display:flex; flex-direction:column; justify-content:center; min-height:74px;}
.flow .node .t {font-weight:650;} .flow .node .s {color:var(--muted); font-size:.76rem; margin-top:3px;}
.flow .node.dim {background:var(--soft); box-shadow:none;}
.flow .node.code {border-color:var(--accent); background:var(--accent-soft);} .flow .node.code .t {color:var(--accent);}
.flow .arrow {display:flex; align-items:center; justify-content:center; width:26px; flex:0 0 26px; color:var(--muted); font-weight:700;}
.split {display:grid; gap:10px;}
.split .out {border-radius:12px; padding:10px 12px; font-size:.84rem; line-height:1.35;}
.split .out b {display:block; font-size:.92rem;}
.split .out.act {background:var(--act-bg); color:var(--act);} .split .out.ask {background:var(--ask-bg); color:var(--ask);}
.split .out.flag {background:var(--flag-bg); color:var(--flag);}
.tl {display:grid; grid-template-columns:repeat(4,1fr); gap:0; margin:4px 0 6px;}
.tl .st {position:relative; padding:0 10px 0 0;}
.tl .dot {width:14px; height:14px; border-radius:99px; background:var(--line); position:relative; z-index:1;}
.tl .st:not(:last-child)::before {content:""; position:absolute; top:6px; left:14px; right:0; height:2px; background:var(--line);}
.tl .dot.act {background:var(--act);} .tl .dot.ask {background:var(--ask);} .tl .dot.flag {background:var(--flag);} .tl .dot.accent {background:var(--accent);}
.tl .t {font-weight:650; font-size:.88rem; margin-top:8px; color:var(--text);} .tl .s {font-size:.78rem; color:var(--muted); margin-top:2px; line-height:1.4;}
.fade {animation:fade .35s ease;} @keyframes fade {from {opacity:0; transform:translateY(4px)} to {opacity:1; transform:none}}
.pulse {animation:pulse 1.1s infinite;} @keyframes pulse {0%%{opacity:.4} 50%%{opacity:1} 100%%{opacity:.4}}
</style>
"""


def esc(value):
    return html.escape(str(value))


def is_dark():
    return bool(st.session_state.get("theme_dark", False))


def apply():
    """Inject the colors for the current mode. Call once per run, before any content."""
    st.markdown(CSS % TOKENS["dark" if is_dark() else "light"], unsafe_allow_html=True)


def brand_bar():
    """Light/dark switch, pinned to the top-right of the header on every page."""
    with st.container(key="brandbar"):
        st.toggle("Dark mode", key="theme_dark")


def page_setup():
    """For pages that can also run alone (not inside the dashboard)."""
    if not st.session_state.get("_hosted"):
        apply()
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
