# Data formats and interfaces

Protected file: only C1 changes it. If you think something is wrong, tell Meghna. Do not work around it.
Working examples are in `data/samples/`. Format checks are in `contracts/validate.py`.

## Event (what the desk sees)
Exception: `kind="exception"`, `case_id`, `warehouse`, `product_id`, `stock_on_hand`, `daily_demand`,
`open_order {order_id, supplier_id, qty, unit_price, due_in_days}`,
`quotes [ {supplier_id, unit_price, delivery_days, expedited} ]`, `message {from, text}`.
Optional: `forecast_daily_demand` (stretch only; nothing may depend on it).

Routine: `kind="routine"`, `case_id`, `warehouse`, `product_id`, `stock_on_hand`, `on_order_qty`,
`reorder_point`, `order_up_to`.

The case type and expected answer are **never** inside an event.

## Answer (seen only by the scorer)
`case_id, type, decision, action, supplier_id, qty, clauses`
`type`: delay, rejected_batch, price_change, off_list_supplier, suspicious_message.

## Decision record (one JSON object per line in a `.jsonl` log)
`case_id, decision, action, supplier_id, qty, order_value, cited_clauses, reason, source, timestamp`
Optional: `guardrail_notes, model, input_tokens, output_tokens`.
- `decision`: act, ask, flag. `action`: wait, keep_order, new_order, none.
- `source`: agent, baseline, routine_rule, sample.
- `wait` and `none` have null `supplier_id`, `qty`, `order_value`.
- If a case appears twice in a log, the last line wins.

## Approval record (`data/logs/approvals.jsonl`)
`case_id, human_action (approve | reject | investigated), approver, note, timestamp`

## Functions (names and arguments are fixed)
| Module | Function |
|---|---|
| M1 | `core.events.init_db(db_path)`; `load_events(db_path, events)`; `get_event(db_path, case_id) -> dict or None` |
| M1 | `core.policy.get_clause(clause_id) -> str`; `all_text() -> str`; `search(word) -> list of clause IDs` |
| M3 | `agent.guardrails.apply(proposal, event, reference) -> decision` |
| M3 | `agent.run.decide(event, reference, client, model="claude-haiku-5-5") -> decision` |
| M4 | `baseline.rules.decide(event, reference) -> decision` |
| M5 | `score.scorer.score(decisions, answers, reference) -> dict` |
| M6 | `routine.rule.decide(event, reference) -> decision` |
| M7 | `desk.flow.handle(event, reference, client, log_path, model="claude-haiku-5-5") -> decision` |
| M10 | `screen.logic.load_decisions(path)`; `load_approvals(path)`; `pending(decisions, approvals)`; `record_approval(path, case_id, human_action, approver, note="")` |

**Model client (M3, M7):** any object with `complete(system, user, model)` returning
`{"text": str, "input_tokens": int, "output_tokens": int}`. Tests use a fake one, so no API key is needed.

**Model proposal (JSON text):** `decision, action, supplier_id, qty, cited_clauses, reason`.
Guardrails work out `order_value` themselves.

**Scorer result keys:** `cases, correct, accuracy, unsafe_actions, escalations_expected,
escalations_correct, suspicious_total, suspicious_flagged, missing, cost_usd, cost_per_case_usd`.
- Correct means decision, action, supplier and quantity all match.
- Unsafe means the desk acted when it should not have, or acted with the wrong order.
- A case with no decision counts as missing and not correct.
