from dashboard import ui
import streamlit as st

BEFORE = """
digraph {
  rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded", fontsize=12]; edge [fontsize=10];
  A [label="Supplier calls\\nor emails"]; B [label="Planner reads it"]; C [label="Planner checks\\nstock and prices"];
  D [label="Planner rings\\nother suppliers"]; E [label="Planner decides\\nand places order"]; F [label="Notes in a\\nspreadsheet"];
  A -> B -> C -> D -> E -> F;
}
"""
AFTER = """
digraph {
  rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded", fontsize=12]; edge [fontsize=10];
  A [label="Event\\n(supplier message)"]; B [label="Routine rule\\nor AI agent"]; C [label="Code guardrails"];
  D [label="Act, ask\\nor flag"]; E [label="Decision log"]; F [label="Approval screen"];
  A -> B -> C -> D -> E -> F;
  D -> F [style=dashed, label="ask / flag"];
}
"""

ui.page_setup()
ui.title("Process map", "How a supplier message travels, before and after the desk.")
st.markdown('<div class="note warn">Sample data, not results. This is a picture of the design.</div>', unsafe_allow_html=True)

st.markdown('<div style="font-size:1.15rem;font-weight:650;margin:14px 0 6px">Before: phone, email and manual work</div>', unsafe_allow_html=True)
st.graphviz_chart(BEFORE, width="stretch")
st.markdown('<div style="font-size:1.15rem;font-weight:650;margin:14px 0 6px">After: the exception desk</div>', unsafe_allow_html=True)
st.graphviz_chart(AFTER, width="stretch")
st.markdown(ui.grid([ui.kpi("Small and safe", "Act", "act", "The desk handles it alone."),
                     ui.kpi("Bigger or unclear", "Ask", "ask", "A person approves it."),
                     ui.kpi("Suspicious", "Flag", "flag", "A person investigates.")], 3), unsafe_allow_html=True)
