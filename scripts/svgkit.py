"""A small SVG toolkit for the profile graphics. Standard library only.

Text is drawn as glyph outlines (see extract_glyphs.py), so every graphic
renders the same everywhere, with no web fonts. Each glyph is defined once per
file and placed with <use>, which keeps the files small.

The look borrows from the Washington Metro: Helvetica lettering (here TeX Gyre
Heros, a free Helvetica), the six line colours, and transit-map drawing.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
FONT_DIR = ROOT / "fonts"

# Where a font has no glyph for a character, try these in order.
FALLBACKS = {
    "heros": ["heros-bold", "mono"],
    "heros-bold": ["heros", "mono"],
    "mono": ["heros"],
}


def fmt(v: float) -> str:
    """Short number formatting for attributes."""
    if abs(v - round(v)) < 1e-6:
        return str(int(round(v)))
    return f"{v:.2f}".rstrip("0").rstrip(".")


class Font:
    _cache: dict[str, "Font"] = {}

    def __init__(self, style: str):
        data = json.loads((FONT_DIR / f"{style}.json").read_text(encoding="utf-8"))
        self.style = style
        self.glyphs: dict[str, list] = data["glyphs"]
        self.kern: dict[str, int] = data["kern"]
        self.cap = data["capHeight"]
        self.xh = data["xHeight"]

    @classmethod
    def get(cls, style: str) -> "Font":
        if style not in cls._cache:
            cls._cache[style] = Font(style)
        return cls._cache[style]

    def resolve(self, ch: str) -> tuple["Font", int]:
        if ch in self.glyphs:
            return self, self.glyphs[ch][0]
        for fb in FALLBACKS.get(self.style, []):
            f = Font.get(fb)
            if ch in f.glyphs:
                return f, f.glyphs[ch][0]
        return self, self.glyphs.get("n", [500])[0]


def layout(text: str, style: str, tracking: float = 0.0):
    """Place glyphs along a line. Returns ([(font_style, ch, x)], width), in
    font units (1000 per em). tracking is extra space per glyph, in em."""
    font = Font.get(style)
    x = 0.0
    items = []
    prev = None
    track = tracking * 1000
    for ch in text:
        f, adv = font.resolve(ch)
        if prev is not None and prev[0] is f:
            x += f.kern.get(prev[1] + ch, 0)
        items.append((f.style, ch, x))
        x += adv + track
        prev = (f, ch)
    width = x - (track if items else 0)
    return items, width


def measure(text: str, style: str, size: float, tracking: float = 0.0) -> float:
    return layout(text, style, tracking)[1] * size / 1000


def wrap(text: str, style: str, size: float, max_width: float, tracking: float = 0.0) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if not cur or measure(trial, style, size, tracking) <= max_width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def mix(c1: str, c2: str, t: float) -> str:
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def luminance(c: str) -> float:
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(c1: str, c2: str) -> float:
    l1, l2 = sorted((luminance(c1), luminance(c2)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


# -- colour ------------------------------------------------------------------

# The six lines. Colours start from WMATA's and are tuned per theme so they
# separate for colour-blind readers (checked with the dataviz validator). Every
# line also carries its two-letter code and a name, so colour is never alone.
LINES = {
    "RD": {"name": "Orchestration", "light": "#BF0D3E", "dark": "#E0335E", "led": "#ff4040"},
    "OR": {"name": "Text-to-SQL", "light": "#D47500", "dark": "#E0800C", "led": "#ff9a1f"},
    "BL": {"name": "Retrieval", "light": "#0089C7", "dark": "#2AA9E6", "led": "#46b9ff"},
    "GR": {"name": "Tool use", "light": "#00953B", "dark": "#27B95A", "led": "#3fe07a"},
    "YL": {"name": "Evals", "light": "#E5B400", "dark": "#EDBE1C", "led": "#ffd84a"},
    "SV": {"name": "Platform", "light": "#7D8B8C", "dark": "#98A4A4", "led": "#d9e1e1"},
}

# GitHub's own Primer inks, so the graphics sit naturally on the page.
THEMES = {
    "light": {
        "name": "light", "bg": "#ffffff", "ink": "#1f2328", "muted": "#59636e",
        "rule": "#d1d9e0", "station": "#ffffff", "casing": "#9c7a00",
        "sign": "#2b2621", "sign_edge": "#2b2621",
    },
    "dark": {
        "name": "dark", "bg": "#0d1117", "ink": "#e6edf3", "muted": "#9198a1",
        "rule": "#3d444d", "station": "#0d1117", "casing": None,
        "sign": "#2b2621", "sign_edge": "#5a5046",
    },
}


def line_color(code: str, t: dict) -> str:
    return LINES[code][t["name"]]


def bullet_ink(code: str, t: dict) -> str:
    """Text colour for a line's code inside its round bullet."""
    return "#1f2328" if code == "YL" else "#ffffff"


BASE_CSS = "@media (prefers-reduced-motion: reduce){*{animation:none!important}.motion{display:none}}"


class SVG:
    def __init__(self, width: int, height: int, title: str, desc: str = ""):
        self.w, self.h = width, height
        self.title, self.desc = title, desc
        self.css: list[str] = [BASE_CSS]
        self.defs: list[str] = []
        self.body: list[str] = []
        self._glyph_ids: dict[tuple[str, str], str] = {}
        self._uid = 0

    def uid(self, prefix: str = "u") -> str:
        self._uid += 1
        return f"{prefix}{self._uid}"

    def add(self, *parts: str) -> None:
        self.body.extend(parts)

    def style(self, css: str) -> None:
        self.css.append(css)

    def define(self, markup: str) -> None:
        self.defs.append(markup)

    def _gid(self, style: str, ch: str) -> str:
        key = (style, ch)
        if key not in self._glyph_ids:
            self._glyph_ids[key] = f"g{len(self._glyph_ids):x}"
        return self._glyph_ids[key]

    def text(self, s: str, x: float, y: float, size: float, style: str = "heros",
             fill: str | None = None, anchor: str = "start", tracking: float = 0.0,
             attrs: str = "") -> str:
        """Text as glyph outlines. y is the baseline."""
        items, width_u = layout(s, style, tracking)
        k = size / 1000
        w = width_u * k
        x0 = x - w / 2 if anchor == "middle" else x - w if anchor == "end" else x
        head = f'<g transform="translate({fmt(x0)} {fmt(y)}) scale({k:.5g})"'
        if fill:
            head += f' fill="{fill}"'
        if attrs:
            head += " " + attrs
        parts = [head + ">"]
        for gstyle, ch, xu in items:
            if ch == " " or not Font.get(gstyle).glyphs.get(ch, [0, ""])[1]:
                continue
            parts.append(f'<use href="#{self._gid(gstyle, ch)}" x="{round(xu)}"/>')
        parts.append("</g>")
        return "".join(parts)

    def paragraph(self, s: str, x: float, y: float, size: float, width: float,
                  style: str = "heros", fill: str | None = None, leading: float = 1.4,
                  anchor: str = "start") -> tuple[str, float]:
        """Wrapped text. Returns (markup, baseline of the last line)."""
        out = []
        lines = wrap(s, style, size, width)
        for i, line in enumerate(lines):
            out.append(self.text(line, x, y + i * size * leading, size, style, fill, anchor))
        return "".join(out), y + (len(lines) - 1) * size * leading

    def render(self) -> str:
        glyphs = "".join(
            f'<path id="{gid}" d="{Font.get(style).glyphs[ch][1]}"/>'
            for (style, ch), gid in self._glyph_ids.items()
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img" aria-labelledby="title desc" fill="none">'
            f'<title id="title">{escape(self.title)}</title><desc id="desc">{escape(self.desc or self.title)}</desc>'
            f'<style>{"".join(self.css)}</style>'
            f'<defs>{glyphs}{"".join(self.defs)}</defs>'
            f'{"".join(self.body)}</svg>\n'
        )

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.render(), encoding="utf-8")


# -- transit drawing -----------------------------------------------------------

def rounded_path(points: list[tuple[float, float]], radius: float = 26) -> tuple[str, float]:
    """A polyline with rounded bends, as transit maps draw them.
    Returns (path data, approximate length)."""
    if len(points) < 3:
        (x0, y0), (x1, y1) = points
        return f"M{fmt(x0)} {fmt(y0)}L{fmt(x1)} {fmt(y1)}", math.dist(points[0], points[1])
    d = [f"M{fmt(points[0][0])} {fmt(points[0][1])}"]
    length = 0.0
    cur = points[0]
    for i in range(1, len(points) - 1):
        p0, p1, p2 = points[i - 1], points[i], points[i + 1]
        a = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        b = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        turn = abs((b - a + math.pi) % (2 * math.pi) - math.pi)
        cut = min(radius * math.tan(turn / 2), math.dist(p0, p1) / 2, math.dist(p1, p2) / 2)
        s = (p1[0] - cut * math.cos(a), p1[1] - cut * math.sin(a))
        e = (p1[0] + cut * math.cos(b), p1[1] + cut * math.sin(b))
        d.append(f"L{fmt(s[0])} {fmt(s[1])}Q{fmt(p1[0])} {fmt(p1[1])} {fmt(e[0])} {fmt(e[1])}")
        length += math.dist(cur, s) + _quad_len(s, p1, e)
        cur = e
    d.append(f"L{fmt(points[-1][0])} {fmt(points[-1][1])}")
    length += math.dist(cur, points[-1])
    return "".join(d), length


def _quad_len(p0, p1, p2, n=24) -> float:
    total, prev = 0.0, p0
    for i in range(1, n + 1):
        s = i / n
        x = (1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * p1[0] + s ** 2 * p2[0]
        y = (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * p1[1] + s ** 2 * p2[1]
        total += math.dist(prev, (x, y))
        prev = (x, y)
    return total


def polyline_length(points) -> float:
    return sum(math.dist(points[i], points[i + 1]) for i in range(len(points) - 1))


def distance_along(points, target) -> float:
    """Distance from the start of a polyline to the point nearest target."""
    best, best_d, run = None, 0.0, 0.0
    for i in range(len(points) - 1):
        a, b = points[i], points[i + 1]
        seg = math.dist(a, b)
        if seg == 0:
            continue
        t = max(0.0, min(1.0, ((target[0] - a[0]) * (b[0] - a[0]) + (target[1] - a[1]) * (b[1] - a[1])) / seg ** 2))
        p = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
        gap = math.dist(p, target)
        if best is None or gap < best:
            best, best_d = gap, run + t * seg
        run += seg
    return best_d


def bullet(svg: SVG, t: dict, code: str, cx: float, cy: float, r: float = 16) -> str:
    """The round line bullet with its two-letter code."""
    size = r * 0.82
    return (f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" fill="{line_color(code, t)}"/>'
            + svg.text(code, cx, cy + size * 0.36, size, "heros-bold", bullet_ink(code, t), "middle"))


def arrow(x: float, y: float, size: float, color: str, angle: float = -45) -> str:
    """A wayfinding arrow in the Metro sign style, pointing right before rotation."""
    k = size / 24
    return (f'<g transform="translate({fmt(x)} {fmt(y)}) rotate({fmt(angle)}) scale({k:.4g})">'
            f'<path d="M-10 0H8M1-8l8 8-8 8" stroke="{color}" stroke-width="3.6" '
            f'stroke-linecap="square" stroke-linejoin="miter"/></g>')
