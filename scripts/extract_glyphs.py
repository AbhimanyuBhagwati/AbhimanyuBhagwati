#!/usr/bin/env python3
"""Turn the variable fonts into small glyph tables the SVG builders can use.

Dev-time only: needs `pip install fonttools uharfbuzz` and the three OFL fonts
(Space Grotesk, Inter, JetBrains Mono from github.com/google/fonts).

    python scripts/extract_glyphs.py /path/to/font/dir

Writes scripts/fonts/<style>.json. Each table holds, for every character we
use, its advance and outline (SVG path, 1000 units per em, y pointing down),
plus kerning pairs measured with HarfBuzz. The builders draw text as paths
from these tables, so the cards look the same on every OS and need no web
fonts.
"""
import itertools
import json
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = Path(__file__).resolve().parent / "fonts"
EM = 1000

STYLES = {
    "display": ("SpaceGrotesk[wght].ttf", {"wght": 700}),
    "display-medium": ("SpaceGrotesk[wght].ttf", {"wght": 500}),
    "sans": ("Inter[opsz,wght].ttf", {"wght": 400, "opsz": 14}),
    "sans-medium": ("Inter[opsz,wght].ttf", {"wght": 500, "opsz": 14}),
    "sans-semibold": ("Inter[opsz,wght].ttf", {"wght": 600, "opsz": 14}),
    "mono": ("JetBrainsMono[wght].ttf", {"wght": 400}),
    "mono-bold": ("JetBrainsMono[wght].ttf", {"wght": 700}),
}

EXTRA = "·•→←↗↳×−–—‘’“”…✓✔★▋█│─╭╮╰╯●○◆▸▶❯›‹≈±°%λ✦⚡"
CHARS = [chr(c) for c in range(32, 127)] + list(EXTRA)
NO_LIGATURES = {"liga": False, "calt": False, "clig": False, "dlig": False}


def extract(font_dir: Path, style: str, filename: str, axes: dict) -> dict:
    path = font_dir / filename
    var = TTFont(path)
    font = instantiateVariableFont(var, axes, updateFontNames=False)
    upm = font["head"].unitsPerEm
    scale = EM / upm
    cmap = font.getBestCmap()
    glyph_set = font.getGlyphSet()
    hmtx = font["hmtx"]

    glyphs = {}
    for ch in CHARS:
        name = cmap.get(ord(ch))
        if name is None:
            continue
        pen = SVGPathPen(glyph_set, ntos=lambda v: str(round(v)))
        glyph_set[name].draw(TransformPen(pen, (scale, 0, 0, -scale, 0, 0)))
        glyphs[ch] = [round(hmtx[name][0] * scale), pen.getCommands()]

    # Kerning: shape each pair and compare with the glyphs' own advances.
    blob = hb.Blob.from_file_path(str(path))
    hb_font = hb.Font(hb.Face(blob))
    hb_font.set_variations(axes)

    def advances(text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(hb_font, buf, NO_LIGATURES)
        return [p.x_advance for p in buf.glyph_positions]

    single = {ch: advances(ch)[0] for ch in glyphs}
    kern = {}
    printable = [c for c in glyphs if c != " "]
    for a, b in itertools.product(printable, printable):
        adv = advances(a + b)
        if len(adv) != 2:
            continue
        delta = round((adv[0] - single[a]) * scale)
        if delta:
            kern[a + b] = delta

    os2 = font["OS/2"]
    return {
        "style": style,
        "source": filename,
        "axes": axes,
        "em": EM,
        "ascender": round(os2.sTypoAscender * scale),
        "descender": round(os2.sTypoDescender * scale),
        "capHeight": round(getattr(os2, "sCapHeight", 700) * scale),
        "xHeight": round(getattr(os2, "sxHeight", 500) * scale),
        "glyphs": glyphs,
        "kern": kern,
    }


def main():
    font_dir = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    OUT.mkdir(parents=True, exist_ok=True)
    for style, (filename, axes) in STYLES.items():
        data = extract(font_dir, style, filename, axes)
        missing = [c for c in EXTRA if c not in data["glyphs"]]
        (OUT / f"{style}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
        print(f"{style:15} {len(data['glyphs']):4} glyphs {len(data['kern']):5} kern pairs  missing: {''.join(missing)}")


if __name__ == "__main__":
    main()
