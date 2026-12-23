#!/usr/bin/env python3
"""Draw every panel of the profile and write README.md.

    python3 scripts/build.py

Needs only the Python standard library. The words and numbers live in
scripts/bench/data.py; the drawing code is in scripts/bench/.

Each graphic is written three times:

    assets/NAME-w-light.svg   wide layout (846 units), for a light page
    assets/NAME-w-dark.svg    wide layout, for a dark page
    assets/NAME-n.svg         narrow layout (360 units), dark hardware, for phones

The README picks one with <picture>. The narrow file is the same on light and
dark pages on purpose: GitHub rewrites any <source> that mentions
prefers-color-scheme when a reader has fixed their theme, and a width rule on
such a source would be lost. A narrow source with no colour rule comes first,
so every reader gets the right layout, whatever their theme setting.
"""
from __future__ import annotations

import datetime
import importlib
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from bench import data, kit  # noqa: E402

ASSETS = ROOT / "assets"

# GitHub's README column is at least 600 pixels wide when the window is 682 to 767
# or 970 and more pixels wide (measured on github.com, December 2026). Below that
# the narrow layout reads better.
NARROW = "(max-width: 681px), (min-width: 768px) and (max-width: 969px)"

written: dict[str, int] = {}


def emit(name: str, module: str, *args) -> str:
    """Draw one graphic in its three variants. Returns its description, used as alt text."""
    build = importlib.import_module(f"bench.modules.{module}").build
    desc = ""
    for tag, theme, wide in (("w-light", "light", True), ("w-dark", "dark", True), ("n", "dark", False)):
        doc = build(kit.THEMES[theme], wide, *args)
        fn = f"{name}-{tag}.svg"
        written[fn] = doc.save(ASSETS / fn)
        desc = desc or doc.desc
    return desc


def picture(name: str, alt: str, width: str = "100%") -> str:
    return (f'<picture><source media="{NARROW}" srcset="assets/{name}-n.svg">'
            f'<source media="(prefers-color-scheme: dark)" srcset="assets/{name}-w-dark.svg">'
            f'<img src="assets/{name}-w-light.svg" width="{width}" alt="{escape(alt, quote=True)}"></picture>')


def linked(href: str, inner: str) -> str:
    return f'<a href="{escape(href, quote=True)}">{inner}</a>'


def repo(name: str) -> str:
    return f"{data.GH}/{name}"


def rows_of_two(items: list[str]) -> list[str]:
    """Tiles two to a line: each is half the column wide, so they wrap in pairs.
    There must be no space between the images, or two would not fit side by side."""
    return ['<p align="center">' + "".join(items) + "</p>"]


def plate(key: str, href: str) -> str:
    return "<p>" + linked(href, picture(f"plate-{key}", emit(f"plate-{key}", "plate", key))) + "</p>"


def build_readme() -> str:
    L = data.LINKS
    out: list[str] = [
        "<!-- This file is written by scripts/build.py. To change the page, edit scripts/bench/data.py and run it. -->",
        "",
        '<p align="center">' + linked(L["portfolio"], picture("hero", emit("hero", "hero"))) + "</p>",
        "",
    ]
    keys = "".join(linked(k["url"], picture(f"key-{k['key']}", emit(f"key-{k['key']}", "keys", k["key"]), "33.33%"))
                   for k in data.KEYS)
    out += ['<p align="center">' + keys + "</p>", ""]

    # 01 agent tools
    out += [plate("tools", L["repos"]), ""]
    tools = [linked(repo(data.TOOLS[k]["repo"]), picture(f"tool-{k}", emit(f"tool-{k}", k))) for k in data.TOOL_ORDER]
    out += ['<p align="center">', *tools, "</p>", ""]

    # 02 RAG in Rust
    out += [plate("rust", repo(data.COURSE["repo"])), ""]
    tiles = [linked(repo(r["key"]), picture(f"rust-{r['key']}", emit(f"rust-{r['key']}", "rust", r["key"]), "50%"))
             for r in data.RUST]
    out += rows_of_two(tiles)
    out += ['<p align="center">' + linked(repo(data.COURSE["repo"]), picture("course", emit("course", "course"))) + "</p>", ""]

    # 03 more builds
    out += [plate("builds", L["repos"]), ""]
    tiles = [linked(repo(b["key"]), picture(f"build-{b['key']}", emit(f"build-{b['key']}", "builds", b["key"]), "50%"))
             for b in data.BUILDS]
    out += rows_of_two(tiles) + [""]

    # 04 experience
    out += [plate("experience", L["linkedin"]), ""]
    out += ['<p align="center">' + linked(L["linkedin"], picture("experience", emit("experience", "experience"))) + "</p>", ""]
    out += ["<details>", "<summary>Experience, in words</summary>", "<br>", ""]
    for e in data.EXPERIENCE:
        team = f" ({e['team']})" if e.get("team") else ""
        out += [f"**{e['role']}{team}**, {e['org']}, {e['place']}<br>", f"{e['dates']}", ""]
        out += [f"- {b}" for b in e["bullets"]] + [""]
    out += ["**Education**", ""]
    out += [f"- {ed['degree']}, {ed['school']}, {ed['dates']}" for ed in data.EDUCATION]
    out += ["", "</details>", ""]

    # 05 toolkit
    out += [plate("toolkit", L["linkedin"]), ""]
    out += ['<p align="center">' + linked(L["linkedin"], picture("toolkit", emit("toolkit", "toolkit"))) + "</p>", ""]

    # 06 live
    out += [plate("live", L["repos"]), ""]
    out += ['<p align="center">' + linked(L["repos"], picture("live", emit("live", "livepanel"))) + "</p>", ""]

    # the page again as text, for search, screen readers and slow connections
    out += ["<details>", "<summary>This page as text and links</summary>", "<br>", ""]
    out += [f"**Abhimanyu Bhagwati**, applied AI engineer, Washington, DC area. {' '.join(data.STATEMENT_WIDE)}", ""]
    out += [f"[Portfolio]({L['portfolio']}) · [LinkedIn]({L['linkedin']}) · [Email]({L['email']})", ""]
    out += ["**Agent tools**", ""]
    for k in data.TOOL_ORDER:
        d = data.TOOLS[k]
        pypi = f" ([PyPI](https://pypi.org/project/{d['pypi']}/))" if d.get("pypi") else ""
        out.append(f"- [{d['name']}]({repo(d['repo'])}){pypi}: {d['blurb']}")
    out += ["", "**RAG in Rust**", ""]
    for r in data.RUST:
        a, b = r["rows"]
        metric = r["metric"][:1].upper() + r["metric"][1:]          # not .capitalize(): that lowers "NDCG" and "MB"
        sep = " \u2013 " if ":" in metric else ": "
        num = lambda row: f"{row[0]} {row[1]}{' ' + row[2] if row[2] == 's' else row[2]}"
        out.append(f"- [{r['key']}]({repo(r['key'])}): {r['what']} {metric}{sep}{num(a)}; {num(b)}.")
    c = data.COURSE
    out.append(f"- [{c['repo']}]({repo(c['repo'])}): {c['title']}. {c['line']}")
    out += ["", "**More builds**", ""]
    for b in data.BUILDS:
        extra = " ([live](https://abhimanyubhagwati.github.io/modeldex/))" if b["key"] == "modeldex" else ""
        out.append(f"- [{b['key']}]({repo(b['key'])}){extra}: {b['what']}")
    out += ["", "**Toolkit**", ""]
    out += [f"- {g['name']}: {', '.join(g['items'])}" for g in data.TOOLKIT]
    out += ["", "</details>", ""]

    out += ['<p align="center">' + keys + "</p>", ""]
    out += ["<p>" + linked(repo(data.LOGIN), picture("footer", emit("footer", "footer"))) + "</p>", ""]
    return "\n".join(out)


def main() -> int:
    today = datetime.date.today()
    data.NOW = (today.year, today.month)
    ASSETS.mkdir(exist_ok=True)
    readme = build_readme()
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    for old in ASSETS.iterdir():
        if old.name not in written:
            old.unlink()
    total = sum(written.values())
    biggest = sorted(written.items(), key=lambda kv: -kv[1])[:3]
    print(f"{len(written)} files in assets/, {total / 1024:.0f} KB in all; README.md {len(readme.encode()) / 1024:.1f} KB")
    print("largest: " + ", ".join(f"{n} {s / 1024:.0f} KB" for n, s in biggest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
