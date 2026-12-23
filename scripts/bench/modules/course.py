"""The course: a strip of film with one frame per video.

The frames stand in the order of the course's README, grouped by topic and
coloured by kind of video. A playhead steps along them; frames it has not
reached yet are dimmer.
"""
from __future__ import annotations

from collections import Counter

from .. import data, kit, parts
from ..kit import GLOW, Doc, f, g, rect

LOOP = 12.0      # seconds
PLAY = 11.4      # the playhead crosses every frame in this time, then rests on the last one

C = data.COURSE
GROUPS = C["reel"].split()                                # one string of kind letters per topic
KIND = {k: (name, hue) for k, name, hue in C["kinds"]}
COUNTS = Counter(C["reel"].replace(" ", ""))
TAG, LABEL, STATUS = C["tag"], C["label"], C["status"]

FRAME_GAP = 2.6   # between two frames of one topic
BAND_H = 28.0     # the film: 7 for each row of sprocket holes, 14 for the picture
FRAME_H = 14.0


def build(theme: dict, wide: bool) -> Doc:
    return _wide(theme) if wide else _narrow(theme)


# -- film ---------------------------------------------------------------------------------

def _layout(rows: list[list[int]], x0: float, avail: float, topic_gap: float):
    """Place the frames. rows lists the topics on each row of film.
    Returns (pitch, frame width, frames [(x, row, kind)], spans [(topic, x_start, x_end, row)])."""
    def need(groups):   # frames and topic gaps on one row
        return sum(len(GROUPS[i]) for i in groups), len(groups) - 1
    pitch = min((avail + FRAME_GAP - gaps * topic_gap) / n for n, gaps in map(need, rows))
    fw = pitch - FRAME_GAP
    frames, spans = [], []
    for r, groups in enumerate(rows):
        x = x0
        for gi in groups:
            start = x
            for k in GROUPS[gi]:
                frames.append((x, r, k))
                x += pitch
            spans.append((gi, start, x - FRAME_GAP, r))
            x += topic_gap
    return pitch, fw, frames, spans


def _film(doc: Doc, bx: float, bw: float, band_ys: list[float], frames, spans, fw: float,
          label_size: float, label_dy: float) -> None:
    """Draw the film bands, their frames, the topic names and the playhead."""
    t = doc.t
    add = doc.add
    hole = kit.mix(t["glass"], "#ffffff", 0.26)
    for by in band_ys:
        add(kit.glass(doc, bx, by, bw, BAND_H, 4, shine=False))
        for hy in (by + 3.6, by + BAND_H - 3.6):
            add(f'<path d="M{f(bx + 5)} {f(hy)}H{f(bx + bw - 4)}" stroke="{hole}" stroke-width="2.2" '
                f'stroke-dasharray="3 4.7"/>')
    fills = {k: doc.vgrad((0, kit.mix(GLOW[h], "#ffffff", 0.2)), (1, kit.mix(GLOW[h], "#000000", 0.14)))
             for k, (_, h) in KIND.items()}
    fy = (BAND_H - FRAME_H) / 2
    for x, r, k in frames:
        add(rect(x, band_ys[r] + fy, fw, FRAME_H, 1.7, fills[k]))

    # topic names under their frames; if two would touch, fall back to numbers for all
    def extents(names):
        out = []
        for (gi, a, b, r), name in zip(spans, names):
            w = kit.measure(name, "sans", label_size)
            out.append((r, (a + b) / 2 - w / 2, (a + b) / 2 + w / 2))
        return out
    names = list(C["topics"])
    ext = extents(names)
    clash = any(ext[i][0] == ext[i + 1][0] and ext[i + 1][1] - ext[i][2] < 4 for i in range(len(ext) - 1))
    clash = clash or any(lo < bx + 1 or hi > bx + bw - 1 for _, lo, hi in ext)
    if clash:
        names = [str(i + 1) for i in range(len(names))]
    for (gi, a, b, r), name in zip(spans, names):
        y = band_ys[r] + BAND_H
        add(kit.line(a, y + 5, b, y + 5, t["ink3"], 1, opacity=0.75))
        add(doc.text(name, (a + b) / 2, y + label_dy, label_size, "sans", t["ink2"], "middle"))

    # the playhead: one group that jumps from frame to frame. In its own coordinates the
    # current frame has its top-left corner at 0,0. Where nothing animates at all, the
    # transform attribute leaves it on the last frame, with every frame lit.
    stops = []
    for i, (x, r, _) in enumerate(frames):
        pct = i * (PLAY / len(frames)) / LOOP * 100
        stops.append(f"{pct:.2f}%{{transform:translate({f(x)}px,{f(band_ys[r] + fy)}px)}}")
    lx, lr = frames[-1][0], frames[-1][1]
    stops.append(f"100%{{transform:translate({f(lx)}px,{f(band_ys[lr] + fy)}px)}}")
    rest = f'transform="translate({f(lx)} {f(band_ys[lr] + fy)})"'
    doc.css(f"@keyframes ph{{{''.join(stops)}}}.ph{{animation:ph {f(LOOP)}s steps(1,end) infinite}}")
    cid = doc.uid("k")
    doc.define(f'<clipPath id="{cid}">' + "".join(
        f'<rect x="{f(bx + 1)}" y="{f(by + 1)}" width="{f(bw - 2)}" height="{f(BAND_H - 2)}" rx="3"/>' for by in band_ys)
        + "</clipPath>")
    shade = [rect(fw + FRAME_GAP / 2, -fy, 2000, BAND_H, 0, "#000000", opacity=0.55)]
    for by in band_ys[1:]:   # the rows of film below the one being played
        shade.append(rect(-1000, by - band_ys[0] - fy, 2000, BAND_H, 0, "#000000", opacity=0.55))
    add(f'<g clip-path="url(#{cid})">{g(*shade, cls="ph mo", extra=rest)}</g>')
    amber = GLOW["amber"]
    add(g(rect(-2.6, -2.6, fw + 5.2, FRAME_H + 5.2, 3.6, "none", "#ffffff", 3.4, opacity=0.2),
          rect(-1.4, -1.4, fw + 2.8, FRAME_H + 2.8, 2.6, "none", "#ffffff", 1.4),
          kit.path(f"M{f(fw / 2 - 3.4)} {f(-fy - 5.2)}h6.8l-3.4 4.4z", amber),
          cls="ph mo", extra=rest))


def _legend_item(doc: Doc, x: float, y: float, k: str, size: float) -> tuple[str, float]:
    """A swatch, the kind's name and how many videos it has. y is the baseline. Returns (markup, width)."""
    t = doc.t
    name, hue = KIND[k]
    s = size * 0.86
    nw = kit.measure(name, "sans", size)
    cw = kit.measure(str(COUNTS[k]), "bold", size)
    m = (rect(x, y - s + 0.6, s, s, 1.8, GLOW[hue])
         + doc.text(name, x + s + 5, y, size, "sans", t["ink2"])
         + doc.text(str(COUNTS[k]), x + s + 5 + nw + 4.5, y, size, "bold", t["ink"]))
    return m, s + 5 + nw + 4.5 + cw


def _facts() -> list[tuple[str, str, str]]:
    """(word before the number, number, word after it). The README says "about five and a half hours"."""
    return [("about" if label == "hours" else "", value, label) for value, label in C["facts"]]


def _title_lines() -> list[str]:
    head, _, tail = C["title"].partition(", ")
    return [head + ",", tail] if tail else [head]


# -- wide -----------------------------------------------------------------------------------

def _wide(theme: dict) -> Doc:
    W, HC = parts.WIDE, 196
    t = theme
    doc = Doc(W, HC + 7, theme, C["title"], C["alt"])
    add = doc.add
    add(kit.frame(doc, W, HC, 16, inset=17))
    parts.top_strip(doc, W, TAG, LABEL, STATUS, "green", True)

    lines = _title_lines()
    for i, ln in enumerate(lines):
        add(doc.text(ln, 37, 64 + i * 25, 22, "bold", t["ink"], tracking=-0.01))
    add(kit.arrow_ne(37 + kit.measure(lines[-1], "bold", 22, -0.01) + 8, 73.5, 9, t["ink3"], 1.7))

    # the three facts, in one window, read as a sentence
    H, ws, gap_w, gap_g = 20.0, 9.0, 6.0, 26.0
    def word_w(s):
        return kit.measure(s.upper(), "bold", ws, 0.09)
    widths = [(word_w(pre) + gap_w if pre else 0) + kit.seg7_width(val, H) + gap_w + word_w(post)
              for pre, val, post in _facts()]
    gw = sum(widths) + gap_g * (len(widths) - 1) + 36
    gx, gy, gh = W - 22 - gw, 46, 46
    add(kit.glass(doc, gx, gy, gw, gh, 8))
    x, yb = gx + 18, gy + (gh + H) / 2
    for i, (pre, val, post) in enumerate(_facts()):
        if i:
            add(kit.line(x - gap_g / 2, gy + 11, x - gap_g / 2, gy + gh - 11, "#ffffff", 1, opacity=0.14))
        if pre:
            add(doc.text(pre.upper(), x, yb - 0.6, ws, "bold", t["lit2"], tracking=0.09))
            x += word_w(pre) + gap_w
        add(kit.seg7(doc, val, x, yb - H, H, "amber"))
        x += kit.seg7_width(val, H) + gap_w
        add(doc.text(post.upper(), x, yb - 0.6, ws, "bold", t["lit2"], tracking=0.09))
        x += word_w(post) + gap_g

    # the film
    wx, wy, ww, wh = 22, 104, W - 44, 60
    add(kit.well(doc, wx, wy, ww, wh, 9))
    bx, bw = wx + 8, ww - 16
    _, fw, frames, spans = _layout([list(range(len(GROUPS)))], bx + 10, bw - 20, 7.5)
    _film(doc, bx, bw, [wy + 9], frames, spans, fw, 9.0, 16.5)

    # what the colours mean
    items = [_legend_item(doc, 0, 0, k, 10)[1] for k, _, _ in C["kinds"]]
    gap = 24.0
    x = (W - sum(items) - gap * (len(items) - 1)) / 2
    for (k, _, _), w in zip(C["kinds"], items):
        add(_legend_item(doc, x, wy + wh + 18.5, k, 10)[0])
        x += w + gap
    return doc


# -- narrow ---------------------------------------------------------------------------------

def _narrow(theme: dict) -> Doc:
    W = parts.NARROW
    t = theme
    rows = [[0, 1, 2], [3, 4, 5], [6, 7, 8]]
    row_pitch = 55.0
    wy = 182.0
    wh = 10 + len(rows) * row_pitch - 6
    y_leg = wy + wh + 21
    HC = y_leg + 2 * 19 + 17
    doc = Doc(W, HC + 7, theme, C["title"], C["alt"])
    add = doc.add
    add(kit.frame(doc, W, HC, 15, inset=15))
    parts.top_strip(doc, W, TAG, LABEL, STATUS, "green", False)

    lines = _title_lines()
    for i, ln in enumerate(lines):
        add(doc.text(ln, 31, 68 + i * 26, 23, "bold", t["ink"], tracking=-0.01))
    add(kit.arrow_ne(31 + kit.measure(lines[-1], "bold", 23, -0.01) + 8, 77, 10, t["ink3"], 1.9))

    # the three facts: number above, word below. Each cell is as wide as its words need.
    gx, gy, gw, gh = 14, 110, W - 28, 60
    add(kit.glass(doc, gx, gy, gw, gh, 9))
    H, ws = 22.0, 10.0
    def word_w(s):
        return kit.measure(s.upper(), "bold", ws, 0.09)
    need = [max((word_w(pre) + 6 if pre else 0) + kit.seg7_width(val, H), word_w(post)) for pre, val, post in _facts()]
    spare = (gw - sum(need)) / len(need)
    x = gx
    for i, (pre, val, post) in enumerate(_facts()):
        cell = need[i] + spare
        cx = x + cell / 2
        if i:
            add(kit.line(x, gy + 12, x, gy + gh - 12, "#ffffff", 1, opacity=0.14))
        pw = word_w(pre) + 6 if pre else 0
        dw = kit.seg7_width(val, H)
        x0 = cx - (pw + dw) / 2
        if pre:
            add(doc.text(pre.upper(), x0, gy + 11 + H - 0.6, ws, "bold", t["lit2"], tracking=0.09))
        add(kit.seg7(doc, val, x0 + pw, gy + 11, H, "amber"))
        add(doc.text(post.upper(), cx, gy + gh - 10.5, ws, "bold", t["lit2"], "middle", tracking=0.09))
        x += cell

    # the film, three rows
    wx, ww = 14, W - 28
    add(kit.well(doc, wx, wy, ww, wh, 9))
    bx, bw = wx + 8, ww - 16
    _, fw, frames, spans = _layout(rows, bx + 9, bw - 18, 8.0)
    _film(doc, bx, bw, [wy + 10 + r * row_pitch for r in range(len(rows))], frames, spans, fw, 10.0, 16.5)

    # what the colours mean: two columns, read downwards
    kinds = [k for k, _, _ in C["kinds"]]
    per = (len(kinds) + 1) // 2
    for i, k in enumerate(kinds):
        add(_legend_item(doc, 31.0 + (i // per) * 152, y_leg + (i % per) * 19, k, 11)[0])
    return doc
