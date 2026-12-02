"""Approval screen logic (M10): load decisions, find cases waiting for a person, record the person's action."""
import json
from datetime import datetime
from pathlib import Path

HUMAN_ACTIONS = ("approve", "reject", "investigated")


def _read_lines(path):
    path = Path(path)
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue  # a half-written line must not crash the screen
    return rows


def load_decisions(path):
    """All decisions in file order. If a case appears twice, the last line wins."""
    latest = {}
    for row in _read_lines(path):
        if isinstance(row, dict) and "case_id" in row:
            latest[row["case_id"]] = row  # keeps the first position, takes the last value
    return list(latest.values())


def load_approvals(path):
    return [row for row in _read_lines(path) if isinstance(row, dict) and "case_id" in row]


def pending(decisions, approvals):
    """Ask and flag cases that have no approval record yet."""
    handled = {a["case_id"] for a in approvals}
    return [d for d in decisions if d.get("decision") in ("ask", "flag") and d["case_id"] not in handled]


def record_approval(path, case_id, human_action, approver, note=""):
    if human_action not in HUMAN_ACTIONS:
        raise ValueError(f"human_action must be one of {HUMAN_ACTIONS}")
    if not str(approver or "").strip():
        raise ValueError("approver name is required")
    if not str(case_id or "").strip():
        raise ValueError("case_id is required")
    record = {"case_id": case_id, "human_action": human_action, "approver": str(approver).strip(),
              "note": note or "", "timestamp": datetime.now().replace(microsecond=0).isoformat()}
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    return record
