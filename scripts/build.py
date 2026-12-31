#!/usr/bin/env python3
"""Write README.md: the town, street by street.

The words are in town/words.py (projects) and scripts/bench/data.py (CV). The pictures are in assets/town and are
made by hand with town/make.sh; this script only chooses between them, so it needs nothing but Python.

A repository I pushed to in the last FRESH days gets its moving picture with the flag up; the others stand still.
"""
from __future__ import annotations

import datetime
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "town")]
import words  # noqa: E402
from bench import data  # noqa: E402

FRESH = 14
ART = "assets/town"


def picture(day: str, night: str, alt: str, width: str, calm: str | None = None) -> str:
    """Day in GitHub's light theme, night in its dark one. `calm` is a still for readers who asked for less motion.

    GitHub rewrites any rule that mentions prefers-color-scheme when a reader has fixed their theme, so that
    condition must stand alone and never be combined with another.
    """
    for f in filter(None, (day, night, calm)):
        if not (ROOT / ART / f).exists():
            raise SystemExit(f"missing picture: {ART}/{f} (make it with town/make.sh)")
    still = f'<source media="(prefers-reduced-motion: reduce)" srcset="{ART}/{calm}">' if calm else ""
    return (f'<picture>{still}<source media="(prefers-color-scheme: dark)" srcset="{ART}/{night}">'
            f'<img src="{ART}/{day}" width="{width}" align="top" alt="{html.escape(alt)}"></picture>')


def fresh(live: dict, today: datetime.date) -> list[str]:
    """Town repositories pushed to in the last FRESH days, newest first."""
    pushed = live.get("pushed", {})
    age = {r: (today - datetime.date.fromisoformat(d)).days for r, d in pushed.items() if r in words.PLACES}
    return sorted((r for r, a in age.items() if a <= FRESH), key=lambda r: (age[r], r.lower()))


def building(repo: str, up: bool) -> str:
    _, sign, _, looks = words.PLACES[repo]
    alt = f"{repo}: {sign}. The building is {looks}." + (" Its flag is up: I pushed to it in the last two weeks." if up else "")
    art = (picture(f"{repo}-day-live.webp", f"{repo}-night-live.webp", alt, "W", f"{repo}-flag.webp") if up
           else picture(f"{repo}-day.webp", f"{repo}-night.webp", alt, "W"))
    width = "100%" if repo == "rag-in-rust-course" else "50%"
    return f'<a href="{data.GH}/{repo}">{art.replace(chr(34) + "W" + chr(34), chr(34) + width + chr(34))}</a>'


def street(key: str, name: str, line: str, up: list[str]) -> str:
    here = [r for r, p in words.PLACES.items() if p[0] == key]
    tiles = "".join(building(r, r in up) for r in here)
    items = "\n".join(f"- [**{r}**]({data.GH}/{r}): {words.PLACES[r][2]}" for r in here)
    return (f"## {name}\n\n{line}.\n\n<p align=\"center\">{tiles}</p>\n\n"
            f"<details>\n<summary>{name}, in words</summary>\n<br>\n\n{items}\n\n</details>")


def experience() -> str:
    alt = ("My career as a railway line with five stops: Rakuten Symphony, 2021 to 2023; Virginia Tech, M.Eng., 2023 to 2025; "
           "Commonwealth Cyber Initiative, 2024; 22nd Century Technologies, co-op, 2024 to 2025; and 22nd Century Technologies, "
           "2025 to now, where the train is standing.")
    rows = []
    for e in data.EXPERIENCE:
        bullets = "\n".join(f"- {b}" for b in e["bullets"])
        team = f" ({e['team']})" if e.get("team") else ""
        rows.append(f"**{e['role']}{team}**, {e['org']}, {e['place']}<br>\n{e['dates']}\n\n{bullets}")
    edu = "\n".join(f"- {e['degree']}, {e['school']}, {e['dates']}" for e in data.EDUCATION)
    now = data.EXPERIENCE[0]
    return (f"## The line so far\n\nNow: {now['role']} at {now['org']}, {now['place']}.\n\n"
            f"<p align=\"center\"><a href=\"{data.LINKS['linkedin']}\">{picture('line-day.webp', 'line-night.webp', alt, '100%')}</a></p>\n\n"
            "<details>\n<summary>Every stop, in words</summary>\n<br>\n\n" + "\n\n".join(rows) + f"\n\n**Education**\n\n{edu}\n\n</details>")


def results() -> str:
    """Four results from my CV, two by two: four in a row do not fit on a phone."""
    cells = [("17× faster", "pipeline stages, rewritten in Rust"), ("93% accurate", "answers from a client RAG agent"),
             ("35% fewer", "hallucinated table names from a SQL agent"), ("60% less", "tokens used by a ReAct agent")]
    td = [f'<td align="center" width="50%"><b>{big}</b><br>{small}</td>' for big, small in cells]
    return ("<div align=\"center\">\n<table>\n" + "\n".join(f"<tr>{td[i]}{td[i + 1]}</tr>" for i in (0, 2))
            + "\n</table>\n</div>\n\n<p align=\"center\"><sub>Results from client work.</sub></p>")


def main() -> int:
    live = json.loads((ROOT / "data" / "live.json").read_text(encoding="utf-8"))
    test = json.loads((ROOT / "data" / "selftest.json").read_text(encoding="utf-8"))
    today = datetime.datetime.now(datetime.timezone.utc).date()
    up = fresh(live, today)
    n = len(words.PLACES)

    hero = ("A miniature town on a dark plinth with ABHIMANYU BHAGWATI cut into its two front faces. It has 25 buildings, each one a "
            "repository of mine: among them an observatory, a rocket pad, a tooth-shaped clinic, a hive with drones, twin towers with a "
            "python round one of them, and a drive-in cinema. Small cars drive round the streets.")
    names = [f"[{r}]({data.GH}/{r})" for r in up]
    if not up:
        flags = "None is up right now."
    elif len(up) == 1:
        flags = f"One is up right now, at {names[0]}."
    elif len(up) <= 8:
        flags = f"{len(up)} of the {n} are up right now, at {', '.join(names[:-1])} and {names[-1]}."
    else:
        flags = f"{len(up)} of the {n} are up right now."
    total = live.get("calendar", {}).get("total")
    parts = [
        "<!-- Written by scripts/build.py. To change the page, edit town/words.py or scripts/bench/data.py and run it. -->",
        f'<p align="center"><a href="{data.LINKS["repos"]}">{picture("town-day.webp", "town-night.webp", hero, "100%", "town-still.webp")}</a></p>',
        "<h3 align=\"center\">I build multi-agent LLM systems for enterprise clients,<br>and the evals that show they work.</h3>",
        "<p align=\"center\">Applied AI engineer in the Washington, DC area, open to roles<br>"
        f'<a href="{data.LINKS["portfolio"]}">Portfolio</a> &nbsp;·&nbsp; <a href="{data.LINKS["linkedin"]}">LinkedIn</a> &nbsp;·&nbsp; '
        f'<a href="{data.LINKS["email"]}">{data.LINKS["email"].removeprefix("mailto:")}</a></p>',
        results(),
        f"**Every building in this town is one of my repositories. Click one to go in.** It is daytime in GitHub's light theme and night in the dark one. "
        f"A red flag means I pushed there in the last two weeks. {flags}",
        *(street(k, name, line, up) for k, name, line in words.STREETS),
        experience(),
        "## Toolkit\n\n<table>\n" + "\n".join(f"<tr><th align=\"left\">{t['name']}</th><td>{', '.join(t['items'])}</td></tr>" for t in data.TOOLKIT) + "\n</table>",
        "---\n\n<sub>The town is modelled, lit and animated by Python scripts in Blender, in [`town/`](town). Once a day a job checks which flags should be up, "
        f"and that all {test['total']} figures quoted from my projects still stand in their READMEs"
        + (f" ({test['passed']} of {test['total']} do)" if test["failed"] else "") + "."
        + (f" {total} public contributions in the last year." if total else "") + "</sub>",
    ]
    (ROOT / "README.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print(f"README.md: {n} buildings, {len(up)} flags up ({', '.join(up)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
