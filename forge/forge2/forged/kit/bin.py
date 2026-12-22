"""The parts bin: gun parts at the forge's own quality, by name and size, so a new weapon is mostly choosing and placing.

    from forge2.forged.kit import bin as B
    parts['barrel'] = B.join([B.barrel(25, .72, bore=.45), B.at(B.sight('hood'), (24, 0, .7))])
    parts['screws'] = B.join([B.at(B.screw(.35), (3, -.9, 0)), ...])

Every piece is (verts, tris, bend) in cm. It is made in its own place: lengths run along +x from 0, up is +z, and a flat piece (a screw, a rivet)
looks along -y, to the gun's right side. `at` moves it, turns it (degrees about x, then y, then z) and mirrors it. `both` puts one on each side.
The cutters (fins, vents, knurl, slots) work on a Vol you are making yourself.

    python -m forge2.forged.kit.bin <out folder>      one of everything on a sheet (then the studio line in forge2/forged/samples.py)"""
import math

import numpy as np

from .solids import Vol, join, spline, turned  # noqa: F401  (join, spline and turned are part of the bin)

ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
RING = lambda n, r, turn=0.0: [(r * math.sin(2 * math.pi * k / n + math.radians(turn)), r * math.cos(2 * math.pi * k / n + math.radians(turn))) for k in range(n)]


# ================================================================ placing
def at(part, to=(0, 0, 0), turn=(0, 0, 0), mirror=False, scale=1.0):
    v, f, c = part
    v = np.asarray(v, float) * scale
    if mirror:
        v, f = v * (1, -1, 1), f[:, ::-1]
    for k, a in enumerate(turn):
        if a:
            s, q = math.sin(math.radians(a)), math.cos(math.radians(a))
            i, j = (k + 1) % 3, (k + 2) % 3
            w = v.copy()
            w[:, i], w[:, j] = v[:, i] * q - v[:, j] * s, v[:, i] * s + v[:, j] * q
            v = w
    return (v + np.asarray(to, float)).astype(np.float32), np.ascontiguousarray(f), c


def both(part, to, turn=(0, 0, 0)):
    """The same piece on the right side at `to`, and on the left across from it."""
    a = at(part, to, turn)
    return join([a, at(a, mirror=True)])


def _round(L, R, vox, pad=.12, x0=0.0):
    return Vol((x0 - pad, L + pad), (-R - pad, R + pad), (-R - pad, R + pad), vox)


def _tube(v, r0, r1, x0, x1, e=0.0, y=0.0, z=0.0):
    """Between two radii: a groove when it is cut, a ring when it is added."""
    return v.meet(v.rodx(y, z, r1, x0, x1, e), np.broadcast_to(np.hypot(v.Y - np.float32(y), v.Z - np.float32(z)) - np.float32(r0), v.F.shape), e)


# ================================================================ cutters and dressings for a Vol of your own
def fins(v, x0, x1, n, depth, r, thick=.45, y=0.0, z=0.0):
    """n cooling fins between x0 and x1: grooves `depth` deep into a bar of radius r. thick: how much of each step is fin."""
    p = (x1 - x0) / n
    for i in range(n):
        v.cut(_tube(v, r - depth, r + 9, x0 + p * (i + thick / 2), x0 + p * (i + 1 - thick / 2), 0, y, z), r=.02)
    return v


def knurl(v, x0, x1, r, n=28, deep=.035, twist=.9, y=0.0, z=0.0):
    """Diamond knurling round a bar along x."""
    for s in (1, -1):
        for k in range(n):
            a = 2 * math.pi * k / n
            P = [(x0 + (x1 - x0) * t, y + r * math.sin(a + s * twist * (x1 - x0) * t / r), z + r * math.cos(a + s * twist * (x1 - x0) * t / r)) for t in np.linspace(0, 1, max(3, int(4 * twist * (x1 - x0) / r) + 2))]
            for p, q in zip(P, P[1:]):
                v.cut(v.capsule(p, q, deep))
    return v


def flutes(v, x0, x1, r, n=6, w=.18, turn=0.0, y=0.0, z=0.0):
    """Long grooves along a bar."""
    for a, b in RING(n, r + w * .35, turn):
        v.cut(v.capsule((x0, y + a, z + b), (x1, y + a, z + b), w), r=.02)
    return v


def vents(v, x0, x1, n, z=0.0, tall=.5, wide=.22, lean=0.0, deep=9.0):
    """A row of slots right through, seen from the side. lean: degrees they slope."""
    t = math.tan(math.radians(lean)) * tall / 2
    for x in np.linspace(x0, x1, n):
        v.cut(v.plate([(x - t, z - tall / 2), (x + t, z + tall / 2)], deep, r=0, width=wide), r=.025)
    return v


def slots(v, x0, x1, n, z0, z1, wide=.09, deep=.10, half=None, lean=0.0):
    """Finger grooves on both faces, as on a slide or a bolt. half: how far out the face is."""
    t = math.tan(math.radians(lean)) * (z1 - z0) / 2
    for x in np.linspace(x0, x1, n):
        for s in (1, -1):
            v.cut(v.plate([(x - t, z0), (x + t, z1)], deep, r=0, width=wide, y=s * half), r=.02)
    return v


# ================================================================ barrels and what goes round them
def barrel(length, r, bore=.45, steps=(), sides=0, crown='round', rifling=6, vox=.022):
    """steps: [(x, radius), ...] a profile, straight between its points (two points at nearly one x make a shoulder). sides=8: an eight-sided one.
    crown: round, target (sunk) or plain."""
    P = sorted([(0.0, r)] + [tuple(p) for p in steps]) if steps else [(0.0, r), (length, r)]
    px, pr = np.array(P, float).T
    v = _round(length, pr.max(), vox)
    rr = np.interp(v.x, px, pr).astype(np.float32)[:, None, None]
    if sides:
        d = np.full(v.F.shape[1:], -9, np.float32)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            d = np.maximum(d, v.Y[0] * math.sin(a) + v.Z[0] * math.cos(a))
        bar = np.broadcast_to(rr - d[None], v.F.shape)
    else:
        bar = np.broadcast_to(rr - np.hypot(v.Y, v.Z), v.F.shape)
    v.add(v.meet(bar, np.minimum(v.X, length - v.X), .05 if crown != 'plain' else .02))
    v.cut(v.rodx(0, 0, bore, -1, length + 1), r=.03)
    n = min(3.2, length * .4)
    for k in range(rifling):
        a = 2 * math.pi * k / rifling
        q = [(length - n + n * t * 1.05, bore * math.cos(a + .9 * t), bore * math.sin(a + .9 * t)) for t in np.linspace(0, 1, 5)]
        for a_, b_ in zip(q, q[1:]):
            v.cut(v.capsule(a_, b_, bore * .10))
    if crown == 'target':
        v.cut(v.rodx(0, 0, (bore + pr[-1]) / 2 + .02, length - .09, length + 1), r=.02)
    elif rifling:
        v.cut(v.rodx(0, 0, bore * 1.16, length - .22, length + 1), r=.04)
    return v.mesh()


def jacket(length, r, wall=.12, rows=6, hole=.30, pitch=1.05, long=1.0, ends=.7, vox=.026):
    """A pierced cooling jacket. long: how many times longer than wide its holes are."""
    v = _round(length, r, vox)
    v.add(v.rodx(0, 0, r, 0, length, .05)).cut(v.rodx(0, 0, r - wall, -1, length + 1), r=.03)
    n = max(1, int((length - 2 * ends) / pitch))
    for k in range(rows):
        a = 2 * math.pi * k / rows
        for i in range(n):
            x = ends + (length - 2 * ends) * (i + .5) / n + (pitch / 2 if k % 2 and n > 2 and i < n - 1 else 0)
            h = hole * (long - 1)
            y, z = r * math.sin(a), r * math.cos(a)
            d = np.minimum(hole - np.hypot(np.maximum(np.abs(v.X - np.float32(x)) - h, 0), v.Y * math.cos(a) - v.Z * math.sin(a)), v.Y * math.sin(a) + v.Z * math.cos(a))
            v.cut(np.broadcast_to(d, v.F.shape), r=.02)
    return v.mesh()


def muzzle(kind='birdcage', r=.95, bore=.45, length=3.2, vox=.02):
    """nut, birdcage, brake (side ports), cone, comp (slots on top), choke."""
    v = _round(length, r * (1.35 if kind == 'cone' else 1.0), vox)
    if kind == 'cone':
        v.add(v.rodx(0, 0, lambda x: r * (.72 + .60 * ss(.8, length, x)), 0, length, .05)).cut(v.rodx(0, 0, lambda x: bore + (r * .95 - bore * .4) * ss(length * .35, length, x), -1, length + 1), r=.04)
    else:
        v.add(v.rodx(0, 0, r, 0, length, .07)).cut(v.rodx(0, 0, bore, -1, length + 1), r=.05)
    if kind == 'nut':
        knurl(v, length * .2, length * .8, r)
        for x in (length * .14, length * .86):
            v.cut(_tube(v, r - .06, r + 1, x - .05, x + .05), r=.01)
    if kind == 'birdcage':
        v.cut(v.rodx(0, 0, r * .72, length * .28, length + 1), r=.03)
        for y, z in RING(6, r, 30):
            v.cut(v.capsule((length * .40, y, z), (length * .84, y, z), r * .24), r=.03)
        v.cut(_tube(v, r - .09, r + 1, length * .16, length * .24), r=.02)
    if kind == 'brake':
        for i in range(3):
            x = length * (.36 + .22 * i)
            v.cut(v.box((x - length * .065, x + length * .065), (-9, 9), (-r * .50, r * .50)), r=.03)
        v.cut(_tube(v, r - .08, r + 1, length * .14, length * .20), r=.02)
    if kind == 'comp':
        for i in range(4):
            x = length * (.28 + .17 * i)
            v.cut(v.box((x - length * .045, x + length * .045), (-r * .62, r * .62), (r * .25, 9)), r=.03)
    if kind == 'choke':
        v.add(v.rodx(0, 0, r, length * .55, length, .1))
        for x in np.linspace(length * .1, length * .42, 5):
            v.cut(_tube(v, r - .07, r + 1, x - .035, x + .035), r=.015)
    return v.mesh()


def cylinder(n=6, r=2.1, length=3.9, chamber=.58, at_r=None, throat=.80, fluted=True, vox=.022):
    """A revolver's: chambers at `at_r` from its axis, the first at the top, flutes between them, stop notches, ratchet, crane collar.
    x = 0 is its back, where the rims lie."""
    q = at_r or (r - chamber - .22)
    v = _round(length + .25, r, vox, x0=-.3)
    v.add(v.rodx(0, 0, lambda x: r - .10 * ss(length * .82, length, x), 0, length, .10))
    for k, (y, z) in enumerate(RING(n, 1.0)):
        a = 2 * math.pi * (k + .5) / n
        if fluted:                                            # as deep as it can go with a millimetre left to the chambers
            fr = max(.35, math.sin(math.pi / n) * r * .72)
            gap = 2 * q * math.sin(math.pi / n) / 2
            c = max(r + fr * .35, math.hypot(q * math.cos(math.pi / n) + math.sqrt(max(0, (fr + chamber + .10) ** 2 - gap ** 2)), 0))
            v.cut(v.capsule((length * .50, c * math.sin(a), c * math.cos(a)), (length * 1.4, c * math.sin(a), c * math.cos(a)), fr), r=.04)
        v.cut(v.rodx(q * y, q * z, lambda x: chamber * (1 - (1 - throat) * ss(length * .68, length * .74, x)), -1, length + 1), r=.03)
        a = 2 * math.pi * k / n + math.pi / n * .6
        s = np.maximum(np.abs(v.X - np.float32(length * .17)), np.abs(v.Y * math.cos(a) - v.Z * math.sin(a)))
        v.cut(np.broadcast_to(np.minimum(np.minimum(.12 - s, np.hypot(v.Y, v.Z) - (r - .10)), v.Y * math.sin(a) + v.Z * math.cos(a)), v.F.shape), r=.01)
    v.add(v.rodx(0, 0, r * .29, length - .1, length + .15, .04)).add(v.rodx(0, 0, r * .30, -.20, .1, .04)).cut(v.rodx(0, 0, r * .14, -1, length + 1), r=.03)
    for y, z in RING(n, r * .30, 20):
        v.cut(v.capsule((-.30, y, z), (-.05, y, z), r * .06))
    return v.mesh()


# ================================================================ sights
def sight(kind='blade', tall=.75, vox=.016):
    """blade, ramp, hood (a blade in a ring), post (between two ears), notch (rear), ring (rear, look through it), ladder (rear, on a leaf)."""
    if kind in ('blade', 'ramp', 'hood', 'post'):
        v = Vol((-.9, 2.4), (-.75, .75), (-.35, tall * 1.9), vox)
        v.add(v.box((-.65 if kind == 'ramp' else 0, 1.5), (-.30, .30), (-.25, .10), .05))
        if kind == 'ramp':
            v.add(v.plate([(-.6, 0), (1.05, tall * .92), (1.30, tall * .92), (1.42, 0)], .15, r=.03), r=.05)
            for i in range(9):
                t = (i + 1) / 10
                v.cut(v.capsule((-.6 + 1.65 * t, -.4, tall * .92 * t + .015), (-.6 + 1.65 * t, .4, tall * .92 * t + .015), .022))
        else:
            v.add(v.plate(spline([(.25, 0), (.55, tall * .72), (.80, tall), (1.0, tall), (1.12, tall * .7), (1.2, 0)], 8), .085 if kind != 'post' else .07, r=.025), r=.05)
        if kind == 'hood':
            c, R = tall * .78, tall * .72
            v.add(_tube(v, R - .10, R, .30, 1.25, .03, 0, c), r=.03)
            v.cut(v.box((-9, 9), (-.16, .16), (c + R * .7, 9)), r=.02)
        if kind == 'post':
            for s in (1, -1):
                v.add(v.plate(spline([(.1, 0), (.35, tall * .9), (.62, tall * 1.18), (.95, tall * 1.18), (1.15, tall * .85), (1.35, 0)], 8), .055, r=.02, y=s * .36), r=.04)
        return v.mesh()
    v = Vol((-.4, 3.6 if kind == 'ladder' else 1.6), (-1.0, 1.0), (-.3, tall * 1.7), vox)
    if kind == 'notch':
        v.add(v.box((0, 1.2), (-.42, .42), (-.2, .16), .05)).add(v.plate([(0, 0), (.05, tall), (.24, tall), (.62, .1)], .62, r=.04), r=.05)
        v.cut(v.box((-9, 9), (-.085, .085), (tall * .62, 9)), r=.015)
    elif kind == 'ring':
        c = tall * .85
        v.add(v.box((0, 1.1), (-.42, .42), (-.2, .16), .05)).add(v.rodx(0, c, .46, .30, .62, .05), r=.05).add(v.box((.32, .60), (-.24, .24), (0, c), .03), r=.05)
        v.cut(v.rodx(0, c, .19, -1, 9), r=.05).cut(v.rodx(0, c, .34, -1, .38), r=.03)
        for s in (1, -1):
            v.add(v.plate(spline([(.05, 0), (.25, c + .2), (.5, c + .5), (.8, c + .2), (1.05, 0)], 8), .05, r=.02, y=s * .68), r=.03)
        v.add(v.box((.05, 1.05), (-.72, .72), (-.18, .10), .04))
    else:                                                     # ladder
        v.add(v.box((0, 3.3), (-.45, .45), (-.2, .10), .04)).add(v.plate([(.15, .08), (.15, .30), (3.1, .42), (3.1, .12)], .36, r=.03), r=.02)
        v.cut(v.box((.6, 2.7), (-.20, .20), (.02, 9)), r=.02).add(v.box((1.5, 2.0), (-.52, .52), (.10, .56), .05)).add(v.box((2.92, 3.14), (-.42, .42), (.2, tall), .03))
        v.cut(v.box((2.7, 9), (-.075, .075), (tall * .68, 9)), r=.012)
        for i in range(12):
            v.cut(v.capsule((.7 + i * .17, -.40, .50), (.7 + i * .17, -.24, .50), .02))
    return v.mesh()


# ================================================================ small things
def screw(r=.3, kind='slot', turn=20.0, vox=None):
    """slot, cross, hex, torx, pin (domed), rivet, spanner (two holes). Its face looks to -y and stands .1 of its size out; turn: how the slot lies."""
    vox = vox or max(.010, r / 26)
    v = Vol((-r * 1.25, r * 1.25), (-r * .75, r * .75), (-r * 1.25, r * 1.25), vox)
    if kind in ('pin', 'rivet'):
        dome = r * (1.25 if kind == 'pin' else 1.05)
        d = dome - np.sqrt(v.X ** 2 + (v.Y - np.float32(dome - r * (.18 if kind == 'pin' else .50))) ** 2 + v.Z ** 2)
        v.add(v.meet(np.broadcast_to(d, v.F.shape), v.rody(0, 0, r, -9, r * .6, .02), .02))
        return v.mesh()
    v.add(v.rody(0, 0, r, -r * .30, r * .6, r * .16))
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    a, b = v.X * c + v.Z * s, -v.X * s + v.Z * c
    top = v.Y + np.float32(r * .05)                           # how far below the face: cut only what lies outside this
    cut = lambda d: v.cut(np.broadcast_to(np.minimum(d, -top), v.F.shape), r=vox)
    if kind == 'slot':
        cut(r * .11 - np.abs(b))
    elif kind == 'cross':
        cut(np.maximum(np.minimum(r * .13 - np.abs(b), r * .62 - np.abs(a)), np.minimum(r * .13 - np.abs(a), r * .62 - np.abs(b))))
    elif kind in ('hex', 'torx'):
        d = np.full(np.broadcast_shapes(a.shape, b.shape), -9, np.float32)
        for k in range(3):
            t = math.pi * k / 3
            w = np.abs(a * math.cos(t) + b * math.sin(t))
            d = np.maximum(d, w) if kind == 'hex' else np.maximum(d, np.minimum(r * .60 - np.abs(-a * math.sin(t) + b * math.cos(t)), r * .17 - w))
        cut(r * .50 - d if kind == 'hex' else d)
    elif kind == 'spanner':
        cut(np.maximum(r * .16 - np.hypot(a - r * .5, b), r * .16 - np.hypot(a + r * .5, b)))
    return v.mesh()


def trigger(kind='curved', tall=2.9, wide=.30, vox=.018):
    """curved, straight, blade (thin, long), shoe (wide, grooved). Its pivot is at 0, 0, 0 and it hangs down."""
    P = dict(curved=[(.25, .25), (.02, -.15 * tall), (-.14, -.42 * tall), (-.10, -.68 * tall), (.16, -.93 * tall)], straight=[(.2, .25), (.10, -.35 * tall), (.05, -.7 * tall), (.10, -.95 * tall)],
             blade=[(.2, .25), (-.05, -.25 * tall), (-.15, -.55 * tall), (.05, -.82 * tall), (.35, -.98 * tall)], shoe=[(.25, .25), (0, -.2 * tall), (-.12, -.5 * tall), (.0, -.78 * tall), (.2, -.95 * tall)])[kind]
    s = spline(P, 10)
    w = np.interp(np.linspace(0, 1, len(s)), [0, .3, 1], [.60, .40, .26] if kind != 'blade' else [.5, .26, .18])
    h = wide * (1.6 if kind == 'shoe' else 1)
    v = Vol((s[:, 0].min() - .5, s[:, 0].max() + .5), (-h - .1, h + .1), (s[:, 1].min() - .3, .8), vox)
    v.add(v.plate(s, v.map(lambda x, z: h * (.62 + .38 * ss(-.05 * tall, -.4 * tall, z))), r=.10, width=w)).add(v.rody(0, 0, .42, -h * .62, h * .62, .06), r=.05)
    if kind == 'shoe':
        for y in np.linspace(-h * .7, h * .7, 7):
            for a, b in zip(s[8:-4:4], s[12:-4:4]):
                v.cut(v.capsule((a[0] + .22, y, a[1]), (b[0] + .22, y, b[1]), .035))
    return v.mesh()


def guard(outline, half=.42, thick=.30, vox=.022):
    """A trigger guard: a bow along a line of points (x, z)."""
    s = spline(outline, 12)
    v = Vol((s[:, 0].min() - thick, s[:, 0].max() + thick), (-half - .1, half + .1), (s[:, 1].min() - thick, s[:, 1].max() + thick), vox)
    return v.add(v.plate(s, half, r=min(.10, thick * .4), width=thick)).mesh()


def hammer(kind='spur', tall=2.2, half=.32, vox=.018):
    """spur, ring, bobbed. Its pivot is at 0, 0, 0 and it stands up, falling to +x."""
    v = Vol((-1.8, 1.0), (-half * 1.5 - .1, half * 1.5 + .1), (-.7, tall + .6), vox)
    v.add(v.plate(spline([(-.45, 0), (-.35, tall * .5), (-.18, tall * .82), (.15, tall), (.42, tall * .95), (.45, tall * .55), (.42, 0)], 8), half, r=.06)).add(v.rody(0, 0, .55, -half, half, .06), r=.05)
    if kind == 'spur':
        P = spline([(-.1, tall * .82), (-.62, tall * .88), (-1.05, tall * 1.02), (-1.42, tall * 1.20)], 8)
        v.add(v.plate(P, half * 1.35, r=.07, width=np.linspace(.42, .20, len(P))), r=.08)
        for i in range(6):
            q = P[int(len(P) * (.50 + .08 * i))]
            v.cut(v.capsule((q[0] - .05, -1, q[1] + .16 - .01 * i), (q[0] - .05, 1, q[1] + .16 - .01 * i), .030))
    if kind == 'ring':
        v.add(v.rody(-.42, tall * .93, .52, -half, half, .06), r=.08).cut(v.rody(-.42, tall * .93, .26, -9, 9), r=.05)
        for a in np.linspace(100, 220, 9):
            x, z = -.42 + .54 * math.cos(math.radians(a)), tall * .93 + .54 * math.sin(math.radians(a))
            v.cut(v.capsule((x, -1, z), (x, 1, z), .028))
    v.cut(v.rody(0, 0, .16, -9, 9), r=.02)
    return v.mesh()


def spring(r=.45, wire=.07, turns=9, length=3.0, n=26, m=10):
    """A coil along x."""
    t = np.linspace(0, turns * 2 * math.pi, int(turns * n))
    c = np.c_[np.linspace(0, length, len(t)), np.sin(t) * r, np.cos(t) * r]
    return tube(c, wire, m)


def tube(path, r, m=12, close=False):
    """A round bar or wire along any line of points (n, 3); r may be a number a point."""
    P = np.asarray(path, float)
    T = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if close else np.gradient(P, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
    N = np.empty_like(T)
    u = np.cross(T[0], (0, 0, 1.0) if abs(T[0][2]) < .9 else (1.0, 0, 0))
    for i in range(len(P)):                                   # carried along the line, so it does not twist
        u = u - T[i] * (u @ T[i])
        u /= max(np.linalg.norm(u), 1e-9)
        N[i] = u
    B_ = np.cross(T, N)
    th = np.linspace(0, 2 * math.pi, m, endpoint=False)
    R = np.broadcast_to(np.asarray(r, float), len(P))
    v = (P[:, None] + (N[:, None] * np.cos(th)[None, :, None] + B_[:, None] * np.sin(th)[None, :, None]) * R[:, None, None]).reshape(-1, 3)
    k = len(P) if close else len(P) - 1
    i, j = np.arange(k)[:, None], np.arange(m)[None]
    a, b = (i * m + j), (i * m + (j + 1) % m)
    c, d = (((i + 1) % len(P)) * m + (j + 1) % m), (((i + 1) % len(P)) * m + j)
    q = np.stack([a, b, c, d], -1).reshape(-1, 4)
    f = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    if not close:
        n = len(v)
        v = np.vstack([v, P[0], P[-1]])
        e = np.arange(m)
        f = np.vstack([f, np.c_[np.full(m, n), (e + 1) % m, e], np.c_[np.full(m, n + 1), (len(P) - 1) * m + e, (len(P) - 1) * m + (e + 1) % m]])
    x = v[f]
    if np.einsum('ij,ij->i', x[:, 0], np.cross(x[:, 1], x[:, 2])).sum() < 0:      # its volume, signed: right for any shape that is shut
        f = f[:, ::-1]
    return v.astype(np.float32), np.ascontiguousarray(f.astype(np.int32)), np.zeros(len(v), np.float32)


def ring(r=.9, wire=.11, tall=None):
    """A loop of wire in the x-z plane; tall: longer than it is wide."""
    t = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    return tube(np.c_[r * np.cos(t), 0 * t, (tall or r) * np.sin(t)], wire, 12, close=True)


def chain(path, link=.62, wire=.085):
    """Links along a line of points, each turned a quarter from the last."""
    P = np.asarray(path, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    step = link - wire * 2.1
    n = max(1, int(L[-1] / step))
    out = []
    t = np.linspace(0, 2 * math.pi, 28, endpoint=False)
    for i in range(n):
        s = np.array([[np.interp(q, L, P[:, k]) for k in range(3)] for q in ((i + .5) * step - .05, (i + .5) * step + .05)])
        c, u = s.mean(0), s[1] - s[0]
        u /= np.linalg.norm(u)
        a = np.cross(u, (0, 1.0, 0) if abs(u[1]) < .9 else (1.0, 0, 0))
        a /= np.linalg.norm(a)
        w = a if i % 2 else np.cross(u, a)
        e = link / 2 - wire
        flat = np.sign(np.cos(t)) * np.minimum(np.abs(np.cos(t)) * 1.15, 1)
        out.append(tube(c + np.outer(flat * e, u) + np.outer(np.sin(t) * link * .30, w), wire, 10, close=True))
    return join(out)


def strap(path, wide=2.2, thick=.22, across=(0, 1, 0), stitch=True, vox=None):
    """A flat strap along a line of points; `across` is the way its width lies. Returns (strap, stitches)."""
    P = spline(path, 12)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    A = np.asarray(across, float) - T * (T @ np.asarray(across, float))[:, None]
    A /= np.linalg.norm(A, axis=1)[:, None]
    U = np.cross(T, A)
    e = thick * .42
    sec = np.array([(wide / 2 - e, -thick / 2), (wide / 2 - e * .3, -thick * .38), (wide / 2, 0), (wide / 2 - e * .3, thick * .38), (wide / 2 - e, thick / 2)])
    sec = np.vstack([sec, -sec])
    v = (P[:, None] + A[:, None] * sec[None, :, :1] + U[:, None] * sec[None, :, 1:]).reshape(-1, 3)
    m, k = len(sec), len(P)
    i, j = np.arange(k - 1)[:, None], np.arange(m)[None]
    q = np.stack([i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j], -1).reshape(-1, 4)
    cap = np.array([(0, a, a + 1) for a in range(1, m - 1)])
    f = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]], cap[:, ::-1], cap + (k - 1) * m])
    x = v[f]
    if np.einsum('ij,ij->i', x[:, 0], np.cross(x[:, 1], x[:, 2])).sum() < 0:
        f = f[:, ::-1]
    bend = np.tile(np.where(np.abs(sec[:, 0]) > wide / 2 - e * .5, .6, 0), k)
    body = v.astype(np.float32), np.ascontiguousarray(f.astype(np.int32)), bend.astype(np.float32)
    if not stitch:
        return body, None
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    out = []
    for s in (1, -1):
        for d in np.arange(.25, L[-1] - .25, .42):
            g = [np.array([np.interp(t, L, Q[:, c]) for c in range(3)]) for t in (d, d + .26) for Q in (P + A * s * (wide / 2 - .28) + U * (thick / 2), U)]
            a, b, u = g[0], g[2], g[1]
            out.append(tube([a - u * .05, a + u * .02 + (b - a) * .2, a + u * .02 + (b - a) * .8, b - u * .05], .035, 6))
    return body, join(out)


def buckle(wide=2.2, wire=.14):
    """A square buckle in the x-y plane, for a strap that runs along x, and its tongue."""
    w, l = wide / 2 + wire * 1.4, .95
    c = [(-l, -w), (l, -w), (l, w), (-l, w)]
    P = []
    for k, (x, y) in enumerate(c):
        a0 = math.radians((180, 270, 0, 90)[k])
        for t in np.linspace(0, math.pi / 2, 6):
            P.append((x * .8 + .19 * math.cos(a0 + t), y + (-1 if y > 0 else 1) * .19 + .19 * math.sin(a0 + t), 0))
    return join([tube(np.array(P), wire, 12, close=True), tube([(-.72, 0, .02), (-.2, 0, .17), (.5, 0, .19), (.98, 0, .12)], [.12, .11, .10, .06], 10), tube([(-.76, -w, 0), (-.76, w, 0)], wire * .8, 10)])


# ================================================================ feeding it
def magazine(long=14.0, deep=3.2, half=1.05, curve=0.0, ribs=2, base=True, windows=0, vox=.030):
    """A box magazine that hangs down from 0: deep along x, `curve` degrees of banana forward over its length. ribs: pressed grooves a side."""
    if curve:
        R = long / math.radians(curve)
        P = [(R - R * math.cos(t) + 0, -R * math.sin(t)) for t in np.linspace(-.02, math.radians(curve), 24)]
    else:
        P = [(0, .15), (0, -long)]
    Q = np.array(P)
    v = Vol((Q[:, 0].min() - deep / 2 - .5, Q[:, 0].max() + deep / 2 + .6), (-half - .35, half + .35), (Q[:, 1].min() - .8, .8), vox)
    T = np.gradient(Q, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.c_[-T[:, 1], T[:, 0]]
    body = np.vstack([Q + N * deep / 2, (Q - N * deep / 2)[::-1]])
    v.add(v.plate(body, half, r=.10))
    for i in range(ribs):
        o = (i - (ribs - 1) / 2) * deep * .62 / max(1, ribs - 1) if ribs > 1 else 0
        L = Q[2 if curve else 0:-1 if curve else None] + N[2 if curve else 0:-1 if curve else None] * o
        if not curve:
            L = np.array([(o, -long * .16), (o, -long * .93)])
        for s in (1, -1):
            v.cut(v.plate(L, .075, r=.03, width=.26, y=s * half), r=.03)
    for i in range(windows):
        k = Q[int(len(Q) * (.3 + .6 * i / max(1, windows - 1)))] if curve else np.array((0, -long * (.3 + .6 * i / max(1, windows - 1))))
        v.cut(v.rody(k[0], k[1], .17, -9, 9), r=.02)
    v.cut(v.box((-deep * .40, deep * .40), (-half * .62, half * .62), (-.55, 9)), r=.03)                      # the mouth
    if base:
        e = Q[-1]
        a = math.degrees(math.atan2(T[-1][0], -T[-1][1]))
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        B4 = [(x * c - z * s * -1 * -1, x * s * -1 * -1 + z * c) for x, z in ((-deep / 2 - .22, -.34), (deep / 2 + .30, -.34), (deep / 2 + .30, .10), (-deep / 2 - .22, .10))]
        v.add(v.plate([(e[0] + x, e[1] + z) for x, z in B4], half + .14, r=.07), r=.03)
    return v.mesh()


def drum(r=5.2, thick=4.4, ribs=8, vox=.040):
    """A round drum lying across the gun: its axis is along x, its middle at 0, its throat goes up."""
    v = Vol((-thick / 2 - .3, thick / 2 + .3), (-r - .2, r + .2), (-r - .2, r + 1.6), vox)
    v.add(v.rodx(0, 0, r, -thick / 2, thick / 2, .35)).add(v.box((-thick / 2 + .35, thick / 2 - .35), (-1.35, 1.35), (0, r + 1.3), .12), r=.2)
    for s in (1, -1):
        for y, z in RING(ribs, 1.0, 180 / ribs):
            v.cut(v.capsule((s * thick / 2, y * r * .34, z * r * .34), (s * thick / 2, y * r * .80, z * r * .80), .20), r=.06)
        v.add(v.rodx(0, 0, r * .20, *sorted((s * (thick / 2 - .2), s * (thick / 2 + .16))), .07), r=.05)
    return v.mesh()


def pan(r=8.2, tall=3.2, ribs=26, vox=.055):
    """A flat pan that sits on top (a Lewis's): its axis is up, 0 is its underside."""
    v = Vol((-r - .2, r + .2), (-r - .2, r + .2), (-.2, tall + .5), vox)
    q = np.hypot(v.X, v.Y)
    prof = np.interp(q, [0, r * .30, r * .36, r * .90, r], [tall, tall, tall * .80, tall * .72, tall * .55]).astype(np.float32)
    v.add(v.meet(np.broadcast_to(r - q, v.F.shape), np.minimum(v.Z, prof - v.Z), .12))
    for k in range(ribs):
        a = 2 * math.pi * k / ribs
        c, s = math.cos(a), math.sin(a)
        v.cut(v.capsule((c * r * .46, s * r * .46, tall * .80), (c * r * 1.02, s * r * 1.02, tall * .62), .16), r=.05)
    return v.add(v.capsule((0, 0, 0), (0, 0, tall + .08), .6), r=.1).mesh()


def cartridge(case=.59, neck=.48, bullet=.45, long=2.9, tip=1.1, shoulder=0.0, rim=.62, nose='round', at=(0, 0, 0)):
    """One round along +x from its base: (brass, lead). shoulder: how long a bottle neck is (0: a straight pistol case). nose: round, sharp, flat."""
    s = long - shoulder - (.6 if shoulder else 0)
    brass = turned([(-.01, 0), (-.01, .20), (.03, .215), (.03, .235), (-.02, .26), (-.03, rim * .92), (0, rim), (.09, rim), (.12, rim * .90), (.20, case * .84), (.28, case), (s, case * .985)] +
                   ([(long - .6, neck)] if shoulder else []) + [(long, neck), (long, neck * .9)], at, n=44)
    P = dict(round=[(0, 1), (.35, .93), (.65, .74), (.87, .44), (.97, .18), (1, 0)], sharp=[(0, 1), (.3, .92), (.6, .66), (.85, .30), (.98, .07), (1, 0)], flat=[(0, 1), (.5, .93), (.85, .70), (.97, .55), (1, .50), (1, 0)])[nose]
    lead = turned([(long - .1, bullet * .9)] + [(long + t * tip, bullet * k) for t, k in P], at, n=44)
    return brass, lead


def shell(r=1.02, long=6.6, head=1.6, at=(0, 0, 0)):
    """A shotgun shell along +x from its base: (brass head, ribbed hull)."""
    brass = turned([(-.02, 0), (-.02, .30), (.02, .32), (.02, .36), (-.03, .40), (-.03, r * 1.02), (0, r * 1.10), (.12, r * 1.10), (.17, r), (head * .82, r), (head * .86, r * 1.02), (head * .92, r * 1.02), (head, r * .98)], at, n=56)
    p = [(head - .05, r * .965)]
    for x in np.arange(head + .1, long - .6, .22):
        p += [(x, r * .965), (x + .05, r * .945), (x + .13, r * .945), (x + .18, r * .965)]
    hull = turned(p + [(long - .14, r * .96), (long, r * .86), (long, r * .70), (long - .12, r * .62), (long - .14, 0)], at, n=56)
    return brass, hull


# ================================================================ bigger pieces
def rail(n=8, wide=2.1, vox=.024):
    """A slotted rail along x, its top at z = .95 and its underside at 0."""
    L = n * 1.0 + .47
    v = Vol((-.1, L + .1), (-wide / 2 - .1, wide / 2 + .1), (-.1, 1.05), vox)
    q = np.abs(v.Y)
    d = np.minimum.reduce([np.broadcast_to(x, v.F.shape[1:]) for x in (wide / 2 - q[0], (wide / 2 + .55 - q[0] - v.Z[0]) * .707 + .12, (wide * .37 + .02 - q[0]) + np.maximum(0, (v.Z[0] - .33)) * 1.0, .95 - v.Z[0], v.Z[0])])
    v.add(v.meet(np.broadcast_to(d[None], v.F.shape).astype(np.float32), np.minimum(v.X, L - v.X), .03))
    for i in range(n):
        v.cut(v.box((.47 + i, 1.0 + i), (-9, 9), (.62, 9)), r=.03)
    return v.mesh()


def bolt(length=9.0, r=.85, handle='ball', drop=35.0, vox=.026):
    """A rifle's bolt along x with its handle near the back: ball, knob, bent. drop: how many degrees below level the handle lies, on the right."""
    v = Vol((-2.0, length + .2), (-6.2, r + .3), (-5.2, r + .3), vox)
    v.add(v.rodx(0, 0, r, 0, length, .06)).add(v.rodx(0, 0, r * 1.18, -1.4, .9, .16), r=.08)
    for a in (-90, 90):                                       # the lugs at the front
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        v.add(v.box((length - 1.3, length - .1), sorted((s * r * .6, s * r * 1.32)), (-.34, .34), .05), r=.03)
    v.cut(v.capsule((length * .2, 0, r), (length * .85, 0, r), .10), r=.02)
    u = np.array((0, -math.cos(math.radians(drop)), -math.sin(math.radians(drop))))
    L = 3.9 if handle != 'bent' else 3.4
    P = [np.array((.2, 0, 0)), np.array((.2, 0, 0)) + u * L * .6, np.array((.05 if handle != 'bent' else -.2, 0, 0)) + u * L + ((0, 0, -.9) if handle == 'bent' else (0, 0, 0))]
    for a, b in zip(P, P[1:]):
        v.add(v.capsule(a, b, .36), r=.10)
    R = .92 if handle != 'knob' else .74
    v.add(R - np.sqrt((v.X - np.float32(P[-1][0])) ** 2 + (v.Y - np.float32(P[-1][1])) ** 2 + (v.Z - np.float32(P[-1][2])) ** 2), r=.10)
    return v.mesh()


def grip(outline, half=1.45, edge=.55, grooves=0, vox=.026):
    """A pistol grip or a stock from its side view: full in the middle, round at its edges. grooves: finger swells down the front, or ribs across it."""
    P = np.asarray(outline, float)
    v = Vol((P[:, 0].min() - .3, P[:, 0].max() + .3), (-half - .2, half + .2), (P[:, 1].min() - .3, P[:, 1].max() + .3), vox)
    d = v.side(spline(P, 10, closed=True))
    h = half - edge * (1 - ss(0, max(.9, edge * 2), d)) ** 2
    v.add(v.plate(d, h.astype(np.float32), r=.12))
    if grooves:
        z0, z1 = P[:, 1].min(), P[:, 1].max()
        for z in np.linspace(z0 + (z1 - z0) * .12, z1 - (z1 - z0) * .25, grooves):
            v.cut(np.broadcast_to(np.minimum(.055 - np.abs(v.Z - np.float32(z)), np.abs(v.Y) - (half - .16)), v.F.shape), r=.03)
    return v.mesh()


def knob(r=.8, length=1.1, vox=.018):
    """A knurled knob along -y (a cocking piece, a scope's turret)."""
    v = _round(length, r, vox)
    v.add(v.rodx(0, 0, r, 0, length, .08))
    knurl(v, length * .22, length * .82, r, 24, .03, 0)
    v.cut(_tube(v, r - .06, r + 1, length * .10, length * .16), r=.01)
    return at(v.mesh(), turn=(0, 0, -90))


SHEET = dict(
    barrel=lambda: barrel(9, .8, steps=[(2.5, .8), (2.52, .66), (9, .58)]), octagon=lambda: barrel(9, .8, sides=8, crown='target'), jacket=lambda: jacket(9, 1.35), long_jacket=lambda: jacket(9, 1.35, long=2.2, pitch=2.2, rows=8, hole=.24),
    birdcage=lambda: muzzle('birdcage', 1.1, length=4), brake=lambda: muzzle('brake', 1.1, length=4), cone=lambda: muzzle('cone', 1.0, length=4), nut=lambda: muzzle('nut', 1.1, length=3), comp=lambda: muzzle('comp', 1.1, length=4), choke=lambda: muzzle('choke', 1.2, length=4),
    cylinder=lambda: cylinder(), five_shot=lambda: cylinder(5, 2.0, 3.6, .56), bare_cylinder=lambda: cylinder(6, 2.0, 3.6, .5, fluted=False),
    blade=lambda: sight('blade'), ramp=lambda: sight('ramp'), hood=lambda: sight('hood'), post=lambda: sight('post'), notch=lambda: sight('notch'), aperture=lambda: sight('ring'), ladder=lambda: sight('ladder'),
    slot_screw=lambda: screw(.8), cross_screw=lambda: screw(.8, 'cross'), hex_screw=lambda: screw(.8, 'hex'), torx_screw=lambda: screw(.8, 'torx'), pin=lambda: screw(.8, 'pin'), rivet=lambda: screw(.8, 'rivet'), spanner_screw=lambda: screw(.8, 'spanner'),
    trigger=lambda: trigger(), blade_trigger=lambda: trigger('blade'), shoe_trigger=lambda: trigger('shoe'), guard=lambda: guard([(4, 0), (3.6, -1.6), (2.2, -2.6), (.8, -2.3), (0, -.6), (-.2, .2)]), spur_hammer=lambda: hammer(), ring_hammer=lambda: hammer('ring'),
    spring=lambda: spring(.6, .09, 9, 4), ring=lambda: ring(1.2, .15), chain=lambda: chain([(0, 0, 0), (3, 0, -1.4), (6, 0, 0)], .9, .11), strap=lambda: strap([(0, 0, 0), (2, 0, .5), (4, 0, .3), (6, 0, 0)])[0], buckle=lambda: at(buckle(), turn=(90, 0, 0)),
    magazine=lambda: magazine(8, 2.6, .9), banana=lambda: magazine(9, 2.8, .95, curve=38, ribs=3), drum=lambda: at(drum(3.2, 3.0), turn=(0, 0, 90)), pan=lambda: at(pan(4.0, 1.8, 20, .035), turn=(60, 0, 0)), cartridge=lambda: join(cartridge(long=2.2)), rifle_round=lambda: join(cartridge(.6, .41, .39, 5.2, 1.9, .5, nose='sharp')), shell=lambda: join(shell()),
    rail=lambda: rail(6), bolt=lambda: at(bolt(6), turn=(60, 0, 0)), knob=lambda: knob(1.2, 1.4), grip=lambda: grip([(0, 0), (2.8, .2), (2.4, -2), (1.6, -5), (.9, -7), (-1.8, -6.6), (-1.2, -3.5)], grooves=9))


def main(out, across=8, cell=(5.4, 4.0)):
    """Every piece, each fitted to its place on the sheet."""
    import json
    import os
    import time
    os.makedirs(out, exist_ok=True)
    parts = {}
    for i, (n, make) in enumerate(SHEET.items()):
        t = time.time()
        v, f, c = make()
        lo, hi = v.min(0), v.max(0)
        k = min((cell[0] * .80) / max(hi[0] - lo[0], 1e-6), (cell[1] * .68) / max(hi[2] - lo[2], 1e-6))
        turnd = at((v - (lo + hi) / 2, f, c), scale=k)
        turnd = at(turnd, turn=(-14, 0, -24))
        parts[n] = at(turnd, ((i % across) * cell[0], 0, -(i // across) * cell[1]))
        print('%-14s %7d triangles %5.1f s' % (n, len(f), time.time() - t), flush=True)
    from .solids import save
    save(os.path.join(out, 'parts.npz'), parts)
    down = -(-len(parts) // across)
    metal = dict(trigger='steel', cartridge='brass', rifle_round='brass', shell='brass', strap='brown_leather', buckle='brass', grip='walnut', chain='steel', ring='steel', spring='steel', rail='black_paint', cylinder='blued', drum='parkerised', pan='parkerised')
    json.dump(dict(parts={n: [metal.get(n, ('blued', 'steel', 'parkerised')[i % 3]), 1000] for i, n in enumerate(parts)}, sky='gun'), open(os.path.join(out, 'weapon.json'), 'w'))
    json.dump([list(parts), across], open(os.path.join(out, 'names.json'), 'w'))
    mid = ((across - 1) * cell[0] / 2, 0, -(down - 1) * cell[1] / 2 - .15)
    open(os.path.join(out, 'look.py'), 'w').write('CAM = dict(sheet=((0, -1, 0), %r, %r, 0, %r))\nSTAGE = dict(fstop=22, wall=14)\n' % (mid, down * cell[1] * 1.03 / .514, down * cell[1] / (across * cell[0])))


if __name__ == '__main__':
    import sys
    main(sys.argv[1])
