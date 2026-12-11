#!/usr/bin/env python3
"""Build assets/activity-{dark,light}.svg: a year of contributions, streaks,
and top languages, from the GitHub GraphQL API. Standard library only.

    GITHUB_TOKEN=... python3 scripts/activity.py

GitHub Actions runs this every day (.github/workflows/activity.yml). If the
API call fails, nothing is written and yesterday's card stays up.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path

from svgkit import SVG, THEMES, fmt, linear, measure, panel

ROOT = Path(__file__).resolve().parent.parent
LOGIN = os.environ.get("GH_LOGIN", "AbhimanyuBhagwati")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

# Byte counts of notebooks and markup swamp real code, so leave them out.
SKIP_LANGS = {"Jupyter Notebook", "HTML", "CSS", "SCSS", "Less", "Makefile", "Dockerfile", "Procfile"}

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date weekday contributionCount contributionLevel } }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes { languages(first: 12, orderBy: {field: SIZE, direction: DESC}) {
        edges { size node { name color } } } }
    }
  }
}
"""

LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def fetch() -> dict:
    if not TOKEN:
        sys.exit("activity.py: set GITHUB_TOKEN")
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body, headers={
        "Authorization": f"bearer {TOKEN}", "Content-Type": "application/json",
        "User-Agent": "profile-activity-card"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    if data.get("errors"):
        sys.exit(f"activity.py: GraphQL errors: {data['errors']}")
    return data["data"]["user"]


def stats(user: dict) -> dict:
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    days.sort(key=lambda d: d["date"])
    counts = [d["contributionCount"] for d in days]

    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    tail = counts[:-1] if counts and counts[-1] == 0 else counts   # today may not have started
    for c in reversed(tail):
        if not c:
            break
        current += 1
    best = max(days, key=lambda d: d["contributionCount"]) if days else None
    active = sum(1 for c in counts if c)

    langs: dict[str, list] = {}
    for repo in user["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            if name in SKIP_LANGS:
                continue
            entry = langs.setdefault(name, [0, e["node"]["color"] or "#8b949e"])
            entry[0] += e["size"]
    total = sum(v[0] for v in langs.values()) or 1
    ranked = sorted(langs.items(), key=lambda kv: -kv[1][0])
    top = [(n, v[0] / total, v[1]) for n, v in ranked[:6]]
    rest = 1 - sum(p for _, p, _ in top)
    if rest > 0.004:
        top.append(("Other", rest, None))

    return dict(total=cal["totalContributions"], weeks=weeks, current=current, longest=longest,
                best=best, active=active, repos=user["repositories"]["totalCount"], langs=top,
                last=days[-1]["date"] if days else None)


def nice_date(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return d.strftime("%b %-d, %Y") if os.name != "nt" else d.strftime("%b %d, %Y")


def card(t: dict, s: dict) -> SVG:
    W, H = 1200, 432
    best = s["best"]
    desc = (f"{s['total']} contributions in the last year, on {s['active']} different days, across "
            f"{s['repos']} public repositories. Top languages: " + ", ".join(f"{n} {p:.0%}" for n, p, _ in s["langs"]) + ".")
    svg = SVG(W, H, "GitHub activity", desc)
    svg.add(panel(svg, t, 1, 1, W - 2, H - 2, r=22))
    svg.style(".cell{animation:cell .6s ease-out both}@keyframes cell{from{opacity:0}}"
              ".ping{animation:ping 2s cubic-bezier(0,0,.2,1) infinite;transform-box:fill-box;transform-origin:center}"
              "@keyframes ping{0%{transform:scale(1);opacity:.9}75%,100%{transform:scale(1.9);opacity:0}}")

    # ---- headline numbers ---------------------------------------------------
    x0 = 40
    num = f"{s['total']:,}"
    svg.add(svg.gradient_text(num, x0, 82, 46, "display", linear(svg, t["grad"][:2], 0, 0, 1, 0.3)))
    nx = x0 + measure(num, "display", 46) + 14
    svg.add(svg.text("contributions", nx, 62, 17, "sans-semibold", t["text"]))
    svg.add(svg.text("in the last 12 months", nx, 84, 15, "sans", t["muted"]))

    blocks = [(f"{s['active']}", "days", "ACTIVE DAYS", t["green"]),
              (f"{s['repos']}", "", "PUBLIC REPOS", t["cyan"])]
    if best and best["contributionCount"]:
        d = dt.date.fromisoformat(best["date"])
        blocks.append((f"{best['contributionCount']}", d.strftime("%b ") + str(d.day), "BUSIEST DAY", t["violet"]))
    bx = W - 40
    for value, unit, label, color in reversed(blocks):
        vw = measure(value, "display", 30)
        uw = measure(unit, "sans", 14)
        lw = measure(label, "mono", 11.5, 0.12)
        bw = max(vw + 8 + uw, lw)
        left = bx - bw
        svg.add(svg.text(label, left, 52, 11.5, "mono", t["faint"], tracking=0.12))
        svg.add(svg.text(value, left, 84, 30, "display", color))
        svg.add(svg.text(unit, left + vw + 8, 84, 14, "sans", t["muted"]))
        bx = left - 44
        svg.add(f'<rect x="{fmt(bx + 22)}" y="40" width="1" height="48" fill="{t["border"]}"/>')

    # ---- heatmap --------------------------------------------------------------
    weeks = s["weeks"][-53:]
    cell, gap = 16, 4
    step = cell + gap
    hx = 76
    hy = 140
    months_seen = None
    last_label_col = -10
    for wi, w in enumerate(weeks):
        first = dt.date.fromisoformat(w["contributionDays"][0]["date"])
        if first.month != months_seen:
            if months_seen is not None and wi - last_label_col >= 3:
                svg.add(svg.text(first.strftime("%b"), hx + wi * step, hy - 12, 12.5, "mono", t["faint"]))
                last_label_col = wi
            months_seen = first.month
    for i, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        svg.add(svg.text(name, hx - 12, hy + i * step + 12, 11.5, "mono", t["faint"], anchor="end"))
    heat = t["heat"]
    cells = []
    last = None
    for wi, w in enumerate(weeks):
        for d in w["contributionDays"]:
            lvl = LEVELS.get(d["contributionLevel"], 0)
            x, y = hx + wi * step, hy + d["weekday"] * step
            stroke = f' stroke="{t["border"]}" stroke-opacity=".6"' if lvl == 0 else ""
            cells.append(f'<rect class="cell" style="animation-delay:{wi * 0.014:.3f}s" x="{x}" y="{y}" '
                         f'width="{cell}" height="{cell}" rx="4" fill="{heat[lvl]}"{stroke}/>')
            last = (x, y)
    svg.add("".join(cells))
    if last:
        svg.add(f'<rect class="ping motion" x="{last[0]}" y="{last[1]}" width="{cell}" height="{cell}" rx="4" '
                f'fill="none" stroke="{t["cyan"]}" stroke-width="1.5"/>')
    # legend
    lx = hx + len(weeks) * step - gap
    ly = hy + 7 * step + 22
    x = lx - (5 * 14 + 4 * 4)
    svg.add(svg.text("less", x - 8, ly + 11, 12, "mono", t["faint"], anchor="end"))
    for i, c in enumerate(heat):
        svg.add(f'<rect x="{x + i * 18}" y="{ly}" width="14" height="14" rx="3.5" fill="{c}"/>')
    svg.add(svg.text("more", x + 5 * 18 + 4, ly + 11, 12, "mono", t["faint"]))

    # ---- languages ------------------------------------------------------------
    gy = ly + 46
    svg.add(f'<rect x="28" y="{gy - 26}" width="{W - 56}" height="1" fill="{t["border"]}" fill-opacity=".8"/>')
    svg.add(svg.text("TOP LANGUAGES", x0, gy + 4, 11.5, "mono", t["faint"], tracking=0.12))
    bar_x, bar_w = x0 + 150, W - 80 - 150
    cx = bar_x
    cid = svg.uid("c")
    svg.define(f'<clipPath id="{cid}"><rect x="{bar_x}" y="{gy - 6}" width="{bar_w}" height="12" rx="6"/></clipPath>')
    segs = []
    for name, p, color in s["langs"]:
        w = bar_w * p
        segs.append(f'<rect x="{fmt(cx)}" y="{gy - 6}" width="{fmt(w + 0.5)}" height="12" fill="{color or t["faint"]}"/>')
        cx += w
    svg.add(f'<g clip-path="url(#{cid})">{"".join(segs)}</g>')
    lx = bar_x
    for name, p, color in s["langs"]:
        label = f"{name} {p * 100:.0f}%" if p >= 0.01 else f"{name} <1%"
        svg.add(f'<circle cx="{fmt(lx + 5)}" cy="{gy + 31}" r="5" fill="{color or t["faint"]}"/>')
        svg.add(svg.text(name, lx + 16, gy + 36, 14, "sans-medium", t["text"]))
        pw = measure(name, "sans-medium", 14)
        pct = f"{p * 100:.0f}%" if p >= 0.01 else "<1%"
        svg.add(svg.text(pct, lx + 16 + pw + 6, gy + 36, 14, "sans", t["muted"]))
        lx += 16 + pw + 6 + measure(pct, "sans", 14) + 26
        if lx > W - 120:
            break
    if s["last"]:
        svg.add(svg.text(f"updated {nice_date(s['last'])}", W - 40, H - 22, 12, "mono", t["faint"], anchor="end"))
    return svg


def main():
    s = stats(fetch())
    out = ROOT / "assets"
    for name, t in THEMES.items():
        card(t, s).save(out / f"activity-{name}.svg")
    print(f"activity: {s['total']} contributions on {s['active']} days, {s['repos']} repos, "
          f"langs {[n for n, _, _ in s['langs']]}")


if __name__ == "__main__":
    main()
