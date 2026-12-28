#!/usr/bin/env python3
"""Flags edits to locked pages and to old log lines. Needs only Python and git.

  python3 work/checks/locked_pages.py                                     check everything (also runs after every push)
  python3 work/checks/locked_pages.py --lock PAGE --why "owner's words, date"    lock a page the owner has approved

A checkpoint page is locked from "## Question" down to its LOCK LINE; every other page as a whole.
The locks stand in locks.json. A locked text must stay in the repository word for word. It may move to another
file name if its entry in locks.json names the new place. A changed goal is a new text with a lock of its own."""
import hashlib, json, subprocess, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOCKS = "work/checks/locks.json"
LOGS = ["log/journal.md", "log/runs.md", "log/decisions.md"]


def git(*args):
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None


def locked_part(text):
    if "<!-- LOCK LINE" in text and "\n## Question" in text:
        return text[text.index("\n## Question"):text.index("<!-- LOCK LINE")]
    return text


def digest(text):
    return hashlib.sha256(locked_part(text).encode()).hexdigest()


def read(path):
    p = ROOT / path
    return p.read_bytes().decode("utf-8") if p.exists() else None


def past(path):
    """Every earlier version of a file in the history of this branch, oldest first."""
    for commit in (git("log", "--reverse", "--topo-order", "--format=%H", "--", path) or "").split():
        old = git("show", f"{commit}:{path}")
        if old is not None:
            yield commit[:7], old


def check():
    bad, locks = [], json.loads(read(LOCKS) or "[]")
    now = {(e["page"], e["sha256"]) for e in locks}
    kept = {e["sha256"] for e in locks}
    for commit, old in past(LOCKS):
        for e in json.loads(old):
            if e["sha256"] not in kept:
                bad.append(f"A lock was removed or changed: {e['page']} (it stood in {commit})")
                kept.add(e["sha256"])
    for page, sha in sorted(now):
        text = read(page)
        if text is None:
            bad.append(f"Locked page is missing: {page}")
        elif digest(text) != sha:
            bad.append(f"Locked page was changed: {page}")
    for log in LOGS:
        text = read(log)
        if text is None:
            bad.append(f"Log is missing: {log}")
            continue
        good, where = "", "the start"
        for commit, old in past(log):
            if old.startswith(good.rstrip("\n")):  # it only grew; a version that did not is skipped
                good, where = old, commit
        if not text.startswith(good.rstrip("\n")):
            bad.append(f"Old lines were changed in {log} (compare with {where})")
    for b in bad:
        print("RED  ", b)
    print(f"{len(now)} locked pages, {len(LOGS)} logs: " + (f"{len(bad)} problem(s). Only the owner may change a locked page. Put the old text back." if bad else "all unchanged."))
    return 1 if bad else 0


def lock(page, why):
    text = read(page)
    if text is None:
        sys.exit(f"No such page: {page}")
    locks = json.loads(read(LOCKS) or "[]")
    if any(e["page"] == page for e in locks):
        sys.exit(f"Already locked: {page}")
    locks.append({"page": page, "sha256": digest(text), "locked_on": date.today().isoformat(), "why": why})
    (ROOT / LOCKS).write_text(json.dumps(locks, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Locked:", page)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--lock":
        if len(a) != 4 or a[2] != "--why":
            sys.exit(__doc__)
        lock(a[1], a[3])
    else:
        sys.exit(check())
