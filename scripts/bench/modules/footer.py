"""The plate at the foot of the page: how the page is made."""
from __future__ import annotations

from .. import data, kit
from ..kit import Doc

LINES = data.FOOTER_LINES
TEXT = " ".join(LINES)


def build(theme: dict, wide: bool) -> Doc:
    t = theme
    if wide:
        W, H = 846.0, 56.0
        doc = Doc(W, H + 6, theme, "How this page is made", TEXT)
        doc.add(kit.chassis(doc, 0, 0, W, H, 12))
        doc.add(kit.screw(doc, 16, H / 2, 3.6, 40), kit.screw(doc, W - 16, H / 2, 3.6, 125))
        doc.add(doc.label("How this page is made", 38, 22.5, 9, t["ink"]))
        doc.add(kit.arrow_ne(W - 47, 15, 8, t["ink3"], 1.6))
        y = 22.5
        x = 38 + kit.measure("HOW THIS PAGE IS MADE", "bold", 9, 0.09) + 14
        for ln in LINES:
            doc.add(doc.text(ln, x, y, 10.5, "sans", t["ink2"]))
            y += 16.5
        return doc
    W = 360.0
    lines = kit.wrap(TEXT, "sans", 12.5, W - 60)
    H = 46 + len(lines) * 17.5 + 6
    doc = Doc(W, H + 6, theme, "How this page is made", TEXT)
    doc.add(kit.chassis(doc, 0, 0, W, H, 12))
    doc.add(doc.label("How this page is made", 30, 27, 10.5, t["ink"], tracking=0.08))
    doc.add(kit.arrow_ne(W - 40, 17, 9, t["ink3"], 1.8))
    for i, ln in enumerate(lines):
        doc.add(doc.text(ln, 30, 49 + i * 17.5, 12.5, "sans", t["ink2"]))
    return doc
