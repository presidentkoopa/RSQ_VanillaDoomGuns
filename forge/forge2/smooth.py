"""Forge 2's smooth half: hard-surface guns. Real rounded parts instead of cubes, made in Blender's Python, light enough to hold.

    s = Shop()
    s.plate('body', 'olive', [(x, z), ...], half=2.2, soft=.5)      an outline cut from a slab, its long edges rounded over
    s.lathe('body', 'steel', [(x, r), ...], y, z)                   turned on a lathe along the barrel
    s.box(...)  s.rod(...)  s.ring(...)  s.text(...)
    s.cut(solid, tool)                                              a hole
    surfaces, picture = s.finish(size=2048)

Every edge gets a small real bevel, so light catches it. All parts share one picture. It is painted in four passes, all of them
quick: what each thing is made of and where it has worn bright (edges) or gathered dirt (corners); the light of a soft sky with
the whole gun there to shade itself; the way each point faces; then steel gets the reflection a flat-lit game cannot give it.

Axes as everywhere: cm, x to the muzzle, y left, z up. A PART is a surface that moves by itself, a MATERIAL is one of MATS.
"""
import math
import os

import numpy as np

# albedo (linear), how much it reflects, how sharp (0 dull .. 1 mirror), what shows where it is worn, how easily it wears, mottle
MATS = {
    'olive':   ((.070, .069, .038), .32, .45, (.34, .34, .30), .60, .20),
    'polymer': ((.018, .019, .021), .30, .42, (.085, .088, .094), .50, .14),
    'rubber':  ((.014, .014, .015), .05, .05, (.03, .03, .03), .2, .10),
    'steel':   ((.10, .105, .115), .75, .62, (.42, .43, .45), .7, .18),
    'dark':    ((.022, .024, .028), .55, .55, (.27, .28, .30), .85, .14),
    'black':   ((.0075, .008, .010), .50, .62, (.24, .25, .27), .80, .16),
    'bright':  ((.36, .37, .39), .85, .80, (.60, .61, .63), .3, .10),
    'pale':    ((.30, .31, .32), .50, .55, (.11, .11, .12), .62, .14),         # white paint: what shows through it is darker
    'brass':   ((.42, .27, .085), .8, .75, (.6, .42, .16), .3, .10),
    'ink':     ((.008, .008, .009), .05, .1, (.02, .02, .02), .0, .0),
    'white':   ((.55, .55, .52), .1, .2, (.6, .6, .6), .2, .1),
    'glow':    ((.10, .85, .12), .0, .0, (.10, .85, .12), .0, .0),
    'wood':    ((.165, .068, .024), .22, .45, (.30, .15, .065), .45, .34),
    'tan':     ((.330, .235, .150), .25, .40, (.56, .44, .32), .55, .16),
    'moss':    ((.105, .115, .060), .25, .40, (.34, .34, .24), .50, .20),
    'silver':  ((.50, .51, .53), .60, .70, (.75, .76, .78), .08, .06),
    'orange':  ((.46, .125, .012), .32, .52, (.12, .11, .10), .62, .14),
    'yellow':  ((.52, .32, .035), .32, .52, (.13, .12, .10), .55, .12),
    'amber':   ((.42, .15, .02), .3, .5, (.5, .3, .1), .1, .06),
    'blue':    ((.05, .10, .55), .3, .6, (.2, .3, .8), .1, .0),
    'lamp':    ((.95, .03, .02), .0, .0, (.95, .03, .02), .0, .0),
    'red':     ((.60, .02, .02), .1, .2, (.6, .1, .1), .1, .0),
    'leather': ((.150, .060, .028), .10, .25, (.26, .13, .07), .40, .16),
    'paper':   ((.560, .540, .470), .02, .05, (.60, .58, .52), .10, .06),
    'cloth':   ((.110, .120, .095), .03, .05, (.19, .20, .17), .30, .10),
}
# What a material is, for the maps of forge2/materials.py. A material missing from these is not metal and has no grain.
METAL = {'steel', 'dark', 'bright', 'brass'}        # bare metal
ON_METAL = {'olive'}                                # a coat over metal: the metal shows where it is worn through
# the surface's own relief: its kind (materials.GRAINS), how big one grain is in cm, how deep in cm. Brushed and wood run along x.
GRAIN = {
    'steel': ('brushed', .03, .0006), 'dark': ('brushed', .03, .0006), 'bright': ('brushed', .02, .0003), 'brass': ('brushed', .03, .0005),
    'wood': ('wood', .12, .005), 'polymer': ('pebble', .05, .003), 'rubber': ('pebble', .08, .006), 'olive': ('pebble', .04, .0012),
    'leather': ('pebble', .09, .009), 'cloth': ('weave', .10, .010),
}
LAST = {}                                           # what the last paint with maps knew of each texel: tests read it

LOOSE = ('mag', 'shell', 'stand')             # parts that leave the gun
TURNS = ('spin',)                    # parts that turn all the way round: no side of them is the top


def fillet(pts, r, n=None):
    """Round a polygon's corners: r is one radius or one for each corner (0: leave it sharp)."""
    pts = [np.array(p, float) for p in pts]
    rs = [r] * len(pts) if np.isscalar(r) else list(r)
    out = []
    for i, p in enumerate(pts):
        a, b = pts[i - 1] - p, pts[(i + 1) % len(pts)] - p
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        a, b = a / la, b / lb
        half = math.acos(np.clip(a @ b, -1, 1)) / 2
        if rs[i] <= 0 or half > math.radians(88) or half < math.radians(3):
            out.append(p)
            continue
        d = min(rs[i] / math.tan(half), la * .48, lb * .48)
        p0, p1 = p + a * d, p + b * d
        for t in np.linspace(0, 1, (n or (2 if rs[i] < .36 else 4 if rs[i] < 1 else 7)) + 1):
            out.append((1 - t) ** 2 * p0 + 2 * t * (1 - t) * p + t * t * p1)
    return [tuple(q) for q in out]


def like(picture, art, mask=None, strength=1.0):
    """Give a finished picture the darks and lights of the drawing it came from: its brightness is bent so the same share of it is
    dark, middling and light as in the drawing. The game draws a held model at full light, so the drawing's own values are right."""
    from PIL import Image
    im = np.asarray(Image.open(picture).convert('RGB')).astype(np.float32)
    ref = np.asarray(Image.open(art).convert('RGBA')).astype(np.float32)
    lum = lambda a: a @ np.array([.30, .59, .11], np.float32)
    m = lum(im) > 1 if mask is None else mask
    r = lum(ref[ref[..., 3] > 128][:, :3])
    r = r[r > 2]
    q = np.array([2, 10, 25, 50, 75, 90, 98])
    a, b = np.percentile(lum(im)[m], q), np.percentile(r, q)
    b = np.maximum.accumulate(b)
    a = np.maximum.accumulate(a + np.arange(len(q)) * 1e-3)
    l = lum(im)
    want = np.interp(l, np.r_[0, a, 255], np.r_[0, b, max(b[-1] * 1.25, 235)])
    k = (np.maximum(want, 1) / np.maximum(l, 1)) ** strength
    k[(im.max(-1) - im.min(-1)) > 150] = 1                       # a lamp stays lit
    Image.fromarray(np.clip(im * k[..., None], 0, 255).astype(np.uint8)).save(picture)
    return dict(zip(q.tolist(), zip(a.round().tolist(), b.round().tolist())))


def pillow(pts, right, left, y, soft, oval, seg, ends=(), grid=0):
    """A slab whose faces fall away toward the outline along a quarter of an ellipse: `soft` deep, reaching `oval` in. The rounding is
    measured from the outline itself, so a tight corner somewhere does not make it smaller everywhere."""
    import shapely
    from mathutils.geometry import delaunay_2d_cdt
    poly = shapely.Polygon(pts).buffer(0)
    if poly.geom_type != 'Polygon':
        poly = max(poly.geoms, key=lambda g: g.area)
    line = poly.exterior
    for e in ends:                                              # where it runs into something else its face stays up
        line = line.difference(shapely.Polygon(e))
    inset = (lambda d: poly.buffer(-d, join_style='round', quad_segs=3)) if not len(ends) else (lambda d: poly.difference(line.buffer(d, cap_style='round', quad_segs=5)))
    lo, hi = 0.0, oval
    if inset(oval).is_empty:                             # narrower than that: as far in as there is
        for _ in range(12):
            m = (lo + hi) / 2
            lo, hi = (lo, m) if inset(m).is_empty else (m, hi)
        oval = lo * .999
    soft = min(soft, right, left)
    P, E = [], []

    def loop(g, first=False):
        for q in ([g] if g.geom_type == 'Polygon' else list(getattr(g, 'geoms', []))):
            c = np.array(q.exterior.coords)[:-1]
            keep = np.linalg.norm(c - np.roll(c, 1, 0), axis=1) > 2e-3
            c = c[keep]
            if len(c) < 3:
                continue
            k, own = len(P), np.zeros(len(c), bool)
            if not first:                                       # where a ring runs along the outline (at an end) it is the outline
                s = shapely.points(c)
                own = shapely.distance(poly.exterior, s) < .02
                c[own] = shapely.get_coordinates(shapely.line_interpolate_point(poly.exterior, shapely.line_locate_point(poly.exterior, s[own])))
                near = np.linalg.norm(c[:, None] - np.array(P[:n0])[None], axis=2)
                for i in np.flatnonzero(own & (near.min(1) < .03)):         # and at its corners it is that corner
                    c[i] = P[near[i].argmin()]
            P.extend(c.tolist())
            E.extend((k + i, k + (i + 1) % len(c)) for i in range(len(c)) if not (own[i] and own[(i + 1) % len(c)]))
    loop(poly, True)
    n0 = len(P)
    for i in range(1, seg + 1):
        loop(inset(oval * (1 - math.cos(math.radians(90 * i / seg)))).simplify(.008))
    if grid:                                                    # it will lie on something curved: corners all over it
        x0, z0, x1, z1 = poly.bounds
        q = np.array([(x, z) for x in np.arange(x0, x1, grid) + grid / 2 for z in np.arange(z0, z1, grid) + grid / 2])
        P += q[shapely.contains_xy(poly.buffer(-grid * .3), *q.T)].tolist() if len(q) else []
    v, _, f, *_ = delaunay_2d_cdt([tuple(p) for p in P], E, [], 0, 5e-4)
    v = np.array([tuple(p) for p in v])
    f = np.array([tuple(t) for t in f])
    f = f[shapely.contains_xy(poly.buffer(2e-3), *v[f].mean(1).T)]
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    f = np.where((area > 0)[:, None], f, f[:, ::-1])
    used, inv = np.unique(f, return_inverse=True)
    v, f = v[used], inv.reshape(-1, 3)

    def drop(p):
        p = np.atleast_2d(p)
        d = np.where(shapely.contains_xy(poly.buffer(1e-4), *p.T), shapely.distance(line, shapely.points(p)), 0)
        d = np.minimum(d, oval) / oval
        return soft * (1 - np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)))
    s, n = drop(v), len(v)
    V = [(p[0], y - right + q, p[1]) for p, q in zip(v, s)] + [(p[0], y + left - q, p[1]) for p, q in zip(v, s)]
    F = [tuple(t) for t in f] + [tuple(t[::-1] + n) for t in f]
    sides = set((t[i], t[(i + 1) % 3]) for t in f.tolist() for i in range(3))
    if min(right, left) - soft > 1e-4:
        F += [(b, a, a + n, b + n) for a, b in sides if (b, a) not in sides]
    else:                                                       # no flat side at all: the two faces meet
        rim = {a: a for e in sides if (e[1], e[0]) not in sides for a in e}
        F = F[:len(f)] + [tuple((i - n) if (i - n) in rim else i for i in t) for t in F[len(f):]]
    return V, F, lambda x, z: left - drop(np.stack(np.broadcast_arrays(np.asarray(x, float), z), -1))


class Shop:
    def __init__(self):
        import bpy
        self.bpy = bpy
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.sc = bpy.context.scene
        self.items = []                     # (part, material, object)
        self.stains = []
        self.screws = []

    def stain(self, colour, at, size, much=1.0, ragged=1.0):
        """Rust, grime or old paint soaked into whatever lies within `size` (cm each way) of `at`. colour: linear. ragged: how torn its edge is."""
        self.stains.append((np.array(colour, float), np.array(at, float), np.array(size, float), much, ragged))

    # ---- making solids
    def _mesh(self, vs, fs):
        me = self.bpy.data.meshes.new('m')
        me.from_pydata([tuple(map(float, v)) for v in vs], [], [tuple(f) for f in fs])
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        ob = self.bpy.data.objects.new('o', me)
        self.sc.collection.objects.link(ob)
        return ob

    def _apply(self, ob):
        dg = self.bpy.context.evaluated_depsgraph_get()
        me = self.bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        ob.modifiers.clear()
        ob.data = me
        return ob

    def _bevel(self, ob, w, seg=2, angle=32):
        if w <= 0:
            return ob
        m = ob.modifiers.new('b', 'BEVEL')
        m.width, m.segments, m.limit_method, m.angle_limit = w, seg, 'ANGLE', math.radians(angle)
        m.use_clamp_overlap = True
        m.miter_outer = 'MITER_ARC'
        return self._apply(ob)

    def add(self, part, mat, ob, edge=.06, seg=None):
        seg = seg or (2 if edge >= .08 else 1)          # small edges are one flat chamfer: the smoothed light does the rest
        self.items.append([part, mat, ob, edge, seg])
        return ob

    def plate(self, part, mat, pts, half, soft=0.0, seg=3, y=0.0, edge=.06, corner=0.0, taper=1.0, oval=0.0, ends=(), on=None):
        """The outline pts (x, z) cut from a slab from y - half to y + half. half: a number or (right, left). soft: how far its two
        faces are rounded over. oval: how far in from the outline that rounding reaches (none: as far as it drops): a stock or a
        grip is an egg in section, not a plank with sanded edges. ends: outlines inside which its edge is
        not rounded, because it runs into something there. Afterwards self.over(x, z) is how far out its face is. on: such an `over`, to lie
        on; y is then the side, 1 or -1."""
        pts = fillet(pts, corner) if (np.any(corner)) else pts
        r, l = (half, half) if np.isscalar(half) else half
        n = len(pts)
        c = np.mean(pts, 0)
        k = lambda p, t: (c[0] + (p[0] - c[0]) * t, c[1] + (p[1] - c[1]) * t)
        if on and not soft:
            soft = min(r, l) * .5
        if soft:
            seg = min(seg, 2) if soft < .15 else seg
            vs, fs, over = pillow([k(p, taper) for p in pts], r, l, 0 if on else y, soft, oval or soft, seg, ends, .55 if on and max(np.ptp(np.array(pts), 0)) > 1.6 else 0)
            if on:
                v = np.array(vs)
                v[:, 1] += y * on(v[:, 0], v[:, 2])
                vs = v.tolist()
            else:
                self.over = over
            return self.add(part, mat, self._mesh(vs, fs), edge)
        vs = [(k(p, taper)[0], y - r, k(p, taper)[1]) for p in pts] + [(k(p, taper)[0], y + l, k(p, taper)[1]) for p in pts]
        fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        ob = self._mesh(vs, fs)
        return self.add(part, mat, ob, edge)

    def box(self, part, mat, x0, x1, y0, y1, z0, z1, edge=.06, turn=None):
        v = np.array([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
        if turn is not None:                # (axis, degrees)
            from .contract import turn as T
            c = v.mean(0)
            v = (v - c) @ T(*turn).T + c
        fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        return self.add(part, mat, self._mesh(v, fs), edge)

    def lathe(self, part, mat, prof, at=(0, 0, 0), axis=(1, 0, 0), n=24, edge=.05, flat=None):
        """prof [(along, radius)] turned about `axis` through `at`. A radius of 0 at either end closes it. flat: squash across."""
        a = np.array(axis, float)
        a /= np.linalg.norm(a)
        u = np.cross(a, (0, 0, 1) if abs(a[2]) < .9 else (0, 1, 0))
        u /= np.linalg.norm(u)
        w = np.cross(a, u)
        vs, rows = [], []
        for s, r in prof:
            if r <= 1e-6:
                rows.append([len(vs)])
                vs.append(np.array(at) + a * s)
            else:
                rows.append(list(range(len(vs), len(vs) + n)))
                vs += [np.array(at) + a * s + r * (u * math.cos(2 * math.pi * k / n) + w * (flat or 1) * math.sin(2 * math.pi * k / n)) for k in range(n)]
        fs = []
        for p, q in zip(rows, rows[1:]):
            for k in range(n):
                if len(p) == 1:
                    fs.append((p[0], q[k], q[(k + 1) % n]))
                elif len(q) == 1:
                    fs.append((p[k], p[(k + 1) % n], q[0]))
                else:
                    fs.append((p[k], p[(k + 1) % n], q[(k + 1) % n], q[k]))
        for r, rev in ((rows[0], False), (rows[-1], True)):
            if len(r) > 1:
                fs.append(tuple(r[::-1] if rev else r))
        return self.add(part, mat, self._mesh(vs, fs), edge)

    def rod(self, part, mat, a, b, r, n=16, edge=.05):
        a, b = np.array(a, float), np.array(b, float)
        l = np.linalg.norm(b - a)
        return self.lathe(part, mat, [(0, r), (l, r)], a, b - a, n, edge)

    def ring(self, part, mat, c, normal, R, r, n=20, m=8, arc=(0, 360)):
        a = np.array(normal, float) / np.linalg.norm(normal)
        u = np.cross(a, (0, 0, 1) if abs(a[2]) < .9 else (0, 1, 0))
        u /= np.linalg.norm(u)
        w = np.cross(a, u)
        full = arc[1] - arc[0] >= 360
        th = np.radians(np.linspace(arc[0], arc[1], n + (0 if full else 1), endpoint=not full))
        vs = [np.array(c) + (R + r * math.cos(p)) * (u * math.cos(t) + w * math.sin(t)) + a * r * math.sin(p) for t in th for p in np.linspace(0, 2 * math.pi, m, endpoint=False)]
        k = len(th)
        fs = [(i * m + j, i * m + (j + 1) % m, ((i + 1) % k) * m + (j + 1) % m, ((i + 1) % k) * m + j) for i in range(k if full else k - 1) for j in range(m)]
        if not full:
            fs += [tuple(range(m)), tuple(range((k - 1) * m, k * m))[::-1]]
        return self.add(part, mat, self._mesh(vs, fs), 0)

    def pipe(self, part, mat, path, half_y, thick, edge=.06):
        """A flat strap bent along path (x, z): a trigger guard, a sling loop."""
        p = np.array(path, float)
        t = np.gradient(p, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        nrm = np.c_[-t[:, 1], t[:, 0]] * thick / 2
        a, b = p + nrm, p - nrm
        return self.plate(part, mat, [*map(tuple, a), *map(tuple, b[::-1])], half_y, edge=edge)

    def text(self, part, mat, s, at, right, up, size, deep=.04):
        """Letters standing on a face: at the middle, reading along `right`."""
        cu = self.bpy.data.curves.new('t', 'FONT')
        cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y, cu.resolution_u = s, 1.0, .5, 'CENTER', 'CENTER', 2
        ob = self.bpy.data.objects.new('t', cu)
        self.sc.collection.objects.link(ob)
        dg = self.bpy.context.evaluated_depsgraph_get()
        me = self.bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        self.bpy.data.objects.remove(ob)
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', v)
        v = v.reshape(-1, 3)
        R, U = np.array(right, float), np.array(up, float)
        R, U = R / np.linalg.norm(R), U / np.linalg.norm(U)
        w = np.array(at, float) + v[:, :1] * size * R + v[:, 1:2] * size * U + v[:, 2:] * 2 * deep * np.cross(R, U)
        return self.add(part, mat, self._mesh(w, [list(p.vertices) for p in me.polygons]), 0)

    def screw(self, part, mat, at, normal, r, deep=.10, slot=True):
        """A cap screw with a hexagonal socket."""
        a = np.array(normal, float) / np.linalg.norm(normal)
        at = np.array(at, float)
        self.screws.append((part, at, a))
        self.lathe(part, mat, [(-.05, r), (deep, r), (deep, r * .55), (deep - .07, r * .5), (deep - .07, 0)] if slot else [(-.05, r), (deep, r), (deep * 1.35, r * .55), (deep * 1.4, 0)], at, a, 12, .02)

    def cut(self, ob, tool):
        """Take `tool` (made with any of the above) out of a solid."""
        m = ob.modifiers.new('c', 'BOOLEAN')
        m.operation, m.object, m.solver = 'DIFFERENCE', tool, 'EXACT'
        self._apply(ob)
        self.items = [i for i in self.items if i[2] is not tool]
        self.bpy.data.objects.remove(tool)
        return ob

    def tool(self, make, *a, **k):
        return make('_', 'ink', *a, **dict(dict(edge=0), **k))

    # ---- the solid itself, for the hand solver
    def solids(self):
        """[(part, verts, triangles)], one for each closed solid."""
        out = []
        for part, _, ob, *_ in self.items:
            ob.data.calc_loop_triangles()
            v = np.empty(len(ob.data.vertices) * 3, np.float32)
            ob.data.vertices.foreach_get('co', v)
            t = np.empty(len(ob.data.loop_triangles) * 3, np.int32)
            ob.data.loop_triangles.foreach_get('vertices', t)
            out.append((part, v.reshape(-1, 3).astype(float), t.reshape(-1, 3)))
        return out

    # ---- the finished thing
    def finish(self, picture, size=2048, samples=40, wear=1.0, maps=False, keep=None):
        """Bevel, join, unwrap, paint. Returns {part: (verts, normals, uv, triangles)} and saves the picture.
        maps  False   the picture alone, with its light painted in, as always
              True    the picture is the base colour alone, and forge2/materials.py writes the maps beside it
              'keep'  the picture as always, and the maps beside it
              'worn'  no picture yet: the surface is measured into the file `keep`, for patina.paint to give it a life (forge2/patina.py)"""
        bpy = self.bpy
        import bmesh
        keys = list(MATS)
        parts = list(dict.fromkeys(i[0] for i in self.items))
        for it in self.items:
            it[2] = self._bevel(it[2], it[3], it[4])
        me = bpy.data.meshes.new('all')
        bm = bmesh.new()
        lp, lm = bm.faces.layers.int.new('part'), bm.faces.layers.int.new('mat')
        for part, mat, ob, *_ in self.items:
            n = len(bm.faces)
            bm.from_mesh(ob.data)
            bm.faces.ensure_lookup_table()
            for f in bm.faces[n:]:
                f[lp], f[lm] = parts.index(part), keys.index(mat)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
        bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            e.smooth = not (len(e.link_faces) != 2 or e.calc_face_angle(0) > math.radians(48))
        bm.to_mesh(me)
        bm.free()
        for _, _, ob, *_ in self.items:
            bpy.data.objects.remove(ob)
        ob = bpy.data.objects.new('gun', me)
        self.sc.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        w = ob.modifiers.new('n', 'WEIGHTED_NORMAL')
        w.keep_sharp, w.weight = True, 60
        self._apply(ob)
        me = ob.data
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=2.2 / size, area_weight=.3, correct_aspect=False, scale_to_bounds=False)
        bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(margin=2.2 / size, rotate=True)
        bpy.ops.object.mode_set(mode='OBJECT')
        if maps == 'worn':
            from . import patina
            R = patina.raw(self, ob, size, samples, [i for i, p in enumerate(parts) if p in LOOSE], [i for i, p in enumerate(parts) if p in TURNS])
            R['keys'] = np.array(keys)
            np.savez(keep, **R)
        else:
            self._paint(ob, picture, size, samples, keys, wear, maps, [i for i, p in enumerate(parts) if p in LOOSE])
        # back out, one surface a part, corners shared where they can be
        nt = len(me.polygons)
        g = lambda c, a, n, t=np.float32: (lambda x: (c.foreach_get(a, x), x.reshape(-1, n) if n > 1 else x)[1])(np.empty(len(c) * n, t))
        co, lv = g(me.vertices, 'co', 3), g(me.loops, 'vertex_index', 1, np.int32)
        nr = g(me.corner_normals, 'vector', 3)
        uv = g(me.uv_layers[0].data, 'uv', 2)
        pid = g(me.attributes['part'].data, 'value', 1, np.int32)
        tri = np.arange(nt * 3).reshape(-1, 3)
        out = {}
        for i, p in enumerate(parts):
            l = tri[pid == i].ravel()
            row = np.c_[np.round(co[lv[l]] * 64), np.round(nr[l] * 40), np.round(uv[l] * size * 4)].astype(np.int64)
            _, first, inv = np.unique(row, axis=0, return_index=True, return_inverse=True)
            s = l[first]
            u = uv[s].copy()
            u[:, 1] = 1 - u[:, 1]
            out[p] = (co[lv[s]].astype(float), nr[s].astype(float), u, inv.ravel().reshape(-1, 3))
        return out

    def _paint(self, ob, picture, size, samples, keys, wear, maps=False, loose=()):
        bpy, sc = self.bpy, self.sc
        from PIL import Image
        from scipy import ndimage as nd
        from .bake import srgb
        me = ob.data
        sc.render.engine = 'CYCLES'
        sc.cycles.use_denoising = False
        w = bpy.data.worlds.new('w')
        sc.world = w
        w.use_nodes = True
        nt = w.node_tree
        g, sp, mr = (nt.nodes.new(t) for t in ('ShaderNodeTexCoord', 'ShaderNodeSeparateXYZ', 'ShaderNodeMapRange'))
        nt.links.new(g.outputs['Generated'], sp.inputs[0])
        nt.links.new(sp.outputs[2], mr.inputs[0])
        for i, v in enumerate((-1, 1, .34, 1.66)):
            mr.inputs[i + 1].default_value = v
        nt.links.new(mr.outputs[0], nt.nodes['Background'].inputs[1])
        nt.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)

        m = bpy.data.materials.new('m')
        m.use_nodes = True
        me.materials.clear()
        me.materials.append(m)
        nt = m.node_tree
        L = nt.links.new
        bs, out = nt.nodes['Principled BSDF'], nt.nodes['Material Output']
        bs.inputs['Base Color'].default_value = (.5, .5, .5, 1)
        bs.inputs['Roughness'].default_value = 1
        bs.inputs['Specular IOR Level'].default_value = 0
        em = nt.nodes.new('ShaderNodeEmission')
        pic = nt.nodes.new('ShaderNodeTexImage')

        def bake(kind, k, spp, **kw):
            im = bpy.data.images.new('b', k, k, float_buffer=True)
            im.colorspace_settings.name = 'Non-Color'
            pic.image = im
            nt.nodes.active = pic
            sc.cycles.samples = spp
            bpy.ops.object.bake(type=kind, margin=6, **kw)
            a = np.empty(k * k * 4, np.float32)
            im.pixels.foreach_get(a)
            bpy.data.images.remove(im)
            return a.reshape(k, k, 4)[::-1, :, :3]

        # what leaves the gun is shaded by itself, away from it: a magazine baked in its well came out of it black half way down (2026-12-22)
        home, away = np.empty(len(me.vertices) * 3, np.float32), np.zeros(len(me.vertices), bool)
        me.vertices.foreach_get('co', home)
        pid, lv = np.empty(len(me.polygons), np.int32), np.empty(len(me.loops), np.int32)
        me.attributes['part'].data.foreach_get('value', pid)
        me.loops.foreach_get('vertex_index', lv)
        away[lv.reshape(-1, 3)[np.isin(pid, list(loose))].ravel()] = True

        def stand(apart):
            c = home.reshape(-1, 3).copy()
            c[away, 1] += 400 * apart
            me.vertices.foreach_set('co', c.ravel())
            me.update()

        # which material, and where the edges are: an edge is where a wide rounded normal leaves the true one
        L(em.outputs[0], out.inputs[0])
        at = nt.nodes.new('ShaderNodeAttribute')
        at.attribute_name = 'mat'
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        bv = nt.nodes.new('ShaderNodeBevel')
        bv.samples = 6
        bv.inputs[0].default_value = .16
        dot = nt.nodes.new('ShaderNodeVectorMath')
        dot.operation = 'DOT_PRODUCT'
        L(bv.outputs[0], dot.inputs[0])
        L(geo.outputs['True Normal'], dot.inputs[1])
        ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
        ao.samples = 8
        ao.inputs['Distance'].default_value = 1.0
        inside = nt.nodes.new('ShaderNodeCombineXYZ')
        L(at.outputs['Fac'], inside.inputs[0])
        L(dot.outputs['Value'], inside.inputs[1])
        L(ao.outputs['AO'], inside.inputs[2])
        L(inside.outputs[0], em.inputs[0])
        stand(1)
        info = bake('EMIT', size, 10)
        stand(0)
        tc = nt.nodes.new('ShaderNodeTexCoord')
        ns = []
        com = nt.nodes.new('ShaderNodeCombineXYZ')
        for i, (sca, det) in enumerate(((.55, 6), (5.5, 5), (26.0, 2))):
            n = nt.nodes.new('ShaderNodeTexNoise')
            n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = sca, det
            L(tc.outputs['Object'], n.inputs[0])
            L(n.outputs[0], com.inputs[i])
        L(com.outputs[0], em.inputs[0])
        noise = bake('EMIT', size, 1)
        L(bs.outputs[0], out.inputs[0])
        stand(1)
        light = bake('DIFFUSE', size // 2, samples, pass_filter={'DIRECT', 'INDIRECT'})[..., 0]
        stand(0)
        light = np.clip(nd.zoom(nd.gaussian_filter(light, .8), 2, order=1), 0, 1.8)
        nrm = bake('NORMAL', size // 2, 1, normal_space='OBJECT') * 2 - 1
        nrm = np.stack([nd.zoom(nrm[..., i], 2, order=1) for i in range(3)], -1)
        nrm /= np.maximum(np.linalg.norm(nrm, axis=-1, keepdims=True), 1e-6)

        mid = np.clip(np.round(info[..., 0]).astype(int), 0, len(keys) - 1)
        T = [np.array([MATS[k][j] for k in keys], np.float32) for j in range(6)]
        alb, ref, sharp, bare, ease, mott = (t[mid] for t in T)
        big, midn, fine = (noise[..., i] - .5 for i in range(3))
        edge = np.clip((.985 - info[..., 1]) * 9, 0, 1)
        dirt = nd.gaussian_filter(np.clip(1 - info[..., 2], 0, 1), 1.0)
        edge = nd.gaussian_filter(edge, .5)
        # worn edges: brightest where the coarse noise says a hand or a sling has been
        rub = np.clip(edge * (ease * (.75 + 2.6 * big + 1.3 * midn)) * wear, 0, 1)
        rub = nd.gaussian_filter(rub, .6)[..., None]
        c = alb * (1 + mott * (2.4 * big + 1.6 * midn + 1.0 * fine))[..., None]
        c = c * (1 - .72 * dirt[..., None] * np.array([.9, .95, 1.0]))
        c = c * (1 - rub) + bare * rub
        ref = ref + (.65 - ref) * rub[..., 0] * (ref < .65)
        # the studio the steel reflects: sky over a dark horizon, a long soft light on each side of the top
        z, y = nrm[..., 2], nrm[..., 1]
        sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
        soft = 1 - sharp
        env = .05 + .55 * sm(-.15 - soft * .5, .55 + soft * .4, z) + .10 * sm(.2, 1, -z)
        for ly, lz, p in ((.62, .78, .95), (-.62, .78, .95), (.96, .22, .30), (-.96, .22, .30)):
            d = np.clip(y * ly + z * lz, 0, 1)
            env += p * (.35 + sharp) * d ** (4 + 46 * sharp ** 2)
        F = 1.9 * (ref * (.12 + .55 * np.clip(c.mean(-1) * 2.2, 0, 1)))[..., None]
        occ = np.clip(light, 0, 1.2) ** 1.2
        roll = (.50 + .80 * sm(-.75, .95, z))[..., None]             # what faces up is lit, what faces down falls away
        img = c * light[..., None] * np.clip(light, .15, 1.6)[..., None] ** .45 * roll * 2.05 * (1 - .45 * ref[..., None]) + F * env[..., None] * occ[..., None] * (.6 + .4 * c / np.maximum(c.max(-1, keepdims=True), 1e-4)) * (1 + 1.2 * fine[..., None] * (1 - sharp[..., None]))
        g_ = np.isin(mid, [i for i, k in enumerate(keys) if k.startswith('glow')])      # 'glow', and any other light a design adds ('glow_blue')
        img[g_] = alb[g_]
        a = srgb(img)
        if maps is not True:
            Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(picture)
        if not maps:
            return
        # ---- what the surface is, beside what it looks like
        from . import materials
        covered = noise.max(-1) > 0
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers[0].data.foreach_get('uv', uv)
        u = uv.reshape(-1, 3, 2)                                  # every face is a triangle by now
        e1, e2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]
        on_picture = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() / 2
        texel = math.sqrt(sum(f.area for f in me.polygons) / max(on_picture, 1e-9)) / size      # cm of the thing under one texel
        used = {keys[i] for i in np.unique(mid[covered])}
        mp, vor, noi = (nt.nodes.new(t) for t in ('ShaderNodeMapping', 'ShaderNodeTexVoronoi', 'ShaderNodeTexNoise'))
        vor.feature = 'F1'
        vor.inputs['Scale'].default_value = noi.inputs['Scale'].default_value = 1
        L(tc.outputs['Object'], mp.inputs['Vector'])
        L(mp.outputs[0], vor.inputs['Vector'])
        L(mp.outputs[0], noi.inputs['Vector'])
        L(em.outputs[0], out.inputs[0])
        pats = {}
        for kind, grain in sorted({GRAIN[k][:2] for k in used if k in GRAIN and GRAIN[k][0] != 'weave'}):
            if kind in ('pebble', 'hammered'):                    # cells: how far the nearest one's middle is
                mp.inputs['Scale'].default_value = (1 / grain,) * 3
                L(vor.outputs['Distance'], em.inputs[0])
            else:                                                 # streaks along x, a grain wide
                mp.inputs['Scale'].default_value = (1 / (grain * (60 if kind == 'brushed' else 30)), 1 / grain, 1 / grain)
                noi.inputs['Detail'].default_value = 1 if kind == 'brushed' else 3
                L(noi.outputs[0], em.inputs[0])
            pats[(kind, grain)] = bake('EMIT', size, 1)[..., 0]
        got = materials.maps(keys, MATS, METAL, ON_METAL, GRAIN, mid, covered, rub[..., 0], dirt, info[..., 2], pats, texel)
        if maps is True:                                          # the base colour alone: no light, shadow or reflection in it
            c[g_] = alb[g_]
            Image.fromarray((np.clip(srgb(c), 0, 1) * 255 + .5).astype(np.uint8)).save(picture)
        materials.save(picture, got)
        LAST.update(mid=mid, covered=covered, rub=rub[..., 0], texel=texel, keys=keys)
