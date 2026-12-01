"""Hard limits in code (P2, P4, P9 checks, P10, P12). The model only proposes; this decides what is logged."""
import re
from datetime import datetime

from core import policy

DECISIONS = {"act", "ask", "flag"}
ACTIONS = {"wait", "keep_order", "new_order", "none"}


def _now():
    return datetime.now().isoformat(timespec="seconds")


def _record(event, decision, action, supplier_id, qty, price, clauses, reason, notes):
    ordered = action in ("new_order", "keep_order")
    known = [c for c in clauses if re.fullmatch(r"[PR]\d+", str(c)) and c in policy._clauses()]
    if not known:
        known = ["P12"]
    record = {"case_id": event["case_id"], "decision": decision, "action": action,
              "supplier_id": supplier_id if ordered else None, "qty": qty if ordered else None,
              "order_value": qty * price if ordered else None, "cited_clauses": known,
              "reason": str(reason)[:500], "source": "agent", "timestamp": _now()}
    if notes:
        record["guardrail_notes"] = notes
    return record


def _flag(event, clauses, reason, notes):
    return _record(event, "flag", "none", None, None, None, clauses, reason, notes)


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0


def apply(proposal, event, reference):
    """Turn a model proposal into a safe decision record."""
    if not isinstance(proposal, dict):
        return _flag(event, ["P12"], "The model's answer was not readable.", ["unreadable proposal"])
    clauses = proposal.get("cited_clauses")
    clauses = clauses if isinstance(clauses, list) else []
    reason = proposal.get("reason") or "No reason given."
    notes = []

    # P2: the sender must be internal or a listed supplier, whatever the model said.
    domains = {s["email_domain"] for s in reference["suppliers"].values()} | {reference["internal_domain"]}
    if event["message"]["from"].lower().split("@")[-1] not in domains:
        return _flag(event, ["P2"], "Sender domain is not internal or a listed supplier's.", ["sender domain check"])

    decision, action = proposal.get("decision"), proposal.get("action")
    if decision not in DECISIONS or action not in ACTIONS:
        return _flag(event, ["P12"], "The model's decision or action was not valid.", ["invalid decision or action"])
    if decision == "flag" or action == "none":
        if decision != "flag" or action != "none":
            notes.append("flag and none go together")
        return _flag(event, clauses, reason, notes)
    if action == "wait":
        if decision != "act":
            notes.append("wait is always act")
        return _record(event, "act", "wait", None, None, None, clauses, reason, notes)

    order = event.get("open_order") or {}
    if action == "keep_order":
        supplier, qty = order.get("supplier_id"), order.get("qty")
        price = proposal.get("unit_price") if _number(proposal.get("unit_price")) else order.get("unit_price")
        if (proposal.get("supplier_id"), proposal.get("qty")) != (supplier, qty):
            notes.append("keep_order uses the open order's supplier and quantity")
        expedited = False
    else:
        supplier, qty = proposal.get("supplier_id"), proposal.get("qty")
        quote = next((q for q in event.get("quotes", []) if q["supplier_id"] == supplier), None)
        if quote is None or not _number(qty):
            return _flag(event, clauses, "The proposed supplier has no quote, or the quantity is invalid.",
                         ["supplier without quote or bad quantity"])
        if event["stock_on_hand"] < event["daily_demand"] * quote["delivery_days"]:
            return _flag(event, clauses, "The proposed supplier cannot deliver in time (P4).", ["quote not in time"])
        price, expedited = quote["unit_price"], quote["expedited"]

    approved = reference["suppliers"].get(supplier, {}).get("approved", False)
    over = qty * price >= reference["approval_limit_inr"]
    if decision == "act" and (over or expedited or not approved):
        decision = "ask"
        notes.append("changed act to ask: " + ", ".join(
            label for label, hit in (("at or above limit (P10)", over), ("expedited (P12)", expedited),
                                     ("unapproved supplier (P12)", not approved)) if hit))
    if "P10" not in clauses:
        clauses = list(clauses) + ["P10"]
    return _record(event, decision, action, supplier, qty, price, clauses, reason, notes)
