"""Prerequisite and done checks. Protected file: only C1 changes it.

  python check.py start M6   may I start coding M6?
  python check.py done M6    is M6 finished?
  python check.py status     what is ready?
  python check.py setup      is my computer set up correctly? (Python, Git, packages)
  python check.py begin c2   (or c3)  one command: checks the computer, makes your branch, installs packages
  python check.py finish c2  (or c3)  one command: checks your work, saves ONLY your files, pushes your branch
  python check.py collect    (Meghna only) pulls C2's 8 cases from branch c2 into heldback/
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# id: (owner, name, needs, files, test module)
MODULES = {
    "M0": ("C1", "Starter kit and approved policy", [],
           ["policy/POLICY.md", "data/reference.json", "contracts/validate.py", "data/samples/events.json",
            "data/samples/decisions.jsonl", "data/samples/answers.json"], "tests.test_m0"),
    "M1": ("C1", "Event database and policy lookup", ["M0"], ["core/events.py", "core/policy.py"], "tests.test_m1"),
    "M2": ("C1", "12 practice cases", ["M0"],
           ["data/cases/practice_events.json", "data/cases/practice_answers.json"], "tests.test_m2"),
    "M3": ("C1", "Agent, guardrails, decision log", ["M1", "M2"],
           ["agent/run.py", "agent/guardrails.py"], "tests.test_m3"),
    "M4": ("C1", "Rules baseline", ["M0"], ["baseline/rules.py"], "tests.test_m4"),
    "M5": ("C1", "Scorer", ["M2"], ["score/scorer.py"], "tests.test_m5"),
    "M6": ("C1", "Routine-order rule", ["M0"], ["routine/rule.py"], "tests.test_m6"),
    "M7": ("C1", "Full flow", ["M3", "M6"], ["desk/flow.py"], "tests.test_m7"),
    "M8": ("C2", "8 held-back cases", ["M0"],
           ["heldback/heldback_events.json", "heldback/heldback_answers.json"], "tests.test_m8"),
    "M9": ("C1", "Scored run and backup recording", ["M4", "M5", "M7", "M8"],
           ["score/results/scored_run.json"], None),
    "M10": ("C1", "Approval screen", ["M0"], ["screen/logic.py", "screen/app.py"], "tests.test_m10"),
    "M11": ("C1", "Screen merged", ["M3", "M10"], [], "tests.test_m11"),
}
PROTECTED = ["check.py", "tests", "contracts", "policy", "data/reference.json", "data/samples",
             "CONTRACTS.md", "AGENTS.md", ".githooks", ".github", ".gitattributes"]


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def all_needs(mid):
    found = []
    for need in MODULES[mid][2]:
        for item in all_needs(need) + [need]:
            if item not in found:
                found.append(item)
    return found


def problems(mid, must_be_committed):
    _, _, _, files, test = MODULES[mid]
    missing = [f for f in files if not (ROOT / f).is_file()]
    if missing:
        return [f"missing file: {f}" for f in missing]
    if must_be_committed:
        untracked = [f for f in files if git("ls-files", "--error-unmatch", f).returncode != 0]
        if untracked:
            return [f"not committed to the repo: {f}" for f in untracked]
    if test:
        run = subprocess.run([sys.executable, "-m", "unittest", test], cwd=ROOT, capture_output=True, text=True)
        if run.returncode != 0:
            tail = "\n      ".join(run.stderr.strip().splitlines()[-12:])
            return [f"test {test} fails:\n      {tail}"]
    return []


def check_needs(mid):
    ok = True
    for need in all_needs(mid):
        found = problems(need, must_be_committed=True)
        print(f"  {need} {MODULES[need][1]}: {'OK' if not found else 'NOT READY'}")
        for line in found:
            print(f"    - {line}")
        ok = ok and not found
    return ok


def changed_protected():
    base = git("merge-base", "origin/main", "HEAD")
    if base.returncode != 0:
        return []
    diff = git("diff", "--name-only", base.stdout.strip(), "--", *PROTECTED)
    return diff.stdout.split()


def setup_check():
    """Plain checks with a one-line fix for each problem."""
    import importlib.util
    results = []

    def add(ok, label, fix):
        results.append(ok)
        print(("OK   " if ok else "FAIL ") + label + ("" if ok else f"\n       Fix: {fix}"))

    add(sys.version_info >= (3, 10), f"Python {sys.version_info.major}.{sys.version_info.minor} (need 3.10 or newer)",
        "install Python 3.10+ from python.org, tick 'Add to PATH', then reopen the terminal")
    version = git("--version")
    add(version.returncode == 0, "Git is installed", "install Git from git-scm.com, then reopen the terminal")
    if version.returncode == 0:
        name, email = git("config", "user.name").stdout.strip(), git("config", "user.email").stdout.strip()
        add(bool(name and email), "Git knows your name and email",
            'run: git config --global user.name "Your Name"  and  git config --global user.email "you@example.com"')
        add(git("rev-parse", "--is-inside-work-tree").returncode == 0, "This folder is the project repo (not a download)",
            "use: git clone https://github.com/meghnasharma-3096/perishables-exception-desk")
        branch = git("branch", "--show-current").stdout.strip()
        add(branch not in ("main", "master", ""), f"You are on your own branch ({branch or 'none'}), not main",
            "run: git checkout -b c2   (C3 uses c3)")
        remote = git("remote", "get-url", "origin")
        add(remote.returncode == 0 and "perishables-exception-desk" in remote.stdout, "The remote points at the project repo",
            "ask Meghna")
    for package in ("streamlit", "anthropic"):
        add(importlib.util.find_spec(package) is not None, f"Package {package} is installed",
            f"run: python -m pip install {package}   (or: py -m pip install {package})")
    add((ROOT / "policy" / "POLICY.md").is_file(), "Project files are present", "run: git pull origin main")
    print("\nALL GOOD." if all(results) else "\nFix the FAIL lines above, run this again, and send Meghna a screenshot if it still fails.")
    return 0 if all(results) else 1

REPO_URL = "https://github.com/meghnasharma-3096/perishables-exception-desk"
ROLES = {
    "c2": ["kits/m8/out/", "extras/c2/", "prompts/C2.md"],
    "c3": ["screen/pages/", "prompts/C3.md"],
}


def need_role(argv):
    if len(argv) != 3 or argv[2].lower() not in ROLES:
        print("Say who you are: c2 or c3. Example:  python check.py", argv[1], "c2")
        return None
    return argv[2].lower()


def begin(role):
    print(f"BEGIN for {role.upper()}\n")
    if sys.version_info < (3, 10):
        print("STOP: Python is older than 3.10. Install Python 3.10+ from python.org (tick 'Add to PATH'), reopen the terminal, run again.")
        return 1
    if git("--version").returncode != 0:
        print("STOP: Git is not installed. Install it from git-scm.com, reopen the terminal, run again.")
        return 1
    if git("rev-parse", "--is-inside-work-tree").returncode != 0:
        print(f"STOP: this folder is not the project. Use: git clone {REPO_URL}")
        return 1
    if not (git("config", "user.name").stdout.strip() and git("config", "user.email").stdout.strip()):
        print('STOP: Git does not know who you are. Run these two lines with YOUR name and email, then run this again:\n'
              '  git config --global user.name "Your Name"\n  git config --global user.email "you@example.com"')
        return 1
    git("config", "core.hooksPath", ".githooks")
    current = git("branch", "--show-current").stdout.strip()
    if current != role:
        fetched = git("fetch", "origin")
        if fetched.returncode != 0:
            print("STOP: cannot reach GitHub. Check the internet and that you accepted the invitation. Message:", fetched.stderr.strip())
            return 1
        if git("checkout", role).returncode != 0:
            if git("checkout", "-b", role, "origin/main").returncode != 0:
                print("STOP: could not create your branch. Send Meghna a screenshot of this.")
                return 1
        print(f"OK   you are now on your own branch: {role}")
    else:
        print(f"OK   already on your branch: {role}")
    if role == "c3":
        run = subprocess.run([sys.executable, "-m", "pip", "install", "streamlit", "anthropic"], cwd=ROOT)
        if run.returncode != 0:
            print("STOP: package install failed. Send Meghna a screenshot of this.")
            return 1
    print("\nOK   Python, Git, name and email are fine.")
    if role == "c2":
        print("YOUR FOLDER IS kits/m8. Work ONLY there. Do not open or read any other folder.")
    else:
        print("YOUR FOLDER IS screen/pages. Create new files only there.")
    print("BEGIN PASSED. You may start.")
    return 0


def status_lines():
    out = git("status", "--porcelain", "-uall").stdout.splitlines()
    return [line[3:].strip().strip('"') for line in out if line.strip()]


def finish(role):
    import py_compile
    print(f"FINISH for {role.upper()}\n")
    current = git("branch", "--show-current").stdout.strip()
    if current == "main":
        if git("checkout", "-b", role).returncode == 0:
            print(f"(you were on main by mistake; moved your work to branch {role})")
            current = role
    if current != role:
        print(f"STOP: you are on branch '{current}', not '{role}'. Run: python check.py begin {role}   then run finish again. Do not push.")
        return 1
    allowed = ROLES[role]
    problems_found = []
    if role == "c2":
        out = ROOT / "kits" / "m8" / "out"
        have_m8 = (out / "heldback_events.json").is_file() or (out / "heldback_answers.json").is_file()
        extras = ROOT / "extras" / "c2"
        if not have_m8 and not extras.is_dir():
            print("STOP: no work found. The 8 cases must be in kits/m8/out/ (heldback_events.json and heldback_answers.json).")
            return 1
        if have_m8:
            check = subprocess.run([sys.executable, str(ROOT / "kits" / "m8" / "check_cases.py")], capture_output=True, text=True)
            print(check.stdout.strip())
            if check.returncode != 0:
                print("\nSTOP: the 8 cases do not pass. Paste the list above to your AI and ask it to fix the files in kits/m8/out, then run finish again.")
                return 1
        if extras.is_dir():
            for f in extras.rglob("*.json"):
                try:
                    json.loads(f.read_text(encoding="utf-8"))
                except ValueError as err:
                    problems_found.append(f"{f.relative_to(ROOT)} is not valid JSON ({err})")
            for f in extras.rglob("*.py"):
                try:
                    py_compile.compile(str(f), doraise=True)
                except py_compile.PyCompileError as err:
                    problems_found.append(f"{f.relative_to(ROOT)} has a Python error: {err.msg.strip().splitlines()[-1]}")
    else:
        pages = sorted((ROOT / "screen" / "pages").glob("*.py")) if (ROOT / "screen" / "pages").is_dir() else []
        if not pages:
            print("STOP: no pages found. Pages must be files inside screen/pages/ (for example 1_Audit_trail.py).")
            return 1
        for f in pages:
            try:
                py_compile.compile(str(f), doraise=True)
                print(f"OK   {f.name}")
            except py_compile.PyCompileError as err:
                problems_found.append(f"{f.name} has a Python error: {err.msg.strip().splitlines()[-1]}")
    if problems_found:
        print("\nSTOP: fix these with your AI, then run finish again:")
        for line in problems_found:
            print("  -", line)
        return 1
    stray = [p for p in status_lines() if not any(p == a.rstrip("/") or p.startswith(a) for a in allowed)]
    if stray:
        print("\nNote: these other files changed. They will NOT be saved or sent (that is fine):")
        for p in stray[:15]:
            print("  ", p)
    to_add = [a for a in allowed if (ROOT / a).exists()]
    git("add", "-f", *to_add)
    if git("diff", "--cached", "--quiet").returncode != 0:
        commit = git("commit", "-m", f"{role.upper()}: work")
        if commit.returncode != 0:
            print("STOP: commit failed:", commit.stderr.strip() or commit.stdout.strip())
            return 1
        print("\nOK   your work is saved.")
    else:
        print("\nOK   nothing new to save (already saved). Pushing anyway.")
    push = git("push", "-u", "origin", role)
    if push.returncode != 0:
        print("\nSTOP: push failed. Message from GitHub:\n", push.stderr.strip())
        print("Most common fixes: (1) a browser window may have opened asking you to sign in to GitHub: sign in with the account that accepted the "
              "invitation and run finish again; (2) you have not accepted the invitation; (3) no internet. Else screenshot this to Meghna.")
        return 1
    print("\nOK   PUSHED to GitHub.")
    print("\nDONE. Now send Meghna this one message:  '%s done'  (and a screenshot of this screen)." % role.upper())
    print(f"Optional: open {REPO_URL}/pull/new/{role} and click Create pull request. Do NOT click Merge.")
    return 0


def collect():
    """Meghna only: bring C2's held-back cases into the git-ignored heldback/ folder."""
    import shutil
    if git("fetch", "origin", "c2").returncode != 0:
        print("c2 branch not found on GitHub yet. C2 has not run 'python check.py finish c2'.")
        return 1
    if git("checkout", "origin/c2", "--", "kits/m8/out").returncode != 0:
        print("c2 branch has no kits/m8/out files yet.")
        return 1
    git("reset", "-q", "kits/m8/out")
    check = subprocess.run([sys.executable, str(ROOT / "kits" / "m8" / "check_cases.py")], capture_output=True, text=True)
    print(check.stdout.strip() or check.stderr.strip())
    if check.returncode != 0:
        print("\nFAIL: do not use these files. Ask C2 to fix and run finish again.")
        return 1
    target = ROOT / "heldback"
    target.mkdir(exist_ok=True)
    for name in ("heldback_events.json", "heldback_answers.json"):
        shutil.copy(ROOT / "kits" / "m8" / "out" / name, target / name)
    print("\nCopied into heldback/. Spot-check 3 cases against kits/m8/out/working.md, then run: python check.py done M8")
    return 0


def main(argv):
    if len(argv) == 2 and argv[1] == "setup":
        return setup_check()
    if len(argv) == 2 and argv[1] == "collect":
        return collect()
    if len(argv) >= 2 and argv[1] in ("begin", "finish"):
        role = need_role(argv)
        if role is None:
            return 2
        return begin(role) if argv[1] == "begin" else finish(role)
    if len(argv) == 2 and argv[1] == "status":
        for mid, info in MODULES.items():
            state = "ready" if not problems(mid, must_be_committed=True) else "not ready"
            print(f"{mid:4} {info[0]}  {state:10} {info[1]}")
        return 0
    if len(argv) != 3 or argv[1] not in ("start", "done") or argv[2].upper() not in MODULES:
        print(__doc__)
        return 2
    command, mid = argv[1], argv[2].upper()
    owner, name = MODULES[mid][:2]
    print(f"{command.upper()} check for {mid} ({name}), owner {owner}")
    needs_ok = check_needs(mid)
    if command == "start":
        if needs_ok:
            print(f"READY: you may code {mid}.")
            return 0
        print(f"BLOCKED: do NOT write any code for {mid}. Run 'git pull origin main', then check again.")
        return 1
    found = problems(mid, must_be_committed=False)
    if owner != "C1":
        found += [f"protected file changed (undo it): {f}" for f in changed_protected()]
    for line in found:
        print(f"  - {line}")
    if needs_ok and not found:
        print(f"PASS: {mid} is done.")
        return 0
    print(f"FAIL: {mid} is not done.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
