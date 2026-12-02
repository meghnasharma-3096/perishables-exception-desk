# C2: write 8 test cases (M8). About 1 to 1.5 hours. No Git needed.

**Do this tonight. Send the two files to Meghna by Thursday 12 noon.**

## Step 1. Check Python (one time)
Open a terminal in this folder and type `python --version`. You need 3.10 or newer.
If it fails, try `py --version`. If neither works, tell Meghna now.

## Step 2. Open ONLY this folder in Antigravity
Open the folder called `m8` (this one), not the whole project. This keeps the AI from reading other parts of the project,
which would make the test unfair.

## Step 3. Paste the prompt
Open `PROMPT.md`, copy everything in it, paste it into Antigravity and send.
Antigravity will write two files into the `out` folder.

## Step 4. Check the files
In the terminal, run:
```
python check_cases.py
```
- It says **FAIL** and lists problems: paste the list back to Antigravity and ask it to fix them. Run again.
- It says **PASS**: it shows a table. Go to Step 5.

## Step 5. Check the answers yourself (10 to 15 minutes)
For each case, open `out/working.md`. Antigravity must have shown its arithmetic for each case. Pick the 3 cases that look
hardest and redo the sum yourself with a calculator using `policy/POLICY.md` (the "Answer worksheet" at the bottom).
If you find a mistake, tell Antigravity exactly what is wrong and run Step 4 again.

## Step 6. Send two files to Meghna
Send these two files (WhatsApp is fine) by **Thursday 12 noon**:
- `out/heldback_events.json`
- `out/heldback_answers.json`

Do not post them anywhere else and do not put them on GitHub. Say "M8 done".
Your other tasks come later in a separate message. M8 is the only urgent one.
