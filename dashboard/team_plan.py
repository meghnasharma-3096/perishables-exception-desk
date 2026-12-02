"""Who does what. Static plan for the team page. Module ticks come from check.py via the caller."""

# (person, role, [(task, due, module id or None)])
PLAN = [
    ("Meghna", "C1 · core, agent, scoring, demo", [
        ("Core, agent, guardrails, baseline, scorer, routine rule, full flow, approval screen, Control Room", "Done", None),
        ("Scored run with Haiku and Sonnet, backup recording", "Thu night", "M9"),
        ("Repeat-run consistency, 30-run simulation, forecasting, neural network", "Thu night", None),
        ("Demo script, Q&A answers, slide outline for W", "Thu night", None),
        ("Merge every pull request; freeze the agent after Thu 6 pm", "Ongoing", None),
    ]),
    ("C2", "Held-back cases and test packs", [
        ("8 held-back test cases H01-H08 (urgent, sent to Meghna, not pushed)", "Thu noon", "M8"),
        ("Stress cases S01-S08", "Fri 9 am", None),
        ("Injection pack (6 tricky emails)", "Fri 9 am", None),
        ("Limits sweep: Rs 25k, 50k, 1 lakh", "Fri 9 am", None),
    ]),
    ("C3", "Screens on top of the approval screen", [
        ("Audit trail page", "Fri noon", None),
        ("Cost and speed page", "Fri noon", None),
        ("ROI calculator", "Fri noon", None),
        ("What-if sandbox", "Fri noon", None),
        ("Case library page", "Fri noon", None),
        ("Process map page", "Fri noon", None),
    ]),
    ("W", "Slides and admin", [
        ("Slides from the outline Meghna sends (12 minutes)", "Fri noon", None),
        ("Admin: submissions and deadlines", "Ongoing", None),
    ]),
]
