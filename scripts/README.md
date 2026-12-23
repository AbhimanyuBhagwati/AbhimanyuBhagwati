# How the profile page is made

`README.md` and everything in `assets/` are written by a script. Do not edit them by hand: the next build overwrites them.

## Change something

1. Edit `bench/data.py`. Every word and number on the page is there.
2. Run `python3 scripts/build.py`. It needs only the Python standard library (3.11 or newer).
3. Commit `README.md`, `assets/` and whatever you changed.

A figure about one of my repositories must also be listed under `CLAIMS` in `bench/data.py`, as the exact text of that repository's README. `python3 scripts/verify.py` then checks it. Figures from client work come from my CV and are labelled that way on the page.

## The files

| File | What it does |
| --- | --- |
| `build.py` | Draws every panel three times (wide light, wide dark, narrow) and writes `README.md` |
| `live.py` | Fetches the contribution calendar, the latest pushes and the PyPI versions into `data/live.json` |
| `verify.py` | Downloads the README of every repository quoted on the page and checks each quoted figure; writes `data/selftest.json` |
| `bench/data.py` | The content |
| `bench/kit.py` | The drawing kit: type as outlines, panels, glass, lamps, cables, seven-segment and dot-matrix displays |
| `bench/parts.py` | Pieces several panels share |
| `bench/modules/` | One file per panel |
| `bench/fonts/` | Glyph tables made by `bench/extract_glyphs.py`, with the licences of the two typefaces |

## The daily job

`.github/workflows/bench.yml` runs once a day and on every push that touches `scripts/`. It runs `live.py`, `verify.py` and `build.py`, commits the result if anything changed, and then fails if a quoted figure no longer matches its source, so a stale number shows up as a red run.

## Why the graphics are built this way

- GitHub shows an SVG in a README only as an image: no scripts, no outside fonts, no links inside it. So text is drawn as outlines, and each panel is one link.
- Motion is CSS only, and every file has a still state for readers who ask their system for reduced motion.
- The narrow drawing is the same on light and dark pages. GitHub rewrites any `<source>` that mentions `prefers-color-scheme` when a reader has fixed their theme, so a width rule on such a source would be lost.
