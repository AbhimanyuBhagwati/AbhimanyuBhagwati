"""Section label plates: a slim blank panel with the section number and name."""
from __future__ import annotations

from .. import data, kit
from ..kit import Doc


def build(theme: dict, wide: bool, key: str) -> Doc:
    d = data.SECTIONS[key]
    t = theme
    W, H = (846.0, 34.0) if wide else (360.0, 40.0)
    doc = Doc(W, H + 6, theme, d["title"], f"Section {int(d['n'])}: {d['title']}. {d['note'].capitalize()}.")
    doc.add(kit.chassis(doc, 0, 0, W, H, 10))
    doc.add(kit.screw(doc, 15, H / 2, 3.5, 40), kit.screw(doc, W - 15, H / 2, 3.5, 125))
    gx, gw, gh = (31.0, 34.0, 20.0) if wide else (30.0, 38.0, 24.0)
    gy = (H - gh) / 2
    doc.add(kit.glass(doc, gx, gy, gw, gh, 4.5, shine=False))
    dh = gh - 9
    doc.add(kit.seg7(doc, d["n"], gx + gw / 2 - 0.4, gy + 4.5, dh, "amber", anchor="middle"))
    ts = 11.5 if wide else 13.0
    doc.add(doc.label(d["title"], gx + gw + 13, H / 2 + ts * 0.36, ts, t["ink"], tracking=0.11))
    if wide:
        doc.add(doc.label(d["note"], W - 32, H / 2 + 9 * 0.36, 9.0, t["ink3"], "end", font="sans", tracking=0.07))
    return doc
