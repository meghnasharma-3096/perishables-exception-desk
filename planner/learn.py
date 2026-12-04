"""Learn: the system gets better without retraining the model.
  1. Track record: every real outcome (said delay vs actual) is added to the supplier's history automatically.
  2. Playbook: after an episode the agent writes an after-action review and proposes ONE lesson.
     A person (the Planning Manager) approves or rejects it. Only approved lessons reach the agent.
  python -m planner.learn review E2 E6      agent proposes lessons from these logged episodes
  python -m planner.learn approve L1 "Name"  a person approves a lesson
"""
import json
import sys
from datetime import datetime, timezone

from contracts.validate import ROOT

PLAYBOOK = ROOT / "data" / "playbook.json"
LEARNED = ROOT / "data" / "planner" / "learned_history.json"

REVIEW_SYSTEM = """You are the planning agent doing an after-action review of one supplier problem you handled.
You see each message, what you chose and why, and what really happened, including the cost of your plan versus
the best plan in hindsight. Propose ONE short, general lesson for next time: a rule of thumb another planner could
follow, not specific to this supplier or product. If you did well, say so and propose nothing.
Reply with one JSON object only: {"what_went_wrong": "...", "lesson": "one sentence, or empty"}"""


def _read(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def playbook():
    return _read(PLAYBOOK, {"owner": "Planning Manager", "note": "Lessons only reach the agent once a person approves them.", "lessons": []})


def approved_lessons():
    return [l["text"] for l in playbook()["lessons"] if l["status"] == "approved"]


def propose(text, from_episode, proposed_by="planner agent (after-action review)"):
    pb = playbook()
    lid = f"L{len(pb['lessons']) + 1}"
    pb["lessons"].append({"id": lid, "text": text, "from_episode": from_episode, "proposed_by": proposed_by,
                          "status": "proposed", "proposed_on": datetime.now(timezone.utc).isoformat()})
    PLAYBOOK.write_text(json.dumps(pb, indent=1), encoding="utf-8")
    return lid


def decide_lesson(lid, approver, approve=True, note=""):
    pb = playbook()
    for l in pb["lessons"]:
        if l["id"] == lid:
            l.update(status="approved" if approve else "rejected", decided_by=approver, note=note,
                     decided_on=datetime.now(timezone.utc).isoformat())
    PLAYBOOK.write_text(json.dumps(pb, indent=1), encoding="utf-8")


def record_outcome(supplier_id, said_delay_days, actual_delay_days, source):
    """Track record learns automatically: the next delay estimate for this supplier includes this outcome."""
    h = _read(LEARNED, {"note": "Outcomes added after each episode. Merged into the supplier history.", "rows": []})
    h["rows"].append({"supplier_id": supplier_id, "said_delay_days": said_delay_days,
                      "actual_delay_days": actual_delay_days, "source": source})
    LEARNED.write_text(json.dumps(h, indent=1), encoding="utf-8")


def merged_history(world):
    rows = _read(LEARNED, {"rows": []})["rows"]
    hist = {s: list(r) for s, r in world["delay_history"].items()}
    for r in rows:
        hist.setdefault(r["supplier_id"], []).append({"said_delay_days": r["said_delay_days"], "actual_delay_days": r["actual_delay_days"]})
    return hist


def review(ep, run, rules_row, client, model="claude-haiku-5-5"):
    t = ep["truth"]
    story = {"messages": [{"day": s["day"], "text": s["message"]["text"]} for s in ep["steps"]],
             "your_steps": [{"day": s["day"], "chose": s["option_id"], "why": s["reason"]} for s in run["steps"]],
             "what_really_happened": {"late_delivery_arrived_on_day": t.get("actual_arrival_day")},
             "your_plan_cost_inr": run["cost"]["total_cost_inr"],
             "best_plan_in_hindsight_inr": rules_row.get("best_single_decision_in_hindsight")}
    r = client.complete(REVIEW_SYSTEM, json.dumps(story, ensure_ascii=False), model)
    from planner.agent import _parse
    return _parse(r["text"]) or {}


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "review":
        from agent.client import AnthropicClient
        from contracts.validate import load_reference
        from planner.episodes import DIR, build, run_rules
        world, eps = build(); ref = load_reference()
        runs = {json.loads(l)["episode_id"]: json.loads(l) for l in (DIR / "episode_runs.jsonl").read_text(encoding="utf-8").splitlines()}
        client = AnthropicClient(max_tokens=4000)
        for eid in args[1:]:
            ep = next(e for e in eps if e["episode_id"] == eid)
            out = review(ep, runs[eid], run_rules(world, ref, ep), client)
            print(eid, json.dumps(out, ensure_ascii=False))
            if out.get("lesson"):
                print("  proposed as", propose(out["lesson"], eid))
    elif args and args[0] == "approve":
        decide_lesson(args[1], args[2]); print("approved", args[1])
