"""More builds: one small tile per side project.

Each tile has a readout with one figure from that project's README, the
project's name, and what it is. Two tiles stand side by side on the page, so a
tile is half the column wide and leaves a gutter on its inner side only. Every
tile has the same height, taken from the longest texts, so the rows line up.
"""
from __future__ import annotations

import math

from .. import data, kit, parts
from ..kit import GLOW, Doc

INDEX = {b["key"]: i for i, b in enumerate(data.BUILDS)}
DIGIT_H = 24.0


def _desc(b: dict) -> str:
    """The whole tile in words, for people who cannot see it."""
    value, unit = b["value"], b["unit"]
    cap = b["cap"][0].upper() + b["cap"][1:]
    if value.lower() in b["cap"].lower():          # the caption already says it (4b: MedGemma 1.5 4B)
        return f"{b['key']}. {b['what']} {cap}."
    if value[0].isdigit() and "-" in value:
        value = value.replace("-", " to ")          # a range, said in words: 15 to 35 ms
    figure = value + (unit if unit == "%" else (" " + unit if unit else ""))
    return f"{b['key']}. {b['what']} {cap}: {figure}."


def _readout(doc: Doc, x: float, y: float, w: float, h: float, b: dict, word_size: float) -> str:
    """A display window with the figure in seven-segment digits, centred, and its unit beside it."""
    hue, value, unit = b["hue"], b["value"], b["unit"]
    H = DIGIT_H
    if unit == "%":
        us, gap = H * 0.74, H * 0.2
    else:
        us, gap = word_size, H * 0.26
    uw = kit.measure(unit, "bold", us) if unit else 0.0
    # digits a little smaller if this figure would not fit the window at full height
    full = kit.seg7_width(value, H) + (gap + uw if unit else 0.0)
    H = H * min(1.0, (w - 16) / full)
    dw = kit.seg7_width(value, H)
    total = dw + (gap + uw if unit else 0.0)
    x0 = x + (w - total) / 2
    dy = y + (h - H) / 2
    out = [kit.glass(doc, x, y, w, h, 7), kit.seg7(doc, value, x0, dy, H, hue)]
    if unit:
        out.append(doc.text(unit, x0 + dw + gap, dy + H - 0.4, us, "bold", GLOW[hue]))
    return "".join(out)


def _fit_lines(text: str, size: float, width: float, most: int) -> list[str]:
    """The text wrapped to at most `most` lines. If it is longer, whole sentences are left off from the end."""
    sentences = [s.strip() for s in text.replace(". ", ".\n").split("\n") if s.strip()]
    while True:
        lines = kit.wrap(" ".join(sentences), "sans", size, width)
        if len(lines) <= most or len(sentences) == 1:
            return lines[:most]
        sentences.pop()


def _most(lines_of) -> int:
    """The largest number of lines any tile needs for one of its texts."""
    return max(len(lines_of(b)) for b in data.BUILDS)


def build(theme: dict, wide: bool, key: str) -> Doc:
    b = data.BUILDS[INDEX[key]]
    left = INDEX[key] % 2 == 0
    return _wide(theme, b, left) if wide else _narrow(theme, b, left)


def _wide(theme: dict, b: dict, left: bool) -> Doc:
    W, GUT = 423, 5
    ax, aw = (0 if left else GUT), W - GUT
    rx, ry, rw, rh = ax + 12, 12, 130, 50
    x0, xr = ax + 158, ax + aw - 16

    def cap_lines(d):
        return kit.wrap(d["cap"], "sans", 9.5, rw - 2)

    def what_lines(d):
        return _fit_lines(d["what"], 11, xr - x0, 3)

    HC = math.ceil(max(ry + rh + 14.5 + (_most(cap_lines) - 1) * 12 + 15,
                       49.5 + (_most(what_lines) - 1) * 15 + 16))

    t = theme
    doc = Doc(W, HC + 7, theme, b["key"], _desc(b))
    add = doc.add
    add(kit.chassis(doc, ax, 0, aw, HC, 12))

    # the figure, with what it measures printed under the window
    add(_readout(doc, rx, ry, rw, rh, b, 11.5))
    for i, ln in enumerate(cap_lines(b)):
        add(doc.text(ln, rx + 1, ry + rh + 14.5 + i * 12, 9.5, "sans", t["ink2"]))

    # name and what it is
    add(kit.lamp(doc, x0 + 3.6, 24.4, 3.3, b["hue"], cls=parts.breathe(doc)))
    add(doc.text(b["key"], x0 + 13, 29.5, 15, "bold", t["ink"], tracking=-0.008))
    add(kit.arrow_ne(xr - 8.5, 17.5, 8.5, t["ink3"], 1.6))
    for i, ln in enumerate(what_lines(b)):
        add(doc.text(ln, x0, 49.5 + i * 15, 11, "sans", t["ink2"]))
    return doc


def _narrow(theme: dict, b: dict, left: bool) -> Doc:
    W, GUT = 180, 4
    ax, aw = (0 if left else GUT), W - GUT
    rx, ry, rw, rh = ax + 8, 8, aw - 16, 50
    x0, xr = ax + 12, ax + aw - 12

    def cap_lines(d):
        return kit.wrap(d["cap"], "sans", 10.5, xr - x0 - 13)

    def what_lines(d):
        return _fit_lines(d["what"], 12.5, xr - x0, 4)

    y_cap = ry + rh + 16
    y_name = y_cap + (_most(cap_lines) - 1) * 13 + 23
    y_what = y_name + 18.5
    HC = math.ceil(y_what + (_most(what_lines) - 1) * 16.2 + 13)

    t = theme
    doc = Doc(W, HC + 7, theme, b["key"], _desc(b))
    add = doc.add
    add(kit.chassis(doc, ax, 0, aw, HC, 12))

    add(_readout(doc, rx, ry, rw, rh, b, 12.5))
    add(kit.lamp(doc, x0 + 3.2, y_cap - 3.8, 3.4, b["hue"], cls=parts.breathe(doc)))
    for i, ln in enumerate(cap_lines(b)):
        add(doc.text(ln, x0 + 13, y_cap + i * 13, 10.5, "sans", t["ink2"]))

    name_size = kit.fit(b["key"], "bold", 13, xr - x0 - 15, -0.008)
    add(doc.text(b["key"], x0 - 0.5, y_name, name_size, "bold", t["ink"], tracking=-0.008))
    add(kit.arrow_ne(xr - 8.5, y_name - 10, 8.5, t["ink3"], 1.7))
    for i, ln in enumerate(what_lines(b)):
        add(doc.text(ln, x0, y_what + i * 16.2, 12.5, "sans", t["ink2"]))
    return doc
