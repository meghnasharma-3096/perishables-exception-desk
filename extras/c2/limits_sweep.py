"""Sweep approval limits over sample decisions without calling any model."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SAMPLE_LOG = ROOT / "data" / "samples" / "decisions.jsonl"
LIMITS = (25000, 50000, 100000)


def load_latest_decisions(path: Path) -> list[dict]:
    """Load JSONL decision records, keeping the last entry per case_id."""
    by_case: dict[str, dict] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        by_case[record["case_id"]] = record
    return list(by_case.values())


def decision_under_limit(record: dict, limit_inr: int) -> str:
    """Return act, ask, or flag for a decision record at the given approval limit."""
    if record["decision"] == "flag":
        return "flag"
    if record["action"] == "wait":
        return "act"
    if record["decision"] == "ask" and "P10" not in record.get("cited_clauses", []):
        return "ask"
    order_value = record.get("order_value") or 0
    return "ask" if order_value >= limit_inr else "act"


def main() -> None:
    records = load_latest_decisions(SAMPLE_LOG)
    print(f"Sample log: {SAMPLE_LOG.relative_to(ROOT)} ({len(records)} cases)\n")
    print(f"{'Limit (INR)':>12}  {'act':>4}  {'ask':>4}  {'flag':>4}")
    for limit in LIMITS:
        counts = {"act": 0, "ask": 0, "flag": 0}
        for rec in records:
            counts[decision_under_limit(rec, limit)] += 1
        print(f"{limit:>12,}  {counts['act']:>4}  {counts['ask']:>4}  {counts['flag']:>4}")


if __name__ == "__main__":
    main()
