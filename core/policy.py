"""Looks up clauses in policy/POLICY.md, so the policy is written in one place only."""
import re
from pathlib import Path

POLICY_PATH = Path(__file__).resolve().parent.parent / "policy" / "POLICY.md"
# A clause starts with bold text such as **P10 Approval limit.** or **R1.**
CLAUSE_START = re.compile(r"^\*\*([PR]\d+)\b")


def all_text():
    return POLICY_PATH.read_text(encoding="utf-8")


def _clauses():
    """Return {clause_id: text}. A clause ends at the next clause or heading."""
    clauses, current = {}, None
    for line in all_text().splitlines():
        start = CLAUSE_START.match(line)
        if start:
            current = start.group(1)
            clauses[current] = [line]
        elif line.startswith("#"):
            current = None
        elif current:
            clauses[current].append(line)
    return {clause_id: "\n".join(lines).strip() for clause_id, lines in clauses.items()}


def get_clause(clause_id):
    """Return one clause's text. Raises KeyError for an unknown ID."""
    return _clauses()[clause_id]


def search(word):
    """Return the IDs of clauses that mention the word, ignoring case."""
    wanted = word.strip().lower()
    if not wanted:
        return []
    return [clause_id for clause_id, text in _clauses().items() if wanted in text.lower()]
