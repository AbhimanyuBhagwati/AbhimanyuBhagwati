"""easyloops' instrument: the model bench.

The table from the README ("Measured example"): what each local model scored on
tool use, plan JSON and code repair, and how fast it generates. A lamp is green
for 1.0, amber for a partial score and red for 0.0. The last line is the routing
the bench derived from those scores.

Motion, on a 12 second loop: a probe walks down the models; each row's lamps and
its speed bar light as it passes; the red lamp of the model with no tool support
blinks; then the routing lights. With motion off the finished table is shown.
"""
from __future__ import annotations

from .. import data, kit, parts
from ..kit import GLOW, Doc, f, g, rect

LOOP = 12.0
P0, DT = 0.6, 0.9          # the probe reaches the first row at P0 and spends DT seconds on each
END = 11.64                # everything stays lit until here, then resets
BAR_HUE = "blue"
NARROW_INST_H = 312.0


def _pc(seconds: float) -> str:
    return f"{seconds / LOOP * 100:.2f}%"


def _key_css(doc: Doc, name: str, stops: list[tuple[float, object]], prop: str = "opacity",
             base: object | None = None, timing: str = "linear") -> None:
    """Keyframes from (second, value) stops. The first value holds from the start of
    the loop and the last one to its end. `base` is the value when motion is off."""
    frames = [f"0%{{{prop}:{stops[0][1]}}}"] + [f"{_pc(s)}{{{prop}:{v}}}" for s, v in stops] + [f"100%{{{prop}:{stops[-1][1]}}}"]
    start = f"{prop}:{base};" if base is not None else ""
    doc.css(f"@keyframes {name}{{{''.join(frames)}}}.{name}{{{start}animation:{name} {f(LOOP)}s {timing} infinite}}")


def _lit(doc: Doc, name: str, t_on: float) -> str:
    """Dark until t_on, then lit until the loop resets. Returns the classes to put on the element."""
    _key_css(doc, name, [(t_on, 0), (t_on + 0.14, 1), (END, 1), (END + 0.18, 0)], base=0)
    return name + " rm"


def _alarm(doc: Doc, name: str, t_on: float, t_blink: float) -> str:
    """Lit at t_on, and from t_blink it dips three times: the finding the bench exists to catch."""
    stops = [(t_on, 0), (t_on + 0.14, 1), (t_blink, 1)]
    for i in range(3):
        t = t_blink + 0.46 * i
        stops += [(t + 0.2, 0.14), (t + 0.4, 1)]
    stops += [(END, 1), (END + 0.18, 0)]
    _key_css(doc, name, stops, base=0)
    return name + " rm"


def _grow(doc: Doc, name: str, t_on: float) -> str:
    """A bar that grows from its left end at t_on. Full length when motion is off."""
    _key_css(doc, name, [(t_on, "scaleX(0)"), (t_on + 0.42, "scaleX(1)"), (END, "scaleX(1)"), (END + 0.16, "scaleX(0)")],
             prop="transform", timing="cubic-bezier(.2,.7,.3,1)")
    return name


def _probe_css(doc: Doc, rows: int, pitch: float) -> str:
    """The row highlight: it jumps from row to row, then goes dark."""
    frames = ["0%{opacity:0;transform:translateY(0)}"]
    for i in range(rows):
        frames.append(f"{_pc(P0 + i * DT)}{{opacity:1;transform:translateY({f(i * pitch)}px)}}")
    frames.append(f"{_pc(P0 + rows * DT)}{{opacity:0;transform:translateY({f((rows - 1) * pitch)}px)}}")
    frames.append("100%{opacity:0;transform:translateY(0)}")
    doc.css(f"@keyframes pr{{{''.join(frames)}}}.pr{{opacity:0;animation:pr {f(LOOP)}s steps(1,end) infinite}}")
    return "pr mo"


def _hue(score: float) -> str:
    return "green" if score >= 1.0 else "red" if score <= 0.0 else "amber"


def _bar(doc: Doc, x: float, y: float, w: float, h: float, share: float, cls: str) -> str:
    col = GLOW[BAR_HUE]
    fill = doc.hgrad((0, kit.mix(col, "#000000", 0.25)), (1, col))
    return (rect(x, y, w, h, h / 2, "#ffffff", opacity=0.09)
            + f'<g transform="translate({f(x)} {f(y)})"><rect width="{f(max(w * share, h))}" height="{f(h)}" rx="{f(h / 2)}" '
              f'fill="{fill}" class="{cls}"/></g>')


def _routing(doc: Doc, bench: dict, when: dict[str, float]) -> list[tuple[str, str, str]]:
    """(label, model, classes) for the two routing decisions the README shows."""
    return [("plan", bench["plan"], _lit(doc, "rp", when["plan"])), ("work", bench["work"], _lit(doc, "rw", when["work"]))]


def build(theme: dict, wide: bool) -> Doc:
    return _wide(theme) if wide else _narrow(theme)


# -- wide ------------------------------------------------------------------------

def _wide(theme: dict) -> Doc:
    doc, (x, y, w, h) = parts.tool_frame(theme, True, "easyloops")
    t = theme
    bench = data.TOOLS["easyloops"]["bench"]
    rows = bench["rows"]
    add = doc.add
    add(kit.glass(doc, x, y, w, h, 9))
    x0, iw = x + 16, w - 32
    pitch, y_head, y_row = 14.5, y + 19.5, y + 37.0
    cols = [178.0, 234.0, 306.0]                 # centres of the three score columns
    bar_x, bar_w = x0 + 356, 88.0
    top = max(r[4] for r in rows)
    t_route = {"plan": P0 + len(rows) * DT + 1.7, "work": P0 + len(rows) * DT + 2.3}

    add(doc.text("MODEL BENCH", x0, y_head, 10, "mono", GLOW["amber"], tracking=0.12))
    for c, name in zip(cols, bench["cols"]):
        add(doc.label(name, x0 + c, y_head - 0.3, 9, t["lit3"], "middle"))
    add(doc.label("tok/s", bar_x, y_head - 0.3, 9, t["lit3"]))

    # the probe, and the rows the routing picks
    hl = rect(0, 0, iw + 16, pitch, 3, "#ffffff", opacity=0.075) + kit.path("M1.4 4.3l4.2 2.95l-4.2 2.95z", GLOW["amber"])
    add(g(g(hl, cls=_probe_css(doc, len(rows), pitch)), tx=x0 - 8, ty=y_row - 10.6))
    for label, model in (("plan", bench["plan"]), ("work", bench["work"])):
        i = [r[0] for r in rows].index(model)
        parts.flash_css(doc, "f" + label[0], [t_route[label]], LOOP, hold=0.9)
        add(g(rect(x0 - 8, y_row - 10.6 + i * pitch, iw + 16, pitch, 3, GLOW["amber"], opacity=0.17), cls=f"f{label[0]} mo"))

    for i, (model, tools, plan, repair, tps, note) in enumerate(rows):
        yb = y_row + i * pitch
        t_row = P0 + i * DT
        add(doc.text(model, x0, yb, 11, "mono", t["lit"]))
        for k, (c, score) in enumerate(zip(cols, (tools, plan, repair))):
            hue = _hue(score)
            failed_tools = k == 0 and score <= 0.0
            t_on = t_row + 0.12 + 0.22 * k
            cls = _alarm(doc, f"s{i}{k}", t_on, P0 + len(rows) * DT + 0.15) if failed_tools else _lit(doc, f"s{i}{k}", t_on)
            add(parts.led(doc, x0 + c - 11, yb - 3.7, 3.3, hue, cls))
            add(g(doc.text(f"{score:.1f}", x0 + c - 2.6, yb, 9.5, "mono", t["lit2"] if score >= 1.0 else GLOW[hue]), cls=cls))
            if failed_tools:
                add(g(doc.text(note, x0 + kit.measure(model, "mono", 11) + 8, yb, 9.5, "mono", GLOW["red"]), cls=cls))
        add(_bar(doc, bar_x, yb - 6.3, bar_w, 5, tps / top, _grow(doc, f"b{i}", t_row + 0.56)))
        add(g(doc.text(str(tps), x0 + iw, yb, 11, "mono", t["lit"], "end"), cls=_lit(doc, f"n{i}", t_row + 0.66)))

    # the routing the bench derived
    y_rule, yr = y_row + (len(rows) - 1) * pitch + 8, y + h - 13.5
    add(kit.line(x0, y_rule, x0 + iw, y_rule, "#ffffff", 1, opacity=0.1))
    cx = x0
    for label, model, cls in _routing(doc, bench, t_route):
        lw = kit.measure(label.upper(), "bold", 9, 0.09)
        add(doc.label(label, cx, yr - 0.3, 9, t["lit3"]))
        add(kit.arrow_r(cx + lw + 6, yr - 3.3, 11, t["lit3"], 1.1, 2.6))
        nx = cx + lw + 24
        add(g(doc.text(model, nx, yr, 11, "mono", GLOW["amber"]), cls=cls))
        cx = nx + kit.measure(model, "mono", 11) + 22
    add(doc.text(bench["machine"].upper(), x0 + iw, yr, 9.5, "mono", t["lit3"], "end", tracking=0.06))
    return doc


# -- narrow ----------------------------------------------------------------------

def _narrow(theme: dict) -> Doc:
    doc, (x, y, w, h) = parts.tool_frame(theme, False, "easyloops", inst_h=NARROW_INST_H)
    t = theme
    bench = data.TOOLS["easyloops"]["bench"]
    rows = bench["rows"]
    add = doc.add
    add(kit.glass(doc, x, y, w, h, 10))
    x0, iw = x + 15, w - 30
    pitch, y_head, y_row = 33.0, y + 47.0, y + 68.0
    cols = [190.0, 234.0, 279.0]
    top = max(r[4] for r in rows)
    unit_w = kit.measure("tok/s", "mono", 10)
    bar_w = iw - unit_w - 5 - kit.measure(str(top), "mono", 11.5) - 10
    t_route = {"plan": P0 + len(rows) * DT + 1.7, "work": P0 + len(rows) * DT + 2.3}

    add(doc.text("MODEL BENCH", x0, y + 26, 11.5, "mono", GLOW["amber"], tracking=0.1))
    add(doc.text(bench["machine"].upper(), x0 + iw, y + 26, 10, "mono", t["lit3"], "end", tracking=0.06))
    for c, name in zip(cols, bench["cols"]):
        add(doc.label(data.TOOLS["easyloops"]["heads_narrow"][name], x0 + c, y_head, 10, t["lit3"], "middle", tracking=0.05))
    # there is no room for the scores themselves on a phone, so say what each lamp colour stands for
    lx = x0
    for score in sorted({v for r in rows for v in r[1:4]}, reverse=True):
        add(parts.led(doc, lx + 4, y_head - 3.6, 3.5, _hue(score), halo=2.0))
        add(doc.text(f"{score:.1f}", lx + 12, y_head, 10, "mono", t["lit3"]))
        lx += 12 + kit.measure("0.0", "mono", 10) + 11

    hl = rect(0, 0, iw + 16, 31, 4, "#ffffff", opacity=0.075)
    add(g(g(hl, cls=_probe_css(doc, len(rows), pitch)), tx=x0 - 8, ty=y_row - 13))
    for label, model in (("plan", bench["plan"]), ("work", bench["work"])):
        i = [r[0] for r in rows].index(model)
        parts.flash_css(doc, "f" + label[0], [t_route[label]], LOOP, hold=0.9)
        add(g(rect(x0 - 8, y_row - 13 + i * pitch, iw + 16, 31, 4, GLOW["amber"], opacity=0.17), cls=f"f{label[0]} mo"))

    for i, (model, tools, plan, repair, tps, note) in enumerate(rows):
        yb = y_row + i * pitch
        t_row = P0 + i * DT
        add(doc.text(model, x0, yb, 12.5, "mono", t["lit"]))
        for k, (c, score) in enumerate(zip(cols, (tools, plan, repair))):
            failed_tools = k == 0 and score <= 0.0
            t_on = t_row + 0.12 + 0.22 * k
            cls = _alarm(doc, f"s{i}{k}", t_on, P0 + len(rows) * DT + 0.15) if failed_tools else _lit(doc, f"s{i}{k}", t_on)
            add(parts.led(doc, x0 + c, yb - 4.4, 4.2, _hue(score), cls))
            if failed_tools:
                add(g(doc.text(note, x0 + kit.measure(model, "mono", 12.5) + 8, yb - 0.3, 10, "mono", GLOW["red"]), cls=cls))
        y2 = yb + 14.5
        add(_bar(doc, x0, y2 - 6.2, bar_w, 4.4, tps / top, _grow(doc, f"b{i}", t_row + 0.56)))
        add(doc.text("tok/s", x0 + iw, y2, 10, "mono", t["lit3"], "end"))
        add(g(doc.text(str(tps), x0 + iw - unit_w - 5, y2, 11.5, "mono", t["lit"], "end"), cls=_lit(doc, f"n{i}", t_row + 0.66)))

    y_rule = y_row + (len(rows) - 1) * pitch + 14.5 + 12.5
    add(kit.line(x0, y_rule, x0 + iw, y_rule, "#ffffff", 1, opacity=0.1))
    routing = _routing(doc, bench, t_route)
    lw = max(kit.measure(label.upper(), "bold", 10, 0.08) for label, _, _ in routing)
    for j, (label, model, cls) in enumerate(routing):
        yr = y_rule + 19.5 + j * 19.5
        add(doc.label(label, x0, yr - 0.3, 10, t["lit3"], tracking=0.08))
        add(kit.arrow_r(x0 + lw + 7, yr - 4, 13, t["lit3"], 1.2, 3))
        add(g(doc.text(model, x0 + lw + 29, yr, 12.5, "mono", GLOW["amber"]), cls=cls))
    return doc
