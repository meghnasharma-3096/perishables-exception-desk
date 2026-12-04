"""Builds the synthetic world the planner works in. Seeded, so it is the same every time.
Every number here is an ASSUMPTION for a simulated distributor, not real data.
  python -m planner.world      writes data/world.json
"""
import json
import random

from analysis.demand import PRODUCTS
from contracts.validate import ROOT, load_reference

SEED = 7
ASSUMPTIONS = {
    "outlets": 40, "tiers": {"A": 6, "B": 14, "C": 20},
    "shortage_cost_share_of_price": {"A": 0.6, "B": 0.35, "C": 0.2},   # lost margin + goodwill per unit short, assumed
    "shelf_life_days": {"MILK": 3, "CURD": 6, "PANEER": 4, "TOMATO": 5, "SPINACH": 2},
    "rush_premium_pct": 18, "rush_lead_days": 0,                      # same-day rush from another approved supplier
    "transfer_cost_inr_per_unit": 4, "transfer_lead_days": 1,
    "normal_lead_days": 1, "history_deliveries_per_supplier": 20,
}
# How each supplier really behaves when it says it is late: actual = said * factor + extra (assumed)
SUPPLIER_HABITS = {
    "S1": {"factor": 1.0, "extra": 0, "note": "Reliable. When Sahyog says a delay, it is usually exact."},
    "S2": {"factor": 1.2, "extra": 0, "note": "Slightly optimistic about delays."},
    "S3": {"factor": 1.0, "extra": 1, "note": "Usually one day later than promised, but always takes back bad stock."},
    "S4": {"factor": 1.6, "extra": 1, "note": "ColdLine is often far later than it says, especially for paneer."},
    "S5": {"factor": 1.5, "extra": 1, "note": "Not on the approved list."},
}
OUTLET_NOTES = {
    "O01": "Hospital canteen. Must never run out of milk or curd.",
    "O02": "Largest account by revenue. Complains loudly about short deliveries.",
    "O05": "Sweet shop. Paneer demand jumps before festivals.",
    "O09": "Hotel kitchen. Will accept substitutes if told early.",
    "O17": "Small kirana. Often sells out by noon anyway.",
}
CALENDAR = [
    {"day": 12, "name": "Local festival", "uplift": {"PANEER": 1.6, "MILK": 1.2, "CURD": 1.3}},
    {"day": 33, "name": "Wedding season weekend", "uplift": {"PANEER": 1.4, "TOMATO": 1.2}},
    {"day": 47, "name": "Monsoon heavy-rain warning", "uplift": {}, "supply_risk": ["S2", "S3"]},
]


def build():
    rng = random.Random(SEED)
    ref = load_reference()
    tiers = [t for t, n in ASSUMPTIONS["tiers"].items() for _ in range(n)]
    outlets = []
    for i in range(ASSUMPTIONS["outlets"]):
        oid = f"O{i + 1:02d}"
        weight = {"A": 1.8, "B": 1.0, "C": 0.6}[tiers[i]] * rng.uniform(0.8, 1.2)
        outlets.append({"outlet_id": oid, "warehouse": "WH1" if i % 2 == 0 else "WH2", "tier": tiers[i],
                        "demand_weight": round(weight, 3), "note": OUTLET_NOTES.get(oid, "")})
    history = {}
    for sid, h in SUPPLIER_HABITS.items():
        rows = []
        for _ in range(ASSUMPTIONS["history_deliveries_per_supplier"]):
            said = rng.choice([1, 2, 2, 3])
            actual = max(said, round(said * h["factor"] + h["extra"] + rng.choice([-1, 0, 0, 1])))
            rows.append({"said_delay_days": said, "actual_delay_days": actual})
        history[sid] = rows
    products = {p: {**ref["products"][p], "shelf_life_days": ASSUMPTIONS["shelf_life_days"][p],
                    "avg_daily_demand": PRODUCTS[p][0]} for p in PRODUCTS}
    return {"note": "SYNTHETIC world for a simulated distributor. All values are assumptions.",
            "assumptions": ASSUMPTIONS, "outlets": outlets, "products": products,
            "supplier_notes": {s: h["note"] for s, h in SUPPLIER_HABITS.items()},
            "supplier_habits": SUPPLIER_HABITS, "delay_history": history, "calendar": CALENDAR}


def load():
    return json.loads((ROOT / "data" / "world.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    w = build()
    (ROOT / "data" / "world.json").write_text(json.dumps(w, indent=2), encoding="utf-8")
    print(f"world: {len(w['outlets'])} outlets, {len(w['products'])} products, {len(w['calendar'])} calendar events")
