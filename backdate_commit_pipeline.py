#!/usr/bin/env python3
"""Interactive backdated commit pipeline for Computer-Networks-Protocols-Lab-Notes.

Creates commits for Day-01 (2025-02-01) .. Day-28 (2025-02-28), staging each
day's files incrementally across N commits per day, then optionally pushes.

Usage:  python backdate_commit_pipeline.py   (run from the extracted repo folder)
"""
import os
import json
import random
import subprocess
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
START = date(2025, 2, 1)
DAYS = 28
TZ = "+05:30"          # IST offset appended to every commit timestamp
CMD_TIMEOUT = 15       # seconds allowed for every git command
PUSH_TIMEOUT = 120     # a network push legitimately needs longer than 15 s
ROOT_FILES = ["README.md", "repo_metadata.json", "backdate_commit_pipeline.py"]

REVISION_NOTES = [
    "Re-read the theory section and tightened the wording.",
    "Cross-checked formulas against the lecture slides.",
    "Added a clarifying remark to the worked example.",
    "Fixed minor typos and improved heading consistency.",
    "Reviewed code comments for clarity.",
    "Re-verified the practice questions and their intent.",
    "Polished the summary and revision checklist.",
    "Improved readability of the protocol description.",
]


def run(args, env=None, check=True, timeout=CMD_TIMEOUT):
    """Run one git command inside the repo with a timeout."""
    try:
        res = subprocess.run(args, cwd=ROOT, env=env, capture_output=True,
                             text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        print(f"  [timeout after {timeout}s] {' '.join(args)}", flush=True)
        raise SystemExit(1)
    if check and res.returncode != 0:
        print(f"  [error] {' '.join(args)}\n  {res.stderr.strip()}", flush=True)
        raise SystemExit(1)
    return res


def ask_int(prompt, default, minimum=1):
    """Prompt for an integer, falling back to the default on empty input."""
    while True:
        raw = input(f"{prompt} [default {default}]: ").strip()
        if not raw:
            return default
        if raw.isdigit() and int(raw) >= minimum:
            return int(raw)
        print(f"  Please enter a whole number >= {minimum}.", flush=True)


def setup_repo():
    """Clean stale locks, initialise git if needed, ensure identity is set."""
    lock = ROOT / ".git" / "index.lock"
    if lock.exists():
        lock.unlink()
        print("Removed stale .git/index.lock", flush=True)
    if not (ROOT / ".git").exists():
        run(["git", "init"])
        if run(["git", "branch", "-M", "main"], check=False).returncode != 0:
            run(["git", "symbolic-ref", "HEAD", "refs/heads/main"])
        print("Initialised new git repository on branch main", flush=True)
    for key in ("user.name", "user.email"):
        if not run(["git", "config", key], check=False).stdout.strip():
            value = ""
            while not value:
                value = input(f"git {key} is not set. Enter a value: ").strip()
            run(["git", "config", key, value])


def set_remote():
    """Ask for the empty GitHub repo URL and register it as origin."""
    url = ""
    while not url:
        url = input("Empty GitHub repository URL: ").strip()
    if run(["git", "remote", "get-url", "origin"], check=False).returncode == 0:
        run(["git", "remote", "set-url", "origin", url])
    else:
        run(["git", "remote", "add", "origin", url])
    print(f"Remote origin -> {url}", flush=True)


def make_times(day, n):
    """Return n sorted daytime datetimes (09:00-21:00) for the given date."""
    seconds = sorted(random.sample(range(9 * 3600, 21 * 3600), n))
    midnight = datetime.combine(day, datetime.min.time())
    return [midnight + timedelta(seconds=s) for s in seconds]


def add_revision_note(readme, rev):
    """Append a clean revision note to a day's README.md."""
    text = readme.read_text(encoding="utf-8").rstrip("\n")
    if "## Revision Notes" not in text:
        text += "\n\n## Revision Notes\n"
    text += f"\n- Revision {rev}: {random.choice(REVISION_NOTES)}\n"
    readme.write_text(text, encoding="utf-8")


def commit(paths, message, when):
    """Stage paths and create one commit with a backdated timestamp."""
    stamp = when.strftime("%Y-%m-%dT%H:%M:%S") + TZ
    env = dict(os.environ, GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp)
    run(["git", "add", "--"] + paths)
    run(["git", "-c", "commit.gpgsign=false", "commit", "--no-verify",
         "-m", message], env=env)


def main():
    print("=== Backdated Commit Pipeline: Computer-Networks-Protocols-Lab-Notes ===",
          flush=True)
    setup_repo()
    set_remote()
    lo = ask_int("Minimum commits per day", 2)
    hi = ask_int("Maximum commits per day", 5)
    if hi < lo:
        print(f"Maximum < minimum; using {lo} for both.", flush=True)
        hi = lo

    summary = []
    for i in range(DAYS):
        day = START + timedelta(days=i)
        folder = f"Day-{i + 1:02d}"
        meta = json.loads((ROOT / folder / "metadata.json").read_text(encoding="utf-8"))
        msgs = meta["commit_messages"]
        files = [f"{folder}/README.md", f"{folder}/network_lab.py",
                 f"{folder}/metadata.json"]
        if i == 0:
            files = ROOT_FILES + files
        n = random.randint(lo, hi)
        k = min(n, len(files))
        groups = [files[j * len(files) // k:(j + 1) * len(files) // k] for j in range(k)]
        times = make_times(day, n)
        print(f"\n[{folder}] {day.isoformat()} -> {n} commit(s)", flush=True)
        for j in range(n):
            if j < k:
                paths = groups[j]
            else:
                add_revision_note(ROOT / folder / "README.md", j - k + 1)
                paths = [f"{folder}/README.md"]
            message = msgs[j % len(msgs)]
            if j >= len(msgs):
                message += f" (revision {j - len(msgs) + 1})"
            commit(paths, message, times[j])
            print(f"  {j + 1}/{n} {times[j].strftime('%H:%M:%S')}{TZ}  {message}",
                  flush=True)
        summary.append((folder, day.isoformat(), n))

    print("\n=== Summary ===", flush=True)
    print(f"{'Day':<8}{'Date':<13}{'Commits':>8}", flush=True)
    for folder, iso, n in summary:
        print(f"{folder:<8}{iso:<13}{n:>8}", flush=True)
    print(f"{'TOTAL':<21}{sum(s[2] for s in summary):>8}", flush=True)

    answer = input("\nPush all commits to origin main now? [y/N]: ").strip().lower()
    if answer == "y":
        print("Pushing...", flush=True)
        run(["git", "push", "-u", "origin", "main"], timeout=PUSH_TIMEOUT)
        print("Push complete.", flush=True)
    else:
        print("Skipped push. Run `git push -u origin main` whenever you are ready.",
              flush=True)


if __name__ == "__main__":
    main()
