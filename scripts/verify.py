#!/usr/bin/env python3
"""The page's self-test.

Downloads the README of every project the page quotes and checks that each
quoted figure (bench/data.py, CLAIMS) is still in it, word for word. Also checks
that the course's video list still matches the film strip. Writes
data/selftest.json, which the Live panel shows.

  python3 scripts/verify.py           run the test and write the result (always exits 0)
  python3 scripts/verify.py --check   exit 1 if the last result has a failure
  python3 scripts/verify.py --from DIR  read <repo>.md files from DIR instead of downloading
"""
from __future__ import annotations

import collections
import datetime
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from bench import data  # noqa: E402

OUT = ROOT / "data" / "selftest.json"


def squash(s: str) -> str:
    return re.sub(r"\s+", " ", s)


def readme(repo: str, local: Path | None) -> str:
    if local:
        return (local / f"{repo}.md").read_text(encoding="utf-8")
    url = f"https://raw.githubusercontent.com/{data.LOGIN}/{repo}/HEAD/README.md"
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-selftest"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def course_reel(text: str) -> str:
    """The Kind column of the course's video tables, in order, one letter per video."""
    letter = {name: code for code, name, _ in data.COURSE["kinds"]}
    kinds = re.findall(r"^\| \[.+?\]\(.+?\) \| (.+?) \| \d+:\d+ \|$", text, re.M)
    return "".join(letter.get(k, "?") for k in kinds)


def run(local: Path | None) -> dict:
    failed, total, unread = [], 0, []
    for repo, needles in data.CLAIMS.items():
        try:
            text = squash(readme(repo, local))
        except Exception as e:  # network trouble is not a wrong figure: report it separately
            unread.append({"repo": repo, "error": str(e)[:120]})
            continue
        for n in needles:
            total += 1
            if squash(n) not in text:
                failed.append({"repo": repo, "quote": n})
        if repo == data.COURSE["repo"]:
            total += 1
            want = data.COURSE["reel"].replace(" ", "")
            got = course_reel(readme(repo, local))
            if got != want:
                failed.append({"repo": repo, "quote": f"video kinds in order: page has {dict(collections.Counter(want))}, README has {dict(collections.Counter(got))}"})
    return {"checked": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"),
            "total": total, "passed": total - len(failed), "failed": failed, "unread": unread,
            "repos": len(data.CLAIMS) - len(unread)}


def main() -> int:
    if "--check" in sys.argv:
        res = json.loads(OUT.read_text(encoding="utf-8"))
        for f in res["failed"]:
            print(f"NOT FOUND in {f['repo']}: {f['quote']}")
        for u in res["unread"]:
            print(f"COULD NOT READ {u['repo']}: {u['error']}")
        return 1 if res["failed"] else 0
    local = Path(sys.argv[sys.argv.index("--from") + 1]) if "--from" in sys.argv else None
    res = run(local)
    if res["unread"] and OUT.exists():
        # keep the last full result rather than report a smaller test as if it were complete
        old = json.loads(OUT.read_text(encoding="utf-8"))
        if not res["failed"] and not old.get("failed"):
            print(f"{len(res['unread'])} README(s) could not be read; keeping the result of {old['checked']}.")
            return 0
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"self-test: {res['passed']} of {res['total']} figures found in {res['repos']} READMEs")
    for f in res["failed"]:
        print(f"  NOT FOUND in {f['repo']}: {f['quote']}")
    for u in res["unread"]:
        print(f"  COULD NOT READ {u['repo']}: {u['error']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
