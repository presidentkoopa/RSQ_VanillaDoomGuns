"""What Castlevania: Simon's Destiny has on its walls. Drawn new; docs/mods/castlevania/KIT.md says which picture each came from. Its Latin is left on its wall."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
F = lambda m: m.astype(np.float32) / 255
W = (-1.75, 1.75)
TAU = 2 * math.pi
ROMAN = ('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')


def numeral(b, m, text, at, turn, tall, w, on=255):
    """A clock's number, its foot to the middle: bars, no serifs, as they are sawn out of brass."""
    wide = dict(I=.26, V=.66, X=.66)
    n = sum(wide[c] for c in text)
    d, u = np.array([math.cos(turn), math.sin(turn)]), np.array([-math.sin(turn), math.cos(turn)])
    p = lambda x, z: np.asarray(at) + d * x * tall + u * z * tall
    x = -n / 2
    for c in text:
        q = wide[c]
        for a, z in dict(I=[((q / 2, -.5), (q / 2, .5))], V=[((.08, .5), (q / 2, -.5)), ((q - .08, .5), (q / 2, -.5))], X=[((.08, .5), (q - .08, -.5)), ((q - .08, .5), (.08, -.5))])[c]:
            _line(b, m, [p(x + a[0], a[1]), p(x + z[0], z[1])], w, on=on)
        x += q


def dial(b, m, c, r0, r1, w):
    """The tower's open dial: two rings and what stands between them."""
    for q in (r0, r1):
        _dot(b, m, c, q, line=w)
    for k in range(12):
        a = math.pi / 2 - TAU * k / 12
        numeral(b, m, ROMAN[k], np.asarray(c) + (r0 + r1) / 2 * np.array([math.cos(a), math.sin(a)]), a - math.pi / 2, (r1 - r0) * 1.02, w * .85)


def hand(b, m, c, a, L, w):
    """A spade-headed hand, a tail behind the pin."""
    d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    c = np.asarray(c, float)
    _line(b, m, [c - d * L * .22, c + d * L * .70], w * 1.2, w * .7)
    _poly(b, m, C(c + d * L * .60, c + d * L * .72 + n * w * 1.9, c + d * L, c + d * L * .72 - n * w * 1.9))
    _dot(b, m, c, w * 1.7)


def cog(b, m, c, r, n, tooth=.14, holes=0, hub=.30, spokes=0, turn=0.0):
    """A wheel with square teeth."""
    P = []
    for k in range(n):
        for q, a in ((r, -.27), (r * (1 + tooth), -.17), (r * (1 + tooth), .17), (r, .27)):
            t = TAU * (k + a) / n + turn
            P.append((c[0] + q * math.cos(t), c[1] + q * math.sin(t)))
    _poly(b, m, P)
    if spokes:
        _dot(b, m, c, r * .78, 0)
        for k in range(spokes):
            t = TAU * k / spokes + turn
            _line(b, m, [c, (c[0] + r * .84 * math.cos(t), c[1] + r * .84 * math.sin(t))], r * .17)
        _dot(b, m, c, r * hub)
    for k in range(holes):
        t = TAU * (k + .5) / holes + turn
        _dot(b, m, (c[0] + r * .60 * math.cos(t), c[1] + r * .60 * math.sin(t)), r * .15, 0)
    _dot(b, m, c, r * .11, 0)


def tower_dial(b):
    m = _new(b)
    dial(b, m, (0, 0), 1.02, 1.66, .085)
    hand(b, m, (0, 0), math.radians(118), .92, .075), hand(b, m, (0, 0), math.radians(24), .70, .085)
    b.put('inlay', F(m))


def works(b):
    """Behind a panel in the tower: wheels that all turn each other."""
    b.border(box((-1.85, 1.85), (-1.85, 1.85)), .06, .05)
    m = _new(b)
    for c, r, n, k in (((-.52, .48), .98, 18, dict(spokes=6)), ((.98, -.36), .64, 12, dict(holes=5, turn=.12)), ((-.42, -1.06), .46, 9, dict(spokes=4, turn=.3)), ((1.12, 1.10), .40, 8, dict(holes=4, turn=.2))):
        cog(b, m, c, r, n, **k)
    lay(b, m, 'raised', box((-1.72, 1.72), (-1.72, 1.72)), mat=False)


def moons(b):
    """What you choose at the start: no moon, a sliver, a full one, and the red one that is the worst. Tide-line under each."""
    m, l = _new(b), _new(b)
    r = .66
    at = [(-.88, .88), (.88, .88), (-.88, -.88), (.88, -.88)]
    _dot(b, m, at[0], r, line=.06)
    _dot(b, m, at[1], r), _dot(b, m, (at[1][0] + .30, at[1][1] + .12), r * .92, 0)
    _dot(b, m, at[2], r)
    for x, z, q in ((-.22, .20, .15), (.24, -.08, .11), (-.05, -.32, .13), (.30, .30, .07), (-.40, -.12, .07)):
        _dot(b, l, (at[2][0] + x, at[2][1] + z), q)
    k_ = _new(b)
    _dot(b, k_, at[3], r)
    c = np.array(at[3])
    for k, (x, L) in enumerate(((-.42, .22), (-.24, .44), (-.06, .30), (.14, .56), (.34, .26))):                     # it bleeds
        z = -math.sqrt(max(r * r - x * x, 0))
        _line(b, k_, [c + (x, z + .10), c + (x, z - L)], .10, .05), _dot(b, k_, c + (x, z - L), .055)
    b.put('inlay', F(m) * (1 - F(l))), b.put('cut', F(l)), b.put('raised', F(k_))


def leading(b):
    """A chapel window: a cross, and light cut in splinters behind it, held in lead."""
    m = _new(b)
    c = np.array((0, .42))
    for k in range(14):
        a = TAU * (k + .5) / 14
        d = np.array([math.cos(a), math.sin(a)])
        _line(b, m, [c + d * .3, c + d * 4], .055)
    for q in (.98, 1.72):
        P = [c + q * (1 + .10 * (-1) ** k) * np.array([math.cos(TAU * (k + .5) / 14), math.sin(TAU * (k + .5) / 14)]) for k in range(15)]
        _line(b, m, P, .05)
    for on, g in ((255, .30), (0, .225)):
        _poly(b, m, box((-g, g), (-1.70, 1.62)), on), _poly(b, m, box((-1.12 - g / 4, 1.12 + g / 4), (.42 - g, .42 + g)), on)
    b.put('inlay', (1 - F(m)) * np.clip((b.inside(box((-1.75, 1.75), (-1.75, 1.75))) - .01) * 40, 0, 1))         # the light is what is painted in; the lead is the iron under it


def lancets(b, xr=W, foot=-1.6, n=3):
    """Blind windows: three pointed arches on thin shafts, a trefoil over each, a course of dog-teeth above."""
    m = _new(b)
    s = (xr[1] - xr[0]) / n
    for k in range(n):
        x0, x1 = xr[0] + k * s + .07, xr[0] + (k + 1) * s - .07
        x, top = (x0 + x1) / 2, 1.05
        for e, on in ((0, 255), (.10, 0), (.17, 255), (.24, 0)):
            a, z = (x1 - x0) / 2 - e, .10
            _poly(b, m, [(x - a, foot + e), *[(x - a + 2 * a * (1 - math.cos(t)) , z + 2 * a * math.sin(t)) for t in np.linspace(0, math.pi / 3, 12)], *[(x + a - 2 * a * (1 - math.cos(t)), z + 2 * a * math.sin(t)) for t in np.linspace(math.pi / 3, 0, 12)], (x + a, foot + e)], on)
        for t in (90, 210, 330):
            _dot(b, m, (x + .10 * math.cos(math.radians(t)), .44 + .10 * math.sin(math.radians(t))), .10)
        _line(b, m, [(x, foot + .2), (x, .22)], .055)
    for k in range(12):
        x = xr[0] + (k + .5) * (xr[1] - xr[0]) / 12
        _poly(b, m, [(x - .12, 1.38), (x + .12, 1.38), (x, 1.62)])
    for z in (1.30, 1.70):
        _line(b, m, [(xr[0], z), (xr[1], z)], .055)
    lay(b, m, 'raised', box((-1.85, 1.85), (-1.8, 1.82)), mat=False)


def _skull(b, m, l, c, r):
    u = lambda x, z: (c[0] + r * x, c[1] + r * z)
    _poly(b, m, C(u(0, 1.0), u(.62, .82), u(.86, .30), u(.66, -.16), u(.40, -.34), u(.36, -.84), u(0, -.92), u(-.36, -.84), u(-.40, -.34), u(-.66, -.16), u(-.86, .30), u(-.62, .82)))
    for s in (1, -1):
        _poly(b, l, C(u(s * .14, .12), u(s * .34, .32), u(s * .58, .16), u(s * .46, -.10), u(s * .24, -.10)))
    _poly(b, l, [u(0, .02), u(.10, -.24), u(-.10, -.24)])
    for k in (-.18, 0, .18):
        _line(b, l, [u(k, -.50), u(k, -.88)], r * .06)


def bone_niche(b):
    """The dungeon wall: heads on shelves, long bones between, bars across."""
    m, l, g = _new(b), _new(b), _new(b)
    for z in (1.10, 0, -1.10):
        for k, x in enumerate((-1.22, -.42, .42, 1.22)):
            _skull(b, m, l, (x + .05 * (-1) ** k, z + .04 * (-1) ** (k + int(z * 3))), .40)
    for z in (.55, -.55, 1.66, -1.66):
        _line(b, m, [(-1.6, z - .02), (1.6, z + .02)], .10)
        for x in (-1.6, 1.6):
            for q in (.055, -.055):
                _dot(b, m, (x, z + q), .075)
    for x in (-.82, 0, .82):
        _line(b, g, [(x, -1.8), (x, 1.8)], .075)
    a = F(m) * (1 - F(g))
    lay(b, a, 'raised', box((-1.85, 1.85), (-1.85, 1.85)), mat=False)
    b.put('cut', F(l) * a), b.put('inlay', F(g))


def bats(b):
    """They come out when you open the wrong door: seven, big ones near."""
    m = _new(b)
    for x, z, r, t in ((-.62, .70, .98, -10), (.86, -.12, .74, 14), (-.72, -.78, .56, 8), (1.10, 1.22, .42, -18), (.36, -1.30, .44, -6), (-1.40, -.02, .30, 20), (1.32, -1.12, .28, 0)):
        c, a = np.array((x, z)), math.radians(t)
        u = lambda p, q: c + r * np.array([p * math.cos(a) - q * math.sin(a), p * math.sin(a) + q * math.cos(a)])
        half = [(0, .10), (.05, .24), (.10, .11), (.20, .10), (.36, .36), (.60, .44), (1.0, .20), (.82, .14), (.74, -.10), (.58, .02), (.46, -.18), (.30, -.04), (.14, -.24), (0, -.34)]
        _poly(b, m, [u(*p) for p in half] + [u(-p, q) for p, q in half[::-1]])
    b.put('inlay', F(m))


def cobweb(b):
    """A corner nobody dusts."""
    m = _new(b)
    c = np.array((-1.85, 1.85))
    A = np.radians((-3, -17, -31, -46, -60, -75, -88))
    R = (3.3, 3.0, 3.35, 3.1, 3.3, 2.9, 3.2)
    for a, r in zip(A, R):
        _line(b, m, [c, c + r * np.array([math.cos(a), math.sin(a)])], .040, .022)
    for q in (.16, .30, .44, .58, .73, .90):
        for a0, a1, r0, r1 in zip(A, A[1:], R, R[1:]):
            p, s = c + r0 * q * np.array([math.cos(a0), math.sin(a0)]), c + r1 * q * np.array([math.cos(a1), math.sin(a1)])
            _line(b, m, S(p, (p + s) / 2 * .93 + c * .07, s), .026)
    p = c + 2.0 * np.array([math.cos(math.radians(-46)), math.sin(math.radians(-46))])
    _line(b, m, [p, p + (0, -1.0)], .018), _dot(b, m, p + (0, -1.08), .10), _dot(b, m, p + (0, -.92), .06)
    for s in (1, -1):
        for k in range(4):
            q = p + (0, -1.02)
            _line(b, m, S(q, q + (s * .16, .12 - .07 * k), q + (s * .26, -.06 - .09 * k)), .022)
    b.put('inlay', F(m))


def blood_fall(b):
    """Thrown at a wall and left to run."""
    rng, m = np.random.default_rng(12), _new(b)
    c = np.array((0, .72))
    _poly(b, m, spline([c + (.46 + .16 * rng.normal()) * np.array([math.cos(a), .8 * math.sin(a)]) for a in np.linspace(0, TAU, 14, endpoint=False)], 6, closed=True))
    for a in rng.uniform(0, TAU, 26):
        L = rng.uniform(.55, 1.05)
        d = np.array([math.cos(a), math.sin(a) * .8])
        _line(b, m, [c + d * .3, c + d * L], .10, .02), _dot(b, m, c + d * (L + rng.uniform(.04, .16)), rng.uniform(.02, .06))
    for x, L in ((-.46, 1.1), (-.30, 1.9), (-.12, 1.45), (.04, 2.2), (.20, 1.2), (.34, 1.75), (.50, .9)):
        z = c[1] - .2
        _line(b, m, S((x, z), (x + .02, z - L * .5), (x - .01, z - L)), np.linspace(.15, .07, 21)), _dot(b, m, (x - .01, z - L), .062)
    b.put('inlay', F(m))


def ivy(b):
    """It has the window by now: a stem and its leaves, each with five points."""
    m, l = _new(b), _new(b)
    for P, n in ((((-1.5, 1.8), (-1.15, .9), (-1.35, .0), (-.85, -.8), (-1.05, -1.7)), 11), (((-1.2, 1.7), (-.2, 1.35), (.5, 1.5), (1.2, 1.1), (1.35, .2)), 11), (((-1.2, .5), (-.4, .35), (.1, -.25), (.75, -.35)), 7)):
        Q = S(*P)
        _line(b, m, Q, .055, .03)
        for i, k in enumerate(np.linspace(2, len(Q) - 2, n).astype(int)):
            d = Q[k] - Q[k - 1]
            a = math.atan2(d[1], d[0]) + (1.15 if i % 2 else -1.15)
            r = .30 - .006 * i
            o = Q[k] + r * .75 * np.array([math.cos(a), math.sin(a)])
            u = lambda x, y: o + r * np.array([x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)])
            _poly(b, m, [u(-.62, 0), u(-.72, .42), u(-.22, .44), u(-.10, .92), u(.32, .46), u(1.05, 0), u(.32, -.46), u(-.10, -.92), u(-.22, -.44), u(-.72, -.42)])
            for y in (0, .52, -.52):
                _line(b, l, [u(-.5, 0), u(.75 if not y else .05, y)], .018)
    b.put('inlay', F(m) * (1 - F(l)))


def false_wall(b):
    """You hit the wall there, and there is dinner in it."""
    m, l, k_ = _new(b), _new(b), _new(b)
    for r in range(8):
        for k in range(-1, 5):
            x, z = -1.85 + k * .93 + (.46 if r % 2 else 0), -1.80 + r * .455
            _poly(b, m, box((max(x, -1.82), min(x + .87, 1.82)), (z, z + .395))) if x + .87 > -1.8 and x < 1.8 else None
    hole = C((-.92, .10), (-.70, .72), (-.10, .92), (.52, .76), (.98, .24), (.80, -.44), (.22, -.80), (-.52, -.70))
    _poly(b, l, hole)
    for P in (((.9, .5), (1.25, .8), (1.2, 1.2), (1.6, 1.5)), ((-.8, -.5), (-1.1, -.8), (-1.0, -1.2), (-1.4, -1.6)), ((-.8, .5), (-1.2, .7), (-1.5, .55)), ((.5, -.7), (.7, -1.1), (.55, -1.5))):
        _line(b, l, P, .07, .02)
    _poly(b, k_, C((-.42, -.10), (-.30, .28), (.08, .40), (.40, .20), (.42, -.14), (.10, -.36), (-.24, -.34)))
    _line(b, k_, [(.34, .16), (.70, .42)], .10)
    for q in ((.66, .48), (.76, .38)):
        _dot(b, k_, q, .085)
    a = F(m) * (1 - F(l))
    b.put('raised', a), b.put('ground', F(l)), b.put('inlay', F(k_))


def coffin_lid(b):
    """Whose it is does not need writing."""
    m = _new(b)
    P = np.array([(-.62, 1.78), (.62, 1.78), (1.10, .84), (.58, -1.78), (-.58, -1.78), (-1.10, .84)])
    _poly(b, m, P), _poly(b, m, P * .92, 0), _poly(b, m, P * .84), _poly(b, m, P * .81, 0)
    _line(b, m, [(0, -1.10), (0, 1.22)], .13), _line(b, m, [(-.50, .62), (.50, .62)], .13)
    for q in ((0, 1.24), (-.52, .62), (.52, .62), (0, -1.12)):
        _poly(b, m, [(q[0], q[1] + .15), (q[0] + .15, q[1]), (q[0], q[1] - .15), (q[0] - .15, q[1])])
    b.put('inlay', F(m))


def spear_rail(b, xr=W):
    """The gate: spears, two rails, a barb on every one."""
    m = _new(b)
    for z in (-1.0, .72):
        _line(b, m, [(xr[0], z), (xr[1], z)], .13)
    for k in range(5):
        x = xr[0] + .2 + k * (xr[1] - xr[0] - .4) / 4
        _line(b, m, [(x, -1.75), (x, 1.0)], .10)
        _poly(b, m, [(x, 1.80), (x + .20, 1.18), (x + .08, 1.24), (x, .98), (x - .08, 1.24), (x - .20, 1.18)])
        for z in (-1.0, .72):
            _dot(b, m, (x, z), .11)
        _line(b, m, [(x - .15, -.14), (x + .15, -.14)], .06)
    b.put('inlay', F(m))


def slates(b):
    """The hall's floor going under: blue pile, then pale lozenges climbing out of it, cracked."""
    m, l = _new(b), _new(b)
    rng = np.random.default_rng(5)
    s = .60
    for j in range(-4, 5):
        for i in range(-4, 5):
            x, z = (i + (j % 2) * .5) * s, j * s / 2 - .3
            if (z < -.1 + .55 * math.sin(i * 2.1 + 1)) and abs(x) < 1.7 and z > -1.75:
                g = .265 * (1 if (i + j) % 3 else .92)
                _poly(b, m, [(x, z + g), (x + g, z), (x, z - g), (x - g, z)])
                if rng.random() < .35:
                    _line(b, l, [(x - g * .6, z + rng.uniform(-.1, .1)), (x, z), (x + g * .5, z + rng.uniform(-.12, .12))], .022)
    b.put('raised', F(m) * (1 - F(l)))


_f, _p = dict(proud='own'), lambda *c: dict(paint=True, gold=c)
SHEET = dict(tower_dial=(tower_dial, 'tower_brick', 0, dict(gold=(.92, .60, .18))), works=(works, 'clock_brass', 0, dict(proud='own', stand=.12)), moons=(moons, 'atrium_marble', 0, dict(paint=True, gold=(.80, .80, .72), proud=(.46, .006, .010), polish=1.6)), leading=(leading, 'spear_iron', 0, dict(paint=True, gold=(.90, .36, .025), wake=(1.0, .42, .03), power=1.2)),
             lancets=(lancets, 'castle_stone', 0, dict(proud='own', stand=.16)), bone_niche=(bone_niche, 'crypt_bone', 0, dict(proud='own', paint=True, gold=(.020, .018, .020), stand=.18)), bats=(bats, 'stage_velvet', 0, _p(.008, .006, .010)), cobweb=(cobweb, 'gargoyle_slate', 0, _p(.62, .62, .64)),
             blood_fall=(blood_fall, 'castle_stone', 0, _p(.34, .004, .008)), ivy=(ivy, 'castle_stone', 0, _p(.030, .150, .045)), false_wall=(false_wall, 'gargoyle_slate', 0, dict(proud=(.20, .050, .036), polish=1.4, paint=True, gold=(.56, .24, .06), stand=.16)), coffin_lid=(coffin_lid, 'coffin_marble', 0, dict(gold=(.95, .72, .32))),
             spear_rail=(spear_rail, 'bell_teal', 0, _p(.012, .010, .012)), slates=(slates, 'coffin_marble', 0, dict(proud=(.50, .50, .52), polish=.95, stand=.08)))
