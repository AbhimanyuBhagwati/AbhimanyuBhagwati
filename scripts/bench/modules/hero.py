"""The main console: name display, four field results, and a patch bay that
shows how one request moves through the agent systems I build."""
from __future__ import annotations

from .. import kit
from ..kit import GLOW, Doc, f, g, rect
from .. import data
from ..parts import flash_css as _flash_css, pulse_css as _pulse_css, show_css as _show_css

LOOP = 12.0   # seconds; three routes of four seconds each


def mix_dim(col: str) -> str:
    return kit.mix(col, "#000000", 0.3)


def readout(doc: Doc, x: float, y: float, w: float, value: str, unit: str, caption: str, hue: str,
            win_h: float = 54, digit_h: float = 30, cap_size: float = 11, sub: str = "", sub_size: float = 9.6) -> str:
    """A small display window with a number, and what it measures printed below."""
    t = doc.t
    out = [kit.glass(doc, x, y, w, win_h, 7)]
    dw = kit.seg7_width(value, digit_h)
    unit_size = digit_h * 0.74
    gap = digit_h * 0.2
    uw = kit.measure(unit, "bold", unit_size) if unit else 0
    total = dw + (gap + uw if unit else 0)
    x0 = x + (w - total) / 2
    dy = y + (win_h - digit_h) / 2
    out.append(kit.seg7(doc, value, x0, dy, digit_h, hue))
    if unit:
        out.append(doc.text(unit, x0 + dw + gap, dy + digit_h - 0.5, unit_size, "bold", GLOW[hue]))
    cs = kit.fit(caption, "bold", cap_size, w - 2)
    out.append(doc.text(caption, x + 1, y + win_h + cap_size + 6, cs, "bold", t["ink"]))
    if sub:
        ss = kit.fit(sub, "sans", sub_size, w - 2)
        out.append(doc.text(sub, x + 1, y + win_h + cap_size + 6 + sub_size + 4, ss, "sans", t["ink2"]))
    return "".join(out)


def _station_label(doc: Doc, cx: float, y: float, name: str, sub: str, size: float, sub_size: float) -> str:
    t = doc.t
    return (doc.label(name, cx, y, size, t["ink"], "middle")
            + (doc.text(sub, cx, y + sub_size + 3.5, sub_size, "sans", t["ink2"], "middle") if sub else ""))


def _cables(doc: Doc, specs: list[dict], pulse_w: float = 2.2) -> tuple[str, str]:
    """Cables (longest first, so short ones lie on top) and their pulses."""
    body, light = [], []
    for c in sorted(specs, key=lambda c: -c["len"]):
        body.append(kit.cable(doc, c["d"], c["hue"], c.get("w", 4.4)))
    for c in specs:
        col = GLOW[c["hue"]]
        _pulse_css(doc, c["cls"], c["len"], c["windows"], c["period"])
        light.append(f'<path d="{c["d"]}" stroke="{col}" stroke-width="{f(pulse_w * 3.2)}" stroke-linecap="round" '
                     f'class="{c["cls"]} mo" style="mix-blend-mode:normal" stroke-opacity="0.45"/>'
                     f'<path d="{c["d"]}" stroke="#fff" stroke-width="{f(pulse_w)}" stroke-linecap="round" class="{c["cls"]} mo"/>')
    return "".join(body), "".join(light)


def build(theme: dict, wide: bool) -> Doc:
    return _wide(theme) if wide else _narrow(theme)


# -- wide ------------------------------------------------------------------------

def _wide(theme: dict) -> Doc:
    W, HC = 846, 478
    doc = Doc(W, HC + 7, theme, data.HERO_TITLE, data.HERO_DESC)
    t = theme
    add = doc.add
    add(kit.chassis(doc, 0, 0, W, HC, 16))
    for (sx, sy, turn) in ((17, 17, 30), (W - 17, 17, 115), (17, HC - 17, 70), (W - 17, HC - 17, 160)):
        add(kit.screw(doc, sx, sy, 4.2, turn))

    # top strip
    add(doc.text("AB-1", 38, 27, 12.5, "bold", t["ink"], tracking=0.04))
    add(doc.label("Agent systems bench", 38 + kit.measure("AB-1", "bold", 12.5, 0.04) + 9, 26.5, 9, t["ink2"]))
    doc.css("@keyframes br{0%,100%{opacity:1}50%{opacity:.45}}.br{animation:br 3.2s ease-in-out infinite}")
    lab = "Open to roles"
    lw = kit.measure(lab.upper(), "bold", 9, 0.09)
    add(doc.label(lab, W - 36 - lw, 26.5, 9, t["ink"]))
    add(kit.lamp(doc, W - 36 - lw - 12, 23.5, 3.6, "green", cls="br"))

    # the display
    dx, dy, dw, dh = 22, 42, 506, 240
    add(kit.glass(doc, dx, dy, dw, dh, 10))
    px = dx + 24
    add(doc.text("APPLIED AI ENGINEER", px, dy + 33, 11, "mono", GLOW["amber"], tracking=0.14))
    add(doc.text("WASHINGTON, DC", dx + dw - 24, dy + 33, 10, "mono", t["lit3"], "end", tracking=0.12))
    for i, word in enumerate(data.NAME):
        yb = dy + 92 + i * 58
        add(doc.text(word, px - 2, yb, 60, "bold", t["lit"], tracking=-0.012))
    lines = data.STATEMENT_WIDE
    for i, ln in enumerate(lines):
        add(doc.text(ln, px, dy + 184 + i * 19, 12.6, "mono", t["lit2"]))
    doc.css("@keyframes bl{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:bl 1.15s steps(1,end) infinite}")
    cx = px + kit.measure(lines[-1], "mono", 12.6) + 4
    add(rect(cx, dy + 184 + (len(lines) - 1) * 19 - 10.5, 7, 13, 1, GLOW["amber"], cls="cur"))
    # rotating status line
    for i, s in enumerate(data.STATUS_LINES):
        name = f"st{i}"
        _show_css(doc, name, i * LOOP / len(data.STATUS_LINES), (i + 1) * LOOP / len(data.STATUS_LINES), LOOP, base=(i == 0))
        add(g(doc.text("\u25b8", px, dy + dh - 15, 9, "mono", GLOW["amber"]) if False else "",
              rect(px, dy + dh - 21.5, 5, 5, 1, GLOW["amber"]),
              doc.text(s, px + 12, dy + dh - 16, 9.6, "mono", t["lit3"], tracking=0.08), cls=name))

    # field results
    rx, ry = 546, 42
    add(doc.label("Field results", rx, ry + 9, 9, t["ink"]))
    add(doc.label("client work, from my CV", rx + kit.measure("FIELD RESULTS", "bold", 9, 0.09) + 8, ry + 9, 9, t["ink3"], font="sans", tracking=0.06))
    cw, gap = 133, 12
    for i, r in enumerate(data.FIELD_RESULTS[:4]):
        cxp = rx + (i % 2) * (cw + gap)
        cyp = ry + 20 + (i // 2) * 112
        add(readout(doc, cxp, cyp, cw, r["value"], r["unit"], r["caption"], r["hue"], sub=r["sub"]))

    # patch bay
    bx, by, bw, bh = 22, 296, W - 44, 160
    add(kit.well(doc, bx, by, bw, bh, 10))
    add(doc.label("Signal path", bx + 16, by + 20, 9, t["ink"]))
    add(doc.label("one request, end to end", bx + 16 + kit.measure("SIGNAL PATH", "bold", 9, 0.09) + 8, by + 20, 9, t["ink3"], font="sans", tracking=0.06))

    # route window
    wx, wy, ww, wh = bx + bw - 262, by + 8, 250, 23
    add(kit.glass(doc, wx, wy, ww, wh, 5, shine=False))
    for i, r in enumerate(data.ROUTES):
        name = f"rt{i}"
        _show_css(doc, name, i * 4, (i + 1) * 4, LOOP, base=(i == 0))
        add(g(kit.dots("ROUTE " + str(i + 1) + "/3", wx + 10, wy + 6.2, 1.75, mix_dim(GLOW["amber"]), size=0.8),
              kit.dots(r["lcd"], wx + ww - 10, wy + 6.2, 1.75, GLOW[r["hue"]], anchor="end", size=0.8), cls=name))

    jy = by + 78
    S = data.STATIONS_WIDE
    for s in S:
        add(_station_label(doc, bx + s["cx"], by + 46, s["name"], s["sub"], 9, 9))
        for jx in s["jacks"]:
            add(kit.jack(doc, bx + jx, jy, 8.2))

    def P(x):
        return (bx + x, jy)

    specs = []
    for c in data.CABLES_WIDE:
        d, length = kit.cable_path(P(c["a"]), P(c["b"]), c["sag"])
        specs.append({**c, "d": d, "len": length})
    body, light = _cables(doc, specs)
    add(body)
    for c in data.CABLES_WIDE:
        add(kit.plug(doc, bx + c["a"], jy, c["hue"], 6.2), kit.plug(doc, bx + c["b"], jy, c["hue"], 6.2))
    add(light)

    # arrival lamps, one beside each station name
    for s in S:
        if not s.get("lamp"):
            continue
        name = "fl" + s["key"]
        _flash_css(doc, name, s["lamp"], LOOP)
        lx = bx + s["cx"] - kit.measure(s["name"].upper(), "bold", 9, 0.09) / 2 - 8
        add(kit.lamp(doc, lx, by + 43, 2.3, s["hue"], on=False))
        add(g(kit.lamp(doc, lx, by + 43, 2.3, s["hue"]), cls=name + " mo"))
    return doc


# -- narrow ----------------------------------------------------------------------

def _narrow(theme: dict) -> Doc:
    W = 360
    t = theme
    dh = 236
    y_disp = 40
    y_res = y_disp + dh + 14
    res_h = 2 * 92 + 10
    y_bay = y_res + 22 + res_h + 6
    bay_h = 252
    HC = y_bay + bay_h + 16
    doc = Doc(W, HC + 7, theme, data.HERO_TITLE, data.HERO_DESC)
    add = doc.add
    add(kit.chassis(doc, 0, 0, W, HC, 15))
    for (sx, sy, turn) in ((15, 15, 30), (W - 15, 15, 115), (15, HC - 15, 70), (W - 15, HC - 15, 160)):
        add(kit.screw(doc, sx, sy, 3.8, turn))

    add(doc.text("AB-1", 32, 25.5, 13, "bold", t["ink"], tracking=0.04))
    doc.css("@keyframes br{0%,100%{opacity:1}50%{opacity:.45}}.br{animation:br 3.2s ease-in-out infinite}")
    lab = "Open to roles"
    lw = kit.measure(lab.upper(), "bold", 10.5, 0.08)
    add(doc.label(lab, W - 32 - lw, 25, 10.5, t["ink"], tracking=0.08))
    add(kit.lamp(doc, W - 32 - lw - 12, 21.2, 4, "green", cls="br"))

    dx, dw = 14, W - 28
    add(kit.glass(doc, dx, y_disp, dw, dh, 10))
    px = dx + 18
    add(doc.text("APPLIED AI ENGINEER", px, y_disp + 31, 12.5, "mono", GLOW["amber"], tracking=0.1))
    add(doc.text("WASHINGTON, DC", px, y_disp + 49, 11.5, "mono", t["lit3"], tracking=0.1))
    for i, word in enumerate(data.NAME):
        add(doc.text(word, px - 2, y_disp + 100 + i * 48, 50, "bold", t["lit"], tracking=-0.012))
    lines = data.STATEMENT_NARROW
    for i, ln in enumerate(lines):
        add(doc.text(ln, px, y_disp + 184 + i * 18.5, 13, "mono", t["lit2"]))
    doc.css("@keyframes bl{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:bl 1.15s steps(1,end) infinite}")
    cx = px + kit.measure(lines[-1], "mono", 13) + 4
    add(rect(cx, y_disp + 184 + (len(lines) - 1) * 18.5 - 10.8, 7.2, 13.4, 1, GLOW["amber"], cls="cur"))

    add(doc.label("Field results", dx + 2, y_res + 10, 10.5, t["ink"], tracking=0.08))
    add(doc.label("client work, from my CV", dx + 2 + kit.measure("FIELD RESULTS", "bold", 10.5, 0.08) + 8, y_res + 10, 10.5, t["ink3"], font="sans", tracking=0.04))
    cw, gap = (dw - 12) / 2, 12
    for i, r in enumerate(data.FIELD_RESULTS[:4]):
        cxp = dx + (i % 2) * (cw + gap)
        cyp = y_res + 22 + (i // 2) * 92
        add(readout(doc, cxp, cyp, cw, r["value"], r["unit"], r["caption_n"], r["hue"], win_h=50, digit_h=28, cap_size=12.5))

    bx, by, bw, bh = 14, y_bay, W - 28, bay_h
    add(kit.well(doc, bx, by, bw, bh, 10))
    add(doc.label("Signal path", bx + 14, by + 22, 10.5, t["ink"], tracking=0.08))
    wx, wy, ww, wh = bx + bw - 176, by + 8, 164, 22
    add(kit.glass(doc, wx, wy, ww, wh, 5, shine=False))
    for i, r in enumerate(data.ROUTES):
        name = f"rt{i}"
        _show_css(doc, name, i * 4, (i + 1) * 4, LOOP, base=(i == 0))
        add(g(kit.dots(r["lcd"], wx + ww / 2, wy + 5.6, 1.8, GLOW[r["hue"]], anchor="middle", size=0.8), cls=name))

    rows = data.STATIONS_NARROW
    row_y = [by + 62, by + 134, by + 206]
    for s in rows:
        yj = row_y[s["row"]]
        add(doc.label(s["name"], bx + s["label_end"], yj + 3.8, 10.5, t["ink"], "end", tracking=0.08))
        for jx in s["jacks"]:
            add(kit.jack(doc, bx + jx, yj, 8.4))

    specs = []
    for c in data.CABLES_NARROW:
        p0 = (bx + c["a"][0], row_y[c["a"][1]])
        p3 = (bx + c["b"][0], row_y[c["b"][1]])
        if c["a"][1] == c["b"][1]:
            d, length = kit.cable_path(p0, p3, c["sag"])
        else:
            d, length = _drop_path(p0, p3, c["sag"])
        specs.append({**c, "d": d, "len": length, "w": 4.6})
    body, light = _cables(doc, specs, pulse_w=2.4)
    add(body)
    for c in data.CABLES_NARROW:
        add(kit.plug(doc, bx + c["a"][0], row_y[c["a"][1]], c["hue"], 6.5),
            kit.plug(doc, bx + c["b"][0], row_y[c["b"][1]], c["hue"], 6.5))
    add(light)
    return doc


def _drop_path(p0, p3, sag: float):
    """A cable from an upper socket to a lower one: it falls, then swings in."""
    import math
    mid = (p0[1] + p3[1]) / 2
    p1 = (p0[0], mid + sag)
    p2 = (p3[0], mid - sag * 0.2)
    n, total, prev = 48, 0.0, p0
    for i in range(1, n + 1):
        q = kit._cubic(p0, p1, p2, p3, i / n)
        total += math.dist(prev, q)
        prev = q
    d = f"M{f(p0[0])} {f(p0[1])}C{f(p1[0])} {f(p1[1])} {f(p2[0])} {f(p2[1])} {f(p3[0])} {f(p3[1])}"
    return d, total
