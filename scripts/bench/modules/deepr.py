"""deepr's instrument: the evidence audit.

One six-hour run, and what became of every supporting quote when it was re-read
against the document it cites. The ladder has one segment for every 15 findings,
so the single red segment is the 15 quotes that were not supported.

Motion, on a 12 second loop: the ladder lights from the left, each result row
lights when the light reaches its part, then the red segment and its row blink.
With motion off the whole audit is simply shown lit.
"""
from __future__ import annotations

from .. import data, kit, parts
from ..kit import GLOW, Doc, f, g, rect

LOOP = 12.0
WIPE = (0.5, 4.0)     # seconds between which the ladder lights up, left to right
PER_SEGMENT = 15      # findings behind one segment of the ladder
TRACK = "#050607"     # the ladder's housing; the cover that slides off it has the same colour
DIM = 0.24            # how faint a result row is before the light reaches its part
NARROW_INST_H = 262.0


def _pc(seconds: float) -> str:
    return f"{seconds / LOOP * 100:.2f}%"


def _on_css(doc: Doc, name: str, t_on: float, lo: float = DIM) -> None:
    """Faint until t_on, then fully lit until the loop ends. Lit when motion is off."""
    doc.css(f"@keyframes {name}{{0%,{_pc(t_on)}{{opacity:{lo}}}{_pc(t_on + 0.2)},97%{{opacity:1}}"
            f"98.5%,100%{{opacity:{lo}}}}}.{name}{{animation:{name} {f(LOOP)}s linear infinite}}")


def _blink_css(doc: Doc, name: str, t_on: float, before: float, lo: float, after: float | None = None) -> None:
    """`before` until t_on, then lit, three dips to `lo`, lit until the loop ends. Lit when motion is off."""
    frames = [f"0%,{_pc(t_on)}{{opacity:{before}}}", f"{_pc(t_on + 0.18)},{_pc(t_on + 0.4)}{{opacity:1}}"]
    for i in range(3):
        t = t_on + 0.4 + 0.52 * i
        frames.append(f"{_pc(t + 0.22)}{{opacity:{lo}}}{_pc(t + 0.44)}{{opacity:1}}")
    frames.append(f"97%{{opacity:1}}98.5%,100%{{opacity:{before if after is None else after}}}")
    doc.css(f"@keyframes {name}{{{''.join(frames)}}}.{name}{{animation:{name} {f(LOOP)}s linear infinite}}")


def _counts(audit: dict) -> list[int]:
    """Segments per part. Every part gets at least one, so a small count stays visible."""
    return [max(1, round(p["count"] / PER_SEGMENT)) for p in audit["parts"]]


def _ladder(doc: Doc, x: float, y: float, w: float, h: float, audit: dict, pad: float = 3.5,
            glow_rx: float = 13.0) -> tuple[str, list[float]]:
    """The LED ladder, its segments filling (x, y, w, h). Returns (markup, the second each part starts to light).
    glow_rx is how far the red glow may reach sideways, so it stays on the glass."""
    counts = _counts(audit)
    n = sum(counts)
    pitch = w / n
    sw = pitch * 0.66
    gap = pitch - sw
    off = gap / 2
    yc = y + h / 2
    dash = f'stroke-dasharray="{sw:.3f} {gap:.4f}"'
    out = [rect(x - pad, y - pad, w + 2 * pad, h + 2 * pad, 3, TRACK),
           rect(x - pad + 0.5, y - pad + 0.5, w + 2 * pad - 1, h + 2 * pad - 1, 2.5, "none", "#ffffff", opacity=0.07)]
    starts, i0 = [], 0
    for part, c in zip(audit["parts"], counts):
        col = GLOW[part["hue"]]
        xs = x + off + i0 * pitch
        length = c * pitch - gap
        last = part is audit["parts"][-1]
        seg = (rect(x + i0 * pitch, y, c * pitch, h, 0, col, opacity=0.1)
               + f'<path d="M{f(xs)} {f(yc)}h{length:.3f}" stroke="{col}" stroke-width="{f(h)}" {dash}/>'
               + f'<path d="M{f(xs)} {f(y + h * 0.17)}h{length:.3f}" stroke="#fff" stroke-width="{f(h * 0.34)}" '
                 f'opacity="0.2" {dash}/>')
        starts.append(WIPE[0] + (WIPE[1] - WIPE[0]) * (i0 if not last else i0 + c - 1) / n)
        if last:
            # The part that was not supported: it blinks once the light has reached it.
            _blink_css(doc, "ns", starts[-1], 1, 0.12)
            seg = g(seg, cls="ns")
        out.append(seg)
        i0 += c
    # The cover slides off to the right one segment at a time; its leading edge is a bright scanning segment.
    cid = doc.uid("k")
    doc.define(f'<clipPath id="{cid}"><rect x="{f(x - 0.4)}" y="{f(y - 0.6)}" width="{f(w + 0.8)}" height="{f(h + 1.2)}"/></clipPath>')
    doc.css(f"@keyframes wp{{0%,{_pc(WIPE[0])}{{transform:translateX(0)}}{_pc(WIPE[1])},97%{{transform:translateX({f(w)}px)}}"
            f"97.01%,100%{{transform:translateX(0)}}}}.wp{{animation:wp {f(LOOP)}s steps({n},end) infinite}}")
    head = "".join(rect(x + off - k * pitch, y, sw, h, 0, "#ffffff", opacity=o)
                   for k, o in ((0, 0.92), (1, 0.42), (2, 0.2), (3, 0.08)))
    out.append(f'<g clip-path="url(#{cid})">'
               + g(rect(x - 0.4, y - 0.6, w + 0.8, h + 1.2, 0, TRACK), head, cls="wp mo") + "</g>")
    # Unlit segments stay faintly visible, as on a real ladder.
    out.append(f'<path d="M{f(x + off)} {f(yc)}h{n * pitch - gap:.3f}" stroke="#fff" stroke-width="{f(h)}" opacity="0.075" {dash}/>')
    # A little red light around the last segment.
    red = GLOW[audit["parts"][-1]["hue"]]
    glow = doc.rgrad((0, red, 0.55), (0.45, red, 0.16), (1, red, 0))
    _blink_css(doc, "ng", starts[-1], 0, 0.1)
    out.append(f'<ellipse cx="{f(x + w - counts[-1] * pitch / 2)}" cy="{f(yc)}" rx="{f(glow_rx)}" ry="{f(h * 0.85)}" '
               f'fill="{glow}" class="ng"/>')
    return "".join(out), starts


def _run(doc: Doc, x: float, y: float, size: float, audit: dict, fill: str, anchor: str = "start",
         lead: str = "", tracking: float = 0.08) -> str:
    """'429 PAPERS -> 1,863 FINDINGS' with a drawn arrow, optionally after a lead-in. y is the baseline."""
    a, b = f"{audit['papers']} PAPERS", f"{audit['findings']:,} FINDINGS"
    arrow, pad = size * 1.5, size * 0.75
    dot = size * 1.9
    wl = kit.measure(lead, "mono", size, tracking) if lead else 0
    wa, wb = kit.measure(a, "mono", size, tracking), kit.measure(b, "mono", size, tracking)
    total = (wl + dot if lead else 0) + wa + pad + arrow + pad + wb
    x0 = x - total if anchor == "end" else x
    out, cx = [], x0
    if lead:
        out.append(doc.text(lead, cx, y, size, "mono", fill, tracking=tracking))
        out.append(kit.circle(cx + wl + dot / 2, y - size * 0.34, size * 0.11, fill))
        cx += wl + dot
    out.append(doc.text(a, cx, y, size, "mono", fill, tracking=tracking))
    cx += wa + pad
    out.append(kit.arrow_r(cx, y - size * 0.34, arrow, fill, 1.1, size * 0.27))
    cx += arrow + pad
    out.append(doc.text(b, cx, y, size, "mono", fill, tracking=tracking))
    return "".join(out)


def build(theme: dict, wide: bool) -> Doc:
    return _wide(theme) if wide else _narrow(theme)


def _row_classes(doc: Doc, starts: list[float]) -> list[str]:
    names = []
    for i, t_on in enumerate(starts):
        name = f"r{i}"
        if i == len(starts) - 1:
            _blink_css(doc, name, t_on, DIM, DIM)
        else:
            _on_css(doc, name, t_on)
        names.append(name)
    return names


# -- wide ------------------------------------------------------------------------

def _wide(theme: dict) -> Doc:
    doc, (x, y, w, h) = parts.tool_frame(theme, True, "deepr")
    t = theme
    audit = data.TOOLS["deepr"]["audit"]
    add = doc.add
    add(kit.glass(doc, x, y, w, h, 9))
    x0, iw = x + 16, w - 32

    add(doc.text("EVIDENCE AUDIT", x0, y + 21, 10, "mono", GLOW["amber"], tracking=0.12))
    add(_run(doc, x0 + iw, y + 21, 9.5, audit, t["lit3"], "end", lead=f"ONE {audit['hours']}-HOUR RUN"))

    ladder, starts = _ladder(doc, x0, y + 33, iw, 22, audit, glow_rx=14)
    add(ladder)
    add(doc.text(f"1 SEGMENT = {PER_SEGMENT} FINDINGS", x0 + iw, y + 70.5, 9, "mono", t["lit3"], "end", tracking=0.06))

    digit_h, pitch, top = 14.0, 20.0, y + 76.5
    width = max(len(str(p["count"])) for p in audit["parts"])
    dx = x0 + 15 + kit.seg7_width("8" * width, digit_h)
    for i, (part, cls) in enumerate(zip(audit["parts"], _row_classes(doc, starts))):
        yt = top + i * pitch
        base = yt + digit_h / 2 + 3.6
        add(g(parts.led(doc, x0 + 3.6, yt + digit_h / 2, 3.1, part["hue"]),
              kit.seg7(doc, str(part["count"]).rjust(width), dx, yt, digit_h, part["hue"], anchor="end"),
              doc.label(part["name"], dx + 13, base - 0.2, 9.5, t["lit"]),
              doc.text(f"{part['pct']}%", dx + 137, base, 11, "mono", t["lit"], "end"),
              doc.text(part["means"], dx + 151, base, 11, "sans", t["lit2"]),
              cls=cls))
    return doc


# -- narrow ----------------------------------------------------------------------

def _narrow(theme: dict) -> Doc:
    doc, (x, y, w, h) = parts.tool_frame(theme, False, "deepr", inst_h=NARROW_INST_H)
    t = theme
    audit = data.TOOLS["deepr"]["audit"]
    add = doc.add
    add(kit.glass(doc, x, y, w, h, 10))
    x0, iw = x + 15, w - 30

    add(doc.text("EVIDENCE AUDIT", x0, y + 26, 11.5, "mono", GLOW["amber"], tracking=0.1))
    add(doc.text(f"ONE {audit['hours']}-HOUR RUN", x0 + iw, y + 26, 10, "mono", t["lit3"], "end", tracking=0.06))
    add(_run(doc, x0, y + 45, 11, audit, t["lit2"], tracking=0.06))

    ladder, starts = _ladder(doc, x0, y + 58, iw, 28, audit, pad=4, glow_rx=13)
    add(ladder)
    add(doc.text(f"1 SEGMENT = {PER_SEGMENT} FINDINGS", x0 + iw, y + 104, 10, "mono", t["lit3"], "end", tracking=0.05))

    digit_h, pitch, top = 18.0, 48.0, y + 118.0
    width = max(len(str(p["count"])) for p in audit["parts"])
    dx = x0 + 18 + kit.seg7_width("8" * width, digit_h)
    for i, (part, cls) in enumerate(zip(audit["parts"], _row_classes(doc, starts))):
        yt = top + i * pitch
        base = yt + digit_h / 2 + 4.1
        add(g(parts.led(doc, x0 + 4.4, yt + digit_h / 2, 3.8, part["hue"]),
              kit.seg7(doc, str(part["count"]).rjust(width), dx, yt, digit_h, part["hue"], anchor="end"),
              doc.label(part["name"], dx + 13, base - 0.2, 11, t["lit"], tracking=0.08),
              doc.text(f"{part['pct']}%", x0 + iw, base, 13, "mono", t["lit"], "end"),
              doc.text(part["means"], x0 + 18, yt + digit_h + 15.5, 12.5, "sans", t["lit2"]),
              cls=cls))
    return doc
