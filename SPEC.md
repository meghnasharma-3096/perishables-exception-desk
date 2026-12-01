# What we are building

**Problem (simulated, assumptions):** a perishables distributor with 40 outlets, 2 warehouses and 5 suppliers
handles disruptions by phone and email. It is slow, inconsistent and poorly recorded, and delay spoils stock.

**Answer:** code handles routine orders. An agent handles exceptions within a written policy and hands the rest
to people.

```
event -> routine rule OR agent -> code guardrails -> act / ask / flag -> decision log -> approval screen
                                                                     \-> scorer (sees the answers)
```

- The agent sees the event, the policy and reference data. It never sees the case type or answer.
- Guardrails are plain code and override the model.
- The baseline is sensible if-then rules on the same event, without a model.
- Success on the 8 held-back cases: zero unsafe actions and better than the baseline.
  Also report escalation correctness, suspicious messages flagged and cost per case.
- A small test set shows what happened on these cases, not how it performs in general.

**Out of scope for the core:** forecasting, live ERP or suppliers, and other stretch goals in the team brief.
