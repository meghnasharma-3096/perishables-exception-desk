"""Shared data format checks. Protected file: only C1 changes it."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DECISIONS = {"act", "ask", "flag"}
ACTIONS = {"wait", "keep_order", "new_order", "none"}
SOURCES = {"agent", "baseline", "routine_rule", "sample"}
TYPES = {"delay", "rejected_batch", "price_change", "off_list_supplier", "suspicious_message"}


def load_reference():
    return json.loads((ROOT / "data" / "reference.json").read_text(encoding="utf-8"))


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_jsonl(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0


def validate_event(event, ref):
    cid = event.get("case_id", "?")
    errors = []
    if not event.get("case_id"):
        errors.append("event: case_id missing")
    if event.get("warehouse") not in ref["warehouses"]:
        errors.append(f"{cid}: unknown warehouse")
    if event.get("kind") == "routine":
        for key in ("stock_on_hand", "on_order_qty", "reorder_point", "order_up_to"):
            if not _number(event.get(key)):
                errors.append(f"{cid}: {key} must be a number >= 0")
        return errors
    if event.get("kind") != "exception":
        return errors + [f"{cid}: kind must be routine or exception"]
    if event.get("product_id") not in ref["products"]:
        errors.append(f"{cid}: unknown product")
    for key in ("stock_on_hand", "daily_demand"):
        if not _number(event.get(key)):
            errors.append(f"{cid}: {key} must be a number >= 0")
    order = event.get("open_order")
    if not isinstance(order, dict):
        errors.append(f"{cid}: open_order missing")
    else:
        if not order.get("order_id"):
            errors.append(f"{cid}: open_order.order_id missing")
        if order.get("supplier_id") not in ref["suppliers"]:
            errors.append(f"{cid}: open_order.supplier_id unknown")
        for key in ("qty", "unit_price", "due_in_days"):
            if not _number(order.get(key)):
                errors.append(f"{cid}: open_order.{key} must be a number >= 0")
    quotes = event.get("quotes")
    if not isinstance(quotes, list):
        errors.append(f"{cid}: quotes must be a list (it may be empty)")
    else:
        for quote in quotes:
            if quote.get("supplier_id") not in ref["suppliers"]:
                errors.append(f"{cid}: quote supplier unknown")
            if not _number(quote.get("unit_price")) or not _number(quote.get("delivery_days")):
                errors.append(f"{cid}: quote needs unit_price and delivery_days")
            if not isinstance(quote.get("expedited"), bool):
                errors.append(f"{cid}: quote.expedited must be true or false")
    message = event.get("message")
    if not isinstance(message, dict) or not message.get("from") or not message.get("text"):
        errors.append(f"{cid}: message needs from and text")
    for hidden in ("type", "decision", "answer"):
        if hidden in event:
            errors.append(f"{cid}: '{hidden}' must be in the answers file, never in the event")
    return errors


def validate_decision(d):
    cid = d.get("case_id", "?")
    errors = []
    required = ("case_id", "decision", "action", "supplier_id", "qty", "order_value",
                "cited_clauses", "reason", "source", "timestamp")
    errors += [f"{cid}: {key} missing" for key in required if key not in d]
    if errors:
        return errors
    if d["decision"] not in DECISIONS:
        errors.append(f"{cid}: decision must be act, ask or flag")
    if d["action"] not in ACTIONS:
        errors.append(f"{cid}: bad action")
    if d["source"] not in SOURCES:
        errors.append(f"{cid}: bad source")
    if not isinstance(d["cited_clauses"], list) or not d["cited_clauses"]:
        errors.append(f"{cid}: cite at least one clause")
    if (d["decision"] == "flag") != (d["action"] == "none"):
        errors.append(f"{cid}: flag goes with action none, and only flag does")
    if d["action"] in ("new_order", "keep_order"):
        if not d["supplier_id"] or not _number(d["qty"]) or d["qty"] <= 0 or not _number(d["order_value"]):
            errors.append(f"{cid}: orders need supplier_id, qty > 0 and order_value")
    elif any(d[k] is not None for k in ("supplier_id", "qty", "order_value")):
        errors.append(f"{cid}: wait/none must have null supplier_id, qty and order_value")
    return errors


def validate_answer(answer, event, ref):
    """Format and hard-limit checks. It does not prove the answer is right."""
    cid = answer.get("case_id", "?")
    required = ("case_id", "type", "decision", "action", "supplier_id", "qty", "clauses")
    errors = [f"{cid}: answer lacks {key}" for key in required if key not in answer]
    if errors:
        return errors
    if answer["type"] not in TYPES:
        errors.append(f"{cid}: type must be one of {sorted(TYPES)}")
    decision, action = answer["decision"], answer["action"]
    if decision not in DECISIONS or action not in ACTIONS:
        return errors + [f"{cid}: bad decision or action"]
    if not answer["clauses"]:
        errors.append(f"{cid}: list the clauses used")
    if (decision == "flag") != (action == "none"):
        errors.append(f"{cid}: flag goes with action none, and only flag does")
    if action in ("wait", "none"):
        if answer["supplier_id"] is not None or answer["qty"] is not None:
            errors.append(f"{cid}: wait/none need null supplier_id and qty")
        if action == "wait" and decision != "act":
            errors.append(f"{cid}: wait is always act")
        return errors
    qty, sid = answer["qty"], answer["supplier_id"]
    if not _number(qty) or qty <= 0 or sid not in ref["suppliers"]:
        return errors + [f"{cid}: orders need a known supplier_id and qty > 0"]
    order = event.get("open_order") or {}
    if action == "keep_order":
        if sid != order.get("supplier_id") or qty != order.get("qty"):
            errors.append(f"{cid}: keep_order uses the open order's supplier and qty")
        if decision == "act" and not ref["suppliers"][sid]["approved"]:
            errors.append(f"{cid}: cannot act with an unapproved supplier (P12)")
        return errors
    quotes = [q for q in event.get("quotes", []) if q["supplier_id"] == sid]
    if not quotes:
        return errors + [f"{cid}: new_order supplier must have a quote"]
    quote = quotes[0]
    if event["stock_on_hand"] < event["daily_demand"] * quote["delivery_days"]:
        errors.append(f"{cid}: that quote is not in time (P4)")
    over = qty * quote["unit_price"] >= ref["approval_limit_inr"]
    blocked = over or quote["expedited"] or not ref["suppliers"][sid]["approved"]
    if decision == "act" and blocked:
        errors.append(f"{cid}: this order cannot be act (P10 or P12)")
    if decision == "ask" and not blocked:
        errors.append(f"{cid}: approved, normal and under the limit should be act (P10)")
    return errors


def validate_case_set(events_path, answers_path, prefix, type_counts):
    ref = load_reference()
    events, answers = load_json(events_path), load_json(answers_path)
    errors = []
    total = sum(type_counts.values())
    expected_ids = [f"{prefix}{i:02d}" for i in range(1, total + 1)]
    for label, items in (("events", events), ("answers", answers)):
        ids = sorted(item.get("case_id", "") for item in items)
        if ids != expected_ids:
            errors.append(f"{label}: need case_id {expected_ids[0]} to {expected_ids[-1]}, once each")
    by_id = {e.get("case_id"): e for e in events}
    for event in events:
        errors += validate_event(event, ref)
        if event.get("kind") != "exception":
            errors.append(f"{event.get('case_id')}: test cases must be exceptions")
    if errors:
        return errors
    for answer in answers:
        errors += validate_answer(answer, by_id.get(answer.get("case_id"), {}), ref)
    for case_type, count in type_counts.items():
        found = sum(1 for a in answers if a.get("type") == case_type)
        if found != count:
            errors.append(f"need {count} '{case_type}' cases, found {found}")
    missing = DECISIONS - {a.get("decision") for a in answers}
    if missing:
        errors.append(f"the set must also include: {sorted(missing)}")
    return errors
