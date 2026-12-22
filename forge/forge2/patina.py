"""The deep finish: a gun's life, painted in layers that each have their own height and shine.

    raw(shop, ob, size, ...)    everything about the surface that Blender can measure, once: what it is made of, where it is, which way it
                                faces, its edges and hollows, the light it gets
    paint(raw, ...)             steel, the finish on it, wear, dents, scratches, rust, oil, wood, blood: numpy only, about a minute

Three pictures come out: the colour, the finish (red how much it reflects, green how sharply, blue its own light), and the relief (red and
green the slope, blue how much of the shared fine grain in micro.jpg shows). kit/finish.fp puts them together, live.
"""
import math

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree


# ------------------------------------------------------------------------------------------ measured in Blender
def raw(shop, ob, size, samples, loose=(), turns=()):
    bpy, sc, me = shop.bpy, shop.sc, ob.data
    sc.render.engine = 'CYCLES'
    sc.cycles.use_denoising = False
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    g, sp, mr = (nt.nodes.new(t) for t in ('ShaderNodeTexCoord', 'ShaderNodeSeparateXYZ', 'ShaderNodeMapRange'))
    nt.links.new(g.outputs['Generated'], sp.inputs[0])
    nt.links.new(sp.outputs[2], mr.inputs[0])
    for i, v in enumerate((-1, 1, .55, 1.45)):              # the shader lights it as it turns, so what is baked leans up only a little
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
    em, pic, com = (nt.nodes.new(t) for t in ('ShaderNodeEmission', 'ShaderNodeTexImage', 'ShaderNodeCombineXYZ'))
    geo = nt.nodes.new('ShaderNodeNewGeometry')

    def bake(kind, k, spp, **kw):
        im = bpy.data.images.new('b', k, k, float_buffer=True, alpha=True)
        im.generated_color = (0, 0, 0, 0)
        im.colorspace_settings.name = 'Non-Color'
        pic.image = im
        nt.nodes.active = pic
        sc.cycles.samples = spp
        bpy.ops.object.bake(type=kind, margin=8, **kw)
        a = np.empty(k * k * 4, np.float32)
        im.pixels.foreach_get(a)
        bpy.data.images.remove(im)
        return a.reshape(k, k, 4)[::-1]

    n = len(me.vertices)
    home, away = np.empty(n * 3, np.float32), np.zeros(n, bool)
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

    def three(a, b, c, spp):
        for i, s in enumerate((a, b, c)):
            for l in list(com.inputs[i].links):
                nt.links.remove(l)
            L(s, com.inputs[i])
        L(com.outputs[0], em.inputs[0])
        return bake('EMIT', size if spp == 1 else size // 2, spp)

    def attr(name):
        a = nt.nodes.new('ShaderNodeAttribute')
        a.attribute_name = name
        return a.outputs['Fac']

    def rounded(r):
        b, d = nt.nodes.new('ShaderNodeBevel'), nt.nodes.new('ShaderNodeVectorMath')
        b.samples, d.operation = 8, 'DOT_PRODUCT'
        b.inputs[0].default_value = r
        L(b.outputs[0], d.inputs[0])
        L(geo.outputs['True Normal'], d.inputs[1])
        return d.outputs['Value']

    def hollow(r, inside=False):
        a = nt.nodes.new('ShaderNodeAmbientOcclusion')
        a.samples, a.inside = 12, inside
        a.inputs['Distance'].default_value = r
        return a.outputs['AO']
    L(em.outputs[0], out.inputs[0])
    one = three(attr('mat'), attr('part'), attr('mat'), 1)
    R = dict(mat=np.round(one[..., 0]).astype(np.int16), part=np.round(one[..., 1]).astype(np.int16))
    L(geo.outputs['Position'], em.inputs[0])
    R['at'] = bake('EMIT', size, 1)[..., :3]
    R['on'] = np.abs(R['at']).sum(-1) > 1e-6
    stand(1)
    a = three(rounded(.12), rounded(.40), hollow(.35, True), 8)
    R['edge'], R['wide'], R['thin'] = a[..., 0], a[..., 1], a[..., 2]
    a = three(hollow(.5), hollow(3.0), hollow(1.2, True), 8)
    R['nook'], R['deep'], R['slim'] = a[..., 0], a[..., 1], a[..., 2]
    L(bs.outputs[0], out.inputs[0])
    R['light'] = bake('DIFFUSE', size // 2, samples, pass_filter={'DIRECT', 'INDIRECT'})[..., 0]
    stand(0)
    if turns:
        mr.inputs[3].default_value = mr.inputs[4].default_value = 1.0
        R['even'] = bake('DIFFUSE', size // 2, max(16, samples // 2), pass_filter={'DIRECT', 'INDIRECT'})[..., 0]
    R['nrm'] = bake('NORMAL', size // 2, 1, normal_space='OBJECT')[..., :3] * 2 - 1
    R['turns'] = np.array(list(turns), int)
    return {k: v if k == 'at' or v.dtype.kind != 'f' else v.astype(np.float16) for k, v in R.items()}


# ------------------------------------------------------------------------------------------ what a gun has been through
def plan_for(g, shop):
    """A gun's life, read off what it is: hands polish it where they hold it, it is oiled where it slides, black where it burns, and it rusts
    under its screws. The design adds to it, or says otherwise, with life=dict(...): a list there goes on top of the list here ('no_' in
    front of its name: instead of it)."""
    at = lambda q: tuple(float(x) for x in q)
    L = dict(touch=[], oil=[], soot=[], heat=[], rust=[], seeds=[], blood=[])
    for nm, gr in g.grips.items():
        L['touch'].append((at(gr.at), (7, 5, 5) if nm == 'main' else (9, 5, 4), dict(main=1.0, support=.9).get(nm, .45)))
        if getattr(gr, 'trigger', None):
            L['touch'].append((at(gr.trigger), (3, 3, 3), .9))
    if g.knob:
        L['touch'].append((at(g.knob), (4, 4, 4), .6))
    if g.port and g.works != 'break':
        L['oil'].append((at(g.port), (4.5, 2.5, 2.2), .9))
        L['soot'].append((at(g.port), (4, 1.6, 2.6), .45))
    if g.well and g.loading == 'magazine':
        L['oil'].append((at(g.well), (4, 3, 2), .5))
    if g.trigger:
        L['oil'].append((at(g.trigger[0]), (3.5, 2, 1.6), .6))
    if g.flash:
        k = .6 + .4 * g.flash
        L['soot'].append((at(g.muzzle), (6 * k, 3.4 * k, 3.4 * k), .9 if g.flash_kind == 'fire' else .4))
        if g.flash_kind == 'fire' and not g.missile:
            L['heat'].append((at(g.muzzle), (-1, 0, 0), 10.0))
    for col, a, size, much, _ in shop.stains:                    # the rust and the soot the drawing shows
        c = tuple(np.round(col, 3))
        if c[0] > 2 * c[1] > 3 * c[2] and c[0] < .12 and c[1] > .015:
            L['rust'].append((at(a), at(size), .55 * much))
        elif max(c) < .008:
            L['soot'].append((at(a), at(size), .35 * much))
    sides = [q for part, q, n in shop.screws if part in ('body', 'charge') and abs(n[2]) < .5 and abs(n[1]) > .5]
    L['seeds'] = [at(q) for i, q in enumerate(sides) if (i * 7) % 10 < 6][:14]
    mine = dict(getattr(g, 'life', None) or {})
    for k in list(L):
        L[k] = list(mine.pop('no_' + k)) if 'no_' + k in mine else L[k] + list(mine.pop(k, []))
    return {**L, **mine}


# ------------------------------------------------------------------------------------------ the tools of the trade
class Noise:
    """Smooth noise in space: the same place on the gun gets the same value, whichever way its picture is cut up."""
    def __init__(self, P, seed=1):
        self.P, self.r = P.astype(np.float32), np.random.default_rng(seed)
        self.box = self.r.random((48, 48, 48)).astype(np.float32)

    def __call__(self, f, octaves=1, gain=.5, stretch=None, warp=None):
        """0..1, mean .5. f: how many lumps to a centimetre. stretch: lumps to a centimetre each way instead"""
        s = np.array(stretch if stretch is not None else (f, f, f), np.float32)
        out, amp, tot = 0, 1.0, 0
        for o in range(octaves):
            q = self.P * (s * 2 ** o) + self.r.random(3).astype(np.float32) * 48
            if warp is not None:
                q = q + warp
            i = np.floor(q)
            t = q - i
            q = i + t * t * (3 - 2 * t)
            out = out + amp * nd.map_coordinates(self.box, q.T, order=1, mode='grid-wrap')
            tot += amp
            amp *= gain
        return out / tot


sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
mix = lambda a, b, k: a * (1 - k) + b * k


def ramp(t, stops):
    """Colours along 0..1."""
    x = [s[0] for s in stops]
    return np.stack([np.interp(t, x, [s[1][i] for s in stops]) for i in range(3)], -1).astype(np.float32)


class Life:
    """One gun's surface while it is being painted: lists over the pixels that are really on it."""
    def __init__(self, R, seed=7, size=None):
        size = size or R['at'].shape[0]
        k = R['at'].shape[0] // size
        full = lambda a: a[::k, ::k] if a.shape[0] != size else a
        def soft(a):
            f = size / a.shape[0]
            return a if f == 1 else nd.zoom(a, (f, f) + (1,) * (a.ndim - 2), order=1) if f > 1 else a[::int(1 / f), ::int(1 / f)]
        self.size, self.on, self.rng = size, full(R['on']), np.random.default_rng(seed)
        on = self.on
        self.P = full(R['at'])[on].astype(np.float32)
        self.mat, self.part = full(R['mat'])[on], full(R['part'])[on]
        self.keys = [str(q) for q in R['keys']]
        g = lambda n: soft(R[n].astype(np.float32))[on]
        self.edge, self.wide, self.thin, self.nook, self.deep, self.slim = (np.clip(g(n), 0, 1) for n in ('edge', 'wide', 'thin', 'nook', 'deep', 'slim'))
        self.light = np.clip(g('light'), 0, 1.6)
        self.N = g('nrm')
        self.N /= np.maximum(np.linalg.norm(self.N, axis=1, keepdims=True), 1e-6)
        self.goes = np.isin(self.part, R['turns'])
        if self.goes.any():
            self.light = np.where(self.goes, np.clip(g('even'), 0, 1.6), self.light)
        self.n = Noise(self.P, seed)
        d = np.linalg.norm(np.diff(full(R['at']), axis=1), axis=-1)
        self.px = float(np.median(d[on[:, 1:] & on[:, :-1]]))       # centimetres a pixel
        self.ridge = np.clip((.985 - self.edge) * 7, 0, 1) * sm(.55, .85, self.nook)       # an edge that sticks out
        self.crease = np.clip(1 - self.nook, 0, 1)
        m = len(self.P)
        self.c, self.ref, self.glo, self.h, self.mic, self.lit = (np.zeros((m, 3), np.float32), *(np.zeros(m, np.float32) for _ in range(5)))
        self.wet = np.zeros(m, np.float32)

    def of(self, *names):
        return np.isin(self.mat, [self.keys.index(n) for n in names if n in self.keys])

    def lay(self, k, c=None, ref=None, glo=None, h=0.0, mic=None):
        """A layer over what is there, k thick (0..1): colour, reflection, sharpness, height added, how much fine grain shows."""
        k = np.asarray(k, np.float32)
        if c is not None:
            self.c = mix(self.c, np.asarray(c, np.float32), k[:, None])
        for a, v in (('ref', ref), ('glo', glo), ('mic', mic)):
            if v is not None:
                setattr(self, a, mix(getattr(self, a), np.asarray(v, np.float32), k).astype(np.float32))
        self.h = self.h + np.asarray(h, np.float32) * k

    def near(self, at, size):
        """1 in the middle of a region, 0 at its rim and beyond."""
        return np.clip(1 - np.sqrt((((self.P - np.array(at, np.float32)) / np.array(size, np.float32)) ** 2).sum(1)), 0, 1)

    def places(self, n, weight=None, where=None):
        """n points of the surface, more where weight is high. Every square centimetre has the same chance: the picture is cut evenly."""
        w = np.ones(len(self.P)) if weight is None else np.maximum(weight, 0).astype(np.float64)
        if where is not None:
            w = w * where
        if w.sum() <= 0:
            return np.zeros(0, int)
        return self.rng.choice(len(self.P), n, p=w / w.sum())

    def strokes(self, start, way, length, width, wobble=.0, every=.03):
        """Lines drawn on the surface: how deep each pixel is in the nearest one (0..1), and which. Each is a chain of points in space."""
        pts, wid, who = [], [], []
        for i, (a, d, l, w) in enumerate(zip(start, way, length, width)):
            t = np.arange(0, l, every)
            u = np.cross(d, self.rng.normal(size=3))
            u /= np.linalg.norm(u) + 1e-9
            bend = wobble * np.sin(t / max(l, .1) * self.rng.uniform(1, 5) + self.rng.uniform(0, 6))
            pts.append(a + (t - l / 2)[:, None] * d + bend[:, None] * u)
            wid.append(w * np.clip(np.sin(np.pi * np.clip((t + .02) / (l + .04), 0, 1)) * 1.6, .12, 1) * (1 + .35 * self.rng.normal() * np.sin(t * 7)))
            who.append(np.full(len(t), i))
        if not pts:
            return np.zeros(len(self.P), np.float32), np.zeros(len(self.P), int), np.full(len(self.P), 9.0)
        pts, wid, who = np.concatenate(pts), np.maximum(np.concatenate(wid), 1e-3), np.concatenate(who)
        d, j = cKDTree(pts).query(self.P, distance_upper_bound=float(wid.max() * 2.2 + self.px), workers=-1)
        ok = np.isfinite(d)
        j = np.where(ok, j, 0)
        r = np.where(ok, d / np.maximum(wid[j], self.px * .75), 9.0)
        thin = np.clip(wid[j] / (self.px * .75), .25, 1)             # finer than a pixel: fainter instead
        return (np.clip(1.25 - r, 0, 1) * thin * ok).astype(np.float32), who[j], r.astype(np.float32)

    def drops(self, at, r, ragged=0.0, where=None):
        """Blots: how far inside the nearest one each pixel is (1 its middle, 0 its rim), and which."""
        lo, hi = at.min(0) - r.max() * 2, at.max(0) + r.max() * 2
        some = ((self.P > lo) & (self.P < hi)).all(1)
        if where is not None:
            some &= where
        some = np.flatnonzero(some)
        P, rag = self.P[some], ragged if np.isscalar(ragged) else ragged[some][:, None]
        best, who = np.zeros(len(some), np.float32), np.zeros(len(some), int)
        for lo, hi in ((0, .06), (.06, .16), (.16, .5), (.5, 9)):     # by size, so that a small one near a big one is found
            pick = np.flatnonzero((r > lo) & (r <= hi))
            if not len(pick) or not len(some):
                continue
            k = min(3, len(pick))
            d, j = cKDTree(at[pick]).query(P, k=k, distance_upper_bound=float(r[pick].max() * 1.8 + self.px), workers=-1)
            d, j = d.reshape(len(P), k), j.reshape(len(P), k)
            ok = np.isfinite(d)
            j = np.where(ok, j, 0)
            v = np.where(ok, 1 - d / (r[pick][j] * (1 + rag)), -9)
            b = v.argmax(1)
            v, j = v[np.arange(len(v)), b], pick[j[np.arange(len(v)), b]]
            m = v > best
            best, who = np.where(m, v, best).astype(np.float32), np.where(m, j, who)
        B, W = np.zeros(len(self.P), np.float32), np.zeros(len(self.P), int)
        B[some], W[some] = best, who
        best, who = B, W
        return best, who

    def image(self, a, fill=0.0):
        """Back into a picture, its edges run on a little so that no seam shows."""
        out = np.full(self.on.shape + a.shape[1:], fill, np.float32)
        out[self.on] = a
        return out


# ------------------------------------------------------------------------------------------ the layers, from the steel up
STEEL = (.235, .240, .252)
AGED = dict(pale=(.50, .485, .43), tan=(.56, .52, .44), orange=(.72, .66, .8), yellow=(.68, .66, .7), moss=(.80, .66, .85))      # what years do to a colour
BLUED, PAINTED, BARE = ('black', 'dark'), ('olive', 'pale', 'tan', 'moss', 'orange', 'yellow'), ('steel', 'bright', 'silver', 'brass')


def metal(L, touch, wear=1.0):
    """Blued and parkerized steel, painted steel, bare steel: and where each has gone back to the metal."""
    n, P = L.n, L.P
    big, mid, fine = n(.16, 3), n(.9, 4), n(6, 3)
    # the bare metal under everything: turned and filed, a grain that runs along the gun
    grain = n(1, 2, stretch=(.6, 34, 34))
    steel = np.array(STEEL) * (.80 + .28 * grain + .22 * (mid - .5) + .20 * (big - .5))[:, None]
    # ---- blued: blue black, gone plum where it is old
    k = L.of(*BLUED)
    deep = L.of('black')
    blue = mix(np.array([.0064, .0068, .0080]), np.array([.0150, .0108, .0085]), sm(.46, .72, big)[:, None]) * np.where(deep, 1.0, 1.75)[:, None]
    blue = blue * (.72 + .50 * mid + .22 * fine)[:, None]
    L.lay(k, blue, .36 + .16 * (mid - .5), .60 + .55 * (n(.35, 3) - .5), 0, .75)
    # a holster's wear: it goes thin, brown first, then silver; softly, from the edges in, most where it is handled
    go = (L.ridge * 1.35 + .80 * np.clip((.990 - L.wide) * 6, 0, 1) * sm(.55, .85, L.nook) + .45 * touch + 1.45 * (n(.50, 4) - .5) + .40 * (fine - .5)) * wear
    thin_, bare = sm(.32, .72, go), sm(.60, .98, go)
    L.lay(k * thin_ * .46, np.array([.036, .032, .029]) * (.7 + .6 * mid)[:, None], .55, .55)
    L.lay(k * bare * .93, steel * .92, .84, .70 + .12 * grain, -.0010, .35)
    # ---- bare steel and brass
    k = L.of('steel', 'bright', 'silver')
    L.lay(k, steel * (np.where(L.of('bright', 'silver'), .92, .27) * (.62 + .76 * sm(.3, .7, big)))[:, None], np.where(L.of('bright', 'silver'), .92, .78), np.where(L.of('bright', 'silver'), .82, .68) + .16 * (mid - .5), 0, np.where(L.of('bright'), .25, .38))
    dull = sm(.45, .75, n(.7, 4) + .25 * L.crease)
    L.lay(k * dull * .50, np.array([.044, .040, .036]) * (.6 + .8 * fine)[:, None], .62, .46, 0, .7)
    L.lay(k * sm(.35, .9, L.ridge + .8 * (mid - .5)) * .8, steel * 1.15, .90, .78, 0, .2)
    k = L.of('brass')
    L.lay(k, np.array([.40, .245, .070]) * (.55 + .8 * mid)[:, None], .82, .72, 0, .4)
    L.lay(k * sm(.42, .66, n(1.4, 4) + .3 * L.crease) * .7, (.085, .050, .020), .45, .45, 0, .8)
    return steel, big, mid, fine


def coat(L, k, colour, steel, much=.5, thick=.011, primer=(.075, .034, .021), scale=1.0, gloss=.44):
    """Paint with a thickness: k is where it was sprayed. What is left of it stands above the metal, and round every hole in it
    runs a line of primer. much: how much of it has gone."""
    n = L.n
    f = 1.6 * (n(.42 * scale, 3) - .5) + .55 * (n(1.6 * scale, 3) - .5) + .22 * (n(7 * scale, 2) - .5) + .75 * L.ridge + .22 * np.clip((.985 - L.wide) * 5, 0, 1)
    edge = np.interp(1 - much, np.linspace(0, 1, 41), np.quantile(f[k > .5], np.linspace(0, 1, 41)) if (k > .5).any() else np.linspace(0, 1, 41))
    band = .004 + .11 * np.clip(n(.9, 3) - .47, 0, 1) + .05 * np.clip(n(5, 2) - .5, 0, 1)
    under, gone = sm(edge - band - .010, edge - band, f), sm(edge - .008, edge + .008, f)
    tone = np.array(colour) * (.70 + .40 * n(.5, 3) + .22 * n(9, 2))[:, None]
    L.lay(k * (1 - under), tone, .26, gloss + .2 * (n(.8, 3) - .5), thick, .75)
    grime = sm(.42, .78, n(.22, 4) + .30 * (n(1.6, 3) - .5) - .10 * L.N[:, 2])
    L.lay(k * (1 - under) * grime * .50, tone * np.array([.42, .36, .27]), .12, gloss * .6, 0, .9)
    L.lay(k * under * (1 - gone), np.array(primer) * (.7 + .6 * n(7, 2))[:, None], .10, .18, thick * .35, 1.0)
    return k * (1 - gone)


def dents(L, many=60, weight=None, deep=1.0, wood=False):
    """Knocks: dishes with a rim pushed up round them, some long, some with the corner of something in them."""
    j = L.places(many, weight)
    out = np.zeros(len(L.P), np.float32)
    for i in j:
        r = float(np.clip(L.rng.lognormal(-1.05, .55), .10, 1.5))
        a, t = L.P[i], L.rng.normal(size=3)
        q = L.P - a
        near = (np.abs(q) < r * 2.4).all(1)
        if not near.any():
            continue
        q, N = q[near], L.N[i]
        t -= N * (t @ N)
        t /= np.linalg.norm(t) + 1e-9
        b = np.cross(N, t)
        u, v = q @ t / r, q @ b / (r * L.rng.uniform(.35, 1))
        d = np.sqrt(u * u + v * v) * (1 + .5 * (L.n.box[int(i) % 48][(np.floor(u * 3).astype(int)) % 48, (np.floor(v * 3).astype(int)) % 48] - .5) * .3)
        same = (L.N[near] @ N) > .3
        dish = -np.clip(1 - d * d, 0, 1) ** (1.0 if L.rng.random() < .6 else .5) + .10 * np.exp(-((d - 1.18) / .22) ** 2)
        out[near] += (dish * same * r * L.rng.uniform(.05, .115) * deep).astype(np.float32)
    return out


def scars(L, many, along=.75, long=(-.1, .75), wide=(.008, .55), weight=None, wobble=.02):
    """Scratches: starts on the surface, runs in it. Returns (how deep, which stroke, how far from its middle in its own widths)."""
    j = L.places(many, weight)
    N = L.N[j]
    d = L.rng.normal(size=(len(j), 3))
    ax = L.rng.random(len(j)) < along
    d[ax] = np.array([1, 0, 0]) + .32 * d[ax]
    d -= N * (d * N).sum(1, keepdims=True)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    return L.strokes(L.P[j], d, np.exp(L.rng.normal(long[0], long[1], len(j))), wide[0] * np.exp(L.rng.normal(0, wide[1], len(j))), wobble)


def bleed(L, seeds, long=(1.0, 4.0), wide=.16):
    """What runs down from a screw or a seam: streaks, straight down, that waver and fade."""
    out = np.zeros(len(L.P), np.float32)
    wav = L.n(.9, 2) - .5
    for s in seeds:
        for _ in range(int(L.rng.integers(1, 4))):
            l, w = L.rng.uniform(*long), wide * L.rng.uniform(.4, 1.3)
            q = L.P - np.asarray(s, np.float32) - np.array([L.rng.normal() * wide * 1.4, 0, 0], np.float32)
            t = -q[:, 2] / l
            k = np.clip(1.2 - np.abs(q[:, 0] + .30 * wav * np.clip(-q[:, 2], 0, 3)) / (w * (1.15 - .75 * np.clip(t, 0, 1))), 0, 1)
            out = np.maximum(out, k * sm(-.03, .04, t) * np.clip(1 - t, 0, 1) ** .7 * (np.abs(q[:, 1]) < 1.6) * L.rng.uniform(.5, 1))
    return out


def rust(L, k, heavy, stain):
    """heavy: scale, thick and pitted; stain: the colour it leaves round itself and below. k: what can rust at all."""
    n = L.n
    f, lump = n(3.2, 4), n(8.5, 3)
    tone = ramp(np.clip(.15 + .95 * f + .45 * (lump - .5), 0, 1), [(0, (.0085, .0045, .0032)), (.40, (.026, .0105, .0055)), (.62, (.068, .0235, .0085)), (.84, (.135, .049, .0145)), (1, (.205, .092, .034))])
    L.lay(k * np.clip(stain, 0, 1) * .72, tone * .62, .10, .22, 0, .9)
    L.lay(k * np.clip(heavy, 0, 1), tone, .03, .06, .012 * (lump + .6 * f), 1.0)
    pit = np.clip((n(11, 2) - .60) * 7, 0, 1) * heavy
    L.lay(k * pit, (.010, .005, .004), .02, .05, -.016, 1.0)


def wood(L, touch, old=1.0):
    """Walnut with what is left of its oil. Where hands go it is black and slick; where it was knocked about it is raw."""
    k = L.of('wood')
    if not k.any():
        return k
    n = L.n
    way = np.array([.0, .035, .06], np.float32) * L.P[:, :1]          # the grain climbs a little along the stock
    n.P, keep = (L.P + way).astype(np.float32), n.P
    slow = n(1, 3, stretch=(.016, .22, .22)) * 8 + .35 * n(1, 3, stretch=(.04, .7, .7))
    ring = .5 + .5 * np.sin(2 * np.pi * slow)
    line = np.clip(1 - np.abs(np.sin(np.pi * slow + .6)) * 5, 0, 1) * sm(.35, .7, n(1, 2, stretch=(.08, .5, .5)))
    pore = np.clip((n(1, 2, stretch=(1.6, 26, 26)) - .60) * 7, 0, 1)
    curl = n(1, 2, stretch=(.75, .22, .22))
    hair = n(1, 2, stretch=(1.0, 48, 48))
    n.P = keep
    tone = ramp(np.clip(.36 + .22 * (ring - .5) + .62 * (curl - .5) + .55 * (n(.10, 3) - .5) + .30 * (hair - .5), 0, 1), [(0, (.022, .0085, .0038)), (.35, (.066, .0245, .0092)), (.65, (.118, .046, .0165)), (1, (.185, .080, .031))])
    tone = tone * (1 - .45 * line)[:, None] * (1 - .55 * pore)[:, None]
    L.lay(k, tone, .20 + .08 * ring, .60 - .25 * pore, -.0035 * pore, .55)
    raw_ = ramp(np.clip(.45 + .25 * (ring - .5) + .6 * (curl - .5) + .5 * (hair - .5), 0, 1), [(0, (.090, .056, .034)), (1, (.215, .140, .084))]) * (1 - .5 * pore)[:, None]
    go = L.ridge * 1.0 + .75 * np.clip((.985 - L.wide) * 4, 0, 1) + 1.5 * (n(.32, 4) - .5) + .5 * (n(3, 3) - .5) - .35 * touch
    dry = sm(.42, .85, go * old)
    L.lay(k * dry * .85, raw_, .04, .12, -.0015, .9)
    slick = sm(.35, .85, touch + .9 * (n(.8, 3) - .5))
    L.lay(k * slick * .78, tone * .34 + np.array([.006, .0035, .002]), .24, .74, 0, .15)
    return k


def blood(L, plan):
    """plan: [(where, size, how much, fresh 0..1)]. It hits as a spray, the big blots run, thin edges dry first and leave a ring."""
    n, m = L.n, len(L.P)
    ink, age, film = np.zeros(m, np.float32), np.zeros(m, np.float32), np.zeros(m, np.float32)
    rag = .55 * (n(2.6, 3) - .5) + .35 * (n(11, 2) - .5)
    for at, size, much, fresh in plan:
        w = L.near(at, size) ** 1.3
        for count, mu, sg, run in ((int(520 * much), -3.3, .55, 0), (int(110 * much), -2.2, .5, .25), (int(16 * much), -1.05, .38, .85)):
            j = L.places(count, w)
            if not len(j):
                continue
            c, r = L.P[j] + 0, np.exp(L.rng.normal(mu, sg, len(j)))
            way = L.rng.normal(size=3) * .5 + np.array([-1.0, 0, .2])     # flung back along the gun
            chain, size_ = [c], [r]
            for i in range(len(j)):
                if L.rng.random() < .55:                             # a tail behind the drop
                    t = np.arange(1, 6)[:, None]
                    chain.append(c[i] - t * r[i] * .55 * way / np.linalg.norm(way)), size_.append(r[i] * (1 - .17 * t[:, 0]))
                if L.rng.random() < run:                             # and one that ran
                    l = L.rng.uniform(.6, 4.5) * min(1.6, r[i] / .3)
                    t = np.arange(0, l, .05)
                    x = np.cumsum(L.rng.normal(0, .010, len(t)))
                    chain.append(np.c_[c[i, 0] + x, np.full(len(t), c[i, 1]), c[i, 2] - t]), size_.append(np.r_[np.full(len(t) - 3, r[i] * .20 + .02), [r[i] * .34 + .03] * 3][:len(t)] if len(t) > 3 else np.full(len(t), r[i] * .3))
            v, _ = L.drops(np.concatenate(chain).astype(np.float32), np.concatenate(size_), rag, w > -1 if run else w > 0)
            ink = np.maximum(ink, v)
            age = np.where(v > 0, np.maximum(age, 1 - fresh), age)
        # and what was wiped along it: thin, streaked the way a sleeve goes
        s = np.clip((n(1, 4, stretch=(.45, 2.6, 2.6)) - .53) * 4, 0, 1) * np.clip((w * 1.5 - .45 + 1.6 * (n(.45, 3) - .5)) * 2, 0, 1) * min(1, much)
        film = np.maximum(film, s)
    if ink.max() <= 0:
        return ink
    L.lay(film * .55, np.array([.030, .0068, .0046]) * (.6 + .8 * n(5, 3))[:, None], .08, .34, .0006, .7)
    body = sm(.0, .30, ink)
    dry = np.clip(age * 1.25 + .9 * (n(.7, 3) - .5) + .45 * (1 - body), 0, 1)
    rim = sm(.0, .05, ink) * (1 - sm(.06, .20, ink))
    thin_, thick = np.array([.098, .0046, .0030]), np.array([.026, .0009, .0008])
    wet_c = mix(np.broadcast_to(thin_, (m, 3)), thick, body[:, None])
    dry_c = mix(np.broadcast_to(np.array([.042, .0100, .0062]), (m, 3)), np.array([.0125, .0036, .0029]), body[:, None])
    k = sm(.0, .045, ink) * (.50 + .50 * body)
    crack = np.clip((n(7, 2) - .54) * 9, 0, 1) * dry * body
    L.lay(np.clip(k * (1 - .75 * crack), 0, 1), mix(wet_c, dry_c, dry[:, None]) * (1 - .45 * rim * dry)[:, None], mix(.30, .05, dry), mix(.97, .20, dry), .010 * body + .004 * rim, mix(.0, .8, dry))
    L.wet = np.maximum(L.wet, k * (1 - dry) * body)
    return ink


def paint(R, plan, picture, size=None, seed=7, say=lambda *_: None):
    """plan: what this gun has been through. touch, oil, soot, rust, blood: lists of (where, size, how much ...); coats: old paint; seeds: screws
    and seams that bleed rust; tallies: notches cut in the stock. Everything in centimetres, in the gun's own space."""
    import os
    import time
    from PIL import Image
    from .bake import srgb
    t0 = time.time()
    tick = lambda w: say('   %-9s %4.0f s' % (w, time.time() - t0))
    L = Life(R, seed, size)
    n, G = L.n, lambda key: plan.get(key, ())
    m = len(L.P)
    area = m * L.px ** 2 / 4600                             # how much there is of it, a shotgun being 1
    some = lambda key, few: int(round(plan.get(key, few) * area))
    region = lambda key, p=1.0: np.max([np.clip(L.near(a, s) * 1.6, 0, 1) ** p * (rest[0] if rest else 1) for a, s, *rest in G(key)] + [np.zeros(m, np.float32)], 0)
    touch = region('touch')
    steel, big, mid, fine = metal(L, touch, plan.get('wear', 1.0))
    tick('steel')
    ferrous = L.of(*BLUED, 'steel') | L.of(*PAINTED)
    painted = L.of(*PAINTED).astype(np.float32)
    holes = np.zeros(m, np.float32)
    if painted.any():                                       # what is painted by its material
        for nm in PAINTED:
            k = L.of(nm).astype(np.float32)
            if k.any():
                from .smooth import MATS
                L.lay(k, steel * .8, .8, .62, 0, .5)
                holes = np.maximum(holes, coat(L, k, np.array(MATS[nm][0]) * AGED.get(nm, .9), steel, plan.get('chips', .09), .012, gloss=MATS[nm][2]))
    for colour, spots, much in G('coats'):                  # and what is left of an old coat over the finish
        k = np.max([np.clip(L.near(a, s) * 3, 0, 1) for a, s in spots], 0) * L.of(*BLUED)
        holes = np.maximum(holes, coat(L, (k > .02) * sm(.0, .5, k + .5 * (n(1.3, 3) - .5)), colour, steel, much))
    w = wood(L, touch)
    tick('coats')
    for nm, c, r, g, mc in (('rubber', (.0125, .0125, .0130), .10, .22, 1.0), ('polymer', (.016, .0165, .018), .22, .42, .9), ('ink', (.006, .006, .0065), .05, .1, .6), ('white', (.50, .49, .44), .1, .3, .3), ('leather', (.105, .042, .020), .12, .34, .9), ('paper', (.50, .48, .42), .03, .06, .7), ('cloth', (.085, .092, .072), .03, .06, 1.0), ('red', (.46, .018, .014), .22, .5, .35), ('amber', (.40, .13, .016), .34, .80, .1), ('blue', (.04, .09, .50), .34, .80, .1)):
        k = L.of(nm)
        if k.any():
            L.lay(k, np.array(c) * (.75 + .5 * mid)[:, None], r, g, 0, mc)
    k = L.of('rubber', 'polymer')
    if k.any():
        L.lay(k * sm(.5, 1.0, L.ridge + 1.1 * (n(.8, 4) - .5) + .4 * touch), np.array([.045, .044, .042]) * (.7 + .6 * fine)[:, None], .10, .20, 0, .8)
        L.lay(k * sm(.55, .8, n(1.2, 3)) * .5, (.085, .072, .055), .03, .08, 0, 1.0)
    # ---- knocks. Metal dishes; wood is crushed, and dark where dirt got in
    hard = (~(w > 0) & ~L.of('ink', 'lamp', 'glow', 'rubber', 'polymer', 'red')) * (L.nook > .55)
    d = dents(L, some('dents', 34), .3 + 2.0 * L.ridge + (.5 * L.near(*plan['worst']) if 'worst' in plan else 0), 1.0) * hard
    L.h += d
    if (w > 0).any():
        dw = dents(L, some('wood_dents', 34), (w > 0) * (.4 + 1.6 * L.ridge), 1.5) * (w > 0)
        L.h += dw
        L.lay(np.clip(-dw * 12, 0, .5), (.028, .0125, .006), .10, .25)
    tick('dents')
    # ---- scratches: a haze of fine ones, some that hurt, a few gouges with a burr along each side
    s, _, _ = scars(L, some('fine', 750), .62, (-.3, .8), (.006, .45), .35 + touch + 1.5 * sm(.45, .75, big))
    L.lay(s * hard * .55, steel * 1.05, .75, .66, -.0006, .3)
    L.lay(s * (w > 0) * .45, (.25, .155, .092), .05, .14, -.0010)
    L.lay(s * L.of('rubber', 'polymer') * .5, (.060, .058, .055), .08, .2, -.0010)
    s, who, r = scars(L, some('cuts', 70), .55, (.0, .7), (.017, .45), .25 + 1.6 * sm(.5, .8, big), .05)
    old = (np.sin(who * 12.9898) * 43758.5453) % 1 > .55         # half of them long ago: the bottom has gone brown
    L.lay(sm(.05, .5, s) * hard * .92, mix(steel * 1.25, np.array([.055, .030, .016]) * (.6 + .8 * fine)[:, None], (old * .85)[:, None]), .82 - .55 * old, .70 - .4 * old, -.009, .3)
    L.h += hard * .0045 * np.exp(-((r - 1.5) / .28) ** 2)
    L.lay(sm(.05, .5, s) * (w > 0) * .85, mix(np.array([.30, .195, .118]), np.array([.032, .016, .009]), (old * .8)[:, None]), .05, .14, -.020)
    L.lay(sm(.05, .5, s) * L.of('rubber', 'polymer') * .7, (.05, .05, .05), .05, .15, -.012)
    s, who, r = scars(L, some('gouges', 6), .4, (.35, .5), (.050, .35), (.2 + 2 * L.ridge) * (hard | (w > 0)), .08)
    L.lay(sm(.05, .4, s) * hard, steel * (.95 + .5 * (n(1, 2, stretch=(2, 40, 40)) - .5))[:, None], .85, .66, 0, .4)
    L.lay(sm(.05, .4, s) * (w > 0), np.array([.31, .205, .122]) * (.6 + .8 * n(1, 2, stretch=(.8, 30, 30)))[:, None], .04, .10, 0, 1.0)
    L.h += (hard * 1.0 + (w > 0) * 1.7) * (-.030 * sm(1.15, .1, r) + .011 * np.exp(-((r - 1.35) / .22) ** 2))
    if G('tallies'):                                        # what he has been keeping count of
        st, wy, ln, wd = [], [], [], []
        for at, count, side in G('tallies'):
            for i in range(count):
                g_, j = divmod(i, 5)
                x = np.array(at, float) + np.array([-(g_ * 2.3 + (j * .36 if j < 4 else .54)), 0, 0]) + np.array([L.rng.normal(0, .03), 0, L.rng.normal(0, .05)])
                q = L.P - x
                q[:, 1] = 0
                j_ = np.argmin((q ** 2).sum(1) + 1e3 * (np.sign(L.P[:, 1]) != side))
                st.append(L.P[j_]), ln.append(1.25 * L.rng.uniform(.88, 1.12) if j < 4 else 1.95), wd.append(.036)
                v = np.array([L.rng.normal(.10, .06), 0, 1.0]) if j < 4 else np.array([1.15, 0, .55])
                wy.append(v / np.linalg.norm(v))
        s, who, r = L.strokes(np.array(st), wy, ln, wd, .015)
        L.lay(sm(.05, .4, s), mix(np.array([.036, .017, .009]), np.array([.235, .150, .090]), sm(.2, .75, n(.5, 2) + .25 * (r - .5))[:, None] * .8), .05, .14, -.034, .8)
        L.h += .009 * np.exp(-((r - 1.4) / .25) ** 2)
    tick('scars')
    # ---- rust: in the corners, under the holes in a coat, below every screw
    wetness = region('rust', .8)
    seeds = [s for s in G('seeds')]
    streak = bleed(L, seeds) if seeds else np.zeros(m, np.float32)
    near_screw = np.max([np.exp(-(((L.P - np.array(s, np.float32)) ** 2).sum(1)) / .16) for s in seeds] + [np.zeros(m, np.float32)], 0)
    f = .95 * (n(.38, 4) - .5) + .75 * (n(2.2, 4) - .5) + .50 * L.crease + .42 * wetness + .30 * near_screw + .10 * sm(.2, .9, holes) + plan.get('rusty', -.05)
    heavy = sm(.43, .52, f)
    stain = np.maximum(sm(.25, .50, f) * .8, np.clip(streak * (.75 + .9 * (n(2.6, 3) - .5)), 0, 1))
    iron = ferrous * (1 - .80 * touch) * np.where(L.of('steel'), .85, 1)
    rust(L, iron, heavy, stain)
    L.lay((w > 0) * streak * .5, (.020, .010, .006), .08, .2)
    tick('rust')
    # ---- soot at the muzzle and the port; the colours heat leaves in steel
    k = region('soot', .7)
    k = np.clip(k * 1.25 + .7 * (n(1.1, 4) - .5) * (k > 0), 0, 1)
    L.lay(k * .88, np.array([.0060, .0056, .0052]) * (.7 + .7 * fine)[:, None], .05, .10, .0015 * fine, .9)
    for at, way, long in G('heat'):
        t = np.clip(((L.P - np.array(at, np.float32)) @ np.array(way, np.float32)) / long, 0, 1) + .12 * (n(.8, 3) - .5)
        blue = ramp(np.clip(t, 0, 1), [(0, (.055, .052, .058)), (.25, (.060, .075, .150)), (.42, (.100, .050, .120)), (.58, (.180, .085, .040)), (.78, (.23, .165, .070)), (1, (.2, .2, .2))])
        L.lay((((L.P - np.array(at, np.float32)) @ np.array(way, np.float32)) > -.4) * (1 - np.clip(t, 0, 1)) * hard * sm(.02, .10, L.c.mean(1)) * .6, blue)
    # ---- oil and powder: black, slick, dragged along whatever slides
    k = region('oil', .8)
    k = np.clip((k + .55 * L.crease * (k > 0) + 1.1 * (n(1, 4, stretch=(.35, 2.2, 2.2)) - .5) * (k > 0) - .22) * 1.9, 0, 1)
    L.lay(k * .80, np.array([.0085, .0068, .0050]) * (.6 + .8 * mid)[:, None], .30, mix(.86, .55, sm(.4, .7, n(2.5, 3))), .0015, .12)
    # ---- dirt that never comes out of the corners, dust on what lies level
    g_ = np.clip((1 - L.deep) * 1.05 + .75 * L.crease + 1.25 * (n(.9, 4) - .5) - .42, 0, 1)
    L.lay(g_ * .72 * (1 - .5 * touch), np.array([.026, .0205, .0145]) * (.6 + .8 * n(8, 2))[:, None], .05, .10, .004 * fine, 1.0)
    L.lay(np.clip(sm(.55, .95, L.N[:, 2]) * (.55 + 1.6 * (n(.5, 4) - .5)) * (1 - touch), 0, 1) * .16 * ~L.goes, (.115, .098, .078), .06, .1)
    # ---- fingers: what dulls a shine
    smear = sm(.48, .66, n(1, 3, stretch=(1.1, .55, .55), warp=1.6 * (n(.6, 2)[:, None] - .5)))
    L.glo = L.glo * (1 - .30 * smear * (L.glo > .3))
    L.ref = L.ref * (1 - .14 * smear)
    tick('dirt')
    ink = blood(L, G('blood')) if G('blood') else np.zeros(m, np.float32)
    tick('blood')
    lamp = L.of('glow', 'lamp')
    L.lit[lamp] = 1

    # ---- into pictures. A little of the light is kept in the colour: the corners' own dark, and the height's
    H = L.image(L.h)
    cover = L.on.astype(np.float32)
    blur = lambda a, s: nd.gaussian_filter(a * cover, s) / np.maximum(nd.gaussian_filter(cover, s), 1e-3)
    s = .05 / L.px
    hollow = np.clip((blur(H, s * 2.2) - H)[L.on] / .012, -1, 1)     # lower than what is round it: darker, dirtier; higher: caught by the light
    L.c = L.c * (1 - .42 * np.clip(hollow, 0, 1) + .22 * np.clip(-hollow, 0, 1))[:, None]
    shade = (.30 + .70 * np.clip(L.light, 0, 1.25) ** .85) * (.80 + .20 * L.nook)
    up = np.where(L.goes, .35, L.N[:, 2])
    img = L.c * (shade * (.90 + .16 * up))[:, None] * plan.get('bright', 1.9)
    from .smooth import MATS
    for nm in ('glow', 'lamp'):
        img[L.of(nm)] = np.array(MATS[nm][0]) * (.25 + .75 * np.abs(L.N[L.of(nm), 1:2]) ** 2)
    base = os.path.splitext(picture)[0]

    def fill(a):                                            # run the colours on past every edge of the cut up picture
        if not hasattr(L, 'to'):
            L.to = nd.distance_transform_edt(~L.on, return_distances=False, return_indices=True)
        return a[L.to[0], L.to[1]]
    save = lambda a, f: Image.fromarray((np.clip(fill(a), 0, 1) * 255 + .5).astype(np.uint8)).save(f)
    save(srgb(np.clip(L.image(img), 0, 1)), picture)
    gleam = np.clip(L.ref, 0, 1) * np.clip(.25 + .85 * L.light, 0, 1) * (.35 + .65 * L.nook)
    save(L.image(np.stack([gleam, np.clip(L.glo, 0, 1), L.lit], -1)), base + '_fx.png')
    H = fill(H)
    dy, dx = np.gradient(H / L.px)
    k = plan.get('relief', 1.6)
    nm = np.stack([-dx * k, dy * k, np.ones_like(dx)], -1)
    nm /= np.linalg.norm(nm, axis=-1, keepdims=True)
    save(np.dstack([nm[..., :2] * .5 + .5, L.image(np.clip(L.mic, 0, 1))]), base + '_n.png')
    tick('done')
    return L


def micro(path, size=1024, seed=3):
    """The grain every gun shares, for when it is held to the eye: pits, specks and hair scratches, a tile that repeats. Red and green its
    slope, blue how deep. About three centimetres across."""
    from PIL import Image
    r = np.random.default_rng(seed)
    wrap = lambda a, s: nd.gaussian_filter(a, s, mode='wrap')
    norm = lambda a: (a - a.mean()) / a.std()
    h = .55 * norm(wrap(r.normal(size=(size, size)), 1.1)) + .75 * norm(wrap(r.normal(size=(size, size)), 3.0)) + .55 * norm(wrap(r.normal(size=(size, size)), 9))
    pit = np.zeros((size, size))
    yy, xx = np.mgrid[0:size, 0:size]
    for _ in range(900):                                    # pits
        x, y, q = r.integers(0, size, 2).tolist() + [np.exp(r.normal(1.25, .5))]
        k = int(q * 2.5) + 2
        i, j = np.mgrid[-k:k + 1, -k:k + 1]
        d = np.exp(-((i ** 2 + j ** 2) / q ** 2) ** 1.4)
        np.maximum.at(pit, ((y + i) % size, (x + j) % size), d)
    hair = np.zeros((size, size))
    for _ in range(420):                                    # hair scratches
        x, y, a, l = r.uniform(0, size), r.uniform(0, size), r.uniform(0, np.pi), np.exp(r.normal(4.3, .7))
        t = np.arange(0, l, .5)
        bend = r.normal(0, .0016)
        u, v = x + np.cos(a) * t + bend * t * t * -np.sin(a), y + np.sin(a) * t + bend * t * t * np.cos(a)
        np.maximum.at(hair, (v.astype(int) % size, u.astype(int) % size), r.uniform(.3, 1) * np.sin(np.pi * t / l) ** .5)
    h = h - 3.2 * pit - 2.0 * wrap(hair, .7)
    dy, dx = (np.gradient(np.pad(h, 1, mode='wrap'), axis=i)[1:-1, 1:-1] for i in (0, 1))
    k = .30
    nm = np.stack([-dx * k, dy * k, np.ones_like(dx)], -1)
    nm /= np.linalg.norm(nm, axis=-1, keepdims=True)
    low = np.clip(.5 + h * .11, 0, 1)
    Image.fromarray((np.dstack([nm[..., :2] * .5 + .5, low]) * 255 + .5).astype(np.uint8)).save(path, **(dict(quality=95, subsampling=0) if path.endswith('.jpg') else {}))
