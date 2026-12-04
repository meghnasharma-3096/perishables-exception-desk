# Rules for every AI coding tool and every coder

Read this, `CONTRACTS.md`, `policy/POLICY.md` and your file in `tasks/` before doing anything.

## 1. Check before code (mandatory)
Before writing **any** code for a module, run `python check.py start <module>`.
- If it prints `READY`, continue.
- If it prints `BLOCKED`, or you cannot run it, **write no code**. Report what is missing and stop.
- If you cannot run commands, ask the user to run it and paste the full output. Continue only if it says `READY`.
- Never fake, stub or rewrite an earlier module to get past the check.

## 2. Pull requests only
- Never commit to or push to `main`, and never force push.
- Push your own branch and open a pull request.
- Only Meghna approves and merges. No AI tool or teammate merges a pull request.

## 3. Edit only your own files
| Role | May edit |
|---|---|
| C1 | `core/`, `agent/`, `baseline/`, `score/`, `desk/`, `data/cases/`, `dashboard/`, `docs/` (including `docs/demo_script.md`) |
| Shubhro (C2) | `kits/m8/out/`, `extras/c2/`, `prompts/C2.md` |
| Chaitanya (C3) | `screen/pages/`, `prompts/C3.md` |

Protected (only C1, with Meghna's approval): `check.py`, `tests/`, `contracts/`, `policy/`,
`data/reference.json`, `data/samples/`, `CONTRACTS.md`, `AGENTS.md`.
If a test or rule seems wrong, stop and tell Meghna. Do not edit it.

## 4. Code
- Python 3.10+. Standard library only, except `streamlit` (screen) and `anthropic` (agent).
- Keep the function names and arguments in `CONTRACTS.md`.
- Read limits and suppliers from `data/reference.json`.
- Keep it small and readable. No extra features.

## 5. Keys, data and honesty
- Only C1 uses the API key, in a local `.env` file. Never commit it. For the v2 rebuild Meghna may share a temporary,
  spend-capped key with her AI coding tool; it is revoked after the presentation.
- Sample records are labelled samples. They never count as results.
- Show only results from real logged runs. Say the data is synthetic.
- Adapt anything borrowed and attribute it.
- Save the prompts you use in `prompts/<your role>.md`; the report needs them.

## 6. Held-back cases
They test the agent fairly. Only Shubhro (C2) writes them (with an AI tool, using `kits/m8`), and saves them to branch `c2` with `python check.py finish c2`. Meghna never merges that branch; she runs `python check.py collect`. The agent was never tuned on them, and C1's tools must not create or guess them.

## 7. Finish
Run `python check.py done <module>`. Only `PASS` means done. Then commit your own files to your branch and open a pull request.
