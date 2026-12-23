"""The six other ways to show what is loaded, ON the gun (forge2/ammo.py puts them in with the big arc). His pictures and notes, 2026-12-23 05:33 to 06:24: "i want all of them ... selectable options per weapon pack".

    0 box    a small frame of light over the gun; to its left, on a line that shoots out, when a sight is on top
    1 metal  the number let into the gun's own back        2 plate  a bolted screen, loaded and spare; the guns that burn cells have a bar that drains in it
    3 side   a counter in the left side, over the grip     4 tube   a bar of light along the top edge, no number          5 line   the number at the end of a thin line that comes and goes

Each figure is a layer that is moved; everything else is made where it stands on the gun. Where: PLACE, in the model's own cm (x ahead, y left, z up)."""
import math

import numpy as np

E = np.array((.042, -.999, 0)), np.array((.295, .012, .955))                      # facing the eye: along the figures, up them
SIDE = np.array((-1., 0, 0)), np.array((0, 0, 1.))                                # read from the gun's left
PLACE = dict(                                                                     # k: its size. sight: (x, z) over which the box stands. metal: back, front, width. side: x, z, width, height. tube: x0, x1, z, radius
    Pistol=dict(k=.70, d=2, sight=(-2.6, 4.9), left=(-1.2, 3.9), metal=((-1.55, 4.22), (.95, 4.72), 1.7), ride=1, plate=(-3.0, 3.55, 4.35), side=(7.6, 1.15, 1.8, .95), tube=(3.2, 13.0, 3.55, .24), taken=1),
    Shotgun=dict(one=1, k=1.0, d=2, sight=(9.0, 5.5), left=(6.5, 4.0), metal=((1.2, 2.62), (5.8, 4.09), 2.7), plate=(1.5, 4.3, 4.9), side=(7.5, 1.45, 3.2, 1.6), tube=(6.0, 21.0, 3.35, .40)),
    Super=dict(one=1, k=1.0, d=2, sight=(9.6, 6.1), left=(7.5, 5.4), metal=((1.55, 2.95), (3.9, 4.75), 2.1), plate=(2.5, 4.6, 5.6), side=(7.75, .60, 1.9, 1.15), tube=(10.8, 26.0, 4.6, .40), tuberide=1),
    Chaingun=dict(k=1.2, d=3, sight=(17.5, 15.2), left=(2.0, 13.6), metal=((-9.2, 8.05), (-4.8, 9.85), 4.4), plate=(-4.6, 0, 12.3), side=(-3.8, 6.4, 5.0, 2.3), tube=(4.6, 27.0, 13.2, .55)),
    Rocket=dict(one=1, k=1.25, d=2, sight=(-3.3, 17.3), left=(-5.0, 15.0), metal=((-11.3, 15.05), (-8.2, 16.2), 3.4), plate=(-9.5, 4.2, 15.6), side=(-3.7, 7.5, 4.4, 2.3), tube=(-6.0, 17.0, 12.35, .55)),
    Plasma=dict(k=1.1, d=2, gauge=1, sight=(7.7, 15.8), left=(-1.0, 13.0), metal=((-6.9, 12.15), (-3.6, 13.35), 3.2), plate=(-4.2, 0, 13.5), side=(10.0, 7.7, 4.0, 1.9), tube=(-1.5, 20.0, 10.9, .50)),
    Bfg=dict(k=1.35, d=2, gauge=1, sight=(9.5, 22.0), left=(-12.0, 18.0), metal=((-21.6, 16.0), (-17.8, 17.5), 4.2), plate=(-19.0, 0, 18.8), side=(-7.7, 14.6, 4.6, 2.3), tube=(-12.0, 11.0, 16.9, .60)))
MINE = dict(Pistol=0, Shotgun=1, Super=1)                                         # what suits it (Mixed). The rest: the plate
WIDE = 2.61                                                                       # the widest step of the three fonts, at size 1
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
FONTS = ((2.25, 2.10), (2.61, 2.25), (1.98, 3.10))                                # a step and a height, a font each
fit = lambda w, h, d: tuple(min(w * .88 / (d * a), h * .84 / b) for a, b in FONTS)


def hit(tris, x, z):
    """How far left the gun's skin is at a place on its side."""
    a, b, c = (tris[:, k][:, [0, 2]] for k in range(3))
    p, best = np.array((x, z)), []
    v0, v1, v2 = b - a, c - a, p - a
    den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
    ok = np.abs(den) > 1e-9
    u, w = np.zeros(len(a)), np.zeros(len(a))
    u[ok] = (v2[ok, 0] * v1[ok, 1] - v1[ok, 0] * v2[ok, 1]) / den[ok]
    w[ok] = (v0[ok, 0] * v2[ok, 1] - v2[ok, 0] * v0[ok, 1]) / den[ok]
    s = ok & (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6)
    y = tris[s, 0, 1] + u[s] * (tris[s, 1, 1] - tris[s, 0, 1]) + w[s] * (tris[s, 2, 1] - tris[s, 0, 1])
    return float(y.max()) if len(y) else None


class Flat:
    """Flat light in the plane of A and B round C, or strips anywhere: vertices, triangles, and which column of the picture (.25 bright, .8 dim)."""
    def __init__(self):
        self.V, self.T, self.U = [], [], []

    def quad(self, p, u=.25):
        o = len(self.V)
        self.V += [np.asarray(q, float) for q in p]
        self.U += [(u, .1), (u, .1), (u, .9), (u, .9)]
        self.T += [(o, o + 1, o + 2), (o, o + 2, o + 3)]

    def rect(self, C, A, B, x0, y0, x1, y1, u=.25):
        self.quad([C + A * x + B * y for x, y in ((x0, y1), (x1, y1), (x1, y0), (x0, y0))], u)

    def strip(self, a, b, w, u=.25):
        d = unit(b - a)
        for s in (unit(np.cross(d, unit(np.cross(E[0], E[1])))), unit(np.cross(E[0], E[1]))):
            self.quad([a - s * w / 2, a + s * w / 2, b + s * w / 2, b - s * w / 2], u)

    def none(self):
        return self


def corners(f, C, A, B, w, h, t):
    """A frame with bright corners and a breath of light inside it."""
    x, y, c = w / 2, h / 2, min(w, h) * .24
    f.rect(C, A, B, -x, -y, x, y, .97)
    for s in (-1, 1):
        f.rect(C, A, B, -x, s * y - t * .25, x, s * y + t * .25, .8)
        f.rect(C, A, B, s * x - t * .25, -y, s * x + t * .25, y, .8)
        for q in (-1, 1):
            f.rect(C, A, B, *sorted((s * x, s * (x - c)))[:1], q * y - t / 2, sorted((s * x, s * (x - c)))[1], q * y + t / 2)
            f.rect(C, A, B, s * x - t / 2, sorted((q * y, q * (y - c)))[0], s * x + t / 2, sorted((q * y, q * (y - c)))[1])


# ---- metal: vertices, normals, picture places (left half worn steel, right half dark glass)
class Metal:
    def __init__(self):
        self.V, self.N, self.U, self.T = [], [], [], []

    def face(self, P, tone=0):
        """tone 0 steel, 1 a rubbed edge, 2 glass."""
        P = [np.asarray(p, float) for p in P]
        e = unit(P[1] - P[0])
        n = unit(np.cross(P[1] - P[0], P[2] - P[0]))
        g, o = np.cross(n, e), len(self.V)
        for p in P:
            a, b = (p @ e) * .12, (p @ g) * .12
            u = (.02 + .44 * (a % 1), .02 + .46 * (b % 1) + (.5 if tone == 1 else 0)) if tone < 2 else (.75, .5)
            self.V.append(p), self.N.append(n), self.U.append(u)
        self.T += [(o, o + i, o + i + 1) for i in range(1, len(P) - 1)]

    def screen(self, C, A, B, w, h, rim, deep, cut, lip=.12):
        """A bevelled ring, the box behind it, dark glass let in. Faces -A x B... that is, whoever reads it."""
        n = unit(np.cross(A, B))
        oc = lambda w, h, c: [(-w / 2 + c, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c), (-w / 2, -h / 2 + c)]
        at = lambda p, z: C + A * p[0] + B * p[1] + n * z
        o, m, i = oc(w + 2 * rim, h + 2 * rim, cut + rim * .6), oc(w + rim, h + rim, cut + rim * .3), oc(w, h, cut)
        for (a, za), (b, zb), t in (((o, -deep), (o, lip * .3), 0), ((o, lip * .3), (m, lip), 1), ((m, lip), (i, lip * .7), 0), ((i, lip * .7), (i, -.04), 0)):
            for k in range(8):
                q = (k + 1) % 8
                self.face([at(a[k], za), at(a[q], za), at(b[q], zb), at(b[k], zb)], t)
        self.face([at(p, -.04) for p in i], 2)
        self.face([at(p, -deep) for p in o[::-1]], 0)

    def bar(self, a, b, w, t):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = unit(b - a)
        s = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)))
        q = np.cross(s, d)
        P = [[e + s * x * w / 2 + q * y * t / 2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for e in (a, b)]
        for k in range(4):
            j = (k + 1) % 4
            self.face([P[0][j], P[0][k], P[1][k], P[1][j]], k % 2)
        self.face(P[0]), self.face(P[1][::-1])

    def round(self, a, b, r, tone=0, n=14):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = unit(b - a)
        s = unit(np.cross(d, (0, 0, 1)))
        q = np.cross(s, d)
        c = [s * math.cos(2 * math.pi * k / n) * r + q * math.sin(2 * math.pi * k / n) * r for k in range(n)]
        for k in range(n):
            j = (k + 1) % n
            self.face([a + c[j], a + c[k], b + c[k], b + c[j]], tone)
        self.face([a + x for x in c], 0), self.face([b + x for x in c[::-1]], 0)

    def done(self):
        # each face is turned to look away from what is behind it; both sides are drawn, so a mirrored gun keeps its screen
        V, N, U, T = (np.array(x) for x in (self.V, self.N, self.U, self.T))
        return V, N, U, T


def looks(g, tris):
    """{style: dict(C, A, B, s, big, small, d, ride, decor=[Flat, ...a frame each], gauge=[...], line=[...], metal=Metal or None)}. Style 10 + n: the same with something on top of the gun."""
    p, out = PLACE[g], {}
    k, d, A, B = p['k'], p['d'], *E
    n = np.cross(A, B)                                          # away from the eye is -n here: n looks back at it
    n = n if n[0] < 0 else -n
    skin = lambda x, z, y=0: (lambda q: q if q is not None else y)(hit(tris, x, z))

    def grow(a, b, elbow=None):
        """The line, coming out of the gun: a frame a step."""
        F, P = [], [np.asarray(q, float) for q in ([a, elbow, b] if elbow is not None else [a, b])]
        L = [np.linalg.norm(y - x) for x, y in zip(P, P[1:])]
        for f in range(8):
            go, fl = sum(L) * (f + 1) / 8, Flat()
            t = .16 * k
            fl.rect(P[0], A, B, -t, -t, t, t)
            for (x, y), l in zip(zip(P, P[1:]), L):
                if go > .001:
                    fl.strip(x, x + (y - x) * min(1, go / l), .07 * k)
                go -= l
            F.append(fl)
        return F
    # ---- box
    w, h = (3.2 if d == 2 else 4.2) * k, 1.75 * k
    s = fit(w, h, d)
    C = np.array((p['sight'][0], 0, p['sight'][1] + h / 2 + .75 * k))
    f = Flat()
    corners(f, C, A, B, w, h, .13 * k)
    foot = np.array((p['sight'][0], 0, p['sight'][1]))
    for q in (-1, 1):
        f.strip(foot + A * q * .2 * k, C + A * q * w * .34 - B * h / 2, .035 * k, .8)
    out[0] = dict(C=C, A=A, B=B, s=s, d=d, decor=[f])
    lx, lz = p['left']
    ly = skin(lx, lz - 1.0, 2.0)
    C2 = np.array((lx, ly + 1.1 * k + w / 2, lz + .6 * k))
    f = Flat()
    corners(f, C2, A, B, w, h, .13 * k)
    out[10] = dict(C=C2, A=A, B=B, s=s, d=d, decor=[f], line=grow(np.array((lx + 1.0, ly + .05, lz - .8)), C2 + A * w / 2 - B * h / 2))
    # ---- metal
    (x0, z0), (x1, z1), w = p['metal']
    b = unit((x1 - x0, 0, z1 - z0))
    L = math.hypot(x1 - x0, z1 - z0)
    a = np.array((0, -1., 0))
    m = Metal()
    nn = np.cross(a, b)
    C = np.array(((x0 + x1) / 2, 0, (z0 + z1) / 2)) + nn * .10
    m.screen(C, a, b, w - .3 * k, L - .3 * k, .14 * k, .9 * k, .22 * k)
    out[1] = dict(C=C + nn * .02, A=a, B=b, s=fit(w - .4 * k, L - .4 * k, p.get('one', d)), d=d, ride=p.get('ride', 0), metal=m)
    if p.get('taken'):
        out[11] = 3
    # ---- plate
    s, wd, G = .50 * k, d * WIDE, p.get('gauge')
    W, H = (wd + 5.0) * s, 3.75 * s + (1.5 * s if G else 0)
    C, m = np.array(p['plate'], float), Metal()
    m.screen(C, A, B, W, H, .28 * k, .55 * k, .42 * k)
    y = p['plate'][1]
    if y:
        ax, az = C[0] + 1.6 * k, C[2] - 1.5 * k
        m.bar((ax, skin(ax, az, 1.5) - .1, az), C - n * .4 * k - B * H * .3 - A * -.6 * k, .8 * k, .32 * k)
    else:
        m.bar(C - n * .5 * k - B * H * .2, C - n * 1.5 * k - B * (H * .5 + 1.3 * k), 1.0 * k, .4 * k)
    f, z = Flat(), .05 * k
    bx, up = -W / 2 / s + .75 + wd / 2, (.75 if G else 0)
    dv = (bx + wd / 2 + .35) * s
    for q in (-1, 1):
        f.rect(C + n * .02, A, B, -W / 2 + .3 * k, q * (H / 2 - .16 * k) - z / 2, W / 2 - .3 * k, q * (H / 2 - .16 * k) + z / 2, .8)
        f.rect(C + n * .02, A, B, q * (W / 2 - .16 * k) - z / 2, -H / 2 + .3 * k, q * (W / 2 - .16 * k) + z / 2, H / 2 - .3 * k, .8)
    if g != 'Bfg':
        f.rect(C + n * .02, A, B, dv - z / 2, (up - 1.2) * s, dv + z / 2, (up + 1.2) * s, .8)
    o = dict(C=C + n * .02, A=A, B=B, s=s, d=d, big=(0 if g == 'Bfg' else bx, up), small=(bx + wd / 2 + .75, up), decor=[f], metal=m)
    if G:
        F = []
        x0, x1, y0, y1 = -W / 2 + .38 * k, W / 2 - .38 * k, -H / 2 + .32 * k, -H / 2 + .32 * k + .95 * s
        for i in range(21):
            f = Flat()
            for q in (y0, y1):
                f.rect(C + n * .02, A, B, x0, q - .02 * k, x1, q + .02 * k, .8)
            f.rect(C + n * .02, A, B, x0 + .06 * k, y0 + .06 * k, x0 + .061 * k + (x1 - x0 - .12 * k) * i / 20, y1 - .06 * k)
            F.append(f)
        o['gauge'] = F
    out[2] = o
    # ---- side
    x, z, w, h = p['side']
    a, b = np.array((1., 0, 0)), np.array((0, 0, 1.))           # seen from the left, ahead is to the left: what is read runs back
    a = -a
    C = np.array((x, max(q for q in (hit(tris, x + i * w * .4, z + j * h * .4) for i in (-1, 0, 1) for j in (-1, 0, 1)) if q is not None) + .06, z))
    m = Metal()
    m.screen(C, a, b, w, h, .13 * h / 1.6 + .05, .35, .16 * h)
    out[3] = dict(C=C + np.array((0, .02, 0)), A=a, B=b, s=fit(w, h, max(2, d)), d=d, pad=1, metal=m)
    # ---- tube
    x0, x1, z, r = p['tube']
    y = max(q for q in (hit(tris, x0 + (x1 - x0) * i / 12, z) for i in range(13)) if q is not None) + r * .75
    P0, P1, m = np.array((x0, y, z)), np.array((x1, y, z)), Metal()
    m.round(P0, P1, r * .78, 0)
    for q, e in ((P0, -1), (P1, 1)):
        m.round(q - np.array((r * .9, 0, 0)), q + np.array((r * .9, 0, 0)), r * 1.18, 1)
    F, u = [], unit(np.array((-.30, .42, .85)))
    u = unit(u - np.array((1., 0, 0)) * u[0])
    v = np.cross(np.array((1., 0, 0)), u)
    for i in range(21):
        f = Flat()
        for j in range(20):
            c0, c1 = x0 + r + (x1 - x0 - 2 * r) * (j + .08) / 20, x0 + r + (x1 - x0 - 2 * r) * (j + .92) / 20
            for t0, t1 in ((-.9, -.3), (-.3, .3), (.3, .9)):      # bent round the glass
                q = lambda t, x: np.array((x, y, z)) + (u * math.cos(t) + v * math.sin(t)) * r * .84
                f.quad([q(t0, c0), q(t1, c0), q(t1, c1), q(t0, c1)], .25 if j < i else .8)
        F.append(f if i else f)
    out[4] = dict(C=P0, A=A, B=B, s=1, d=d, ride=p.get('tuberide', p.get('ride', 0)), gauge=F, metal=m, noglow=1)
    # ---- line
    s = .5 * k
    W = (wd + 5.2) * s
    C = np.array((lx, ly + 1.7 * k + W / 2, lz + 1.3 * k))
    f = Flat()
    f.rect(C, A, B, -W / 2, -1.75 * s, W / 2, -1.75 * s + .07 * k)
    bx = -W / 2 / s + .2 + wd / 2
    out[5] = dict(C=C, A=A, B=B, s=s, d=d, big=(bx, 0), small=(bx + wd / 2 + .6, -.35), decor=[f], line=grow(np.array((lx + 1.0, ly + .05, lz - .8)), C + A * W / 2 - B * 1.72 * s))
    return out


def frame_picture():
    """Worn dark steel, its rubbed edges, and the glass."""
    import cv2
    import io
    from PIL import Image
    rng = np.random.default_rng(4)

    def worn(base, marks):
        n = sum(cv2.resize(rng.normal(0, 1, (q, q)).astype(np.float32), (128, 128), interpolation=cv2.INTER_CUBIC) * a for q, a in ((6, 6), (24, 5), (64, 4)))
        t = np.clip(np.array(base)[None, None] + n[..., None], 0, 255).astype(np.uint8).copy()
        for _ in range(marks):
            x, y, a, l = *rng.integers(0, 128, 2), rng.uniform(-.5, .5), rng.integers(5, 26)
            cv2.line(t, (int(x), int(y)), (int(x + l * math.cos(a)), int(y + l * math.sin(a))), (118, 120, 124), 1, cv2.LINE_AA)
        return t
    im = np.zeros((256, 256, 3), np.uint8)
    im[:128, :128], im[128:, :128] = worn((44, 46, 50), 9), worn((104, 106, 110), 12)
    im[:, 128:] = (5, 8, 9)
    f = io.BytesIO()
    Image.fromarray(im).save(f, 'PNG')
    return f.getvalue()
