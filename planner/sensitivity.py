"""Sensitivity check: does the agent still beat the baselines if our cost assumptions are wrong?

The agent's logged decisions are kept fixed (no new model calls) and re-scored under each setting.
The arithmetic baselines are re-run under the same setting, so they adapt to it. That makes the test
harder for the agent, not easier. SYNTHETIC data.

    python3 -m planner.sensitivity
"""
import copy
import json
from pathlib import Path

from planner.episodes import build, HOLDOUT, run_rules
from planner.episode import episode_cost

D = Path(__file__).resolve().parent.parent / "data"
OUT = D / "planner" / "sensitivity.json"
BASE = {"short": 1.0, "rush": 18, "transfer": 4}
SETTINGS = {
    "as assumed": {},
    "shortages cost half": {"short": 0.5},
    "shortages cost double": {"short": 2.0},
    "rush premium 9%": {"rush": 9},
    "rush premium 36%": {"rush": 36},
    "transfer Rs 8/unit": {"transfer": 8},
    "cheap shortages, dear rush": {"short": 0.5, "rush": 36},
    "dear shortages, cheap rush": {"short": 2.0, "rush": 9},
}


def _world(world, s):
    w = copy.deepcopy(world)
    a = w["assumptions"]
    a["shortage_cost_share_of_price"] = {t: v * s.get("short", 1.0) for t, v in a["shortage_cost_share_of_price"].items()}
    a["rush_premium_pct"] = s.get("rush", BASE["rush"])
    a["transfer_cost_inr_per_unit"] = s.get("transfer", BASE["transfer"])
    return w


def _rescore(actions, s):
    out = []
    for x in actions:
        x = dict(x)
        if x["type"] == "rush":
            x["extra_cost_inr"] *= s.get("rush", BASE["rush"]) / BASE["rush"]
        elif x["type"] == "transfer":
            x["extra_cost_inr"] = x["qty"] * s.get("transfer", BASE["transfer"])
        out.append(x)
    return out


def main():
    ref = json.loads((D / "reference.json").read_text())
    result = {"note": __doc__.strip().splitlines()[0] + " Agent decisions fixed; baselines re-run.", "sets": {}}
    for label, specs, tag in [("practice E1-E8", None, ""), ("held-back F1-F3", HOLDOUT, "_holdout")]:
        world, eps = build(specs)
        runs = {json.loads(l)["episode_id"]: json.loads(l) for l in (D / "planner" / f"episode_runs{tag}.jsonl").read_text().splitlines() if l.strip()}
        rows = {}
        for name, s in SETTINGS.items():
            w = _world(world, s)
            tot = {}
            for ep in eps:
                for k, v in run_rules(w, ref, ep).items():
                    tot[k] = tot.get(k, 0) + (v["total_cost_inr"] if isinstance(v, dict) else v)
                agent = episode_cost(w, ep, _rescore(runs[ep["episode_id"]]["actions"], s), ep["truth"])["total_cost_inr"]
                tot["agent"] = tot.get("agent", 0) + agent
            best_rule = min((v, k) for k, v in tot.items() if k != "agent")
            rows[name] = {**tot, "agent_vs_arithmetic_pct": round(100 * (tot["agent"] - tot["arithmetic_once"]) / tot["arithmetic_once"]),
                          "agent_is_cheapest": tot["agent"] <= best_rule[0], "cheapest_other": best_rule[1]}
        result["sets"][label] = rows
    OUT.write_text(json.dumps(result, indent=1))
    for label, rows in result["sets"].items():
        print(label)
        for name, r in rows.items():
            print(f"  {name:28s} agent {r['agent']:>7,}  arithmetic {r['arithmetic_once']:>7,}  ({r['agent_vs_arithmetic_pct']:+d}%)"
                  f"  hindsight {r['best_single_decision_in_hindsight']:>7,}  cheapest: {'agent' if r['agent_is_cheapest'] else r['cheapest_other']}")


if __name__ == "__main__" and len(__import__("sys").argv) == 1:
    main()


def live(names=("shortages cost half", "rush premium 36%", "cheap shortages, dear rush")):
    """Fair version: the agent re-decides live under each setting, with the priced options it would really see."""
    import sys
    from agent.client import AnthropicClient
    from planner.episodes import run_agent
    ref = json.loads((D / "reference.json").read_text())
    mandate = json.loads((D / "mandate.json").read_text())
    client = AnthropicClient(max_tokens=6000)
    result = json.loads(OUT.read_text())
    result["live"] = {}
    for label, specs in [("practice E1-E8", None), ("held-back F1-F3", HOLDOUT)]:
        world, eps = build(specs)
        for name in names:
            w, tot = _world(world, SETTINGS[name]), {}
            for ep in eps:
                for k, v in run_rules(w, ref, ep).items():
                    tot[k] = tot.get(k, 0) + (v["total_cost_inr"] if isinstance(v, dict) else v)
                r = run_agent(w, ref, mandate, ep, client, "claude-haiku-5-5")
                with open(D / "planner" / "sensitivity_runs.jsonl", "a") as f:
                    f.write(json.dumps({"set": label, "setting": name, **r}) + "\n")
                tot["agent"] = tot.get("agent", 0) + episode_cost(w, ep, r["actions"], ep["truth"])["total_cost_inr"]
            result["live"].setdefault(label, {})[name] = tot
            print(f"{label:16s} {name:28s} agent {tot['agent']:>7,}  arithmetic {tot['arithmetic_once']:>7,}  hindsight {tot['best_single_decision_in_hindsight']:>7,}", flush=True)
    OUT.write_text(json.dumps(result, indent=1))


if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "--live":
    live()
