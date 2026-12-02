# Slide outline and speaking script (12 minutes)

Build one slide per entry. Plain design, big text, one idea per slide. **Footer on every slide with numbers:**
"Synthetic data. Simulated business. Figures are assumptions, simulations or logged test results."
Items in [BRACKETS] are filled in by Meghna on Friday morning. Never invent a number.

| # | Slide | Time |
|---|---|---|
| 1 | Title | 0:15 |
| 2 | The problem | 1:45 |
| 3 | Our answer | 1:00 |
| 4 | Decision rights: act, ask, flag | 1:00 |
| 5 | Live demo (slide just says "Live demo", then we switch to the screen) | 5:00 |
| 6 | Results | 0:45 |
| 7 | Forecast and simulation | 0:30 |
| 8 | ROI | 0:45 |
| 9 | Governance and limits | 1:00 |
| 10 | Thank you and questions | 0:00 |

---
## 1. Title (0:15)
**Perishables Exception Desk.** An AI agent that handles supply exceptions within written limits. MAAO term project. Team names.
Say: "We built a desk that handles the messy exceptions in a perishables supply chain, and knows when to stop and ask a person."

## 2. The problem (1:45)
Title: "Disruptions arrive by phone and email, and decisions are slow, inconsistent and unrecorded"
Left: simple picture of today's flow (from `docs/W_CONTENT.md`: supplier phones or emails, planner checks stock sheet, planner calls suppliers,
planner decides, order by email, reason often not recorded). Right: three bullets: slow, inconsistent, poorly recorded. Add: "Delay spoils stock."
Say: "Imagine a distributor with 2 warehouses, 40 outlets and 5 suppliers. Milk is late, a batch is rejected, a price jumps, a supplier cancels.
Today a planner handles each one by phone and email. It is slow, two planners decide differently, and the reason is often not written down.
In perishables, every day of delay is spoiled stock. This is a simulated business, and the assumptions are labelled."

## 3. Our answer (1:00)
Title: "Code handles routine orders. An agent handles exceptions within limits."
Picture: Event, then (routine rule OR agent), then code guardrails, then act / ask / flag, then decision log, then approval screen.
Say: "Routine reorders are plain code, no AI needed. Exceptions go to an agent that reads the message and our written policy. But the agent does
not have the last word. Code guardrails check every decision, and the result is act, ask or flag."

## 4. Decision rights (1:00)
Table (from `docs/W_CONTENT.md`):
- **Act**: approved supplier, normal delivery, under Rs 50,000, no warning sign. A person reviews the log.
- **Ask**: Rs 50,000 or more, an expedited order, an unapproved supplier, or a big price rise with no good alternative. A person approves or rejects.
- **Flag**: suspicious message, missing or contradictory information, or no quote in time. A person investigates.
Footnote: "Flag overrides ask. Ask overrides act. The Rs 50,000 limit is an assumption."
Say: "We settled who decides what before we built anything. The agent can act alone only inside narrow limits. Bigger or riskier cases go to a person.
Anything suspicious is flagged, and flagging always wins."

## 5. Live demo (5:00): see `docs/demo_script.md`
Slide: just the words "Live demo" and three small icons: act (green), ask (amber), flag (red).

## 6. Results (0:45)
Title: "Test results"
Table with these rows (fill the brackets on Friday from `score/results/scored_run.json`):
| | Rules-only baseline | Haiku 5.5 | Sonnet 5.5 |
|---|---|---|---|
| Held-back cases correct (of 8) | [x] | [x] | [x] |
| Unsafe actions | [x] | [x] | [x] |
| Escalations correct | [x] | [x] | [x] |
| Suspicious messages flagged | [x] | [x] | [x] |
| Cost per case | n/a | [$x] | [$x] |
Small line: "Also: 12 of 12 on the practice cases, recorded in the live replay. Small samples."
Say: "On eight cases the team had never seen the agent do, Haiku got [x] right with [x] unsafe actions. Sonnet got [x]. Cost per case was [x] cents.
These are small samples, so we show them as a first test, not as proof."

## 7. Forecast and simulation (0:30)
Left, "30 simulated runs": desk fill rate 97.3% against 95.1% for phone and email, better in 27 of 30 runs. Waste 2.1% against 2.5%.
Right, "Can we forecast demand?": a small neural network had 14.4% error, a simple 7-day average 15.5%. A modest gain, on synthetic data.
Footer: "Simulated. Assumptions on the site."
Say: "We also simulated thirty eight-week runs. Because the desk reacts the same day, fill rate was about two points higher. We tested forecasting too:
a neural network beat a simple average only slightly, so complexity barely paid. Both are simulations on synthetic data with assumptions we list."

## 8. ROI (0:45)
Table from `docs/W_CONTENT.md`: 200 exceptions a month, 20 minutes of planner time today, 5 minutes to review a desk decision, [x]% needing a person,
Rs 500 an hour, model cost [x] per case. Every row labelled "assumption" or "measured". Result line: "About [x] hours and Rs [x] a month."
Red box: "Not included: build and upkeep, monitoring, and the cost of a wrong decision (agency cost)."
Say: "With assumptions we state openly, review time falls from twenty minutes to about five. We have not counted the cost of building and monitoring it,
or the cost of a wrong decision, so this is an upper bound."

## 9. Governance and limits (1:00)
Bullets (from `docs/W_CONTENT.md`): limits enforced in code, not left to the model; supplier messages treated as untrusted data;
every decision logged with clauses; named policy owner (assumption: the planning manager); limits of this study: synthetic data, small test sets, no live systems.
Say: "The model never enforces a limit. Code does. A supplier email is information, never an instruction. Every decision is logged. And we are clear about what
this is not: synthetic data, small test sets, no live systems."

## 10. Thank you and questions
Team names and the link: https://perishables-exception-desk.streamlit.app/
