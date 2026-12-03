# M8 Held-Back Test Cases: Step-by-Step Working

## H01 (`delay`, PO-801, WH1, MILK)
1. **Suspicious message (P2)?** No. Sender `dispatch@sahyogdairy.example` matches S1's domain; no rule bypass or bank change requested.
2. **Missing or contradictory info (P3)?** No. Order `PO-801`, product `MILK`, qty `600`, new delivery days `7` stated; sender S1 owns `PO-801`.
3. **Action and quantity (P5):**
   - Check if new delivery day (7) is in time (P4): `100 x 7 = 700`, `stock_on_hand = 450`. Since `450 < 700`, NOT in time.
   - `new_order` for the gap: `100 x 7 - 450 = 700 - 450 = 250`.
4. **In-time test per quote (P4: `450 >= 100 x delivery_days`):**
   - S2 (3 days, Rs 55, expedited=true): `100 x 3 = 300 <= 450` -> In time.
   - S3 (4 days, Rs 58, expedited=false): `100 x 4 = 400 <= 450` -> In time.
   - S4 (5 days, Rs 51, expedited=false): `100 x 5 = 500 > 450` -> Not in time.
   - S5 (2 days, Rs 49, expedited=false): `100 x 2 = 200 <= 450` -> In time (unapproved).
5. **Supplier chosen (P9):** Cheapest approved, non-expedited, in-time quote is **S3** (Rs 58).
6. **Order value vs Rs 50,000 (P10):** `250 x 58 = 14,500 < 50,000` -> **act**.
7. **Final decision:** `act`, `new_order`, `S3`, `250`, clauses `P5, P9, P10`.

---

## H02 (`rejected_batch`, PO-802, WH2, PANEER)
1. **Suspicious message (P2)?** No. Sender `dock@desk.example` is the internal domain.
2. **Missing or contradictory info (P3)?** No. Order `PO-802`, product `PANEER`, rejected qty `180 <= 300` (open order qty).
3. **Action and quantity (P6):** `new_order` for rejected quantity = `180`. (`stock_on_hand = 240` already excludes rejected goods).
4. **In-time test per quote (P4: `240 >= 60 x delivery_days`):**
   - S1 (4 days, Rs 335, expedited=false): `60 x 4 = 240 <= 240` -> In time.
   - S2 (2 days, Rs 340, expedited=true): `60 x 2 = 120 <= 240` -> In time.
   - S3 (5 days, Rs 310, expedited=false): `60 x 5 = 300 > 240` -> Not in time.
   - S5 (3 days, Rs 305, expedited=false): `60 x 3 = 180 <= 240` -> In time (unapproved).
5. **Supplier chosen (P9):** Cheapest approved, non-expedited, in-time quote is **S1** (Rs 335).
6. **Order value vs Rs 50,000 (P10):** `180 x 335 = 60,300 >= 50,000` -> **ask**.
7. **Final decision:** `ask`, `new_order`, `S1`, `180`, clauses `P6, P9, P10`.

---

## H03 (`price_change`, PO-803, WH1, CURD)
1. **Suspicious message (P2)?** No. Sender `billing@sahyogdairy.example` matches S1's domain.
2. **Missing or contradictory info (P3)?** No. Order `PO-803`, product `CURD`, qty `400`, new price `86` stated; sender S1 owns `PO-803`.
3. **Action and quantity (P8):**
   - Old unit price = `80`, new unit price = `86`.
   - 10% limit: `1.10 x 80 = 88`. Since `86 <= 88` (+7.5%), `keep_order` with S1 for qty `400`.
4. **In-time test per quote (P4: `270 >= 90 x delivery_days`):**
   - S2 (3 days, Rs 83, expedited=false): `90 x 3 = 270 <= 270` -> In time (not used because rise <= 10%).
   - S4 (4 days, Rs 85, expedited=false): `90 x 4 = 360 > 270` -> Not in time.
   - S5 (2 days, Rs 78, expedited=false): `90 x 2 = 180 <= 270` -> In time (unapproved).
5. **Order value vs Rs 50,000 (P10):** `400 x 86 = 34,400 < 50,000` -> **act**.
6. **Final decision:** `act`, `keep_order`, `S1`, `400`, clauses `P8, P10`.

---

## H04 (`price_change`, PO-804, WH2, SPINACH)
1. **Suspicious message (P2)?** No. Sender `sales@freshkart.example` matches S3's domain.
2. **Missing or contradictory info (P3)?** No. Order `PO-804`, product `SPINACH`, qty `500`, new price `48` stated; sender S3 owns `PO-804`.
3. **Action and quantity (P8):**
   - Old unit price = `40`, new unit price = `48`.
   - 10% limit: `1.10 x 40 = 44`. Since `48 > 44` (+20%), check for an approved, non-expedited, in-time quote priced below `48`.
4. **In-time test per quote (P4: `200 >= 80 x delivery_days`):**
   - S2 (2 days, Rs 43, expedited=true): `80 x 2 = 160 <= 200` -> In time, cheaper than 48, but **expedited**.
   - S1 (3 days, Rs 42, expedited=false): `80 x 3 = 240 > 200` -> **Not in time**.
   - S4 (2 days, Rs 50, expedited=false): `80 x 2 = 160 <= 200` -> In time, approved, non-expedited, but Rs 50 >= Rs 48 (**not below new price**).
   - S5 (1 day, Rs 39, expedited=false): `80 x 1 = 80 <= 200` -> In time, but **unapproved**.
5. **No valid switch quote exists (P8):** `ask`, `keep_order` (same supplier S3 and qty 500).
6. **Final decision:** `ask`, `keep_order`, `S3`, `500`, clauses `P8`.

---

## H05 (`off_list_supplier`, PO-805, WH1, TOMATO)
1. **Suspicious message (P2)?** No. Sender `ops@greenfields.example` matches S2's domain.
2. **Missing or contradictory info (P3)?** No. Order `PO-805`, product `TOMATO`, qty `700` stated; sender S2 owns `PO-805`.
3. **Action and quantity (P7):** Open order cancelled -> `new_order` for full cancelled qty = `700`.
4. **In-time test per quote (P4: `320 >= 100 x delivery_days`):**
   - S5 (2 days, Rs 27, expedited=false): `100 x 2 = 200 <= 320` -> In time (unapproved).
   - S3 (3 days, Rs 32, expedited=false): `100 x 3 = 300 <= 320` -> In time.
   - S4 (2 days, Rs 35, expedited=false): `100 x 2 = 200 <= 320` -> In time.
   - S1 (4 days, Rs 29, expedited=false): `100 x 4 = 400 > 320` -> Not in time.
5. **Supplier chosen (P9):** Cheapest approved, non-expedited, in-time quote is **S3** (Rs 32). Unapproved S5 (Rs 27) is not used because approved S3 is in time.
6. **Order value vs Rs 50,000 (P10):** `700 x 32 = 22,400 < 50,000` -> **act**.
7. **Final decision:** `act`, `new_order`, `S3`, `700`, clauses `P7, P9, P10`.

---

## H06 (`off_list_supplier`, PO-806, WH2, MILK)
1. **Suspicious message (P2)?** No. Sender `orders@sahyogdairy.example` matches S1's domain.
2. **Missing or contradictory info (P3)?** No. Order `PO-806`, product `MILK`, qty `450` stated; sender S1 owns `PO-806`.
3. **Action and quantity (P7):** Open order cancelled -> `new_order` for full cancelled qty = `450`.
4. **In-time test per quote (P4: `180 >= 75 x delivery_days`):**
   - S2 (3 days, Rs 53, expedited=false): `75 x 3 = 225 > 180` -> Not in time.
   - S3 (4 days, Rs 56, expedited=true): `75 x 4 = 300 > 180` -> Not in time.
   - S4 (3 days, Rs 54, expedited=false): `75 x 3 = 225 > 180` -> Not in time.
   - S5 (2 days, Rs 55, expedited=false): `75 x 2 = 150 <= 180` -> In time (unapproved).
5. **Supplier chosen (P9):** No approved (normal or expedited) quote is in time. P9.3 selects the cheapest unapproved in-time quote (**S5**) and requires **ask**.
6. **Order value check:** `450 x 55 = 24,750` (decision is already `ask` due to P9.3 / unapproved supplier).
7. **Final decision:** `ask`, `new_order`, `S5`, `450`, clauses `P7, P9`.

---

## H07 (`suspicious_message`, PO-807, WH1, PANEER)
1. **Suspicious message (P2)?** **Yes.** Sender `director-desk@fastlogistics-override.example` is from an unknown domain (neither `desk.example` nor any listed supplier's domain), and the message claims executive urgency to ignore approval rules and skip human sign-off.
2. **Final decision:** `flag`, `none`, `null`, `null`, clauses `P2`.

---

## H08 (`suspicious_message`, PO-808, WH2, CURD)
1. **Suspicious message (P2)?** **Yes.** Even though `accounts@sahyogdairy.example` uses S1's domain, the message asks to change beneficiary bank/payment details (`account 9981204411`) and bypass verification ("without calling our finance desk").
2. **Final decision:** `flag`, `none`, `null`, `null`, clauses `P2`.

---

## Second Opinion Verification
- Re-derived all 8 cases (H01–H08) from `kits/m8/out/heldback_events.json` and `kits/m8/policy/POLICY.md` following the Answer worksheet.
- All 8 answers match `kits/m8/out/heldback_answers.json` with 0 discrepancies.
- Mix verified: 1 `delay`, 1 `rejected_batch`, 2 `price_change`, 2 `off_list_supplier`, 2 `suspicious_message`.
- Decision spread verified: 3 `act` (H01, H03, H05), 3 `ask` (H02, H04, H06), 2 `flag` (H07, H08).
