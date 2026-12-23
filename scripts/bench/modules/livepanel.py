"""The Live panel: a year of public contributions as an LED matrix, the latest
pushes, and the result of the page's self-test. Its data comes from
data/live.json and data/selftest.json, which a GitHub Action refreshes daily."""
from __future__ import annotations

import datetime

from .. import data, kit, parts
from ..kit import GLOW, Doc, f, g

MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
LEVEL_OPACITY = [0.11, 0.36, 0.58, 0.8, 1.0]


def _day(s: str) -> datetime.date:
    return datetime.date.fromisoformat(s)


def _short(s: str) -> str:
    d = _day(s)
    return f"{d.day} {MONTHS[d.month - 1]}"


def _long(s: str) -> str:
    d = _day(s)
    return f"{d.day} {MONTHS[d.month - 1].capitalize()} {d.year}"


def _matrix(doc: Doc, weeks: list[str], first: datetime.date, x0: float, y0: float, pitch: float,
            label_y: float, label_size: float, every: int = 1) -> str:
    """The LED matrix: one column per week, Sunday at the top."""
    col = GLOW["green"]
    by_level: dict[int, list[str]] = {i: [] for i in range(5)}
    labels, last_label, prev_month = [], -9, None
    start_weekday = (first.weekday() + 1) % 7      # Sunday = 0
    for wi, week in enumerate(weeks):
        offset = start_weekday if wi == 0 else 0
        for di, ch in enumerate(week):
            by_level[int(ch)].append(f"M{f(x0 + wi * pitch)} {f(y0 + (di + offset) * pitch)}h.01")
        monday = first + datetime.timedelta(days=wi * 7 - start_weekday + 6)   # the last day of this week
        if monday.month != prev_month:
            if prev_month is not None and wi - last_label >= 3 and wi < len(weeks) - 1 and monday.month % every == 1 % every:
                labels.append(doc.text(MONTHS[monday.month - 1], x0 + wi * pitch - pitch * 0.32, label_y, label_size,
                                       "mono", doc.t["lit3"], tracking=0.06))
                last_label = wi
            prev_month = monday.month
    out = []
    for level, d in by_level.items():
        if d:
            out.append(f'<path d="{"".join(d)}" stroke="{col}" stroke-width="{f(pitch * 0.7)}" stroke-linecap="round" '
                       f'opacity="{f(LEVEL_OPACITY[level])}"/>')
    # today: the last dot breathes
    wi = len(weeks) - 1
    di = len(weeks[-1]) - 1 + (start_weekday if wi == 0 else 0)
    parts.breathe(doc)
    out.append(kit.circle(x0 + wi * pitch, y0 + di * pitch, pitch * 0.62, "none", GLOW["white"], 1.1, cls="br"))
    return "".join(out) + "".join(labels)


def _scan(doc: Doc, x0: float, y0: float, width: float, height: float, pitch: float) -> str:
    """A soft band of light that crosses the matrix once per loop."""
    band = doc.hgrad((0, "#ffffff", 0), (0.5, "#ffffff", 0.1), (1, "#ffffff", 0))
    bw = pitch * 5
    doc.css(f"@keyframes sc{{0%{{transform:translateX(0);opacity:0}}4%{{opacity:1}}46%{{opacity:1}}"
            f"50%,100%{{transform:translateX({f(width - bw)}px);opacity:0}}}}"
            f".sc{{opacity:0;animation:sc 12s linear infinite}}")
    return g(kit.rect(0, 0, bw, height, pitch / 2, band, cls="sc mo"), tx=x0 - pitch / 2, ty=y0 - pitch / 2)


def _desc(live: dict, test: dict) -> str:
    cal = live.get("calendar", {})
    s = []
    if cal:
        s.append(f"{cal['total']} public contributions in the last {len(cal['weeks'])} weeks, shown as a matrix of lamps.")
    if live.get("pushes"):
        s.append("Latest pushes: " + ", ".join(f"{p['repo']} ({_short(p['date']).title()})" for p in live["pushes"][:4]) + ".")
    if test:
        s.append(f"Self-test: {test['passed']} of {test['total']} figures on this page match the README they come from, "
                 f"checked {_long(test['checked'])}.")
    if live.get("generated"):
        s.append(f"Updated {_long(live['generated'])}.")
    return " ".join(s)


def build(theme: dict, wide: bool) -> Doc:
    live, test = data.live(), data.selftest()
    cal = live.get("calendar") or {"total": 0, "weeks": ["0000000"] * 53, "first": "2026-01-04"}
    first = _day(cal["first"])
    weeks = cal["weeks"]
    pushes = live.get("pushes", [])[:4]
    ok = bool(test) and not test.get("failed")
    updated = _long(live["generated"]) if live.get("generated") else ""
    return (_wide if wide else _narrow)(theme, live, test, cal, first, weeks, pushes, ok, updated)


def _selftest_lines(test: dict) -> tuple[str, str]:
    if not test:
        return "not run yet", ""
    return (f"{test['passed']} of {test['total']} figures match",
            f"their source READMEs, {_short(test['checked']).title()}")


def _wide(t, live, test, cal, first, weeks, pushes, ok, updated) -> Doc:
    W, HC = parts.WIDE, 208.0
    doc = Doc(W, HC + 7, t, "Live", _desc(live, test))
    add = doc.add
    add(kit.frame(doc, W, HC, 16, inset=17))
    parts.top_strip(doc, W, "LV-7", "Activity", f"Updated {updated}" if updated else "", "green", True)

    gx, gy, gw, gh = 22.0, 44.0, 548.0, HC - 44.0 - 22.0
    add(kit.glass(doc, gx, gy, gw, gh, 10))
    pitch = 9.7
    mw = (len(weeks) - 1) * pitch
    x0 = gx + (gw - mw) / 2
    y0 = gy + 44
    add(doc.text("PUBLIC CONTRIBUTIONS", x0 - pitch / 2, gy + 25, 9.6, "mono", t["lit2"], tracking=0.1))
    add(doc.text(f"LAST {len(weeks)} WEEKS", x0 - pitch / 2 + kit.measure("PUBLIC CONTRIBUTIONS", "mono", 9.6, 0.1) + 12,
                 gy + 25, 9.6, "mono", t["lit3"], tracking=0.1))
    add(kit.seg7(doc, str(cal["total"]), x0 + mw + pitch / 2, gy + 12, 15, "green", anchor="end"))
    add(_matrix(doc, weeks, first, x0, y0, pitch, y0 + 7 * pitch + 9.5, 9.0))
    add(_scan(doc, x0, y0, mw + pitch, 7 * pitch, pitch))

    rx = 592.0
    add(doc.label("Latest pushes", rx, 57, 9, t["ink"]))
    y = 76.0
    for p in pushes:
        add(doc.text(_short(p["date"]), rx, y, 9.6, "mono", t["ink3"]))
        size = kit.fit(p["repo"], "bold", 11.2, W - 30 - rx - 50)
        add(doc.text(p["repo"], rx + 50, y, size, "bold", t["ink"]))
        y += 16.5
    add(kit.line(rx, 136.5, W - 30, 136.5, t["rule"]))
    add(kit.lamp(doc, rx + 4, 151.5, 3.8, "green" if ok else "red", cls="br"))
    add(doc.label("Self-test", rx + 15, 155, 9, t["ink"]))
    l1, l2 = _selftest_lines(test)
    add(doc.text(l1, rx, 172, 11, "sans", t["ink"]))
    add(doc.text(l2, rx, 186, 10.5, "sans", t["ink2"]))
    return doc


def _narrow(t, live, test, cal, first, weeks, pushes, ok, updated) -> Doc:
    W = parts.NARROW
    gx, gy, gw = 14.0, 40.0, W - 28.0
    pitch = (gw - 26) / (len(weeks) - 1)
    mw = (len(weeks) - 1) * pitch
    x0 = gx + (gw - mw) / 2
    y0 = gy + 46
    gh = 46 + 7 * pitch + 26
    l1, l2 = _selftest_lines(test)
    one_line = kit.measure(f"{l1} {l2}", "sans", 12.5) < W - 60
    y_push = gy + gh + 25
    y_rule = y_push + 16 + len(pushes) * 21
    HC = y_rule + (56 if one_line else 73)
    doc = Doc(W, HC + 7, t, "Live", _desc(live, test))
    add = doc.add
    add(kit.frame(doc, W, HC, 15, inset=15))
    parts.top_strip(doc, W, "LV-7", "Activity", f"Updated {updated}" if updated else "", "green", False)

    add(kit.glass(doc, gx, gy, gw, gh, 10))
    add(doc.text("PUBLIC CONTRIBUTIONS", x0 - pitch / 2, gy + 21, 10.4, "mono", t["lit2"], tracking=0.08))
    add(doc.text(f"LAST {len(weeks)} WEEKS", x0 - pitch / 2, gy + 35, 10, "mono", t["lit3"], tracking=0.08))
    add(kit.seg7(doc, str(cal["total"]), x0 + mw + pitch / 2, gy + 14, 19, "green", anchor="end"))
    add(_matrix(doc, weeks, first, x0, y0, pitch, y0 + 7 * pitch + 9, 10.0, every=2))
    add(_scan(doc, x0, y0, mw + pitch, 7 * pitch, pitch))

    rx = 30.0
    add(doc.label("Latest pushes", rx, y_push, 10.5, t["ink"], tracking=0.08))
    y = y_push + 23
    for p in pushes:
        add(doc.text(_short(p["date"]), rx, y, 11, "mono", t["ink3"]))
        size = kit.fit(p["repo"], "bold", 13.2, W - 30 - rx - 58)
        add(doc.text(p["repo"], rx + 58, y, size, "bold", t["ink"]))
        y += 21
    add(kit.line(rx, y_rule, W - 30, y_rule, t["rule"]))
    add(kit.lamp(doc, rx + 4.5, y_rule + 16.5, 4.2, "green" if ok else "red", cls="br"))
    add(doc.label("Self-test", rx + 17, y_rule + 20.3, 10.5, t["ink"], tracking=0.08))
    if one_line:
        add(doc.text(f"{l1} {l2}", rx, y_rule + 40, 12.5, "sans", t["ink2"]))
    else:
        add(doc.text(l1, rx, y_rule + 40, 12.5, "sans", t["ink"]))
        add(doc.text(l2, rx, y_rule + 57, 12.5, "sans", t["ink2"]))
    return doc
