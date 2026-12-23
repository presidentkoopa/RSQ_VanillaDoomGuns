"""Nine things that go on the Vanilla guns, forged. The kinds are the ones RS Modern's guns wear (read for its list only); the shapes were drawn after photographs of real ones, and are ours. UAC's marks.

    python make.py [name ...] [coarse=2]        a folder each: parts.npz, weapon.json, look.py, stamps

Each stands on its own (0, 0, 0): x ahead, y left, z up (forge2/mounts.py says how for each place)."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..'))
from forge2.forged.kit import bin as B  # noqa: E402,F401
from forge2.forged.kit.solids import Vol, join, save, turned  # noqa: E402
ROUGH = 1.0
vol = lambda x, y, z, v=.032: Vol(x, y, z, v * ROUGH)
both = (-1, 1)


def nut(x, z, y, r=.36, tall=.34):
    """A slotted hexagon on the side of a clamp."""
    v = vol((x - .6, x + .6), (y - .3, y + tall + .15), (z - .6, z + .6), .02)
    P = [(x + r * math.cos(math.radians(60 * k + 30)), z + r * math.sin(math.radians(60 * k + 30))) for k in range(6)]
    v.add(v.plate(np.array(P), (tall + .2) / 2, r=.05, y=y + (tall - .2) / 2))
    v.cut(v.box((x - 1, x + 1), (y + tall - .1, y + 1), (z - .045, z + .045)), .02)
    return v.mesh()


def clamp(v, half, w, z0=0.0, z1=.75):
    """What grips the rail: a foot, and a jaw on the left."""
    v.add(v.box((-half, half), (-w, w), (z0, z1), .08), .05)
    v.add(v.box((-half * .82, half * .82), (w - .05, w + .30), (z0, z1 - .12), .08))
    v.cut(v.box((-9, 9), (-.62, .62), (z0 - 1, z0 + .24)), .04)


def screws(P, r=.17, up='z'):
    out = []
    for x, y, z in P:
        v = vol((x - .3, x + .3), (y - .3, y + .3), (z - .3, z + .3), .014)
        s = v.rody(x, z, r, y - .08, y + .07, .03) if up == 'y' else np.minimum(r - np.hypot(v.X - x, v.Y - y), np.minimum(v.Z - (z - .08), z + .07 - v.Z)).astype(np.float32)
        v.add(np.broadcast_to(s, v.F.shape))
        v.cut(v.box((x - .035, x + .035), (y - 1, y + 1) if up != 'y' else (y + (.02 if y > 0 else -1), y + (1 if y > 0 else -.02)), (z + .02, z + 1) if up != 'y' else (z - 1, z + 1)))
        out.append(v.mesh(.04))
    return join(out)


def rodz(v, x, y, r, z0, z1, e=.05):
    a = np.float32(r) - np.hypot(v.X - np.float32(x), v.Y - np.float32(y))
    return v.meet(np.broadcast_to(a, v.F.shape), np.minimum(v.Z - z0, z1 - v.Z), e)


def window(v, P, x0, x1, r=.08):
    """An outline seen from behind (y, z), run along x."""
    import cv2
    k, m = 4 / v.vox, np.zeros((len(v.y) * 4, len(v.z) * 4), np.uint8)
    q = np.array([[(z - v.z[0]) * k, (y - v.y[0]) * k] for y, z in P])
    cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(255 - m, cv2.DIST_L2, 5)
    d = cv2.GaussianBlur(cv2.resize(d, (len(v.z), len(v.y)), interpolation=cv2.INTER_AREA) / k, (0, 0), .6)
    return v.meet(np.broadcast_to(d[None], v.F.shape).astype(np.float32), np.minimum(v.X - x0, x1 - v.X), r)


def arch(w, z0, z1, r, top=None, n=8):
    t = top or r
    return [(sx * (w - q) + q * math.cos(a), cz + q * math.sin(a)) for sx, a0, q, cz in ((1, -90, r, z0 + r), (1, 0, t, z1 - t), (-1, 90, t, z1 - t), (-1, 180, r, z0 + r)) for a in [math.radians(a0 + 90 * k / n) for k in range(n + 1)]]


# ---------------------------------------------------------------- sights
def holo():
    v = vol((-4.5, 4.4), (-2.75, 2.55), (-.05, 6.45))
    clamp(v, 3.5, 1.35)
    v.add(v.box((-4.25, 4.05), (-1.62, 1.62), (.62, 2.45), .20), .06)
    v.add(v.box((-4.0, -.9), (-1.32, 1.32), (2.35, 2.82), .16), .08)
    v.add(window(v, arch(2.02, 2.1, 6.2, .22, .42), .45, 3.95, .12), .05)
    for s in both:                                             # the guard round the glass, its flanks proud of it
        v.add(v.plate(np.array([(.75, 2.6), (3.65, 2.6), (3.65, 4.5), (3.1, 5.15), (1.2, 5.15), (.75, 4.6)]), .15, r=.07, y=s * 2.10))
    v.cut(window(v, arch(1.55, 2.72, 5.72, .16, .30), -9, 9, .05), .05)
    v.cut(v.box((.1, 1.0), (-.42, .42), (2.2, 3.0), .06), .03)      # where the light comes up
    for k in range(8):
        v.cut(v.box((-3.3 + k * .36, -3.14 + k * .36), (1.50, 3), (1.05, 2.10), .02), .02)
    v.cut(v.box((.3, 3.7), (1.54, 3), (.98, 2.05), .04), .03)       # the flat the name is in
    cap = vol((-3.9, -1.2), (-2.75, -1.3), (.35, 2.95), .022)
    a = np.arctan2(cap.Z - 1.62, cap.X + 2.55)
    rr = .98 + .035 * np.cos(a * 22)
    cap.add(cap.meet(np.broadcast_to((rr - np.hypot(cap.X + 2.55, cap.Z - 1.62)).astype(np.float32), cap.F.shape), np.minimum(cap.Y + 2.42, -1.45 - cap.Y), .08))
    cap.cut(cap.box((-3.1, -2.0), (-3, -2.30), (1.52, 1.72), .02), .02)
    b = [vol((-4.6, -3.9), (y - .5, y + .5), (.9, 2.2), .02) for y in (-.72, .72)]
    for q, y in zip(b, (-.72, .72)):
        q.add(q.box((-4.42, -4.0), (y - .38, y + .38), (1.18, 1.98), .10))
        q.cut(q.box((-4.6, -4.37), (y - .20, y + .20), (1.54, 1.62)), .01)
        if y > 0:
            q.cut(q.box((-4.6, -4.37), (y - .04, y + .04), (1.38, 1.78)), .01)
    return dict(body=v.mesh(), cap=cap.mesh(), buttons=join([q.mesh() for q in b]), nuts=join([nut(-1.9, .32, 1.64), nut(1.9, .32, 1.64)]),
                screws=screws([(-3.4, .9, 2.82), (-3.4, -.9, 2.82), (-1.4, .9, 2.82), (-1.4, -.9, 2.82)]))


def kobra():
    v = vol((-4.4, 4.2), (-2.0, 2.2), (-.05, 5.1))
    clamp(v, 3.4, 1.2, z1=.7)
    v.add(v.box((-4.1, 3.9), (-1.2, 1.2), (.58, 1.32), .12), .05)
    v.add(v.plate(np.array([(-4.1, .9), (-4.1, 2.05), (-3.6, 2.45), (-2.3, 2.45), (-1.7, 1.95), (-1.5, 1.2), (-1.5, .9)]), 1.12, r=.14), .08)      # the lamp's house
    v.cut(v.rodx(0, 1.72, .34, -2.4, 9), .04)
    hood = arch(1.72, .7, 4.85, .2, 1.55)
    v.add(window(v, hood, 2.0, 3.75, .10), .05)
    for s in both:
        v.add(v.plate(np.array([(1.35, .7), (3.9, .7), (3.9, 2.6), (3.3, 3.15), (2.2, 3.15), (1.35, 2.2)]), .13, r=.06, y=s * 1.74), .04)
        v.add(v.plate(np.array([(-1.6, 1.1), (2.2, 1.1), (2.2, 2.2), (.9, 1.62), (-1.6, 1.72)]), .10, r=.05, y=s * 1.08), .04)
    v.cut(window(v, arch(1.34, 1.42, 4.48, .16, 1.2), -1.4, 9, .05), .05)
    k = vol((-4.0, -1.8), (.9, 2.1), (.6, 2.8), .022)
    a = np.arctan2(k.Z - 1.65, k.X + 2.9)
    k.add(k.meet(np.broadcast_to((.78 + .05 * np.cos(a * 14) - np.hypot(k.X + 2.9, k.Z - 1.65)).astype(np.float32), k.F.shape), np.minimum(k.Y - 1.0, 1.72 - k.Y), .07))
    k.cut(k.box((-3.4, -2.4), (1.62, 3), (1.58, 1.72), .02), .02)
    return dict(body=v.mesh(), dial=k.mesh(), nuts=join([nut(-1.7, .30, 1.48), nut(1.7, .30, 1.48)]), screws=screws([(-.6, .75, 1.32), (-.6, -.75, 1.32), (.9, .75, 1.32), (.9, -.75, 1.32)]))


def dot():
    v = vol((-2.15, 2.15), (-1.35, 1.35), (-.05, 2.75), .02)
    v.add(v.box((-1.95, 1.95), (-1.14, 1.14), (0, .74), .10))
    v.add(v.box((-1.75, -.25), (-.86, .86), (.65, 1.0), .10), .06)
    out = [(-1.16, .3), (1.16, .3), (1.22, 1.35), (1.12, 2.1), (.84, 2.36), (.52, 2.18), (-.52, 2.18), (-.84, 2.36), (-1.12, 2.1), (-1.22, 1.35)]
    inn = [(-.86, .82), (.86, .82), (.92, 1.4), (.84, 1.78), (.62, 1.93), (-.62, 1.93), (-.84, 1.78), (-.92, 1.4)]
    v.add(window(v, out, .95, 1.80, .06), .10)
    v.cut(window(v, inn, 0, 9, .04), .03)
    v.cut(v.box((-.2, .95), (-.30, .30), (.55, 1.2), .05), .03)
    b = vol((-.75, .75), (-1.45, 1.45), (.05, .75), .016)
    for s in both:
        b.add(b.plate(np.array([(-.45, .18), (.45, .18), (.45, .60), (-.45, .60)]), .16, r=.05, y=s * 1.16))
        for j in range(4):
            b.cut(b.box((-.32 + j * .18, -.26 + j * .18), sorted((s * 1.28, s * 2)), (.1, .7)), .01)
    return dict(body=v.mesh(.05), buttons=b.mesh(.04), screws=screws([(-1.0, .5, 1.0), (-1.0, -.5, 1.0)], .15))


# ---------------------------------------------------------------- side, under
def laser():
    """On the left of the gun: its foot is y = 0 and it stands out to +y."""
    v = vol((-4.4, 4.7), (-.05, 3.0), (-2.6, 2.6))
    v.add(v.box((-3.2, 3.2), (0, .8), (-1.25, 1.25), .08))
    v.cut(v.box((-9, 9), (-1, .24), (-.62, .62)), .04)
    v.add(v.plate(np.array([(-4.1, -2.0), (-3.7, -2.3), (3.6, -2.3), (3.9, -2.0), (3.9, 2.0), (3.6, 2.3), (-3.7, 2.3), (-4.1, 2.0)]), .85, r=.16, y=1.55), .06)
    v.add(v.box((-2.9, .1), (2.2, 2.62), (-1.0, 1.0), .14), .06)
    for z in (-1.45, 1.45):
        v.cut(v.box((-3.6, -2.0), (2.28, 3), (z - .28, z + .28), .05), .03)
    for k in range(5):
        v.cut(v.box((1.2 + k * .38, 1.36 + k * .38), (2.28, 3), (-.6, .6), .02), .02)
    e = vol((3.4, 4.75), (.5, 2.6), (-2.4, 2.4), .022)
    for z, r in ((-1.42, .72), (.05, .50), (1.42, .66)):
        e.add(e.rodx(1.55, z, r, 3.6, 4.5, .06))
    for z, r in ((-1.42, .72), (.05, .50), (1.42, .66)):
        e.cut(e.rodx(1.55, z, r * .76, 4.12, 9), .03)
    g = join([turned([(4.10, 0), (4.20, r * .3), (4.17, r * .6), (4.12, r * .77)], (0, 1.55, z), 'x', 32) for z, r in ((-1.42, .72), (.05, .50), (1.42, .66))])
    k = vol((-4.8, 2.0), (.6, 3.0), (-1.9, 1.9), .024)
    k.add(k.rody(-1.35, 0, .52, 2.3, 2.86, .08))
    for x, z in ((1.0, 1.5), (1.0, -1.5)):
        k.add(k.rody(x, z, .34, 2.2, 2.62, .05))
        k.cut(k.box((x - .5, x + .5), (2.54, 3), (z - .05, z + .05)), .02)
    k.add(k.rodx(1.55, 1.1, .62, -4.55, -3.9, .08))
    k.cut(k.box((-5, -4.48), (1.0, 2.1), (1.03, 1.17)), .02)
    return dict(body=v.mesh(), eyes=e.mesh(), glass=g, knobs=k.mesh(), nuts=turned_nuts())


def turned_nuts():
    out = []
    for x in (-1.7, 1.7):
        v = vol((x - .6, x + .6), (.1, .9), (-1.75, -1.0), .02)
        P = [(x + .33 * math.cos(math.radians(60 * k)), .45 + .33 * math.sin(math.radians(60 * k))) for k in range(6)]
        import cv2
        k, m = 4 / v.vox, np.zeros((len(v.x) * 4, len(v.y) * 4), np.uint8)
        cv2.fillPoly(m, [np.round(np.array([[(b - v.y[0]) * k, (a - v.x[0]) * k] for a, b in P]) * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
        d = cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(255 - m, cv2.DIST_L2, 5)
        d = cv2.resize(d, (len(v.y), len(v.x)), interpolation=cv2.INTER_AREA) / k
        v.add(v.meet(np.broadcast_to(d[:, :, None], v.F.shape).astype(np.float32), np.minimum(v.Z + 1.55, -1.15 - v.Z), .05))
        v.cut(v.box((x - .04, x + .04), (-1, 2), (-2, -1.47)), .02)
        out.append(v.mesh())
    return join(out)


def grip():
    """Under the barrel: its top is z = 0 and it hangs down."""
    v = vol((-2.5, 2.5), (-1.9, 2.1), (-1.35, .05))
    v.add(v.box((-2.2, 2.2), (-1.5, 1.5), (-1.0, 0), .10))
    v.cut(v.box((-9, 9), (-.62, .62), (-.26, 1)), .04)
    v.add(v.box((-1.4, 1.4), (1.4, 1.75), (-.85, -.12), .08))
    v.add(rodz(v, 0, 0, 1.42, -1.3, -.8, .08), .1)
    h = vol((-1.75, 1.75), (-1.75, 1.75), (-10.2, -1.0), .034)
    z = -h.Z
    r = 1.36 - .10 * np.clip((z - 1.2) / 5, 0, 1) + .16 * np.clip((z - 7.6) / 2.0, 0, 1) ** 2
    r = r + .055 * np.cos((z - 1.9) / .84 * 2 * math.pi) * ((z > 1.9) & (z < 8.2))                                    # rings for the fingers
    a = np.arctan2(h.Y, h.X)
    r = r - .05 * np.maximum(0, np.cos(a * 2)) ** 8 * ((z > 1.7) & (z < 8.6))                                          # a flat rib front and back
    h.add(h.meet(np.broadcast_to((r - np.hypot(h.X, h.Y)).astype(np.float32), h.F.shape), np.minimum(z - 1.15, 10.0 - z), .22))
    b = vol((-1.4, 1.4), (-1.4, 1.4), (-10.5, -9.7), .024)
    b.add(rodz(b, 0, 0, 1.02, -10.32, -9.8, .08))
    b.cut(b.box((-.75, .75), (-.08, .08), (-11, -10.22), .02), .02)
    return dict(body=v.mesh(), handle=h.mesh(), cap=b.mesh(), nuts=nut(0, -.48, 1.70, .42, .34))


# ---------------------------------------------------------------- muzzle, stock
def can(L=16.0, r=1.85, bore=.62):
    v = vol((-.05, L + .05), (-r - .1, r + .1), (-r - .1, r + .1), .04 if L > 13 else .034)
    a = np.arctan2(v.Y, v.Z)

    def R(x):
        q = np.full_like(x, r)
        q = np.where(x < 2.6, r * .93, q)
        for g in (3.0, L - 2.4, L - 2.0):
            q = np.minimum(q, np.where(np.abs(x - g) < .09, r - .10, q))
        return np.where(x > L - .5, r - .22 * ((x - L + .5) / .5) ** 1.6, q).astype(np.float32)
    body = R(v.x)[:, None, None] - np.where((v.X > .35) & (v.X < 2.35), .06 * (np.cos(a * 24) > .15), 0) - np.hypot(v.Y, v.Z)      # the ring that is turned by hand
    v.add(v.meet(np.broadcast_to(body.astype(np.float32), v.F.shape), np.minimum(v.X, L - v.X), .06))
    v.cut(v.rodx(0, 0, bore, -1, L + 1), .05)
    v.cut(v.rodx(0, 0, lambda x: np.where(x > L - .35, bore + .35 * (x - L + .35) / .35, 0), L - .36, L + 1))
    for k in range(4):                                         # for a key
        t = math.radians(90 * k + 45)
        v.cut(v.rodx(math.cos(t) * r * .66, math.sin(t) * r * .66, .17, L - .28, L + 1), .02)
    return dict(body=v.mesh())


def brake():
    r = 1.12
    v = vol((-.05, 5.0), (-1.25, 1.25), (-1.25, 1.25), .02)
    v.add(v.rodx(0, 0, lambda x: np.where(x < 1.15, r * .90, r), 0, 4.8, .10))
    v.cut(v.rodx(0, 0, .52, -1, 9), .03)
    v.cut(v.rodx(0, 0, .74, 1.7, 9), .03)
    for s in both:
        v.cut(v.box((.2, .95), sorted((s * .86, s * 2)), (-9, 9), .02), .03)
    for k in range(5):                                         # open at the sides and on top, closed below: it kicks no dust
        t = math.radians(-60 + 52.5 * k + 15)
        c = v.capsule((2.15, math.sin(t), math.cos(t)), (4.0, math.sin(t), math.cos(t)), .19)
        v.cut(np.maximum(c, v.capsule((2.15, 1.4 * math.sin(t), 1.4 * math.cos(t)), (4.0, 1.4 * math.sin(t), 1.4 * math.cos(t)), .24)), .03)
    return dict(body=v.mesh(.05))


def stock():
    """Behind the gun: its front is x = 0 and it goes back."""
    v = vol((-18.2, -1.3), (-1.0, 1.0), (-9.6, 1.9), .042)
    out = [(-1.5, 1.25), (-16.9, 1.7), (-17.6, 1.2), (-17.6, -8.6), (-17.1, -9.2), (-15.7, -9.1), (-14.9, -8.4), (-2.6, -1.35), (-1.5, -1.25)]
    inn = [(-3.3, .15), (-15.3, .55), (-15.9, .1), (-15.9, -6.6), (-15.5, -6.9), (-14.8, -6.7), (-3.6, -.55)]
    v.add(v.plate(np.array(out), .78, r=.16))
    v.cut(v.plate(np.array(inn), 3, r=0), .10)
    for x, w in ((-9.0, 7.6),):                                # lightened down its flanks
        for s in both:
            v.cut(v.box((x - w / 2, x + w / 2), sorted((s * .60, s * 2)), (.72, 1.02), .05), .05)
    for z in (-3.4, -4.6, -5.8):
        v.cut(v.rody(-16.75, z, .30, -2, 2), .05)
    h = vol((-2.4, .1), (-1.6, 1.6), (-1.75, 1.75), .03)
    h.add(h.box((-1.1, 0), (-1.35, 1.35), (-1.35, 1.35), .14))
    h.add(rodz(h, -1.45, 0, .72, -1.6, 1.6, .10), .08)
    for z in (-.55, .55):
        h.cut(rodz(h, -1.45, 0, .80, z - .04, z + .04, 0))
    p = vol((-1.9, -1.0), (-.45, .45), (-1.95, 1.95), .02)
    p.add(rodz(p, -1.45, 0, .30, -1.82, 1.82, .06))
    d = vol((-19.1, -17.2), (-1.4, 1.4), (-9.9, 2.3), .04)
    d.add(d.plate(np.array([(-17.5, 1.95), (-18.4, 1.75), (-18.75, .6), (-18.6, -3.5), (-18.75, -7.6), (-18.3, -9.4), (-17.5, -9.6)]), 1.18, r=.30))
    for k in range(12):
        z = 1.0 - k * .86
        d.cut(d.box((-20, -18.42), (-2, 2), (z - .12, z + .12)), .06)
    return dict(body=v.mesh(), hinge=h.mesh(), pin=p.mesh(), pad=d.mesh())


# name: (build, {part: triangles}, {side: [(words, x, z, cap)]}, the pictures' eye)
ALL = dict(
    holo=(holo, dict(body=11000, cap=1500, buttons=700, nuts=500, screws=600), dict(l=[('UAC', 2.0, 1.66, .52), ('HWS-9', 2.0, 1.12, .28)], r=[('UAC OPTICS  PHOBOS', 1.9, 1.75, .30), ('SER 0666092', 1.9, 1.2, .26)])),
    kobra=(kobra, dict(body=11000, dial=1500, nuts=500, screws=600), dict(l=[('UAC  K-2', .1, .93, .30)], r=[('UAC  K-2  SER 0417', .0, .93, .28)])),
    dot=(dot, dict(body=7500, buttons=700, screws=400), dict(l=[('UAC', 1.05, .36, .24)], r=[('UAC', 1.05, .36, .24)])),
    laser=(laser, dict(body=8000, eyes=2600, glass=500, knobs=1800, nuts=500), dict(l=[('UAC', 2.55, 1.45, .44), ('DO NOT STARE', 2.45, -1.12, .17)])),
    grip=(grip, dict(body=2600, handle=6500, cap=700, nuts=300), {}),
    can=(can, dict(body=9000), dict(l=[('UAC  QUIET-7', 8.0, .22, .50), ('SER 0113  PHOBOS ARMORY', 8.0, -.45, .28)])),
    canp=(lambda: can(12.0, 1.42, .55), dict(body=8000), dict(l=[('UAC  QUIET-9', 6.6, .15, .40), ('SER 0092', 6.6, -.42, .24)])),
    brake=(brake, dict(body=6500), {}),
    stock=(stock, dict(body=7000, hinge=1800, pin=300, pad=2600), dict(l=[('UAC', -17.0, -7.9, .40)])))


def main(names, kw):
    global ROUGH
    ROUGH = float(kw.get('coarse', 1))
    from forge2.forged.kit.ornament import Board
    for n in names or ALL:
        d = os.path.join(HERE, n)
        os.makedirs(d, exist_ok=True)
        build, made, words = ALL[n]
        print('==', n, flush=True)
        P = build()
        save(os.path.join(d, 'parts.npz'), P)
        json.dump(dict(parts={k: ('steel', t) for k, t in made.items()}, pack='plain', sky='gun'), open(os.path.join(d, 'weapon.json'), 'w'))
        body = P['body'][0]
        lo, hi = body.min(0) - .05, body.max(0) + .05
        boxes = {}
        for k, W in words.items():
            sg = 1 if k == 'r' else -1
            b = Board(sorted((sg * lo[0], sg * hi[0])), (lo[2], hi[2]), 150)
            for t, x, z, cap in W:
                b.words(t, (sg * x, z), cap=cap, into='cut')
            b.save(os.path.join(d, 'stamp' + k))
            boxes['stamp' + k] = (b.x0, b.x1, b.z0, b.z1)
        json.dump(boxes, open(os.path.join(d, 'stamp.json'), 'w'))
        r, c = np.linalg.norm(hi - lo) / 2, (lo + hi) / 2
        look = open(os.path.join(HERE, 'look_all.py')).read().replace('@N@', n).replace('@R@', '%.2f' % r).replace('@C@', '%.2f,%.2f,%.2f' % tuple(c))
        open(os.path.join(d, 'look.py'), 'w').write(look)


if __name__ == '__main__':
    main([a for a in sys.argv[1:] if '=' not in a], dict(a.split('=') for a in sys.argv[1:] if '=' in a))
