#!/usr/bin/env python3
"""Fetch the figures that change and write data/live.json.

- public contributions per day for the last year (GitHub GraphQL, needs a token)
- when each public repository was last pushed to (GitHub REST), which decides whose flag is up
- the current versions of the three packages on PyPI

The town uses the first two; my portfolio site reads this file too, and uses all three.

In GitHub Actions the token is GITHUB_TOKEN. On my own machine, with no token
set, it asks the `gh` command line tool for one. Anything that cannot be
fetched keeps its last value, so a network hiccup never blanks the page.
"""
from __future__ import annotations

import datetime
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from bench import data  # noqa: E402

OUT = ROOT / "data" / "live.json"
LOGIN = os.environ.get("GH_LOGIN") or data.LOGIN
UA = "profile-readme-live"

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) { totalCount }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}
"""
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def token() -> str | None:
    t = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if t:
        return t
    try:
        return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10).stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def get(url: str, tok: str | None = None, body: dict | None = None) -> dict | list:
    headers = {"User-Agent": UA, "Accept": "application/json"}
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    payload = json.dumps(body).encode() if body is not None else None
    with urllib.request.urlopen(urllib.request.Request(url, data=payload, headers=headers), timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def main() -> int:
    try:
        live = json.loads(OUT.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        live = {}
    tok = token()
    problems = []

    try:
        if not tok:
            raise RuntimeError("no GitHub token")
        res = get("https://api.github.com/graphql", tok, {"query": QUERY, "variables": {"login": LOGIN}})
        if res.get("errors"):
            raise RuntimeError(res["errors"][0].get("message", "GraphQL error"))
        user = res["data"]["user"]
        cal = user["contributionsCollection"]["contributionCalendar"]
        live["calendar"] = {
            "total": cal["totalContributions"],
            "first": cal["weeks"][0]["contributionDays"][0]["date"],
            # one string per week, one digit (0 to 4) per day, Sunday first; the first and last weeks may be short
            "weeks": ["".join(str(LEVEL[d["contributionLevel"]]) for d in w["contributionDays"]) for w in cal["weeks"]],
            "counts": [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]],
        }
        live["repos"] = user["repositories"]["totalCount"]
    except Exception as e:
        problems.append(f"activity: {e}")

    try:
        repos = get(f"https://api.github.com/users/{LOGIN}/repos?sort=pushed&per_page=100&type=owner", tok)
        live["pushed"] = {r["name"]: r["pushed_at"][:10] for r in repos
                          if not r["fork"] and not r["private"] and r["name"] != LOGIN}
        live["pushes"] = [{"repo": k, "date": v} for k, v in live["pushed"].items()][:5]
    except Exception as e:
        problems.append(f"pushes: {e}")

    pypi = dict(live.get("pypi") or data.PYPI)
    for pkg in data.PYPI:
        try:
            pypi[pkg] = get(f"https://pypi.org/pypi/{pkg}/json")["info"]["version"]
        except Exception as e:
            problems.append(f"pypi {pkg}: {e}")
    live["pypi"] = pypi
    live["generated"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(live, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")
    cal = live.get("calendar", {})
    print(f"live: {cal.get('total', '?')} contributions over {len(cal.get('weeks', []))} weeks, "
          f"{len(live.get('pushed', {}))} public repositories")
    for p in problems:
        print("  could not refresh", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
