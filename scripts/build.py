#!/usr/bin/env python3
"""Build the profile graphics (assets/*.svg) and README.md.

    python3 scripts/build.py

Standard library only. All content lives in the DATA section: edit it and
re-run. The activity card is built separately by scripts/activity.py, which
GitHub Actions runs every day.
"""
from __future__ import annotations

import math
from pathlib import Path

from svgkit import (SVG, THEMES, Font, brand_color, dot_grid, fmt, icon, layout,
                    linear, measure, panel, shimmer_gradient, wrap)

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
GH = "https://github.com/AbhimanyuBhagwati"

# ===========================================================================
# DATA
# ===========================================================================

LINKS = [
    ("portfolio", "Portfolio", "globe", "https://abhimanyubhagwati.github.io/"),
    ("linkedin", "LinkedIn", "linkedin", "https://www.linkedin.com/in/abhimanyubhagwati/"),
    ("email", "Email", "mail", "mailto:abhiwati97@gmail.com"),
]

TAGLINES = [
    "I ship LLM agents into enterprise production.",
    "From workflow discovery to production rollout.",
    "Multi-agent orchestration · RAG · Text-to-SQL.",
    "Plus the evals that show it actually works.",
    "Three agent tools published on PyPI.",
]

IMPACT = [
    ("RUST · PYO3", "17×", "faster pipeline stages",
     "Rewrote pipeline stages in Rust to meet a client throughput SLA.", ("cyan", "indigo")),
    ("RAG · EVALS", "93%", "answer accuracy, shipped",
     "Client RAG agent: hybrid BM25 + dense retrieval on Milvus, Granite reranker.", ("indigo", "violet")),
    ("TEXT-TO-SQL", "−35%", "hallucinated table names",
     "MCP-based dynamic schema context plus a 12B model fine-tuned with NeMo.", ("violet", "pink")),
    ("AGENT DESIGN", "−60%", "ReAct token use",
     "A compact JSON action/observation schema, to fit a client cost ceiling.", ("teal", "cyan")),
    ("HUMAN-IN-THE-LOOP", "−40%", "manual drafting effort",
     "Proposal-drafting agent, redesigned as an assistant the team now uses daily.", ("blue", "indigo")),
    ("DEEP RESEARCH", "1,863", "source-linked findings",
     "From 429 papers in one 6-hour deepr run; 1% of quotes flagged unsupported.", ("pink", "violet")),
]

FEATURED = [
    dict(key="deepr", icon="search", badge="research agent", accent=("cyan", "indigo"),
         tagline="A deep-research agent that checks its own quotes",
         desc="Local-first research agent that runs for hours, pauses to ask you questions, "
              "survives a crash, and re-checks every quote against the source it cites.",
         highlight=[("429 papers", "text"), (" → ", "cyan"), ("1,863 source-linked findings", "text"),
                    ("  ·  425 tests", "muted")],
         lang="Python", tech=["LangGraph", "SQLite", "LanceDB"]),
    dict(key="easyloops", icon="loop", badge="on PyPI", accent=("teal", "cyan"),
         tagline="The agent harness for whatever open model you have",
         desc="Benchmarks your local models on tool calling and code repair, then routes work "
              "by score. The harness, not the model, judges pass or fail.",
         highlight=[("$ ", "faint"), ("pip install easyloops", "text"), ("   # zero dependencies", "faint")],
         lang="Python", tech=["Ollama", "local LLMs", "stdlib only"]),
    dict(key="TraceForge", icon="pulse", badge="on PyPI", accent=("indigo", "violet"),
         tagline="Record, replay and fuzz tool-calling agents",
         desc="Records agent runs as content-addressed traces, replays them without re-running "
              "the model, and fuzzes tool responses.",
         highlight=[("$ ", "faint"), ("pip install traceforge", "text"), ("   # replay without the model", "faint")],
         lang="Python", tech=["agent testing", "Ollama", "YAML"]),
    dict(key="orbit-cli", icon="orbit", badge="on PyPI", accent=("violet", "pink"),
         tagline="A local-first, multi-model DevOps CLI agent",
         desc="Plans multi-step goals across local models and keeps the LLM out of the safety "
              "path: 173 regex patterns in 4 risk tiers decide what runs.",
         highlight=[("$ ", "faint"), ("pip install orbit-cli", "text"), ("   # 300 tests", "faint")],
         lang="Python", tech=["Ollama", "Kubernetes", "Docker"]),
]

MORE = [
    dict(key="modeldex", icon="cards", accent=("pink", "amber"),
         tagline="Every AI model as a collectible card",
         desc="Compare models side by side. A daily GitHub Action syncs models.dev and "
              "Hugging Face, validates the data, and republishes the site.",
         lang="TypeScript", tech=["GitHub Actions", "Pages"]),
    dict(key="quest-display", icon="vr", accent=("blue", "cyan"),
         tagline="A Meta Quest 3 as monitors for your Mac",
         desc="Streams Mac screens, virtual desktops and sound to a Quest 3 over USB-C, "
              "about 15–35 ms away, at up to 120 fps.",
         lang="Python", tech=["Swift", "C++", "Kotlin"]),
    dict(key="swarm-control", icon="nodes", accent=("amber", "orange"),
         tagline="Mission control for AI agent swarms",
         desc="Fault-tolerant orchestration with chaos engineering built in: heartbeats, "
              "dead-agent detection, task requeue, live dashboard.",
         lang="Python", tech=["FastAPI", "asyncio"]),
    dict(key="bitewing", icon="tooth", accent=("teal", "green"),
         tagline="On-device clinical AI for dentistry",
         desc="MedGemma 1.5 4B reads dental radiographs and a local LLM drafts pre-visit "
              "triage. No patient data leaves the machine.",
         lang="Python", tech=["MedGemma", "Ollama", "Flask"]),
    dict(key="netflix-sql-ai", icon="database", accent=("red", "pink"),
         tagline="Plain-English questions over a SQL database",
         desc="Local text-to-SQL with CodeLlama on Ollama over PostgreSQL, with a "
              "preview-before-execute safety layer.",
         lang="Python", tech=["PostgreSQL", "Ollama"]),
    dict(key="servicing-agent-demo", icon="chat", accent=("cyan", "blue"),
         tagline="A customer-servicing agent on Agentforce",
         desc="Router and subagents in Agent Script, Apex actions, an MCP tool, and a "
              "handoff case for a person. 71 Apex tests.",
         lang="Apex", tech=["Agentforce", "MCP"]),
]

ALSO = [
    ("voice-transcriber", "Real-time, on-device dictation with Whisper large-v3 (PyTorch on MPS/CUDA/CPU)."),
    ("cpp_to_rust_lru", "O(1) LRU cache in C++ and safe Rust, with a cross-validated, sanitizer-tested benchmark."),
    ("chronos2-forecasting-benchmark", "Zero-shot evaluation of Amazon's Chronos-2 on four time series."),
    ("adk-intern-demo", "One agent, four tools: a tiny Google ADK demo that runs locally on Ollama."),
]

LANG_COLORS = {"Python": "#3572A5", "TypeScript": "#3178c6", "Rust": "#dea584", "Apex": "#1797c0",
               "Swift": "#F05138", "HTML": "#e34c26"}

# (start, end) as (year, month); end None means "now".
NOW = (2026, 12)
EXPERIENCE = [
    dict(role="AI/ML Software Engineer", org="22nd Century Technologies", where="McLean, VA",
         start=(2025, 5), end=None, dates="May 2025 – now", accent=("cyan", "indigo")),
    dict(role="AI Software Engineer Intern (co-op)", org="22nd Century Technologies", where="McLean, VA",
         start=(2024, 8), end=(2025, 5), dates="Aug 2024 – May 2025", accent=("indigo", "violet")),
    dict(role="Cloud Research Intern", org="Commonwealth Cyber Initiative", where="Arlington, VA",
         start=(2024, 4), end=(2024, 8), dates="Apr – Aug 2024", accent=("teal", "green")),
    dict(role="M.Eng., Computer Science & Applications", org="Virginia Tech", where="",
         start=(2023, 8), end=(2025, 5), dates="Aug 2023 – May 2025", accent=("amber", "orange"), edu=True),
    dict(role="Software Development Engineer", org="Rakuten Symphony", where="Customer Engineering · Bengaluru",
         start=(2021, 12), end=(2023, 6), dates="Dec 2021 – Jun 2023", accent=("pink", "red")),
]

STACK = [
    ("AGENTS & LLMS", "cyan", [
        ("LangGraph", "langgraph"), ("LangChain", "langchain"), ("MCP", "modelcontextprotocol"),
        ("Claude", "claude"), ("Gemini", "googlegemini"), ("Amazon Bedrock", "cloud"),
        ("NVIDIA NeMo", "nvidia"), ("Ollama", "ollama"), ("Hugging Face", "huggingface"),
        ("Claude Code", "anthropic"), ("Context engineering", "spark"), ("Fine-tuning · LoRA", "flask"),
    ]),
    ("RETRIEVAL & EVALS", "violet", [
        ("RAG · BM25 + dense", "database"), ("Text-to-SQL", "database"), ("Milvus", "milvus"),
        ("OpenSearch", "opensearch"), ("ChromaDB", "database"), ("LanceDB", "database"),
        ("RAGAS", "check"), ("pytest", "pytest"), ("Trace replay", "loop"),
        ("A/B prompt tests", "branch"), ("Human-in-the-loop", "check"),
    ]),
    ("LANGUAGES", "green", [
        ("Python", "python"), ("TypeScript", "typescript"), ("Rust · PyO3", "rust"),
        ("SQL", "database"), ("PostgreSQL", "postgresql"), ("Snowflake", "snowflake"),
        ("FastAPI", "fastapi"), ("asyncio", "python"), ("React", "react"), ("Next.js", "nextdotjs"),
    ]),
    ("CLOUD & OPS", "amber", [
        ("AWS · S3 · OpenSearch", "cloud"), ("Azure", "cloud"), ("Docker", "docker"),
        ("Kubernetes", "kubernetes"), ("GitHub Actions", "githubactions"), ("Jenkins", "jenkins"),
        ("Prometheus", "prometheus"), ("Grafana", "grafana"),
    ]),
]

SECTIONS = {
    "impact": ("01", "Impact", "// measured in production"),
    "open-source": ("02", "Open source", "// three agent tools on PyPI, plus a research agent"),
    "builds": ("03", "More builds", "// mostly local-first"),
    "experience": ("04", "Experience", "// 4 years in software, 2+ shipping LLM agents"),
    "stack": ("05", "Stack", "// what I reach for"),
    "activity": ("06", "Activity", "// refreshed every day by GitHub Actions"),
}


# ===========================================================================
# Helpers
# ===========================================================================

def pal(t: dict, names) -> list[str]:
    return [t[n] for n in names]


def keyframes_pulse(name: str, peak: float, period: float, hi: float = 0.95, decay: float = 0.6) -> str:
    """Keyframes that flash to `hi` at `peak` seconds into `period`, then fade
    out over `decay` seconds (wrapping round the end of the cycle)."""
    p = (peak % period) / period * 100
    w = decay / period * 100
    end = p + w
    if p == 0:
        frames = f"0%{{opacity:{hi}}}{w:.2f}%,100%{{opacity:0}}"
    elif end <= 100:
        frames = (f"0%,{max(p - 0.6, 0):.2f}%{{opacity:0}}{p:.2f}%{{opacity:{hi}}}"
                  f"{end:.2f}%,100%{{opacity:0}}")
    else:
        over = end - 100
        at0 = hi * over / w
        frames = (f"0%{{opacity:{at0:.3f}}}{over:.2f}%,{max(p - 0.6, over + 0.01):.2f}%{{opacity:0}}"
                  f"{p:.2f}%{{opacity:{hi}}}100%{{opacity:{at0:.3f}}}")
    return f"@keyframes {name}{{{frames}}}"


def bezier_len(p0, p1, p2, p3, n=64) -> float:
    total, prev = 0.0, p0
    for i in range(1, n + 1):
        s = i / n
        x = (1 - s) ** 3 * p0[0] + 3 * (1 - s) ** 2 * s * p1[0] + 3 * (1 - s) * s ** 2 * p2[0] + s ** 3 * p3[0]
        y = (1 - s) ** 3 * p0[1] + 3 * (1 - s) ** 2 * s * p1[1] + 3 * (1 - s) * s ** 2 * p2[1] + s ** 3 * p3[1]
        total += math.dist(prev, (x, y))
        prev = (x, y)
    return total


def rich(svg: SVG, t: dict, segments, x: float, y: float, size: float, style: str = "mono",
         glyph_attrs=None) -> tuple[str, float]:
    """A line made of (text, colour-name) segments. Returns (markup, end x)."""
    parts = []
    for text, color in segments:
        parts.append(svg.text(text, x, y, size, style, t.get(color, color), glyph_attrs=glyph_attrs))
        x += measure(text, style, size)
    return "".join(parts), x


def odometer(svg: SVG, s: str, x: float, y: float, size: float, style: str, paint: str,
             delay: float = 0.0) -> str:
    """Draw s with each digit rolling up into place; filled with `paint`."""
    items, width_u = layout(s, style)
    k = size / 1000
    step = size * 1.2
    mid = svg.uid("m")
    inner = []
    col = 0
    for gstyle, ch, xu in items:
        gx = x + xu * k
        font = Font.get(gstyle)
        if ch.isdigit():
            d = int(ch)
            seq = list(range(10)) + list(range(d + 1))
            adv = font.glyphs[ch][0] * k
            cid = svg.uid("c")
            svg.define(f'<clipPath id="{cid}"><rect x="{fmt(gx - 3)}" y="{fmt(y - size * 0.98)}" '
                       f'width="{fmt(adv + 6)}" height="{fmt(size * 1.22)}"/></clipPath>')
            digits = "".join(
                svg.text(str(n), gx + (adv - font.glyphs[str(n)][0] * k) / 2, y + i * step, size, style, fill="#fff")
                for i, n in enumerate(seq))
            final = (len(seq) - 1) * step
            inner.append(f'<g clip-path="url(#{cid})"><g class="roll" style="transform:translateY(-{fmt(final)}px);'
                         f'animation-delay:{delay + col * 0.12:.2f}s">{digits}</g></g>')
            col += 1
        elif ch != " ":
            inner.append(svg.text(ch, gx, y, size, style, fill="#fff"))
    w = width_u * k
    top, h = y - size * 1.05, size * 1.45
    svg.define(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="{fmt(x - 6)}" y="{fmt(top)}" width="{fmt(w + 12)}" '
               f'height="{fmt(h)}">{"".join(inner)}</mask>')
    return (f'<rect x="{fmt(x - 6)}" y="{fmt(top)}" width="{fmt(w + 12)}" height="{fmt(h)}" fill="{paint}" '
            f'mask="url(#{mid})"/>')


ROLL_CSS = (".roll{animation:roll 2s cubic-bezier(.12,.82,.22,1) both}"
            "@keyframes roll{from{transform:translateY(0)}}")
FADE_UP_CSS = (".up{animation:up .9s cubic-bezier(.2,.7,.2,1) both}"
               "@keyframes up{from{opacity:0;transform:translateY(14px)}}")
BLINK_CSS = ".blink{animation:blink 1.05s step-end infinite}@keyframes blink{50%{opacity:0}}"


# ===========================================================================
# Cards
# ===========================================================================

def hero(t: dict) -> SVG:
    W, H = 1200, 420
    svg = SVG(W, H, "Abhimanyu Bhagwati, Applied AI Engineer",
              "Banner with name and role, a rotating tagline, and an animated agent graph: a query "
              "goes to an orchestrator, which routes it to text-to-SQL, RAG or MCP tools, then to evals.")
    svg.add(panel(svg, t, 1, 1, W - 2, H - 2, r=28))
    svg.add(dot_grid(svg, t, 600, 14, 580, 392))

    # ---- left: kicker, name, rotating tagline, pills -------------------------
    x0 = 66
    svg.style(".ping{animation:ping 2.4s cubic-bezier(0,0,.2,1) infinite;transform-box:fill-box;transform-origin:center}"
              "@keyframes ping{0%{transform:scale(1);opacity:.75}75%,100%{transform:scale(2.7);opacity:0}}")
    svg.add(f'<circle class="ping motion" cx="{x0 + 6}" cy="85" r="5.5" fill="{t["green"]}"/>'
            f'<circle cx="{x0 + 6}" cy="85" r="5.5" fill="{t["green"]}"/>')
    svg.add(svg.text("APPLIED AI ENGINEER  ·  WASHINGTON, DC", x0 + 24, 91, 15, "mono", t["muted"], tracking=0.12))

    svg.add(svg.text("Abhimanyu", x0 - 5, 180, 90, "display", t["text"], tracking=-0.015))
    svg.add(svg.gradient_text("Bhagwati", x0 - 5, 270, 90, "display", shimmer_gradient(svg, t["grad"], 9),
                              tracking=-0.015))

    ty, size = 331, 23
    svg.add(svg.text("›", x0, ty + 1, 30, "mono-bold", t["cyan"]))
    tx = x0 + 30
    per, n = 4.0, len(TAGLINES)
    T = per * n
    dt = 0.032
    caret_frames = []
    for k, phrase in enumerate(TAGLINES):
        s = per * k
        a, b, c = s / T * 100, (s + 3.45) / T * 100, (s + 3.7) / T * 100
        if k == 0:
            group = f"0%,{b:.2f}%{{opacity:1}}{c:.2f}%,100%{{opacity:0}}"
        else:
            group = f"0%,{a - 0.01:.2f}%{{opacity:0}}{a:.2f}%,{b:.2f}%{{opacity:1}}{c:.2f}%,100%{{opacity:0}}"
        glyph = (f"0%,{a:.2f}%{{opacity:0}}{a + 0.02:.2f}%,{(s + 3.75) / T * 100:.2f}%{{opacity:1}}"
                 f"{(s + 3.8) / T * 100:.2f}%,100%{{opacity:0}}")
        svg.style(f".tl{k}{{opacity:{1 if k == 0 else 0};animation:tl{k} {T}s linear infinite}}"
                  f"@keyframes tl{k}{{{group}}}"
                  f".ty{k}{{animation:ty{k} {T}s step-end infinite backwards}}@keyframes ty{k}{{{glyph}}}")
        items, _ = layout(phrase, "sans", 0)
        svg.add(f'<g class="tl{k}">' + svg.text(
            phrase, tx, ty, size, "sans", t["muted"],
            glyph_attrs=lambda i, ch, k=k: f'class="ty{k}" style="animation-delay:{i * dt:.3f}s"') + "</g>")
        caret_frames.append((s, 0.0))
        for i, (_, ch, xu) in enumerate(items):
            nxt = measure(phrase[: i + 1], "sans", size)
            caret_frames.append((s + i * dt + 0.001, nxt))
        caret_frames.append((s + 3.72, 0.0))
    caret_frames.sort()
    frames = "".join(f"{tm / T * 100:.3f}%{{transform:translateX({fmt(xv + 3)}px)}}" for tm, xv in caret_frames)
    svg.style(f".caret{{animation:caret {T}s step-end infinite}}@keyframes caret{{{frames}}}" + BLINK_CSS)
    svg.add(f'<g class="caret motion"><rect class="blink" x="{tx}" y="{ty - 19}" width="2.6" height="25" rx="1.3" '
            f'fill="{t["cyan"]}"/></g>')

    px, py, ph = x0, 358, 32
    for bold, rest in [("4 yrs", " in software"), ("2+ yrs", " shipping agents"), ("3", " tools on PyPI")]:
        w = measure(bold + rest, "mono", 14) + 28
        svg.add(f'<rect x="{fmt(px)}" y="{py}" width="{fmt(w)}" height="{ph}" rx="{ph / 2}" fill="{t["surface"]}" '
                f'fill-opacity=".75" stroke="{t["border2"]}"/>')
        svg.add(svg.text(bold, px + 14, py + 21, 14, "mono-bold", t["text"]))
        svg.add(svg.text(rest, px + 14 + measure(bold, "mono-bold", 14), py + 21, 14, "mono", t["muted"]))
        px += w + 10
    assert px < 640, px

    # ---- right: agent graph ---------------------------------------------------
    cx = 905
    nodes = {
        "q": (cx, 86, "query", "faint"),
        "o": (cx, 168, "orchestrator", "cyan"),
        "s": (cx - 168, 258, "text-to-sql", "green"),
        "r": (cx, 258, "rag", "violet"),
        "m": (cx + 168, 258, "mcp tools", "amber"),
        "e": (cx, 344, "evals ✓", "pink"),
    }
    branches = ["s", "r", "m"]
    edges = [("q", "o")] + [("o", b) for b in branches] + [(b, "e") for b in branches]

    def edge_path(a, b):
        (ax, ay, *_), (bx, by, *_) = nodes[a], nodes[b]
        if ax == bx:
            return f"M{ax} {ay}V{by}"
        mid = (ay + by) / 2
        return f"M{ax} {ay}C{ax} {mid + 6} {bx} {mid - 6} {bx} {by}"

    svg.style(".flow{stroke-dasharray:2 10;animation:flow 1.1s linear infinite}"
              "@keyframes flow{to{stroke-dashoffset:-24}}")
    for a, b in edges:
        color = t[nodes[b][3]] if b != "e" else t[nodes[a][3]]
        d = edge_path(a, b)
        svg.add(f'<path d="{d}" stroke="{t["border2"]}" stroke-width="1.6"/>'
                f'<path class="flow motion" d="{d}" stroke="{color}" stroke-opacity=".75" stroke-width="1.8" '
                f'stroke-linecap="round"/>')

    period, gapt = 3.6, 1.2
    glow = svg.uid("f")
    svg.define(f'<filter id="{glow}" x="-50%" y="-50%" width="200%" height="200%">'
               f'<feGaussianBlur stdDeviation="4"/></filter>')
    for k, b in enumerate(branches):
        bx, by = nodes[b][0], nodes[b][1]
        (qx, qy), (ox, oy), (ex, ey) = nodes["q"][:2], nodes["o"][:2], nodes["e"][:2]
        m1, m2 = (oy + by) / 2, (by + ey) / 2
        d = (f"M{qx} {qy}V{oy}C{ox} {m1 + 6} {bx} {m1 - 6} {bx} {by}C{bx} {m2 + 6} {ex} {m2 - 6} {ex} {ey}")
        l1 = oy - qy
        l2 = bezier_len((ox, oy), (ox, m1 + 6), (bx, m1 - 6), (bx, by))
        l3 = bezier_len((bx, by), (bx, m2 + 6), (ex, m2 - 6), (ex, ey))
        L = l1 + l2 + l3
        f1, f2 = l1 / L, (l1 + l2) / L
        color = t[nodes[b][3]]
        core = "#ffffff" if t["name"] == "dark" else color
        begin = k * gapt
        svg.add(f'<g class="motion" opacity="0"><circle r="11" fill="{color}" opacity=".35" filter="url(#{glow})"/>'
                f'<circle r="4.2" fill="{core}"/><circle r="4.2" fill="none" stroke="{color}" stroke-width="1.5"/>'
                f'<animateMotion dur="{period}s" begin="{begin}s" repeatCount="indefinite" path="{d}" '
                f'keyPoints="0;{f1:.4f};{f2:.4f};1;1" keyTimes="0;.125;.375;.625;1" calcMode="linear"/>'
                f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.03;.6;.64;1" dur="{period}s" '
                f'begin="{begin}s" repeatCount="indefinite"/></g>')

    # node flashes, timed to the pulses (each pulse: q at 0s, o at .45s, branch at 1.35s, e at 2.25s)
    flashes = {"q": (0.0, gapt), "o": (0.45, gapt), "e": (2.25, gapt),
               "s": (1.35, period), "r": (1.35 + gapt, period), "m": (1.35 + 2 * gapt, period)}
    for key, (cx_, cy_, label, color_name) in nodes.items():
        color = t[color_name]
        lw = measure(label, "mono", 15)
        w = lw + 44
        x = cx_ - w / 2
        peak, per_ = flashes[key]
        svg.style(keyframes_pulse(f"fl{key}", peak, per_) + f".fl{key}{{opacity:0;animation:fl{key} {per_}s linear infinite}}")
        svg.add(f'<rect class="fl{key} motion" x="{fmt(x - 3)}" y="{cy_ - 21}" width="{fmt(w + 6)}" height="42" rx="13" '
                f'fill="{color}" fill-opacity=".22" stroke="{color}" stroke-width="2" filter="url(#{glow})"/>')
        svg.add(f'<rect x="{fmt(x)}" y="{cy_ - 18}" width="{fmt(w)}" height="36" rx="10" fill="{t["surface2"]}" '
                f'stroke="{t["border2"]}" stroke-width="1.2"/>')
        svg.add(f'<circle cx="{fmt(x + 16)}" cy="{cy_}" r="4" fill="{color}"/>')
        svg.add(svg.text(label, x + 28, cy_ + 5.2, 15, "mono", t["text"]))

    svg.add(svg.text("// route by intent → solve → verify", cx, 398, 13, "mono", t["faint"], anchor="middle"))
    return svg


def button(t: dict, label: str, icon_name: str) -> SVG:
    H, pad, ic = 46, 18, 20
    lw = measure(label, "sans-semibold", 16)
    W = round(pad + ic + 11 + lw + 14 + 11 + pad)
    svg = SVG(W, H, label)
    fill = linear(svg, [t["surface2"], t["surface"]], 0, 0, 0, 1)
    svg.add(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="{H / 2 - .75}" fill="{fill}" '
            f'stroke="{t["border2"]}" stroke-width="1.5"/>')
    color = {"globe": t["cyan"], "linkedin": "#0a66c2" if t["name"] == "light" else "#3b8eea",
             "mail": t["pink"]}[icon_name]
    svg.add(icon(icon_name, pad, (H - ic) / 2, ic, color, bg=t["surface"]))
    svg.add(svg.text(label, pad + ic + 11, H / 2 + 5.7, 16, "sans-semibold", t["text"]))
    svg.add(svg.text("↗", W - pad - 11, H / 2 + 5.4, 15, "sans-semibold", t["faint"]))
    return svg


def header(t: dict, key: str) -> SVG:
    num, title, caption = SECTIONS[key]
    W, H = 1200, 72
    svg = SVG(W, H, f"{num} · {title}")
    svg.style(".grow{animation:grow 1.4s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box;transform-origin:left center}"
              "@keyframes grow{from{transform:scaleX(0)}}")
    svg.add(svg.gradient_text(num, 3, 45, 17, "mono-bold", linear(svg, t["grad"][:2])))
    tx = 3 + measure(num, "mono-bold", 17) + 14
    svg.add(svg.text(title, tx, 47, 32, "display", t["text"], tracking=-0.01))
    x1 = tx + measure(title, "display", 32, -0.01) + 24
    cw = measure(caption, "mono", 14)
    svg.add(svg.text(caption, W - 3, 45, 14, "mono", t["faint"], anchor="end"))
    x2 = W - 3 - cw - 24
    line = linear(svg, [t["grad"][0], t["grad"][1], t["border"]], 0, 0, 1, 0)
    svg.add(f'<rect class="grow" x="{fmt(x1)}" y="38.5" width="{fmt(x2 - x1)}" height="1.6" rx=".8" fill="{line}"/>')
    return svg


def terminal(t: dict) -> SVG:
    W, H = 1200, 446
    size, lh = 18.5, 31
    svg = SVG(W, H, "whoami",
              "Terminal session. whoami: Abhimanyu Bhagwati, Applied AI Engineer, Washington DC area. "
              "now: AI/ML Software Engineer at 22nd Century Technologies since May 2025, shipping multi-agent "
              "LLM systems with enterprise customers end to end, from workflow discovery through architecture "
              "and evals to production rollout. Toolbox: LangGraph, MCP, RAG, Text-to-SQL, fine-tuning, evals, "
              "Rust with PyO3. pip install easyloops traceforge orbit-cli: all three built by me.")
    svg.add(panel(svg, t, 1, 1, W - 2, H - 2, r=22))
    # window chrome
    for i, c in enumerate(t["traffic"]):
        svg.add(f'<circle cx="{30 + i * 22}" cy="27" r="6.5" fill="{c}"/>')
    svg.add(svg.text("abhi@agents: ~ — zsh", W / 2, 32, 14, "mono", t["faint"], anchor="middle"))
    svg.add(f'<rect x="1" y="53" width="{W - 2}" height="1" fill="{t["border"]}"/>')

    svg.style(".tc{animation:tc .01s linear both}@keyframes tc{from{opacity:0}}"
              ".to{animation:to .35s ease-out both}@keyframes to{from{opacity:0;transform:translateX(-6px)}}"
              + BLINK_CSS)
    dirs = ["langgraph", "mcp", "rag", "text-to-sql", "fine-tuning", "evals", "rust-pyo3"]
    ls_line = []
    for d in dirs:
        ls_line += [(d, "blue"), ("/  ", "faint")]
    lines = [
        ("cmd", [("whoami", "text")]),
        ("out", [("Abhimanyu Bhagwati", "cyan"), ("  ·  ", "faint"), ("Applied AI Engineer", "text"),
                 ("  ·  ", "faint"), ("Washington, DC area", "muted")]),
        ("cmd", [("cat ", "text"), ("./now.md", "blue")]),
        ("out", [("AI/ML Software Engineer", "text"), (" @ ", "faint"), ("22nd Century Technologies", "violet"),
                 ("  · since May 2025", "muted")]),
        ("out", [("Shipping multi-agent LLM systems with enterprise customers, end to end:", "muted")]),
        ("out", [("workflow discovery", "text"), (" → ", "cyan"), ("architecture", "text"), (" → ", "cyan"),
                 ("evals", "text"), (" → ", "cyan"), ("production rollout", "text")]),
        ("cmd", [("ls ", "text"), ("~/toolbox", "blue")]),
        ("out", ls_line),
        ("cmd", [("pip install ", "text"), ("easyloops traceforge orbit-cli", "green")]),
        ("out", [("Successfully installed easyloops traceforge orbit-cli", "muted"),
                 ("   # all three built by me", "faint")]),
        ("prompt", []),
    ]
    xp, xt = 38, 66
    y = 54 + 44
    clock = 0.6
    for kind, segs in lines:
        if kind == "cmd":
            start = clock
            svg.add(f'<g class="to" style="animation-delay:{start:.2f}s">'
                    + svg.text("❯", xp, y, size, "mono-bold", t["green"]) + "</g>")
            text = "".join(s for s, _ in segs)
            counter = iter(range(10 ** 6))
            markup, _ = rich(svg, t, segs, xt, y, size,
                             glyph_attrs=lambda i, ch: f'class="tc" style="animation-delay:{start + 0.18 + next(counter) * 0.045:.3f}s"')
            svg.add(markup)
            clock = start + 0.18 + len(text) * 0.045 + 0.35
        elif kind == "out":
            markup, _ = rich(svg, t, segs, xt, y, size)
            svg.add(f'<g class="to" style="animation-delay:{clock:.2f}s">{markup}</g>')
            clock += 0.14
            if lines.index((kind, segs)) + 1 < len(lines) and lines[lines.index((kind, segs)) + 1][0] == "cmd":
                clock += 0.45
        else:
            svg.add(f'<g class="to" style="animation-delay:{clock:.2f}s">'
                    + svg.text("❯", xp, y, size, "mono-bold", t["green"])
                    + f'<rect class="blink" x="{xt}" y="{y - 17}" width="11" height="22" rx="1.5" fill="{t["cyan"]}"/></g>')
        y += lh
    assert y - lh < H - 24, y
    return svg


def impact(t: dict) -> SVG:
    W, gap, th = 1200, 16, 214
    tw = (W - 2 * gap) / 3
    H = th * 2 + gap
    svg = SVG(W, H, "Impact in numbers",
              "17x faster pipeline stages after a Rust (PyO3) rewrite. 93% answer accuracy on a client RAG agent. "
              "35% fewer hallucinated table names in a Text-to-SQL agent. 60% less ReAct token use. 40% less manual "
              "drafting effort. 1,863 source-linked findings from 429 papers in one deepr run.")
    svg.style(ROLL_CSS + FADE_UP_CSS)
    for idx, (kicker, number, label, desc, accent) in enumerate(IMPACT):
        col, row = idx % 3, idx // 3
        x, y = col * (tw + gap), row * (th + gap)
        a1, a2 = pal(t, accent)
        parts = []
        fill = linear(svg, [t["bg1"], t["bg0"]], 0, 0, 0.3, 1)
        parts.append(f'<rect x="{fmt(x + .75)}" y="{fmt(y + .75)}" width="{fmt(tw - 1.5)}" height="{th - 1.5}" rx="18" '
                     f'fill="{fill}" stroke="{t["border"]}" stroke-width="1.5"/>')
        rg = svg.uid("rg")
        svg.define(f'<radialGradient id="{rg}"><stop offset="0" stop-color="{a2}" stop-opacity="{.16 if t["name"] == "dark" else .12}"/>'
                   f'<stop offset="1" stop-color="{a2}" stop-opacity="0"/></radialGradient>')
        parts.append(f'<circle cx="{fmt(x + tw - 40)}" cy="{fmt(y + 40)}" r="110" fill="url(#{rg})"/>')
        parts.append(f'<rect x="{fmt(x + 24)}" y="{fmt(y + 1)}" width="64" height="3" rx="1.5" '
                     f'fill="{linear(svg, [a1, a2])}"/>')
        parts.append(svg.text(kicker, x + 25, y + 44, 12.5, "mono", t["faint"], tracking=0.14))
        parts.append(odometer(svg, number, x + 23, y + 112, 62, "display", linear(svg, [a1, a2], 0, 0, 1, 0.4),
                              delay=0.2 + idx * 0.12))
        parts.append(svg.text(label, x + 25, y + 147, 19, "sans-semibold", t["text"]))
        for j, ln in enumerate(wrap(desc, "sans", 15, tw - 52)[:2]):
            parts.append(svg.text(ln, x + 25, y + 176 + j * 21, 15, "sans", t["muted"]))
        svg.add(f'<g class="up" style="animation-delay:{idx * 0.08:.2f}s">{"".join(parts)}</g>')
    return svg


def project_card(t: dict, p: dict, featured: bool) -> SVG:
    W = 600
    H = 300 if featured else 222
    name = p["key"]
    svg = SVG(W, H, f"{name}: {p['tagline']}", f"{name}. {p['tagline']}. {p['desc']}")
    a1, a2 = pal(t, p["accent"])
    svg.add(panel(svg, t, 1, 1, W - 2, H - 2, r=20, glow=featured))
    # icon badge
    bs = 46 if featured else 40
    bx, by = 28, 28
    svg.add(f'<rect x="{bx}" y="{by}" width="{bs}" height="{bs}" rx="12" fill="{linear(svg, [a1, a2], 0, 0, 1, 1)}"/>')
    ic = bs * 0.56
    svg.add(icon(p["icon"], bx + (bs - ic) / 2, by + (bs - ic) / 2, ic, "#ffffff", bg=a1))
    nx = bx + bs + 16
    nsize = 27 if featured else 24
    svg.add(svg.text(name, nx, by + (30 if featured else 26), nsize, "display", t["text"], tracking=-0.005))
    svg.add(svg.text(p["tagline"], nx, by + (52 if featured else 46), 15 if featured else 14, "sans-medium", a1))
    # top-right: badge pill or arrow
    if featured and p.get("badge"):
        bw = measure(p["badge"], "mono", 12.5) + 24
        svg.add(f'<rect x="{fmt(W - 28 - bw)}" y="{by + 4}" width="{fmt(bw)}" height="26" rx="13" '
                f'fill="{a1}" fill-opacity=".12" stroke="{a1}" stroke-opacity=".45"/>')
        svg.add(svg.text(p["badge"], W - 28 - bw / 2, by + 21.5, 12.5, "mono", a1, anchor="middle"))
    else:
        svg.add(svg.text("↗", W - 30, by + 24, 19, "sans-semibold", t["faint"], anchor="end"))
    # description
    dsize = 16.5 if featured else 15.5
    y = by + bs + (36 if featured else 32)
    for ln in wrap(p["desc"], "sans", dsize, W - 56)[:3]:
        svg.add(svg.text(ln, 28, y, dsize, "sans", t["muted"]))
        y += dsize * 1.45
    # highlight strip
    if featured:
        hy = H - 118
        svg.add(f'<rect x="28" y="{hy}" width="{W - 56}" height="38" rx="10" fill="{t["surface2"]}" '
                f'stroke="{t["border"]}"/>')
        svg.add(f'<rect x="28" y="{hy + 9}" width="3" height="20" rx="1.5" fill="{a1}"/>')
        markup, _ = rich(svg, t, p["highlight"], 44, hy + 24.5, 14.5)
        svg.add(markup)
    # footer: language + tech chips
    fy = H - 34
    lc = LANG_COLORS.get(p["lang"], t["muted"])
    svg.add(f'<circle cx="34" cy="{fy - 5}" r="6" fill="{lc}"/>')
    svg.add(svg.text(p["lang"], 47, fy, 14.5, "sans-medium", t["muted"]))
    cx = 47 + measure(p["lang"], "sans-medium", 14.5) + 16
    for chip in p["tech"]:
        cw = measure(chip, "mono", 12.5) + 20
        svg.add(f'<rect x="{fmt(cx)}" y="{fy - 18}" width="{fmt(cw)}" height="25" rx="7" fill="{t["surface2"]}" '
                f'stroke="{t["border"]}"/>')
        svg.add(svg.text(chip, cx + 10, fy - 1.5, 12.5, "mono", t["muted"]))
        cx += cw + 8
    assert cx < W - 20, (name, cx)
    return svg


def ym(v) -> float:
    return v[0] + (v[1] - 1) / 12


def experience(t: dict) -> SVG:
    W = 1200
    top, row_h = 70, 78
    H = top + row_h * len(EXPERIENCE) + 18
    svg = SVG(W, H, "Experience timeline",
              "AI/ML Software Engineer, 22nd Century Technologies, May 2025 to now. AI Software Engineer Intern "
              "(co-op), 22nd Century Technologies, Aug 2024 to May 2025. Cloud Research Intern, Commonwealth Cyber "
              "Initiative, Apr to Aug 2024. M.Eng. Computer Science and Applications, Virginia Tech, Aug 2023 to "
              "May 2025. Software Development Engineer, Customer Engineering, Rakuten Symphony, Dec 2021 to Jun 2023.")
    svg.add(panel(svg, t, 1, 1, W - 2, H - 2, r=22))
    x_a, x_b = 520, 1160
    t0, t1 = 2021.0, 2027.25

    def X(v):
        return x_a + (v - t0) / (t1 - t0) * (x_b - x_a)

    # year grid
    for yr in range(2021, NOW[0] + 1):
        gx = X(yr)
        svg.add(f'<rect x="{fmt(gx)}" y="{top - 22}" width="1" height="{H - top}" fill="{t["border"]}"/>')
        svg.add(svg.text(str(yr), gx + 7, top - 30, 13, "mono", t["faint"]))
    nx = X(ym(NOW) + 0.5 / 12)
    svg.add(f'<rect x="{fmt(nx)}" y="{top - 22}" width="1.5" height="{H - top}" fill="{t["cyan"]}" fill-opacity=".55"/>')
    svg.add(svg.text("now", nx, top - 30, 13, "mono-bold", t["cyan"], anchor="middle"))

    svg.style(".bar{animation:bar 1.3s cubic-bezier(.2,.75,.2,1) both;transform-box:fill-box;transform-origin:left center}"
              "@keyframes bar{from{transform:scaleX(0)}}"
              ".ping{animation:ping 2.2s cubic-bezier(0,0,.2,1) infinite;transform-box:fill-box;transform-origin:center}"
              "@keyframes ping{0%{transform:scale(1);opacity:.8}75%,100%{transform:scale(2.6);opacity:0}}"
              + FADE_UP_CSS)
    hatch = svg.uid("p")
    svg.define(f'<pattern id="{hatch}" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
               f'<rect width="8" height="8" fill="{t["amber"]}" fill-opacity=".22"/>'
               f'<rect width="3" height="8" fill="{t["amber"]}" fill-opacity=".7"/></pattern>')
    for i, e in enumerate(EXPERIENCE):
        ry = top + i * row_h
        a1, a2 = pal(t, e["accent"])
        parts = []
        if i:
            parts.append(f'<rect x="28" y="{ry}" width="{W - 56}" height="1" fill="{t["border"]}" fill-opacity=".7"/>')
        parts.append(svg.text(e["role"], 36, ry + 33, 18.5, "sans-semibold", t["text"]))
        sub = e["org"] + (f"  ·  {e['where']}" if e["where"] else "")
        parts.append(svg.text(sub, 36, ry + 57, 14.5, "sans", t["muted"]))
        if e.get("edu"):
            ew = measure(e["org"], "sans", 14.5)
            tag_x = 36 + ew + 12
            parts.append(f'<rect x="{fmt(tag_x)}" y="{ry + 43}" width="76" height="20" rx="10" fill="{t["amber"]}" '
                         f'fill-opacity=".14" stroke="{t["amber"]}" stroke-opacity=".5"/>')
            parts.append(svg.text("EDUCATION", tag_x + 38, ry + 57, 10.5, "mono-bold", t["amber"], anchor="middle",
                                  tracking=0.08))
        x1 = X(ym(e["start"]))
        x2 = X(ym(e["end"] or NOW) + 0.5 / 12) if e["end"] is None else X(ym(e["end"]))
        by = ry + 26
        fill = f"url(#{hatch})" if e.get("edu") else linear(svg, [a1, a2])
        stroke = f' stroke="{t["amber"]}" stroke-opacity=".8"' if e.get("edu") else ""
        parts.append(f'<rect class="bar" style="animation-delay:{0.25 + i * 0.15:.2f}s" x="{fmt(x1)}" y="{by}" '
                     f'width="{fmt(max(x2 - x1, 8))}" height="14" rx="7" fill="{fill}"{stroke}/>')
        label_x = x1
        parts.append(svg.text(e["dates"], label_x, by + 39, 13, "mono", t["faint"]))
        if e["end"] is None:
            parts.append(f'<circle class="ping motion" cx="{fmt(x2)}" cy="{by + 7}" r="6" fill="{a2}"/>'
                         f'<circle cx="{fmt(x2)}" cy="{by + 7}" r="6" fill="{a2}" stroke="{t["bg0"]}" stroke-width="2"/>')
        svg.add(f'<g class="up" style="animation-delay:{i * 0.1:.2f}s">{"".join(parts)}</g>')
    return svg


def stack(t: dict) -> SVG:
    W = 1200
    chip_h, gap, line_gap = 38, 10, 10
    x_l, x_a, x_b = 34, 262, 1170
    # layout first to know the height
    rows = []
    y = 34
    for title, color, chips in STACK:
        x, lines = x_a, 1
        placed = []
        for label, ic in chips:
            w = 14 + 18 + 9 + measure(label, "sans-medium", 15) + 16
            if x + w > x_b:
                x, lines = x_a, lines + 1
            placed.append((label, ic, x, y + (lines - 1) * (chip_h + line_gap), w))
            x += w + gap
        rows.append((title, color, placed, y, lines))
        y += lines * (chip_h + line_gap) - line_gap + 34
    H = int(y) + 2
    svg = SVG(W, H, "Tech stack", " · ".join(f"{t_}: " + ", ".join(c for c, _ in chips) for t_, _, chips in STACK))
    svg.add(panel(svg, t, 1, 1, W - 2, H - 2, r=22, sheen=True))
    svg.style(FADE_UP_CSS)
    n = 0
    for r, (title, color, placed, ry, lines) in enumerate(rows):
        if r:
            svg.add(f'<rect x="28" y="{ry - 17}" width="{W - 56}" height="1" fill="{t["border"]}" fill-opacity=".8"/>')
        c = t[color]
        svg.add(f'<rect x="{x_l}" y="{ry + 10}" width="4" height="18" rx="2" fill="{c}"/>')
        svg.add(svg.text(title, x_l + 16, ry + 24, 13, "mono-bold", c, tracking=0.12))
        for label, ic, x, cy, w in placed:
            col = brand_color(ic, t) if ic not in ("cloud", "database", "check", "loop", "branch", "spark", "flask") else c
            parts = (f'<rect x="{fmt(x)}" y="{fmt(cy)}" width="{fmt(w)}" height="{chip_h}" rx="11" fill="{t["surface2"]}" '
                     f'stroke="{t["border"]}" stroke-width="1.2"/>'
                     + icon(ic, x + 14, cy + (chip_h - 18) / 2, 18, col, bg=t["surface2"])
                     + svg.text(label, x + 14 + 18 + 9, cy + chip_h / 2 + 5.3, 15, "sans-medium", t["text"]))
            svg.add(f'<g class="up" style="animation-delay:{0.05 + n * 0.025:.3f}s">{parts}</g>')
            n += 1
    return svg


def footer(t: dict) -> SVG:
    W, H = 1200, 200
    svg = SVG(W, H, "Let's build agents that ship",
              "Open to Applied AI, Forward-Deployed, AI Platform and LLM Systems roles. M.Eng. Computer Science and "
              "Applications, Virginia Tech. B.Tech. Computer Science and Engineering, Chandigarh University.")
    svg.add(svg.gradient_text("Let’s build agents that ship.", W / 2, 66, 36, "display",
                              shimmer_gradient(svg, t["grad"], 9), anchor="middle", tracking=-0.01))
    svg.add(svg.text("Open to Applied AI  ·  Forward-Deployed  ·  AI Platform  ·  LLM Systems roles",
                     W / 2, 104, 17, "sans-medium", t["muted"], anchor="middle"))
    svg.add(svg.text("M.Eng., Computer Science & Applications, Virginia Tech  ·  "
                     "B.Tech., Computer Science & Engineering, Chandigarh University",
                     W / 2, 133, 14, "sans", t["faint"], anchor="middle"))
    # drifting waves
    cid = svg.uid("c")
    svg.define(f'<clipPath id="{cid}"><rect x="0" y="140" width="{W}" height="{H - 140}"/></clipPath>')
    fade = svg.uid("m")
    lg = svg.uid("lg")
    svg.define(f'<linearGradient id="{lg}"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
               f'<stop offset=".2" stop-color="#fff"/><stop offset=".8" stop-color="#fff"/>'
               f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
               f'<mask id="{fade}"><rect width="{W}" height="{H}" fill="url(#{lg})"/></mask>')
    waves = []
    for j, (amp, per_, yb, dur, alpha, w_) in enumerate([(10, 300, 172, 14, .9, 2), (14, 400, 176, 20, .5, 1.5),
                                                         (7, 240, 180, 11, .35, 1.2)]):
        pts = []
        for xx in range(-per_ * 2, W + per_ * 2 + 1, 10):
            pts.append(f"{xx} {yb + amp * math.sin(2 * math.pi * xx / per_):.1f}")
        d = "M" + "L".join(pts)
        cls = f"wv{j}"
        svg.style(f".{cls}{{animation:{cls} {dur}s linear infinite}}@keyframes {cls}{{to{{transform:translateX(-{per_}px)}}}}")
        paint = linear(svg, t["grad"], 0, 0, 1, 0)
        waves.append(f'<path class="{cls}" d="{d}" stroke="{paint}" stroke-width="{w_}" stroke-opacity="{alpha}"/>')
    svg.add(f'<g clip-path="url(#{cid})" mask="url(#{fade})">{"".join(waves)}</g>')
    return svg


# ===========================================================================
# README
# ===========================================================================

def pic(name: str, alt: str, width: str = "100%", href: str | None = None) -> str:
    img = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
           f'<img src="assets/{name}-light.svg" width="{width}" alt="{alt}"></picture>')
    return f'<a href="{href}">{img}</a>' if href else img


def readme() -> str:
    hero_alt = "Abhimanyu Bhagwati — Applied AI Engineer. I ship LLM agents into enterprise production."
    buttons = "\n".join(
        f'  <a href="{url}"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-{key}-dark.svg">'
        f'<img src="assets/btn-{key}-light.svg" height="40" alt="{label}"></picture></a>'
        for key, label, _, url in LINKS)

    def head(key):
        num, title, _ = SECTIONS[key]
        return f'<p>{pic("h-" + key, f"{num} · {title}")}</p>'

    def cards(items, featured):
        rows = []
        for i in range(0, len(items), 2):
            pair = items[i:i + 2]
            cells = "\n".join(
                "  " + pic(f"card-{p['key'].lower()}", f"{p['key']}: {p['tagline']}", "49%", f"{GH}/{p['key']}")
                for p in pair)
            rows.append(f'<p align="center">\n{cells}\n</p>')
        return "\n".join(rows)

    also = "\n".join(f"- [**{k}**]({GH}/{k}) — {d}" for k, d in ALSO)

    return f"""<!-- Built by scripts/build.py; the activity card is refreshed daily by .github/workflows/activity.yml -->

<p align="center">
  {pic("hero", hero_alt)}
</p>

<p align="center">
{buttons}
</p>

<p align="center">
  {pic("terminal", "whoami: Abhimanyu Bhagwati, Applied AI Engineer. AI/ML Software Engineer at 22nd Century Technologies, shipping multi-agent LLM systems with enterprise customers from workflow discovery to production rollout.")}
</p>

{head("impact")}

<p align="center">
  {pic("impact", "17x faster pipeline stages (Rust/PyO3) · 93% answer accuracy on a client RAG agent · 35% fewer hallucinated table names in Text-to-SQL · 60% less ReAct token use · 40% less manual drafting effort · 1,863 source-linked findings from 429 papers")}
</p>

{head("open-source")}

{cards(FEATURED, True)}

{head("builds")}

{cards(MORE, False)}

<details>
<summary><b>Also on GitHub</b></summary>
<br>

{also}
- **Gemma 4 coding-agent prompt study** (public Kaggle notebook) — four A/B rounds on the same 20 SWE-bench-style tasks; the best prompt resolved 10 of 20, up from 8.

</details>

{head("experience")}

<p align="center">
  {pic("experience", "Experience: AI/ML Software Engineer at 22nd Century Technologies (May 2025 – now); AI Software Engineer Intern (co-op), 22nd Century Technologies (Aug 2024 – May 2025); Cloud Research Intern, Commonwealth Cyber Initiative (Apr – Aug 2024); M.Eng., Virginia Tech (Aug 2023 – May 2025); Software Development Engineer, Rakuten Symphony (Dec 2021 – Jun 2023)")}
</p>

<details>
<summary><b>What I did there</b></summary>
<br>

**AI/ML Software Engineer** · 22nd Century Technologies · McLean, VA · *May 2025 – present*
- Built and deployed a production multi-agent system with an enterprise client's CTO and solution architect, from workflow discovery through rollout: a LangGraph orchestrator routes each query by intent to a Text-to-SQL or RAG sub-agent, calling Claude and other foundation models through Amazon Bedrock over S3 documents indexed in OpenSearch.
- Cut the SQL agent's hallucinated table names 35% through context engineering (MCP-based dynamic schema context) and by fine-tuning a 12B model with NVIDIA NeMo on the client's schemas, within their PII-masking and data-leakage rules.
- Delivered a proposal-drafting agent end to end (Gemini 1.5 Pro, Milvus RAG, React/TypeScript/Next.js UI) that cut a client team's manual drafting effort 40%. When the team feared it would replace them, redesigned it as a human-in-the-loop assistant and phased features in; they now use it daily.
- Rewrote pipeline stages in Rust (PyO3) to meet a client throughput SLA: 17× faster than Python on the same workload.

**AI Software Engineer Intern (co-op)** · 22nd Century Technologies · McLean, VA · *Aug 2024 – May 2025*
- Built the evaluation framework for a client RAG agent (RAGAS Faithfulness and Context Precision on the client's ground-truth set) and shipped the agent at 93% answer accuracy: hybrid BM25 + dense retrieval on Milvus, IBM Granite reranker.
- Designed a compact JSON action/observation schema that cut ReAct token use 60% to fit a client cost ceiling, and set up pytest and GitHub Actions CI for the agent services.

**Cloud Research Intern** · Commonwealth Cyber Initiative · Arlington, VA · *Apr 2024 – Aug 2024*
- Built Python telemetry and REST middleware for 72+ edge devices on a 5G testbed: sub-100 ms latency, 99.7% data quality.

**Software Development Engineer (Customer Engineering)** · Rakuten Symphony · Bengaluru, India · *Dec 2021 – Jun 2023*
- Delivered 2 telecom-operator integrations as part of the customer engineering team: joined operator calls with the team lead and a senior engineer, helped turn requirements into technical scope, then built and integrated the solution.
- Cut deployment errors 60% across customer environments with reusable Azure DevOps and Jenkins CI/CD rollout patterns, and contributed Kubernetes performance tuning at customer sites that raised pipeline throughput 40%.
- Set up Prometheus and Grafana observability (SLIs, SLOs, alerting) over 2M+ daily events. Rolled back a failed release with the team, traced the cause in logs, fixed it with the customer's experts, and added monitoring for that failure class.

**Education** — M.Eng., Computer Science and Applications, Virginia Tech (2023 – 2025) · B.Tech., Computer Science and Engineering, Chandigarh University (2016 – 2020)

</details>

{head("stack")}

<p align="center">
  {pic("stack", "Stack: LangGraph, LangChain, MCP, Claude, Gemini, Amazon Bedrock, NVIDIA NeMo, Ollama, Hugging Face; RAG, Text-to-SQL, Milvus, OpenSearch, ChromaDB, LanceDB, RAGAS, pytest; Python, TypeScript, Rust (PyO3), SQL, PostgreSQL, Snowflake, FastAPI, React, Next.js; AWS, Azure, Docker, Kubernetes, GitHub Actions, Jenkins, Prometheus, Grafana")}
</p>

{head("activity")}

<p align="center">
  {pic("activity", "GitHub contributions over the last year, with streaks and top languages")}
</p>

<p align="center">
  {pic("footer", "Let's build agents that ship. Open to Applied AI, Forward-Deployed, AI Platform and LLM Systems roles.")}
</p>
"""


# ===========================================================================

def main():
    ASSETS.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        out = lambda stem: ASSETS / f"{stem}-{name}.svg"  # noqa: E731
        hero(t).save(out("hero"))
        terminal(t).save(out("terminal"))
        impact(t).save(out("impact"))
        experience(t).save(out("experience"))
        stack(t).save(out("stack"))
        footer(t).save(out("footer"))
        for key in SECTIONS:
            header(t, key).save(out(f"h-{key}"))
        for key, label, ic, _ in LINKS:
            button(t, label, ic).save(out(f"btn-{key}"))
        for p in FEATURED:
            project_card(t, p, True).save(out(f"card-{p['key'].lower()}"))
        for p in MORE:
            project_card(t, p, False).save(out(f"card-{p['key'].lower()}"))
    (ROOT / "README.md").write_text(readme(), encoding="utf-8")
    total = sum(f.stat().st_size for f in ASSETS.glob("*.svg"))
    print(f"wrote {len(list(ASSETS.glob('*.svg')))} svgs ({total / 1024:.0f} KB) and README.md")


if __name__ == "__main__":
    main()
