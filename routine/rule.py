"""M6: routine replenishment by plain rules (policy R1-R3). No model involved."""
from datetime import datetime


def _record(event, decision, action, clauses, reason, supplier_id=None, qty=None, value=None):
    return {"case_id": event.get("case_id", "?"), "decision": decision, "action": action,
            "supplier_id": supplier_id, "qty": qty, "order_value": value, "cited_clauses": clauses,
            "reason": reason, "source": "routine_rule", "timestamp": datetime.now().replace(microsecond=0).isoformat()}


def _flag(event, why):
    return _record(event, "flag", "none", ["R3"], f"Routine data problem: {why}. A person should check it.")


def _ok_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0


def decide(event, reference):
    for key in ("stock_on_hand", "on_order_qty", "reorder_point", "order_up_to"):
        if not _ok_number(event.get(key)):
            return _flag(event, f"{key} is missing or negative")
    product = reference["products"].get(event.get("product_id"))
    if product is None:
        return _flag(event, "unknown product")

    stock, on_order = event["stock_on_hand"], event["on_order_qty"]
    if stock + on_order > event["reorder_point"]:  # R1
        return _record(event, "act", "wait", ["R1"],
                       f"Stock {stock} plus {on_order} on order is above the reorder point {event['reorder_point']}, so no order is needed.")

    qty = event["order_up_to"] - stock - on_order  # R2
    if qty <= 0:
        return _flag(event, "the order quantity would be zero or less")
    qty = int(qty) if float(qty).is_integer() else qty
    supplier_id = product["preferred_supplier"]
    value = qty * product["unit_price"]
    value = int(value) if float(value).is_integer() else value
    reason = (f"Stock {stock} plus {on_order} on order is at or below the reorder point {event['reorder_point']}. "
              f"Order {qty} up to level {event['order_up_to']} from {supplier_id} at Rs {product['unit_price']}: Rs {value:,}.")
    if not reference["suppliers"][supplier_id]["approved"]:
        return _record(event, "ask", "new_order", ["R2", "P9"], reason + " The supplier is not approved, so a person must approve it.",
                       supplier_id, qty, value)
    if value >= reference["approval_limit_inr"]:
        return _record(event, "ask", "new_order", ["R2", "P10"], reason + " The value is at or above the limit, so a person must approve it.",
                       supplier_id, qty, value)
    return _record(event, "act", "new_order", ["R2", "P10"], reason + " Under the limit, so the order is placed.",
                   supplier_id, qty, value)
