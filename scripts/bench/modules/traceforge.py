"""TraceForge panel: a tape deck.

A run is recorded once as a trace. Every other mode plays that recording back,
so the red REC lamp burns only for RUN and the green FROM TRACE lamp for the
other five. The six keys step through the modes, two seconds each, and the
display shows the command of the mode that is lit.
"""
from __future__ import annotations

import math

from .. import data, kit, parts
from ..kit import GLOW, Doc, circle, f, g, line, path, rect

LOOP = 12.0
STEP = 2.0

# The transport sits behind glass, so its metal and tape are the same in both themes.
ALU_A, ALU_B, ALU_C, ALU_EDGE = "#F3F2ED", "#CDCBC4", "#8F8D86", "#4E4C47"
TAPE_A, TAPE_B, TAPE_LINE, TAPE_HI = "#2E1E12", "#6B482A", "#946A40", "#F0C590"

# Supply and take-up reel: how full each is (share of the reel radius) and the
# seconds per turn. The same tape speed at both needs period in step with radius.
PACK = (0.825, 0.55)
TURN = (6.0, 4.0)


def _sheen(doc: Doc, x: float, y: float, w: float, h: float, r: float) -> str:
    """The reflection on a glass window, drawn over what is behind the glass."""
    cid = doc.uid("k")
    doc.define(f'<clipPath id="{cid}"><rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(r)}"/></clipPath>')
    sheen = doc.lgrad(0, 0, 1, 1, (0, "#ffffff", 0.075), (0.45, "#ffffff", 0.0))
    cut = min(w * 0.62, h * 2.4)
    return f'<path clip-path="url(#{cid})" d="M{f(x)} {f(y)}h{f(cut)}l{f(-h * 0.62)} {f(h)}H{f(x)}z" fill="{sheen}"/>'


def _sector(r1: float, r2: float, a0: float, a1: float) -> str:
    """A window in a reel flange: the part of a ring between two angles."""
    c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
    return (f"M{f(r2 * c0)} {f(r2 * s0)}A{f(r2)} {f(r2)} 0 0 1 {f(r2 * c1)} {f(r2 * s1)}"
            f"L{f(r1 * c1)} {f(r1 * s1)}A{f(r1)} {f(r1)} 0 0 0 {f(r1 * c0)} {f(r1 * s0)}z")


def _reel(doc: Doc, cx: float, cy: float, R: float, pack: float, cls: str, turn: float) -> str:
    """One reel. The wound tape is round, so only the flange and the hub turn."""
    wound = doc.rgrad((0, TAPE_A), (0.6, TAPE_A), (1, TAPE_B))
    out = [circle(cx, cy, pack, wound, "#000000", 0.5)]
    for k in (0.66, 0.8, 0.92):
        out.append(circle(cx, cy, pack * k, "none", "#ffffff", 0.5, opacity=0.06))
    d = f"M{f(R)} 0A{f(R)} {f(R)} 0 1 0 {f(-R)} 0A{f(R)} {f(R)} 0 1 0 {f(R)} 0z"
    half = math.radians(41)
    spokes = []
    for k in range(3):
        mid = math.radians(-90 + 120 * k)
        d += _sector(R * 0.37, R * 0.86, mid - half, mid + half)
        a = mid + math.radians(60)
        spokes.append(line(math.cos(a) * R * 0.065, math.sin(a) * R * 0.065, math.cos(a) * R * 0.15, math.sin(a) * R * 0.15,
                           ALU_A, 1.7, cap="round"))
    flange = doc.rgrad((0, ALU_A), (0.62, ALU_B), (1, ALU_C))
    hub = doc.rgrad((0, "#3A3B3E"), (1, "#141516"), cx=0.4, cy=0.34, r=0.7)
    turning = g(path(d, flange, ALU_EDGE, 0.5, extra='fill-rule="evenodd"'),
                circle(0, 0, R * 0.94, "none", "#000000", 0.5, opacity=0.16),
                circle(0, 0, R * 0.22, hub, "#000000", 0.5),
                "".join(spokes), circle(0, 0, R * 0.05, ALU_B), cls=cls)
    out.append(f'<g transform="translate({f(cx)} {f(cy)}) rotate({f(turn)})">{turning}</g>')
    shine = doc.lgrad(0, 0, 1, 1, (0, "#ffffff", 0.3), (0.5, "#ffffff", 0.0), (1, "#000000", 0.16))
    out.append(circle(cx, cy, R, shine))
    return "".join(out)


def _touch(c1, r1, c2, r2, left: bool):
    """Where a straight run of tape touches two round things that it passes on the same side."""
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    base, beta = math.atan2(dy, dx), math.acos((r1 - r2) / math.hypot(dx, dy))
    n = (0.0, 0.0)
    for sign in (1, -1):
        n = (math.cos(base + sign * beta), math.sin(base + sign * beta))
        if (n[0] < 0) == left:
            break
    return (c1[0] + r1 * n[0], c1[1] + r1 * n[1]), (c2[0] + r2 * n[0], c2[1] + r2 * n[1])


def _transport(doc: Doc, gx: float, gy: float, gw: float, gh: float, R: float, inset: float, drop: float) -> str:
    """The tape window: two reels, the tape between them, two guide rollers and the head."""
    doc.css("@keyframes tfs{to{transform:rotate(-360deg)}}"
            f".ra{{animation:tfs {f(TURN[0])}s linear infinite}}.rb{{animation:tfs {f(TURN[1])}s linear infinite}}")
    speed = 2 * math.pi * R * PACK[0] / TURN[0]          # units of tape per second
    doc.css(f"@keyframes tfm{{to{{stroke-dashoffset:-14}}}}.tm{{stroke-dasharray:1.6 12.4;animation:tfm {14 / speed:.3f}s linear infinite}}")
    c1, c2 = (gx + inset, gy + drop), (gx + gw - inset, gy + drop)
    p1, p2 = R * PACK[0], R * PACK[1]
    rr = 5.6
    ty = gy + gh - 14.0                                   # the straight run past the head
    left, right = (gx + 21.0, ty - rr), (gx + gw - 21.0, ty - rr)
    t1, t2 = _touch(c1, p1, left, rr, True)
    t3, t4 = _touch(right, rr, c2, p2, False)
    d = (f"M{f(t1[0])} {f(t1[1])}L{f(t2[0])} {f(t2[1])}A{f(rr)} {f(rr)} 0 0 0 {f(left[0])} {f(ty)}"
         f"H{f(right[0])}A{f(rr)} {f(rr)} 0 0 0 {f(t3[0])} {f(t3[1])}L{f(t4[0])} {f(t4[1])}")
    out = [kit.glass(doc, gx, gy, gw, gh, 9, shine=False)]
    # head, above the tape, in the middle
    hx = gx + gw / 2
    metal = doc.vgrad((0, ALU_A), (1, ALU_C))
    out.append(rect(hx - 15, ty - 18.5, 30, 17.5, 3.5, metal, ALU_EDGE, 0.5))
    out.append(rect(hx - 6, ty - 8, 12, 7, 1.5, "#26272A"))
    out.append(line(hx, ty - 7, hx, ty - 1.4, ALU_B, 0.9))
    for sx in (-10.5, 10.5):
        out.append(circle(hx + sx, ty - 13.5, 1.3, "#5F5D58"))
    # rollers
    knurl = doc.rgrad((0, ALU_A), (0.7, ALU_B), (1, ALU_C), cx=0.38, cy=0.32, r=0.75)
    for c in (left, right):
        out.append(circle(c[0], c[1], rr - 0.85, knurl, ALU_EDGE, 0.5) + circle(c[0], c[1], 1.2, "#2A2B2D"))
    # The tape runs between the two flanges of a reel, so it is drawn first and the
    # flanges cover it, except where their windows pass.
    out.append(path(d, stroke=TAPE_LINE, sw=1.7, cap="round", join="round"))
    out.append(path(d, stroke=TAPE_HI, sw=1.7, cap="round", cls="tm mo"))
    out.append(_reel(doc, c1[0], c1[1], R, p1, "ra", 0))
    out.append(_reel(doc, c2[0], c2[1], R, p2, "rb", 38))
    return "".join(out)


def _lamp_css(doc: Doc) -> None:
    """REC burns, with two short dips, while RUN is lit; FROM TRACE burns for the other five modes."""
    a, b, c, e = (100 * v / LOOP for v in (0.7, 1.0, 1.7, STEP))
    doc.css(f"@keyframes tfr{{0%{{opacity:1}}{a:.2f}%{{opacity:.3}}{b:.2f}%{{opacity:1}}{c:.2f}%{{opacity:.3}}"
            f"{e:.2f}%,100%{{opacity:0}}}}.rec{{opacity:1;animation:tfr {f(LOOP)}s steps(1,end) infinite}}")
    parts.show_css(doc, "trc", STEP, LOOP, LOOP)


def _status_lamp(doc: Doc, x: float, y: float, r: float, hue: str, cls: str) -> str:
    return kit.lamp(doc, x, y, r, hue, on=False) + g(kit.lamp(doc, x, y, r, hue), cls=cls)


def _modes(doc: Doc) -> list[dict]:
    modes = data.TOOLS["traceforge"]["modes"]
    for i in range(len(modes)):
        parts.show_css(doc, f"m{i}", i * STEP, (i + 1) * STEP, LOOP, base=(i == 0))
    return modes


def _hue(mode: dict) -> str:
    return "red" if mode.get("rec") else "green"


def _bed(kh: float, pad: float, gap: float) -> float:
    """Height of the key bed: two rows of keys, and room below for the travel of a key."""
    return pad + kh + gap + kh + pad + 2.5


def _keys(doc: Doc, modes: list[dict], bx: float, by: float, bw: float, kh: float, pad: float, gap: float,
          size: float, lamp_r: float) -> tuple[str, float]:
    """The key bed: six keys in two rows. Returns (markup, height of the bed)."""
    t = doc.t
    light = t["name"] == "light"
    kw = (bw - 2 * pad - 2 * gap) / 3
    bh = _bed(kh, pad, gap)
    out = [kit.well(doc, bx, by, bw, bh, 8)]
    for i, m in enumerate(modes):
        kx = bx + pad + (i % 3) * (kw + gap)
        ky = by + pad + (i // 3) * (kh + gap)
        hue = _hue(m)
        lx, ly = kx + 5 + lamp_r * 2.6, ky + kh / 2
        out.append(kit.key(doc, kx, ky, kw, kh, 6))
        out.append(kit.lamp(doc, lx, ly, lamp_r, hue, on=False))
        out.append(doc.label(m["label"], lx + lamp_r * 3.2, ky + kh / 2 + size * 0.36, size, t["ink"]))
        out.append(g(rect(kx + 0.5, ky + 0.5, kw - 1, kh - 1, 6, GLOW[hue], opacity=0.13 if light else 0.2),
                     kit.lamp(doc, lx, ly, lamp_r, hue), cls=f"m{i}"))
    return "".join(out), bh


def _steps(doc: Doc, modes: list[dict], xr: float, y: float, pitch: float, r: float) -> str:
    """Six dots at the right of the display; the one for the current mode is lit."""
    t = doc.t
    n = len(modes)
    out = []
    for i in range(n):
        cx = xr - (n - 1 - i) * pitch
        out.append(circle(cx, y, r, t["lit3"], opacity=0.55))
        out.append(circle(cx, y, r + 0.3, GLOW["amber"], cls=f"m{i}"))
    return "".join(out)


def build(theme: dict, wide: bool) -> Doc:
    return _wide(theme) if wide else _narrow(theme)


# -- wide ------------------------------------------------------------------------

def _wide(theme: dict) -> Doc:
    doc, (x, y, w, h) = parts.tool_frame(theme, True, "traceforge")
    t = theme
    add = doc.add
    modes = _modes(doc)
    _lamp_css(doc)

    # tape window
    gw = 200.0
    add(_transport(doc, x, y, gw, h, R=40, inset=52, drop=53))
    add(_sheen(doc, x, y, gw, h, 9))

    # display: the command of the mode that is lit, and what it does
    rx, rw = x + gw + 12, w - gw - 12
    dh = 46.0
    add(kit.glass(doc, rx, y, rw, dh, 7, shine=False))
    size = min(kit.fit("$ " + m["cmd"], "mono", 11.5, rw - 28) for m in modes)
    lead = kit.measure("$ ", "mono", size)
    for i, m in enumerate(modes):
        add(g(doc.text("$", rx + 14, y + 19.5, size, "mono", GLOW["amber"]),
              doc.text(m["cmd"], rx + 14 + lead, y + 19.5, size, "mono", t["lit"]),
              doc.text(m["does"], rx + 14, y + 36, 11, "sans", t["lit2"]), cls=f"m{i}"))
    add(_steps(doc, modes, rx + rw - 15, y + 32.5, 6.5, 1.5))
    add(_sheen(doc, rx, y, rw, dh, 7))

    # name of the deck, and the two lamps
    ly = y + dh + 18.5
    add(doc.label("Trace deck", rx + 2, ly, 9, t["ink"]))
    xr = rx + rw - 2
    for lab, hue, cls in (("From trace", "green", "trc"), ("Rec", "red", "rec")):
        lw = kit.measure(lab.upper(), "bold", 9, 0.09)
        add(doc.label(lab, xr - lw, ly, 9, t["ink"]))
        add(_status_lamp(doc, xr - lw - 9.5, ly - 3.3, 3.3, hue, cls))
        xr -= lw + 9.5 + 18

    # keys: the bed ends level with the tape window
    kh, pad, gap = 23.0, 6.5, 5.5
    m, _ = _keys(doc, modes, rx, y + h - _bed(kh, pad, gap), rw, kh=kh, pad=pad, gap=gap, size=9, lamp_r=2.6)
    add(m)
    return doc


# -- narrow ----------------------------------------------------------------------

def _narrow(theme: dict) -> Doc:
    gh, kh, dh = 104.0, 28.0, 58.0
    pad, gap = 7.0, 6.5
    bed_h = _bed(kh, pad, gap)
    doc, (x, y, w, h) = parts.tool_frame(theme, False, "traceforge", inst_h=gh + 12 + bed_h + 12 + dh)
    t = theme
    add = doc.add
    modes = _modes(doc)
    _lamp_css(doc)

    # tape window, with the two lamps between the reels
    add(_transport(doc, x, y, w, gh, R=36, inset=64, drop=47))
    mid = x + w / 2
    rows = (("Rec", "red", "rec", y + 27), ("From trace", "green", "trc", y + 48))
    widest = max(kit.measure(lab.upper(), "bold", 10, 0.09) for lab, *_ in rows)
    lx = mid - (widest + 14) / 2
    for lab, hue, cls, cy in rows:
        add(_status_lamp(doc, lx + 4, cy, 3.8, hue, cls))
        add(doc.label(lab, lx + 14, cy + 3.6, 10, t["lit2"]))
    add(_sheen(doc, x, y, w, gh, 9))

    # keys
    by = y + gh + 12
    m, _ = _keys(doc, modes, x, by, w, kh=kh, pad=pad, gap=gap, size=10, lamp_r=2.9)
    add(m)

    # display
    dy = by + bed_h + 12
    add(kit.glass(doc, x, dy, w, dh, 8, shine=False))
    size = min(kit.fit("$ " + md["cmd"], "mono", 12, w - 30, floor=10) for md in modes)
    lead = kit.measure("$ ", "mono", size)
    for i, md in enumerate(modes):
        add(g(doc.text("$", x + 15, dy + 23.5, size, "mono", GLOW["amber"]),
              doc.text(md["cmd"], x + 15 + lead, dy + 23.5, size, "mono", t["lit"]),
              doc.text(md["does"], x + 15, dy + 44, 12.5, "sans", t["lit2"]), cls=f"m{i}"))
    add(_steps(doc, modes, x + w - 16, dy + 40, 7.5, 1.8))
    add(_sheen(doc, x, dy, w, dh, 8))
    return doc
