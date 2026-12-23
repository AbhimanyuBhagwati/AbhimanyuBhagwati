"""RAG in Rust: one tile per repository.

Each tile shows the one comparison its README leads with, as two bars on a
small display: what people usually do, and what this project does. Two tiles
stand side by side on the page, so a tile is half the column wide and leaves
a gutter on its inner side only. Every tile has the same height, taken from
the longest texts, so the rows line up.
"""
from __future__ import annotations

import math

from .. import data, kit
from ..kit import GLOW, Doc, f, g, rect

LOOP = 12.0      # seconds
T_OUT = 11.5     # when the bars let go, to start again
INDEX = {r["key"]: i for i, r in enumerate(data.RUST)}

# canvas width, gutter on the inner side, side padding, and the height of the digits
WIDE = {"W": 423, "gut": 5, "pad": 16, "digit": 16.0}
NARROW = {"W": 180, "gut": 4, "pad": 12, "digit": 15.0}


# -- words ---------------------------------------------------------------------------

def _val(row) -> str:
    """A row's value as it is written in a sentence: 61%, 3.7 s, 0.69."""
    _, text, unit, _ = row
    return text + (unit if unit in ("", "%") else " " + unit)


def _desc(r: dict) -> str:
    """The whole tile in words, for people who cannot see it."""
    a, b = r["rows"]
    first = a[0][0].upper() + a[0][1:]
    return f"{r['key']}. {r['what']} {first}: {_val(a)}; {b[0]}: {_val(b)} ({r['metric']}). {r['foot']}"


def _two_lines(name: str, size: float) -> list[str]:
    """Break a repository name after the hyphen that leaves the two lines most alike in length."""
    best = None
    for i, ch in enumerate(name):
        if ch == "-" and i + 1 < len(name):
            a, b = name[:i + 1], name[i + 1:]
            score = max(kit.measure(a, "bold", size, -0.01), kit.measure(b, "bold", size, -0.01))
            if best is None or score < best[0]:
                best = (score, a, b)
    return [best[1], best[2]] if best else [name]


def _most(lines_of) -> int:
    """The largest number of lines any tile needs for one of its texts."""
    return max(len(lines_of(r)) for r in data.RUST)


# -- motion ----------------------------------------------------------------------------

def _grow_css(doc: Doc, name: str, t0: float, t1: float) -> None:
    """A bar that grows from its left end between t0 and t1, then holds. Still and full without motion."""
    a, b, c = t0 / LOOP * 100, t1 / LOOP * 100, T_OUT / LOOP * 100
    doc.css(f"@keyframes {name}{{0%,{a:.2f}%{{transform:scaleX(0)}}{b:.2f}%,{c:.2f}%{{transform:scaleX(1)}}"
            f"100%{{transform:scaleX(0)}}}}"
            f".{name}{{animation:{name} {f(LOOP)}s cubic-bezier(.22,.7,.2,1) infinite}}")


def _land_css(doc: Doc, name: str, t_on: float, low: float = 0.55) -> None:
    """A number that waits dimmed until its bar arrives. Always readable; fully lit without motion."""
    a, c = t_on / LOOP * 100, T_OUT / LOOP * 100
    doc.css(f"@keyframes {name}{{0%,{a:.2f}%{{opacity:{low}}}{a + 1.5:.2f}%,{c:.2f}%{{opacity:1}}100%{{opacity:{low}}}}}"
            f".{name}{{animation:{name} {f(LOOP)}s linear infinite}}")


# -- parts -------------------------------------------------------------------------------

def _bar(x: float, y: float, track: float, frac: float, h: float, colour: str, cls: str, lit: bool) -> str:
    """A bar on its track, centred on y. The lit part is exactly frac of the track."""
    length = max(track * min(frac, 1.0), 0.0)
    rr = min(h / 2, length / 2)
    inner = rect(0, -h / 2, length, h, rr, colour)
    if lit and length > 2 * rr + 1:
        inner += rect(rr, -h / 2 + 1.1, length - 2 * rr, 1.3, 0.65, "#ffffff", opacity=0.38)
    return (rect(x, y - h / 2, track, h, h / 2, "#ffffff", opacity=0.075)
            + f'<g transform="translate({f(x)} {f(y)})"><g class="{cls}">{inner}</g></g>')


def _unit_w(unit: str, h: float) -> float:
    return kit.measure(unit, "bold", h * 0.74) + h * 0.2 if unit else 0.0


def _value_col(h: float) -> float:
    """Room for the widest value on any tile, so the bars end at the same place on all of them."""
    return max(kit.seg7_width(row[1], h) + _unit_w(row[2], h) for r in data.RUST for row in r["rows"])


def _value(doc: Doc, text: str, unit: str, xr: float, yb: float, h: float, hue: str, unit_w: float,
           cls: str, dim: bool) -> str:
    """Seven-segment digits whose right edge is unit_w left of xr, then the unit. yb is the foot of the digits."""
    parts = [kit.seg7(doc, text, xr - unit_w, yb - h, h, hue, anchor="end")]
    if unit:
        parts.append(doc.text(unit, xr - unit_w + h * 0.2, yb - 0.2, h * 0.74, "bold", GLOW[hue]))
    inner = g(*parts, cls=cls)
    return g(inner, extra='opacity="0.72"') if dim else inner


def _rows(doc: Doc, r: dict):
    """The two rows as (label, text, unit, fraction of the track, colour, hue, lit, bar class, value class)."""
    base_col = kit.mix(doc.t["lit"], "#000000", 0.5)
    good = r["good"]
    _grow_css(doc, "b0", 0.5, 1.5)
    _grow_css(doc, "b1", 1.75, 2.95)
    _land_css(doc, "v0", 1.3)
    _land_css(doc, "v1", 2.75)
    (l0, t0, u0, n0), (l1, t1, u1, n1) = r["rows"]
    return [(l0, t0, u0, n0 / r["scale"], base_col, "white", False, "b0", "v0"),
            (l1, t1, u1, n1 / r["scale"], GLOW[good], good, True, "b1", "v1")]


# -- the tile ---------------------------------------------------------------------------

def build(theme: dict, wide: bool, key: str) -> Doc:
    r = data.RUST[INDEX[key]]
    left = INDEX[key] % 2 == 0
    return _wide(theme, r, left) if wide else _narrow(theme, r, left)


def _wide(theme: dict, r: dict, left: bool) -> Doc:
    W, GUT, pad, H = WIDE["W"], WIDE["gut"], WIDE["pad"], WIDE["digit"]
    ax, aw = (0 if left else GUT), W - GUT
    text_w = aw - 2 * pad

    def what_lines(d):
        return kit.wrap(d["what"], "sans", 11, text_w)

    def foot_lines(d):
        return kit.wrap(d["foot"], "sans", 9.5, text_w)

    n_what, n_foot = _most(what_lines), _most(foot_lines)
    gy, gh = 51 + (n_what - 1) * 15 + 11, 73.0
    y_foot = gy + gh + 17.5
    HC = math.ceil(y_foot + (n_foot - 1) * 12.5 + 12.5)

    t = theme
    doc = Doc(W, HC + 7, theme, r["key"], _desc(r))
    add = doc.add
    add(kit.chassis(doc, ax, 0, aw, HC, 12))
    x0, xr = ax + pad, ax + aw - pad

    # name, and on the right the model tag with the "opens elsewhere" arrow
    add(doc.text(r["key"], x0 - 0.8, 32, 17, "bold", t["ink"], tracking=-0.01))
    add(kit.arrow_ne(xr - 8.5, 19.5, 8.5, t["ink3"], 1.6))
    add(doc.text(r["tag"], xr - 16, 28, 10, "bold", t["ink3"], "end", tracking=0.06))

    for i, ln in enumerate(what_lines(r)):
        add(doc.text(ln, x0, 51 + i * 15, 11, "sans", t["ink2"]))

    # the display
    gx, gw = ax + 12, aw - 24
    add(kit.glass(doc, gx, gy, gw, gh, 8))
    px, pr = gx + 14, gx + gw - 14
    add(doc.text(r["metric"].upper(), px, gy + 18, 9, "sans", t["lit2"], tracking=0.09))
    label_w = max(kit.measure(row[0], "sans", 10) for d in data.RUST for row in d["rows"])
    uw = max(_unit_w(row[2], H) for row in r["rows"])
    tx = px + label_w + 10
    track = pr - _value_col(H) - 10 - tx
    for i, (label, text, unit, frac, colour, hue, lit, bcls, vcls) in enumerate(_rows(doc, r)):
        y = gy + 37.5 + i * 21
        add(doc.text(label, px, y + 3.5, 10, "sans", t["lit"] if lit else t["lit2"]))
        add(_bar(tx, y, track, frac, 7.5, colour, bcls, lit))
        add(_value(doc, text, unit, pr, y + H / 2, H, hue, uw, vcls, dim=not lit))

    for i, ln in enumerate(foot_lines(r)):
        add(doc.text(ln, x0, y_foot + i * 12.5, 9.5, "sans", t["ink2"]))
    return doc


def _narrow(theme: dict, r: dict, left: bool) -> Doc:
    W, GUT, pad, H = NARROW["W"], NARROW["gut"], NARROW["pad"], NARROW["digit"]
    ax, aw = (0 if left else GUT), W - GUT
    gx, gw = ax + 8, aw - 16
    px, pr = gx + 10, gx + gw - 10

    def name_lines(d):
        return _two_lines(d["key"], 15)

    def metric_lines(d):
        return kit.wrap(d["metric"], "sans", 11, pr - px)

    n_name, n_metric = _most(name_lines), _most(metric_lines)
    gy = 42 + (n_name - 1) * 17 + 11
    y_rows = gy + 17.5 + (n_metric - 1) * 13.5 + 20
    ROW = 33.0                                    # from one row's label to the next
    gh = y_rows - gy + ROW + 20 + 7.5
    HC = math.ceil(gy + gh + 10)

    t = theme
    doc = Doc(W, HC + 7, theme, r["key"], _desc(r))
    add = doc.add
    add(kit.chassis(doc, ax, 0, aw, HC, 12))
    x0, xr = ax + pad, ax + aw - pad

    add(doc.text(r["tag"], x0, 22, 10.5, "bold", t["ink3"], tracking=0.06))
    add(kit.arrow_ne(xr - 9, 12.5, 9, t["ink3"], 1.7))
    for i, ln in enumerate(name_lines(r)):
        add(doc.text(ln, x0 - 0.6, 42 + i * 17, 15, "bold", t["ink"], tracking=-0.01))

    add(kit.glass(doc, gx, gy, gw, gh, 8))
    for i, ln in enumerate(metric_lines(r)):
        add(doc.text(ln, px, gy + 17.5 + i * 13.5, 11, "sans", t["lit2"]))
    uw = max(_unit_w(row[2], H) for row in r["rows"])
    track = pr - _value_col(H) - 7 - px
    for i, (label, text, unit, frac, colour, hue, lit, bcls, vcls) in enumerate(_rows(doc, r)):
        y = y_rows + i * ROW
        add(doc.text(label, px, y, 10.5, "sans", t["lit"] if lit else t["lit2"]))
        add(_bar(px, y + 12.5, track, frac, 8, colour, bcls, lit))
        add(_value(doc, text, unit, pr, y + 20, H, hue, uw, vcls, dim=not lit))
    return doc
