#!/usr/bin/env python3
"""Keep the open daily-refresh pull request mergeable.

The stats job edits data/people.json on main every day, which would leave an older proposal in
conflict. This finds the newest open refresh/* pull request, merges main into its branch and
re-applies only what the proposal added or changed. It leaves that branch checked out.

Prints `pr=<number>`, `branch=<name>` and `sha=<commit>` (empty when no proposal is open).
Needs full git history and the `gh` CLI signed in. Pass --no-push to try it locally.
"""
import json
import subprocess
import sys
from pathlib import Path

KEYS = {"data/people.json": "handle", "data/skills.json": "name", "data/directories.json": "url"}
STATS = {"stats", "stars", "checked"}  # main's numbers are always newer


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()


def rows(ref, path):
    return json.loads(git("show", f"{ref}:{path}"))


def key(row, field):
    return (row.get(field), row.get("repo") if field == "name" else None)


def combine(base, ours, theirs, field):
    """main's rows, plus rows the proposal added and fields it changed."""
    base = {key(r, field): r for r in base}
    out = [dict(r) for r in ours]
    have = {key(r, field): r for r in out}
    for r in theirs:
        k = key(r, field)
        if k not in base:
            if k not in have:
                out.append(r)
        elif k in have:
            for f, v in r.items():
                if f not in STATS and v != base[k].get(f):
                    have[k][f] = v
    return out


def dump(data):
    return "[\n" + ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in data) + "\n]\n"


def main():
    prs = json.loads(subprocess.run(["gh", "pr", "list", "--state", "open", "--limit", "100", "--json", "number,headRefName,isCrossRepository"],
                                    check=True, capture_output=True, text=True).stdout)
    prs = [p for p in prs if p["headRefName"].startswith("refresh/") and not p["isCrossRepository"]]
    if not prs:
        print("pr=\nbranch=\nsha=")
        return
    pr = max(prs, key=lambda p: p["number"])
    branch = pr["headRefName"]
    git("fetch", "-q", "origin", "main", branch)
    theirs = f"origin/{branch}"
    git("checkout", "-q", "-B", branch, theirs)
    if git("rev-list", "--count", f"{theirs}..origin/main") != "0":
        base = git("merge-base", "origin/main", theirs)
        merged = {}
        for path, field in KEYS.items():
            ours = rows("origin/main", path)
            both = combine(rows(base, path), ours, rows(theirs, path), field)
            merged[path] = git("show", f"origin/main:{path}") + "\n" if both == ours else dump(both)
        git("merge", "-q", "--no-commit", "--no-ff", "-X", "theirs", "origin/main")
        for path, text in merged.items():
            Path(path).write_text(text)
        git("add", "-A", "data")
        git("commit", "-q", "-m", "Bring the proposal up to date with main")
        if "--no-push" not in sys.argv:
            git("push", "-q", "origin", branch)
    print(f"pr={pr['number']}\nbranch={branch}\nsha={git('rev-parse', 'HEAD')}")


if __name__ == "__main__":
    main()
