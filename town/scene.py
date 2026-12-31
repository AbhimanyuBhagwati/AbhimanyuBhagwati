"""Lay out and render the town.

  blender -b -P town/scene.py -- <district|all> <px wide> <samples> <out dir> [day|night] [frames]
  blender -b -P town/scene.py -- town <px wide> <samples> <out dir> <day|night> [frames] [first] [last]
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit
from kit import B, ELEV, GROUND_Z, S
import buildings as bd

ROW = math.sqrt(2) * S * math.sin(ELEV)      # one row of plots on the screen
COL = math.sqrt(2) * S                       # one column
FLAG = {}


def props(b, seed, lamps=True):
    """Street furniture on the pavement round a plot."""
    e = S / 2 - 0.95
    if lamps:
        b.lamp(-e, -e)
        b.lamp(e, e)


def layout(d):
    """(column, row) -> grid position. Column -1 or 1, row from the top; columns and rows lie straight on the screen."""
    out = {}
    for k, (name, fn) in enumerate(d["plots"]):
        c, dd = (-1, 1)[k % 2], 1 - 2 * (k // 2)
        out[(c - dd) // 2, (c + dd) // 2] = (name, fn)
    return out


def build_district(d):
    plots = layout(d)
    rows = len(d["plots"]) // 2
    centres = {}
    for k in range(rows - 1):                 # green plots, on the seam between the columns
        dd = -2 * k
        centres[(0 - dd) // 2, (0 + dd) // 2] = k
    wide = d.get("wide")
    ground = dict.fromkeys(plots, d["ground"]) | dict.fromkeys(centres, "grass")
    last = 1 - 2 * (rows - 1)
    if wide:
        for c, dd in ((0, last - 1), (-1, last - 2), (1, last - 2), (0, last - 3)):
            ground[(c - dd) // 2, (c + dd) // 2] = "bare"
    for (i, j), g in ground.items():
        gg = {"quest-display": "mint"}.get(plots.get((i, j), ("",))[0], g)
        if d["key"] == "pier" and plots.get((i, j), ("",))[0] in ("modeldex", "blender-video-skills", "beltway-barons"):
            gg = "sand"
        kit.tile(i, j, gg, ground, seed=i * 31 + j)
    for (i, j), (name, fn) in plots.items():
        b = B(i * S, j * S, GROUND_Z, 1.0, seed=hash_(name))
        fn(b)
        props(b, 0)
        b.flag(2.55, 2.0) if name not in ("beltway-barons",) else b.flag(2.6, 2.6)
    for (i, j), k in centres.items():
        bd.park(B(i * S, j * S, GROUND_Z, seed=hash_(d["key"]) + k), (k + {"works": 0, "rust": 1, "quay": 2, "pier": 0}[d["key"]]) % 3)
    if wide:
        dd = last - 2
        x, y = (0 - dd) / 2 * S, (0 + dd) / 2 * S
        lot = B(x, y)                                 # one big lot over four plots
        lot.box(0, 0, 0, 2 * S - 1.25, 2 * S - 1.25, 0.1, "curb", bev=0.03)
        lot.box(0, 0, 0.02, 2 * S - 1.75, 2 * S - 1.75, GROUND_Z - 0.02, "slate", bev=0.02)
        b = B(x, y, GROUND_Z, 1.0, seed=5)
        wide[1](b)
        b.flag(4.9, 3.9)
        for u, v in ((-5.6, 1.3), (-4.4, 2.2), (-6.6, 0.2), (5.8, 1.2), (6.8, 0.2), (-1.6, 5.2), (1.2, 5.6), (0, 7.0), (-5.2, -2.6)):
            b.tree((u - v) / math.sqrt(2), (u + v) / math.sqrt(2), 1.15, None, "pine" if u < 0 else "round")
        for u, v in ((-7.6, 0), (7.6, 0), (0, -7.2)):
            b.lamp((u - v) / math.sqrt(2), (u + v) / math.sqrt(2))
    # screen rows: the centre of row k is at v = d/sqrt2 * S * sin(e)
    tops = []
    for k in range(rows):
        mid = (1 - 2 * k) * S / math.sqrt(2) * math.sin(ELEV)
        tops.append((mid + ROW / 2, mid - ROW / 2))
    if wide:
        tops.append((tops[-1][1], tops[-1][1] - ROW * 1.5))
    return tops


def hash_(s):
    h = 7
    for ch in s:
        h = (h * 31 + ord(ch)) % 100003
    return h


HEAD, FOOT, SIDE = 1.55, 1.75, 0.28            # room above the first row, below the last, and at the sides


def frame(tops, px):
    top, bottom = tops[0][0] + HEAD, tops[-1][1] - FOOT
    u = COL + SIDE
    kit.camera(-u, u, bottom, top, px)
    s = px / (2 * u)
    edges = [0] + [round((top - t[1]) * s) for t in tops[:-1]] + [round((top - bottom) * s)]
    return edges


# -- the whole town on one block, for the top of the page ------------------------------
ORDER = [  # 5 x 5, back corner first: rows run along +x (toward the viewer's right)
    ["quest-display", "jarvis", "deepr", "TraceForge", "orbit-cli"],
    ["one-speaker", "roomprint", "easyloops", "swarm-control", "servicing-agent-demo"],
    ["macpad", "bitewing", "rag-in-rust-course", "decision-model-orchestrator", "blindfold"],
    ["solgrave", "modeldex", "insurance-clause-search", "permission-aware-vector-search", "resume-ranker-audit"],
    ["beltway-barons", "blender-video-skills", "table-aware-chunker", "rag-release-gate", "rust-next-to-python"],
]
GROUND = {"solgrave": "water"}
for d in bd.DISTRICTS:
    for name, _ in d["plots"] + ([d["wide"]] if d.get("wide") else []):
        GROUND.setdefault(name, "sand" if d["key"] == "pier" else d["ground"])


def build_town():
    fns = {n: f for d in bd.DISTRICTS for n, f in d["plots"] + ([d["wide"]] if d.get("wide") else [])}
    cells = {(i - 2, 2 - r): name for r, row in enumerate(ORDER) for i, name in enumerate(row)}
    for (i, j), name in cells.items():
        kit.tile(i, j, GROUND[name], cells, seed=i * 7 + j)
        b = B(i * S, j * S, GROUND_Z, 1.0, seed=hash_(name))
        if name == "rag-in-rust-course":
            fns[name](b.sub(0.1, -0.1, 0, 0, 0.93), False)
        else:
            fns[name](b)
        props(b, 0)
    # the plinth, with the name cut into its two faces
    w, z0 = 5 * S, -2.0
    b = B()
    b.box(0, 0, z0 - 5.0, w + 0.5, w + 0.5, 5.1, "ink", bev=0.08)
    b.box(0, 0, z0 - 5.35, w + 1.1, w + 1.1, 0.4, "rust", bev=0.08)
    for s, face in (("ABHIMANYU", "l"), ("BHAGWATI", "r")):
        e = w / 2 + 0.27
        o = b.text(s, *((0, -e, 0) if face == "l" else (e, 0, 0)), 5.6, "glow:white", face, 0.1)
        o.data.space_character = 1.0
        import bpy
        bpy.context.view_layer.update()
        d = o.dimensions
        sx, sy = (w - 3.4) / d.x, 3.5 / d.y
        from mathutils import Matrix, Euler
        rot = Euler((math.pi / 2, 0, 0 if face == "l" else math.pi / 2)).to_matrix().to_4x4()
        o.matrix_world = Matrix.Translation((0, -e, z0 - 2.42) if face == "l" else (e, 0, z0 - 2.42)) @ rot @ Matrix.Diagonal((sx, sy, 1, 1))
    # traffic on the ring round the middle nine plots: evenly spaced, so the loop closes
    a, n, col = 1.5 * S, 8, ["yellow", "white", "red", "white", "yellow", "blue", "white", "teal"]
    per = 8 * a

    def at(s):
        s %= per
        k, t = divmod(s, 2 * a)
        lane = 0.0
        x, y, r = [(-a + t, -a - lane, 0), (a + lane, -a + t, math.pi / 2), (a - t, a + lane, math.pi), (-a - lane, a - t, -math.pi / 2)][int(k)]
        return x, y, r
    from mathutils import Matrix
    for k in range(n):
        car = B()
        parts = car.car(0, 0, col[k])

        def fn(t, k=k):
            x, y, r = at(per * k / n + per / n * t + 4)
            return Matrix.Translation((x, y, 0.02)) @ Matrix.Rotation(r, 4, "Z") @ Matrix.Scale(1.25, 4)
        car.anim(parts, fn)


def frame_town(px):
    half = 5 * S / math.sqrt(2) + 0.9
    top = 5 * S / math.sqrt(2) * math.sin(ELEV) + 2.6
    bottom = -5 * S / math.sqrt(2) * math.sin(ELEV) - 7.5 * math.cos(ELEV) - 0.5
    kit.camera(-half, half, bottom, top, px)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    what, px, samples, out = a[0], int(a[1]), int(a[2]), Path(a[3])
    out.mkdir(parents=True, exist_ok=True)
    if what == "town":
        mode, frames = a[4], int(a[5]) if len(a) > 5 else 1
        first, last = (int(a[6]), int(a[7])) if len(a) > 7 else (0, frames - 1)
        kit.reset()
        build_town()
        frame_town(px)
        kit.set_light(mode, True)
        for f in range(first, last + 1):
            p = out / f"town-{mode}-{f:03d}.png"
            if frames > 1 and p.exists():
                continue
            kit.pose(f / frames)
            kit.shoot(p, samples)
        return
    modes = [a[4]] if len(a) > 4 else ["day", "night"]
    if what == "line":
        kit.reset()
        bd.line(B().sub(0, 0, 0, math.pi / 4))
        kit.camera(-11.95, 11.95, -3.45, 5.0, px)
        for mode in modes:
            kit.set_light(mode, True)
            kit.pose(0.1)
            kit.shoot(out / f"line-{mode}.png", samples)
        return
    frames = int(a[5]) if len(a) > 5 else 1
    for d in bd.DISTRICTS:
        if what not in ("all", d["key"]):
            continue
        kit.reset()
        edges = frame(build_district(d), px)
        (out / f"{d['key']}.json").write_text(json.dumps({"px": px, "edges": edges}))
        for mode in modes:
            for f in range(-1, frames):               # -1 is the still with the flags down
                p = out / f"{d['key']}-{mode}-{'still' if f < 0 else format(f, '03d')}.png"
                if frames > 1 and p.exists():
                    continue
                kit.set_light(mode, f >= 0)
                kit.pose(max(f, 0) / frames)
                kit.shoot(p, samples)

main()
