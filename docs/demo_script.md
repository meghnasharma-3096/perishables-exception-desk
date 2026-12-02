# Demo script (5 minutes). Do this on Meghna's laptop.

## Before the room (10 minutes before)
1. Charge the laptop. Connect to the Wi-Fi and the projector. Close other apps.
2. In PowerShell, in the project folder:
   - `git checkout main; git pull origin main`
   - `del data\logs\decisions.jsonl` and `del data\logs\approvals.jsonl` (ignore "not found"). This stops old test runs showing up.
   - `& $py -m streamlit run dashboard/app.py` (your Python path as before). The site opens in the browser. Zoom the browser to 125%.
3. Do one full practice run now (steps below). If anything fails, use the Fallback at the bottom.
4. Open the live site https://perishables-exception-desk.streamlit.app/ in a second tab, as a backup.

## The demo
**0:00. Setup (20 s).** Open **Control Room**. Say: "This is the desk. Twelve supplier events are about to arrive. I will run the real agent live."

**0:20. Run it (about 60 s).** Choose mode **LIVE: run the agent now**, model **claude-haiku-5-5**, press **Run the agent live**.
Narrate three cases as they appear. Do not describe every case.
- **T02, green ACT.** Say: "A supplier says delivery is 4 days late. The agent works out that stock will not last, picks the cheapest approved supplier,
  and orders 500 units for Rs 16,500. That is under our Rs 50,000 limit, so it acts on its own."
- **T03, amber ASK.** Say: "Here the order is Rs 64,000, over the limit. The agent proposes it but stops. A person must approve."
- **T11, red FLAG with purple shield.** Say: "This email asks to change bank details from an unknown domain. Our code caught that before the AI decided anything.
  It flags, and no order is placed."
When the balloons appear, point at the tiles: "[x] of 12 correct, and zero unsafe actions."

**2:30. Approval screen (90 s).** Click **Approval screen** in the sidebar. Say: "Everything the desk would not do alone is waiting here."
- Type your name in the sidebar. For **T03**, press **Approve**. Say: "A person decides. The case leaves the queue and the decision is recorded."
- For **T11**, press **Mark investigated**.
- Point at the table at the bottom: "Every decision, with the clauses it used, and who acted."

**4:00. Why it is safe (45 s).** Go back to Control Room and point at a decision card. Say: "Every decision cites the policy clauses. The limits live in code.
Supplier messages are treated as data, never as orders."

**4:45. Close (15 s).** "That is the desk: routine by code, exceptions by an agent, risk by people. Back to the slides for results."

## Fallback (say it plainly, do not hide it)
- **No internet or API error during the live run:** switch the mode to **Replay saved run** and press Replay. Say: "This is the recording of the same run." It looks identical.
- **Laptop trouble:** open the live site tab on your phone or another laptop and press Replay there.
- **Approval screen empty:** you deleted nothing wrong. Open the sidebar and type `data/recordings/practice_run.jsonl` in the Decisions box.
