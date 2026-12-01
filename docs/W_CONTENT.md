# Slide content (draft). The business is simulated; numbers marked "assumption" are not facts.

## Process map: today (assumption)
Supplier phones or emails -> planner checks the stock sheet -> planner calls suppliers -> planner decides ->
purchase order by email -> reason often not recorded

## Process map: with the desk
Event arrives -> routine? yes: code rule | no: agent reads event and policy -> code guardrails ->
act (log) / ask (person approves or rejects) / flag (person investigates) -> decision log

## Decision rights
- Act: approved supplier, normal delivery, under Rs 50,000, no flag trigger. A person reviews the log.
- Ask: Rs 50,000 or more, expedited, unapproved supplier, or a price rise above 10% with no good alternative.
- Flag: suspicious message, missing or contradictory information, or no quote in time.

## ROI (illustrative; Meghna confirms the inputs)
| Input | Value | Label |
|---|---|---|
| Exceptions per month | 200 | assumption |
| Planner minutes per exception today | 20 | assumption |
| Planner minutes per exception reviewed with the desk | 5 | assumption |
| Share of exceptions needing a person | from the scored run | test result, small sample |
| Planner cost per hour | Rs 500 | assumption |
| Model cost per case | from the scored run | measured |

Monthly time saved (hours) = exceptions x (minutes today - share needing a person x review minutes) / 60.
Value = hours x cost per hour, less model cost.
Not included: build and upkeep, monitoring, and the cost of a wrong decision (agency costs). Name these on the slide.

## Governance and limits
- Limits enforced in code, not left to the model.
- Supplier messages are treated as untrusted data.
- Every decision is logged with clauses; people approve or investigate.
- Named owner for the policy (assumption: the planning manager).
- Limits: synthetic data, 20 cases, no live systems.
