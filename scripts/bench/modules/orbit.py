"""orbit-cli panel: a risk classifier.

A command is typed into the display. A regex match sends it down one of four
lines, and the tier it lands on lights up like a tile on an annunciator panel:
safe, caution, destructive or nuclear. Four commands take turns, three seconds
each. No model is asked anything, which is the point of the tool.
"""
from __future__ import annotations

from .. import data, kit, parts
from ..kit import GLOW, Doc, f, g, path, rect

LOOP = 12.0
STEP = 3.0                       # seconds per command
TYPE_AT, PER_CHAR = 0.12, 0.042  # typing starts this far into a step; seconds per character
ENTER, SEND_FOR = 0.2, 0.28      # pause after the last character; how long the match takes to run down its line

def _facts(d: dict) -> tuple[str, str]:
    """The two lines under the prompt. The pattern count is read from the chips, so it is written once."""
    count = next((c for c in d["chips"] if "pattern" in c.lower()), "")
    return (d["rules"]["how"] + (" \u00b7 " + count if count else ""), d["rules"]["order"])


def _sheen(doc: Doc, x: float, y: float, w: float, h: float, r: float) -> str:
    """The reflection on a glass window, drawn over what is behind the glass."""
    cid = doc.uid("k")
    doc.define(f'<clipPath id="{cid}"><rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(r)}"/></clipPath>')
    sheen = doc.lgrad(0, 0, 1, 1, (0, "#ffffff", 0.075), (0.45, "#ffffff", 0.0))
    cut = min(w * 0.62, h * 2.4)
    return f'<path clip-path="url(#{cid})" d="M{f(x)} {f(y)}h{f(cut)}l{f(-h * 0.62)} {f(h)}H{f(x)}z" fill="{sheen}"/>'


def _sent(i: int, tier: dict) -> float:
    """The second of the loop at which command i has been typed and is sent off to be matched."""
    return i * STEP + TYPE_AT + len(tier["cmd"]) * PER_CHAR + ENTER


def _timing(doc: Doc, tiers: list[dict]) -> None:
    """The classes that run the loop: c = command shown, a = line live, r = tier lit, ocu = cursor."""
    n = len(tiers)
    for i, tier in enumerate(tiers):
        s = i * STEP
        parts.show_css(doc, f"c{i}", s, s + STEP, LOOP, base=(i == 0))
        parts.show_css(doc, f"a{i}", _sent(i, tier), s + STEP, LOOP, base=(i == 0))
        if i < n - 1:
            parts.on_css(doc, f"r{i}", _sent(i, tier) + SEND_FOR, LOOP, s + STEP, fade=0.1)
    # The cursor is on while a command is typed and blinks twice per command after that.
    doc.css(f"@keyframes ocb{{0%{{opacity:1}}60%,100%{{opacity:0}}}}.ocu{{animation:ocb {f(STEP / 2)}s steps(1,end) infinite}}")
    # The last tier, nuclear, comes on with two flashes.
    s = _sent(n - 1, tiers[-1]) + SEND_FOR
    p = [100 * v / LOOP for v in (s, s + 0.05, s + 0.3, s + 0.36, s + 0.5, s + 0.56, s + 0.8, s + 0.86, s + 1.0, s + 1.06)]
    name = f"r{n - 1}"
    doc.css(f"@keyframes {name}{{0%,{p[0]:.2f}%{{opacity:0}}{p[1]:.2f}%,{p[2]:.2f}%{{opacity:1}}"
            f"{p[3]:.2f}%,{p[4]:.2f}%{{opacity:.2}}{p[5]:.2f}%,{p[6]:.2f}%{{opacity:1}}"
            f"{p[7]:.2f}%,{p[8]:.2f}%{{opacity:.2}}{p[9]:.2f}%,99.2%{{opacity:1}}100%{{opacity:0}}}}"
            f".{name}{{opacity:0;animation:{name} {f(LOOP)}s linear infinite}}")


def _prompt(doc: Doc, tiers: list[dict], px: float, yb: float, size: float, right: float, behind: str) -> str:
    """The command line. Each command is typed in: a cover the colour of the glass
    steps to the right one character at a time, with the cursor on its front edge."""
    t = doc.t
    cw = kit.measure("m", "mono", size)
    tx = px + kit.measure("$ ", "mono", size)
    cur = "ocu"
    cid = doc.uid("k")
    doc.define(f'<clipPath id="{cid}"><rect x="{f(tx - 1.5)}" y="{f(yb - size)}" width="{f(right - tx + 1.5)}" '
               f'height="{f(size * 1.45)}"/></clipPath>')
    top, tall, wide = -size * 0.86, size * 1.06, size * 0.52
    out = [doc.text("$", px, yb, size, "mono", GLOW["amber"])]
    for i, tier in enumerate(tiers):
        cmd = tier["cmd"]
        n = len(cmd)
        a = (i * STEP + TYPE_AT) / LOOP * 100
        b = (i * STEP + TYPE_AT + n * PER_CHAR) / LOOP * 100
        doc.css(f"@keyframes ty{i}{{0%{{transform:translateX(0)}}{a:.2f}%{{transform:translateX(0);"
                f"animation-timing-function:steps({n},end)}}{b:.2f}%,100%{{transform:translateX({f(n * cw)}px)}}}}"
                f".ty{i}{{animation:ty{i} {f(LOOP)}s linear infinite}}")
        moving = g(rect(-1, top - 1, n * cw + 4, tall + 3, 0, behind),
                   rect(1.6, top, wide, tall, 1, GLOW["amber"], cls=cur), cls=f"ty{i} mo")
        out.append(g(doc.text(cmd, tx, yb, size, "mono", t["lit"]),
                     f'<g clip-path="url(#{cid})"><g transform="translate({f(tx)} {f(yb)})">{moving}</g></g>',
                     rect(tx + n * cw + 1.6, yb + top, wide, tall, 1, GLOW["amber"], opacity=0, cls="rm"),
                     cls=f"c{i}"))
    return "".join(out)


def _chevron(x: float, y: float, colour: str, sw: float, s: float = 3.0) -> str:
    """An open arrowhead with its point at (x, y)."""
    return path(f"M{f(x - s)} {f(y - s)}L{f(x)} {f(y)}L{f(x - s)} {f(y + s)}", stroke=colour, sw=sw, cap="round", join="round")


def _lines(doc: Doc, tiers: list[dict], start: tuple[float, float], bus: float | None, ends: list[tuple[float, float]],
           sw: float) -> str:
    """The lines from the display to the four tiers. Wide: out of the side of the
    display to a vertical bus, then across. Narrow (bus is None): down from the
    bottom of the display, then across. The line of the current command is live."""
    t = doc.t
    sx, sy = start
    dim = t["ink3"]
    out, live = [], []
    ys = [e[1] for e in ends]
    if bus is None:
        base = f"M{f(sx)} {f(sy)}V{f(max(ys))}"
    else:
        base = f"M{f(sx)} {f(sy)}H{f(bus)}M{f(bus)} {f(min(ys + [sy]))}V{f(max(ys + [sy]))}"
    bx = sx if bus is None else bus
    for ex, ey in ends:
        base += f"M{f(bx)} {f(ey)}H{f(ex)}"
        out.append(_chevron(ex, ey, dim, sw * 0.85))
    out.insert(0, path(base, stroke=dim, sw=sw * 0.85, cap="round", join="round", opacity=0.75))
    for i, (tier, (ex, ey)) in enumerate(zip(tiers, ends)):
        col = kit.ink(t, tier["hue"])
        if bus is None:
            d = f"M{f(sx)} {f(sy)}V{f(ey)}H{f(ex)}"
            length = abs(ey - sy) + abs(ex - sx)
        else:
            d = f"M{f(sx)} {f(sy)}H{f(bus)}V{f(ey)}H{f(ex)}" if abs(ey - sy) > 0.01 else f"M{f(sx)} {f(sy)}H{f(ex)}"
            length = abs(bus - sx) + abs(ey - sy) + abs(ex - bus)
        s = _sent(i, tier)
        parts.pulse_css(doc, f"p{i}", length, [(s, s + SEND_FOR)], LOOP, dash=9)
        live.append(g(path(d, stroke=col, sw=sw * 1.25, cap="round", join="round"),
                      _chevron(ex, ey, col, sw * 1.25), cls=f"a{i}"))
        live.append(f'<path d="{d}" stroke="{GLOW[tier["hue"]]}" stroke-width="{f(sw * 3)}" stroke-linecap="round" '
                    f'stroke-linejoin="round" class="p{i} mo"/>'
                    f'<path d="{d}" stroke="#fff" stroke-width="{f(sw * 1.1)}" stroke-linecap="round" '
                    f'stroke-linejoin="round" class="p{i} mo"/>')
    return "".join(out) + "".join(live)


def _dim(t: dict, hue: str) -> str:
    """A tier's colour when its tile is not lit: dimmed, but never below the contrast of the
    dimmest display lettering, so it stays readable."""
    floor = kit.contrast(t["lit3"], t["glass"])
    col = GLOW[hue]
    for k in (0.4, 0.35, 0.3, 0.25, 0.2, 0.15, 0.1, 0.05, 0.0):
        col = kit.mix(GLOW[hue], t["glass"], k)
        if kit.contrast(col, t["glass"]) >= floor:
            break
    return col


def _stripes(doc: Doc) -> str:
    """Defines the warning stripes of the last tier, the one that is not like the others. Returns the fill."""
    pid = doc.uid("z")
    doc.define(f'<pattern id="{pid}" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">'
               f'<rect width="3.5" height="7" fill="{GLOW["red"]}"/></pattern>')
    return f"url(#{pid})"


def _tile(doc: Doc, i: int, x: float, y: float, w: float, h: float, r: float, hue: str, dim_parts: list[str],
          lit_parts: list[str], lamp: tuple[float, float, float]) -> str:
    """One tile of the ladder: dark glass with dim lettering, and the lit state over it."""
    col = GLOW[hue]
    lx, ly, lr = lamp
    lit = g(rect(x + 0.5, y + 0.5, w - 1, h - 1, r, col, col, extra='fill-opacity="0.15" stroke-opacity="0.9"'),
            parts.led(doc, lx, ly, lr, hue, base=False), "".join(lit_parts), cls=f"r{i}" + (" rm" if i == 0 else ""))
    return (kit.glass(doc, x, y, w, h, r, shine=False) + parts.led(doc, lx, ly, lr, hue, lit=False)
            + "".join(dim_parts) + lit)


def _unknown(doc: Doc, x: float, yb: float, size: float, colour: str, tracking: float) -> str:
    """'UNRECOGNIZED -> CAUTION', with the arrow drawn."""
    a, b = (s.upper() for s in data.TOOLS["orbit"]["rules"]["unknown"])
    aw = kit.measure(a, "mono", size, tracking)
    gap = size * 0.55
    return (doc.text(a, x, yb, size, "mono", colour, tracking=tracking)
            + kit.arrow_r(x + aw + gap, yb - size * 0.34, size * 1.25, colour, 1.1, size * 0.3)
            + doc.text(b, x + aw + gap * 2 + size * 1.25, yb, size, "mono", colour, tracking=tracking))


def build(theme: dict, wide: bool) -> Doc:
    return _wide(theme) if wide else _narrow(theme)


# -- wide ------------------------------------------------------------------------

def _wide(theme: dict) -> Doc:
    doc, (x, y, w, h) = parts.tool_frame(theme, True, "orbit")
    t = theme
    add = doc.add
    tiers = data.TOOLS["orbit"]["tiers"]
    _timing(doc, tiers)

    # ladder geometry first: the command line sits level with the second tile
    dw, lane = 186.0, 26.0
    lx, lw = x + dw + lane, w - dw - lane
    th, gap = 31.0, 6.0
    tops = [y + i * (th + gap) for i in range(len(tiers))]
    mids = [ty + th / 2 for ty in tops]

    # display
    add(kit.glass(doc, x, y, dw, h, 9, shine=False))
    px = x + 14
    add(doc.text("RISK CLASSIFIER", px, y + 22, 9, "mono", t["lit3"], tracking=0.12))
    size = min(kit.fit("$ " + tr["cmd"] + "m", "mono", 13.5, dw - 28) for tr in tiers)
    yb = mids[1] + size * 0.36
    behind = kit.mix(t["glass"], t["glass_b"], (yb - y) / h)
    add(_prompt(doc, tiers, px, yb, size, x + dw - 10, behind))
    add(kit.line(px, y + 80, x + dw - 14, y + 80, t["lit3"], 0.8, opacity=0.4))
    facts = _facts(data.TOOLS["orbit"])
    add(doc.text(facts[0].upper(), px, y + 98, 9, "mono", t["lit2"], tracking=0.04))
    add(doc.text(facts[1].upper(), px, y + 112, 9, "mono", t["lit3"], tracking=0.04))
    add(_unknown(doc, px, y + 126, 9, t["lit3"], 0.04))
    add(_sheen(doc, x, y, dw, h, 9))

    # lines
    add(_lines(doc, tiers, (x + dw + 1.5, mids[1]), x + dw + lane / 2, [(lx - 2.5, m) for m in mids], 1.3))

    # ladder
    name_w = max(kit.measure(tr["name"].upper(), "bold", 9.5, 0.09) for tr in tiers)
    tx = lx + 26
    hx = tx + name_w + 12
    last = len(tiers) - 1
    band, stripes = 26.0, _stripes(doc)                    # width of the stripes on the last tile
    then_size = min(kit.fit(tr["then"], "sans", 11, lx + lw - 10 - hx - (band + 6 if i == last else 0))
                    for i, tr in enumerate(tiers))
    for i, tr in enumerate(tiers):
        ty, hue = tops[i], tr["hue"]
        yb = ty + th / 2
        dim = [doc.label(tr["name"], tx, yb + 9.5 * 0.36, 9.5, _dim(t, hue)),
               doc.text(tr["then"], hx, yb + then_size * 0.33, then_size, "sans", t["lit3"])]
        lit = [doc.label(tr["name"], tx, yb + 9.5 * 0.36, 9.5, GLOW[hue]),
               doc.text(tr["then"], hx, yb + then_size * 0.33, then_size, "sans", t["lit"])]
        if i == last:
            dim.append(rect(lx + lw - band - 7, ty + 7, band, th - 14, 2.5, stripes, opacity=0.4))
            lit.append(rect(lx + lw - band - 7, ty + 7, band, th - 14, 2.5, stripes))
        add(_tile(doc, i, lx, ty, lw, th, 7, hue, dim, lit, (lx + 14, yb, 3.4)))
    return doc


# -- narrow ----------------------------------------------------------------------

def _narrow(theme: dict) -> Doc:
    dh, th, gap = 128.0, 42.0, 6.0
    tiers = data.TOOLS["orbit"]["tiers"]
    n = len(tiers)
    doc, (x, y, w, h) = parts.tool_frame(theme, False, "orbit", inst_h=dh + 12 + n * th + (n - 1) * gap)
    t = theme
    add = doc.add
    _timing(doc, tiers)

    # display
    add(kit.glass(doc, x, y, w, dh, 9, shine=False))
    px = x + 16
    add(doc.text("RISK CLASSIFIER", px, y + 24, 10, "mono", t["lit3"], tracking=0.12))
    size = min(kit.fit("$ " + tr["cmd"] + "m", "mono", 16, w - 32) for tr in tiers)
    yb = y + 54
    behind = kit.mix(t["glass"], t["glass_b"], (yb - y) / dh)
    add(_prompt(doc, tiers, px, yb, size, x + w - 12, behind))
    add(kit.line(px, y + 69, x + w - 16, y + 69, t["lit3"], 0.8, opacity=0.4))
    facts = _facts(data.TOOLS["orbit"])
    add(doc.text(facts[0].upper(), px, y + 86, 10, "mono", t["lit2"], tracking=0.04))
    add(doc.text(facts[1].upper(), px, y + 101, 10, "mono", t["lit3"], tracking=0.04))
    add(_unknown(doc, px, y + 116, 10, t["lit3"], 0.04))
    add(_sheen(doc, x, y, w, dh, 9))

    # ladder, with one line down its left side
    bx = x + 12
    lx, lw = x + 26, w - 26
    tops = [y + dh + 12 + i * (th + gap) for i in range(n)]
    stripes = _stripes(doc)
    add(_lines(doc, tiers, (bx, y + dh + 1.5), None, [(lx - 2.5, ty + th / 2) for ty in tops], 1.5))
    for i, tr in enumerate(tiers):
        ty, hue = tops[i], tr["hue"]
        tx = lx + 28
        dim = [doc.label(tr["name"], tx, ty + 18.5, 11.5, _dim(t, hue)),
               doc.text(tr["then"], tx, ty + 34, 12.5, "sans", t["lit3"])]
        lit = [doc.label(tr["name"], tx, ty + 18.5, 11.5, GLOW[hue]),
               doc.text(tr["then"], tx, ty + 34, 12.5, "sans", t["lit"])]
        if i == n - 1:
            dim.append(rect(lx + lw - 46, ty + 9, 36, th - 18, 2.5, stripes, opacity=0.4))
            lit.append(rect(lx + lw - 46, ty + 9, 36, th - 18, 2.5, stripes))
        add(_tile(doc, i, lx, ty, lw, th, 8, hue, dim, lit, (lx + 15, ty + 14.5, 3.9)))
    return doc
