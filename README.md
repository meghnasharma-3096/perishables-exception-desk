# Perishables Exception Desk

MAAO term project. A simulated perishables distributor: code handles routine orders, an agent handles
exceptions and decides **act, ask or flag**. All data is synthetic.

**Presentation Fri 4 Dec 2026, 4 pm. Code and slides done by 12 noon.**

## Find your task
| Role | Read | Builds | Due |
|---|---|---|---|
| C1 (Meghna) | [tasks/C1.md](tasks/C1.md) | Core, agent, scoring, merging, demo, forecasting and simulation | Fri noon |
| Shubhro (C2) | [tasks/C2.md](tasks/C2.md) · kit: [kits/m8](kits/m8/START_HERE.md) | 8 held-back cases (urgent), then stress cases, injection pack, limits sweep | M8 Thu noon; rest Fri 9 am |
| Chaitanya (C3) | [tasks/C3.md](tasks/C3.md) | Six extra screens (audit trail, cost, ROI, what-if, case library, process map) | Fri noon |
| Mayuri and Karishma (W) | [tasks/W.md](tasks/W.md) | Slides from the outline, and admin | Fri noon |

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

**Shubhro (C2) and Chaitanya (C3): ignore everything below. Open `START_HERE_C2.md` or `START_HERE_C3.md` in this folder.**

## Setup for coders (Windows, once)
1. Accept the GitHub invite.
2. Open PowerShell and check: `git --version` and `python --version` (3.10 or newer). If `python` fails, try `py`.
3. Run:
```
git clone https://github.com/meghnasharma-3096/perishables-exception-desk.git
cd perishables-exception-desk
git config core.hooksPath .githooks
git checkout -b c2        (Chaitanya (C3) uses: git checkout -b c3)
python check.py start M6  (Chaitanya (C3) uses: python check.py start M10)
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
