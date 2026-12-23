"""What the Unseen Evil has on its walls. Drawn new; docs/mods/unseen/KIT.md says which picture each came from.
Doom 64 beneath, and something looking out of it: faces crowded in the plaster, signs burnt into hide, wires that go into skin, war paint. Its paper signs are still up."""
import math

import cv2
import numpy as np
from scipy import ndimage as nd

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)


def _in(c, r, turn=0.0):
    c, co, si = np.asarray(c, float), math.cos(turn), math.sin(turn)
    return lambda x, y: c + r * np.array([x * co - y * si, x * si + y * co])


def _put(b, l, m, k=1.0):
    b.put(l, m.astype(np.float32) / 255 * k)


# ---------------------------------------------------------------- the walls that were people
def folds(shape, step, seed=1, turns=60, lean=.0):
    """Swollen folds that never cross, `step` dots apart: 0..1, 1 along the top of each."""
    rng = np.random.default_rng(seed)
    f = max(1, step / 9.0)
    h, w = int(shape[0] / f) + 1, int(shape[1] / f) + 1
    a = rng.random((h, w)).astype(np.float32)
    for _ in range(turns):
        d = nd.gaussian_filter(a, (1.55, 1.55 * (1 + lean)), mode='wrap') - nd.gaussian_filter(a, (3.1, 3.1 * (1 + lean)), mode='wrap')
        a = np.clip(.5 + d * 9, 0, 1)
    a = nd.gaussian_filter(a, .9, mode='wrap')
    return np.clip(cv2.resize(a, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC), 0, 1)


def tendrils(b, zone, step=.34, seed=1):
    """Gut packed in behind the plaster."""
    a = folds((b.h, b.w), step * b.k, seed) * np.clip(b.inside(zone) * b.k / 4, 0, 1)
    b.put('raised', np.clip((a - .38) * 2.6, 0, 1))
    b.put('ground', np.clip((.40 - a) * 4, 0, 1) * (b.inside(zone) > 0))


def shout(b, m, d, c, r, turn=0.0, wide=1.0):
    """One of the crowd: a long skull with its mouth open."""
    u = _in(c, r, turn)
    head = C(u(0, 1.0), u(-.62, .78), u(-.72, .20), u(-.50, -.25), u(-.44 * wide, -.86), u(0, -1.12), u(.44 * wide, -.86), u(.50, -.25), u(.72, .20), u(.62, .78))
    big = _new(b)
    _poly(b, big, head)
    edge = cv2.dilate(big, np.ones((int(r * .16 * b.k) | 1,) * 2, np.uint8))
    m[:] = np.minimum(m, 255 - edge)                                  # it stands in front of the ones already there
    d[:] = np.minimum(d, 255 - big)
    m[:] = np.maximum(m, big)
    for s in (1, -1):
        _poly(b, d, C(u(s * .12, .16), u(s * .28, .36), u(s * .54, .28), u(s * .52, .02), u(s * .28, -.06)))
        _line(b, d, S(u(s * .56, -.02), u(s * .44, -.34), u(s * .40, -.70)), r * .05)
        _line(b, d, S(u(s * .10, .50), u(s * .34, .58), u(s * .58, .46)), r * .045)
    _poly(b, d, [u(0, .06), u(-.09, -.16), u(.09, -.16)])
    _poly(b, d, C(u(0, -.30), u(-.27 * wide, -.40), u(-.24 * wide, -.80), u(0, -.95), u(.24 * wide, -.80), u(.27 * wide, -.40)))
    for x in (-.15, -.05, .05, .15):
        _line(b, d, [u(x * wide, -.33), u(x * wide, -.45)], r * .07, on=0)


def crowd(b, zone, r=.52, seed=3, hair=True):
    """As many as fit, pushed up against each other, hair and sinew over them."""
    rng = np.random.default_rng(seed)
    m, d = _new(b), _new(b)
    x0, z0 = np.min(zone, 0)
    x1, z1 = np.max(zone, 0)
    P = []
    for _ in range(900):
        q = np.array([rng.uniform(x0, x1), rng.uniform(z0, z1)])
        if all(np.hypot(*(q - p)) > r * 1.32 for p in P):
            P.append(q)
    for p in sorted(P, key=lambda p: -p[1] + rng.uniform(-.3, .3)):
        shout(b, m, d, p, r * rng.uniform(.80, 1.16), rng.uniform(-.55, .55), rng.uniform(.8, 1.15))
    if hair:
        l = _new(b)
        for _ in range(34):
            p, a = np.array([rng.uniform(x0, x1), rng.uniform(z0, z1)]), rng.uniform(-.6, .6)
            Q = [p]
            for k in range(6):
                a += rng.uniform(-.35, .35)
                Q.append(Q[-1] + r * .36 * np.array([math.cos(a), math.sin(a)]))
            _line(b, l, spline(Q, 6), r * .05, r * .015)
        m = np.maximum(m, l)
        d = np.minimum(d, 255 - l)
    t = np.clip(b.inside(zone) * b.k / 3, 0, 1)
    b.put('raised', m.astype(np.float32) / 255 * t * (1 - d.astype(np.float32) / 255))
    b.put('ground', np.clip(1 - m.astype(np.float32) / 255 + d.astype(np.float32) / 255, 0, 1) * t)


# ---------------------------------------------------------------- hide, framed
def brand(b, c, r, what=0):
    """What is burnt into its framed hides: a horned thing, a spider of blades, a knot of bones."""
    m, u = _new(b), _in(c, r)
    if what == 0:
        for s in (1, -1):
            _line(b, m, S(u(s * .05, -.50), u(s * .42, -.10), u(s * .40, .30), u(s * .72, .78)), r * .15, r * .03)
            _line(b, m, S(u(s * .12, .10), u(s * .20, .34), u(s * .10, .56)), r * .10, r * .03)
            _line(b, m, [u(s * .16, -.06), u(s * .34, .06)], r * .10, r * .05)
        _line(b, m, [u(0, -.45), u(0, -.95)], r * .15, r * .02), _line(b, m, [u(-.26, -.62), u(.26, -.62)], r * .07)
    elif what == 1:
        for s in (1, -1):
            for a, l, w in ((62, .95, .13), (28, .88, .13), (-6, .84, .13), (-42, .92, .13)):
                a = math.radians(a)
                p = np.array([math.cos(a) * s, math.sin(a)])
                q = np.array([-p[1], p[0]]) * s
                _line(b, m, S(u(*(p * .16)), u(*(p * l * .55 + q * .16)), u(*(p * l))), r * w, r * .02)
        _poly(b, m, C(u(0, .34), u(-.17, 0), u(0, -.40), u(.17, 0)))
    else:
        for a in (45, 135):
            f = _in(c, r, math.radians(a))
            _line(b, m, [f(-.78, 0), f(.78, 0)], r * .13)
            for s in (1, -1):
                _line(b, m, S(f(s * .56, -.30), f(s * .80, -.14), f(s * .80, .14), f(s * .56, .30)), r * .10, r * .03)
        for a in range(4):
            f = _in(c, r, math.pi / 2 * a)
            _line(b, m, [f(.10, 0), f(.44, 0)], r * .09, r * .02)
        _dot(b, m, c, r * .17), _dot(b, m, c, r * .08, 0)
    return m


def hides(b, xr, zr, n=3, open_=None):
    """Three skins in one frame, a sign burnt in each; one of them has started to come open."""
    w = (xr[1] - xr[0]) / n
    fr = _new(b)
    _poly(b, fr, box(xr, zr))
    cut, red = _new(b), _new(b)
    for k in range(n):
        g = w * .10
        q = box((xr[0] + k * w + g * (1 if k == 0 else .6), xr[0] + (k + 1) * w - g * (1 if k == n - 1 else .6)), (zr[0] + g, zr[1] - g))
        _poly(b, fr, q, 0)
        c = np.mean(q, 0)
        t = 1.0 / b.k
        inner = b.inside(q)
        b.put('cut', np.clip(1 - np.abs(inner - w * .06) / (w * .018), 0, 1) * .55 * (inner > 0))                     # stretched: a line all round
        if k == open_:
            rng = np.random.default_rng(4)
            top = q[2][1]
            P = [(c[0] - w * .24, top)] + [(c[0] - w * (.20 - .05 * j) + rng.uniform(-.03, .03) * w, top - (j + 1) * w * .20) for j in range(4)] + [(c[0] + w * (.02 + .06 * j) + rng.uniform(-.03, .03) * w, top - (4 - j) * w * .20) for j in range(4)] + [(c[0] + w * .27, top)]
            _poly(b, red, P)
        else:
            cut = np.maximum(cut, brand(b, c, w * .47, k % 3))
        for x in (q[0][0], q[1][0]):                                   # pegs
            for z in L_(q[0][1], q[2][1], 5):
                _line(b, cut, [(x, z), (c[0] + (x - c[0]) * .84, z)], w * .022, w * .008)
    _put(b, 'raised', fr), _put(b, 'cut', cut)
    a = red.astype(np.float32) / 255
    b.put('inlay', a)
    b.raised = np.maximum(b.raised, np.clip(1 - np.abs(b.inside(a) - .035) / .03, 0, 1) * (a > .5) * .9)


L_ = np.linspace


def eye_lock(b, c, r):
    """The switch at the end of its halls (EYESWITCH): four hooked bones folded over a lidless eye."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for s in (1, -1):
        for q in (1, -1):
            f = lambda x, y: u(s * x, q * y)
            _line(b, m, S(f(.04, .98), f(.20, .62), f(.52, .30), f(.98, .10)), r * .05, r * .17)
            _line(b, m, S(f(.98, .10), f(.74, .42), f(.60, .80), f(.66, 1.06)), r * .14, r * .02)
            _line(b, m, S(f(.40, .38), f(.34, .66), f(.40, .92)), r * .11, r * .02)
            _line(b, m, S(f(.0, .40), f(.28, .26), f(.52, .02)), r * .09)
            _line(b, l, S(f(.18, .74), f(.50, .40), f(.90, .18)), r * .025)
    _poly(b, m, C(u(-.46, 0), u(-.18, .22), u(.18, .22), u(.46, 0), u(.18, -.22), u(-.18, -.22)))
    _dot(b, m, c, r * .19, 0), _dot(b, m, c, r * .145)
    b.put('ground', b.fill(C(u(-1.04, 0), u(-.5, .62), u(0, 1.02), u(.5, .62), u(1.04, 0), u(.5, -.62), u(0, -1.02), u(-.5, -.62))) * (1 - m.astype(np.float32) / 255))
    lay(b, m, 'raised')
    _put(b, 'cut', l)
    i = _new(b)
    _dot(b, i, c, r * .085)
    _put(b, 'inlay', i)


# ---------------------------------------------------------------- the base's own signs, still up
def shield(c, r):
    u = _in(c, r)
    return [u(-.86, .86), u(-.78, .94), u(.78, .94), u(.86, .86), u(.86, -.10), u(0, -.98), u(-.86, -.10)]


def slime_sign(b, c, r):
    """Do not touch what is in there: three open horns round a ring, on a shield."""
    m, u = _new(b), _in(c, r)
    d = b.inside(shield(c, r))
    b.put('inlay', np.clip(1 - np.abs(d - r * .085) / (r * .030), 0, 1) * (d > 0))
    c2 = u(0, .14)
    for k in range(3):
        f = _in(c2, r, 2 * math.pi * k / 3)
        t = L_(math.radians(112), math.radians(428), 60)
        _poly(b, m, [f(.27 * math.cos(a), .30 + .27 * math.sin(a)) for a in t] + [f(.225 * math.cos(a), .345 + .225 * math.sin(a)) for a in t[::-1]])
    _dot(b, m, c2, r * .11, 0)
    for k in range(3):
        f = _in(c2, r, 2 * math.pi * k / 3)
        _line(b, m, [f(0, .04), f(0, .12)], r * .05, on=0)
    t = L_(0, 2 * math.pi, 60)
    ring = _new(b)
    _line(b, ring, [c2 + r * .285 * np.array([math.cos(a), math.sin(a)]) for a in t], r * .055)
    for k in range(3):
        f = _in(c2, r, 2 * math.pi * k / 3)
        _line(b, ring, [f(0, .20), f(0, .40)], r * .15, on=0)
    _put(b, 'inlay', np.maximum(m, ring))
    for x, z in ((-.68, .76), (.68, .76), (0, -.80)):
        q = _new(b)
        _dot(b, q, u(x, z), r * .045)
        _put(b, 'cut', q)


def nobody(b, c, r):
    """Eight-sided, red: nobody past here. Somebody has been past."""
    u = _in(c, r)
    o = [u(math.cos(math.pi * (k + .5) / 4), math.sin(math.pi * (k + .5) / 4)) for k in range(8)]
    d = b.inside(o)
    m = _new(b)
    _dot(b, m, u(0, .44), r * .13)
    _line(b, m, [u(0, .18), u(0, -.12)], r * .26), _line(b, m, [u(-.20, .20), u(-.30, -.14)], r * .09), _line(b, m, [u(.20, .20), u(.30, -.14)], r * .09)
    _line(b, m, [u(-.07, -.15), u(-.09, -.56)], r * .11), _line(b, m, [u(.07, -.15), u(.09, -.56)], r * .11)
    ring = np.clip(1 - np.abs(np.abs(d) - r * .10) / (r * .025), 0, 1) * (d > 0)
    t = L_(0, 2 * math.pi, 80)
    k = _new(b)
    _line(b, k, [u(.70 * math.cos(a), .70 * math.sin(a)) for a in t], r * .10), _line(b, k, [u(-.48, .50), u(.48, -.50)], r * .16, on=0), _line(b, m, [u(-.48, .50), u(.48, -.50)], r * .16, on=0), _line(b, k, [u(-.48, .50), u(.48, -.50)], r * .10)
    b.put('raised', np.clip((d > 0) * 1.0, 0, 1) * .9)
    b.put('inlay', np.maximum(np.maximum(m, k).astype(np.float32) / 255, ring))
    q = _new(b)
    for x, z in ((.30, .10), (.42, .22), (.22, -.24)):                 # shot at
        _dot(b, q, u(x, z), r * .055)
        for j in range(5):
            a = 2 * math.pi * j / 5 + x * 9
            _line(b, q, [u(x, z), u(x + .14 * math.cos(a), z + .14 * math.sin(a))], r * .025, r * .006)
    _put(b, 'cut', q)
    b.inlay *= 1 - q.astype(np.float32) / 255


def wired_in(b, xr, zr, seed=5):
    """The machine down each side and the skin between, its cables plugged straight into it (D64_FLESHTEK)."""
    rng, m, i = np.random.default_rng(seed), _new(b), _new(b)
    w = xr[1] - xr[0]
    for s in (1, -1):
        o = xr[0] if s > 0 else xr[1]
        P = [(o, zr[0])] + [(o + s * w * (.24 + .05 * (k % 2)), zr[0] + (zr[1] - zr[0]) * (k // 2 + (k % 2 == 0) * 0 + (1 if k % 2 else 0) * 0) / 5) for k in range(0)] + [(o + s * w * .26, zr[0]), (o + s * w * .26, zr[1]), (o, zr[1])]
        b.put('ground', b.fill(P))
        z = zr[0] + .05
        while z < zr[1] - .1:
            h = rng.choice([.10, .16, .24, .34])
            h = min(h, zr[1] - z - .02)
            a = w * rng.uniform(.10, .18)
            if rng.random() < .5:
                _poly(b, m, box(sorted((o + s * .03, o + s * a)), (z, z + h - .04))), _poly(b, m, box(sorted((o + s * (a + .05), o + s * w * .24)), (z, z + h - .04)))
                if h > .2:
                    _poly(b, m, box(sorted((o + s * .08, o + s * (a - .05))), (z + .06, z + h - .10)), 0)
            else:
                for q in np.arange(z, z + h - .03, .07):
                    _line(b, m, [(o + s * .05, q + .02), (o + s * w * .23, q + .02)], .038)
            z += h
        for k in range(5):                                            # what goes in, and what it does to the skin there
            z0 = zr[0] + (zr[1] - zr[0]) * (k + rng.uniform(.25, .75)) / 5
            z1 = z0 + rng.uniform(-.30, .30)
            e = o + s * w * rng.uniform(.34, .43)
            _line(b, m, S((o + s * w * .22, z0), (o + s * w * .29, z0), (e - s * .10, z0 + (z1 - z0) * .3), (e, z1)), .075, .055)
            _dot(b, m, (e, z1), .075), _dot(b, m, (e, z1), .032, 0)
            for j in range(7):
                a = 2 * math.pi * j / 7 + k
                _line(b, i, S((e + .09 * math.cos(a), z1 + .09 * math.sin(a)), (e + .17 * math.cos(a + .3), z1 + .17 * math.sin(a + .3)), (e + .26 * math.cos(a), z1 + .26 * math.sin(a))), .022, .006)
    b.ground *= 1 - m.astype(np.float32) / 255
    _put(b, 'raised', m), _put(b, 'inlay', i, .9)


# ---------------------------------------------------------------- the hidden church
def lancet(b, c, r, seed=7):
    """The window in the brick room behind its secret door: two pointed lights under one round arch, glass broken small and leaded up again in no order."""
    rng, u = np.random.default_rng(seed), _in(c, r)
    t = L_(0, math.pi, 50)
    arch = [u(-.80, -1.0)] + [u(-.80 * math.cos(a), .14 + .82 * math.sin(a)) for a in t] + [u(.80, -1.0)]
    d = b.inside(arch)
    rim = np.clip((r * .16 - d) * b.k + .5, 0, 1) * (d > 0)
    lights = np.zeros_like(d)
    for s in (1, -1):
        x0, x1 = .055, .60
        P = [u(s * x0, -.82)] + [u(s * x0, .10)] + spline([u(s * x0, .10), u(s * .13, .46), u(s * .30, .72)], 8).tolist() + spline([u(s * .30, .72), u(s * .52, .44), u(s * x1, .10)], 8).tolist() + [u(s * x1, -.82)]
        lights = np.maximum(lights, b.fill(P))
    n = 90
    q = np.c_[rng.uniform(-.7, .7, n), rng.uniform(-.9, .8, n)] * r + np.asarray(c)
    from scipy.spatial import cKDTree
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k
    dd = cKDTree(q).query(np.c_[(x + b.x0).ravel(), (y + b.z0).ravel()], k=2)[0]
    lead = np.clip((.016 - (dd[:, 1] - dd[:, 0]).reshape(b.h, b.w) * .5) * b.k + .5, 0, 1)
    glass = lights * (1 - lead)
    b.put('raised', np.maximum(rim, (d > 0) * (1 - lights)))
    b.put('ground', lights * lead)
    b.put('inlay', glass)
    m = _new(b)
    for k in range(13):                                                # the stones of the arch
        a = math.pi * k / 12
        _line(b, m, [u(-.80 * math.cos(a), .14 + .82 * math.sin(a)), u(-.64 * math.cos(a), .14 + .66 * math.sin(a))], r * .025)
    for z in (-.10, -.40, -.70):
        for s in (1, -1):
            _line(b, m, [u(s * .80, z), u(s * .64, z)], r * .025)
    _put(b, 'cut', m)


# ---------------------------------------------------------------- marks
def war_mark(b, c, r):
    """Painted behind the great face on its floor: three red wedges and two swept back for the horns."""
    rng, m, u = np.random.default_rng(8), _new(b), _in(c, r)
    for a, l, w in ((-90, 1.0, .22), (180 + 6, .98, .22), (-6, .98, .22)):
        f = _in(c, r, math.radians(a))
        _poly(b, m, [f(.26, -w), f(l, 0), f(.26, w)])
    for s in (1, -1):
        _poly(b, m, S(u(s * .16, .20), u(s * .52, .46), u(s * .94, .98)).tolist() + S(u(s * .94, .98), u(s * .62, .28), u(s * .20, .06)).tolist())
        _poly(b, m, C(u(s * .08, -.02), u(s * .20, .10), u(s * .30, -.05), u(s * .16, -.14)))
    a = m.astype(np.float32) / 255
    y, x = np.mgrid[0:b.h, 0:b.w].astype(np.float32)
    n = cv2.resize(rng.random((b.h // 26, b.w // 3)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    big = cv2.resize(rng.random((7, 7)).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    b.put('inlay', a * np.clip((n * .6 + big * .7 - .42) * 6, 0, 1))


def riddle(b, c, r):
    """What eleven of its levels are called."""
    m, u = _new(b), _in(c, r)
    P = S(u(-.40, .40), u(-.30, .78), u(.08, .92), u(.42, .66), u(.36, .28), u(.06, .06), u(.02, -.30))
    _line(b, m, P, np.interp(L_(0, 1, len(P)), [0, .15, .55, 1], [.10, .22, .24, .10]) * r)
    _line(b, m, S(u(-.40, .40), u(-.30, .24), u(-.20, .36)), r * .10, r * .04)
    e = C(u(-.30, -.68), u(0, -.52), u(.30, -.68), u(0, -.84))         # the dot is looking at you
    q = _new(b)
    _poly(b, q, e), _dot(b, q, u(0, -.68), r * .125, 0), _dot(b, q, u(0, -.68), r * .055)
    lay(b, np.maximum(m, q), 'raised', None)
    a = np.maximum(m, q)
    g = cv2.dilate(a, np.ones((int(.12 * r * b.k) | 1,) * 2, np.uint8))
    b.put('ground', np.clip(g.astype(np.float32) - a, 0, 255) / 255)


def torn_edge(b, xr, z, tall, seed=6):
    """The bottom of its banners: threads and long tears, a border that gives up."""
    rng, m = np.random.default_rng(seed), _new(b)
    P, x = [(xr[0], z + tall)], xr[0]
    while x < xr[1]:
        P += [(x, z + tall * rng.uniform(.0, .30)), (min(xr[1], x + .04), z + tall * rng.uniform(.30, .72))]
        x += rng.uniform(.09, .26)
    P += [(xr[1], z + tall * .4), (xr[1], z + tall)]
    _poly(b, m, P)
    for _ in range(26):
        x = rng.uniform(*xr)
        _line(b, m, S((x, z + tall * .5), (x + rng.uniform(-.05, .05), z + tall * .22), (x + rng.uniform(-.09, .09), z - tall * rng.uniform(-.1, .08))), .024, .010)
    a = m.astype(np.float32) / 255
    b.put('raised', a * .55), b.put('ground', (1 - a) * b.fill(box(xr, (z - tall * .1, z + tall))))
    d = b.inside(box(xr, (z - tall * 2, z + tall)))
    b.put('inlay', np.clip(1 - np.abs(d - .20) / .045, 0, 1) * (a > .5)), b.put('inlay', np.clip(1 - np.abs(d - .32) / .018, 0, 1) * (a > .5))


def blocks(b, zone, seed=2):
    """Its forge walls: cut blocks that have shifted, the melt between them."""
    rng = np.random.default_rng(seed)
    x0, z0 = np.min(zone, 0)
    x1, z1 = np.max(zone, 0)
    rows, z = [], z0
    while z < z1:
        h = rng.uniform(.52, .78)
        x, row = x0 - rng.uniform(0, .6), []
        while x < x1:
            w = rng.uniform(.70, 1.35)
            row.append((x, w))
            x += w
        rows.append((z, h, row))
        z += h
    J = lambda x, z: np.array([x, z]) + .16 * np.array([math.sin(2.7 * x + 4.1 * z), math.sin(3.3 * x - 2.9 * z + 1)])
    m = _new(b)
    for z, h, row in rows:
        for x, w in row:
            g = .038
            P = [J(x + g, z + g), J(x + w / 2, z + g), J(x + w - g, z + g), J(x + w - g, z + h - g), J(x + w / 2, z + h - g), J(x + g, z + h - g)]
            _poly(b, m, P)
    t = (b.inside(zone) > 0)
    a = m.astype(np.float32) / 255 * t
    b.put('raised', a), b.put('inlay', (1 - a) * t)
    l = _new(b)
    for _ in range(14):
        p, q = np.array([rng.uniform(x0, x1), rng.uniform(z0, z1)]), rng.uniform(0, 6)
        P = [p]
        for k in range(4):
            q += rng.uniform(-.7, .7)
            P.append(P[-1] + .13 * np.array([math.cos(q), math.sin(q)]))
        _line(b, l, P, .035, .008)
    b.put('cut', l.astype(np.float32) / 255 * a)


_f = dict(proud='own')
W = (-1.8, 1.8)
Z = box(W, W)
INK = (.030, .014, .006)
_l = lambda c, **k: dict(paint=True, gold=c, proud='own', **k)
# name: (how it is drawn, what on, blood thrown at it 0..1, how it is cut)
SHEET = dict(crowd=(lambda b: crowd(b, Z), 'scorched_head', 0, _f), tendrils=(lambda b: tendrils(b, Z), 'ember_flesh', 0, dict(proud=(.30, .085, .030), polish=.35, stand=.09)), hides=(lambda b: hides(b, W, (-1.25, 1.25), open_=1), 'gut_tan', 0, _l((.26, .008, .008), polish=.75)),
             eye_lock=(lambda b: eye_lock(b, (0, 0), 1.65), 'gut_tan', 0, _l((.95, .03, .02))), slime_sign=(lambda b: slime_sign(b, (0, 0), 1.75), 'warning_yellow', 0, _l(INK)), nobody=(lambda b: nobody(b, (0, 0), 1.75), 'red_banner', 0, _l((.62, .56, .50), polish=.0)),
             wired_in=(lambda b: wired_in(b, W, W), 'gut_tan', 0, dict(proud=(.12, .15, .20), polish=1.0, paint=True, gold=(.30, .02, .02))), lancet=(lambda b: lancet(b, (0, 0), 1.75), 'face_granite', 0, dict(gold=(.03, .26, .55), wake=(.05, .42, .75), power=.8, proud='own', paint=True)), war_mark=(lambda b: war_mark(b, (0, 0), 1.75), 'face_granite', 0, _l((.40, .010, .008))), riddle=(lambda b: riddle(b, (0, 0), 1.75), 'face_granite', 0, _f),
             torn_edge=(lambda b: torn_edge(b, W, -1.5, 3.0), 'blue_banner', 0, _l((.42, .25, .05), polish=.0)), blocks=(lambda b: blocks(b, Z), 'face_granite', 0, dict(gold=(.85, .10, .006), wake=(1.0, .28, .02), power=1.0, proud='own', paint=True)))
