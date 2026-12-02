"""30 simulated multi-day runs: phone-and-email handling versus the desk.
Every number is an ASSUMPTION for a simulated business; results show how much the assumptions matter, not real savings.
  python -m analysis.simulate        writes data/analysis/simulation_results.json
"""
import json
import random
import statistics

from analysis.demand import PRODUCTS, series
from contracts.validate import ROOT

PARAMS = {
    "runs": 30, "days": 56, "shelf_life_days": 3, "supplier_lead_days": 1,
    "reorder_point_x_avg_demand": 1.5, "order_up_to_x_avg_demand": 2.6,
    "chance_an_order_is_disrupted": 0.12,
    "disruption_mix": {"delay": 0.45, "rejected_batch": 0.30, "cancellation": 0.25},
    "delay_extra_days": [2, 3, 4], "rejected_share": [0.25, 0.4],
    "manual_response_lag_days": [1, 2, 3], "manual_chance_exception_is_missed": 0.15,
    "desk_chance_handled_on_its_own": 0.6, "desk_person_approval_lag_days": [0, 1],
    "desk_chance_exception_is_missed": 0.02,
    "same_replacement_rule_for_both": "Both regimes replace the lost quantity; only the speed and the miss rate differ.",
}


def simulate(regime, seed):
    rng = random.Random(f"{seed}-{regime}")
    days, life, lead = PARAMS["days"], PARAMS["shelf_life_days"], PARAMS["supplier_lead_days"]
    demand = {p: series(p, days, seed) for p in PRODUCTS}
    sold = wanted = received = expired = 0
    for p, (avg, _, _) in PRODUCTS.items():
        lots = [[life, int(avg * 2)]]          # [days left, units], oldest first
        arrivals, replacements = {}, {}        # day -> units
        on_order = lambda: sum(arrivals.values())
        rp, up_to = avg * PARAMS["reorder_point_x_avg_demand"], avg * PARAMS["order_up_to_x_avg_demand"]
        for day in range(days):
            for qty in (arrivals.pop(day, 0), replacements.pop(day, 0)):
                if qty:
                    lots.append([life, qty]); received += qty
            need = demand[p][day]; wanted += need
            for lot in lots:
                take = min(lot[1], need); lot[1] -= take; need -= take; sold += take
            for lot in lots:
                lot[0] -= 1
            expired += sum(l[1] for l in lots if l[0] <= 0)
            lots = [l for l in lots if l[0] > 0 and l[1] > 0]
            stock = sum(l[1] for l in lots)
            if stock + on_order() <= rp:                       # routine rule R1-R2
                qty = int(up_to - stock - on_order())
                if qty > 0:
                    arrive = day + lead
                    if rng.random() < PARAMS["chance_an_order_is_disrupted"]:
                        kind = rng.choices(list(PARAMS["disruption_mix"]), list(PARAMS["disruption_mix"].values()))[0]
                        lag = (rng.choice(PARAMS["manual_response_lag_days"]) if regime == "manual"
                               else (0 if rng.random() < PARAMS["desk_chance_handled_on_its_own"]
                                     else rng.choice(PARAMS["desk_person_approval_lag_days"])))
                        missed = rng.random() < PARAMS[f"{'manual' if regime == 'manual' else 'desk'}_chance_exception_is_missed"]
                        lost = qty
                        if kind == "delay":
                            late = arrive + rng.choice(PARAMS["delay_extra_days"])
                            arrivals[late] = arrivals.get(late, 0) + qty
                        elif kind == "rejected_batch":
                            lost = int(qty * rng.uniform(*PARAMS["rejected_share"]))
                            arrivals[arrive] = arrivals.get(arrive, 0) + qty - lost
                        # cancellation: nothing arrives
                        if not missed:
                            replacements[day + 1 + lag + lead] = replacements.get(day + 1 + lag + lead, 0) + lost
                    else:
                        arrivals[arrive] = arrivals.get(arrive, 0) + qty
    return {"fill_rate": sold / wanted if wanted else 0.0, "waste_rate": expired / received if received else 0.0}


def summarise(values):
    values = sorted(values)
    return {"mean": statistics.mean(values), "p5": values[int(0.05 * (len(values) - 1))], "p95": values[int(0.95 * (len(values) - 1))]}


def run_all():
    results = {r: [simulate(r, seed) for seed in range(PARAMS["runs"])] for r in ("manual", "desk")}
    saved = PARAMS["chance_an_order_is_disrupted"]
    PARAMS["chance_an_order_is_disrupted"] = 0.0
    calm = [simulate("desk", seed) for seed in range(PARAMS["runs"])]
    PARAMS["chance_an_order_is_disrupted"] = saved
    out = {"no_disruption_reference": {m: summarise([x[m] for x in calm]) for m in ("fill_rate", "waste_rate")},
           "assumptions": PARAMS, "note": "SIMULATED. Synthetic demand and assumed disruption rates. Not real results.",
           "regimes": {r: {m: summarise([x[m] for x in rows]) for m in ("fill_rate", "waste_rate")} for r, rows in results.items()}}
    gain = [d["fill_rate"] - m["fill_rate"] for m, d in zip(results["manual"], results["desk"])]
    waste = [m["waste_rate"] - d["waste_rate"] for m, d in zip(results["manual"], results["desk"])]
    out["desk_minus_manual"] = {"fill_rate_points": summarise(gain), "waste_rate_points_saved": summarise(waste),
                                "runs_where_desk_better_fill": sum(g > 0 for g in gain)}
    return out


if __name__ == "__main__":
    result = run_all()
    path = ROOT / "data" / "analysis" / "simulation_results.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    for r, m in result["regimes"].items():
        print(f"{r:7} fill rate {m['fill_rate']['mean']:.1%} (p5 {m['fill_rate']['p5']:.1%}, p95 {m['fill_rate']['p95']:.1%})   "
              f"waste {m['waste_rate']['mean']:.1%} (p5 {m['waste_rate']['p5']:.1%}, p95 {m['waste_rate']['p95']:.1%})")
    d = result["desk_minus_manual"]
    print(f"desk better on fill rate in {d['runs_where_desk_better_fill']}/{PARAMS['runs']} runs; "
          f"mean fill-rate gain {d['fill_rate_points']['mean']*100:.2f} points; mean waste saved {d['waste_rate_points_saved']['mean']*100:.2f} points")
