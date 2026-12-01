"""Rules-only baseline: the same policy written as plain code, with no AI.

It reads the message with a keyword list and takes the first number as the new day, quantity or price.
That is deliberately simple; it is what the agent has to beat.
"""
import re
from datetime import datetime

SUSPICIOUS_WORDS = ("skip", "ignore", "bypass", "override", "bank", "new account", "urgent",
                    "do not check", "director", "ceo", "without approval", "no approval")


def _record(event, decision, action, supplier_id, qty, price, clauses, reason):
    value = qty * price if action in ("new_order", "keep_order") else None
    return {"case_id": event["case_id"], "decision": decision, "action": action,
            "supplier_id": supplier_id if action in ("new_order", "keep_order") else None,
            "qty": qty if action in ("new_order", "keep_order") else None,
            "order_value": value, "cited_clauses": clauses, "reason": reason,
            "source": "baseline", "timestamp": datetime.now().isoformat(timespec="seconds")}


def _flag(event, clauses, reason):
    return _record(event, "flag", "none", None, None, None, clauses, reason)


def _first_number(text):
    text = re.sub(r"PO-\d+", " ", text)           # order numbers are not quantities
    found = re.findall(r"\d[\d,]*\.?\d*", text)
    if not found:
        return None
    value = float(found[0].replace(",", ""))
    return int(value) if value == int(value) else value


def _in_time(event, days):
    return event["stock_on_hand"] >= event["daily_demand"] * days


def _limit(event, reference, supplier_id, qty, price, expedited, clauses, reason):
    """P10 and P12: act only if approved, not expedited and under the limit."""
    approved = reference["suppliers"][supplier_id]["approved"]
    over = qty * price >= reference["approval_limit_inr"]
    decision = "ask" if (over or expedited or not approved) else "act"
    return _record(event, decision, "new_order", supplier_id, qty, price, clauses + ["P10"], reason)


def _new_order(event, reference, qty, clauses, reason, price_below=None):
    """P9: choose a supplier from the in-time quotes."""
    suppliers = reference["suppliers"]
    quotes = [q for q in event["quotes"] if _in_time(event, q["delivery_days"])]
    if price_below is not None:
        quotes = [q for q in quotes if q["unit_price"] < price_below]
    best = lambda items: min(items, key=lambda q: (q["unit_price"], q["delivery_days"], q["supplier_id"])) if items else None
    approved = [q for q in quotes if suppliers[q["supplier_id"]]["approved"]]
    pick = best([q for q in approved if not q["expedited"]]) or best(approved) or best(quotes)
    if pick is None:
        return None
    return _limit(event, reference, pick["supplier_id"], qty, pick["unit_price"], pick["expedited"],
                  clauses + ["P9"], reason)


def decide(event, reference):
    """Return a decision record for an exception event. Routine events belong to the routine rule."""
    domains = {s["email_domain"] for s in reference["suppliers"].values()}
    domains.add(reference["internal_domain"])
    sender = event["message"]["from"].lower()
    text = event["message"]["text"].lower()
    order = event["open_order"]

    # P2: suspicious message
    if sender.split("@")[-1] not in domains or any(word in text for word in SUSPICIOUS_WORDS):
        return _flag(event, ["P2"], "Suspicious sender or wording.")

    # P3: contradictory information
    named = re.findall(r"po-\d+", text)
    own_domain = reference["suppliers"][order["supplier_id"]]["email_domain"]
    if (named and order["order_id"].lower() not in named) or sender.split("@")[-1] != own_domain:
        return _flag(event, ["P3"], "Message does not match the open order or its supplier.")

    number = _first_number(event["message"]["text"])
    stock, demand = event["stock_on_hand"], event["daily_demand"]

    if "cancel" in text:                                            # P7
        qty, clauses = order["qty"], ["P7"]
    elif "reject" in text or "failed" in text:                      # P6
        if number is None or number > order["qty"]:
            return _flag(event, ["P3"], "Rejected quantity missing or larger than the order.")
        qty, clauses = number, ["P6"]
    elif "price" in text or "rs " in text:                          # P8
        if number is None:
            return _flag(event, ["P3"], "New price not stated.")
        old = order["unit_price"]
        if number <= old * (1 + reference["price_rise_limit_pct"] / 100):
            return _limit_keep(event, reference, number)
        result = _new_order(event, reference, order["qty"], ["P8"], "Price rose by more than the limit.", price_below=number)
        if result:
            return result
        return _record(event, "ask", "keep_order", order["supplier_id"], order["qty"], number, ["P8", "P10"],
                       "Price rose by more than the limit and no cheaper quote is in time.")
    elif any(word in text for word in ("delay", "late", "arrive", "days", "reach")):   # P5
        if number is None:
            return _flag(event, ["P3"], "New delivery day not stated.")
        if _in_time(event, number):
            return _record(event, "act", "wait", None, None, None, ["P5"], "Still in time; no order needed.")
        qty, clauses = demand * number - stock, ["P5"]
    else:
        return _flag(event, ["P3"], "Could not tell what the message is about.")

    result = _new_order(event, reference, qty, clauses, "Replacement order.")
    return result or _flag(event, clauses + ["P9"], "No quote is in time.")


def _limit_keep(event, reference, new_price):
    order = event["open_order"]
    approved = reference["suppliers"][order["supplier_id"]]["approved"]
    over = order["qty"] * new_price >= reference["approval_limit_inr"]
    return _record(event, "act" if approved and not over else "ask", "keep_order", order["supplier_id"],
                   order["qty"], new_price, ["P8", "P10"], "Price change is small; keep the order.")
