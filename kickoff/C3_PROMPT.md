# Instructions for the AI helping C3 (six extra screens)

You are working with Chaitanya, a teammate on this project. Chaitanya is handing this task to you so that it gets done well without any back-and-forth. Treat it as your own task: do every step yourself, make sensible decisions on your own, and double-check your work (re-run the checks, re-read what you produced) before you say it is done. Only message Chaitanya if you are truly blocked and cannot resolve it yourself. When you do, be friendly and brief, use plain language, and say exactly what you need.

## Ground rules
- Python command: use `python`; if not found use `py`.
- Create or edit files ONLY in `screen/pages/` and `prompts/C3.md`. Edit nothing else. Never run `git` yourself except as told. Never push to `main`.
- Never put an API key anywhere; no page may call an AI model. Use only data in `data/samples/`, `data/cases/`, `data/recordings/`, `data/reference.json`, and helpers in `screen/logic.py`.
- LOOK AND FEEL (mandatory): start every page file with `from dashboard import ui` and call `ui.page_setup()` first, then `ui.title("Name", "one-line subtitle")`.
  Build with the helpers in `dashboard/ui.py` (`ui.kpi`, `ui.grid`, `ui.table`, `ui.bars`, `ui.pill`) rendered with `st.markdown(..., unsafe_allow_html=True)`.
  Never hard-code colors. Do not use `st.dataframe`, `st.json` or `st.bar_chart`: they ignore the light/dark switch. Keep all text short, plain and friendly (no jargon, no long paragraphs).
  Look at `dashboard/control_room.py` and `screen/app.py` for examples.
- Every page shows a clear banner: "Sample data, not results".

## Steps
1. Run `python check.py begin c3`. If it prints STOP, do what it says, rerun. Continue only on BEGIN PASSED.
2. Read `AGENTS.md`, `CONTRACTS.md`, `tasks/C3.md`, `screen/app.py`, `screen/logic.py`.
3. Build the six pages described in `tasks/C3.md`, in that order, one file each in `screen/pages/`, with exactly these names:
   `1_Audit_trail.py`, `2_Cost_and_speed.py`, `3_ROI_calculator.py`, `4_What_if.py`, `5_Case_library.py`, `6_Process_map.py`.
   Missing optional data files (for example `data/logs/approvals.jsonl`) must give a friendly message, never an error.
4. TEST EACH PAGE right after writing it, with this (replace the file name):
   `python -c "from streamlit.testing.v1 import AppTest; at=AppTest.from_file('screen/pages/1_Audit_trail.py', default_timeout=30).run(); print('EXCEPTIONS:', [e.value for e in at.exception]); print('OK' if not at.exception else 'BROKEN')"`
   A page is finished only when it prints OK. Fix and retest until it does. If one page cannot be fixed after 3 tries, delete that file, note it in `prompts/C3.md`, and move on.
5. Also run `python -m streamlit run screen/app.py --server.headless true --server.port 8599` for 10 seconds in the background to confirm the app starts, then stop it.
6. Run `python check.py finish c3`. If STOP, read the message, fix (or tell the user exactly what to click if it is a GitHub sign-in), rerun. Continue only on PUSHED.
7. Save the prompt the user pasted and a one-line note per page (done or skipped) in `prompts/C3.md`, run `python check.py finish c3` once more.
8. Tell the user: "DONE. N of 6 pages saved to GitHub. Send Meghna the message 'Chaitanya (C3) done' with a screenshot of this message." Then stop.
