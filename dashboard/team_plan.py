"""Who does what. Static plan for the team page. Module ticks come from check.py via the caller."""

# (person, role, [(task, due, module id or None)])
PLAN = [
    ("Meghna", "C1 · core, agent, scoring, demo", [
        ("Core, agent, guardrails, baseline, scorer, Control Room", "Done", None),
        ("Full flow (needs C2's routine rule)", "Thu 6 pm", "M7"),
        ("Scored run with Haiku and Sonnet, backup recording", "Thu night", "M9"),
        ("Merge the approval screen (needs C3)", "Fri noon", "M11"),
        ("Demo script (5 minutes, 3 cases)", "Thu noon", None),
        ("Speaking script and Q&A prep", "Fri noon", None),
        ("Merge every pull request; freeze the agent after Thu 6 pm", "Ongoing", None),
    ]),
    ("C2", "Routine rule, held-back cases, analysis", [
        ("Routine-order rule", "Thu noon", "M6"),
        ("8 held-back cases H01-H08, answers decided by hand", "Thu 4 pm to W, push at 6 pm", "M8"),
        ("Stress cases S01-S08", "Fri 9 am", None),
        ("Injection pack (6 tricky emails)", "Fri 9 am", None),
        ("Haiku-vs-Sonnet comparison table", "Fri 9 am", None),
        ("Failure analysis after the scored run", "Fri 9 am", None),
        ("Limits sweep: Rs 25k, 50k, 1 lakh (stretch 3)", "Fri 9 am", None),
        ("Repeat runs and citation checks (stretch 5)", "Fri 9 am", None),
    ]),
    ("C3", "Approval screen and other screens", [
        ("Approval screen", "Fri 9 am", "M10"),
        ("Audit trail page", "Fri 9 am", None),
        ("Cost and speed page", "Fri 9 am", None),
        ("Supplier scorecard", "Fri 9 am", None),
        ("Log path analysis (stretch 4)", "Fri 9 am", None),
    ]),
    ("W", "Slides, report, admin", [
        ("Slides (12 minutes: problem 2, design 2, demo 5, results 2, governance 1)", "Fri noon", None),
        ("Check C2's held-back answers without sending them to Meghna", "Thu 4-6 pm", None),
        ("Report, 3,500 words maximum, with governance tables", "15 days after Session 20", None),
        ("Team admin: deadlines, submissions, who did what", "Ongoing", None),
    ]),
]
