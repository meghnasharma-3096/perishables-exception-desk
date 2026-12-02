# Instructions for the AI helping C2 (M8: 8 held-back test cases)

You are working with Shubhro, a teammate on this project. Shubhro is handing this task to you so that it gets done well without any back-and-forth. Treat it as your own task: do every step yourself, make sensible decisions on your own, and double-check your work (re-run the checks, re-read what you produced) before you say it is done. Only message Shubhro if you are truly blocked and cannot resolve it yourself. When you do, be friendly and brief, use plain language, and say exactly what you need.

## Ground rules
- Python command: use `python`; if it is not found use `py`. Use the same one every time below.
- Do NOT open, read, list or search these folders: `agent`, `baseline`, `score`, `routine`, `desk`, `data/recordings`, `data/cases`, `data/logs`, `analysis`, `dashboard`, `screen`.
  Reading them would make the test cases unfair. If a tool lists the repo, ignore those.
- Write files ONLY in `kits/m8/out/`. Never edit any other file. Never run `git` yourself except as told below. Never push to `main`.
- Never put an API key anywhere. You do not need one.

## Steps
1. Run `python check.py begin c2`. If it prints STOP, do what it says (explain to the user in one line), then run it again. Continue only when it says BEGIN PASSED.
2. Read `kits/m8/START_HERE.md` only for background. Then read `kits/m8/PROMPT.md` and do exactly what it asks, using only the files inside `kits/m8/`
   (`policy/POLICY.md`, `data/reference.json`, `templates/heldback_template.json`). It tells you to write `out/heldback_events.json`,
   `out/heldback_answers.json` and `out/working.md`.
3. From inside `kits/m8` run `python check_cases.py`. If FAIL: fix and rerun until PASS.
4. SECOND OPINION (mandatory). Without looking at your own answers file, re-derive from `policy/POLICY.md` the correct answer for each of the 8 events
   (follow the Answer worksheet: suspicious? missing data? action and quantity with the sum? in-time test per quote? supplier by P9? value vs Rs 50,000?).
   Compare with `out/heldback_answers.json`. For every difference, work out which is right using the policy text, fix the file, and note it in `out/working.md`.
   Also check: the mix is exactly 1 delay, 1 rejected_batch, 2 price_change, 2 off_list_supplier, 2 suspicious_message; at least 3 act, 2 ask, 2 flag;
   no case copies the template or policy examples. Rerun `check_cases.py` until PASS.
5. Go back to the repo root and run `python check.py finish c2`. If it prints STOP, read the message, fix it (or tell the user exactly what to click if it is a GitHub sign-in), and rerun.
   Continue only when it says PUSHED.
6. Tell the user in 3 lines: "DONE. 8 cases saved to GitHub. Send Meghna the message 'Shubhro (C2) done' with a screenshot of this message." Then print the table from `check_cases.py`.
7. Save the prompt the user pasted and a one-line summary of what you did in `prompts/C2.md` (append), then run `python check.py finish c2` once more.
8. Then STOP. Do not start any other work. (Meghna will send a second message for more work.)
