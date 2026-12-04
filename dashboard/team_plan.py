"""Who is who, what each core module means in plain words, and what has been built. Statuses come from files in the repo."""

PEOPLE = {
    "C1": ("Meghna", "Project lead. Built the core system and the demo"),
    "C2": ("Shubhro", "Wrote the hidden test cases and the stress tests"),
    "C3": ("Chaitanya", "Built the six extra pages"),
    "W": ("Mayuri and Karishma", "Slides and admin"),
}

MODULE_PLAIN = {
    "M0": ("The rulebook and sample data", "The written policy and the example data everything else uses."),
    "M1": ("Order and supplier lookup", "Lets the system look up orders, stock and policy rules."),
    "M2": ("12 practice messages", "Twelve pretend supplier messages, with the correct answer for each."),
    "M3": ("The AI agent and its safety checks", "The AI that reads a message and decides, plus the code that stops it doing anything unsafe."),
    "M4": ("Simple-rules comparison", "A plain rules program with no AI, used as a fair comparison."),
    "M5": ("The marker", "Compares each decision with the correct answer and gives a score."),
    "M6": ("Routine restocking rule", "Handles normal low-stock orders without any AI."),
    "M7": ("The whole flow, joined up", "Normal orders go to the rule, problems go to the AI, everything is logged."),
    "M8": ("8 hidden test cases", "Eight new messages the AI has never seen, used for the final fair test."),
    "M9": ("The final scored test", "Runs the AI on the hidden cases and records the score."),
    "M10": ("Approval screen", "Where a person approves, rejects or investigates."),
    "M11": ("Screen joined to the flow", "The approval screen reading the real decisions."),
}

# (name, plain description, owner code, files that must exist for it to count as done)
EXTRAS = [
    ("Control Room demo", "Replays the AI's real decisions, or runs the AI live.", "C1", ["dashboard/control_room.py", "data/recordings/practice_run.jsonl"]),
    ("Demand forecasting with a neural network", "Compares a neural network with simple methods at predicting demand.", "C1", ["data/analysis/forecast_results.json"]),
    ("30-run simulation", "Simulates 30 periods to compare the AI desk with phone and email.", "C1", ["data/analysis/simulation_results.json"]),
    ("Consistency test", "Runs the AI five times per message to check it stays consistent.", "C1", ["score/results/repeat_runs.json"]),
    ("Light and dark design", "One consistent look with a light and dark switch.", "C1", ["dashboard/ui.py"]),
    ("Stress-test cases", "Eight tricky edge cases that sit right on the policy limits.", "C2", ["extras/c2/stress_events.json", "extras/c2/stress_answers.json"]),
    ("Trick-email pack", "Six emails that try to fool the AI. It should refuse every one.", "C2", ["extras/c2/injection_events.json"]),
    ("Spending-limit comparison", "Shows what changes if the approval limit were Rs 25,000, 50,000 or 1,00,000.", "C2", ["extras/c2/limits_sweep.py"]),
    ("Audit trail page", "Look up any case and see exactly what happened and who approved.", "C3", ["screen/pages/1_Audit_trail.py"]),
    ("Cost and speed page", "What each AI decision costs.", "C3", ["screen/pages/2_Cost_and_speed.py"]),
    ("Savings calculator", "Estimate the monthly saving with adjustable assumptions.", "C3", ["screen/pages/3_ROI_calculator.py"]),
    ("Try-it-yourself page", "Type a supplier message and see what the simple rules would do.", "C3", ["screen/pages/4_What_if.py"]),
    ("Case library", "Browse all 12 practice cases with the correct and actual answers.", "C3", ["screen/pages/5_Case_library.py"]),
    ("Process map", "A picture of how work flows before and after the AI desk.", "C3", ["screen/pages/6_Process_map.py"]),
]

# Who is doing what, for the Team tab: (owner code, [(task, due)])
DUE = {
    "C1": [("Core system, safety checks and the demo", "Done"), ("Freeze the AI so the final test is fair (Thu 6 pm)", "Done"),
           ("Run the final scored test: 8 of 8, 0 unsafe", "Done"), ("Results into the slides", "Done"),
           ("Review and merge everyone's work", "Done"), ("Present the demo", "Fri 4 pm")],
    "C2": [("Write the 8 hidden test cases", "Done"), ("Stress-test cases, trick emails, spending-limit comparison", "Done")],
    "C3": [("Build six extra pages", "Done")],
    "W": [("Make the slides from the outline", "Done"), ("Handle submissions and deadlines", "Ongoing")],
}
