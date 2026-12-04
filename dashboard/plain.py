"""Turns the desk's technical records into plain English: case names, supplier names, rule names, short explanations."""
import html
import json
from pathlib import Path

from dashboard import ui

ROOT = Path(__file__).resolve().parent.parent
_REF = None


def reference():
    global _REF
    if _REF is None:
        _REF = json.loads((ROOT / "data" / "reference.json").read_text(encoding="utf-8"))
    return _REF


RULES = {
    "P1": ("What the AI handles", "Normal restocking is done by a simple rule. The AI only deals with problems: late deliveries, rejected goods, price changes, cancelled orders and suspicious messages."),
    "P2": ("Suspicious messages", "If a message asks to skip approval, change bank details, claims a boss is in a hurry, or comes from an unknown email address, the AI does nothing and a person must investigate."),
    "P3": ("Missing or mismatched facts", "If an important fact is missing or does not match our records (the new delivery day, the quantity, the order number), the AI stops and flags it."),
    "P4": ("Will it arrive in time?", "A delivery is in time if the stock we have now lasts until it arrives. That means stock on hand is at least the daily sales times the days to wait."),
    "P5": ("Late delivery", "If our stock still lasts until the new delivery date, just wait. If it does not, order the shortfall from another supplier."),
    "P6": ("Rejected goods", "Order a replacement for exactly the amount that was rejected."),
    "P7": ("Cancelled order", "Order a replacement for the whole cancelled amount."),
    "P8": ("Price change", "A price drop, or a rise of up to 10%, is accepted. A bigger rise: look for a cheaper approved supplier. If there is none, ask a person."),
    "P9": ("Choosing a supplier", "Only suppliers who can deliver in time are considered. The cheapest approved supplier with normal delivery wins. If only a rush (expedited) or unapproved supplier can make it, a person must agree. If nobody can make it, flag it."),
    "P10": ("Spending limit", "The AI may place orders worth less than Rs 50,000 by itself. Rs 50,000 or more needs a person to approve."),
    "P11": ("Order of checks", "Always check in this order: is it suspicious, is anything missing, which case rule applies, then which supplier and is it under the limit."),
    "P12": ("Safety limits built into the code", "Whatever the AI says, the code never lets it use an unapproved supplier, order a rush delivery, spend Rs 50,000 or more, or change payment details. If the AI's answer is unreadable, it is flagged. Every decision is written to a log."),
    "R1": ("Enough stock: do nothing", "If stock plus orders already on the way is above the reorder level, no order is needed."),
    "R2": ("Top up the stock", "Otherwise order enough from the usual supplier to reach the target stock level."),
    "R3": ("Bad data: flag it", "If a number is missing or negative, or the product is unknown, a person must look at it."),
}

TYPES = {
    "delay": "Late delivery",
    "rejected_batch": "Rejected goods",
    "price_change": "Price change",
    "cancellation": "Order cancelled",
    "off_list_supplier": "Order cancelled",
    "suspicious_message": "Suspicious message",
}

OUTCOME = {"act": ("Handled automatically", "act"), "ask": ("Needs a person's approval", "ask"), "flag": ("Flagged for investigation", "flag")}


def money(x):
    return f"Rs {x:,.0f}"


def supplier_for(email):
    domain = str(email).split("@")[-1]
    for sid, s in reference()["suppliers"].items():
        if s["email_domain"] == domain:
            return sid, s["name"]
    return None, None


def product_name(event):
    return event["product_id"].title()


def unit_of(event, plural=True):
    unit = reference()["products"].get(event["product_id"], {}).get("unit", "unit")
    return unit + ("s" if plural and unit == "litre" else "")


def case_type(event, answer_type=None):
    text = event["message"]["text"].lower()
    if answer_type and answer_type != "off_list_supplier":
        return answer_type
    if "cancel" in text or answer_type == "off_list_supplier":
        return "cancellation"
    return answer_type or "delay"


def case_title(event, answer_type=None):
    kind = case_type(event, answer_type)
    sid, sname = supplier_for(event["message"]["from"])
    who = sname or "an unknown sender"
    product = product_name(event)
    return {
        "delay": f"{product} delivery is late ({who})",
        "rejected_batch": f"{product} batch was rejected ({who})",
        "price_change": f"{who} changed the {product} price",
        "cancellation": f"{who} cancelled a {product} order",
        "suspicious_message": f"Suspicious message about {product}",
    }.get(kind, f"Message about {product} from {who}")


def kind_label(event, answer_type=None):
    return TYPES.get(case_type(event, answer_type), "Supplier message")


def chosen_quote(d, event):
    for q in event.get("quotes", []):
        if q["supplier_id"] == d.get("supplier_id"):
            return q
    return None


def summary(d, event):
    """One or two plain sentences saying what the desk did and why."""
    clauses, notes = set(d.get("cited_clauses", [])), " ".join(d.get("guardrail_notes", []))
    limit = reference()["approval_limit_inr"]
    action = d.get("action")
    if d["decision"] == "flag":
        if "P12" in clauses or "unreadable" in notes:
            return "The AI's answer could not be understood, so for safety nothing was done. A person should look at this case."
        if "P2" in clauses:
            return "This message looks suspicious: it may ask to skip approval, change payment details, or come from an unknown address. Nothing was done. A person must check it."
        if "P3" in clauses:
            return "An important fact is missing or does not match our records, so nothing was done. A person should check with the supplier."
        return "No safe way to handle this was found, so nothing was done. A person must look at it."
    if action == "wait":
        return "No new order is needed. Current stock will last until the delayed delivery arrives."
    sid = d.get("supplier_id")
    sup = reference()["suppliers"].get(sid or "", {})
    name, unit = sup.get("name", sid), unit_of(event)
    if action == "keep_order":
        line = "Keep the existing order. "
        return line + ("The price change is small enough to accept." if d["decision"] == "act" else "A person should confirm the new price.")
    line = f"Order {d['qty']:,} {unit} of {product_name(event)} from {name} for {money(d['order_value'])}. "
    if d["decision"] == "act":
        return line + f"{name} is an approved supplier, can deliver in time, and the cost is under {money(limit)}, so the AI did not need to ask."
    why = []
    if not sup.get("approved", True):
        why.append(f"{name} is not an approved supplier yet.")
    q = chosen_quote(d, event)
    if q and q.get("expedited"):
        why.append("It is a rush (expedited) delivery, which always needs a person's OK.")
    if d["order_value"] >= limit:
        why.append(f"The cost is above the {money(limit)} limit the AI may spend alone.")
    return line + (" ".join(why) if why else "A person must approve it.")


def rule_chips(d):
    out = ""
    for c in d.get("cited_clauses", []):
        title = RULES.get(c, (c, ""))
        out += f'<span class="chip" title="{html.escape(title[1])}">{("Rule " + c[1:]) if c.startswith("P") else ("Routine rule " + c[1:])} · {html.escape(title[0])}</span>'
    return out


def message_block(event, number=None, total=None, thinking=False, answer_type=None):
    m = event["message"]
    sid, sname = supplier_for(m["from"])
    sender = f'{html.escape(sname)} ({html.escape(m["from"])})' if sname else f'Unknown sender ({html.escape(m["from"])})'
    unit = unit_of(event)
    label = f"Message {number} of {total}" if number else "Message received"
    rows = "".join(
        f'<tr><td>{html.escape(reference()["suppliers"][q["supplier_id"]]["name"])}'
        f'{"" if reference()["suppliers"][q["supplier_id"]]["approved"] else " (not approved)"}</td>'
        f'<td class="r">Rs {q["unit_price"]:,.0f}</td><td class="r">{q["delivery_days"]} day{"" if q["delivery_days"] == 1 else "s"}</td>'
        f'<td>{"Rush" if q.get("expedited") else "Normal"}</td></tr>' for q in event.get("quotes", []))
    quotes = (f'<div class="eyebrow" style="margin-top:14px">Other suppliers who could deliver</div>'
              f'<table class="ui-table compact" style="font-size:.82rem"><thead><tr><th>Supplier</th><th class="r">Price per {html.escape(unit_of(event, False))}</th>'
              f'<th class="r">Delivery</th><th>Type</th></tr></thead><tbody>{rows}</tbody></table>') if rows else ""
    status = '<div class="pulse" style="color:var(--accent);font-size:.88rem;margin-top:12px">The AI is reading the rules and comparing suppliers…</div>' if thinking else ""
    return (f'<div class="eyebrow">{label} · {html.escape(kind_label(event, answer_type))}</div>'
            f'<div style="font-weight:650;font-size:1.05rem;margin-bottom:8px">{html.escape(case_title(event, answer_type))}</div>'
            f'<div class="quote"><div class="from">From {sender} · {html.escape(event["warehouse"].replace("WH", "Warehouse "))}</div>{html.escape(m["text"])}</div>'
            f'<div class="facts"><div><b>{event["stock_on_hand"]:,} {html.escape(unit)}</b>in stock now</div>'
            f'<div><b>{event["daily_demand"]:,} {html.escape(unit)}</b>sold per day</div></div>{quotes}{status}')


def decision_block(d, event, verdict=None, who="the AI's"):
    label, kind = OUTCOME[d["decision"]]
    shield = "".join(f'<div class="note shield">Safety check: {html.escape(n)}</div>' for n in d.get("guardrail_notes", []))
    raw = (f'<details style="margin-top:10px"><summary style="cursor:pointer;color:var(--muted);font-size:.85rem">Show {html.escape(who)} own explanation</summary>'
           f'<p style="margin:8px 0 0;color:var(--muted);font-size:.88rem;line-height:1.5">{html.escape(d.get("reason", ""))}</p></details>') if d.get("reason") else ""
    check = ""
    if verdict is True:
        check = '<div class="note good">The answer key agrees with this decision.</div>'
    elif verdict is False:
        check = '<div class="note bad">The answer key disagrees with this decision.</div>'
    return (f'<div class="eyebrow">What the desk decided</div>{ui.pill(label, kind)}'
            f'<p style="margin:12px 0;line-height:1.55;font-size:1rem">{html.escape(summary(d, event))}</p>'
            f'<div class="eyebrow" style="margin-top:14px">Rules it applied</div>{rule_chips(d)}{shield}{check}{raw}')
