"""Checks your 8 cases. Run:  python check_cases.py   (needs only Python, nothing to install)"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from contracts.validate import load_json, validate_case_set  # noqa: E402

COUNTS = {"delay": 1, "rejected_batch": 1, "price_change": 2, "off_list_supplier": 2, "suspicious_message": 2}
events_file, answers_file = HERE / "out" / "heldback_events.json", HERE / "out" / "heldback_answers.json"

for f in (events_file, answers_file):
    if not f.is_file():
        print(f"FAIL: file not found: {f.name} (it must be inside the 'out' folder)")
        sys.exit(1)
try:
    errors = validate_case_set(events_file, answers_file, "H", COUNTS)
except (json.JSONDecodeError, KeyError, TypeError) as err:
    print(f"FAIL: a file is not valid JSON or a field is missing ({type(err).__name__}: {err}).")
    sys.exit(1)

if errors:
    print("FAIL. Fix these, then run again:")
    for e in errors:
        print("  -", e)
    sys.exit(1)

events = {e["case_id"]: e for e in load_json(events_file)}
print("PASS. Format and hard limits are fine. Now READ this table and check each row with your own eyes:\n")
print(f"{'Case':5} {'Type':20} {'Decision':8} {'Action':11} {'Supplier':8} {'Qty':>6}")
for a in sorted(load_json(answers_file), key=lambda x: x["case_id"]):
    print(f"{a['case_id']:5} {a['type']:20} {a['decision']:8} {a['action']:11} {str(a['supplier_id']):8} {str(a['qty']):>6}")
print("\nPASS only means the FORMAT is right. It does not prove the answers are right.")
print("Now send out/heldback_events.json and out/heldback_answers.json to Meghna.")
