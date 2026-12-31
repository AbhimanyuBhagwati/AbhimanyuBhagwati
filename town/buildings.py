"""The buildings: one function per repository, each drawn from what that project does.

A plot is about 5.8 units across, its origin in the middle of the ground. The camera sees the
-y wall (front-left, 'l') and the +x wall (front-right, 'r'). `Q` turns a part to face the viewer.
"""
import math

from mathutils import Matrix

T, RX, RY, RZ = Matrix.Translation, lambda a: Matrix.Rotation(a, 4, "X"), lambda a: Matrix.Rotation(a, 4, "Y"), lambda a: Matrix.Rotation(a, 4, "Z")
PI, Q = math.pi, math.pi / 4
sin, cos, rad = math.sin, math.cos, math.radians


def about(x, y, z, rot):
    return T((x, y, z)) @ rot @ T((-x, -y, -z))


def smoke(b, x, y, z, n=4, rise=1.5, size=0.2, m="white"):
    for k in range(n):
        o = b.sph(0, 0, 0, size, m, seg=14)

        def fn(t, k=k):
            u = (t + k / n) % 1
            s = (0.45 + 1.0 * u) * (1 if u < 0.7 else max(0, (1 - u) / 0.3))
            return T((x + 0.35 * u * u, y + 0.35 * u * u, z + rise * u)) @ Matrix.Scale(max(s, 0.001), 4), s
        b.anim(o, fn)


# == The Works: agents and the tools that keep them honest ===========================

def deepr(b):
    """A long-running research agent that works through the night: an observatory."""
    b.cyl(0.1, 0.2, 0, 2.05, 0.22, "stone")
    b.cyl(0.1, 0.2, 0.2, 1.7, 1.35, "white")
    b.cyl(0.1, 0.2, 1.5, 1.82, 0.16, "teal")
    d = b.sub(0.1, 0.2, 1.66, Q)
    dome = d.sph(0, 0, 0, 1.68, "white", lo=0, seg=48)
    ribs = [d.tor(0, 0, 0, 1.69, 0.03, "stone", rot=(PI / 2, 0, a), a0=0, a1=180, seg=32) for a in (PI / 2 - 0.75, PI / 2 + 0.75)]
    slit = [d.box(0, -0.42 - 0.25 * k, 1.58 - 0.052 * k * k * 1.1, 0.72, 0.34, 0.12, "navy", rot=(0.18 + 0.2 * k, 0, 0), bev=0) for k in range(4)]
    tube = d.cyl(0, -0.35, 0.65, 0.27, 2.05, "ink", rot=(rad(42), 0, 0), seg=28)
    ring = d.cyl(0, -1.55, 1.98, 0.33, 0.24, "mustard", rot=(rad(42), 0, 0), seg=28)
    lens = d.cyl(0, -1.70, 2.145, 0.25, 0.04, "glow:sky", rot=(rad(42), 0, 0), seg=28)
    sway = lambda t: RZ(0.32 * sin(2 * PI * t))
    d.anim([dome, *ribs, *slit, tube, ring, lens], sway)
    for a in (-100, -68, -36, -4, 28):
        w = b.sub(0.1, 0.2, 0, rad(a + 90))
        w.wins("l", -1.69, [0], [0.62], 0.34, 0.6)
    b.box(1.55, -1.75, 0, 1.3, 1.1, 0.85, "teal")
    b.box(1.55, -1.75, 0.85, 1.45, 1.25, 0.1, "white")
    b.wins("l", -2.31, [1.3, 1.8], [0.28], 0.28, 0.36)
    b.box(2.21, -1.75, 0, 0.05, 0.36, 0.62, "mustard")
    for k in range(9):          # the reading pile
        b.box(-1.75 + 0.05 * (k % 3), -2.0 + 0.04 * (k % 2), 0.11 * k, 0.72, 0.56, 0.1, ["paper", "stone", "coral"][k % 3], rot=(0, 0, 0.12 * (k % 4) - 0.2), bev=0.01)
    b.light(1.9, -2.7, 0.7, 16)


def easyloops(b):
    """A harness that runs a model in loops until the answer checks out: a loop coaster."""
    s = b.sub(-0.1, 0.35, 0, 0)
    R, zc = 1.62, 2.02
    for dy in (-0.16, 0.16):
        s.tor(0, dy, zc, R, 0.055, "coral", rot=(PI / 2, 0, 0))
    for k in range(28):
        a = 2 * PI * k / 28
        s.box((R) * cos(a), 0, zc + R * sin(a) - 0.02, 0.05, 0.36, 0.04, "white", rot=(0, -a, 0), bev=0)
    for dx in (-1.95, 1.95):
        s.tube([(dx * 0.5, 0.9, 0), (dx * 0.28, 0.2, zc + R * 0.97)], 0.06, "slate")
        s.tube([(dx * 1.1, 0.7, 0), (dx * 0.8, 0.2, zc)], 0.05, "slate")
    for dy in (-0.16, 0.16):
        s.tube([(-2.55, dy - 0.0, 0.42), (2.55, dy - 0.0, 0.42)], 0.05, "coral")
    for k in range(9):
        s.box(-2.4 + 0.6 * k, 0, 0, 0.07, 0.4, 0.4, "slate", bev=0)
    for k in range(4):          # a train of four, evenly spaced, so the loop never jumps
        c = [s.box(0, 0, 0.09, 0.5, 0.34, 0.24, ["mustard", "teal", "blue", "mustard"][k], bev=0.06),
             s.sph(0.02, 0, 0.42, 0.1, "terra", seg=12)]
        s.anim(c, lambda t, k=k: T((0, 0, zc)) @ RY(-(2 * PI * (t + k) / 4)) @ T((0, 0, -R)))
    b.box(1.35, -1.95, 0, 2.2, 1.0, 0.95, "white")
    b.gable(1.35, -1.95, 0.95, 2.4, 1.2, 0.5, "coral")
    b.wins("l", -2.46, [0.65, 1.35, 2.05], [0.32], 0.36, 0.42)
    b.wins("r", 2.46, [-1.95], [0.26], 0.4, 0.5)
    b.tor(-1.7, -1.95, 0.5, 0.42, 0.09, "glow:mustard", rot=(PI / 2, 0, Q))
    b.cyl(-1.7, -1.95, 0, 0.05, 0.2, "ink", seg=8)
    for x in (-2.3, -1.2, -0.4):
        b.person(x, -2.45)
    b.light(1.2, -2.9, 0.7, 14)


def traceforge(b):
    """Records an agent run once, then replays and hammers on the recording: a forge with tape reels."""
    b.box(-0.25, 0.5, 0, 4.2, 2.9, 1.7, "brick")
    for k in range(3):          # saw-tooth roof
        x = -1.65 + 1.4 * k
        b.poly([(-0.7, 0), (0.7, 0), (0.7, 0.75)], 1.7, 2.9, "slate", loc=(x, 1.95), rot=(PI / 2, 0, 0))
        b.box(x + 0.71, 0.5, 1.8, 0.04, 2.5, 0.52, "win", bev=0)
    b.cyl(-1.75, 0.0, 0, 0.42, 3.0, "brick", r2=0.3)
    b.cyl(-1.75, 0.0, 2.6, 0.36, 0.2, "white", r2=0.35)
    b.cyl(-1.75, 0.0, 2.98, 0.36, 0.12, "slate")
    smoke(b, -1.75, 0.0, 3.1, rise=0.8, size=0.22)
    b.box(-0.25, -0.98, 0.35, 3.3, 0.1, 1.15, "ink")   # the tape deck on the front wall
    for x, m in ((-1.15, "white"), (0.65, "white")):
        parts = [b.cyl(x, -1.03, 0.95, 0.46, 0.1, m, rot=(PI / 2, 0, 0))]
        for a in (0, 120, 240):
            parts.append(b.cyl(x + 0.24 * cos(rad(a)), -1.12, 0.95 + 0.24 * sin(rad(a)), 0.115, 0.03, "ink", rot=(PI / 2, 0, 0), seg=20))
        parts.append(b.cyl(x, -1.12, 0.95, 0.07, 0.05, "red", rot=(PI / 2, 0, 0), seg=16))
        b.anim(parts, lambda t, x=x: about(x, 0, 0.95, RY(2 * PI * t / 3)))
    b.tube([(-1.15, -1.12, 0.47), (0.65, -1.12, 0.47)], 0.025, "bronze")
    b.box(1.86, 0.5, 0, 0.06, 1.15, 1.15, "black", bev=0)
    b.box(1.88, 0.5, 0, 0.06, 0.95, 0.95, "glow:orange", bev=0)
    b.box(1.9, -2.0, 0, 0.75, 0.75, 0.42, "woodd")        # the anvil
    b.box(1.9, -2.0, 0.42, 0.34, 0.34, 0.2, "slate")
    b.box(1.9, -2.0, 0.6, 1.0, 0.42, 0.22, "slate", bev=0.05)
    b.cyl(2.4, -2.0, 0.71, 0.11, 0.42, "slate", r2=0.01, rot=(0, PI / 2, 0), seg=20)
    hammer = [b.box(1.85, -2.0, 1.02, 0.26, 0.5, 0.26, "silver"), b.cyl(1.85, -2.2, 1.15, 0.05, 1.0, "wood", rot=(PI / 2, 0, 0), seg=10)]
    b.anim(hammer, lambda t: about(1.85, -3.1, 0.95, RX(-0.75 * max(0, sin(2 * PI * t * 2)) ** 1.0)))
    b.cyl(-1.9, -2.1, 0, 0.3, 0.6, "wood", r2=0.33)
    b.cyl(-1.9, -2.1, 0.52, 0.27, 0.05, "water")
    b.light(2.7, 0.5, 0.7, 34, "#FF8A3C")


def orbit(b):
    """An ops agent whose every command passes one of four risk tiers: a launch pad with four lamps."""
    b.cyl(0.2, 0.5, 0, 1.75, 0.25, "stone", seg=8)
    b.cyl(0.2, 0.5, 0.25, 0.8, 0.16, "slate")
    for a in (45, 165, 285):
        f = b.sub(0.2, 0.5, 0.42, rad(a))
        f.poly([(0.3, 0), (0.95, 0), (0.95, 0.35), (0.38, 1.15)], -0.05, 0.1, "red", rot=(PI / 2, 0, 0))
    b.cyl(0.2, 0.5, 0.55, 0.36, 0.28, "slate", r2=0.44)
    b.cyl(0.2, 0.5, 0.8, 0.5, 1.75, "white")
    b.cyl(0.2, 0.5, 1.95, 0.51, 0.18, "red")
    b.sph(0.2, 0.5, 2.55, 0.5, "red", sz=2.1, lo=0)
    b.cyl(0.2, 0.5, 3.55, 0.03, 0.35, "slate", seg=8)
    p = b.sub(0.2, 0.5, 0, Q)
    p.cyl(0, -0.48, 1.55, 0.2, 0.08, "ink", rot=(PI / 2, 0, 0))
    p.cyl(0, -0.52, 1.55, 0.14, 0.08, "win", rot=(PI / 2, 0, 0))
    for dx in (-0.2, 0.2):      # the gantry
        for dy in (-0.2, 0.2):
            b.box(-1.25 + dx, 1.15 + dy, 0, 0.07, 0.07, 3.5, "mustard", bev=0)
    for k in range(7):
        b.box(-1.25, 1.15, 0.45 * k + 0.3, 0.46, 0.46, 0.05, "mustard", bev=0)
    b.box(-0.75, 0.95, 2.35, 0.95, 0.14, 0.1, "mustard", bev=0)
    b.box(-0.75, 0.95, 1.3, 0.95, 0.14, 0.1, "mustard", bev=0)
    for k, m in enumerate(("green", "yellow", "orange", "red")):   # safe, caution, destructive, nuclear
        x = -2.05 + 0.72 * k
        b.box(x, -2.1, 0, 0.5, 0.5, 0.35 + 0.22 * k, "ink")
        lamp = b.sph(x, -2.1, 0.35 + 0.22 * k, 0.21, f"glow:{m}", lo=0, seg=20)
    b.box(1.95, -1.6, 0, 1.3, 1.5, 0.75, "white")
    b.box(1.95, -1.6, 0.75, 1.4, 1.6, 0.1, "slate")
    b.wins("l", -2.36, [1.68, 2.22], [0.24], 0.34, 0.34)
    b.wins("r", 2.61, [-1.6], [0.24], 1.0, 0.34)
    b.tor(1.95, -1.4, 1.05, 0.3, 0.03, "slate", rot=(0.9, 0, Q))
    b.sph(1.95, -1.4, 1.2, 0.36, "white", lo=30, rot=(rad(140), 0, Q))
    b.light(0.9, -1.0, 0.6, 20, "#FFB066")


def decision(b):
    """A small model sends each question down one of four tracks: a signal box over a fan of points."""
    cols = ("blue", "teal", "mustard", "coral")       # sql, rag, chat, clarify
    for k, m in enumerate(cols):
        y1 = -2.45 + 0.92 * k
        pts = [(-2.8, -1.3, 0), (-1.6, -1.3, 0), (-0.6, -1.3 + (y1 + 1.3) * 0.45, 0), (0.4, y1, 0), (2.75, y1, 0)]
        for off in (-0.12, 0.12):
            b.tube([(x, y + off, 0.09) for x, y, _ in pts], 0.035, "silver", smooth=True)
        b.tube([(x, y, 0.0) for x, y, _ in pts], 0.055, m, smooth=True)
        b.box(2.62, y1, 0, 0.14, 0.52, 0.36, m)
        b.cyl(0.75, y1 + 0.3, 0, 0.03, 0.75, "ink", seg=8)
        b.box(0.75, y1 + 0.3, 0.7, 0.18, 0.18, 0.3, "ink")
        b.sph(0.85, y1 + 0.24, 0.86, 0.075, f"glow:{m}", seg=12)
    for k in range(13):
        b.box(-2.7 + 0.2 * k * 0.6, -1.3, 0, 0.08, 0.5, 0.05, "woodd", bev=0)
    tr = [b.box(0, 0, 0.12, 0.85, 0.42, 0.42, "red", bev=0.06), b.box(0, 0, 0.52, 0.9, 0.46, 0.07, "white"),
          b.box(0.0, -0.215, 0.3, 0.6, 0.03, 0.15, "win", bev=0), b.box(0.43, 0, 0.3, 0.02, 0.3, 0.15, "lamp", bev=0)]
    b.anim(tr, lambda t: T((-2.3 + 0.9 * (0.5 - 0.5 * cos(2 * PI * t)), -1.3, 0)))
    for x in (-1.9, -0.1):
        for y in (0.75, 2.05):
            b.box(x, y, 0, 0.14, 0.14, 1.3, "ink", bev=0)
    b.tube([(-1.9, 0.75, 0.1), (-0.1, 0.75, 1.25)], 0.04, "ink")
    b.box(-1.0, 1.4, 1.3, 2.3, 1.75, 0.14, "white")
    b.box(-1.0, 1.4, 1.44, 2.1, 1.55, 1.05, "teal")
    b.wins("l", 0.62, [-1.72, -1.24, -0.76, -0.28], [1.78], 0.38, 0.52)
    b.wins("r", 0.05, [0.95, 1.4, 1.85], [1.78], 0.36, 0.52)
    b.gable(-1.0, 1.4, 2.49, 2.6, 2.05, 0.7, "ink")
    b.cyl(-1.7, 1.0, 2.5, 0.12, 0.75, "brick", seg=12)
    for k in range(6):
        b.box(0.25 + 0.22 * k, 2.0, 1.24 - 0.22 * k, 0.24, 0.6, 0.08, "wood", bev=0)
    b.light(-0.9, -0.1, 1.4, 14)


def blindfold(b):
    """Agents that repair data pipelines without ever seeing a row: the one building with no windows."""
    b.box(0.35, 0.65, 0, 3.0, 3.0, 2.75, "navy", bev=0.09)
    b.box(0.35, 0.65, 1.55, 3.12, 3.12, 0.62, "white", bev=0.05)      # the blindfold itself
    k = b.sub(1.95, -0.2, 1.86)
    k.sph(0, 0, 0, 0.25, "white", sz=0.9, seg=16)
    k.poly([(0, 0.1), (0.24, -1.15), (0.46, -1.0), (0.62, -1.2), (0.3, 0.05)], 0, 0.06, "white", rot=(PI / 2, 0, PI / 2 - 0.25))
    k.poly([(0, 0.1), (-0.52, -0.95), (-0.32, -0.92), (-0.2, -1.12), (0.18, 0.05)], 0, 0.06, "white", rot=(PI / 2, 0, PI / 2 + 0.2))
    b.box(1.86, 1.35, 0, 0.06, 0.62, 1.0, "ink")
    b.box(1.89, 1.35, 0, 0.06, 0.62, 0.06, "glow:mustard", bev=0)      # the only light: a gap under the door
    for i, m in enumerate(("bronze", "silver", "gold")):               # the pipeline: bronze, silver, gold
        x = -2.0 + 1.35 * i
        b.cyl(x, -2.0, 0, 0.5, 0.1, "slate")
        b.cyl(x, -2.0, 0.1, 0.44, 0.75 + 0.18 * i, m)
        b.sph(x, -2.0, 0.85 + 0.18 * i, 0.44, m, sz=0.45, lo=0)
        b.tube([(x, -1.75, 0.45), (x, -0.8, 0.45)] if i else [(x, -1.75, 0.45), (x, 0.2, 0.45), (-1.1, 0.2, 0.45)], 0.09, "coral")
        b.tor(x, -0.92 if i else -0.6, 0.45, 0.12, 0.045, "slate", rot=(PI / 2, 0, 0), seg=20)
    for i in range(2):
        b.tube([(-1.6 + 1.35 * i, -2.0, 0.3), (-1.1 + 1.35 * i, -2.0, 0.3)], 0.07, "slate")
    b.person(2.3, -2.2, "white")
    b.box(2.3, -2.2, 0.36, 0.2, 0.2, 0.06, "ink", bev=0)               # the visitor wears one too
    b.cyl(0.9, 1.3, 2.75, 0.3, 0.3, "slate")
    b.box(-0.3, 1.4, 2.75, 0.8, 0.6, 0.3, "slate")
    b.light(2.4, 1.35, 0.25, 8)


def swarm(b):
    """Swarms of agents that keep working when one dies: a hive, with drones."""
    def hexa(x, y, z, r, h, m):
        return b.cyl(x, y, z, r, h, m, seg=6, bev=0.04)
    r = 0.78
    for i, (q, s, h, m) in enumerate([(0, 0, 3.0, "mustard"), (1, 0, 2.2, "yellow"), (0, 1, 2.5, "orange"), (-1, 1, 1.9, "yellow"),
                                      (-1, 0, 2.4, "mustard"), (0, -1, 1.5, "orange"), (1, -1, 1.15, "mustard")]):
        x, y = 0.1 + r * 1.76 * (s + q / 2), 0.5 + r * 1.53 * q
        hexa(x, y, 0, r, h, m)
        hexa(x, y, h, r * 0.72, 0.03, "win")
        for z in range(int(h / 0.62)):
            for a in (-90, -30):
                w = b.sub(x, y, 0, rad(a + 90))
                w.win("l", -r * 0.87, 0, 0.3 + 0.62 * z, 0.26, 0.3, "win", 0.05)
    for k in range(5):
        x0 = b.sub(0, 0, 0)
        col = ["coral", "white", "teal", "white", "blue"][k]
        d = [x0.box(0, 0, 0, 0.3, 0.3, 0.13, col, bev=0.04), x0.sph(0, 0, -0.03, 0.05, "glow:red", seg=10)]
        for dx in (-0.27, 0.27):
            for dy in (-0.27, 0.27):
                d += [x0.cyl(dx, dy, 0.12, 0.17, 0.02, "ink", seg=16), x0.box(dx / 2, dy / 2, 0.06, 0.05, 0.05, 0.04, "ink", bev=0)]
        b.anim(d, lambda t, k=k: T((0.25 + 1.95 * cos(2 * PI * (t + k) / 5), 0.15 + 1.95 * sin(2 * PI * (t + k) / 5),
                                    2.35 + 0.2 * sin(2 * PI * (t + k / 5)))))
    b.cyl(-1.9, -2.0, 0, 0.42, 0.1, "ink", seg=6)
    b.cyl(1.9, -2.0, 0, 0.42, 0.1, "ink", seg=6)
    b.tor(1.9, -2.0, 0.11, 0.26, 0.03, "glow:mustard", seg=24)
    b.box(-1.9, -2.0, 0.1, 0.3, 0.3, 0.12, "slate", rot=(0.25, 0.1, 0.5))        # one is down; the others carry on
    b.person(0.4, -2.4)
    b.light(0.6, -1.9, 0.8, 14)


def servicing(b):
    """A customer-service agent: one router in the middle, eight counters around it."""
    b.cyl(0, 0.2, 0, 2.45, 0.12, "stone")
    b.cyl(0, 0.2, 0.12, 0.85, 1.55, "white")
    for a in range(0, 360, 45):
        w = b.sub(0, 0.2, 0, rad(a))
        w.win("l", -0.85, 0, 0.62, 0.3, 0.6)
    cols = ["blue", "white"] * 4
    for k in range(8):
        a = rad(45 * k + 22.5)
        s = b.sub(1.85 * cos(a), 0.2 + 1.85 * sin(a), 0.12, a + PI / 2)
        s.box(0, 0, 0, 0.95, 0.4, 0.48, "wood" if k % 2 else "white")
        s.box(0, 0, 0.48, 1.02, 0.5, 0.06, "ink")
        for dx in (-0.45, 0.45):
            s.box(dx, 0.1, 0.5, 0.05, 0.05, 0.6, "white", bev=0)
        s.box(0, -0.02, 1.05, 1.08, 0.7, 0.07, "blue" if k % 2 else "sky", rot=(0.3, 0, 0))
        s.box(0, 0.05, 0.54, 0.3, 0.05, 0.24, "win", bev=0)
    for x, y, r in ((0, 0.2, 0.95), (0.75, -0.05, 0.62), (-0.8, 0.35, 0.66), (0.35, 0.8, 0.7), (-0.3, -0.4, 0.62)):   # a cloud for a roof
        b.sph(x, y, 2.05, r, "snow", sz=0.72, lo=-35)
    b.tor(0, 0.2, 2.75, 0.52, 0.06, "ink", rot=(PI / 2, 0, Q), a0=0, a1=180, seg=24)
    h = b.sub(0, 0.2, 2.75, Q)
    for x in (-0.52, 0.52):
        h.cyl(x - 0.08, 0, 0, 0.18, 0.16, "coral", rot=(0, PI / 2, 0), seg=20)
    h.tube([(0.52, -0.05, -0.08), (0.42, -0.4, -0.2), (0.12, -0.5, -0.2)], 0.03, "ink", smooth=True)
    for x, y in ((-2.2, -2.3), (0.2, -2.6), (2.5, -1.5), (1.6, -2.4)):
        b.person(x, y)
    b.light(0.9, -1.0, 0.9, 16)


# == Rust Row: retrieval, rebuilt in Rust =============================================

def chunker(b):
    """Cuts reports without separating a number from its year or unit: a sawmill for tables."""
    b.box(-0.6, 1.35, 0, 3.6, 1.9, 1.5, "rust")
    b.gable(-0.6, 1.35, 1.5, 3.9, 2.25, 0.85, "ink")
    b.wins("l", 0.39, [-1.9, -1.1, -0.3, 0.5], [0.55], 0.42, 0.55)
    b.wins("r", 1.21, [1.35], [0.5], 0.7, 0.62)
    b.cyl(-1.7, 1.8, 1.7, 0.16, 1.3, "slate")
    smoke(b, -1.7, 1.8, 3.0, n=3, rise=0.9, size=0.17)
    b.box(0.1, -1.25, 0, 5.0, 1.5, 0.42, "woodd")         # the cutting bench
    b.box(0.1, -1.25, 0.42, 5.1, 1.6, 0.08, "wood")
    for i, x in enumerate((-1.55, 0.95, 1.95)):            # pages: one whole table, then two clean cuts
        w = 1.8 if i == 0 else 0.8
        b.box(x, -1.25, 0.5, w, 1.2, 0.1, "paper", bev=0.01)
        n = 4 if i == 0 else 2
        for c in range(n):
            for r in range(4):
                cx = x - w / 2 + w * (c + 0.5) / n
                b.box(cx, -0.85 - 0.27 * r, 0.6, w / n * 0.76, 0.17, 0.02,
                      "rust" if r == 0 else ("mustard" if c == n - 1 else "stone"), bev=0)
    saw = [b.cyl(-0.15, -1.25, 0.75, 0.85, 0.05, "silver", rot=(0, PI / 2, 0), seg=48)]
    for k in range(20):
        a = 2 * PI * k / 20
        saw.append(b.box(-0.125, -1.25 + 0.86 * cos(a), 0.75 + 0.86 * sin(a) - 0.06, 0.05, 0.12, 0.12, "silver", rot=(a, 0, 0), bev=0))
    saw.append(b.cyl(-0.17, -1.25, 0.75, 0.16, 0.12, "red", rot=(0, PI / 2, 0), seg=20))
    b.anim(saw, lambda t: about(0, -1.25, 0.75, RX(2 * PI * t / 5 * 2)))
    for k, (y, z) in enumerate(((1.0, 0.24), (1.5, 0.24), (2.0, 0.24), (1.25, 0.66), (1.75, 0.66))):   # logs
        b.cyl(1.75, y, z, 0.23, 1.1, "woodd", rot=(0, PI / 2, 0), seg=20)
        b.cyl(2.86, y, z, 0.18, 0.012, "sand", rot=(0, PI / 2, 0), seg=20)
    b.person(-2.2, -2.45, "coral")
    b.light(0.3, -0.2, 1.3, 14)


def insurance(b):
    """Finds the clause that covers you from everyday words: an office under a very large umbrella."""
    b.box(0, 0.3, 0, 2.7, 2.5, 1.35, "white")
    b.box(0, 0.3, 1.35, 2.85, 2.65, 0.12, "terra")
    b.wins("l", -0.96, [-0.9, 0.9], [0.45], 0.5, 0.55)
    b.box(0, -0.98, 0, 0.6, 0.08, 0.95, "rust")
    b.wins("r", 1.36, [-0.45, 0.3, 1.05], [0.45], 0.44, 0.55)
    zt, n, R = 3.5, 8, 2.75
    b.cyl(0, 0.3, 1.4, 0.07, 2.35, "woodd", seg=12)
    b.cyl(0, 0.3, 3.55, 0.05, 0.35, "gold", r2=0.01, seg=12)
    for k in range(n):          # panels, alternating
        v, f = [], []
        a0, a1 = 2 * PI * k / n, 2 * PI * (k + 1) / n
        for i in range(7):
            u = i / 6
            r, z = R * sin(u * 1.35) / sin(1.35), zt - 1.35 * (1 - cos(u * 1.35)) / (1 - cos(1.35))
            for j in range(5):
                w = j / 4
                a = a0 + (a1 - a0) * w
                sag = 1 - 0.09 * sin(PI * w) * u
                v.append((r * sag * cos(a), 0.3 + r * sag * sin(a), z + 0.05 * sin(PI * w) * u))
        for i in range(6):
            for j in range(4):
                f.append((i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5))
        from kit import _mesh
        o = b.put(_mesh(v, f, 60), "rust" if k % 2 else "white")
        o.modifiers.new("s", "SOLIDIFY").thickness = 0.04
    for x, y, m in ((-2.2, -1.9, "coral"), (-1.6, -2.3, "blue"), (2.1, -2.2, "mustard")):
        b.person(x, y, m)
    b.box(1.0, -2.2, 0, 0.9, 0.35, 0.22, "wood")
    b.light(0, -1.7, 1.2, 22)
    b.light(2.0, 0.3, 1.2, 14)


def permission(b):
    """Vector search that returns only what the reader may see: a vault with a keyhole for a door."""
    b.box(-0.2, 0.7, 0, 3.7, 2.9, 0.25, "stone")
    b.box(-0.2, 0.7, 0.25, 3.3, 2.5, 2.35, "terra", bev=0.06)
    b.box(-0.2, 0.7, 2.6, 3.6, 2.8, 0.2, "stone")
    b.box(-0.2, 0.7, 2.8, 2.6, 1.9, 0.3, "terra")
    for x in (-1.65, -1.05, 0.65, 1.25):
        b.cyl(x, -0.72, 0.25, 0.15, 2.35, "white", seg=20)
    b.cyl(-0.2, -0.53, 1.62, 0.44, 0.06, "ink", rot=(PI / 2, 0, 0))
    b.poly([(-0.2, 0), (0.2, 0), (0.42, -1.35), (-0.42, -1.35)], 0, 0.06, "ink", loc=(-0.2, -0.53), rot=(PI / 2, 0, 0)).location.z += 0
    k = b.sub(-0.2, -0.54, 1.62)
    k.cyl(0, -0.05, 0, 0.36, 0.05, "win", rot=(PI / 2, 0, 0))
    k.poly([(-0.14, 0), (0.14, 0), (0.33, -1.33), (-0.33, -1.33)], 0, 0.05, "win", loc=(0, -0.05), rot=(PI / 2, 0, 0))
    v = b.sub(1.45, 0.7, 1.45)                             # the vault door on the side
    v.cyl(0, 0, 0, 0.88, 0.12, "silver", rot=(0, PI / 2, 0))
    v.cyl(0.1, 0, 0, 0.7, 0.08, "slate", rot=(0, PI / 2, 0))
    for a in range(0, 360, 45):
        v.cyl(0.12, 0.78 * cos(rad(a)), 0.78 * sin(rad(a)), 0.05, 0.05, "slate", rot=(0, PI / 2, 0), seg=10)
    wheel = [v.tor(0.26, 0, 0, 0.36, 0.045, "gold", rot=(0, PI / 2, 0), seg=32)]
    wheel += [v.box(0.26, 0, -0.36, 0.05, 0.05, 0.72, "gold", bev=0), v.box(0.26, 0, -0.025, 0.05, 0.72, 0.05, "gold", bev=0)]
    v.anim(wheel, lambda t: RX(PI / 2 * (0.5 - 0.5 * cos(2 * PI * t))))
    for k_, (x, m) in enumerate(((-2.2, "red"), (-1.35, "green"), (-0.5, "red"), (0.35, "red"), (1.2, "red"), (2.05, "red"))):   # readers' gates
        b.box(x, -2.1, 0, 0.14, 0.75, 0.6, "slate")
        b.sph(x, -2.1, 0.66, 0.09, f"glow:{m}", seg=12)
        if x < 2:
            b.box(x + 0.42, -2.1, 0.32, 0.6, 0.06, 0.06, "silver", bev=0, rot=(0, 0, 1.2 if m == "green" else 0))
    b.person(-0.95, -1.85, "teal")
    b.light(-0.2, -1.4, 0.9, 16)


def ranker(b):
    """Asks whether an AI judge ranks people or just recognises paper: resumes on a podium, under a lens."""
    for x, h, m, n in ((-1.45, 0.75, "stone", "2"), (0, 1.2, "rust", "1"), (1.45, 0.5, "terra", "3")):
        b.box(x, 0.7, 0, 1.42, 1.7, h, m)
        b.text(n, x, -0.17, h * 0.5, 0.62, "white" if m == "rust" else "ink", depth=0.02)
        p = b.sub(x, 0.75, h, 0.12 * (x > 0) - 0.12 * (x < 0))
        p.box(0, 0, 0, 1.0, 0.08, 1.35, "paper", rot=(-0.06, 0, 0), bev=0.01)
        p.cyl(-0.28, -0.045, 1.05, 0.14, 0.02, "ink", rot=(PI / 2, 0, 0), seg=20)
        p.box(0.16, -0.035, 1.07, 0.42, 0.03, 0.07, m, bev=0, rot=(-0.06, 0, 0))
        for k in range(5):
            p.box(-0.02, -0.03 + 0.008 * k, 0.76 - 0.13 * k, 0.76 if k % 2 else 0.62, 0.03, 0.05, "stone", bev=0, rot=(-0.06, 0, 0))
    g = b.sub(1.5, -1.5, 1.25, Q)                        # the lens
    parts = [g.tor(0, 0, 0, 0.82, 0.1, "ink", rot=(PI / 2, 0, 0)), g.tor(0, 0, 0, 0.7, 0.035, "gold", rot=(PI / 2, 0, 0)),
             g.cyl(0.62, 0, -0.62, 0.1, 1.35, "rustd", rot=(0, rad(135), 0), seg=20)]
    g.anim(parts, lambda t: T((-0.35 + 0.35 * cos(2 * PI * t), 0, 0.3 - 0.3 * cos(2 * PI * t))))
    b.box(-0.0, -2.45, 0, 3.2, 0.3, 0.3, "wood")           # judges' bench
    for x in (-1.0, 0, 1.0):
        b.person(x, -2.1, ["blue", "mustard", "purple"][int(x) + 1])
    for x in (-2.45, 2.45):
        b.cyl(x, 1.8, 0, 0.05, 2.9, "ink", seg=8)
        b.box(x, 1.7, 2.8, 0.4, 0.25, 0.3, "ink", rot=(0.5, 0, 0))
        b.box(x, 1.56, 2.8, 0.3, 0.04, 0.22, "glow:yellow", rot=(0.5, 0, 0), bev=0)
    b.light(-1.2, -0.7, 2.6, 34, "#FFE3AE")
    b.light(1.4, -0.7, 2.4, 26, "#FFE3AE")


def gate(b):
    """Blocks a release that makes answers worse: a gatehouse with a barrier."""
    for x in (-1.75, 1.75):
        b.box(x, 0.6, 0, 1.3, 1.6, 2.5, "rust", bev=0.05)
        b.box(x, 0.6, 2.5, 1.5, 1.8, 0.18, "white")
        for dx in (-0.55, 0, 0.55):
            for dy in (-0.7, 0.7):
                b.box(x + dx, 0.6 + dy, 2.68, 0.3, 0.26, 0.28, "rust")
        b.wins("l", -0.21, [x], [0.55, 1.45], 0.42, 0.58)
    b.wins("r", 2.41, [0.25, 0.95], [0.55, 1.45], 0.38, 0.58)
    b.box(0, 0.6, 1.85, 2.4, 1.3, 0.55, "rustd")
    b.box(0, 0.6, 2.4, 2.4, 1.4, 0.12, "white")
    b.text("EVALS", 0, -0.07, 2.13, 0.62, "white", depth=0.02)
    b.box(0, 0.0, 0, 1.7, 5.6, 0.04, "road", bev=0)
    b.cyl(-1.35, -1.55, 0, 0.16, 0.85, "ink", seg=16)       # the barrier
    arm = [b.box(-1.35 + 0.31 + 0.42 * k, -1.55, 0.74, 0.42, 0.13, 0.13, "red" if k % 2 else "white", bev=0) for k in range(7)]
    arm.append(b.box(-1.75, -1.55, 0.7, 0.4, 0.24, 0.24, "ink"))
    b.anim(arm, lambda t: about(-1.35, -1.55, 0.8, RY(-1.1 * max(0, min(1, 2.2 * sin(PI * t) ** 2 - 0.6)))))
    b.box(1.75, -1.55, 0, 0.12, 0.12, 1.3, "ink", bev=0)
    b.box(1.75, -1.55, 1.2, 0.3, 0.26, 0.72, "ink")
    b.sph(1.75, -1.69, 1.7, 0.11, "glow:red", seg=16)
    b.sph(1.75, -1.69, 1.4, 0.11, "glow:green", seg=16)
    for y, m in ((-2.35, "white"),):
        b.car(0, y, m, PI / 2, 0.02)
    b.light(0, -0.9, 1.4, 18)


def twins(b):
    """The same programs in Rust and in Python, side by side: twin towers, one with a gear, one with a snake."""
    for x, m, trim in ((-1.35, "rust", "white"), (1.35, "blue", "yellow")):
        b.box(x, 0.4, 0, 2.0, 2.0, 0.25, "stone")
        b.box(x, 0.4, 0.25, 1.7, 1.7, 2.9, m, bev=0.05)
        b.box(x, 0.4, 3.15, 1.85, 1.85, 0.14, trim)
        b.wins("l", -0.46, [x - 0.5, x, x + 0.5], [0.55, 1.2, 1.85, 2.5], 0.28, 0.4)
        b.wins("r", x + 0.86, [-0.1, 0.4, 0.9], [0.55, 1.2, 1.85, 2.5], 0.28, 0.4)
    g = b.sub(-1.35, 0.4, 3.85, Q)
    gear = [g.cyl(0, 0.1, 0, 0.44, 0.2, "slate", rot=(PI / 2, 0, 0)), g.cyl(0, -0.11, 0, 0.17, 0.02, "rust", rot=(PI / 2, 0, 0))]
    for k in range(10):
        a = 2 * PI * k / 10
        gear.append(g.box(0.5 * cos(a), 0, 0.5 * sin(a) - 0.08, 0.18, 0.2, 0.16, "slate", rot=(0, -a, 0), bev=0.01))
    g.anim(gear, lambda t: RY(2 * PI * t / 10 * 2))
    pts = []
    for k in range(80):          # the python, up and round
        u = k / 79
        a = -0.6 + u * 2 * PI * 2.25
        q = 1.13
        x, y = cos(a), sin(a)
        m_ = max(abs(x), abs(y))
        f = 0.55 + 0.45 / m_ * 1.0 if False else 1 / m_ ** 0.72
        pts.append((1.35 + q * x * f, 0.4 + q * y * f, 0.4 + 2.95 * u))
    b.tube(pts, 0.15, "yellow", smooth=True)
    e = pts[-1]
    h = b.sub(e[0], e[1], e[2])
    h.sph(0.05, -0.1, 0.12, 0.27, "yellow", sz=0.75, sy=1.25)
    for dx, dy in ((0.24, -0.2), (-0.02, -0.38)):
        h.sph(dx, dy, 0.24, 0.05, "ink", seg=10)
    h.box(0.18, -0.42, 0.06, 0.05, 0.3, 0.02, "red", rot=(0, 0, 0.45), bev=0)
    for x in (-1.35, 1.35):
        b.box(x, -0.63, 0.25, 0.4, 0.05, 0.02, "ink", bev=0)
    b.tree(-2.3, -2.2, 0.8)
    b.tree(2.4, -2.1, 0.8)
    b.person(0, -1.6)
    b.person(0.3, -1.85)
    b.light(-1.35, -1.3, 0.8, 12)
    b.light(1.35, -1.3, 0.8, 12)


def course(b, big=True):
    """A course of 46 short films: a drive-in, one frame of light and rows of cars."""
    w, h = (6.4, 3.3) if big else (4.4, 2.5)
    s = b.sub(-0.1 if big else -1.35, 0.1 if big else 1.35, 0, Q)
    for x in (-w * 0.36, 0, w * 0.36):
        s.box(x, 0.35, 0, 0.2, 0.2, h + 0.4, "ink", bev=0)
        s.tube([(x, 1.3, 0), (x, 0.4, h * 0.8)], 0.07, "ink")
    s.box(0, 0.16, 0.9, w + 0.1, 0.2, h, "rustd", bev=0.05)
    s.box(0, 0.04, 1.02, w - 0.2, 0.08, h - 0.24, "white", bev=0)
    s.box(0, -0.01, 1.12, w - 0.36, 0.04, h - 0.44, "win", bev=0)
    k = h / 3
    s.sub(0, -0.03, 0.9 + h / 2).poly([(-0.45 * k, -0.55 * k), (0.55 * k, 0), (-0.45 * k, 0.55 * k)], 0, 0.05, "rust", rot=(PI / 2, 0, 0))
    n = round(w * 5.5)
    for i in range(n):          # film perforations top and bottom
        for z in (0.93, 0.9 + h - 0.1):
            s.box(-w / 2 + 0.12 + (w - 0.24) * i / (n - 1), 0.05, z, 0.09, 0.05, 0.07, "paper", bev=0)
    cols = ["coral", "white", "teal", "mustard", "blue", "white", "red", "sky", "purple", "white", "green", "orange", "white", "yellow"]
    i = 0
    for row, count in enumerate((6, 5, 3) if big else (3, 4)):
        for c in range(count):
            x, y = (c - (count - 1) / 2) * (1.35 if big else 0.95), (-1.9 - 1.75 * row) if big else (-1.35 - 1.25 * row)
            s.sub(x, y, 0, 0, 1.25 if big else 1).car(0, 0, cols[i % 14], PI / 2)
            if big:
                for dx in (-0.66, 0.66):
                    s.box(x + dx, y, 0, 0.05, 1.3, 0.012, "white", bev=0)
            i += 1
    if big:
        s.box(5.1, -1.5, 0, 1.3, 1.1, 1.0, "white")          # the snack bar
        s.box(5.1, -1.5, 1.0, 1.5, 1.35, 0.12, "coral")
        s.wins("l", -2.06, [4.8, 5.4], [0.4], 0.4, 0.36)
        for x in (4.5, 5.0, 5.6):
            s.person(x, -2.6)
        b.light(0.8, -0.8, 1.6, 70, "#FFE2B0", 0.8)
        s.light(5.1, -2.5, 0.7, 14)
    else:
        b.light(-0.2, 0.2, 1.7, 34, "#FFE2B0", 0.8)


# == Device Quay: things for phones, headsets, rooms and ears =========================

def quest(b):
    """A headset that becomes a Mac's monitors: a giant headset, and the three screens it sees."""
    b.cyl(0, 0, 0, 2.7, 0.1, "white", seg=64)
    b.cyl(0, 0, 0.1, 2.5, 0.05, "teal", seg=64)
    h = b.sub(0.95, -0.95, 0.15, Q, 1.3)
    h.box(0, 0, 0.1, 2.3, 0.85, 1.1, "white", bev=0.3)
    h.box(0, -0.38, 0.2, 2.1, 0.16, 0.9, "ink", bev=0.07)
    for x in (-0.68, 0, 0.68):
        h.box(x, -0.48, 0.38, 0.2, 0.04, 0.54, "glow:sky", bev=0.0)
    for sx in (-1, 1):
        h.tube([(sx * 1.1, 0.1, 0.65), (sx * 1.35, 0.7, 0.8), (sx * 0.95, 1.35, 0.85), (0, 1.55, 0.85)], 0.12, "grey", smooth=True)
    h.tube([(0, 0.2, 1.15), (0, 0.8, 1.55), (0, 1.5, 0.9)], 0.1, "grey", smooth=True)
    h.tube([(1.1, 0.2, 0.3), (1.6, 0.0, 0.05), (1.75, -0.5, 0.05)], 0.05, "coral", smooth=True)
    s = b.sub(-0.95, 0.95, 0, Q)
    for k, (x, y, a, w) in enumerate(((-1.72, -0.25, 0.55, 1.35), (0, 0.15, 0, 2.0), (1.72, -0.25, -0.55, 1.35))):
        g = s.sub(x, y, 1.5 + (0.12 if k == 1 else 0), a)
        one = [g.box(0, 0, 0, w, 0.09, 1.35, "ink", bev=0.04), g.box(0, -0.05, 0.08, w - 0.16, 0.03, 1.19, "navy" if k == 1 else "glow:sky", bev=0)]
        for r in range(5):
            one.append(g.box(-w * 0.14 + 0.07 * (r % 2), -0.075, 0.98 - 0.19 * r, w * (0.42 + 0.12 * (r % 3)), 0.02, 0.08,
                             (["glow:coral", "glow:white", "glow:mustard", "glow:white", "glow:mint"] if k == 1 else ["coral", "white", "teal", "white", "blue"])[(r + k) % 5], bev=0))
        g.anim(one, lambda t, k=k: T((0, 0, 0.08 * sin(2 * PI * (t + k / 3)))))
    b.light(0.0, 0.0, 1.9, 26, "#A9D8FF")


def roomprint(b):
    """Scans a room into a measured plan: a house with its roof lifted off and the laser still sweeping."""
    b.box(0, 0.1, 0, 4.4, 4.0, 0.14, "wood")
    H = 1.25
    for x, y, sx, sy in ((-2.13, 0.1, 0.14, 4.0), (0, 2.03, 4.4, 0.14), (0.35, 1.25, 0.12, 1.5), (-1.1, 0.0, 1.95, 0.12)):
        b.box(x, y, 0.14, sx, sy, H, "white", bev=0.015)
    for x, sx in ((-1.7, 1.0), (1.35, 1.7)):       # low front walls, so the rooms show
        b.box(x, -1.83, 0.14, sx, 0.14, 0.34, "white", bev=0.015)
    b.box(2.13, 0.1, 0.14, 0.14, 4.0, 0.34, "white", bev=0.015)
    b.win("l", 1.94, -0.9, 0.6, 0.8, 0.55, "win", 0.06)
    b.win("l", 1.94, 1.35, 0.6, 0.8, 0.55, "win", 0.06)
    b.win("r", -2.04, -0.95, 0.6, 0.8, 0.55, "win", 0.06)
    b.box(-1.3, 1.35, 0.14, 1.0, 1.15, 0.28, "blue", bev=0.06)       # bed
    b.box(-1.3, 1.75, 0.4, 0.85, 0.3, 0.1, "paper", bev=0.04)
    b.box(1.35, 1.6, 0.14, 1.25, 0.5, 0.5, "silver")                 # kitchen
    b.box(1.35, 1.6, 0.64, 1.3, 0.55, 0.05, "ink", bev=0)
    b.box(-1.25, -1.1, 0.14, 1.35, 0.5, 0.26, "coral", bev=0.06)     # sofa
    b.box(-1.25, -0.88, 0.14, 1.35, 0.16, 0.5, "coral", bev=0.05)
    b.cyl(1.05, -0.55, 0.5, 0.52, 0.06, "woodd")                     # table
    b.cyl(1.05, -0.55, 0.14, 0.07, 0.4, "woodd", seg=12)
    for a in (20, 110, 200, 290):
        b.box(1.05 + 0.75 * cos(rad(a)), -0.55 + 0.75 * sin(rad(a)), 0.14, 0.26, 0.26, 0.3, "mustard")
    beam = [b.box(0, 0.1, 0.16, 0.05, 3.85, H + 0.22, "laser", bev=0), b.box(0, 0.1, H + 0.36, 0.07, 3.9, 0.04, "glow:red", bev=0),
            b.box(0, 0.1, 0.15, 0.09, 3.85, 0.02, "glow:red", bev=0)]     # the scan line
    b.anim(beam, lambda t: T((1.95 * cos(2 * PI * t), 0, 0)))
    def dim(p, q, z, face):                                            # dimension lines, like the plan it prints
        b.tube([(*p, z), (*q, z)], 0.028, "red")
        for e in (p, q):
            b.sph(*e, z, 0.07, "red", seg=10)
    dim((-2.2, -2.45), (2.2, -2.45), 0.06, "l")
    dim((2.62, -1.9), (2.62, 2.1), 0.06, "r")
    b.light(-1.1, -0.9, 1.3, 9)
    b.light(1.1, 0.4, 1.3, 9)
    b.light(-1.1, 1.0, 1.3, 7)


def macpad(b):
    """An iPhone that becomes a Mac's trackpad and keyboard: both, at the size of a plaza."""
    k = b.sub(0.2, -1.45, 0)
    k.box(0, 0, 0, 5.0, 1.9, 0.22, "silver", bev=0.08)
    for r in range(4):
        n = 11 if r < 3 else 0
        for c in range(n):
            m = "coral" if (r, c) in ((0, 0),) else ("mustard" if (r, c) == (1, 10) else "paper")
            key = k.box(-2.15 + 0.43 * c, 0.66 - 0.42 * r, 0.2, 0.35, 0.34, 0.13, m, bev=0.04)
            if (r, c) in ((1, 3), (2, 7), (0, 6)):
                ph = {3: 0, 7: 0.33, 6: 0.66}[c]
                k.anim(key, lambda t, ph=ph: T((0, 0, -0.09 * max(0, sin(2 * PI * (t + ph))) ** 4)))
    for x, w, m in ((-1.75, 1.15, "stone"), (0.15, 2.4, "paper"), (1.95, 0.95, "stone")):
        k.box(x, -0.62, 0.2, w, 0.34, 0.13, m, bev=0.04)
    p = b.sub(-0.35, 1.35, 0.0, 0)                          # the phone, propped up
    g = p.sub(0, 0, 0.05)
    tilt = -0.42
    def P(x, u, w, h, d, m, lift, bev=0.0):
        o = g.box(x, 0, 0, w, d, h, m, bev=bev)
        o.matrix_world = g.base @ RX(tilt) @ T((x, -lift, u))
        return o
    P(0, 0, 3.9, 2.35, 0.22, "ink", 0, 0.1)
    P(0, 0.12, 3.62, 2.1, 0.03, "glow:navy", 0.115)
    for r, m in ((0.72, "glow:sky"), (0.46, "glow:sky"), (0.16, "paper")):
        o = g.tor(0, 0, 0, r, 0.035, m, seg=48)
        o.matrix_world = g.base @ RX(tilt) @ T((0.35, -0.15, 1.18)) @ RX(PI / 2)
        g.anim(o, lambda t, r=r: T((0, 0, 0)))
    P(-1.7, 0.85, 0.06, 0.6, 0.04, "paper", 0.12)
    f = b.sub(0.1, 0.25, 1.55)                               # the finger
    b.light(0.3, -0.2, 1.6, 20, "#A9D8FF")
    b.person(2.35, 0.6)
    b.person(2.55, 1.1)


def speaker(b):
    """Every phone in the room plays in step: one huge speaker, and a crowd holding up their phones."""
    b.box(0, 1.2, 0, 4.9, 2.4, 0.3, "purple", bev=0.05)
    b.box(0, 1.55, 0.3, 2.3, 1.4, 3.1, "ink", bev=0.09)
    for z, r in ((1.15, 0.78), (2.6, 0.48)):
        b.cyl(0, 0.86, z + 0.3 - 0.3, r, 0.05, "slate", rot=(PI / 2, 0, 0))
        b.tor(0, 0.82, z, r, 0.06, "grey", rot=(PI / 2, 0, 0))
        cone = [b.cyl(0, 0.83, z, r * 0.82, 0.12, "coral", r2=r * 0.55, rot=(PI / 2, 0, 0)), b.sph(0, 0.72, z, r * 0.3, "mustard", seg=20)]
        b.anim(cone, lambda t, z=z: T((0, -0.08 * max(0, sin(2 * PI * t * 4)), 0)))
    b.win("r", 1.16, 1.55, 0.5, 0.9, 2.6, "glow:purple", 0.04)
    for x in (-1.95, 1.95):
        b.box(x, 1.5, 0.3, 1.0, 1.0, 1.7, "ink", bev=0.06)
        for z in (0.75, 1.5):
            b.cyl(x, 0.99, z, 0.32, 0.05, "teal", rot=(PI / 2, 0, 0))
            b.cyl(x, 0.95, z, 0.14, 0.05, "mustard", rot=(PI / 2, 0, 0), seg=20)
    n = 0
    for row in range(4):
        for k in range(7):
            x, y = -2.35 + 0.78 * k + 0.35 * (row % 2) + b.r.uniform(-0.08, 0.08), -0.55 - 0.62 * row + b.r.uniform(-0.07, 0.07)
            if x > 2.6:
                continue
            c = ["coral", "blue", "mustard", "teal", "white", "pink", "green"][(k * 3 + row) % 7]
            body = [b.cyl(x, y, 0, 0.12, 0.38, c, r2=0.07, seg=12), b.sph(x, y, 0.47, 0.1, ["terra", "sand", "woodd"][(k + row) % 3], seg=12),
                    b.box(x + 0.14, y, 0.62, 0.13, 0.035, 0.22, "win" if (k + row) % 2 else "glow:sky", bev=0, rot=(0, 0, Q)),
                    b.tube([(x + 0.05, y, 0.3), (x + 0.14, y, 0.62)], 0.025, c)]
            b.anim(body, lambda t, p=(k + row) / 7: T((0, 0, 0.09 * abs(sin(2 * PI * (t * 2 + p))))))
    b.light(0, 0.1, 1.8, 34, "#E58BFF")


def jarvis(b):
    """An assistant that talks, listens, sees, remembers, and never sends a word out: a head for a house, inside its fence."""
    h = b.sub(0, 0.35, 0)
    h.box(0, 0, 0, 2.9, 2.6, 0.2, "stone")
    h.box(0, 0, 0.2, 2.6, 2.3, 2.1, "sky", bev=0.24)
    h.box(0, -1.13, 0.85, 1.9, 0.12, 0.95, "navy", bev=0.1)
    eyes = [h.cyl(x, -1.19, 1.32, 0.25, 0.05, "glow:mint", rot=(PI / 2, 0, 0)) for x in (-0.48, 0.48)]
    h.anim(eyes, lambda t: about(0, 0, 1.32, Matrix.Diagonal((1, 1, 0.12 if 0.46 < t < 0.52 else 1, 1))))
    for k in range(5):                                      # it talks
        hh = (0.1, 0.2, 0.26, 0.2, 0.1)[k]
        o = h.box(-0.3 + 0.15 * k, -1.17, 0.5 - hh / 2, 0.08, 0.05, hh, "white", bev=0)
        h.anim(o, lambda t, k=k: about(0, 0, 0.5, Matrix.Diagonal((1, 1, 0.6 + 0.5 * abs(sin(2 * PI * t * 2 + k)), 1))))
    e = h.sub(1.3, 0, 1.3)                                  # it listens
    e.cyl(0, 0, 0, 0.42, 0.2, "coral", rot=(0, PI / 2, 0))
    e.cyl(0.18, 0, 0, 0.28, 0.12, "white", rot=(0, PI / 2, 0))
    h.cyl(-1.5, 0, 1.3, 0.42, 0.2, "coral", rot=(0, PI / 2, 0))
    h.cyl(0, 0, 2.3, 0.6, 0.16, "white")
    h.cyl(0, 0, 2.46, 0.04, 0.85, "ink", seg=8)
    h.sph(0, 0, 3.38, 0.16, "glow:coral", seg=20)
    h.win("r", 1.3, 0.72, 0.4, 0.34, 0.9, "white", 0.05)
    for x in range(-6, 7):                                  # nothing leaves
        b.box(0.44 * x, -2.55, 0, 0.13, 0.07, 0.52, "white", bev=0.02)
        b.box(2.65, 0.44 * x, 0, 0.07, 0.13, 0.52, "white", bev=0.02)
    b.box(0, -2.52, 0.28, 5.4, 0.04, 0.08, "white", bev=0)
    b.box(2.62, 0, 0.28, 0.04, 5.4, 0.08, "white", bev=0)
    b.tree(-2.15, -1.75, 0.75, "leafd")
    b.tree(1.95, -1.9, 0.6, "leaf")
    b.light(0, -1.9, 0.9, 16)


def bitewing(b):
    """Reads dental X-rays on your own machine: a clinic in the shape of a molar."""
    m = b.sub(0, 0.45, 0, 0)
    for x, y in ((-0.72, -0.6), (0.72, -0.6), (-0.72, 0.6), (0.72, 0.6)):
        m.cyl(x, y, 0, 0.32, 1.05, "paper", r2=0.62, seg=28)
    import bpy
    body = m.box(0, 0, 0.75, 2.75, 2.4, 1.75, "paper", bev=0.0)
    s = body.modifiers.new("b", "BEVEL")
    s.width, s.segments = 0.62, 10
    body.data.shade_smooth()
    for x, y in ((-0.66, -0.52), (0.66, -0.52), (-0.66, 0.52), (0.66, 0.52)):
        m.sph(x, y, 2.28, 0.68, "paper", sz=0.72, lo=-20)
    m.box(0, -1.2, 0, 1.0, 0.7, 0.95, "mint", bev=0.05)
    m.box(0, -1.57, 0, 0.6, 0.05, 0.78, "win", bev=0)
    m.box(0, -1.25, 0.95, 1.2, 0.9, 0.1, "teal")
    for z in (1.45,):
        for x in (-0.72, 0.72):
            m.cyl(x, -1.14, z, 0.25, 0.1, "teal", rot=(PI / 2, 0, 0))
            m.cyl(x, -1.18, z, 0.18, 0.1, "win", rot=(PI / 2, 0, 0))
    c = m.sub(1.4, 0, 1.5)
    c.box(0, 0, -0.42, 0.08, 0.26, 0.84, "glow:teal", bev=0)
    c.box(0, 0, -0.13, 0.08, 0.84, 0.26, "glow:teal", bev=0)
    br = b.sub(-2.0, -1.9, 0, 0.35)                         # a toothbrush for a lamp post
    br.cyl(0, 0, 0, 0.09, 2.0, "coral", seg=16)
    br.box(0, 0, 2.0, 0.26, 0.16, 0.75, "coral", bev=0.07)
    br.box(0, -0.18, 2.08, 0.22, 0.22, 0.6, "sky", bev=0.02)
    x = b.sub(1.95, -1.95, 0, Q)                            # the film on its light box
    x.box(0, 0, 0, 1.45, 0.16, 1.05, "ink", bev=0.03)
    x.box(0, -0.09, 0.1, 1.28, 0.03, 0.85, "glow:sky", bev=0)
    for k in range(3):
        x.box(-0.4 + 0.4 * k, -0.115, 0.32, 0.3, 0.02, 0.32, "paper", bev=0.004)
        for d in (-0.08, 0.08):
            x.box(-0.4 + 0.4 * k + d, -0.115, 0.14, 0.08, 0.02, 0.2, "paper", bev=0)
    b.person(-0.9, -2.4)
    b.light(0, -1.8, 0.8, 16)


# == The Pier: games and moving pictures ==============================================

def solgrave(b):
    """A board game on an island that sinks as the sun dies."""
    from kit import _mesh
    r = b.r
    n = 26
    ring = [(2.25 + r.uniform(-0.22, 0.22)) for _ in range(n)]
    def land(k, z, h, m):
        b.poly([(k * ring[i] * cos(2 * PI * i / n), k * ring[i] * sin(2 * PI * i / n)) for i in range(n)], z, h, m)
    land(1.08, 0.0, 0.12, "sand")
    land(0.95, 0.1, 0.22, "leafd")
    b.poly([(1.35 * cos(a) - 0.5, 1.2 * sin(a) + 0.6) for a in [2 * PI * i / 13 for i in range(13)]], 0.32, 0.35, "green")
    b.poly([(0.9 * cos(a) - 0.7, 0.8 * sin(a) + 0.8) for a in [2 * PI * i / 9 for i in range(9)]], 0.67, 0.35, "rock")
    b.cyl(-0.75, 0.85, 1.0, 0.75, 1.0, "rock", r2=0.42, seg=9)
    b.box(-0.75, 0.85, 1.95, 0.62, 0.62, 0.95, "stone")
    b.wins("l", 0.53, [-0.75], [2.3], 0.18, 0.36)
    b.wins("r", -0.43, [0.85], [2.3], 0.18, 0.36)
    b.cyl(-0.75, 0.85, 2.9, 0.52, 0.75, "ink", r2=0.02, seg=8)
    s = b.sub(1.55, 1.75, 2.55)                             # the dying sun
    sun = [s.sph(0, 0, 0, 0.62, "glow:orange"), s.tor(0, 0, 0, 0.86, 0.035, "gold", rot=(PI / 2, 0, Q))]
    for k in range(12):
        a = 2 * PI * k / 12
        sun.append(s.cyl(0.98 * cos(a) * cos(Q), 0.98 * cos(a) * sin(Q), 0.98 * sin(a), 0.045, 0.2, "gold", seg=8,
                         rot=(0, PI / 2 - a, Q)))
    s.anim(sun[1:], lambda t: RZ(Q) @ RY(2 * PI * t / 12) @ RZ(-Q))
    for x, y, m in ((0.9, -0.6, "red"), (1.35, 0.1, "blue"), (0.2, -1.25, "mustard"), (-1.1, -1.05, "purple")):    # the four houses
        b.cyl(x, y, 0.32, 0.24, 0.1, "ink", seg=20)
        b.cyl(x, y, 0.42, 0.19, 0.5, m, r2=0.09, seg=20)
        b.sph(x, y, 1.0, 0.14, m, seg=16)
    for x, y in ((-1.7, -0.3), (-1.6, 0.3), (0.5, 1.3), (1.0, 0.9)):
        b.cyl(x, y, 0.3, 0.3, 0.75, "leafd", r2=0.02, seg=7)
    for k in range(5):                                      # a province already gone
        o = b.box(1.75 + 0.35 * (k % 2), -1.75 + 0.25 * k - 0.4, 0.02, 0.5, 0.4, 0.14, "rock", rot=(0.12 * k, 0.1, 0.5 * k))
    b.light(1.5, 1.2, 2.4, 60, "#FF9A45", 0.5)


def barons(b):
    """A property game on a living map of Washington, DC: the Beltway, an obelisk and small red hotels."""
    b.box(0, 0, 0, 5.4, 5.4, 0.1, "paper", bev=0.03)
    b.box(0, 0, 0.08, 5.0, 5.0, 0.05, "grass", bev=0)
    b.tube([(-2.5, -0.9, 0.1), (-1.2, -0.5, 0.1), (-0.4, -1.3, 0.1), (0.6, -1.7, 0.1), (0.9, -2.5, 0.1)], 0.2, "water", smooth=True)
    b.cyl(0, 0, 0.1, 2.35, 0.05, "road", seg=64)
    b.cyl(0, 0, 0.1, 1.95, 0.07, "leaf", seg=64)
    b.tor(0, 0, 0.155, 2.15, 0.018, "white", seg=64)
    b.tube([(-1.8, -0.75, 0.11), (-0.8, -0.75, 0.11), (-0.2, -1.3, 0.11), (0.4, -1.9, 0.11)], 0.16, "water", smooth=True)
    b.box(-0.35, 0.35, 0.14, 0.9, 0.9, 0.14, "stone")
    b.cyl(-0.35, 0.35, 0.28, 0.33, 2.7, "white", r2=0.2, seg=4, rot=(0, 0, Q))
    b.cyl(-0.35, 0.35, 2.98, 0.2, 0.34, "white", r2=0.01, seg=4, rot=(0, 0, Q))
    b.sph(-0.35, 0.35, 3.36, 0.045, "glow:red", seg=10)
    c = b.sub(0.95, 1.05, 0.14)                             # the Capitol
    c.box(0, 0, 0, 1.35, 0.7, 0.42, "white")
    c.cyl(0, 0, 0.42, 0.34, 0.25, "white")
    c.sph(0, 0, 0.66, 0.32, "white", lo=0, sz=1.15)
    c.cyl(0, 0, 1.0, 0.05, 0.2, "white", seg=10)
    c.wins("l", -0.36, [-0.5, -0.25, 0.25, 0.5], [0.12], 0.12, 0.2, frame=None)
    for x, y, m, k in ((0.75, -0.55, "green", 1), (1.2, -0.45, "green", 1), (1.0, -1.05, "red", 2), (-1.3, 0.35, "green", 1), (-1.25, 1.0, "red", 2), (-0.55, 1.35, "green", 1)):
        w, h = (0.3, 0.26) if k == 1 else (0.48, 0.5)
        b.box(x, y, 0.16, w, w * 0.8, h, m)
        b.gable(x, y, 0.16 + h, w * 1.12, w * 0.95, 0.18, m)
        b.win("l", y - w * 0.41, x, 0.26, w * 0.4, h * 0.5)
    for k, m in enumerate(("red", "blue", "mustard", "white")):
        o = b.car(0, 0, m)
        b.anim(o, lambda t, k=k: RZ(2 * PI * (t + k) / 4) @ T((2.15, 0, 0.12)) @ RZ(PI / 2) @ Matrix.Scale(0.62, 4))
    d = b.sub(2.3, -2.3, 0.13, 0.4)
    d.box(0, 0, 0, 0.5, 0.5, 0.5, "white", bev=0.08)
    for x, y in ((-0.12, -0.12), (0.12, 0.12), (0, 0)):
        d.cyl(x, y, 0.5, 0.05, 0.01, "ink", seg=12)
    b.light(-0.3, -0.7, 0.8, 18)


def modeldex(b):
    """Every AI model as a collectible card: a house of cards."""
    cols = ["coral", "teal", "mustard", "purple", "blue", "green", "red", "sky", "orange"]
    def card(s, x, z, lean, m):
        w, h = 1.35, 1.12
        c = [s.box(x, 0, z, 0.05, w, h, "paper", bev=0.015), s.box(x + 0.03 * (1 if lean < 0 else 1), 0, z + 0.09, 0.03, w - 0.2, h - 0.18, m, bev=0)]
        e = s.cyl(x + 0.045, 0, z + 0.66, 0.24, 0.02, "win", rot=(0, PI / 2, 0), seg=20)
        g = [s.box(x + 0.045, 0, z + 0.17 + 0.1 * k, 0.03, w * (0.6 - 0.15 * k), 0.045, "paper", bev=0) for k in range(2)]
        for o in (*c, e, *g):
            o.matrix_world = s.base @ about(x, 0, z, RY(lean)) @ s.base.inverted() @ o.matrix_world
    s = b.sub(-0.15, 0.55, 0)
    s.box(0, 0, 0, 4.4, 2.0, 0.14, "wood")
    n, d, top, z = 0, 0.27, 1.09, 0.14
    for level, count in enumerate((3, 2, 1)):
        for k in range(count):
            x = (k - (count - 1) / 2) * 1.2
            card(s, x - 0.31, z, d, cols[n % 9]); n += 1
            card(s, x + 0.31, z, -d, cols[n % 9]); n += 1
        z += top
        if count > 1:
            s.box(0, 0, z, 1.2 * (count - 1) + 0.75, 1.4, 0.05, "paper", bev=0.01)
            s.box(0, 0, z + 0.045, 1.2 * (count - 1) + 0.6, 1.22, 0.012, "coral" if level else "teal", bev=0)
            z += 0.05
    f = b.sub(1.2, -1.75, 0)                                # a hand of cards laid out
    for k, m in enumerate(("mustard", "coral", "blue", "teal")):
        g = f.sub(-2.45 + 1.0 * k, 0.1 * (k % 2), 0.0, 0.12 - 0.09 * k)
        g.box(0, 0, 0, 0.85, 1.2, 0.05, "paper", bev=0.015)
        g.box(0, 0.0, 0.05, 0.72, 1.06, 0.015, m, bev=0)
        g.cyl(0, 0.18, 0.065, 0.2, 0.012, "glow:white", seg=20)
        g.box(0, -0.25, 0.065, 0.5, 0.06, 0.012, "paper", bev=0)
        g.box(-0.06, -0.38, 0.065, 0.38, 0.06, 0.012, "paper", bev=0)
    b.person(2.45, -0.6)
    b.light(0.4, -1.0, 1.0, 20)
    b.light(1.9, 0.6, 1.4, 14)


def blender(b):
    """Skills that make films from scripts: a sound stage, a clapperboard and a camera."""
    pts = [(-1.6, 0), (1.6, 0), (1.6, 1.05)] + [(1.6 * cos(a), 1.05 + 1.05 * sin(a)) for a in [PI * k / 18 for k in range(1, 18)]] + [(-1.6, 1.05)]
    b.poly(pts, 0, 3.3, "orange", loc=(-1.45, 0.75), rot=(PI / 2, 0, PI / 2))
    h = b.sub(1.86, 0.75, 0)
    h.poly([(p[0] * 0.92, p[1] * 0.92 if p[1] else 0) for p in pts], 0, 0.06, "white", rot=(PI / 2, 0, PI / 2))
    h.box(0.08, 0, 0, 0.06, 1.7, 1.45, "ink", bev=0)
    h.box(0.1, 0, 0, 0.06, 1.45, 1.25, "win", bev=0)
    h.box(0.12, 0.3, 0, 0.06, 0.05, 1.3, "ink", bev=0)
    b.text("STAGE", 1.95, 0.75, 1.75, 0.4, "ink", "r", 0.02)
    for k in range(3):
        b.box(-0.8 + 0.95 * k, -0.87, 0.55, 0.55, 0.05, 0.5, "win", bev=0)
    c = b.sub(-1.35, -1.75, 0, Q * 0.6)                     # clapperboard
    c.box(0, 0, 0, 1.9, 0.14, 1.25, "ink", bev=0.02, rot=(-0.12, 0, 0))
    for k in range(3):
        c.box(-0.1 * (k % 2), -0.075 + 0.03 * k, 0.24 + 0.3 * k, 1.5 - 0.35 * (k % 2), 0.03, 0.07, "paper", bev=0, rot=(-0.12, 0, 0))
    def bar(z, lean):
        out = [c.box(0, 0.15, z, 1.9, 0.14, 0.26, "ink", bev=0.01)]
        for k in range(4):
            out.append(c.poly([(-0.85 + 0.46 * k, 0.0), (-0.62 + 0.46 * k, 0.0), (-0.5 + 0.46 * k, 0.26), (-0.73 + 0.46 * k, 0.26)], 0, 0.02, "paper", rot=(PI / 2, 0, 0)))
            out[-1].matrix_world = c.base @ T((0, 0.07, z)) @ RX(PI / 2) 
        return out
    bar(1.24, 0)
    top = bar(1.52, 0)
    c.anim(top, lambda t: about(-0.95, 0, 1.52, RY(-0.5 * max(0, sin(2 * PI * t)) ** 0.6 - 0.06)))
    k = b.sub(1.55, -1.85, 0, Q * 3.4)                      # the camera, looking at it
    for a in (90, 210, 330):
        k.tube([(0, 0, 1.0), (0.5 * cos(rad(a)), 0.5 * sin(rad(a)), 0)], 0.04, "ink")
    k.box(0, 0, 1.0, 0.85, 0.42, 0.5, "slate", bev=0.05)
    k.cyl(0.42, 0, 1.25, 0.16, 0.35, "ink", r2=0.2, rot=(0, PI / 2, 0), seg=20)
    reels = [[k.cyl(x, 0.06, 1.75, 0.27, 0.12, "ink", rot=(PI / 2, 0, 0), seg=24), *[k.cyl(x + 0.14 * cos(rad(a)), 0.1, 1.75 + 0.14 * sin(rad(a)), 0.05, 0.2, "paper", rot=(PI / 2, 0, 0), seg=10) for a in (0, 120, 240)]] for x in (-0.25, 0.3)]
    for x, rl in zip((-0.25, 0.3), reels):
        k.anim(rl, lambda t, x=x: about(x, 0, 1.75, RY(2 * PI * t / 3)))
    k.sph(-0.35, -0.22, 1.4, 0.04, "glow:red", seg=10)
    b.light(2.7, 0.75, 0.9, 20)
    b.light(-0.6, -2.4, 1.2, 14)


# == Green plots between the buildings ================================================

def park(b, kind=0):
    r = b.r
    if kind == 0:
        b.cyl(0, 0, 0, 1.35, 0.14, "stone")
        b.cyl(0, 0, 0.1, 1.2, 0.07, "water")
        b.cyl(0, 0, 0.1, 0.14, 0.7, "stone", seg=16)
        b.cyl(0, 0, 0.7, 0.4, 0.1, "stone", r2=0.5)
        b.cyl(0, 0, 0.78, 0.42, 0.04, "water")
        spots = [(-2.2, -2.2), (2.2, 2.2), (-2.2, 2.1), (2.2, -2.2), (0, 2.4), (-2.4, 0)]
    elif kind == 1:
        spots = [(-2.0, -1.9), (-0.9, -2.2), (0.3, -1.9), (1.9, -2.0), (-2.2, -0.6), (-0.9, -0.5), (0.7, -0.4), (2.1, -0.5), (-1.8, 0.9), (-0.3, 0.9), (1.2, 1.1), (2.3, 1.0), (-2.1, 2.2), (-0.8, 2.2), (0.6, 2.3), (2.0, 2.3)]
    else:
        for x, y, w, h in ((-1.3, -1.2, 2.1, 1.9), (1.4, 1.2, 1.9, 2.1)):
            for k in range(5):
                b.box(x, y - h / 2 + h * (k + 0.5) / 5, 0, w, h / 5 * 0.62, 0.14, ["coral", "mustard", "leaf", "pink", "leafd"][k], bev=0.03)
        spots = [(1.6, -1.5), (-1.6, 1.6), (2.4, -2.3), (-2.4, 2.4)]
    for i, (x, y) in enumerate(spots):
        b.tree(x + r.uniform(-0.15, 0.15), y + r.uniform(-0.15, 0.15), r.uniform(0.85, 1.3), None if r.random() > 0.16 else "blossom",
               "pine" if (kind == 1 and r.random() < 0.45) else "round")
    if kind != 1:
        for x, y in ((1.1, -1.7), (-1.7, 0.6)):
            b.box(x, y, 0, 0.7, 0.24, 0.2, "wood")
        b.person(0.6, -2.2)
        b.person(-1.9, -1.0)


# == The line so far: five stops, left to right in time =================================
STOPS = [("RAKUTEN SYMPHONY", "2021 - 2023", "red"), ("VIRGINIA TECH", "M.Eng. 2023 - 2025", "rustd"),
         ("COMMONWEALTH CYBER", "2024", "teal"), ("22ND CENTURY", "co-op 2024 - 2025", "blue"), ("22ND CENTURY", "2025 - now", "navy")]


def line(b):
    """My career as a railway line. x runs along the screen; b is already turned to face the viewer."""
    L, W = 23.4, 6.2
    b.box(0, 0, -0.45, L, W, 0.45, "grass", bev=0)
    z = -0.45
    for m, h in (("dirt", 0.4), ("clay", 0.45), ("rock", 0.5)):
        z -= h
        b.box(0, 0, z, L, W, h, m, bev=0)
    b.box(0, -1.75, 0, L, 1.5, 0.07, "stone", bev=0)
    for k in range(78):
        b.box(-L / 2 + 0.15 + 0.3 * k, -1.75, 0.07, 0.12, 0.95, 0.05, "woodd", bev=0)
    for y in (-2.05, -1.45):
        b.box(0, y, 0.12, L, 0.07, 0.07, "silver", bev=0)
    for i, (name, years, m) in enumerate(STOPS):
        s = b.sub(-9.2 + 4.6 * i, 0, 0)
        s.box(0, -0.35, 0, 4.2, 1.0, 0.24, "curb")
        for x in (-1.75, 1.75):
            s.box(x, -0.2, 0.24, 0.1, 0.1, 1.0, "ink", bev=0)
        s.box(0, -0.2, 0.62, 4.1, 0.12, 1.2, m, bev=0.03)
        t = s.text(name, 0, -0.27, 1.42, 0.62, "glow:white", depth=0.01)
        t2 = s.text(years, 0, -0.27, 0.9, 0.44, "glow:white", depth=0.01)
        s.lamp(2.2, -0.5)
        for k in range(i % 3 + 1):
            s.sub(0, 0, 0.24).person(-1.4 + 0.5 * k, -0.6)
    s = b.sub(-9.2, 1.7)                              # telecom mast
    s.box(0.7, 0, 0, 2.0, 1.4, 2.1, "white"); s.wins("l", -0.71, [0.1, 0.7, 1.3], [1.35], 0.36, 0.5)
    for a in range(3):
        s.tube([(-1.1 + 0.5 * cos(a * 2.1), 0.5 * sin(a * 2.1), 0), (-1.1, 0, 3.6)], 0.05, "red")
    for zz in (1.2, 2.2, 3.0):
        s.tor(-1.1, 0, zz, 0.5 * (1 - zz / 3.8), 0.03, "white", seg=12)
    s.sph(-1.1, 0, 3.7, 0.12, "glow:red", seg=12)
    s = b.sub(-4.6, 1.7)                              # a stone hall
    s.box(0, 0, 0, 3.6, 1.4, 1.95, "stone"); s.box(0, 0.05, 0, 1.2, 1.7, 2.9, "stone")
    for x in (-0.45, 0, 0.45):
        s.box(x, -0.7, 2.9, 0.26, 0.2, 0.24, "stone")
    for x in (-1.6, -1.15, 1.15, 1.6):
        s.box(x, -0.6, 1.95, 0.24, 0.2, 0.2, "stone")
    s.wins("l", -0.71, [-1.4, -0.9, 0.9, 1.4], [1.3], 0.24, 0.5); s.win("l", -0.81, 0, 2.05, 0.4, 0.6)
    s = b.sub(0, 1.7)                                 # a 5G testbed
    s.box(-0.6, 0, 0, 2.2, 1.3, 2.0, "mint"); s.wins("l", -0.66, [-1.2, -0.6, 0.0], [1.35], 0.36, 0.45)
    s.cyl(1.2, 0, 0, 0.06, 2.9, "ink", seg=10)
    for zz in (2.0, 2.45):
        for a in (-0.6, 0, 0.6):
            s.box(1.2 + 0.28 * sin(a), -0.24 * cos(a), zz, 0.15, 0.07, 0.4, "white", rot=(0, 0, a), bev=0.02)
    s.sph(1.2, 0, 2.95, 0.09, "glow:teal", seg=12)
    s.sph(-0.6, 0, 2.35, 0.5, "white", lo=25, rot=(rad(150), 0, 0.4))
    s = b.sub(4.6, 1.7)
    s.box(0, 0, 0, 2.6, 1.4, 2.3, "sky"); s.box(0, 0, 2.3, 2.75, 1.55, 0.12, "white")
    s.wins("l", -0.71, [-0.9, -0.3, 0.3, 0.9], [1.4], 0.36, 0.5)
    s = b.sub(9.2, 1.7)
    s.box(-0.5, 0, 0, 1.9, 1.5, 3.5, "blue"); s.box(-0.5, 0, 3.5, 2.05, 1.65, 0.12, "white")
    s.box(1.2, 0.1, 0, 1.4, 1.3, 2.5, "white"); s.box(1.2, 0.1, 2.5, 1.52, 1.42, 0.1, "slate")
    s.wins("l", -0.76, [-1.05, -0.5, 0.05], [1.4, 2.05, 2.7], 0.34, 0.42); s.wins("l", -0.56, [0.95, 1.45], [1.4, 1.95], 0.32, 0.36)
    s.flag(-2.0, 0.9)
    e = b.sub(9.6, -1.75, 0.19)                       # the train has got as far as today
    def wagon(x, m, w=2.6):
        e.box(x, 0, 0.18, w, 0.84, 0.72, m, bev=0.07); e.box(x, 0, 0.9, w + 0.06, 0.9, 0.09, "white", bev=0.03)
        for k in range(int(w / 0.6)):
            e.box(x - w / 2 + 0.38 + 0.6 * k, -0.43, 0.5, 0.36, 0.03, 0.27, "win", bev=0)
        for dx in (-w / 2 + 0.45, w / 2 - 0.45):
            e.cyl(x + dx, -0.36, 0.13, 0.15, 0.08, "black", rot=(PI / 2, 0, 0), seg=16)
    wagon(0, "red", 2.4); wagon(-2.75, "mustard"); wagon(-5.55, "teal")
    e.box(1.24, 0, 0.25, 0.2, 0.7, 0.4, "red", bev=0.06); e.box(1.33, -0.2, 0.32, 0.04, 0.14, 0.12, "lamp", bev=0)
    for x, y, h in ((-7.1, 1.6, 1.3), (-2.3, 2.0, 1.4), (2.35, 1.5, 1.2), (6.9, 1.7, 1.4), (-11.2, 1.0, 1.1), (6.6, 2.5, 1.0), (-7.0, 2.6, 1.0), (2.6, 2.6, 1.1)):
        b.tree(x, y, h, None, "pine" if h > 1.35 else "round")
    for x in (-10.8, -6.2, -1.6, 3.0):
        b.tree(x, -2.75, 0.5)


DISTRICTS = [
    dict(key="works", ground="pave", plots=[("deepr", deepr), ("easyloops", easyloops), ("TraceForge", traceforge), ("orbit-cli", orbit),
                                            ("decision-model-orchestrator", decision), ("blindfold", blindfold),
                                            ("swarm-control", swarm), ("servicing-agent-demo", servicing)]),
    dict(key="rust", ground="sand", plots=[("table-aware-chunker", chunker), ("insurance-clause-search", insurance),
                                           ("permission-aware-vector-search", permission), ("resume-ranker-audit", ranker),
                                           ("rag-release-gate", gate), ("rust-next-to-python", twins)], wide=("rag-in-rust-course", course)),
    dict(key="quay", ground="mint", plots=[("quest-display", quest), ("roomprint", roomprint), ("macpad", macpad), ("one-speaker", speaker),
                                           ("jarvis", jarvis), ("bitewing", bitewing)]),
    dict(key="pier", ground="water", plots=[("solgrave", solgrave), ("beltway-barons", barons), ("modeldex", modeldex), ("blender-video-skills", blender)]),
]
