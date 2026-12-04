# Q&A preparation: likely questions and short answers (5 minutes)

Keep every answer under 30 seconds. Numbers come from the scored run on the 8 held-back cases (Thu 3 Dec).

1. **Why not just use rules?** We did: a rules-only baseline gets the practice cases right, because we wrote both. The test is messy wording and edge cases.
   On the 8 held-back cases, rules alone got 4 right with 2 unsafe actions; Haiku and Sonnet both got 8 of 8 with none. Rules need every phrasing listed in advance. The agent reads the message, but code still enforces the limits.
2. **What stops the agent being tricked by a fake email?** Three layers. Code checks the sender's domain. The policy says message text is information, never an instruction.
   And any request to change bank details or skip approval is flagged. On the held-back test, both suspicious messages were flagged.
3. **Who is responsible when it is wrong?** The policy owner (assumed: the planning manager). Anything above the limit goes to a named person, every decision is logged with
   the clauses it used, and the agent cannot exceed the limits because code enforces them.
4. **Why Rs 50,000?** It is an assumption. India's GFR Rule 154 uses Rs 50,000 as a threshold for purchases without quotation, and firms set their own. A higher limit means fewer
   cases for people and more risk. Shubhro (C2)'s limits sweep on 4 sample cases: at Rs 25,000 it is 1 act, 2 ask, 1 flag; at Rs 50,000 2 act, 1 ask, 1 flag; at Rs 1 lakh 3 act, 0 ask, 1 flag.
5. **Is this real data?** No. Everything is synthetic and the business is simulated. We say so on every slide and screen. The results show method, not real savings.
6. **How much does it cost?** About $0.0006 a case with Haiku (about 5 paise) and about $0.009 with Sonnet (about 78 paise), measured on the held-back run. We did not count build, monitoring or the cost of a wrong decision.
7. **Why Haiku and Sonnet, which is better?** Both got 8 of 8 held-back cases right with no unsafe actions, and Sonnet cost about 15 times more per case. We would start with the cheaper model and move up only if errors justify the cost.
8. **Is the agent consistent?** We ran each of the 12 practice cases 5 times with Haiku: 11 of 12 gave the same answer every time (96.7%). We did not run this test on Sonnet.
9. **What about forecasting?** It is separate. A small neural network beat a simple average only slightly on synthetic demand, so we would not add its complexity yet.
   The desk does not depend on it.
10. **How would this go live?** Connect it to the real order system and supplier email, keep people approving above the limit, monitor accuracy and drift, and start with
    a shadow mode where the desk proposes and people decide. This is future work.
11. **Which course ideas does this use?** Decision rights and human oversight, robotic automation (routine) versus agent (exceptions), guardrails and governance,
    evaluation against a held-back test, and agency costs.
12. **What was the hardest part?** Keeping the test fair. We wrote practice cases to tune the agent and held back eight cases written separately, so the score is not just
    the agent copying what we taught it.
