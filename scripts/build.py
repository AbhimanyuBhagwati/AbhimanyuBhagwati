#!/usr/bin/env python3
"""Build the profile graphics (assets/*.svg) and README.md.

    python3 scripts/build.py

Standard library only. All content lives in the DATA section: edit it and
re-run. The arrival board is built separately by scripts/board.py, which
GitHub Actions runs every morning with live data.

The design borrows the Washington Metro's: a transit map of the agent systems
I build, line colours that mean the same thing everywhere on the page, and an
arrival board for recent pushes.
"""
from __future__ import annotations

import math
from pathlib import Path

from svgkit import (LINES, SVG, THEMES, arrow, bullet, distance_along, fmt, line_color, measure,
                    polyline_length, rounded_path, wrap)

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
GH = "https://github.com/AbhimanyuBhagwati"
W = 1200

# ===========================================================================
# DATA
# ===========================================================================

LINKS = [
    ("portfolio", "Portfolio", "https://abhimanyubhagwati.github.io/"),
    ("linkedin", "LinkedIn", "https://www.linkedin.com/in/abhimanyubhagwati/"),
    ("email", "Email", "mailto:abhiwati97@gmail.com"),
]

LEDE = "Applied AI engineer in the Washington, DC area."
ABOUT = "I build multi-agent LLM systems for enterprise clients, and the evals that show they work."
NOW = "AI/ML Software Engineer at 22nd Century Technologies since May 2025."

# Featured projects, each drawn as a strip map of what it does.
FEATURED = [
    dict(key="deepr", line="BL", tagline="A deep-research agent that checks its own quotes",
         stops=[("Your question", "asks when unsure"), ("Read", "429 papers in one run"),
                ("Extract", "1,863 linked findings"), ("Verify", "re-checks every quote"),
                ("Report", "1% of quotes flagged")],
         code=None, facts="Runs for hours and survives a crash. 425 tests.",
         tech="Python, LangGraph, SQLite, LanceDB",
         alt="Local-first research agent that runs for hours, pauses to ask questions, survives a crash, "
             "and re-checks every quote against its source: 429 papers in, 1,863 source-linked findings out."),
    dict(key="easyloops", line="YL", tagline="The agent harness for whatever open model you have",
         stops=[("Your local models", "whatever Ollama runs"), ("Tool calling", "benchmarked"),
                ("Code repair", "tests decide, not the model"), ("Scorecard", "per model, per task"),
                ("Route work", "to the best model")],
         code="pip install easyloops", facts="Zero dependencies.", tech="Python, Ollama",
         alt="Benchmarks local models on tool calling and code repair, then routes work by score. "
             "The harness, not the model, judges pass or fail. On PyPI."),
    dict(key="TraceForge", line="SV", tagline="Record, replay and fuzz tool-calling agents",
         stops=[("Agent run", "any tool-calling agent"), ("Record", "content-addressed traces"),
                ("Replay", "no model calls needed"), ("Fuzz", "mutated tool responses")],
         code="pip install traceforge", facts="Test agents without re-running the model.",
         tech="Python, Ollama, YAML",
         alt="Records agent runs as content-addressed traces, replays them without re-running the model, "
             "and fuzzes tool responses. On PyPI."),
    dict(key="orbit-cli", line="GR", tagline="A local-first, multi-model DevOps agent for the terminal",
         stops=[("Your goal", "in plain English"), ("Plan", "across local models"),
                ("Safety check", "173 rules, 4 risk tiers"), ("Run", "only what passes")],
         code="pip install orbit-cli", facts="The LLM stays out of the safety path. 300 tests.",
         tech="Python, Ollama, Kubernetes, Docker",
         alt="Plans multi-step goals across local models and keeps the LLM out of the safety path: "
             "173 regex patterns in 4 risk tiers decide what runs. On PyPI."),
]

MORE = [
    dict(key="modeldex", line="OR", tagline="Every AI model as a collectible card",
         desc="A daily GitHub Action syncs models.dev and Hugging Face, validates the data and "
              "republishes the site.", tech="TypeScript, GitHub Actions, Pages"),
    dict(key="quest-display", line="SV", tagline="A Meta Quest 3 as monitors for your Mac",
         desc="Streams Mac screens, virtual desktops and sound over USB-C, about 15 to 35 ms away, "
              "at up to 120 fps.", tech="Python, Swift, C++, Kotlin"),
    dict(key="swarm-control", line="RD", tagline="Mission control for AI agent swarms",
         desc="Fault-tolerant orchestration with chaos engineering built in: heartbeats, dead-agent "
              "detection, task requeue and a live dashboard.", tech="Python, FastAPI, asyncio"),
    dict(key="bitewing", line="GR", tagline="On-device clinical AI for dentistry",
         desc="MedGemma reads dental radiographs and a local LLM drafts pre-visit triage. No "
              "patient data leaves the machine.", tech="Python, MedGemma, Ollama, Flask"),
    dict(key="netflix-sql-ai", line="OR", tagline="Plain-English questions over a SQL database",
         desc="Local text-to-SQL with CodeLlama on Ollama over PostgreSQL, with a "
              "preview-before-execute safety layer.", tech="Python, PostgreSQL, Ollama"),
    dict(key="servicing-agent-demo", line="RD", tagline="A customer-servicing agent on Agentforce",
         desc="A router and subagents in Agent Script, Apex actions, an MCP tool and a handoff to a "
              "person. 71 Apex tests.", tech="Apex, Agentforce, MCP"),
]

ALSO = [
    ("voice-transcriber", "Real-time, on-device dictation with Whisper large-v3 (PyTorch on MPS, CUDA or CPU)."),
    ("cpp_to_rust_lru", "O(1) LRU cache in C++ and safe Rust, with a cross-validated, sanitizer-tested benchmark."),
    ("chronos2-forecasting-benchmark", "Zero-shot evaluation of Amazon's Chronos-2 on four time series."),
    ("adk-intern-demo", "One agent, four tools: a tiny Google ADK demo that runs locally on Ollama."),
]

# Months are (year, month). The timeline runs to NOW_MONTH.
START_MONTH, NOW_MONTH = (2021, 12), (2026, 12)
EXPERIENCE = [
    dict(role="Software Development Engineer", org="Rakuten Symphony", where="Bengaluru, India",
         start=(2021, 12), end=(2023, 6), dates="Dec 2021 to Jun 2023",
         facts=[("−60%", "deployment errors, with reusable CI/CD rollouts"),
                ("+40%", "pipeline throughput from Kubernetes tuning")]),
    dict(role="M.Eng., Computer Science and Applications", org="Virginia Tech", where="Blacksburg, VA",
         start=(2023, 8), end=(2025, 5), dates="Aug 2023 to May 2025", edu=True, facts=[]),
    dict(role="Cloud Research Intern", org="Commonwealth Cyber Initiative", where="Arlington, VA",
         start=(2024, 4), end=(2024, 8), dates="Apr to Aug 2024",
         facts=[("72+", "edge devices on a 5G testbed, under 100 ms")]),
    dict(role="AI Software Engineer Intern (co-op)", org="22nd Century Technologies", where="McLean, VA",
         start=(2024, 8), end=(2025, 5), dates="Aug 2024 to May 2025",
         facts=[("93%", "answer accuracy on a client RAG agent"),
                ("−60%", "ReAct token use, from a compact action schema")]),
    dict(role="AI/ML Software Engineer", org="22nd Century Technologies", where="McLean, VA",
         start=(2025, 5), end=None, dates="May 2025 to now",
         facts=[("−35%", "hallucinated table names in text-to-SQL"),
                ("17×", "faster pipeline stages, rewritten in Rust"),
                ("−40%", "manual drafting, with a human-in-the-loop agent")]),
]

TOOLKIT = [
    ("RD", "LangGraph, LangChain, multi-agent routing, ReAct, human-in-the-loop flows, Agentforce"),
    ("OR", "SQL, PostgreSQL, Snowflake, schema context over MCP, NVIDIA NeMo fine-tuning, LoRA"),
    ("BL", "RAG, hybrid BM25 and dense search, Milvus, OpenSearch, LanceDB, ChromaDB, rerankers"),
    ("GR", "MCP, Claude, Gemini, Amazon Bedrock, Ollama, Hugging Face, Claude Code"),
    ("YL", "RAGAS, pytest, trace replay, A/B prompt tests, SWE-bench-style task suites"),
    ("SV", "Python, TypeScript, Rust with PyO3, FastAPI, React, Next.js, Docker, Kubernetes, AWS, "
           "Azure, GitHub Actions, Prometheus, Grafana"),
]

HEADINGS = {
    "recent": "What I pushed lately, live from GitHub",
    "open-source": "Three agent tools on PyPI, and a research agent",
    "more": "More builds, mostly local-first",
    "experience": "Four years in software, the last two shipping LLM agents",
    "toolkit": "What I build with, by line",
}

FOOTER = dict(
    ask="Open to applied AI, forward-deployed, AI platform and LLM systems roles.",
    about="Based in the Washington, DC area. M.Eng. in Computer Science and Applications from Virginia Tech, "
          "B.Tech. in Computer Science and Engineering from Chandigarh University.",
    colophon="Set in TeX Gyre Heros, a free Helvetica. The map, board and lettering are drawn as SVG by the "
             "Python scripts in this repo.",
)

# ===========================================================================
# Helpers
# ===========================================================================


class Boxes:
    """Collects label boxes and reports any that overlap, as a build check."""

    def __init__(self, name: str):
        self.name, self.items = name, []

    def add(self, s, x, y, size, style, anchor="start"):
        w = measure(s, style, size)
        x0 = x - w / 2 if anchor == "middle" else x - w if anchor == "end" else x
        self.items.append((x0, y - size * 0.76, x0 + w, y + size * 0.24, s))

    def check(self, width=W):
        for i, a in enumerate(self.items):
            if a[0] < -1 or a[2] > width + 1:
                print(f"  ! {self.name}: '{a[4]}' runs off the edge ({a[0]:.0f}..{a[2]:.0f})")
            for b in self.items[i + 1:]:
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                    print(f"  ! {self.name}: '{a[4]}' overlaps '{b[4]}'")


def on_off_keyframes(name: str, on: list[tuple[float, float]], dim: float, ramp: float = 0.012) -> str:
    """Opacity keyframes: 1 inside the `on` intervals (fractions of the cycle), `dim` elsewhere."""
    def value(p):
        return 1 if any(a - 1e-9 <= p <= b + 1e-9 for a, b in on) else dim
    points = {0.0, 1.0}
    for a, b in on:
        points.update({max(a - ramp, 0), a, b, min(b + ramp, 1)})
    frames = []
    for p in sorted(points):
        v = value(p)
        frames.append(f"{p * 100:.2f}%{{opacity:{v}}}")
    return f"@keyframes {name}{{{''.join(frames)}}}"


def motion_keys(points, stops, speed, dwell, start, cycle, linger=0.9):
    """keyTimes/keyPoints for a token that leaves at `start` seconds, travels the
    polyline at `speed`, waits `dwell` at each stop and rests at the end.
    Returns (keyTimes, keyPoints, end time in seconds)."""
    total = polyline_length(points)
    dists = sorted(distance_along(points, s) for s in stops)
    times, keys = [0.0, start], [0.0, 0.0]
    t, pos = start, 0.0
    for d in dists + [total]:
        t += (d - pos) / speed
        times.append(t)
        keys.append(d / total)
        if d < total - 0.5:
            t += dwell
            times.append(t)
            keys.append(d / total)
        pos = d
    end = t + linger
    times.append(cycle)
    keys.append(1.0)
    kt = ";".join(f"{x / cycle:.4f}" for x in times)
    kp = ";".join(f"{k:.4f}" for k in keys)
    return kt, kp, end


def token(svg: SVG, t: dict, points, stops, start, cycle, delay, speed=270, dwell=0.32, r=9) -> str:
    """A request moving along a route, stopping at stations."""
    kt, kp, end = motion_keys(points, stops, speed, dwell, start, cycle)
    path = "M" + "L".join(f"{fmt(x)} {fmt(y)}" for x, y in points)
    s, e = start / cycle, min(end / cycle, 0.995)
    vis = f"0;{s:.4f};{s + 0.004:.4f};{e - 0.008:.4f};{e:.4f};1"
    return (f'<g class="motion" opacity="0">'
            f'<rect x="-17" y="-8" width="34" height="16" rx="8" fill="{t["ink"]}" stroke="{t["station"]}" stroke-width="3.5"/>'
            f'<animateMotion path="{path}" dur="{cycle}s" begin="{delay}s" repeatCount="indefinite" '
            f'calcMode="linear" keyTimes="{kt}" keyPoints="{kp}" rotate="auto"/>'
            f'<animate attributeName="opacity" dur="{cycle}s" begin="{delay}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{vis}" values="0;1;1;1;0;0"/></g>')


def draw_line(svg: SVG, t: dict, code: str, points, delay: float, dur: float = 0.8,
              width: float = 12, cls: str = "", radius: float = 26) -> str:
    """A line on the map. It draws itself in on load (and stays drawn with
    reduced motion)."""
    d, _ = rounded_path(points, radius)
    color = line_color(code, t)
    anim = f"animation:draw {dur}s cubic-bezier(.45,0,.2,1) {delay}s backwards"
    out = ""
    if code == "YL" and t["casing"]:
        out += (f'<path d="{d}" pathLength="1" class="dl" style="{anim}" stroke="{t["casing"]}" '
                f'stroke-width="{width + 3}" stroke-linejoin="round"/>')
    out += (f'<path d="{d}" pathLength="1" class="dl{(" " + cls) if cls else ""}" style="{anim}" '
            f'stroke="{color}" stroke-width="{width}" stroke-linejoin="round"/>')
    return out


DRAW_CSS = ".dl{stroke-dasharray:1 2}@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
POP_CSS = "@keyframes pop{from{opacity:0}to{opacity:1}}"


def heading(t: dict, key: str) -> SVG:
    title = HEADINGS[key]
    svg = SVG(W, 92, title)
    svg.add(svg.text(title, 0, 62, 40, "heros-bold", t["ink"]))
    return svg


def months(m) -> int:
    return m[0] * 12 + (m[1] - 1)


# ===========================================================================
# Hero: the system map
# ===========================================================================

Y_OR, Y_MID, Y_BL, Y_SV = 372, 492, 612, 716
X_Q, X_R, X_A, X_HR, X_E = 34, 244, 864, 1084, 1166
X_S1, X_S2 = 452, 668          # stations on each branch
OFF = 6.5                      # half the gap of the shared red/green track
CYCLE, START, WINDOW, IDLE = 20.4, 2.0, 6.5, 0.9


def hero(t: dict) -> SVG:
    H = 830
    svg = SVG(W, H, "Abhimanyu Bhagwati, applied AI engineer",
              "A transit map of the agent systems he builds: an intent router sends each request down a "
              "text-to-SQL line, a retrieval line, or an agent-with-tools line to the answer and on to "
              "human review. Evals gate releases; traces and alerts loop back to new questions.")
    svg.style(DRAW_CSS + POP_CSS)
    box = Boxes("hero")
    ink, muted = t["ink"], t["muted"]

    def label(s, x, y, size=21, style="heros", fill=None, anchor="start"):
        box.add(s, x, y, size, style, anchor)
        return svg.text(s, x, y, size, style, fill or ink, anchor)

    # -- title band ---------------------------------------------------------
    svg.add(label("Abhimanyu", -2, 88, 94, "heros-bold"), label("Bhagwati", -2, 188, 94, "heros-bold"))
    x, y = 596, 38
    for i, line in enumerate(wrap(LEDE, "heros-bold", 26, 604)):
        svg.add(label(line, x, y, 26, "heros-bold"))
        y += 36
    y += 6
    for line in wrap(ABOUT, "heros", 26, 604):
        svg.add(label(line, x, y, 26, "heros"))
        y += 36
    y += 8
    for line in wrap(NOW, "heros", 21, 604):
        svg.add(label(line, x, y, 21, "heros", muted))
        y += 30

    # A caption for the picture, in the quiet corner under the name.
    for i, line in enumerate(wrap("How a request moves through the agent systems I build.", "heros", 21, 230)):
        svg.add(label(line, 0, 286 + i * 29, 21, "heros", muted))

    # -- lines ----------------------------------------------------------------
    or_pts = [(X_R, Y_MID), (X_R + 120, Y_OR), (X_A - 120, Y_OR), (X_A, Y_MID)]
    bl_pts = [(X_R, Y_MID), (X_R + 120, Y_BL), (X_A - 120, Y_BL), (X_A, Y_MID)]
    sv_pts = [(X_E, Y_OR), (X_E, Y_SV), (X_Q, Y_SV), (X_Q, Y_MID)]
    yl_pts = [(X_A, Y_MID), (X_A + 120, Y_OR), (X_E, Y_OR)]

    # Which branch is lit when: idle first, then SQL, retrieval, agent.
    windows = {"or": (IDLE, IDLE + WINDOW), "bl": (IDLE + WINDOW, IDLE + 2 * WINDOW),
               "mid": (IDLE + 2 * WINDOW, IDLE + 3 * WINDOW)}
    idle = [(0, IDLE / CYCLE), ((IDLE + 3 * WINDOW) / CYCLE, 1)]
    for name, (a, b) in windows.items():
        svg.style(on_off_keyframes(f"k{name}", idle + [(a / CYCLE, b / CYCLE)], 0.3)
                  + f".b{name}{{animation:k{name} {CYCLE}s linear {START}s infinite}}")

    svg.add(f'<g stroke-linecap="butt">')
    svg.add(draw_line(svg, t, "SV", sv_pts, 1.25, 1.0))
    svg.add(f'<g class="bbl">{draw_line(svg, t, "BL", bl_pts, 0.45)}</g>')
    svg.add(f'<g class="bor">{draw_line(svg, t, "OR", or_pts, 0.45)}</g>')
    svg.add(draw_line(svg, t, "YL", yl_pts, 1.0, 0.6))
    svg.add(f'<g class="bmid">'
            + draw_line(svg, t, "GR", [(X_R, Y_MID + OFF), (X_A, Y_MID + OFF)], 0.45)
            + draw_line(svg, t, "RD", [(X_R, Y_MID - OFF), (X_A, Y_MID - OFF)], 0.45) + "</g>")
    svg.add(draw_line(svg, t, "RD", [(X_Q, Y_MID), (X_R, Y_MID)], 0.0, 0.5))
    svg.add(draw_line(svg, t, "RD", [(X_A, Y_MID), (X_HR, Y_MID)], 1.0, 0.4))
    # Terminus bar at the end of the red line.
    svg.add(f'<path d="M{X_HR} {Y_MID - 14}V{Y_MID + 14}" stroke="{line_color("RD", t)}" stroke-width="12" '
            f'style="animation:pop .2s 1.35s backwards"/>')
    svg.add("</g>")

    # -- stations -------------------------------------------------------------
    st, sb = t["station"], t["ink"]

    def dot(x, y, delay):
        return f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="5" fill="{st}" style="animation:pop .3s {delay}s backwards"/>'

    def hub(x, y, delay, r=14):
        return (f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{r}" fill="{st}" stroke="{sb}" stroke-width="3.5" '
                f'style="animation:pop .3s {delay}s backwards"/>')

    def capsule(x, delay):
        return (f'<rect x="{fmt(x - 10)}" y="{fmt(Y_MID - OFF - 11)}" width="20" height="{fmt(2 * OFF + 22)}" '
                f'rx="10" fill="{st}" stroke="{sb}" stroke-width="3" style="animation:pop .3s {delay}s backwards"/>')

    svg.add(dot(X_S1, Y_OR, 0.8), dot(X_S2, Y_OR, 0.9), dot(X_S1, Y_BL, 0.8), dot(X_S2, Y_BL, 0.9),
            dot(1036, Y_OR, 1.3), dot(1014, Y_SV, 1.9), dot(808, Y_SV, 2.0),
            capsule(X_S1, 0.8), capsule(X_S2, 0.9),
            hub(X_Q, Y_MID, 0.2), hub(X_R, Y_MID, 0.4), hub(X_A, Y_MID, 1.0), hub(X_E, Y_OR, 1.5, 12))

    # -- labels ---------------------------------------------------------------
    B, R, D = "heros-bold", "heros", 18     # interchange, station, detail size
    svg.add(
        label("Question", 56, 536, 22, B),
        label("Intent router", X_R - 20, 436, 22, B, anchor="end"),
        label("LangGraph", X_R - 20, 459, D, R, muted, "end"),
        # text-to-SQL
        label("Schema via MCP", X_S1, 322, 21, R, anchor="middle"),
        label("dynamic schema context", X_S1, 346, D, R, muted, "middle"),
        label("SQL model", X_S2, 322, 21, R, anchor="middle"),
        label("12B, tuned with NeMo", X_S2, 346, D, R, muted, "middle"),
        # agent with tools
        label("ReAct agent", X_S1, 444, 21, R, anchor="middle"),
        label("compact JSON actions", X_S1, 467, D, R, muted, "middle"),
        label("Tool calls", X_S2, 444, 21, R, anchor="middle"),
        label("over MCP", X_S2, 467, D, R, muted, "middle"),
        # retrieval
        label("Hybrid search", X_S1, 650, 21, R, anchor="middle"),
        label("BM25 and dense, Milvus", X_S1, 673, D, R, muted, "middle"),
        label("Reranker", X_S2, 650, 21, R, anchor="middle"),
        label("IBM Granite", X_S2, 673, D, R, muted, "middle"),
        # after the answer
        label("Answer", 886, 536, 22, B),
        label("Human review", X_HR, 536, 21, R, anchor="middle"),
        label("RAGAS evals", 1036, 322, 21, R, anchor="middle"),
        label("faithfulness, precision", 1036, 346, D, R, muted, "middle"),
        label("Release", 1146, 412, 22, B, anchor="end"),
        label("CI gates", 1146, 435, D, R, muted, "end"),
        label("Traces", 1014, 676, 21, R, anchor="middle"),
        label("replay any run", 1014, 699, D, R, muted, "middle"),
        label("Alerts", 808, 676, 21, R, anchor="middle"),
        label("Prometheus, Grafana", 808, 699, D, R, muted, "middle"),
    )

    # -- the request, taking a different route each time ----------------------
    trunk_in = [(X_Q, Y_MID), (X_R, Y_MID)]
    trunk_out = [(X_A, Y_MID), (X_HR, Y_MID)]
    routes = [
        ("or", trunk_in + or_pts[1:] + trunk_out[1:], [(X_R, Y_MID), (X_S1, Y_OR), (X_S2, Y_OR), (X_A, Y_MID)]),
        ("bl", trunk_in + bl_pts[1:] + trunk_out[1:], [(X_R, Y_MID), (X_S1, Y_BL), (X_S2, Y_BL), (X_A, Y_MID)]),
        ("mid", trunk_in + [(X_A, Y_MID), (X_HR, Y_MID)], [(X_R, Y_MID), (X_S1, Y_MID), (X_S2, Y_MID), (X_A, Y_MID)]),
    ]
    for name, pts, stops in routes:
        a, _ = windows[name]
        svg.add(token(svg, t, pts, stops, a + 0.15, CYCLE, START))

    # -- legend ---------------------------------------------------------------
    names = [(code, LINES[code]["name"]) for code in LINES]
    widths = [34 + 12 + measure(n, "heros", 21) for _, n in names]
    gap = (W - sum(widths)) / (len(names) - 1)
    x = 0
    for (code, name), w in zip(names, widths):
        svg.add(bullet(svg, t, code, x + 17, 796, 17))
        svg.add(label(name, x + 46, 803, 21, "heros"))
        x += w + gap

    box.check()
    return svg


# ===========================================================================
# Link signs
# ===========================================================================

def sign(t: dict, label: str) -> SVG:
    w = 72 + measure(label, "heros-bold", 30) + 28
    svg = SVG(round(w), 72, label)
    svg.add(f'<rect x="1" y="1" width="{fmt(w - 2)}" height="70" rx="8" fill="{t["sign"]}" '
            f'stroke="{t["sign_edge"]}" stroke-width="2"/>')
    svg.add(arrow(38, 36, 30, "#ffffff"))
    svg.add(svg.text(label, 72, 47, 30, "heros-bold", "#ffffff"))
    return svg


# ===========================================================================
# Projects
# ===========================================================================

def strip(t: dict, p: dict) -> SVG:
    """A featured project: its name, then its pipeline as a strip map."""
    H = 340
    svg = SVG(W, H, f"{p['key']}: {p['tagline']}", p["alt"])
    svg.style(POP_CSS)
    box = Boxes(p["key"])
    ink, muted, color = t["ink"], t["muted"], line_color(p["line"], t)

    def label(s, x, y, size, style="heros", fill=None, anchor="start"):
        box.add(s, x, y, size, style, anchor)
        return svg.text(s, x, y, size, style, fill or ink, anchor)

    svg.add(bullet(svg, t, p["line"], 24, 46, 24))
    svg.add(label(p["key"], 66, 64, 50, "heros-bold"))
    svg.add(label(p["tagline"], 0, 112, 25, "heros"))

    y, x0, x1 = 214, 24, W - 24
    n = len(p["stops"])
    xs = [x0 + i * (x1 - x0) / (n - 1) for i in range(n)]
    casing = (f'<path d="M{x0} {y}H{x1}" stroke="{t["casing"]}" stroke-width="15"/>'
              if p["line"] == "YL" and t["casing"] else "")
    svg.add(casing + f'<path d="M{x0} {y}H{x1}" stroke="{color}" stroke-width="12"/>')
    for x in (x0, x1):
        svg.add(f'<path d="M{fmt(x)} {y - 15}V{y + 15}" stroke="{color}" stroke-width="12"/>')

    # A train runs the line; each station lights as it passes.
    cycle, speed, dwell, start = 11.0, 190.0, 0.45, 0.4
    kt, kp, end = motion_keys([(x0, y), (x1, y)], [(x, y) for x in xs[1:-1]], speed, dwell, start, cycle, 1.6)
    t_at, tt = [], start
    for i, x in enumerate(xs):
        if i:
            tt += (x - xs[i - 1]) / speed
        t_at.append(tt)
        if 0 < i < n - 1:
            tt += dwell
    for i, x in enumerate(xs):
        name = f"lit{i}"
        on, off = t_at[i] / cycle * 100, min(end / cycle * 100, 99.5)
        svg.style(f"@keyframes {name}{{0%,{on - 0.01:.2f}%{{opacity:0}}{on:.2f}%,{off:.2f}%{{opacity:1}}"
                  f"{off + 0.5:.2f}%,100%{{opacity:0}}}}"
                  f".{name}{{animation:{name} {cycle}s linear infinite}}")
        terminus = i in (0, n - 1)
        r = 13 if terminus else 10
        svg.add(f'<circle cx="{fmt(x)}" cy="{y}" r="{r}" fill="{t["station"]}" stroke="{ink if terminus else color}" '
                f'stroke-width="{3.5 if terminus else 4}"/>')
        svg.add(f'<circle class="{name} motion" cx="{fmt(x)}" cy="{y}" r="{r - 5}" fill="{color}"/>')
        anchor = "start" if i == 0 else "end" if i == n - 1 else "middle"
        ax = x - 13 if i == 0 else x + 13 if i == n - 1 else x
        stop, detail = p["stops"][i]
        svg.add(label(stop, ax, y - 34, 22, "heros-bold" if terminus else "heros", anchor=anchor))
        svg.add(label(detail, ax, y + 50, 19, "heros", muted, anchor))
    path = f"M{x0} {y}L{x1} {y}"
    vis = f"0;{start / cycle:.4f};{min(end / cycle, 0.99):.4f};1"
    svg.add(f'<g class="motion" opacity="0"><rect x="-15" y="-7" width="30" height="14" rx="7" fill="{ink}" '
            f'stroke="{t["station"]}" stroke-width="3"/>'
            f'<animateMotion path="{path}" dur="{cycle}s" repeatCount="indefinite" calcMode="linear" '
            f'keyTimes="{kt}" keyPoints="{kp}"/>'
            f'<animate attributeName="opacity" dur="{cycle}s" repeatCount="indefinite" calcMode="discrete" '
            f'keyTimes="{vis}" values="0;1;0;0"/></g>')

    # Footer: install command, facts, stack.
    fy = 314
    x = 0
    if p["code"]:
        svg.add(label(p["code"], 0, fy, 20, "mono"))
        x = measure(p["code"], "mono", 20) + 28
    svg.add(label(p["facts"], x, fy, 20, "heros", muted))
    svg.add(label(p["tech"], W, fy, 20, "heros", muted, "end"))
    box.check()
    return svg


MINI_W = 588


def minicard_lines(p: dict):
    return wrap(p["tagline"], "heros", 23, MINI_W - 10)[:2], wrap(p["desc"], "heros", 19, MINI_W - 20)[:3]


MINI_H = max(92 + 31 * len(a) + 4 + 27 * len(b) + 30 for a, b in map(minicard_lines, MORE)) + 10


def minicard(t: dict, p: dict) -> SVG:
    """A smaller project, half width."""
    svg = SVG(MINI_W, MINI_H, f"{p['key']}: {p['tagline']}", p["desc"])
    ink, muted = t["ink"], t["muted"]
    tagline, desc = minicard_lines(p)
    svg.add(bullet(svg, t, p["line"], 18, 33, 18))
    svg.add(svg.text(p["key"], 48, 46, 34, "heros-bold", ink))
    y = 92
    for line in tagline:
        svg.add(svg.text(line, 0, y, 23, "heros", ink))
        y += 31
    y += 4
    for line in desc:
        svg.add(svg.text(line, 0, y, 19, "heros", muted))
        y += 27
    svg.add(svg.text(p["tech"], 0, y + 10, 18, "heros-bold", muted))
    return svg


# ===========================================================================
# Experience: the career line, to scale
# ===========================================================================

def experience(t: dict) -> SVG:
    H = 690
    svg = SVG(W, H, "Experience", "; ".join(f"{e['role']}, {e['org']} ({e['dates']})" for e in EXPERIENCE))
    svg.style(POP_CSS + "@keyframes ping{0%{transform:scale(1);opacity:.7}70%,100%{transform:scale(2.6);opacity:0}}"
              ".ping{transform-box:fill-box;transform-origin:center;animation:ping 2s ease-out infinite}")
    box = Boxes("experience")
    ink, muted, rule = t["ink"], t["muted"], t["rule"]

    def label(s, x, y, size, style="heros", fill=None, anchor="start"):
        box.add(s, x, y, size, style, anchor)
        return svg.text(s, x, y, size, style, fill or ink, anchor)

    m0, m1 = months(START_MONTH), months(NOW_MONTH)
    xa, xb = 24, W - 40

    def X(m):
        return xa + (months(m) - m0) / (m1 - m0) * (xb - xa)

    yw, ys = 110, 146          # work line, study line
    # Year ticks.
    for year in range(START_MONTH[0] + 1, NOW_MONTH[0] + 1):
        x = X((year, 1))
        svg.add(f'<path d="M{fmt(x)} 70V{yw - 14}" stroke="{rule}" stroke-width="2"/>')
        svg.add(label(str(year), x + 6, 64, 18, "heros", muted))

    red = line_color("RD", t)
    # Work: Rakuten, then the US roles. Study runs alongside on its own track.
    svg.add(f'<path d="M{fmt(X((2021, 12)))} {yw}H{fmt(X((2023, 6)))}" stroke="{ink}" stroke-width="10"/>')
    svg.add(f'<path d="M{fmt(X((2024, 4)))} {yw}H{fmt(xb)}" stroke="{ink}" stroke-width="10"/>')
    # The move: a dashed transfer from Bengaluru to Virginia Tech.
    svg.add(f'<path d="M{fmt(X((2023, 6)))} {yw}C{fmt(X((2023, 7)))} {yw} {fmt(X((2023, 7)))} {ys} '
            f'{fmt(X((2023, 8)))} {ys}" stroke="{ink}" stroke-width="3" stroke-dasharray="2 6" stroke-linecap="round"/>')
    svg.add(f'<path d="M{fmt(X((2023, 8)))} {ys}H{fmt(X((2025, 5)))}" stroke="{ink}" stroke-width="10"/>'
            f'<path d="M{fmt(X((2023, 8)))} {ys}H{fmt(X((2025, 5)))}" stroke="{t["station"]}" stroke-width="4"/>')
    svg.add(f'<path d="M{fmt(X((2025, 5)))} {ys}V{yw}" stroke="{ink}" stroke-width="3"/>')

    # Stations and leaders down to the columns.
    col_w = W / len(EXPERIENCE)
    top = 236
    for i, e in enumerate(EXPERIENCE):
        sx = X(e["start"])
        sy = ys if e.get("edu") else yw
        cx = i * col_w + 2
        # Leader: down, across, down.
        mid = 196 if not e.get("edu") else 200
        svg.add(f'<path d="M{fmt(sx)} {sy + 12}V{mid}H{fmt(cx + 1)}V{top - 34}" stroke="{rule}" stroke-width="2" '
                f'stroke-linejoin="round"/>')
        svg.add(f'<circle cx="{fmt(sx)}" cy="{sy}" r="11" fill="{t["station"]}" stroke="{ink}" stroke-width="3.5"/>')
        y = top
        svg.add(label(e["dates"], cx, y - 10, 18, "heros", muted))
        y += 22
        for line in wrap(e["role"], "heros-bold", 21, col_w - 22):
            svg.add(label(line, cx, y, 21, "heros-bold"))
            y += 27
        for line in wrap(e["org"], "heros", 19, col_w - 22):
            svg.add(label(line, cx, y, 19, "heros"))
            y += 25
        svg.add(label(e["where"], cx, y, 18, "heros", muted))
        y += 24
        for big, text in e["facts"]:
            y += 34
            svg.add(label(big, cx, y, 30, "heros-bold"))
            y += 6
            for line in wrap(text, "heros", 18, col_w - 26):
                y += 24
                svg.add(label(line, cx, y, 18, "heros", muted))
            y += 4
    # You are here.
    svg.add(f'<circle class="ping motion" cx="{fmt(xb)}" cy="{yw}" r="13" fill="{red}"/>'
            f'<circle cx="{fmt(xb)}" cy="{yw}" r="13" fill="{red}" stroke="{t["station"]}" stroke-width="4"/>')
    svg.add(label("You are here", xb + 22, yw + 46, 18, "heros-bold", anchor="end"))
    box.check()
    return svg


# ===========================================================================
# Toolkit, footer
# ===========================================================================

def toolkit(t: dict) -> SVG:
    cols, col_w, row_h = 3, W / 3, 196
    H = row_h * 2
    svg = SVG(W, H, "Toolkit", "; ".join(f"{LINES[c]['name']}: {s}" for c, s in TOOLKIT))
    ink, muted = t["ink"], t["muted"]
    for i, (code, tools) in enumerate(TOOLKIT):
        x = (i % cols) * col_w
        y = (i // cols) * row_h + 26
        svg.add(bullet(svg, t, code, x + 16, y, 16))
        svg.add(svg.text(LINES[code]["name"], x + 44, y + 8, 24, "heros-bold", ink))
        yy = y + 48
        for line in wrap(tools, "heros", 19, col_w - 40)[:5]:
            svg.add(svg.text(line, x, yy, 19, "heros", ink))
            yy += 27
    return svg


def footer(t: dict) -> SVG:
    H = 330
    svg = SVG(W, H, FOOTER["ask"], FOOTER["about"])
    ink, muted = t["ink"], t["muted"]
    red = line_color("RD", t)
    # The red line comes in from the left and ends here.
    svg.add(f'<path d="M0 34H{W - 40}" stroke="{red}" stroke-width="12"/>'
            f'<path d="M{W - 40} 20V48" stroke="{red}" stroke-width="12"/>')
    y = 118
    for line in wrap(FOOTER["ask"], "heros-bold", 44, W - 80):
        svg.add(svg.text(line, 0, y, 44, "heros-bold", ink))
        y += 54
    y += 4
    for line in wrap(FOOTER["about"], "heros", 22, W - 160):
        svg.add(svg.text(line, 0, y, 22, "heros", muted))
        y += 31
    svg.add(svg.text(FOOTER["colophon"], 0, H - 12, 19, "heros", muted))
    return svg


# ===========================================================================
# README
# ===========================================================================

def pic(stem: str, alt: str, width: str = "100%", href: str | None = None) -> str:
    img = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{stem}-dark.svg">'
           f'<img src="assets/{stem}-light.svg" width="{width}" alt="{alt}"></picture>')
    return f'<a href="{href}">{img}</a>' if href else img


def signs() -> str:
    return "\n".join(
        f'  <a href="{url}"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/sign-{key}-dark.svg">'
        f'<img src="assets/sign-{key}-light.svg" height="46" alt="{label}"></picture></a>'
        for key, label, url in LINKS)


CV_DETAILS = """**AI/ML Software Engineer**, 22nd Century Technologies, McLean, VA. *May 2025 to now*
- Built and deployed a production multi-agent system with an enterprise client's CTO and solution architect, from workflow discovery through rollout: a LangGraph orchestrator routes each query by intent to a Text-to-SQL or RAG sub-agent, calling Claude and other foundation models through Amazon Bedrock over S3 documents indexed in OpenSearch.
- Cut the SQL agent's hallucinated table names 35% through context engineering (MCP-based dynamic schema context) and by fine-tuning a 12B model with NVIDIA NeMo on the client's schemas, within their PII-masking and data-leakage rules.
- Delivered a proposal-drafting agent end to end (Gemini 1.5 Pro, Milvus RAG, React/TypeScript/Next.js UI) that cut a client team's manual drafting effort 40%. When the team feared it would replace them, redesigned it as a human-in-the-loop assistant and phased features in; they now use it daily.
- Rewrote pipeline stages in Rust (PyO3) to meet a client throughput SLA: 17× faster than Python on the same workload.

**AI Software Engineer Intern (co-op)**, 22nd Century Technologies, McLean, VA. *Aug 2024 to May 2025*
- Built the evaluation framework for a client RAG agent (RAGAS Faithfulness and Context Precision on the client's ground-truth set) and shipped the agent at 93% answer accuracy: hybrid BM25 + dense retrieval on Milvus, IBM Granite reranker.
- Designed a compact JSON action/observation schema that cut ReAct token use 60% to fit a client cost ceiling, and set up pytest and GitHub Actions CI for the agent services.

**Cloud Research Intern**, Commonwealth Cyber Initiative, Arlington, VA. *Apr 2024 to Aug 2024*
- Built Python telemetry and REST middleware for 72+ edge devices on a 5G testbed: sub-100 ms latency, 99.7% data quality.

**Software Development Engineer (Customer Engineering)**, Rakuten Symphony, Bengaluru, India. *Dec 2021 to Jun 2023*
- Delivered 2 telecom-operator integrations as part of the customer engineering team: joined operator calls with the team lead and a senior engineer, helped turn requirements into technical scope, then built and integrated the solution.
- Cut deployment errors 60% across customer environments with reusable Azure DevOps and Jenkins CI/CD rollout patterns, and contributed Kubernetes performance tuning at customer sites that raised pipeline throughput 40%.
- Set up Prometheus and Grafana observability (SLIs, SLOs, alerting) over 2M+ daily events. Rolled back a failed release with the team, traced the cause in logs, fixed it with the customer's experts, and added monitoring for that failure class.

**Education**: M.Eng., Computer Science and Applications, Virginia Tech (2023 to 2025). B.Tech., Computer Science and Engineering, Chandigarh University (2016 to 2020)."""


def readme() -> str:
    def head(key):
        return f"<p>{pic('h-' + key, HEADINGS[key])}</p>"

    featured = "\n\n".join(
        f"<p>{pic('strip-' + p['key'].lower(), p['key'] + ': ' + p['tagline'] + '. ' + p['alt'], href=f'{GH}/{p['key']}')}</p>"
        for p in FEATURED)
    pairs = []
    for i in range(0, len(MORE), 2):
        cells = "\n".join("  " + pic("card-" + p["key"].lower(), f"{p['key']}: {p['tagline']}. {p['desc']}", "49%",
                                     f"{GH}/{p['key']}") for p in MORE[i:i + 2])
        pairs.append(f"<p>\n{cells}\n</p>")
    also = "\n".join(f"- [**{k}**]({GH}/{k}): {d}" for k, d in ALSO)
    hero_alt = (f"Abhimanyu Bhagwati. {LEDE} {ABOUT} A transit map shows how a request moves through his "
                "agent systems: an intent router sends it down a text-to-SQL line, a retrieval line or an "
                "agent-with-tools line to the answer and on to human review; evals gate releases, and traces "
                "and alerts loop back.")
    return f"""<!-- Built by scripts/build.py. The arrival board is redrawn every morning by .github/workflows/board.yml -->

<p>{pic("hero", hero_alt)}</p>

<p>
{signs()}
</p>

{head("recent")}

<p>{pic("board", "An arrival board listing my most recently pushed public repositories, with days since each push.")}</p>

{head("open-source")}

{featured}

{head("more")}

{chr(10).join(pairs)}

<details>
<summary><b>Also on GitHub</b></summary>
<br>

{also}
- **Gemma 4 coding-agent prompt study** (public Kaggle notebook): four A/B rounds on the same 20 SWE-bench-style tasks; the best prompt resolved 10 of 20, up from 8.

</details>

{head("experience")}

<p>{pic("experience", "Career timeline: " + "; ".join(f"{e['role']}, {e['org']}, {e['dates']}" for e in EXPERIENCE))}</p>

<details>
<summary><b>What I did there</b></summary>
<br>

{CV_DETAILS}

</details>

{head("toolkit")}

<p>{pic("toolkit", "Toolkit. " + " ".join(f"{LINES[c]['name']}: {s}." for c, s in TOOLKIT))}</p>

<p>{pic("footer", FOOTER["ask"] + " " + FOOTER["about"])}</p>

<p>
{signs()}
</p>
"""


# ===========================================================================

def main():
    ASSETS.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        out = lambda stem: ASSETS / f"{stem}-{name}.svg"  # noqa: E731
        hero(t).save(out("hero"))
        experience(t).save(out("experience"))
        toolkit(t).save(out("toolkit"))
        footer(t).save(out("footer"))
        for key in HEADINGS:
            heading(t, key).save(out(f"h-{key}"))
        for key, label, _ in LINKS:
            sign(t, label).save(out(f"sign-{key}"))
        for p in FEATURED:
            strip(t, p).save(out(f"strip-{p['key'].lower()}"))
        for p in MORE:
            minicard(t, p).save(out(f"card-{p['key'].lower()}"))
    (ROOT / "README.md").write_text(readme(), encoding="utf-8")
    svgs = list(ASSETS.glob("*.svg"))
    total = sum(f.stat().st_size for f in svgs)
    print(f"wrote {len(svgs)} svgs ({total / 1024:.0f} KB) and README.md")


if __name__ == "__main__":
    main()
