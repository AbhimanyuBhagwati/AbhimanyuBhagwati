"""The three link keys under the main console: portfolio, LinkedIn, email.

They sit side by side, each a third of the column, with no space between the
images, so every file is a third of the row and carries part of the gaps.
"""
from __future__ import annotations

from .. import data, kit
from ..kit import GLOW, Doc


def build(theme: dict, wide: bool, key: str) -> Doc:
    i = next(n for n, k in enumerate(data.KEYS) if k["key"] == key)
    d = data.KEYS[i]
    t = theme
    row, gap = (846.0, 10.0) if wide else (360.0, 8.0)
    cw = row / 3                      # this file's share of the row
    kw = (row - 2 * gap) / 3          # the key itself
    x = i * (kw + gap) - i * cw       # where the key starts inside this file
    kh = 50.0 if wide else 54.0
    doc = Doc(cw, kh + 9, theme, d["label"], f"{d['label']}: {d['sub']}")
    hue = d["hue"]
    doc.add(kit.key(doc, x, 1, kw, kh, 10, hue))
    ink = "#1B1A18" if hue else t["ink"]
    ink2 = kit.mix(GLOW[hue], "#000000", 0.62) if hue else t["ink2"]
    if wide:
        doc.add(doc.text(d["label"], x + 20, 24.5, 16, "bold", ink, tracking=-0.005))
        doc.add(doc.text(d["sub"], x + 20, 39.5, 9.6, "mono", ink2))
        doc.add(kit.arrow_ne(x + kw - 31, 20, 11, ink, 2.0))
    else:
        size = kit.fit(d["label"], "bold", 15.5, kw - 34)
        lw = kit.measure(d["label"], "bold", size)
        x0 = x + (kw - lw - 13) / 2
        doc.add(doc.text(d["label"], x0, 33.5, size, "bold", ink))
        doc.add(kit.arrow_ne(x0 + lw + 5, 22.5, 7.5, ink, 1.7))
    return doc
