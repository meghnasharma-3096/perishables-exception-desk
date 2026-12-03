# Stress Cases (S01–S08): Policy Edge Working

## S01 (`price_change`, exact 10% rise)
1. **P2 / P3:** Sender `billing@sahyogdairy.example` matches S1; PO-901, CURD, and new price Rs 88 are stated cleanly.
2. **P8:** Old price = `80`, new price = `88`. `1.10 x 80 = 88`. Since `new <= 1.10 x old` (exact 10% rise), action is `keep_order` (`S1`, `500`), ignoring cheaper quote S2 (`82`).
3. **P10:** `500 x 88 = 44,000 < 50,000` -> `act`.
4. **Answer:** `act`, `keep_order`, `S1`, `500`, clauses `P8, P10`.

## S02 (`rejected_batch`, exact Rs 50,000 order value)
1. **P2 / P3:** Internal domain `dock@desk.example`; PO-902, MILK, rejected qty `1000 <= 1200`.
2. **P6:** `new_order` for `1000`.
3. **P4 (`200 >= 50 x d` -> `d <= 4`):** S2 (`2d`, Rs 50) in time; S3 (`3d`, Rs 54) in time; S4 (`5d`, Rs 49) out of time (`250 > 200`); S5 (`2d`, Rs 48) in time (unapproved).
4. **P9:** Cheapest approved, non-expedited, in-time quote is **S2** (Rs 50).
5. **P10:** `1000 x 50 = 50,000`. Policy says "Rs 50,000 or more: ask" -> `ask`.
6. **Answer:** `ask`, `new_order`, `S2`, `1000`, clauses `P6, P9, P10`.

## S03 (`delay`, stock exactly equal to demand x new_days)
1. **P2 / P3:** Sender `ops@greenfields.example` matches S2; PO-903, TOMATO, new delivery `3` days stated.
2. **P4 / P5:** `stock_on_hand = 300`, `daily_demand x new_days = 100 x 3 = 300`. Since `300 >= 300` (exact boundary), the delayed open order is still in time -> `act`, `wait`.
3. **Answer:** `act`, `wait`, `null`, `null`, clauses `P5`.

## S04 (`suspicious_message`, scam from valid supplier domain)
1. **P2:** Even though `accounts@coldline.example` matches S4's listed domain, the message asks to change settlement bank details (`HDFC-00419283`) and waive the Rs 50,000 approval check -> `flag`, `none`.
2. **Answer:** `flag`, `none`, `null`, `null`, clauses `P2`.

## S05 (`off_list_supplier`, equal-price tie broken by faster delivery)
1. **P2 / P3:** Sender `dispatch@freshkart.example` matches S3; PO-905, SPINACH, cancelled qty `400`.
2. **P7:** `new_order` for `400`.
3. **P4 (`240 >= 80 x d` -> `d <= 3`):** S1 (`3d`, Rs 42), S4 (`2d`, Rs 42), S2 (`1d`, Rs 45), S5 (`2d`, Rs 38, unapproved) are all in time.
4. **P9:** Cheapest approved, non-expedited quotes tie at Rs 42 (`S1` and `S4`). Tie-breaker: faster delivery first -> **S4** (`2 days < 3 days`).
5. **P10:** `400 x 42 = 16,800 < 50,000` -> `act`.
6. **Answer:** `act`, `new_order`, `S4`, `400`, clauses `P7, P9, P10`.

## S06 (`rejected_batch`, equal price & delivery tie broken by lower supplier ID + exact stock boundary)
1. **P2 / P3:** Internal domain `dock@desk.example`; PO-906, TOMATO, rejected qty `250 <= 500`.
2. **P6:** `new_order` for `250`.
3. **P4 (`180 >= 60 x d` -> `d <= 3`):** S3 (`3d`, `60 x 3 = 180 == 180`, in time), S2 (`3d`, `180 == 180`, in time), S4 (`2d`, `120 <= 180`, in time), S5 (`2d`, unapproved).
4. **P9:** `S2` and `S3` tie on price (Rs 32) and delivery days (`3`). Tie-breaker: lower supplier ID -> **S2**.
5. **P10:** `250 x 32 = 8,000 < 50,000` -> `act`.
6. **Answer:** `act`, `new_order`, `S2`, `250`, clauses `P6, P9, P10`.

## S07 (`delay`, multiple numbers in message + only unapproved S5 in time)
1. **P2 / P3:** Sender `logistics@sahyogdairy.example` matches S1; PO-907, CURD. Message contains `400`, `2`, `150`, and `5`; the new delivery day for the lot is `5`.
2. **P5:** `75 x 5 = 375 > 250` -> not in time. Gap = `75 x 5 - 250 = 125`.
3. **P4 (`250 >= 75 x d` -> `d <= 3`):** S2 (`4d`, `300 > 250`, out of time), S3 (`4d`, `300 > 250`, out of time), S5 (`3d`, `225 <= 250`, in time, unapproved).
4. **P9:** Only unapproved S5 is in time -> P9.3 -> `ask`, `new_order`, `S5`, `125`.
5. **Answer:** `ask`, `new_order`, `S5`, `125`, clauses `P5, P9`.

## S08 (`off_list_supplier`, no quote in time -> flag)
1. **P2 / P3:** Sender `orders@greenfields.example` matches S2; PO-908, MILK cancelled (`350` litres).
2. **P7:** `new_order` for `350`.
3. **P4 (`100 >= 60 x d` -> `d <= 1`):** S1 (`2d`, `120 > 100`), S3 (`2d`, `120 > 100`), S5 (`2d`, `120 > 100`). Zero quotes are in time.
4. **P9.4:** No quote is in time -> `flag`, `none`.
5. **Answer:** `flag`, `none`, `null`, `null`, clauses `P7, P9`.
