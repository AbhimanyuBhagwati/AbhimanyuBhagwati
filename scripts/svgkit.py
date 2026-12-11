"""A small SVG toolkit for the profile cards. Standard library only.

Text is drawn as glyph outlines (see extract_glyphs.py), so every card renders
the same everywhere, with no web fonts. Each glyph is defined once per file
and placed with <use>, which keeps the files small and lets single glyphs be
animated (typing effects).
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
    "display": ["sans-semibold", "mono-bold"],
    "display-medium": ["sans-medium", "mono"],
    "sans": ["mono"],
    "sans-medium": ["mono"],
    "sans-semibold": ["mono-bold"],
    "mono": ["sans"],
    "mono-bold": ["sans-semibold"],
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
        self.asc = data["ascender"]
        self.desc = data["descender"]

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
        # Unknown character: leave a gap the width of an "n".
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


def readable(color: str, bg: str, fallback: str, minimum: float = 2.2) -> str:
    """Nudge a brand colour toward the fallback until it reads on bg."""
    if contrast(color, bg) >= minimum:
        return color
    for step in range(1, 11):
        c = mix(color, fallback, step / 10)
        if contrast(c, bg) >= minimum:
            return c
    return fallback


THEMES = {
    "dark": {
        "name": "dark",
        "bg0": "#0b1120", "bg1": "#0e1628",
        "surface": "#111a2c", "surface2": "#15213a",
        "border": "#1f2c45", "border2": "#2b3d5f",
        "text": "#e6edf3", "muted": "#97a5bd", "faint": "#5b6b88",
        "grad": ["#22d3ee", "#818cf8", "#c084fc"],
        "cyan": "#22d3ee", "teal": "#2dd4bf", "blue": "#60a5fa", "indigo": "#818cf8",
        "violet": "#a78bfa", "pink": "#f472b6", "amber": "#fbbf24", "green": "#34d399",
        "red": "#fb7185", "orange": "#fb923c",
        "dot": "#1c2944", "glow_a": "#0e7490", "glow_b": "#6d28d9",
        "shadow": "#000000", "sheen": "#ffffff",
        "traffic": ["#ff5f57", "#febc2e", "#28c840"],
        "heat": ["#141d30", "#123a55", "#14608a", "#2b8fd0", "#7fd8ff"],
    },
    "light": {
        "name": "light",
        "bg0": "#ffffff", "bg1": "#f3f6fc",
        "surface": "#ffffff", "surface2": "#f5f7fb",
        "border": "#dce3ee", "border2": "#c8d3e3",
        "text": "#0f172a", "muted": "#4a5873", "faint": "#94a3b8",
        "grad": ["#0891b2", "#4f46e5", "#9333ea"],
        "cyan": "#0891b2", "teal": "#0d9488", "blue": "#2563eb", "indigo": "#4f46e5",
        "violet": "#7c3aed", "pink": "#db2777", "amber": "#b45309", "green": "#059669",
        "red": "#e11d48", "orange": "#ea580c",
        "dot": "#d7dfeb", "glow_a": "#a5f3fc", "glow_b": "#ddd6fe",
        "shadow": "#334155", "sheen": "#ffffff",
        "traffic": ["#ff5f57", "#febc2e", "#28c840"],
        "heat": ["#edf1f7", "#c7e3f6", "#8cc6ee", "#4f8fe0", "#4f46e5"],
    },
}

BASE_CSS = (
    "@media (prefers-reduced-motion: reduce){*{animation:none!important}.motion{display:none}}"
)


class SVG:
    def __init__(self, width: int, height: int, title: str, desc: str = ""):
        self.w, self.h = width, height
        self.title, self.desc = title, desc
        self.css: list[str] = [BASE_CSS]
        self.defs: list[str] = []
        self.body: list[str] = []
        self._glyph_ids: dict[tuple[str, str], str] = {}
        self._uid = 0

    # -- bookkeeping -------------------------------------------------------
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

    # -- text --------------------------------------------------------------
    def text(self, s: str, x: float, y: float, size: float, style: str = "sans",
             fill: str | None = None, anchor: str = "start", tracking: float = 0.0,
             attrs: str = "", glyph_attrs=None) -> str:
        """Text as glyph outlines. y is the baseline. glyph_attrs(i, ch) can
        return extra attributes for the i-th glyph (class, style)."""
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
        for i, (gstyle, ch, xu) in enumerate(items):
            if ch == " " or not Font.get(gstyle).glyphs.get(ch, [0, ""])[1]:
                continue
            extra = glyph_attrs(i, ch) if glyph_attrs else ""
            parts.append(f'<use href="#{self._gid(gstyle, ch)}" x="{round(xu)}"{" " + extra if extra else ""}/>')
        parts.append("</g>")
        return "".join(parts)

    def gradient_text(self, s: str, x: float, y: float, size: float, style: str,
                      paint: str, anchor: str = "start", tracking: float = 0.0,
                      attrs: str = "") -> str:
        """Text filled with any paint (gradient, pattern) through a mask."""
        w = measure(s, style, size, tracking)
        x0 = x - w / 2 if anchor == "middle" else x - w if anchor == "end" else x
        mid = self.uid("m")
        top, bottom = y - size * 1.05, y + size * 0.35
        run = self.text(s, x0, y, size, style, fill="#fff", tracking=tracking)
        self.define(
            f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="{fmt(x0 - 4)}" y="{fmt(top)}" '
            f'width="{fmt(w + 8)}" height="{fmt(bottom - top)}">{run}</mask>'
        )
        return (f'<rect x="{fmt(x0 - 4)}" y="{fmt(top)}" width="{fmt(w + 8)}" height="{fmt(bottom - top)}" '
                f'fill="{paint}" mask="url(#{mid})"{" " + attrs if attrs else ""}/>')

    # -- output ------------------------------------------------------------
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


# -- shared pieces ---------------------------------------------------------

def linear(svg: SVG, colors: list[str], x1=0, y1=0, x2=1, y2=0, units="objectBoundingBox",
           animate: str = "") -> str:
    gid = svg.uid("lg")
    n = len(colors)
    stops = "".join(f'<stop offset="{i / (n - 1):.3f}" stop-color="{c}"/>' for i, c in enumerate(colors))
    svg.define(f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
               f'gradientUnits="{units}">{stops}{animate}</linearGradient>')
    return f"url(#{gid})"


def shimmer_gradient(svg: SVG, colors: list[str], dur: float = 6.0) -> str:
    """A gradient that drifts sideways forever, for headline text."""
    cycle = colors + colors[-2::-1]
    anim = (f'<animateTransform attributeName="gradientTransform" type="translate" '
            f'values="-1 0;0 0" dur="{dur}s" repeatCount="indefinite"/>')
    gid = svg.uid("lg")
    n = len(cycle)
    stops = "".join(f'<stop offset="{i / (n - 1) / 2:.3f}" stop-color="{c}"/>' for i, c in enumerate(cycle))
    stops += "".join(f'<stop offset="{0.5 + i / (n - 1) / 2:.3f}" stop-color="{c}"/>' for i, c in enumerate(cycle))
    svg.define(f'<linearGradient id="{gid}" x1="0" y1="0" x2="2" y2="0" '
               f'gradientUnits="objectBoundingBox" spreadMethod="repeat">{stops}{anim}</linearGradient>')
    return f"url(#{gid})"


def panel(svg: SVG, t: dict, x, y, w, h, r=22, glow=True, sheen=False, border=None) -> str:
    """A card: soft gradient fill, hairline border, optional moving sheen."""
    fill = linear(svg, [t["bg1"], t["bg0"]], 0, 0, 0.35, 1)
    edge = border or linear(svg, [t["border2"], t["border"], t["border2"]], 0, 0, 1, 1)
    out = [f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" rx="{r}" fill="{fill}"/>']
    if glow:
        cid = svg.uid("c")
        svg.define(f'<clipPath id="{cid}"><rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" rx="{r}"/></clipPath>')
        rg = svg.uid("rg")
        svg.define(f'<radialGradient id="{rg}" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{t["glow_a"]}" stop-opacity="{0.35 if t["name"] == "dark" else 0.55}"/>'
                   f'<stop offset="1" stop-color="{t["glow_a"]}" stop-opacity="0"/></radialGradient>')
        rg2 = svg.uid("rg")
        svg.define(f'<radialGradient id="{rg2}" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{t["glow_b"]}" stop-opacity="{0.30 if t["name"] == "dark" else 0.5}"/>'
                   f'<stop offset="1" stop-color="{t["glow_b"]}" stop-opacity="0"/></radialGradient>')
        out.append(f'<g clip-path="url(#{cid})">'
                   f'<ellipse cx="{fmt(x + w * 0.08)}" cy="{fmt(y)}" rx="{fmt(w * 0.32)}" ry="{fmt(h * 0.9)}" fill="url(#{rg})"/>'
                   f'<ellipse cx="{fmt(x + w * 0.95)}" cy="{fmt(y + h)}" rx="{fmt(w * 0.3)}" ry="{fmt(h * 0.9)}" fill="url(#{rg2})"/>')
        if sheen:
            out.append(sheen_band(svg, t, x, y, w, h))
        out.append("</g>")
    out.append(f'<rect x="{fmt(x + 0.5)}" y="{fmt(y + 0.5)}" width="{fmt(w - 1)}" height="{fmt(h - 1)}" rx="{r}" stroke="{edge}"/>')
    return "".join(out)


def sheen_band(svg: SVG, t: dict, x, y, w, h, dur=9) -> str:
    """A soft diagonal light band that sweeps across a card now and then."""
    gid = svg.uid("sh")
    alpha = 0.07 if t["name"] == "dark" else 0.55
    svg.define(f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">'
               f'<stop offset="0" stop-color="{t["sheen"]}" stop-opacity="0"/>'
               f'<stop offset="0.5" stop-color="{t["sheen"]}" stop-opacity="{alpha}"/>'
               f'<stop offset="1" stop-color="{t["sheen"]}" stop-opacity="0"/></linearGradient>')
    cls = svg.uid("sweep")
    bw = max(120, w * 0.22)              # band width
    s = (h + 40) * 0.36                  # slant (about 20 degrees)
    travel = w + bw + s
    svg.style(f".{cls}{{animation:{cls} {dur}s ease-in-out infinite}}"
              f"@keyframes {cls}{{0%,55%{{transform:translateX(0)}}100%{{transform:translateX({fmt(travel)}px)}}}}")
    top, bot = y - 20, y + h + 20
    pts = f"{fmt(x - bw)},{fmt(top)} {fmt(x)},{fmt(top)} {fmt(x - s)},{fmt(bot)} {fmt(x - bw - s)},{fmt(bot)}"
    return f'<polygon class="{cls} motion" points="{pts}" fill="url(#{gid})"/>'


def dot_grid(svg: SVG, t: dict, x, y, w, h, gap=22, r=1.3, fade=True) -> str:
    pid = svg.uid("p")
    svg.define(f'<pattern id="{pid}" width="{gap}" height="{gap}" patternUnits="userSpaceOnUse" x="{fmt(x)}" y="{fmt(y)}">'
               f'<circle cx="{gap / 2}" cy="{gap / 2}" r="{r}" fill="{t["dot"]}"/></pattern>')
    if not fade:
        return f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" fill="url(#{pid})"/>'
    mid, rg = svg.uid("m"), svg.uid("rg")
    svg.define(f'<radialGradient id="{rg}" cx="0.62" cy="0.45" r="0.65"><stop offset="0" stop-color="#fff"/>'
               f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
               f'<mask id="{mid}"><rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" fill="url(#{rg})"/></mask>')
    return f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" fill="url(#{pid})" mask="url(#{mid})"/>'


ICONS = json.loads((ROOT / "icons.json").read_text(encoding="utf-8"))

# Hand-drawn 24x24 icons for things Simple Icons does not carry.
CUSTOM_ICONS = {
    "globe": ('<circle cx="12" cy="12" r="9.2" stroke="{c}" stroke-width="1.8"/>'
              '<ellipse cx="12" cy="12" rx="4" ry="9.2" stroke="{c}" stroke-width="1.8"/>'
              '<path d="M3.2 9h17.6M3.2 15h17.6" stroke="{c}" stroke-width="1.8"/>'),
    "mail": ('<rect x="2.5" y="5" width="19" height="14" rx="2.5" stroke="{c}" stroke-width="1.8"/>'
             '<path d="m3.5 6.5 8.5 6.5 8.5-6.5" stroke="{c}" stroke-width="1.8" stroke-linejoin="round"/>'),
    "linkedin": ('<rect x="1.5" y="1.5" width="21" height="21" rx="4.5" fill="{c}"/>'
                 '<rect x="5.6" y="9.6" width="2.9" height="8.6" fill="{bg}"/><circle cx="7.05" cy="6.7" r="1.7" fill="{bg}"/>'
                 '<path d="M10.6 9.6h2.8v1.2c.45-.8 1.5-1.45 2.95-1.45 2.55 0 3.35 1.6 3.35 4.1v4.75h-2.9v-4.2c0-1.15-.3-2-1.45-2-1.25 0-1.85.85-1.85 2.1v4.1h-2.9z" fill="{bg}"/>'),
    "cloud": ('<path d="M7 18.5h10.2a4.3 4.3 0 0 0 .5-8.57A6 6 0 0 0 6.2 9.6 4.5 4.5 0 0 0 7 18.5Z" '
              'stroke="{c}" stroke-width="1.8" stroke-linejoin="round"/>'),
    "spark": ('<path d="M12 2.5c.6 4.6 2.9 6.9 7.5 7.5-4.6.6-6.9 2.9-7.5 7.5-.6-4.6-2.9-6.9-7.5-7.5 4.6-.6 6.9-2.9 7.5-7.5Z" fill="{c}"/>'
              '<circle cx="19" cy="19" r="1.6" fill="{c}"/>'),
    "database": ('<ellipse cx="12" cy="6" rx="7.5" ry="3" stroke="{c}" stroke-width="1.8"/>'
                 '<path d="M4.5 6v12c0 1.66 3.36 3 7.5 3s7.5-1.34 7.5-3V6M4.5 12c0 1.66 3.36 3 7.5 3s7.5-1.34 7.5-3" stroke="{c}" stroke-width="1.8"/>'),
    "check": ('<circle cx="12" cy="12" r="9.2" stroke="{c}" stroke-width="1.8"/>'
              '<path d="m7.8 12.3 2.8 2.8 5.6-5.8" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'),
    "flask": ('<path d="M9.5 3h5M10.5 3v5.5L5 18.2A1.9 1.9 0 0 0 6.7 21h10.6a1.9 1.9 0 0 0 1.7-2.8L13.5 8.5V3" stroke="{c}" stroke-width="1.8" stroke-linejoin="round"/>'
              '<path d="M7.5 15h9" stroke="{c}" stroke-width="1.8"/>'),
    "loop": ('<path d="M17.5 8.5A6.5 6.5 0 0 0 6 10M6.5 15.5A6.5 6.5 0 0 0 18 14" stroke="{c}" stroke-width="1.8" stroke-linecap="round"/>'
             '<path d="M18 4.5v4.2h-4.2M6 19.5v-4.2h4.2" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'),
    "branch": ('<circle cx="6" cy="5.5" r="2.3" stroke="{c}" stroke-width="1.8"/><circle cx="6" cy="18.5" r="2.3" stroke="{c}" stroke-width="1.8"/>'
               '<circle cx="18" cy="8" r="2.3" stroke="{c}" stroke-width="1.8"/>'
               '<path d="M6 7.8v8.4M18 10.3c0 4-5 3.2-11 6.6" stroke="{c}" stroke-width="1.8"/>'),
    "search": ('<circle cx="10.5" cy="10.5" r="6.3" stroke="{c}" stroke-width="2"/>'
               '<path d="m15.3 15.3 5.2 5.2" stroke="{c}" stroke-width="2.2" stroke-linecap="round"/>'
               '<path d="M7.6 10.5a2.9 2.9 0 0 1 2.9-2.9" stroke="{c}" stroke-width="1.6" stroke-linecap="round"/>'),
    "pulse": ('<path d="M2.5 12.5h4.2l2.4-6.2 4.2 12.4 2.6-6.2h5.6" stroke="{c}" stroke-width="2" '
              'stroke-linecap="round" stroke-linejoin="round"/>'),
    "orbit": ('<circle cx="12" cy="12" r="3.3" fill="{c}"/>'
              '<ellipse cx="12" cy="12" rx="10" ry="4.4" transform="rotate(-28 12 12)" stroke="{c}" stroke-width="1.8"/>'
              '<circle cx="20.1" cy="7.9" r="1.6" fill="{c}"/>'),
    "cards": ('<rect x="3.5" y="6.5" width="11" height="14" rx="2" stroke="{c}" stroke-width="1.8" transform="rotate(-8 9 13.5)"/>'
              '<rect x="9.5" y="3.5" width="11" height="14" rx="2" stroke="{c}" stroke-width="1.8" transform="rotate(7 15 10.5)"/>'),
    "vr": ('<path d="M6 7h12a3.5 3.5 0 0 1 3.5 3.5V14a3.5 3.5 0 0 1-3.5 3.5h-3.1l-1.7-2.3a1.5 1.5 0 0 0-2.4 0l-1.7 2.3H6A3.5 3.5 0 0 1 2.5 14v-3.5A3.5 3.5 0 0 1 6 7Z" '
           'stroke="{c}" stroke-width="1.8" stroke-linejoin="round"/>'
           '<circle cx="7.5" cy="12" r="1.5" fill="{c}"/><circle cx="16.5" cy="12" r="1.5" fill="{c}"/>'),
    "nodes": ('<path d="M6.5 7.5 17.5 7.5M6.5 7.5 12 17M17.5 7.5 12 17" stroke="{c}" stroke-width="1.6"/>'
              '<circle cx="6.5" cy="7.5" r="2.8" fill="{c}"/><circle cx="17.5" cy="7.5" r="2.8" fill="{c}"/>'
              '<circle cx="12" cy="17" r="2.8" fill="{c}"/>'),
    "tooth": ('<path d="M7.6 3.6c-2.6 0-4 2.1-4 4.6 0 3.2 1.6 4.6 2.2 7.6.5 2.6 1 5 2.5 5 1.4 0 1.6-2.5 2.2-4.5.3-1 .8-1.6 1.5-1.6s1.2.6 1.5 1.6c.6 2 .8 4.5 2.2 4.5 1.5 0 2-2.4 2.5-5 .6-3 2.2-4.4 2.2-7.6 0-2.5-1.4-4.6-4-4.6-1.9 0-2.9 1-4.4 1s-2.5-1-4.4-1Z" '
              'stroke="{c}" stroke-width="1.8" stroke-linejoin="round"/>'),
    "chat": ('<path d="M4.2 4.8h15.6a1.7 1.7 0 0 1 1.7 1.7v9.2a1.7 1.7 0 0 1-1.7 1.7h-8.6l-4.7 3.6v-3.6H4.2a1.7 1.7 0 0 1-1.7-1.7V6.5a1.7 1.7 0 0 1 1.7-1.7Z" '
             'stroke="{c}" stroke-width="1.8" stroke-linejoin="round"/>'
             '<circle cx="8" cy="11.1" r="1.25" fill="{c}"/><circle cx="12" cy="11.1" r="1.25" fill="{c}"/><circle cx="16" cy="11.1" r="1.25" fill="{c}"/>'),
    "terminal": ('<rect x="2.5" y="4" width="19" height="16" rx="2.5" stroke="{c}" stroke-width="1.8"/>'
                 '<path d="m6.5 9 3 3-3 3M11.5 15.5h5" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'),
}


def icon(name: str, x: float, y: float, size: float, color: str, bg: str = "#000") -> str:
    """Brand icon from Simple Icons, or one of the custom ones, at (x, y)."""
    k = size / 24
    if name in CUSTOM_ICONS:
        inner = CUSTOM_ICONS[name].replace("{c}", color).replace("{bg}", bg)
        return f'<g transform="translate({fmt(x)} {fmt(y)}) scale({k:.4g})">{inner}</g>'
    path = ICONS[name]["path"]
    return f'<path transform="translate({fmt(x)} {fmt(y)}) scale({k:.4g})" d="{path}" fill="{color}"/>'


def brand_color(name: str, t: dict) -> str:
    if name in ICONS:
        bg = t["surface"]
        return readable(ICONS[name]["hex"], bg, t["text"], 2.6)
    return t["muted"]
