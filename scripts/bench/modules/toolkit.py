"""Toolkit: the Skills section of my CV as rows of key-caps, one row per group.

The items are lettered exactly as data.TOOLKIT has them. Each key stands on a
base in its group's colour, and the group's lamp is the same colour.
"""
from __future__ import annotations

from .. import data, kit, parts
from ..kit import GLOW, Doc, f, g, rect

LOOP = 8.0   # seconds; the four group lamps glow in turn


def _desc() -> str:
    return "Toolkit, the Skills section of my CV. " + " ".join(
        f"{grp['name']}: {', '.join(grp['items'])}." for grp in data.TOOLKIT)


def _flow(items: list[str], width: float, size: float, pad: float, gap: float) -> list[list[tuple[str, float, float]]]:
    """Lay key-caps out in rows no wider than `width`. Returns rows of (text, x, key width)."""
    rows, cur, cx = [], [], 0.0
    for it in items:
        w = kit.measure(it, "sans", size) + 2 * pad
        if cur and cx + w > width + 0.01:
            rows.append(cur)
            cur, cx = [], 0.0
        cur.append((it, cx, w))
        cx += w + gap
    rows.append(cur)
    return rows


def _even(items: list[str], width: float, size: float, pad: float, gap: float) -> list[list[tuple[str, float, float]]]:
    """The same number of rows as _flow gives, but of about equal length, so a group
    never ends in a row with one lonely key."""
    rows = _flow(items, width, size, pad, gap)
    if len(rows) < 2:
        return rows
    lo, hi = 0.0, width
    for _ in range(16):
        mid = (lo + hi) / 2
        if len(_flow(items, mid, size, pad, gap)) <= len(rows):
            hi = mid
        else:
            lo = mid
    return _flow(items, hi, size, pad, gap)


def _cap(doc: Doc, x: float, y: float, w: float, h: float, hue: str, text: str, size: float) -> str:
    """A key-cap with its top-left at (x, y): a body-coloured top on a base in the group's colour."""
    t = doc.t
    light = t["name"] == "light"
    r = min(6.5, h / 3)
    col = GLOW[hue]
    top = doc.vgrad((0, t["key_a"]), (1, t["key_b"]))
    base = doc.vgrad((0, kit.mix(col, "#000000", 0.05 if light else 0.12)), (1, kit.mix(col, "#000000", 0.2 if light else 0.34)))
    drop = 2.8
    return (rect(x + 0.4, y + drop + 1.4, w - 0.8, h, r, "#000000", opacity=0.16 if light else 0.55)
            + rect(x, y + drop, w, h, r, base)
            + rect(x + 0.5, y + 0.5, w - 1, h - 1, r, top, t["key_edge"])
            + kit.path(f"M{f(x + r)} {f(y + 1.6)}H{f(x + w - r)}", stroke=t["hi"], sw=1, opacity=0.8 if light else 0.5, cap="round")
            + doc.text(text, x + w / 2, y + h / 2 + size * 0.355, size, "sans", t["ink"], "middle"))


def _lamp(doc: Doc, x: float, y: float, r: float, hue: str, i: int) -> str:
    """A group's lamp: always lit, and in its turn it glows wider for a moment."""
    name = f"tl{i}"
    parts.flash_css(doc, name, [i * LOOP / len(data.TOOLKIT) + 0.3], LOOP, hold=0.7)
    col = GLOW[hue]
    halo = doc.rgrad((0, col, 0.6), (0.4, col, 0.2), (1, col, 0))
    return kit.lamp(doc, x, y, r, hue) + kit.circle(x, y, r * 4.4, halo, cls=name + " mo")


def build(theme: dict, wide: bool) -> Doc:
    return _wide(theme) if wide else _narrow(theme)


# -- wide ------------------------------------------------------------------------

def _wide(theme: dict) -> Doc:
    W = parts.WIDE
    t = theme
    light = t["name"] == "light"
    size, pad, gap, kh, pitch = 11.0, 8.0, 6.0, 21.0, 27.0
    wx, wy, ww = 22.0, 42.0, W - 44.0
    lab_x, lab_w = wx + 30, 88.0
    x0, x1 = wx + 130, wx + ww - 14
    vpad = 10.0

    groups, y = [], wy
    for grp in data.TOOLKIT:
        rows = _even(grp["items"], x1 - x0, size, pad, gap)
        h = vpad + len(rows) * pitch - (pitch - kh) + 3 + vpad
        groups.append((grp, rows, y, h))
        y += h
    wh = y - wy
    HC = round(wy + wh + 20)

    doc = Doc(W, HC + 7, theme, "Toolkit", _desc())
    add = doc.add
    add(kit.frame(doc, W, HC, 16, inset=17))
    parts.top_strip(doc, W, "TK-6", "Skills", wide=True)
    note = "from my CV"
    add(doc.label(note, W - 36 - kit.measure(note.upper(), "sans", 9, 0.06), 26.5, 9, t["ink2"], font="sans", tracking=0.06))

    add(kit.well(doc, wx, wy, ww, wh, 10))
    for i, (grp, rows, gy, h) in enumerate(groups):
        if i:
            add(kit.line(wx + 12, gy, wx + ww - 12, gy, "#000000" if light else "#ffffff", 1, opacity=0.1 if light else 0.07))
        # the lamp and the group's name, level with the first row of keys
        cy = gy + vpad + kh / 2
        add(_lamp(doc, wx + 18, cy, 3.6, grp["hue"], i))
        for j, ln in enumerate(kit.wrap(grp["name"].upper(), "bold", 9.5, lab_w, 0.09)):
            add(doc.text(ln, lab_x, cy + 3.4 + j * 13, 9.5, "bold", t["ink"], tracking=0.09))
        for r, row in enumerate(rows):
            for text, kx, kw in row:
                add(_cap(doc, x0 + kx, gy + vpad + r * pitch, kw, kh, grp["hue"], text, size))
    return doc


# -- narrow ----------------------------------------------------------------------

def _narrow(theme: dict) -> Doc:
    W = parts.NARROW
    t = theme
    size, pad, gap, kh, pitch = 12.5, 9.0, 6.0, 24.0, 30.0
    wx, ww = 14.0, W - 28.0
    x0, x1 = wx + 10, wx + ww - 10
    head, vpad = 31.0, 12.0

    groups, y = [], 40.0
    for grp in data.TOOLKIT:
        rows = _even(grp["items"], x1 - x0, size, pad, gap)
        h = head + len(rows) * pitch - (pitch - kh) + 3 + vpad
        groups.append((grp, rows, y, h))
        y += h + 7
    HC = round(y - 7 + 16)

    doc = Doc(W, HC + 7, theme, "Toolkit", _desc())
    add = doc.add
    add(kit.frame(doc, W, HC, 15, inset=15))
    parts.top_strip(doc, W, "TK-6", "Skills", wide=False)
    note = "from my CV"
    add(doc.label(note, W - 32 - kit.measure(note.upper(), "sans", 10, 0.06), 25, 10, t["ink2"], font="sans", tracking=0.06))

    for i, (grp, rows, gy, h) in enumerate(groups):
        add(kit.well(doc, wx, gy, ww, h, 9))
        add(_lamp(doc, wx + 17, gy + 16.5, 3.8, grp["hue"], i))
        add(doc.label(grp["name"], wx + 28, gy + 20.4, 10.5, t["ink"], tracking=0.08))
        for r, row in enumerate(rows):
            for text, kx, kw in row:
                add(_cap(doc, x0 + kx, gy + head + r * pitch, kw, kh, grp["hue"], text, size))
    return doc
