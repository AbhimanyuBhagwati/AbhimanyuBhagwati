#!/usr/bin/env python3
"""Draw the arrival board: my public repos by latest push, lettered like the
LED boards on Metro platforms.

    GITHUB_TOKEN=... GH_LOGIN=AbhimanyuBhagwati python3 scripts/board.py

Standard library only. GitHub Actions runs this every morning
(.github/workflows/board.yml). If the API call fails it exits without
touching the board that is already there.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path

import led
from svgkit import LINES, SVG, THEMES, wrap

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
LOGIN = os.environ.get("GH_LOGIN", "AbhimanyuBhagwati")

# Each repo rides the line of the map it belongs to; anything else rides Silver.
REPO_LINES = {
    "deepr": "BL", "easyloops": "YL", "TraceForge": "SV", "orbit-cli": "GR", "modeldex": "OR",
    "quest-display": "SV", "swarm-control": "RD", "bitewing": "GR", "netflix-sql-ai": "OR",
    "servicing-agent-demo": "RD", "voice-transcriber": "GR", "chronos2-forecasting-benchmark": "YL",
    "adk-intern-demo": "GR", "cpp_to_rust_lru": "SV", "jarvis": "GR", "promptlift": "YL", "macpad": "SV",
}

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection { contributionCalendar { totalContributions } }
    repositories(first: 12, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes { name pushedAt }
    }
  }
}
"""

# Board geometry, in SVG units. Dots sit on a grid of PITCH.
W, PITCH, DOT = 1200, 6, 4.6
FACE_X, FACE_Y = 34, 34
COLS = 31                       # characters per row
ROW = 10                        # dot rows per text row (7 lit + 3 gap)
ROWS = 6                        # header, four trains, the message line
AMBER, AMBER_DIM, UNLIT = "#ffa51f", "#c9821b", "#2b2720"


def fetch() -> dict:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise RuntimeError("set GITHUB_TOKEN")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-board"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]["user"]


def rows_from(user: dict, now: dt.datetime) -> tuple[list[tuple[str, str, str]], str]:
    trains = []
    for repo in user["repositories"]["nodes"]:
        if repo["name"].lower() == LOGIN.lower():
            continue                                # the profile repo itself
        pushed = dt.datetime.fromisoformat(repo["pushedAt"].replace("Z", "+00:00"))
        days = int((now - pushed).total_seconds() // 86400)
        when = "BRD" if days < 1 else ("99+" if days > 99 else str(days))
        trains.append((REPO_LINES.get(repo["name"], "SV"), repo["name"].upper()[:20], when))
        if len(trains) == 4:
            break
    total = user["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    message = (f"{total:,} CONTRIBUTIONS IN THE LAST YEAR     {user['repositories']['totalCount']} PUBLIC REPOS"
               f"     UPDATED {now.day} {now.strftime('%b %Y').upper()}")
    return trains, message


def board(t: dict, trains, message: str, now: dt.datetime) -> SVG:
    face_w = (COLS * (led.CHAR_W + led.GAP) - led.GAP - 1) * PITCH
    face_h = (ROWS * ROW - 3) * PITCH
    house_h = face_h + 2 * FACE_Y
    caption = ("Public repos, newest push first. DAYS counts days since the last push; BRD means within a day. "
               f"Redrawn every morning, last on {now.day} {now.strftime('%b %Y')}.")
    lines = wrap(caption, "heros", 20, W)
    H = house_h + 22 + len(lines) * 28
    svg = SVG(W, H, "Arrival board of recent pushes",
              "; ".join(f"{d.title()}: {'pushed today' if w == 'BRD' else w + ' days since last push'}"
                        for _, d, w in trains) + ". " + message.title())
    svg.style(f".d{{stroke-dasharray:0 {PITCH};stroke-linecap:round;stroke-width:{DOT}}}"
              "@keyframes on{from{opacity:0}to{opacity:1}}"
              "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:.08}}"
              ".blink{animation:blink 1.4s step-end infinite}")

    # Housing: a dark bronze frame around a black face.
    svg.add(f'<rect x="1" y="1" width="{W - 2}" height="{house_h - 2}" rx="14" fill="#1b1915" '
            f'stroke="{"#3d372f" if t["name"] == "dark" else "#1b1915"}" stroke-width="2"/>')
    svg.add(f'<rect x="{FACE_X - 12}" y="{FACE_Y - 12}" width="{face_w + 24}" height="{face_h + 24}" rx="6" fill="#070706"/>')
    # Every unlit dot, one path per dot row.
    unlit = "".join(f"M{FACE_X} {FACE_Y + r * PITCH}h{face_w}" for r in range(ROWS * ROW - 3))
    svg.add(f'<path class="d" d="{unlit}" stroke="{UNLIT}"/>')

    def dots(s, col, row, color, cls="", extra=""):
        d = led.path(led.runs(s, col * (led.CHAR_W + led.GAP), row * ROW), FACE_X, FACE_Y, PITCH)
        return f'<path class="d{(" " + cls) if cls else ""}" d="{d}" stroke="{color}"{extra}/>' if d else ""

    def right(s, row, color, cls="", extra=""):
        return dots(s, COLS - len(s), row, color, cls, extra)

    svg.add(dots("LN", 0, 0, AMBER_DIM), dots("DEST", 4, 0, AMBER_DIM), right("DAYS", 0, AMBER_DIM))
    for i, (code, dest, when) in enumerate(trains):
        row = i + 1
        delay = f' style="animation:on .01s {0.25 + i * 0.22:.2f}s backwards"'
        svg.add(f"<g{delay}>" + dots(code, 0, row, LINES[code]["led"]) + dots(dest, 4, row, AMBER)
                + right(when, row, AMBER, "blink" if when == "BRD" else "") + "</g>")

    # The message line scrolls, a whole dot at a time, like the real thing.
    clip = svg.uid("c")
    top = FACE_Y + (ROWS - 1) * ROW * PITCH - PITCH
    svg.define(f'<clipPath id="{clip}"><rect x="{FACE_X - 3}" y="{top}" width="{face_w + 6}" height="{9 * PITCH}"/></clipPath>')
    msg_cols = led.width(message)
    window = COLS * (led.CHAR_W + led.GAP)
    travel = window + msg_cols + 6
    speed = 22                                   # dot columns per second
    svg.style(f"@keyframes scroll{{from{{transform:translateX({window * PITCH}px)}}"
              f"to{{transform:translateX({-(msg_cols + 6) * PITCH}px)}}}}"
              f".scroll{{animation:scroll {travel / speed:.1f}s steps({travel}) infinite}}")
    d = led.path(led.runs(message, 0, (ROWS - 1) * ROW), FACE_X, FACE_Y, PITCH)
    svg.add(f'<g clip-path="url(#{clip})"><path class="d scroll" d="{d}" stroke="{AMBER}"/></g>')

    y = house_h + 22 + 20
    for line in lines:
        svg.add(svg.text(line, 0, y, 20, "heros", t["muted"]))
        y += 28
    return svg


def main():
    now = dt.datetime.now(dt.timezone.utc)
    try:
        user = fetch()
    except Exception as exc:                     # keep yesterday's board
        print(f"board: GitHub API call failed ({exc}); leaving the board as it is")
        return 0
    trains, message = rows_from(user, now)
    for name, t in THEMES.items():
        board(t, trains, message, now).save(ASSETS / f"board-{name}.svg")
    print(f"board: {len(trains)} rows; {message}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
