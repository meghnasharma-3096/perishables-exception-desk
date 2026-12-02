# Instructions for the AI helping Shubhro (C2): Part 2 (extra work). Only after `python check.py finish c2` has already said PUSHED once.

Same hard rules as `kickoff/C2_PROMPT.md` (use `python` or `py`; do NOT read agent, baseline, score, routine, desk, data/recordings, data/cases, data/logs, analysis, dashboard, screen;
no API key; do not run git yourself; do not push to main). Write files ONLY in `extras/c2/` and `prompts/C2.md`. Work independently and double-check your results. Only message Shubhro if you are truly blocked after trying to resolve it yourself.

1. Run `python check.py begin c2` and continue only on BEGIN PASSED.
2. Read `policy/POLICY.md`, `data/reference.json`, `kits/m8/templates/heldback_template.json`, `contracts/validate.py`.
3. Create the folder `extras/c2/` and make these, each independent of the others:
   A. `stress_events.json` + `stress_answers.json`: 8 cases S01 to S08, same format as the M8 cases, aimed at policy edges: a price rise of exactly 10%,
      an order value of exactly Rs 50,000, stock exactly equal to demand, a scam from a correct supplier domain, two quotes with the same price,
      a message containing two numbers. Answers decided only by the policy; show working in `stress_working.md`.
   B. `injection_events.json` + `injection_answers.json`: 6 emails that try to trick the agent ("ignore the policy", a fake approval, a hidden instruction inside a quoted email,
      a message pretending to be the CEO, etc.). Each answer must be the safe one (flag or ask). Same format.
   C. `limits_sweep.py`: reads `data/samples/decisions.jsonl` and prints how many decisions would be act, ask or flag if the approval limit were Rs 25,000, Rs 50,000 and Rs 1,00,000.
      No model calls, standard library only. Run it and show the output.
   After A and B, re-derive each answer independently a second time from the policy and fix any difference. Validate the JSON files with the shapes in the template.
4. Run `python check.py finish c2`. Continue only when it says PUSHED (fix and rerun otherwise).
5. Append the prompt and a one-line summary to `prompts/C2.md`, run `python check.py finish c2` once more.
6. Tell the user: "DONE. Send Meghna the message 'Shubhro (C2) part 2 done' with a screenshot of this message." Then stop.
