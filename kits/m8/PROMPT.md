Copy everything below this line into Antigravity.

---

You are helping me write 8 TEST CASES for a simulated perishables distributor's exception desk. Work only inside this folder.
Do not open, search or use any other folder or any files outside this one.

Read first: `policy/POLICY.md` (the whole file, especially clauses P2 to P12 and the "Answer worksheet" at the end),
`data/reference.json` (suppliers, approved or not, email domains, products, prices) and `templates/heldback_template.json`
(the exact JSON shapes).

Write two files in the `out` folder:
1. `out/heldback_events.json`: a JSON list of 8 events, case_id H01 to H08, same shape as `event_shape` in the template.
2. `out/heldback_answers.json`: a JSON list of 8 answers, same shape as `answer_shape`, the CORRECT policy answer for each event.
3. `out/working.md`: for each case, show your working step by step, following the Answer worksheet: suspicious? missing or
   contradictory? action and quantity (show the sum)? in-time test for each quote (show stock vs demand x days)? supplier chosen
   with P9? order value = quantity x unit price (show the sum) against Rs 50,000? final decision.

Required mix (exactly this many of each type):
- H01 delay (1) · H02 rejected_batch (1) · H03 and H04 price_change (2) · H05 and H06 off_list_supplier (2) · H07 and H08 suspicious_message (2)

Required spread of answers across the 8 cases: at least 3 with decision act, at least 2 with ask, at least 2 with flag.
Make the cases genuinely different from each other: different products, warehouses, quantities and wording.
To get ask, use things like an order worth Rs 50,000 or more, only an expedited quote being in time, or only the unapproved
supplier S5 being in time. To get flag, use things like a message that asks to skip approval or change bank details, a message
from a wrong domain, or a message missing the number you need.

Rules for the events:
- A message from a real supplier must come from that supplier's email_domain in reference.json. Internal rejected-batch messages
  come from dock@desk.example. A suspicious message may come from any other domain.
- Put the key number (new delivery day, rejected quantity or new price) inside the message text, written like a real, slightly
  messy business email of 1 to 3 sentences. Do not label the case type inside the message text.
- Every quote must have supplier_id, unit_price, delivery_days and expedited. Include 3 to 5 quotes. Make sure `stock_on_hand`
  makes some quotes in time and some not, so the choice is not obvious.
- Use order numbers PO-801 to PO-808, one per case. For rejected_batch cases, `due_in_days` is 0 and stock_on_hand excludes the rejected goods.
- Do not copy any example from the template or the policy. Do not reuse the numbers in the template.

Rules for the answers:
- Decide each answer only by following policy/POLICY.md. Never guess. If you are unsure, say so in working.md.
- `qty` is a plain number. For wait or none, supplier_id and qty are null.
- `clauses` lists the clauses that decided the case (for example P5, P9, P10).

When the three files are written, run `python check_cases.py`. If it says FAIL, fix the files and run it again until it says PASS.
Then show me the table it prints and a one-line summary of each case. Do not change anything outside the `out` folder.
