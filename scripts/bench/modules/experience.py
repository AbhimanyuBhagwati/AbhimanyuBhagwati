"""Experience: a tape timeline of the jobs and the degrees, and what each job delivered.

Wide: the timeline sits in a recessed well, one clip per job placed to scale by
month, with four columns below it, newest job first. Each column carries the
colour of its clip. Narrow: one card per job, then education.

Everything lettered here comes from data.EXPERIENCE and data.EDUCATION (my CV).
The timeline ends a little after data.NOW, so it slowly tightens as the months
pass; text that no longer fits a clip is left off, and the degrees then move
from the study lane to a line of their own under the columns.
"""
from __future__ import annotations

from .. import data, kit, parts
from ..kit import GLOW, Doc, f, g, rect

DARK = "#1B1A18"          # lettering on a coloured clip
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
ROLE, LIST, LEAD = 11.5, 10.5, 14.0   # wide: sizes of the role line and of the list, and the list's line pitch
FOOT = 46.0                            # wide: height of the education line when it is not in the study lane

def _dec(ym: tuple[int, int], end: bool = False) -> float:
    """A (year, month) as a decimal year: the start of that month, or its end."""
    return ym[0] + (ym[1] - 1 + (1 if end else 0)) / 12


def _spans() -> tuple[list[list], float]:
    """Jobs in time order as [entry, start, end], and the position of now.
    The CV gives months, so where one job ends in the month the next begins,
    the boundary is drawn in the middle of that month."""
    now = _dec(data.NOW) + 0.5 / 12
    jobs = []
    for e in sorted(data.EXPERIENCE, key=lambda e: e["start"]):
        jobs.append([e, _dec(e["start"]), _dec(e["end"], True) if e["end"] else now])
    for p, q in zip(jobs, jobs[1:]):
        if p[2] > q[1]:
            p[2] = q[1] = (p[2] + q[1]) / 2
    return jobs, now


def _place(e: dict) -> str:
    return f"{e['team']} \u00b7 {e['place']}" if e.get("team") else e["place"]


def _desc() -> str:
    out = ["Experience, from my CV."]
    for e in data.EXPERIENCE:
        team = f" ({e['team']})" if e.get("team") else ""
        out.append(f"{e['role']}{team}, {e['org']}, {e['place']}, {e['dates']}: " + "; ".join(e["short"]) + ".")
    out.append("Education: " + "; ".join(f"{d['degree']}, {d['school']}, {d['dates']}" for d in data.EDUCATION) + ".")
    return " ".join(out).replace("\u2212", "minus ").replace("\u00d7", " times").replace("\u2013", "to")


def _dates(doc: Doc, s: str, x: float, y: float, size: float, fill: str, anchor: str = "start", opacity: float | None = None) -> str:
    return doc.text(s.upper(), x, y, size, "mono", fill, anchor, tracking=0.06, opacity=opacity)


def _dates_w(s: str, size: float) -> float:
    return kit.measure(s.upper(), "mono", size, 0.06)


def _wrap(text: str, size: float, width: float) -> list[str]:
    """Word wrap that evens out the lines, so no line is left holding a single word."""
    rows = kit.wrap(text, "sans", size, width)
    if len(rows) < 2:
        return rows
    lo, hi = width * 0.4, width
    for _ in range(14):
        mid = (lo + hi) / 2
        if len(kit.wrap(text, "sans", size, mid)) <= len(rows):
            hi = mid
        else:
            lo = mid
    return kit.wrap(text, "sans", size, hi)


def _bullets(doc: Doc | None, lines: list[str], x: float, y: float, width: float, size: float, leading: float,
             fill: str = "", dot: str = "", gap: float = 3.0) -> tuple[str, float]:
    """A compact list with small squares as bullets. y is the first baseline.
    Returns (markup, y just below the last line). With doc None it only measures."""
    out = []
    inset = size * 0.95
    for item in lines:
        if doc is None:
            n = len(kit.wrap(item, "sans", size, width - inset))
        else:
            rows = _wrap(item, size, width - inset)
            n = len(rows)
            s = size * 0.3
            out.append(rect(x + 0.5, y - size * 0.36 - s / 2, s, s, 0.6, dot))
            for i, row in enumerate(rows):
                out.append(doc.text(row, x + inset, y + i * leading, size, "sans", fill))
        y += n * leading + gap
    return "".join(out), y - gap - leading + size * 0.3


def build(theme: dict, wide: bool) -> Doc:
    return _wide(theme) if wide else _narrow(theme)


# -- wide ------------------------------------------------------------------------

def _col_widths(total: float, min_gap: float) -> tuple[list[float], float]:
    """Column widths for the four jobs, and the gap between them.

    Each column is at least as wide as its own headings. The width left over
    goes, a unit at a time, to whichever column has the longest list, so the
    columns end at about the same height. A column then gives back any width
    that does not make its list shorter, and that becomes the gap."""
    es = data.EXPERIENCE

    def height(e: dict, w: float) -> float:
        return _bullets(None, e["short"], 0, 0, w, LIST, LEAD)[1]

    floor = [max(kit.measure(e["role"], "bold", ROLE), kit.measure(e["org"], "sans", 11),
                 kit.measure(_place(e), "sans", 9), _dates_w(e["dates"], 9.5)) + 1 for e in es]
    n = len(es)
    spare = total - min_gap * (n - 1) - sum(floor)
    if spare < 0:
        return [(total - min_gap * (n - 1)) / n] * n, min_gap
    widths = floor[:]
    while spare >= 1:
        hs = [height(e, w) for e, w in zip(es, widths)]
        i = max(range(n), key=lambda k: (hs[k], -widths[k]))
        widths[i] += 1
        spare -= 1
    for i, e in enumerate(es):
        h = height(e, widths[i])
        while widths[i] - 1 >= floor[i] and height(e, widths[i] - 1) == h:
            widths[i] -= 1
    return widths, (total - sum(widths)) / (n - 1)


def _clip(doc: Doc, x: float, y: float, w: float, h: float, hue: str, l1: str = "", l2: str = "", dates: str = "") -> str:
    """A coloured region on the tape, lettered in dark ink. Text that does not fit is left off."""
    col = GLOW[hue]
    fill = doc.vgrad((0, kit.mix(col, "#ffffff", 0.2)), (1, kit.mix(col, "#000000", 0.1)))
    out = [rect(x + 0.5, y + 0.5, w - 1, h - 1, 3.5, fill, kit.mix(col, "#000000", 0.45), 0.7),
           kit.path(f"M{f(x + 4)} {f(y + 1.7)}H{f(x + w - 4)}", stroke="#ffffff", sw=1, opacity=0.5, cap="round")]
    room = w - 14
    two = bool(l2) and kit.measure(l2, "sans", 9) <= room
    if l1 and kit.measure(l1, "bold", 9.5) <= room:
        y1 = y + h / 2 - 2.2 if two else y + h / 2 + 3.4
        out.append(doc.text(l1, x + 7, y1, 9.5, "bold", DARK))
        if dates and kit.measure(l1, "bold", 9.5) + 8 + _dates_w(dates, 9) <= room:
            out.append(_dates(doc, dates, x + 7 + kit.measure(l1, "bold", 9.5) + 8, y1, 9, DARK, opacity=0.72))
        if two:
            out.append(doc.text(l2, x + 7, y + h / 2 + 8.6, 9, "sans", DARK, opacity=0.82))
    return "".join(out)


def _wide(theme: dict) -> Doc:
    W = parts.WIDE
    t = theme
    light = t["name"] == "light"
    jobs, now = _spans()

    # the timeline's geometry
    wx, wy, ww, wh = 22.0, 42.0, W - 44.0, 110.0
    ax0, ax1 = wx + 62, wx + ww - 14
    t0 = min(a for _, a, _ in jobs) - 0.25          # a quarter before the first job
    t1 = now + 7 / 24                               # three and a half months after now

    def X(v: float) -> float:
        return ax0 + (v - t0) / (t1 - t0) * (ax1 - ax0)

    lane_h, clip_h = 30.0, 26.0
    y_work, y_study = wy + 22, wy + 22 + lane_h + 5

    # Can the degrees be lettered inside the study lane? The one on the axis must hold its
    # text, and the earlier one must fit as a note in the empty stretch at the left.
    on_axis = [d for d in data.EDUCATION if _dec(d["end"], True) > t0]
    early = [d for d in data.EDUCATION if d not in on_axis]
    first_x = min((X(_dec(d["start"])) for d in on_axis), default=ax1)
    note_x = ax0 + 17
    room = first_x - 10 - note_x

    def clip_holds(d: dict) -> bool:
        w = X(_dec(d["end"], True)) - X(_dec(d["start"])) - 1.5 - 14
        return (kit.measure(d["school"], "bold", 9.5) + 8 + _dates_w(d["dates"], 9) <= w
                and kit.measure(d["degree"], "sans", 9) <= w)

    def note_holds(d: dict) -> bool:
        return (kit.measure(d["degree"], "bold", 9) <= room
                and kit.measure(d["school"], "sans", 9) + 8 + _dates_w(d["dates"], 9) <= room)

    in_lane = len(early) <= 1 and all(clip_holds(d) for d in on_axis) and all(note_holds(d) for d in early)

    # the columns decide the height
    x_l, x_r = 38.0, W - 36.0
    widths, gap = _col_widths(x_r - x_l, 10.0)
    top = wy + wh + 14
    y_list = top + 78
    list_bottom = max(_bullets(None, e["short"], 0, y_list, w, LIST, LEAD)[1] for e, w in zip(data.EXPERIENCE, widths))
    HC = round(list_bottom + 24 + (0 if in_lane else FOOT))

    doc = Doc(W, HC + 7, theme, "Experience", _desc())
    add = doc.add
    add(kit.frame(doc, W, HC, 16, inset=17))
    parts.top_strip(doc, W, "XP-5", "Timeline", "4 years in software", "green", True)

    # the tape
    add(kit.well(doc, wx, wy, ww, wh, 10))
    slot = kit.mix(t["well_a"], "#000000", 0.07 if light else 0.4)
    slot_rim = doc.vgrad((0, "#000000", 0.28 if light else 0.7), (0.5, "#000000", 0.04), (1, "#ffffff", 0.5 if light else 0.07))
    note = t["ink2"]
    for ly, name in ((y_work, "Work"), (y_study, "Study")):
        add(rect(ax0 - 4.5, ly + 0.5, ax1 - ax0 + 9, lane_h - 1, 5, slot, slot_rim))
        add(doc.label(name, wx + 15, ly + lane_h / 2 + 3.3, 9, t["ink"]))
    add(doc.label("Timeline", wx + 15, wy + 15, 9, t["ink"]))
    add(doc.label("to scale, by month", wx + 15 + kit.measure("TIMELINE", "bold", 9, 0.09) + 8, wy + 15, 9, note, font="sans", tracking=0.06))

    # year ticks and labels; in the study lane they start right of the note about the earlier degree
    note_end = first_x if (in_lane and early) else ax0
    for year in range(int(t0) + 1, int(t1) + 1):
        xv = X(year)
        add(kit.line(xv, y_work + 2, xv, y_work + lane_h - 2, t["ink3"], 0.8, opacity=0.32))
        if xv > note_end:
            add(kit.line(xv, y_study + 2, xv, y_study + lane_h - 2, t["ink3"], 0.8, opacity=0.32))
        add(kit.line(xv, y_study + lane_h + 2.5, xv, y_study + lane_h + 6, t["ink3"], 0.9, opacity=0.8))
        add(doc.text(str(year), xv, wy + wh - 8.5, 9, "mono", note, "middle", tracking=0.06))

    # work lane
    sweep = None
    for e, a, b in jobs:
        xa, xb = X(a) + 0.75, X(b) - 0.75
        l1, l2 = e.get("clip", (e["org"], e["role"]))      # a clip is only as wide as its months
        if e["end"] is None:
            # the current job runs on past now: a fading tail to the edge of the tape
            tail = doc.hgrad((0, GLOW[e["hue"]], 0.42), (1, GLOW[e["hue"]], 0))
            add(rect(xb - 4, y_work + 2, ax1 + 3 - xb + 4, clip_h, 3.5, tail))
            sweep = (xa, xb - xa)
        add(_clip(doc, xa, y_work + 2, xb - xa, clip_h, e["hue"], l1, l2))

    # study lane: a degree inside the axis is a clip; an earlier one is a note at the left
    for d in on_axis:
        a, b = _dec(d["start"]), _dec(d["end"], True)
        add(_clip(doc, X(a) + 0.75, y_study + 2, X(b) - X(a) - 1.5, clip_h, d["hue"], d["school"], d["degree"], d["dates"]))
    if in_lane:
        for d in early:
            add(kit.path(f"M{f(note_x - 8)} {f(y_study + 10.5)}l-4.2 4.5l4.2 4.5", stroke=note, sw=1.4, cap="round", join="round"))
            add(doc.text(d["degree"], note_x, y_study + 12.8, kit.fit(d["degree"], "bold", 9.5, room), "bold", t["ink"] if light else t["ink2"]))
            add(doc.text(d["school"], note_x, y_study + 23.6, 9, "sans", note))
            add(_dates(doc, d["dates"], note_x + kit.measure(d["school"], "sans", 9) + 8, y_study + 23.6, 9, note))

    # a slow light along the current job
    if sweep:
        sx, sw_ = sweep
        cid = doc.uid("k")
        doc.define(f'<clipPath id="{cid}"><rect x="{f(sx + 1)}" y="{f(y_work + 3)}" width="{f(sw_ - 2)}" height="{f(clip_h - 2)}" rx="3"/></clipPath>')
        band = doc.hgrad((0, "#ffffff", 0), (0.5, "#ffffff", 0.34), (1, "#ffffff", 0))
        doc.css(f"@keyframes xs{{0%{{transform:translateX(-64px)}}62%,100%{{transform:translateX({f(sw_ + 6)}px)}}}}"
                ".xs{animation:xs 6s ease-in-out infinite}")
        add(f'<g clip-path="url(#{cid})"><g transform="translate({f(sx)} {f(y_work + 2)})">'
            f'<rect class="xs mo" width="58" height="{f(clip_h)}" fill="{band}"/></g></g>')

    # now
    px = X(now)
    add(kit.line(px, wy + 17.5, px, y_study + lane_h + 1, t["ink"], 1.3, cap="round"))
    add(kit.path(f"M{f(px - 3.6)} {f(wy + 16.5)}h7.2l-3.6 4.6z", t["ink"]))
    parts.breathe(doc)
    stamp = f"{MONTHS[data.NOW[1] - 1]} {data.NOW[0]}"
    sw9 = _dates_w(stamp, 9)
    add(_dates(doc, stamp, px - 9, wy + 15, 9, note, "end"))
    nw = kit.measure("NOW", "bold", 9, 0.09)
    add(doc.label("Now", px - 9 - sw9 - 7 - nw, wy + 15, 9, t["ink"]))
    add(kit.lamp(doc, px - 9 - sw9 - 7 - nw - 9, wy + 11.8, 3.2, "green", cls="br"))

    # four columns, newest first
    x = x_l
    for e, colw in zip(data.EXPERIENCE, widths):
        add(rect(x, top, colw, 2.6, 1.3, GLOW[e["hue"]]))
        add(_dates(doc, e["dates"], x, top + 18, kit.fit(e["dates"].upper(), "mono", 9.5, colw, 0.06), t["ink2"]))
        add(doc.text(e["role"], x, top + 35, kit.fit(e["role"], "bold", ROLE, colw), "bold", t["ink"]))
        add(doc.text(e["org"], x, top + 50, kit.fit(e["org"], "sans", 11, colw), "sans", t["ink"] if light else t["ink2"]))
        place = _place(e)
        add(doc.text(place, x, top + 62.5, kit.fit(place, "sans", 9.5, colw), "sans", t["ink2"] if light else t["ink3"]))
        m, _ = _bullets(doc, e["short"], x, y_list, colw, LIST, LEAD, t["ink2"], kit.ink(t, e["hue"]))
        add(m)
        x += colw + gap

    # education on a line of its own, when the study lane has no room for it
    if not in_lane:
        yf = list_bottom + 15
        add(kit.line(x_l, yf, x_r, yf, t["ink3"], 1, opacity=0.35))
        add(doc.label("Education", x_l, yf + 20, 9, t["ink"]))
        ex0 = x_l + 112
        ew = (x_r - ex0) / max(len(data.EDUCATION), 1)
        for i, d in enumerate(data.EDUCATION):
            ex = ex0 + i * ew
            add(rect(ex - 9.5, yf + 12.6, 3.4, 3.4, 0.6, kit.ink(t, d["hue"])))
            add(doc.text(d["degree"], ex, yf + 20, kit.fit(d["degree"], "bold", 11, ew - 16), "bold", t["ink"]))
            add(doc.text(d["school"], ex, yf + 34.5, 10.5, "sans", t["ink2"]))
            add(_dates(doc, d["dates"], ex + kit.measure(d["school"], "sans", 10.5) + 9, yf + 34.5, 9.5, t["ink2"]))
    return doc


# -- narrow ----------------------------------------------------------------------

def _narrow(theme: dict) -> Doc:
    W = parts.NARROW
    t = theme
    cx, cw = 14.0, W - 28.0
    tx = cx + 24            # text starts here, right of the colour bar
    tw = cx + cw - 14 - tx
    size, lead = 12.5, 16.5

    # measure the cards
    y = 40.0
    cards = []
    for e in data.EXPERIENCE:
        body = _bullets(None, e["short"], 0, 0, tw, size, lead)[1]
        h = 76 + body + 12
        cards.append((e, y, h))
        y += h + 7
    edu_h = 22 + len(data.EDUCATION) * 39 + 9
    y_edu = y
    HC = round(y_edu + edu_h + 16)

    doc = Doc(W, HC + 7, theme, "Experience", _desc())
    add = doc.add
    add(kit.frame(doc, W, HC, 15, inset=15))
    parts.top_strip(doc, W, "XP-5", "Timeline", "4 years in software", "green", False)

    for e, cy, h in cards:
        add(kit.well(doc, cx, cy, cw, h, 9))
        add(rect(cx + 10, cy + 11, 4, h - 22, 2, GLOW[e["hue"]]))
        add(_dates(doc, e["dates"], tx, cy + 21.5, 10.5, t["ink2"]))
        add(doc.text(e["place"], cx + cw - 14, cy + 21.5, 10.5, "sans", t["ink3"], "end"))
        add(doc.text(e["role"], tx, cy + 40.5, kit.fit(e["role"], "bold", 14.5, tw), "bold", t["ink"]))
        org = f"{e['org']} \u00b7 {e['team']}" if e.get("team") else e["org"]
        add(doc.text(org, tx, cy + 57, kit.fit(org, "sans", 12.5, tw), "sans", t["ink2"]))
        m, _ = _bullets(doc, e["short"], tx, cy + 78, tw, size, lead, t["ink"], GLOW[e["hue"]])
        add(g(m, extra='opacity="0.86"'))

    # education
    add(kit.well(doc, cx, y_edu, cw, edu_h, 9))
    add(rect(cx + 10, y_edu + 11, 4, edu_h - 22, 2, GLOW[data.EDUCATION[0]["hue"]]))
    add(doc.label("Education", tx, y_edu + 21, 10.5, t["ink2"], tracking=0.08))
    for i, d in enumerate(data.EDUCATION):
        yb = y_edu + 41 + i * 39
        add(doc.text(d["degree"], tx, yb, kit.fit(d["degree"], "bold", 13, tw), "bold", t["ink"]))
        add(doc.text(d["school"], tx, yb + 16.5, 12.5, "sans", t["ink2"]))
        add(_dates(doc, d["dates"], cx + cw - 14, yb + 16.5, 10.5, t["ink3"], "end"))
    return doc
