"""Drawing kit for the bench. Standard library only.

Every graphic on the profile is one SVG file shown through an <img> tag, so it
cannot load fonts, run scripts or use anything outside itself. This kit works
inside those limits:

- Text is drawn as glyph outlines (see extract_glyphs.py). Each glyph is
  defined once per file and placed with <use>, so the lettering is identical
  on every computer and the files stay small.
- Hardware parts (faceplates, displays, lamps, jacks, cables, keys) are plain
  shapes with gradients. There are no filters: a browser redraws an animated
  SVG image on every frame, and a blur would be paid for sixty times a second.
- Motion is CSS keyframes on opacity, transform and dash offset, and it is
  switched off for people who ask their system for reduced motion.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

FONT_DIR = Path(__file__).resolve().parent / "fonts"
FONT_FILES = {"sans": "heros", "bold": "heros-bold", "mono": "mono"}
FALLBACK = {"sans": ["bold", "mono"], "bold": ["sans", "mono"], "mono": ["sans"]}


def f(v: float) -> str:
    """Short number formatting for attributes."""
    if abs(v - round(v)) < 5e-4:
        return str(int(round(v)))
    return f"{v:.2f}".rstrip("0").rstrip(".")


# -- fonts ---------------------------------------------------------------------

class Font:
    _cache: dict[str, "Font"] = {}

    def __init__(self, key: str):
        data = json.loads((FONT_DIR / f"{FONT_FILES[key]}.json").read_text(encoding="utf-8"))
        self.key = key
        self.glyphs: dict[str, list] = data["glyphs"]
        self.kern: dict[str, int] = data["kern"]
        self.cap = data["capHeight"]
        self.xh = data["xHeight"]

    @classmethod
    def get(cls, key: str) -> "Font":
        if key not in cls._cache:
            cls._cache[key] = Font(key)
        return cls._cache[key]

    def resolve(self, ch: str) -> tuple["Font", int]:
        if ch in self.glyphs:
            return self, self.glyphs[ch][0]
        for fb in FALLBACK.get(self.key, []):
            other = Font.get(fb)
            if ch in other.glyphs:
                return other, other.glyphs[ch][0]
        raise KeyError(f"no glyph for {ch!r} (U+{ord(ch):04X}) in any font")


def layout(text: str, font: str, tracking: float = 0.0):
    """Place glyphs on a line. Returns ([(font, ch, x)], width) in font units
    (1000 per em). tracking is extra space after each glyph, in em."""
    fnt = Font.get(font)
    x, items, prev = 0.0, [], None
    track = tracking * 1000
    for ch in text:
        g, adv = fnt.resolve(ch)
        if prev is not None and prev[0] is g:
            x += g.kern.get(prev[1] + ch, 0)
        items.append((g.key, ch, x))
        x += adv + track
        prev = (g, ch)
    return items, x - (track if items else 0)


def measure(text: str, font: str, size: float, tracking: float = 0.0) -> float:
    return layout(text, font, tracking)[1] * size / 1000


def wrap(text: str, font: str, size: float, max_width: float, tracking: float = 0.0) -> list[str]:
    """Greedy word wrap. A line break in the text is kept."""
    lines: list[str] = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split():
            trial = f"{cur} {word}".strip()
            if not cur or measure(trial, font, size, tracking) <= max_width:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def fit(text: str, font: str, size: float, max_width: float, tracking: float = 0.0, floor: float = 0.0) -> float:
    """The largest size up to `size` at which text fits max_width."""
    w = measure(text, font, size, tracking)
    return size if w <= max_width else max(floor, size * max_width / w)


# -- colour --------------------------------------------------------------------

def _rgb(c: str) -> tuple[int, int, int]:
    return int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)


def mix(c1: str, c2: str, t: float) -> str:
    a, b = _rgb(c1), _rgb(c2)
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def luminance(c: str) -> float:
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = _rgb(c)
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(c1: str, c2: str) -> float:
    l1, l2 = sorted((luminance(c1), luminance(c2)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


# Light that comes out of the hardware: lamps, display text, cable colours.
# The same in both themes, because a lit lamp looks the same on a silver or a
# black faceplate.
GLOW = {
    "orange": "#FF5A1F",
    "amber": "#FFB224",
    "green": "#2FD67B",
    "red": "#FF4D4F",
    "blue": "#4DA6FF",
    "violet": "#B197FC",
    "white": "#F5F2EB",
    "cyan": "#35D0D8",
}

# The same hues as printed ink on the faceplate, darkened on silver so small
# lettering keeps its contrast.
INK_LIGHT = {"orange": "#D9440B", "amber": "#9A6700", "green": "#11794A", "red": "#CF222E",
             "blue": "#1264C8", "violet": "#6C45D8", "white": "#1B1A18", "cyan": "#0B7285"}

THEMES = {
    "light": {
        "name": "light", "page": "#ffffff", "page_ink": "#1f2328", "page_muted": "#59636e", "page_rule": "#d1d9e0",
        "body_a": "#F4F2ED", "body_b": "#E4E1DA", "edge": "#B5B1A7", "hi": "#FFFFFF", "lo": "#C9C5BB",
        "well_a": "#D3D0C8", "well_b": "#DEDBD4", "well_edge": "#A9A59B", "well_lip": "#FAF8F4",
        "ink": "#1B1A18", "ink2": "#55524C", "ink3": "#85817A", "rule": "#C6C2B8",
        "glass": "#0B0C0D", "glass_b": "#141517", "glass_edge": "#000000", "glass_lip": "#FFFFFF",
        "lit": "#F5F2EB", "lit2": "#B4B0A7", "lit3": "#77746D", "ghost": "#1D1E20",
        "metal_a": "#FDFCFA", "metal_b": "#A9A59C", "metal_c": "#6F6C65",
        "key_a": "#FBFAF7", "key_b": "#E9E6E0", "key_edge": "#A8A49A", "key_shadow": "#8E8A80",
        "dark_a": "#3A3B3E", "dark_b": "#1E1F21",
        "shadow": "#3A352B", "shadow_o": 0.16, "lamp_off": "#B9B5AB",
    },
    "dark": {
        "name": "dark", "page": "#0d1117", "page_ink": "#f0f6fc", "page_muted": "#9198a1", "page_rule": "#3d444d",
        "body_a": "#25272B", "body_b": "#181A1D", "edge": "#3B3F45", "hi": "#4B4F56", "lo": "#0C0D0F",
        "well_a": "#0F1113", "well_b": "#15171A", "well_edge": "#060708", "well_lip": "#32353A",
        "ink": "#E6E3DC", "ink2": "#A6A39B", "ink3": "#7C7A74", "rule": "#33363B",
        "glass": "#040506", "glass_b": "#0B0C0E", "glass_edge": "#000000", "glass_lip": "#34373C",
        "lit": "#F5F2EB", "lit2": "#B4B0A7", "lit3": "#77746D", "ghost": "#15171A",
        "metal_a": "#8D9198", "metal_b": "#43464C", "metal_c": "#1C1D20",
        "key_a": "#34373C", "key_b": "#232529", "key_edge": "#484C53", "key_shadow": "#050506",
        "dark_a": "#2E3035", "dark_b": "#111214",
        "shadow": "#000000", "shadow_o": 0.5, "lamp_off": "#2A2C30",
    },
}


def ink(theme: dict, hue: str) -> str:
    """A hue as printed on the faceplate."""
    return INK_LIGHT[hue] if theme["name"] == "light" else GLOW[hue]


BASE_CSS = (
    "@media (prefers-reduced-motion: reduce){*{animation:none!important;transition:none!important}"
    ".mo{display:none}.rm{opacity:1!important}}"
)


# -- document ------------------------------------------------------------------

class Doc:
    """One SVG file."""

    def __init__(self, width: float, height: float, theme: dict, title: str, desc: str = ""):
        self.w, self.h = width, height
        self.t = theme
        self.title, self.desc = title, desc
        self._css: list[str] = [BASE_CSS]
        self._defs: list[str] = []
        self._body: list[str] = []
        self._glyphs: dict[tuple[str, str], str] = {}
        self._grads: dict[str, str] = {}
        self._n = 0

    # ids and containers
    def uid(self, prefix: str = "i") -> str:
        self._n += 1
        return f"{prefix}{self._n:x}"

    def add(self, *parts: str) -> None:
        self._body.extend(p for p in parts if p)

    def css(self, rule: str) -> None:
        if rule not in self._css:
            self._css.append(rule)

    def define(self, markup: str) -> None:
        self._defs.append(markup)

    # gradients, de-duplicated by their definition
    def _grad(self, markup_fn) -> str:
        key = markup_fn("@")
        if key not in self._grads:
            gid = f"g{len(self._grads):x}"
            self._grads[key] = gid
            self._defs.append(markup_fn(gid))
        return f"url(#{self._grads[key]})"

    def vgrad(self, *stops: tuple[float, str] | tuple[float, str, float]) -> str:
        """Top-to-bottom gradient. Stops are (offset, colour[, opacity])."""
        return self._grad(lambda i: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">{_stops(stops)}</linearGradient>')

    def hgrad(self, *stops) -> str:
        return self._grad(lambda i: f'<linearGradient id="{i}" x1="0" y1="0" x2="1" y2="0">{_stops(stops)}</linearGradient>')

    def lgrad(self, x1, y1, x2, y2, *stops) -> str:
        return self._grad(lambda i: f'<linearGradient id="{i}" x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}">{_stops(stops)}</linearGradient>')

    def rgrad(self, *stops, cx: float = 0.5, cy: float = 0.5, r: float = 0.5) -> str:
        return self._grad(lambda i: f'<radialGradient id="{i}" cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}">{_stops(stops)}</radialGradient>')

    # text
    def _gid(self, font: str, ch: str) -> str:
        key = (font, ch)
        if key not in self._glyphs:
            self._glyphs[key] = f"c{len(self._glyphs):x}"
        return self._glyphs[key]

    def text(self, s: str, x: float, y: float, size: float, font: str = "sans", fill: str | None = None,
             anchor: str = "start", tracking: float = 0.0, opacity: float | None = None,
             cls: str = "", extra: str = "") -> str:
        """Text as glyph outlines. y is the baseline."""
        if not s:
            return ""
        items, width_u = layout(s, font, tracking)
        k = size / 1000
        w = width_u * k
        x0 = x - w / 2 if anchor == "middle" else x - w if anchor == "end" else x
        head = f'<g transform="translate({f(x0)} {f(y)}) scale({k:.5g})"'
        if fill:
            head += f' fill="{fill}"'
        if opacity is not None:
            head += f' opacity="{f(opacity)}"'
        if cls:
            head += f' class="{cls}"'
        if extra:
            head += " " + extra
        parts = [head + ">"]
        for gfont, ch, xu in items:
            if ch == " " or not Font.get(gfont).glyphs[ch][1]:
                continue
            parts.append(f'<use href="#{self._gid(gfont, ch)}" x="{round(xu)}"/>')
        parts.append("</g>")
        return "".join(parts)

    def para(self, s: str, x: float, y: float, size: float, width: float, font: str = "sans",
             fill: str | None = None, leading: float = 1.4, anchor: str = "start",
             tracking: float = 0.0, opacity: float | None = None) -> tuple[str, float]:
        """Wrapped text. Returns (markup, y of the last baseline)."""
        lines = wrap(s, font, size, width, tracking)
        out = [self.text(line, x, y + i * size * leading, size, font, fill, anchor, tracking, opacity)
               for i, line in enumerate(lines)]
        return "".join(out), y + (len(lines) - 1) * size * leading

    def label(self, s: str, x: float, y: float, size: float = 8.5, fill: str | None = None,
              anchor: str = "start", font: str = "bold", tracking: float = 0.09, opacity: float | None = None) -> str:
        """Silk-screen lettering: small capitals, letterspaced."""
        return self.text(s.upper(), x, y, size, font, fill or self.t["ink2"], anchor, tracking, opacity)

    def render(self) -> str:
        glyphs = "".join(f'<path id="{gid}" d="{Font.get(font).glyphs[ch][1]}"/>'
                         for (font, ch), gid in self._glyphs.items())
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{f(self.w)}" height="{f(self.h)}" '
            f'viewBox="0 0 {f(self.w)} {f(self.h)}" role="img" aria-labelledby="t d" fill="none">'
            f'<title id="t">{escape(self.title)}</title><desc id="d">{escape(self.desc or self.title)}</desc>'
            f'<style>{"".join(self._css)}</style><defs>{glyphs}{"".join(self._defs)}</defs>'
            f'{"".join(self._body)}</svg>\n'
        )

    def save(self, path: Path) -> int:
        path.parent.mkdir(parents=True, exist_ok=True)
        data = self.render()
        path.write_text(data, encoding="utf-8")
        return len(data.encode("utf-8"))


def _stops(stops) -> str:
    out = []
    for s in stops:
        off, col = s[0], s[1]
        op = f' stop-opacity="{f(s[2])}"' if len(s) > 2 else ""
        out.append(f'<stop offset="{f(off)}" stop-color="{col}"{op}/>')
    return "".join(out)


def g(*parts: str, tx: float = 0, ty: float = 0, cls: str = "", extra: str = "") -> str:
    """A group, optionally moved."""
    attrs = ""
    if tx or ty:
        attrs += f' transform="translate({f(tx)} {f(ty)})"'
    if cls:
        attrs += f' class="{cls}"'
    if extra:
        attrs += " " + extra
    return f"<g{attrs}>{''.join(p for p in parts if p)}</g>"


def rect(x, y, w, h, r=0.0, fill="none", stroke=None, sw=1.0, opacity=None, cls="", extra="") -> str:
    a = f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"'
    if r:
        a += f' rx="{f(r)}"'
    a += f' fill="{fill}"'
    if stroke:
        a += f' stroke="{stroke}"' + (f' stroke-width="{f(sw)}"' if sw != 1 else "")
    if opacity is not None:
        a += f' opacity="{f(opacity)}"'
    if cls:
        a += f' class="{cls}"'
    if extra:
        a += " " + extra
    return a + "/>"


def circle(cx, cy, r, fill="none", stroke=None, sw=1.0, opacity=None, cls="", extra="") -> str:
    a = f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}"'
    if stroke:
        a += f' stroke="{stroke}"' + (f' stroke-width="{f(sw)}"' if sw != 1 else "")
    if opacity is not None:
        a += f' opacity="{f(opacity)}"'
    if cls:
        a += f' class="{cls}"'
    if extra:
        a += " " + extra
    return a + "/>"


def line(x1, y1, x2, y2, stroke, sw=1.0, opacity=None, cap=None, dash=None, cls="") -> str:
    a = f'<path d="M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}" stroke="{stroke}"'
    if sw != 1:
        a += f' stroke-width="{f(sw)}"'
    if cap:
        a += f' stroke-linecap="{cap}"'
    if dash:
        a += f' stroke-dasharray="{dash}"'
    if opacity is not None:
        a += f' opacity="{f(opacity)}"'
    if cls:
        a += f' class="{cls}"'
    return a + "/>"


def path(d, fill="none", stroke=None, sw=1.0, opacity=None, cap=None, join=None, cls="", extra="") -> str:
    a = f'<path d="{d}" fill="{fill}"'
    if stroke:
        a += f' stroke="{stroke}"' + (f' stroke-width="{f(sw)}"' if sw != 1 else "")
    if cap:
        a += f' stroke-linecap="{cap}"'
    if join:
        a += f' stroke-linejoin="{join}"'
    if opacity is not None:
        a += f' opacity="{f(opacity)}"'
    if cls:
        a += f' class="{cls}"'
    if extra:
        a += " " + extra
    return a + "/>"


# -- hardware ------------------------------------------------------------------

def chassis(doc: Doc, x: float, y: float, w: float, h: float, r: float = 14) -> str:
    """A device body: soft shadow underneath, lit from above."""
    t = doc.t
    body = doc.vgrad((0, t["body_a"]), (1, t["body_b"]))
    bevel = doc.vgrad((0, t["hi"]), (0.5, t["hi"], 0), (0.5, t["lo"], 0), (1, t["lo"]))
    so = t["shadow_o"]
    return "".join([
        rect(x + 3, y + 5, w - 6, h, r, t["shadow"], opacity=so * 0.35),
        rect(x + 1.5, y + 2.5, w - 3, h, r, t["shadow"], opacity=so * 0.45),
        rect(x + 0.5, y + 0.5, w - 1, h - 1, r, body, t["edge"]),
        rect(x + 1.5, y + 1.5, w - 3, h - 3, r - 1, "none", bevel),
    ])


def frame(doc: Doc, w: float, h: float, r: float = 15, screws: bool = True, inset: float = 15) -> str:
    """A whole device filling the document: body plus corner screws."""
    out = [chassis(doc, 0, 0, w, h, r)]
    if screws:
        k = inset
        for sx, sy, turn in ((k, k, 30), (w - k, k, 115), (k, h - k, 70), (w - k, h - k, 160)):
            out.append(screw(doc, sx, sy, 3.9 if w < 500 else 4.2, turn))
    return "".join(out)


def well(doc: Doc, x: float, y: float, w: float, h: float, r: float = 8) -> str:
    """A recessed area of the faceplate."""
    t = doc.t
    fill = doc.vgrad((0, t["well_a"]), (1, t["well_b"]))
    rim = doc.vgrad((0, t["well_edge"]), (0.55, t["well_edge"], 0.35), (1, t["well_lip"]))
    return rect(x + 0.5, y + 0.5, w - 1, h - 1, r, fill, rim)


def glass(doc: Doc, x: float, y: float, w: float, h: float, r: float = 9, shine: bool = True) -> str:
    """A display window: black glass set into the body."""
    t = doc.t
    fill = doc.vgrad((0, t["glass"]), (1, t["glass_b"]))
    lip = doc.vgrad((0, t["glass_edge"]), (0.6, t["glass_edge"]), (1, t["glass_lip"]))
    out = [rect(x - 0.5, y - 0.5, w + 1, h + 1, r + 1, "none", lip, opacity=0.9 if t["name"] == "light" else 1),
           rect(x, y, w, h, r, fill),
           rect(x + 1, y + 1, w - 2, h - 2, r - 1, "none", "#ffffff", opacity=0.045)]
    if shine:
        cid = doc.uid("k")
        doc.define(f'<clipPath id="{cid}"><rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(r)}"/></clipPath>')
        sheen = doc.lgrad(0, 0, 1, 1, (0, "#ffffff", 0.075), (0.45, "#ffffff", 0.0))
        cut = min(w * 0.62, h * 2.4)
        out.append(f'<path clip-path="url(#{cid})" d="M{f(x)} {f(y)}h{f(cut)}l{f(-h * 0.62)} {f(h)}H{f(x)}z" fill="{sheen}"/>')
    return "".join(out)


def screw(doc: Doc, x: float, y: float, r: float = 4.2, turn: float = 35) -> str:
    t = doc.t
    head = doc.rgrad((0, t["metal_a"]), (0.7, t["metal_b"]), (1, t["metal_c"]), cx=0.38, cy=0.32, r=0.75)
    a = math.radians(turn)
    dx, dy = math.cos(a) * r * 0.62, math.sin(a) * r * 0.62
    return (circle(x, y + 0.6, r + 0.4, t["shadow"], opacity=t["shadow_o"] * 0.9)
            + circle(x, y, r, head, t["metal_c"], 0.6)
            + line(x - dx, y - dy, x + dx, y + dy, t["metal_c"], 1.1, cap="round", opacity=0.85))


def lamp(doc: Doc, x: float, y: float, r: float, hue: str, on: bool = True, cls: str = "", halo: float = 2.8) -> str:
    """A round indicator lamp. cls is put on the lit layer so it can blink."""
    t = doc.t
    col = GLOW[hue]
    off = t["lamp_off"]
    bezel = circle(x, y, r + 1.3, t["dark_b"] if t["name"] == "dark" else t["metal_c"], opacity=0.9)
    dark = circle(x, y, r, mix(off, col, 0.18))
    if not on and not cls:
        return bezel + dark + circle(x - r * 0.3, y - r * 0.3, r * 0.28, "#ffffff", opacity=0.18)
    glow = doc.rgrad((0, col, 0.55 if t["name"] == "dark" else 0.42), (0.45, col, 0.16), (1, col, 0))
    lens = doc.rgrad((0, mix(col, "#ffffff", 0.75)), (0.45, col), (1, mix(col, "#000000", 0.22)), cx=0.4, cy=0.36, r=0.7)
    lit = g(circle(x, y, r * halo, glow), circle(x, y, r, lens),
            circle(x - r * 0.3, y - r * 0.32, r * 0.26, "#ffffff", opacity=0.7), cls=cls)
    return bezel + dark + lit


def jack(doc: Doc, x: float, y: float, r: float = 8.5) -> str:
    """A patch socket: knurled nut around a dark hole."""
    t = doc.t
    nut = doc.rgrad((0, t["metal_a"]), (0.62, t["metal_b"]), (1, t["metal_c"]), cx=0.36, cy=0.3, r=0.8)
    return (circle(x, y + 1, r + 0.6, t["shadow"], opacity=t["shadow_o"])
            + circle(x, y, r, nut, t["metal_c"], 0.6)
            + circle(x, y, r * 0.6, t["metal_c"], opacity=0.55)
            + circle(x, y, r * 0.46, "#050505")
            + path(f"M{f(x - r * 0.3)} {f(y + r * 0.34)}A{f(r * 0.46)} {f(r * 0.46)} 0 0 0 {f(x + r * 0.3)} {f(y + r * 0.34)}",
                   stroke="#ffffff", sw=0.7, opacity=0.25, cap="round"))


def plug(doc: Doc, x: float, y: float, hue: str, r: float = 6.4) -> str:
    """The moulded end of a patch cable, seen from the front."""
    col = GLOW[hue]
    body = doc.rgrad((0, mix(col, "#ffffff", 0.35)), (0.6, col), (1, mix(col, "#000000", 0.38)), cx=0.38, cy=0.32, r=0.75)
    return (circle(x, y + 1.2, r + 0.5, "#000000", opacity=0.3)
            + circle(x, y, r, body, mix(col, "#000000", 0.5), 0.6)
            + circle(x - r * 0.28, y - r * 0.3, r * 0.22, "#ffffff", opacity=0.55))


def _cubic(p0, p1, p2, p3, s):
    u = 1 - s
    return (u ** 3 * p0[0] + 3 * u * u * s * p1[0] + 3 * u * s * s * p2[0] + s ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * s * p1[1] + 3 * u * s * s * p2[1] + s ** 3 * p3[1])


def cable_path(p0, p3, sag: float | None = None, lean: float = 0.0):
    """A hanging cable between two points. Returns (path data, length)."""
    dx = p3[0] - p0[0]
    if sag is None:
        sag = 16 + 0.2 * abs(dx)
    p1 = (p0[0] + dx * 0.12 + lean, p0[1] + sag)
    p2 = (p3[0] - dx * 0.12 + lean, p3[1] + sag)
    n, total, prev = 48, 0.0, p0
    for i in range(1, n + 1):
        q = _cubic(p0, p1, p2, p3, i / n)
        total += math.dist(prev, q)
        prev = q
    d = f"M{f(p0[0])} {f(p0[1])}C{f(p1[0])} {f(p1[1])} {f(p2[0])} {f(p2[1])} {f(p3[0])} {f(p3[1])}"
    return d, total


def cable(doc: Doc, d: str, hue: str, width: float = 4.6) -> str:
    """A patch cable drawn on a path: shadow, sheath, highlight."""
    col = GLOW[hue]
    sheath = mix(col, "#000000", 0.12)
    return (f'<path d="{d}" stroke="#000" stroke-width="{f(width + 1.4)}" stroke-linecap="round" '
            f'opacity="{f(0.2 if doc.t["name"] == "light" else 0.45)}" transform="translate(0 3.5)"/>'
            f'<path d="{d}" stroke="{mix(col, "#000000", 0.5)}" stroke-width="{f(width + 0.9)}" stroke-linecap="round"/>'
            f'<path d="{d}" stroke="{sheath}" stroke-width="{f(width)}" stroke-linecap="round"/>'
            f'<path d="{d}" stroke="#fff" stroke-width="{f(width * 0.24)}" stroke-linecap="round" opacity="0.38" '
            f'transform="translate(-0.5 -1.1)"/>')


def key(doc: Doc, x: float, y: float, w: float, h: float, r: float = 7, hue: str | None = None, pressed: bool = False) -> str:
    """A push key. With a hue it is a coloured cap, otherwise a body-coloured one."""
    t = doc.t
    if hue:
        col = GLOW[hue]
        top = doc.vgrad((0, mix(col, "#ffffff", 0.16)), (1, mix(col, "#000000", 0.1)))
        edge, shade = mix(col, "#000000", 0.38), mix(col, "#000000", 0.55)
        hi = mix(col, "#ffffff", 0.55)
    else:
        top = doc.vgrad((0, t["key_a"]), (1, t["key_b"]))
        edge, shade, hi = t["key_edge"], t["key_shadow"], t["hi"]
    drop = 1.2 if pressed else 3
    return (rect(x, y + drop, w, h, r, shade, opacity=0.55 if t["name"] == "light" else 0.9)
            + rect(x + 0.5, y + 0.5, w - 1, h - 1, r, top, edge)
            + path(f"M{f(x + r)} {f(y + 1.6)}H{f(x + w - r)}", stroke=hi, sw=1, opacity=0.8, cap="round"))


def knob(doc: Doc, x: float, y: float, r: float, angle: float = -40, hue: str | None = None) -> str:
    """A rotary control seen from the front. angle 0 points up."""
    t = doc.t
    skirt = doc.rgrad((0, t["dark_a"]), (1, t["dark_b"]), cx=0.4, cy=0.3, r=0.8)
    cap = doc.rgrad((0, mix(t["dark_a"], "#ffffff", 0.16)), (0.7, t["dark_a"]), (1, t["dark_b"]), cx=0.38, cy=0.3, r=0.75)
    a = math.radians(angle - 90)
    x1, y1 = x + math.cos(a) * r * 0.28, y + math.sin(a) * r * 0.28
    x2, y2 = x + math.cos(a) * r * 0.72, y + math.sin(a) * r * 0.72
    return (circle(x, y + r * 0.16, r * 1.04, t["shadow"], opacity=t["shadow_o"] * 1.1)
            + circle(x, y, r, skirt, "#000000", 0.6)
            + circle(x, y, r * 0.8, cap)
            + line(x1, y1, x2, y2, GLOW[hue] if hue else "#F5F2EB", max(1.4, r * 0.13), cap="round"))


# -- seven-segment digits --------------------------------------------------------

_SEG = {
    "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgecd",
    "7": "abc", "8": "abcdefg", "9": "abfgcd", "-": "g", " ": "", "A": "abcefg", "b": "cdefg",
    "C": "adef", "c": "deg", "d": "bcdeg", "E": "adefg", "F": "aefg", "H": "bcefg", "h": "cefg",
    "L": "def", "n": "ceg", "o": "cdeg", "P": "abefg", "r": "eg", "S": "afgcd", "t": "defg",
    "U": "bcdef", "u": "cde", "y": "bcdfg", "_": "d",
}


def _seg_polys(W: float, H: float, T: float) -> dict[str, str]:
    gp = T * 0.16

    def hbar(y):
        x0, x1 = T * 0.5 + gp, W - T * 0.5 - gp
        return (f"M{f(x0)} {f(y)}l{f(T / 2)} {f(-T / 2)}H{f(x1 - T / 2)}l{f(T / 2)} {f(T / 2)}"
                f"l{f(-T / 2)} {f(T / 2)}H{f(x0 + T / 2)}z")

    def vbar(x, y0, y1):
        return (f"M{f(x)} {f(y0)}l{f(T / 2)} {f(T / 2)}V{f(y1 - T / 2)}l{f(-T / 2)} {f(T / 2)}"
                f"l{f(-T / 2)} {f(-T / 2)}V{f(y0 + T / 2)}z")

    mid = H / 2
    return {
        "a": hbar(T / 2), "g": hbar(mid), "d": hbar(H - T / 2),
        "f": vbar(T / 2, T / 2 + gp, mid - gp), "b": vbar(W - T / 2, T / 2 + gp, mid - gp),
        "e": vbar(T / 2, mid + gp, H - T / 2 - gp), "c": vbar(W - T / 2, mid + gp, H - T / 2 - gp),
    }


SEG_W, SEG_T, SEG_GAP, SEG_DOT = 0.52, 0.118, 0.17, 0.2   # as fractions of the digit height


def seg7_width(s: str, h: float) -> float:
    total = 0.0
    for ch in s:
        total += (h * SEG_DOT if ch in ".:" else h * SEG_W) + h * SEG_GAP
    return total - h * SEG_GAP if s else 0.0


def seg7(doc: Doc, s: str, x: float, y: float, h: float, hue: str = "amber", anchor: str = "start",
         ghost: bool = True, cls: str = "") -> str:
    """Seven-segment digits with the top-left at (x, y). Unlit segments stay
    faintly visible, as on a real display."""
    col = GLOW[hue]
    W, T, gap = h * SEG_W, h * SEG_T, h * SEG_GAP
    polys = _seg_polys(W, h, T)
    total = seg7_width(s, h)
    x0 = x - total / 2 if anchor == "middle" else x - total if anchor == "end" else x
    lit, dim, cx = [], [], 0.0
    for ch in s:
        if ch in ".:":
            dw = h * SEG_DOT
            if ch == ".":
                lit.append(f'<circle cx="{f(cx + dw / 2)}" cy="{f(h - T / 2)}" r="{f(T * 0.56)}"/>')
            else:
                lit.append(f'<circle cx="{f(cx + dw / 2)}" cy="{f(h * 0.3)}" r="{f(T * 0.5)}"/>'
                           f'<circle cx="{f(cx + dw / 2)}" cy="{f(h * 0.7)}" r="{f(T * 0.5)}"/>')
            cx += dw + gap
            continue
        on = _SEG.get(ch, "")
        for name, d in polys.items():
            (lit if name in on else dim).append(f'<path transform="translate({f(cx)} 0)" d="{d}"/>' if cx else f'<path d="{d}"/>')
        cx += W + gap
    # skewX leans the digits; in local coordinates the top stays put and the foot moves left.
    place = f'transform="translate({f(x0 + h * 0.044)} {f(y)}) skewX(-5)"'
    out = ""
    if ghost and dim:
        out += f'<g fill="{col}" opacity="0.09" {place}>{"".join(dim)}</g>'
    klass = f' class="{cls}"' if cls else ""
    out += f'<g fill="{col}"{klass} {place}>{"".join(lit)}</g>'
    return out


# -- dot-matrix lettering --------------------------------------------------------

_DOTS_RAW = {
    "A": ".###. #...# #...# ##### #...# #...# #...#", "B": "####. #...# #...# ####. #...# #...# ####.",
    "C": ".###. #...# #.... #.... #.... #...# .###.", "D": "###.. #..#. #...# #...# #...# #..#. ###..",
    "E": "##### #.... #.... ####. #.... #.... #####", "F": "##### #.... #.... ####. #.... #.... #....",
    "G": ".###. #...# #.... #.### #...# #...# .####", "H": "#...# #...# #...# ##### #...# #...# #...#",
    "I": ".###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.", "J": "..### ...#. ...#. ...#. ...#. #..#. .##..",
    "K": "#...# #..#. #.#.. ##... #.#.. #..#. #...#", "L": "#.... #.... #.... #.... #.... #.... #####",
    "M": "#...# ##.## #.#.# #.#.# #...# #...# #...#", "N": "#...# #...# ##..# #.#.# #..## #...# #...#",
    "O": ".###. #...# #...# #...# #...# #...# .###.", "P": "####. #...# #...# ####. #.... #.... #....",
    "Q": ".###. #...# #...# #...# #.#.# #..#. .##.#", "R": "####. #...# #...# ####. #.#.. #..#. #...#",
    "S": ".#### #.... #.... .###. ....# ....# ####.", "T": "##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
    "U": "#...# #...# #...# #...# #...# #...# .###.", "V": "#...# #...# #...# #...# #...# .#.#. ..#..",
    "W": "#...# #...# #...# #.#.# #.#.# #.#.# .#.#.", "X": "#...# #...# .#.#. ..#.. .#.#. #...# #...#",
    "Y": "#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..", "Z": "##### ....# ...#. ..#.. .#... #.... #####",
    "0": ".###. #...# #..## #.#.# ##..# #...# .###.", "1": "..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.",
    "2": ".###. #...# ....# ...#. ..#.. .#... #####", "3": "##### ...#. ..#.. ...#. ....# #...# .###.",
    "4": "...#. ..##. .#.#. #..#. ##### ...#. ...#.", "5": "##### #.... ####. ....# ....# #...# .###.",
    "6": "..##. .#... #.... ####. #...# #...# .###.", "7": "##### ....# ...#. ..#.. .#... .#... .#...",
    "8": ".###. #...# #...# .###. #...# #...# .###.", "9": ".###. #...# #...# .#### ....# ...#. .##..",
    " ": "..... ..... ..... ..... ..... ..... .....", "-": "..... ..... ..... .###. ..... ..... .....",
    "_": "..... ..... ..... ..... ..... ..... #####", ".": "..... ..... ..... ..... ..... ..... ..#..",
    ",": "..... ..... ..... ..... .##.. ..#.. .#...", ":": "..... ..#.. ..... ..... ..... ..#.. .....",
    "/": "..... ....# ...#. ..#.. .#... #.... .....", "+": "..... ..#.. ..#.. ##### ..#.. ..#.. .....",
    "&": ".##.. #..#. #.#.. .#... #.#.# #..#. .##.#", "#": ".#.#. .#.#. ##### .#.#. ##### .#.#. .#.#.",
    "(": "...#. ..#.. .#... .#... .#... ..#.. ...#.", ")": ".#... ..#.. ...#. ...#. ...#. ..#.. .#...",
    "%": "##... ##..# ...#. ..#.. .#... #..## ...##", "!": "..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..",
    "?": ".###. #...# ....# ...#. ..#.. ..... ..#..", "'": "..#.. ..#.. .#... ..... ..... ..... .....",
    "*": "..... ..#.. .###. ##### .###. ..#.. .....", ">": ".#... ..#.. ...#. ....# ...#. ..#.. .#...",
    "<": "...#. ..#.. .#... #.... .#... ..#.. ...#.", "=": "..... ..... ##### ..... ##### ..... .....",
    "x": "..... ..... #...# .#.#. ..#.. .#.#. #...#", "|": "..#.. ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
    "^": "..#.. .#.#. #...# ..... ..... ..... .....", "~": "..... ..... .#... #.#.# ...#. ..... .....",
    "@": ".###. #...# #.### #.#.# #.### #.... .####", "[": ".###. .#... .#... .#... .#... .#... .###.",
    "]": ".###. ...#. ...#. ...#. ...#. ...#. .###.", '"': ".#.#. .#.#. ..... ..... ..... ..... .....",
    "\u2192": "..... ..#.. ...#. ##### ...#. ..#.. .....",   # →
    "\u00b7": "..... ..... ..... ..#.. ..... ..... .....",   # ·
    "\u2713": "..... ....# ....# ...#. #.#.. .#... .....",   # ✓
    "\u00d7": "..... #...# .#.#. ..#.. .#.#. #...# .....",   # ×
    "\u2212": "..... ..... ..... ##### ..... ..... .....",   # −
    "\u25b8": "#.... ##... ###.. ####. ###.. ##... #....",   # ▸
}
DOT_FONT = {ch: rows.split() for ch, rows in _DOTS_RAW.items()}
DOT_W, DOT_H, DOT_GAP = 5, 7, 1


def dots_width(s: str, pitch: float) -> float:
    """Width of dot-matrix text from the first to the last dot centre."""
    n = len(s) * (DOT_W + DOT_GAP) - DOT_GAP
    return max(0, n - 1) * pitch


def _dot_runs(s: str):
    out = []
    for i, ch in enumerate(s):
        rows = DOT_FONT.get(ch) or DOT_FONT.get(ch.upper()) or DOT_FONT["?"]
        x0 = i * (DOT_W + DOT_GAP)
        for r, bits in enumerate(rows):
            c = 0
            while c < DOT_W:
                if bits[c] == "#":
                    start = c
                    while c + 1 < DOT_W and bits[c + 1] == "#":
                        c += 1
                    out.append((r, x0 + start, x0 + c))
                c += 1
    return out


def dots(s: str, x: float, y: float, pitch: float, colour: str, anchor: str = "start",
         size: float = 0.74, cls: str = "", opacity: float | None = None) -> str:
    """Dot-matrix text. (x, y) is the centre of the top-left dot. Each run of
    lit dots on a row is one sub-path, dashed so every dot is a round cap."""
    w = dots_width(s, pitch)
    x0 = x - w / 2 if anchor == "middle" else x - w if anchor == "end" else x
    parts = []
    for r, c1, c2 in _dot_runs(s):
        # A zero-length sub-path draws nothing once dashed, so a lone dot gets a hair of length.
        parts.append(f"M{f(x0 + c1 * pitch)} {f(y + r * pitch)}h{f(max((c2 - c1) * pitch, 0.01))}")
    a = (f'<path d="{"".join(parts)}" stroke="{colour}" stroke-width="{f(pitch * size)}" '
         f'stroke-linecap="round" stroke-dasharray="0 {f(pitch)}"')
    if cls:
        a += f' class="{cls}"'
    if opacity is not None:
        a += f' opacity="{f(opacity)}"'
    return a + "/>"


def dot_grid(doc: Doc, x: float, y: float, cols: int, rows: int, pitch: float, colour: str,
             opacity: float = 0.1, size: float = 0.74) -> str:
    """The unlit dots of a matrix display, as one tiled pattern."""
    pid = doc.uid("p")
    doc.define(f'<pattern id="{pid}" x="{f(x - pitch / 2)}" y="{f(y - pitch / 2)}" width="{f(pitch)}" height="{f(pitch)}" '
               f'patternUnits="userSpaceOnUse"><circle cx="{f(pitch / 2)}" cy="{f(pitch / 2)}" r="{f(pitch * size / 2)}" '
               f'fill="{colour}"/></pattern>')
    return rect(x - pitch / 2, y - pitch / 2, cols * pitch, rows * pitch, 0, f"url(#{pid})", opacity=opacity)


# -- small pictograms --------------------------------------------------------------

def arrow_ne(x: float, y: float, s: float, colour: str, sw: float = 1.6) -> str:
    """An 'opens elsewhere' arrow, s units across, top-left at (x, y)."""
    return path(f"M{f(x)} {f(y + s)}L{f(x + s)} {f(y)}M{f(x + s * 0.3)} {f(y)}H{f(x + s)}V{f(y + s * 0.7)}",
                stroke=colour, sw=sw, cap="round", join="round")


def arrow_r(x: float, y: float, length: float, colour: str, sw: float = 1.4, head: float = 3.2) -> str:
    """A right-pointing arrow starting at (x, y)."""
    return path(f"M{f(x)} {f(y)}H{f(x + length)}M{f(x + length - head)} {f(y - head)}l{f(head)} {f(head)}l{f(-head)} {f(head)}",
                stroke=colour, sw=sw, cap="round", join="round")


def tick(x: float, y: float, s: float, colour: str, sw: float = 1.8) -> str:
    return path(f"M{f(x)} {f(y + s * 0.55)}l{f(s * 0.33)} {f(s * 0.33)}L{f(x + s)} {f(y + s * 0.1)}",
                stroke=colour, sw=sw, cap="round", join="round")


def cross(x: float, y: float, s: float, colour: str, sw: float = 1.8) -> str:
    return path(f"M{f(x)} {f(y)}l{f(s)} {f(s)}M{f(x + s)} {f(y)}l{f(-s)} {f(s)}", stroke=colour, sw=sw, cap="round")
