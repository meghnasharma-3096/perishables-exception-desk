"""Prerequisite and done checks. Protected file: only C1 changes it.

  python check.py start M6   may I start coding M6?
  python check.py done M6    is M6 finished?
  python check.py status     what is ready?
  python check.py setup      is my computer set up correctly? (Python, Git, packages)
"""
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
    "M6": ("C2", "Routine-order rule", ["M0"], ["routine/rule.py"], "tests.test_m6"),
    "M7": ("C1", "Full flow", ["M3", "M6"], ["desk/flow.py"], "tests.test_m7"),
    "M8": ("C2", "8 held-back cases", ["M0"],
           ["heldback/heldback_events.json", "heldback/heldback_answers.json"], "tests.test_m8"),
    "M9": ("C1", "Scored run and backup recording", ["M4", "M5", "M7", "M8"],
           ["score/results/scored_run.json"], None),
    "M10": ("C3", "Approval screen", ["M0"], ["screen/logic.py", "screen/app.py"], "tests.test_m10"),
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


def main(argv):
    if len(argv) == 2 and argv[1] == "setup":
        return setup_check()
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
