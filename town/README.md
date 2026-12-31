# How the town works

The page is a model town. Every building is one of my repositories, and every tile is a link to it.

| To change | Edit | Then run |
|---|---|---|
| A sign, a sentence, which street a project is on | `town/words.py` | `town/make.sh DIR` for a sign, `python3 scripts/build.py` for the rest |
| CV, links, toolkit | `scripts/bench/data.py` | `python3 scripts/build.py` |
| A building, or a new one | `town/buildings.py`, one function each | `town/make.sh DIR` |
| Colours and light | `town/kit.py` | `town/make.sh DIR` |

`town/make.sh` needs Blender, Chrome, Node and the webp tools, and takes about 25 minutes on an M3 Max. Everything else needs
only Python.

**Day and night.** Each tile exists twice. GitHub's light theme gets the day, the dark theme the night.

**The flags.** A repository pushed to in the last 14 days gets a moving tile with its flag up; the others stand still. The
moving tile of every building is already in `assets/town`, so the daily job (`.github/workflows/town.yml`) only changes which
file the page points to. It needs no Blender.

**The figures.** Every figure on a sign is listed in `CLAIMS`, with the repository whose README states it. The daily job reads
those READMEs and fails if one no longer matches.

**Less motion.** Readers who ask their system for less motion get still pictures, by day in both themes: GitHub's own handling
of themes does not allow a rule that depends on both.
