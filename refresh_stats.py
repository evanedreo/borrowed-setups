#!/usr/bin/env python3
"""Refresh GitHub numbers in data/people.json: followers, past-year contributions,
join year and repo stars. Needs the `gh` CLI signed in (GH_TOKEN in Actions).

Only numbers change; nothing is added or removed. Prints what changed.
"""
import datetime
import json
import subprocess
from pathlib import Path

PATH = Path(__file__).resolve().parent / "data" / "people.json"
Q = """query($l:String!,$o:String!,$n:String!){
  user(login:$l){followers{totalCount} createdAt contributionsCollection{contributionCalendar{totalContributions}}}
  repository(owner:$o,name:$n){stargazerCount}
}"""


def gql(login, owner, name):
    r = subprocess.run(["gh", "api", "graphql", "-f", f"query={Q}", "-f", f"l={login}", "-f", f"o={owner}", "-f", f"n={name}"],
                       capture_output=True, text=True)
    try:
        return json.loads(r.stdout).get("data") or {}
    except json.JSONDecodeError:
        return {}


def fmt_stars(n):
    if n >= 1000:
        v = n / 1000
        return (f"{v:.1f}".rstrip("0").rstrip(".") if v < 10 else f"{round(v)}") + "k"
    return str(n)


def main():
    people = json.loads(PATH.read_text())
    today = datetime.date.today().isoformat()
    changes = []
    for p in people:
        owner, _, name = p.get("repo", "").partition("/")
        d = gql(p["handle"], owner, name)
        before = (p.get("stats", {}).copy(), p.get("stars"))
        u = d.get("user")
        if u:
            p["stats"] = {
                "followers": u["followers"]["totalCount"],
                "contributions": u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
                "since": int(u["createdAt"][:4]),
            }
        repo = d.get("repository")
        if repo:
            p["stars"] = fmt_stars(repo["stargazerCount"])
        if u or repo:
            p["checked"] = today
        if (p.get("stats"), p.get("stars")) != before:
            changes.append(f"{p['handle']}: stars {before[1]} -> {p.get('stars')}, followers {before[0].get('followers')} -> {p['stats'].get('followers')}")
    PATH.write_text("[\n" + ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in people) + "\n]\n")
    print(f"{len(changes)} people changed")
    print("\n".join(changes))


if __name__ == "__main__":
    main()
