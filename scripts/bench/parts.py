"""Parts that several panels share: motion, lettering, and the frame of a tool panel.

Sizes. A wide file is 846 units across and is shown between 600 and 846 pixels,
so its small print is 9 units or more. A narrow file is 360 units across and is
shown from about 240 pixels (a small phone) to 600, so its small print is 10
units or more and its reading text 12.5 or more.
"""
from __future__ import annotations

from . import data, kit
from .kit import GLOW, Doc, f, g, rect

WIDE, NARROW = 846, 360


# -- motion ------------------------------------------------------------------------
# Every helper adds a CSS class to the document and returns nothing. Put the class
# on the element. Add "mo" beside it for things that only make sense while moving
# (they are hidden for people who ask for reduced motion), or "rm" for things that
# must stay visible when motion is off.

def pulse_css(doc: Doc, name: str, length: float, windows: list[tuple[float, float]], period: float, dash: float = 16) -> None:
    """A dash of light that runs along a path of the given length during each time window."""
    frames = []
    for t0, t1 in windows:
        a, b = t0 / period * 100, t1 / period * 100
        frames.append(f"{a:.2f}%{{stroke-dashoffset:{f(dash)};opacity:1}}")
        frames.append(f"{b:.2f}%{{stroke-dashoffset:{f(-length)};opacity:1}}")
        frames.append(f"{min(b + 0.02, 100):.2f}%{{stroke-dashoffset:{f(-length)};opacity:0}}")
    first = windows[0][0] / period * 100
    head = "" if first < 0.01 else f"0%,{max(first - 0.02, 0):.2f}%{{stroke-dashoffset:{f(dash)};opacity:0}}"
    doc.css(f"@keyframes {name}{{{head}{''.join(frames)}100%{{stroke-dashoffset:{f(-length)};opacity:0}}}}"
            f".{name}{{stroke-dasharray:{f(dash)} {f(length + dash)};stroke-dashoffset:{f(dash)};opacity:0;"
            f"animation:{name} {f(period)}s linear infinite}}")


def flash_css(doc: Doc, name: str, times: list[float], period: float, hold: float = 0.55) -> None:
    """Lights at each time, holds, then fades."""
    frames = []
    for t in times:
        a = t / period * 100
        h = hold / period * 100
        frames.append(f"{max(a - 0.6, 0):.2f}%{{opacity:0}}{a:.2f}%{{opacity:1}}{min(a + h, 99.9):.2f}%{{opacity:1}}"
                      f"{min(a + h * 2.4, 99.95):.2f}%{{opacity:0}}")
    doc.css(f"@keyframes {name}{{0%{{opacity:0}}{''.join(frames)}100%{{opacity:0}}}}"
            f".{name}{{opacity:0;animation:{name} {f(period)}s linear infinite}}")


def show_css(doc: Doc, name: str, t0: float, t1: float, period: float, base: bool = False) -> None:
    """Visible only between t0 and t1 of each loop. base: this is the one shown when motion is off."""
    a, b = t0 / period * 100, t1 / period * 100
    pre = "" if a < 0.01 else f"0%,{a - 0.01:.2f}%{{opacity:0}}"
    post = "" if b > 99.98 else f"{b + 0.01:.2f}%,100%{{opacity:0}}"
    doc.css(f"@keyframes {name}{{{pre}{a:.2f}%,{b:.2f}%{{opacity:1}}{post}}}"
            f".{name}{{opacity:{1 if base else 0};animation:{name} {f(period)}s steps(1,end) infinite}}")


def on_css(doc: Doc, name: str, t0: float, period: float, t1: float | None = None, fade: float = 0.25) -> None:
    """Off, fades on at t0 and stays on until t1 (default: the end of the loop).
    When motion is off the element is simply on (add the class "rm" beside it)."""
    a = t0 / period * 100
    a2 = min((t0 + fade) / period * 100, 99.0)
    b = 99.0 if t1 is None else t1 / period * 100
    pre = "0%{opacity:0}" if a < 0.01 else f"0%,{a:.2f}%{{opacity:0}}"
    doc.css(f"@keyframes {name}{{{pre}{a2:.2f}%,{b:.2f}%{{opacity:1}}{min(b + 1.0, 100):.2f}%,100%{{opacity:0}}}}"
            f".{name}{{opacity:0;animation:{name} {f(period)}s linear infinite}}")


def blink(doc: Doc) -> str:
    """A text cursor. Returns the class name."""
    doc.css("@keyframes bl{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:bl 1.15s steps(1,end) infinite}")
    return "cur"


def breathe(doc: Doc) -> str:
    """A lamp that breathes slowly. Returns the class name."""
    doc.css("@keyframes br{0%,100%{opacity:1}50%{opacity:.45}}.br{animation:br 3.2s ease-in-out infinite}")
    return "br"


# -- lettering ----------------------------------------------------------------------

def led(doc: Doc, x: float, y: float, r: float, hue: str, cls: str = "", halo: float = 2.5,
        base: bool = True, lit: bool = True) -> str:
    """An indicator set into black glass. Unlike kit.lamp it looks the same in both themes,
    because the glass does. cls goes on the lit layer, so it can be switched on and off.
    base=False or lit=False draws only the other layer."""
    col = GLOW[hue]
    out = ""
    if base:
        out += (kit.circle(x, y, r + 1.1, "#000000", opacity=0.9)
                + kit.circle(x, y, r, kit.mix("#1d1f22", col, 0.2))
                + kit.circle(x - r * 0.3, y - r * 0.3, r * 0.26, "#ffffff", opacity=0.13))
    if lit:
        glow = doc.rgrad((0, col, 0.5), (0.45, col, 0.15), (1, col, 0))
        lens = doc.rgrad((0, kit.mix(col, "#ffffff", 0.75)), (0.45, col), (1, kit.mix(col, "#000000", 0.22)),
                         cx=0.4, cy=0.36, r=0.7)
        out += g(kit.circle(x, y, r * halo, glow), kit.circle(x, y, r, lens),
                 kit.circle(x - r * 0.3, y - r * 0.32, r * 0.26, "#ffffff", opacity=0.7), cls=cls)
    return out


def chip(doc: Doc, x: float, y: float, text: str, size: float = 9.0, pad: float | None = None) -> tuple[str, float, float]:
    """A boxed silk-screen label with its top-left at (x, y). Returns (markup, width, height)."""
    t = doc.t
    s = text.upper()
    pad = size * 0.85 if pad is None else pad
    w = kit.measure(s, "bold", size, 0.08) + pad * 2
    h = round(size + 9.5, 1)
    return (rect(x + 0.5, y + 0.5, w - 1, h - 1, h / 2, "none", t["ink3"], opacity=0.8)
            + doc.text(s, x + pad, y + h / 2 + size * 0.36, size, "bold", t["ink2"], tracking=0.08), w, h)


def chips(doc: Doc, x: float, y: float, items: list[str], max_w: float, size: float = 9.0,
          gap: float = 6.0, row_gap: float = 6.0) -> tuple[str, float]:
    """Chips in a row, wrapping at max_w. Returns (markup, y of the bottom edge)."""
    out, cx, cy, h = [], x, y, 0.0
    for it in items:
        m, w, h = chip(doc, cx, cy, it, size)
        if cx > x and cx + w > x + max_w + 0.5:
            cx, cy = x, cy + h + row_gap
            m, w, h = chip(doc, cx, cy, it, size)
        out.append(m)
        cx += w + gap
    return "".join(out), cy + h


def top_strip(doc: Doc, W: float, tag: str, label: str = "", status: str = "", hue: str = "green",
              wide: bool = True, lamp_cls: str | None = "br") -> None:
    """The lettering along the top of a panel: model tag and name on the left, a lamp and a status on the right."""
    t = doc.t
    if lamp_cls == "br":
        breathe(doc)
    if wide:
        x0, yb, ts, ls = 38, 27, 12.5, 9.0
    else:
        x0, yb, ts, ls = 32, 25.5, 13.0, 10.0
    doc.add(doc.text(tag, x0, yb, ts, "bold", t["ink"], tracking=0.04))
    tw = kit.measure(tag, "bold", ts, 0.04)
    sw = kit.measure(status.upper(), "bold", ls, 0.09) if status else 0
    if label:
        room = W - x0 - tw - 9 - (sw + 30 + (36 if wide else 32) if status else x0)
        if kit.measure(label.upper(), "bold", ls, 0.09) <= room:
            doc.add(doc.label(label, x0 + tw + 9, yb - 0.5, ls, t["ink2"]))
    if status:
        xr = W - (36 if wide else 32)
        doc.add(doc.label(status, xr - sw, yb - 0.5, ls, t["ink"]))
        doc.add(kit.lamp(doc, xr - sw - (12 if wide else 13), yb - 3.6 - (0 if wide else 0.4), 3.6 if wide else 4.0, hue, cls=lamp_cls or ""))


def cmd_line(doc: Doc, x: float, y: float, w: float, text: str, size: float = 10.5, h: float = 24, hue: str = "amber") -> str:
    """A one-line display showing a shell command, top-left at (x, y)."""
    t = doc.t
    s = kit.fit("$ " + text, "mono", size, w - 20)
    return (kit.glass(doc, x, y, w, h, 5, shine=False)
            + doc.text("$", x + 10, y + h / 2 + s * 0.36, s, "mono", GLOW[hue])
            + doc.text(text, x + 10 + kit.measure("$ ", "mono", s), y + h / 2 + s * 0.36, s, "mono", t["lit"]))


# -- the frame of a tool panel -----------------------------------------------------------

def tool_status(d: dict) -> str:
    """What the lamp at the top right of a tool panel says."""
    if d.get("pypi"):
        return "PyPI " + data.live().get("pypi", {}).get(d["pypi"], data.PYPI[d["pypi"]])
    return d.get("status", "")


def tool_frame(theme: dict, wide: bool, key: str, wide_h: float = 208.0, inst_h: float = 180.0,
               split: float = 304.0) -> tuple[Doc, tuple[float, float, float, float]]:
    """The body of a tool panel with its name, what it does and its chips already drawn.

    Returns the document and the free area (x, y, width, height) where the tool's
    own instrument goes. Wide: the instrument sits to the right of the text and
    wide_h is the height of the whole body. Narrow: it sits below the text and
    inst_h is the height of the instrument area.
    """
    d = data.TOOLS[key]
    t = theme
    title = f"{d['name']}: {d['kind'].lower()}"
    if wide:
        W, HC = WIDE, wide_h
        doc = Doc(W, HC + 7, theme, title, d["alt"])
        doc.add(kit.frame(doc, W, HC, 16, inset=17))
        top_strip(doc, W, d["tag"], d["kind"], tool_status(d), d.get("status_hue", "green"), True)
        x0 = 38
        doc.add(doc.text(d["name"], x0 - 1.5, 77, 31, "bold", t["ink"], tracking=-0.012))
        nw = kit.measure(d["name"], "bold", 31, -0.012)
        doc.add(kit.arrow_ne(x0 + nw + 7, 58.5, 9, t["ink3"], 1.7))
        y = 99.0
        for ln in kit.wrap(d["blurb"], "sans", 11.5, split - x0 - 22):
            doc.add(doc.text(ln, x0, y, 11.5, "sans", t["ink2"]))
            y += 16
        m, bottom = chips(doc, x0, 0, d["chips"], split - x0 - 14)
        doc.add(g(m, ty=HC - 24 - bottom))
        return doc, (split, 44.0, W - split - 22.0, HC - 44.0 - 22.0)
    W = NARROW
    probe = Doc(W, 10, theme, "")
    lines = kit.wrap(d["blurb"], "sans", 13, W - 64)
    _, chips_h = chips(probe, 0, 0, d["chips"], W - 60, size=10)
    y_text = 96.0
    y_chips = y_text + (len(lines) - 1) * 18 + 16
    y_inst = y_chips + chips_h + 16
    HC = y_inst + inst_h + 16
    doc = Doc(W, HC + 7, theme, title, d["alt"])
    doc.add(kit.frame(doc, W, HC, 15, inset=15))
    top_strip(doc, W, d["tag"], d["kind"], tool_status(d), d.get("status_hue", "green"), False)
    x0 = 32
    doc.add(doc.text(d["name"], x0 - 1.5, 72, 32, "bold", t["ink"], tracking=-0.012))
    nw = kit.measure(d["name"], "bold", 32, -0.012)
    doc.add(kit.arrow_ne(x0 + nw + 8, 52.5, 10, t["ink3"], 1.9))
    for i, ln in enumerate(lines):
        doc.add(doc.text(ln, x0, y_text + i * 18, 13, "sans", t["ink2"]))
    m, _ = chips(doc, x0 - 2, y_chips, d["chips"], W - 60, size=10)
    doc.add(m)
    return doc, (14.0, y_inst, W - 28.0, inst_h)
