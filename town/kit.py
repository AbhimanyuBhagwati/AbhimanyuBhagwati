"""Primitives, colours and light for the town. Runs inside Blender's Python."""
import math
import random

import bpy
from mathutils import Matrix, Vector

S = 7.6                 # one plot, side to side
ELEV = math.radians(40)  # how far the camera looks down
FONT = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"

PAL = dict(
    white="#F4F1EA", paper="#FCFBF7", stone="#CFCBC0", grey="#9DA3A6", slate="#505B66", ink="#222C3A", black="#14171C",
    rust="#C8562B", rustd="#8C3417", brick="#B65A40", terra="#DB9470", mustard="#E7AE36", yellow="#F7D052",
    orange="#EF7C31", coral="#EC6B5D", red="#D73E33", pink="#F3AFBC", teal="#1F8C86", mint="#A3D6C2",
    green="#5C9C56", leaf="#74B25F", leafd="#43854F", grass="#9BBF7C", blue="#3B78C9", sky="#A3CFE8", navy="#253C66",
    purple="#7B5CB6", wood="#BE8854", woodd="#805534", bronze="#B4753A", silver="#C9CED3", gold="#E8BB3B",
    road="#626A73", curb="#E2DFD7", sand="#EDDCAC", water="#4BA6C8", deep="#2C7FA6", pave="#CDD1D0",
    dirt="#B98B5E", clay="#A8623F", rock="#7C6A5E", brown="#5B4032", blossom="#F2B8C6", snow="#FFFFFF",
)
GLASS = "#56748C"


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


_mats = {}


def mat(name):
    """'rust' is a matte paint; 'win' a window; 'glow:red' a lamp of that colour; 'lamp' a street lamp."""
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    if name == "win":
        base, rough = GLASS, 0.18
    elif name == "lamp":
        base, rough = "#FFF3D0", 0.4
    elif name == "flag":
        base, rough = PAL["red"], 0.7
    elif name == "laser":
        base, rough = PAL["red"], 0.5
        p.inputs["Alpha"].default_value = 0.3
    elif name.startswith("glow:"):
        base, rough = PAL[name[5:]], 0.35
    else:
        base, rough = PAL[name], {"water": 0.12, "deep": 0.12, "silver": 0.3, "gold": 0.3, "bronze": 0.35,
                                  "black": 0.35}.get(name, 0.72)
    p.inputs["Base Color"].default_value = lin(base)
    p.inputs["Roughness"].default_value = rough
    if name in ("silver", "gold", "bronze"):
        p.inputs["Metallic"].default_value = 0.55
    _mats[name] = m
    return m


def set_light(mode, active):
    """mode: day or night. active: the flags are up."""
    night = mode == "night"
    for name, m in _mats.items():
        p = m.node_tree.nodes["Principled BSDF"]
        e, s, base = p.inputs["Emission Color"], p.inputs["Emission Strength"], p.inputs["Base Color"]
        s.default_value = 0
        if name == "win":
            base.default_value = lin(GLASS if not night else "#1B2735")
            if night:
                e.default_value, s.default_value = lin("#FFB04A"), 2.1
        elif name == "laser":
            e.default_value, s.default_value = lin(PAL["red"]), 1.4 if night else 0.6
        elif name == "lamp" and night:
            e.default_value, s.default_value = lin("#FFD28A"), 5
        elif name == "flag" and night:
            e.default_value, s.default_value = lin(PAL["red"]), 0.75
        elif name.startswith("glow:"):
            if night:
                e.default_value, s.default_value = lin(PAL[name[5:]]), 1.9
            elif not night:
                e.default_value, s.default_value = lin(PAL[name[5:]]), 0.25
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            kind = o.get("kind")
            o.hide_render = not {"sun": not night, "moon": night, "street": night, "own": night}.get(kind, True)
        elif o.get("kind") == "flag":
            o.hide_render = not active
    w = bpy.context.scene.world.node_tree.nodes["Background"]
    w.inputs["Color"].default_value = lin("#DCEBFA") if not night else lin("#3C5FA8")
    w.inputs["Strength"].default_value = 0.72 if not night else 0.27


def _obj(name, data, m=None, kind=None):
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    if m and hasattr(data, "materials"):
        data.materials.append(mat(m))
    if kind:
        o["kind"] = kind
    return o


def _mesh(verts, faces, smooth=None):
    me = bpy.data.meshes.new("m")
    me.from_pydata(verts, [], faces)
    me.validate()
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(smooth))
    return me


class B:
    """A builder that places parts relative to one plot."""

    anims = []
    flags = []

    def __init__(self, x=0, y=0, z=0, scale=1.0, seed=0):
        self.base = Matrix.Translation((x, y, z)) @ Matrix.Scale(scale, 4)
        self.scale = scale
        self.r = random.Random(seed)

    def sub(self, x=0, y=0, z=0, rz=0, scale=1.0):
        b = B(seed=self.r.random())
        b.base = self.base @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Scale(scale, 4)
        b.scale = self.scale * scale
        return b

    def put(self, me, m, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, kind=None):
        o = _obj("p", me, m, kind)
        from mathutils import Euler
        o.matrix_world = self.base @ Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
        if bevel:
            b = o.modifiers.new("b", "BEVEL")
            b.width, b.segments, b.limit_method = bevel, 2, "ANGLE"
        return o

    def anim(self, objs, fn):
        """fn(t) for t in [0, 1) gives a matrix applied in the plot's own space."""
        for o in objs if isinstance(objs, (list, tuple)) else [objs]:
            B.anims.append((o, self.base.copy(), self.base.inverted() @ o.matrix_world, fn))

    # -- solids: x, y are centres, z is the underside --
    def box(self, x, y, z, sx, sy, sz, m, rot=(0, 0, 0), bev=0.035, kind=None):
        a, b = sx / 2, sy / 2
        v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, sz), (a, -b, sz), (a, b, sz), (-a, b, sz)]
        f = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        return self.put(_mesh(v, f), m, (x, y, z), rot, min(bev, sx / 4, sy / 4, sz / 4), kind)

    def cyl(self, x, y, z, r, h, m, r2=None, seg=40, rot=(0, 0, 0), bev=0.0, kind=None):
        r2 = r if r2 is None else r2
        v, f = [], []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            v += [(r * math.cos(a), r * math.sin(a), 0), (r2 * math.cos(a), r2 * math.sin(a), h)]
        for k in range(seg):
            n = (k + 1) % seg
            f.append((2 * k, 2 * n, 2 * n + 1, 2 * k + 1))
        f += [tuple(range(0, 2 * seg, 2)), tuple(range(1, 2 * seg, 2))]
        return self.put(_mesh(v, f, 30 if seg > 8 else None), m, (x, y, z), rot, bev, kind)

    def sph(self, x, y, z, r, m, sz=1.0, lo=-90, seg=32, rot=(0, 0, 0), sx=1.0, sy=1.0):
        """A ball centred on z, cut off below latitude `lo`."""
        rings, v, f = 16, [], []
        for i in range(rings + 1):
            t = math.radians(lo + (90 - lo) * i / rings)
            for k in range(seg):
                a = 2 * math.pi * k / seg
                v.append((r * sx * math.cos(t) * math.cos(a), r * sy * math.cos(t) * math.sin(a), r * sz * math.sin(t)))
        for i in range(rings):
            for k in range(seg):
                n = (k + 1) % seg
                f.append((i * seg + k, i * seg + n, (i + 1) * seg + n, (i + 1) * seg + k))
        f.append(tuple(range(seg)))
        return self.put(_mesh(v, f, 40), m, (x, y, z), rot)

    def tor(self, x, y, z, R, r, m, rot=(0, 0, 0), seg=64, a0=0, a1=360):
        pts = [(R * math.cos(math.radians(a0 + (a1 - a0) * k / seg)), R * math.sin(math.radians(a0 + (a1 - a0) * k / seg)), 0)
               for k in range(seg + (a1 - a0 < 360))]
        return self.tube(pts, r, m, closed=a1 - a0 >= 360, loc=(x, y, z), rot=rot)

    def tube(self, pts, r, m, closed=False, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False):
        cu = bpy.data.curves.new("c", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, 4, True
        sp = cu.splines.new("NURBS" if smooth else "POLY")
        sp.points.add(len(pts) - 1)
        for p, q in zip(sp.points, pts):
            p.co = (*q, 1)
        sp.use_cyclic_u = closed
        if smooth:
            sp.use_endpoint_u, sp.order_u, cu.resolution_u = True, 4, 8
        return self.put(cu, m, loc, rot)

    def poly(self, pts, z, h, m, loc=(0, 0), rot=(0, 0, 0), bev=0.0):
        n = len(pts)
        v = [(x, y, 0) for x, y in pts] + [(x, y, h) for x, y in pts]
        f = [tuple(range(n)), tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        return self.put(_mesh(v, f), m, (*loc, z), rot, bev)

    def gable(self, x, y, z, sx, sy, h, m, along="x"):
        a, b = sx / 2, sy / 2
        if along == "x":
            v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, 0, h), (a, 0, h)]
            f = [(0, 1, 2, 3), (0, 1, 5, 4), (2, 3, 4, 5), (0, 3, 4), (1, 2, 5)]
        else:
            v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (0, -b, h), (0, b, h)]
            f = [(0, 1, 2, 3), (1, 2, 5, 4), (3, 0, 4, 5), (0, 1, 4), (2, 3, 5)]
        return self.put(_mesh(v, f), m, (x, y, z), bevel=0.03)

    # -- on a wall: face 'l' looks front-left (-y), 'r' front-right (+x); `at` is that wall's own y or x --
    def win(self, face, at, u, z, w, h, m="win", d=0.05):
        return self.box(u, at, z, w, d, h, m, bev=0) if face == "l" else self.box(at, u, z, d, w, h, m, bev=0)

    def wins(self, face, at, us, zs, w, h, m="win", frame="white"):
        for u in us:
            for z in zs:
                if frame:
                    self.win(face, at, u, z - 0.04, w + 0.08, h + 0.08, frame, 0.04)
                self.win(face, at, u, z, w, h, m, 0.08)

    def text(self, s, x, y, z, size, m, face="l", depth=0.05, align="CENTER", font=FONT):
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = s, size, depth, align, "CENTER"
        cu.font = bpy.data.fonts.load(font, check_existing=True)
        rot = {"l": (math.pi / 2, 0, 0), "r": (math.pi / 2, 0, math.pi / 2), "top": (0, 0, 0), "topr": (0, 0, math.pi / 2)}[face]
        return self.put(cu, m, (x, y, z), rot)

    def light(self, x, y, z, energy, color="#FFC477", size=0.25, kind="own"):
        l = bpy.data.lights.new("l", "POINT")
        l.energy, l.color, l.shadow_soft_size = energy * self.scale ** 2, lin(color)[:3], size
        o = _obj("l", l, kind=kind)
        o.matrix_world = self.base @ Matrix.Translation((x, y, z))
        return o

    # -- small things that make a town --
    def tree(self, x, y, h=1.0, m=None, kind="round"):
        m = m or self.r.choice(["leaf", "leafd", "green"])
        self.cyl(x, y, 0, 0.07 * h, 0.5 * h, "brown", seg=8)
        if kind == "pine":
            for k in range(3):
                self.cyl(x, y, (0.35 + 0.38 * k) * h, (0.52 - 0.13 * k) * h, 0.62 * h, m, r2=0.02, seg=9)
        else:
            self.put(_ico(0.5 * h, self.r), m, (x, y, 0.88 * h))
            self.put(_ico(0.33 * h, self.r), m, (x + 0.26 * h, y - 0.16 * h, 0.7 * h))

    def lamp(self, x, y):
        self.cyl(x, y, 0, 0.035, 1.15, "ink", seg=8)
        self.sph(x, y, 1.22, 0.1, "lamp", seg=12).visible_shadow = False
        self.light(x, y, 1.22, 26, "#FFC878", 0.1, "street")

    def person(self, x, y, m=None):
        m = m or self.r.choice(["coral", "blue", "mustard", "teal", "white", "purple", "ink"])
        self.cyl(x, y, 0, 0.1, 0.3, m, r2=0.06, seg=12)
        self.sph(x, y, 0.38, 0.085, self.r.choice(["terra", "sand", "woodd"]), seg=12)

    def car(self, x, y, m, rz=0, z=0):
        c = self.sub(x, y, z, rz)
        o = [c.box(0, 0, 0.09, 1.0, 0.5, 0.2, m, bev=0.05), c.box(-0.05, 0, 0.28, 0.55, 0.44, 0.17, "ink", bev=0.05),
             c.box(-0.05, 0, 0.44, 0.5, 0.42, 0.03, m, bev=0)]
        o += [c.cyl(dx, dy + 0.03, 0.1, 0.1, 0.06, "black", rot=(math.pi / 2, 0, 0), seg=12) for dx in (-0.3, 0.3) for dy in (-0.25, 0.25)]
        o += [c.box(0.5, dy, 0.17, 0.03, 0.1, 0.07, "lamp", bev=0) for dy in (-0.15, 0.15)]
        return o

    def flag(self, x, y):
        self.cyl(x, y, 0, 0.035, 2.3, "white", seg=8)
        self.sph(x, y, 2.33, 0.07, "gold", seg=10)
        n = 10
        o = self.put(_mesh([(k / n, 0, j) for k in range(n + 1) for j in (-1, 1)],
                           [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n)], 60), "flag", (x, y, 0), (0, 0, math.radians(45)), kind="flag")
        o.modifiers.new("s", "SOLIDIFY").thickness = 0.03
        B.flags.append(o)
        wave(o, 0)


def wave(o, t):
    for k in range(len(o.data.vertices) // 2):
        u = k / (len(o.data.vertices) // 2 - 1)
        d = 0.12 * u * math.sin(6.5 * u - 2 * math.pi * t)
        for j in (0, 1):
            o.data.vertices[2 * k + j].co = (0.04 + 0.98 * u, d, 1.97 + (0.28 if j else -0.28) - 0.05 * u + 0.3 * d)
    o.data.update()


def _ico(r, rnd):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    for v in bm.verts:
        v.co *= 1 + rnd.uniform(-0.07, 0.07)
    me = bpy.data.meshes.new("i")
    bm.to_mesh(me)
    bm.free()
    return me


# -- ground ------------------------------------------------------------------------
GROUND_Z = 0.14


def tile(i, j, ground, others, deep=0.0, seed=0):
    """One plot: road, kerb and ground on a cut block of earth. `others` holds all plots, to know where roads meet."""
    b = B(i * S, j * S, seed=seed)
    b.box(0, 0, -0.45, S, S, 0.45, "road", bev=0)
    z = -0.45
    for m, h in (("dirt", 0.42), ("clay", 0.5), ("rock", 0.55 + deep)):
        b.box(0, 0, z - h, S, S, h, m, bev=0)
        z -= h
    if ground == "bare":
        return
    if ground in ("water", "deep"):
        b.box(0, 0, 0, S - 1.25, S - 1.25, 0.09, "curb", bev=0.03)
        b.box(0, 0, 0.02, S - 1.7, S - 1.7, 0.08, ground, bev=0)
    else:
        b.box(0, 0, 0, S - 1.25, S - 1.25, 0.1, "curb", bev=0.03)
        b.box(0, 0, 0.02, S - 1.75, S - 1.75, GROUND_Z - 0.02, ground, bev=0.02)
    for di, dj in ((1, 0), (0, 1)):
        if (i + di, j + dj) in others:
            for k in range(-3, 4):
                if di:
                    b.box(S / 2, k * 1.0, 0.0, 0.07, 0.42, 0.012, "white", bev=0)
                else:
                    b.box(k * 1.0, S / 2, 0.0, 0.42, 0.07, 0.012, "white", bev=0)


# -- scene ---------------------------------------------------------------------------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    B.anims.clear()
    B.flags.clear()
    sc = bpy.context.scene
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    if "Background" not in sc.world.node_tree.nodes:
        bg = sc.world.node_tree.nodes.new("ShaderNodeBackground")
        out = sc.world.node_tree.nodes.new("ShaderNodeOutputWorld")
        sc.world.node_tree.links.new(bg.outputs[0], out.inputs[0])
    for kind, energy, col, rot, ang in (("sun", 3.3, "#FFF0D6", (48, 0, 18), 2.5), ("moon", 0.95, "#9DB9FF", (50, 0, -30), 4)):
        l = bpy.data.lights.new(kind, "SUN")
        l.energy, l.color, l.angle = energy, lin(col)[:3], math.radians(ang)
        o = _obj(kind, l, kind=kind)
        o.rotation_euler = [math.radians(a) for a in rot]
    sc.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "METAL"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "METAL"
    c = sc.cycles
    c.device, c.use_denoising, c.denoiser = "GPU", True, "OPENIMAGEDENOISE"
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 6, 3, 3
    c.denoising_use_gpu = True
    c.sample_clamp_indirect, c.use_animated_seed = 4, False
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Khronos PBR Neutral"
    sc.render.use_persistent_data = True
    return sc


R = Vector((1, 1, 0)) / math.sqrt(2)                       # screen right
F = Vector((-1, 1, 0)) / math.sqrt(2)                      # up the screen, along the ground
UP = F * math.sin(ELEV) + Vector((0, 0, math.cos(ELEV)))   # screen up


def camera(u0, u1, v0, v1, px):
    """Look at a rectangle of the screen, given in units along R and UP measured from the world's origin."""
    sc = bpy.context.scene
    back = R.cross(UP)
    cam = bpy.data.cameras.new("c")
    cam.type, cam.clip_end = "ORTHO", 500
    w, h = u1 - u0, v1 - v0
    cam.ortho_scale = max(w, h)
    o = _obj("cam", cam)
    m = Matrix((R, UP, back)).transposed().to_4x4()
    m.translation = R * (u0 + u1) / 2 + UP * (v0 + v1) / 2 + back * 150
    o.matrix_world = m
    sc.camera = o
    sc.render.resolution_x, sc.render.resolution_y = px, round(px * h / w)
    sc.render.resolution_percentage = 100


def pose(t):
    for o in B.flags:
        wave(o, t)
    for o, base, local, fn in B.anims:
        r = fn(t)
        if isinstance(r, tuple):
            o.hide_render = r[1] <= 0.001
            r = r[0]
        o.matrix_world = base @ r @ local


def shoot(path, samples):
    sc = bpy.context.scene
    sc.cycles.samples = samples
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
