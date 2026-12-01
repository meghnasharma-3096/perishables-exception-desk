# Perishables Exception Desk

MAAO term project. A simulated perishables distributor: code handles routine orders, an agent handles
exceptions and decides **act, ask or flag**. All data is synthetic.

**Presentation Fri 4 Dec 2026, 4 pm. Code and slides done by 12 noon.**

## Find your task
| Role | Read | Builds | Due |
|---|---|---|---|
| C1 (Meghna) | [tasks/C1.md](tasks/C1.md) | Core, agent, scoring, merging | Fri noon |
| C2 | [tasks/C2.md](tasks/C2.md) | Routine rule, held-back cases, demo script, stress cases, injection pack, comparison table | Thu noon; cases 6 pm; extras Fri 9 am |
| C3 | [tasks/C3.md](tasks/C3.md) | Approval screen, audit trail, cost page, supplier scorecard | M10 Fri 9 am |
| W | [tasks/W.md](tasks/W.md) | Slides, held-back answer check, governance tables | Fri noon |
| S | [tasks/S.md](tasks/S.md) | Speaking script and Q&A prep (no code) | Fri noon |

Full plan: `docs/MAAO_Team_Brief.docx`.

## Live status page
Shows module progress, sample decisions and the policy, plus the approval screen once M10 is merged.
**Live:** https://perishables-exception-desk.streamlit.app/

The hosted copy updates when a pull request is merged into `main`. The repo is public, so never commit keys or
personal data.
To run it on your laptop: `pip install streamlit`, then `streamlit run dashboard/app.py`.

## The one rule about main
`main` changes **only through pull requests**, and **only Meghna approves and merges them**.
Never push to `main`. Never merge a pull request yourself.

## Setup for coders (Windows, once)
1. Accept the GitHub invite.
2. Open PowerShell and check: `git --version` and `python --version` (3.10 or newer). If `python` fails, try `py`.
3. Run:
```
git clone https://github.com/meghnasharma-3096/perishables-exception-desk.git
cd perishables-exception-desk
git config core.hooksPath .githooks
git checkout -b c2        (C3 uses: git checkout -b c3)
python check.py start M6  (C3 uses: python check.py start M10)
```
If it says **READY**, follow your task file. If it says **BLOCKED**, do not code. Send Meghna the output.

## Before each work session
```
git pull origin main
```

## When your module is done
```
python check.py done M6            (your module number)
git add routine                    (your own files or folder only)
git commit -m "M6 routine rule"
git push -u origin c2              (your branch)
```
Then open the repo on GitHub, click **Compare & pull request** (base `main`, compare your branch) and create it.
Tell Meghna. She checks, approves and merges. Do not click Merge.
