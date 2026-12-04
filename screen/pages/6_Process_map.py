from dashboard import ui
import streamlit as st


def node(title, sub="", kind=""):
    return f'<div class="node {kind}"><div class="t">{ui.esc(title)}</div>' + (f'<div class="s">{ui.esc(sub)}</div>' if sub else "") + "</div>"


def flow(nodes):
    return '<div class="flow">' + '<div class="arrow">→</div>'.join(nodes) + "</div>"


ui.page_setup()
ui.title("Process map", "How one supplier message travels, before and after the desk.")
ui.intro("A supplier problem used to go through one planner, by phone and email. With the desk, code does the routine work, "
         "an AI agent reads the messy exceptions, and code checks every AI answer before anything happens.",
         legend=[(("act", "Act"), "small and safe: settled alone"), (("ask", "Ask"), "bigger: a person approves"),
                 (("flag", "Flag"), "suspicious: a person investigates")])

ui.section("Before: one planner, phone and email")
st.markdown(flow([node("Supplier calls or emails", "late truck, bad batch", "dim"), node("Planner reads it", "", "dim"),
                  node("Checks stock and prices", "in a spreadsheet", "dim"), node("Rings other suppliers", "", "dim"),
                  node("Decides and orders", "own judgement", "dim"), node("Notes it somewhere", "if at all", "dim")]),
            unsafe_allow_html=True)
st.markdown('<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px">'
            '<span class="pill flag">Slow: food spoils while people call around</span>'
            '<span class="pill flag">Inconsistent: each planner has own rules</span>'
            '<span class="pill flag">No audit trail: the reason is lost</span></div>', unsafe_allow_html=True)

ui.section("After: the exception desk")
left, right = st.columns([3.1, 1], gap="small", vertical_alignment="center")
left.markdown(flow([node("Supplier message", "arrives as an event"), node("Routine rule", "or the AI agent for exceptions"),
                    node("Written policy", "the AI must cite its clauses"), node("Code guardrails", "hard limits, checked every time", "code")]),
              unsafe_allow_html=True)
right.markdown('<div class="split">'
               '<div class="out act"><b>Act</b>under Rs 50,000, approved supplier</div>'
               '<div class="out ask"><b>Ask</b>a person approves first</div>'
               '<div class="out flag"><b>Flag</b>nothing is ordered</div></div>', unsafe_allow_html=True)
st.markdown('<div class="note good" style="margin-top:14px">Every decision is logged with its reason and policy clauses, '
            'and every human approval is saved with who, when and why.</div>', unsafe_allow_html=True)

ui.section("What changes")
st.markdown(ui.grid([ui.kpi("Routine work", "Code", "accent", "Fixed rules handle the easy cases. No AI needed."),
                     ui.kpi("Messy exceptions", "AI agent", "accent", "Reads the message and the policy, then proposes."),
                     ui.kpi("Risk", "People", "accent", "Anything big or odd waits for a named person.")], 3), unsafe_allow_html=True)
st.caption("A picture of the design. All data in this project is synthetic.")
