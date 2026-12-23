"""What hangs on Castle Wolfenstein's walls, drawn new: its birds and beasts, its plates that say no, its lifts and doors, what prisoners scratched.

No party's or regiment's sign is in here and none goes in: the eagle is a herald's, the medal is made up, the keys and wolves are the castle's own.
Where each comes from: docs/mods/wolf/KIT.md."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
T = np.linspace


def _in(c, r):
    c = np.asarray(c, float)
    return lambda x, y: c + r * np.array([x, y])


def _done(b, m, l, into):
    a = lay(b, m, into)
    if l is not None:
        b.put('cut', l.astype(np.float32) / 255 * a)


def _dark(b, m, P):
    b.put('ground', b.fill(P) * (1 - m.astype(np.float32) / 255))


def _ring(c, r, n=80):
    return [(c[0] + r * math.sin(a), c[1] + r * math.cos(a)) for a in T(0, 2 * math.pi, n, endpoint=False)]


# ================================================================ a broad pen, held still: black letter
def nib(b, m, P, w, lean=38.0, on=255):
    """A line drawn with a flat pen w wide that never turns: thick one way, a hair the other."""
    P = np.asarray(P, float)
    d = w / 2 * np.array([math.cos(math.radians(lean)), math.sin(math.radians(lean))])
    for p, q in zip(P, P[1:]):
        _poly(b, m, [p - d, p + d, q + d, q - d], on)
    _line(b, m, P, w * .17, on=on)


FIGURES = {'0': '.5,.96 .12,.72 .12,.26 .5,.04 .88,.26 .88,.72 .5,.96', '1': '.16,.76 .52,.98 .52,.10 .30,.02|.52,.10 .76,.02', '2': '.10,.74 .36,.98 .80,.80 .74,.54 .08,.08 .30,.12 .56,.02 .92,.14', '3': '.12,.86 .44,.98 .80,.78 .40,.56 .84,.36 .70,.12 .34,.02 .08,.16',
           '4': '.62,.98 .08,.34 .94,.34|.66,.64 .66,.02', '5': '.86,.98 .24,.92 .20,.56 .58,.62 .88,.36 .62,.08 .28,.02 .10,.14', '6': '.84,.96 .34,.74 .12,.32 .42,.03 .86,.24 .66,.52 .18,.40', '7': '.08,.86 .30,.94 .60,.88 .92,.96 .52,.46 .44,.02|.24,.50 .74,.50',
           '8': '.50,.98 .16,.76 .82,.32 .50,.03 .14,.28 .84,.74 .50,.98', '9': '.16,.06 .62,.22 .88,.66 .58,.97 .14,.76 .34,.48 .82,.60', '-': '.15,.50 .85,.50', '.': '.40,.10 .60,.10', '/': '.10,.0 .90,1'}


def figures(b, text, at, tall, into='raised', w=.20):
    """Gothic numbers, middle at `at`."""
    m = _new(b)
    s = tall * .74
    x = at[0] - s * len(text) / 2
    for ch in text:
        for q in FIGURES.get(ch, '').split('|'):
            if q:
                P = [np.array([float(v) for v in p.split(',')]) * (tall * .60, tall) + (x + tall * .07, at[1] - tall / 2) for p in q.split(' ')]
                nib(b, m, P, tall * w)
        x += s
    return lay(b, m, into)


# ================================================================ the herald's
def eagle(b, c, r, into='raised'):
    """Spread on a banner, looking over its shoulder, a keyhole for a heart."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for s in (1, -1):
        for k in range(8):                                    # the long feathers, each a leaf, hung from the bent arm
            a = math.radians(74 - 21 * k)
            o = np.array([s * (.30 + .045 * k), .36 - .085 * k])
            L = .62 - .035 * abs(k - 2.5)
            d, n = np.array([s * math.cos(a), math.sin(a)]), np.array([-s * math.sin(a), math.cos(a)])
            f = lambda t, q: u(*(o + d * t * L + n * q))
            _poly(b, m, C(f(0, -.05), f(.45, -.075), f(.88, -.070), f(1.0, .0), f(.88, .070), f(.45, .075), f(0, .05)))
            _line(b, l, [f(.10, 0), f(.88, 0)], r * .014)
            for t in (.35, .55, .75):
                _line(b, l, [f(t, 0), f(t - .10, .055)], r * .010), _line(b, l, [f(t, 0), f(t - .10, -.055)], r * .010)
        _line(b, m, S(u(s * .12, .22), u(s * .30, .50), u(s * .52, .36), u(s * .62, .02)), r * .15, r * .07)
        _line(b, m, S(u(s * .14, -.42), u(s * .30, -.52), u(s * .42, -.62)), r * .12, r * .06)      # thighs and talons
        for h in (-.55, -.05, .45, 1.0):
            _line(b, m, S(u(s * .42, -.62), u(s * (.42 + .16 * math.cos(h - .8)), -.62 + .16 * math.sin(h - .8)), u(s * (.42 + .22 * math.cos(h - 1.1)), -.62 + .22 * math.sin(h - 1.1))), r * .040, r * .010)
        for k in range(3):                                    # tail
            _poly(b, m, C(u(s * .02 * k, -.46), u(s * (.07 + .13 * k), -.72), u(s * (.09 + .17 * k), -.96 + .06 * k), u(s * (.0 + .12 * k), -.90 + .04 * k)))
            _line(b, l, [u(s * .03 * k, -.52), u(s * (.06 + .14 * k), -.88 + .05 * k)], r * .012)
    _poly(b, m, C(u(0, .42), u(-.19, .28), u(-.21, -.06), u(-.12, -.44), u(0, -.56), u(.12, -.44), u(.21, -.06), u(.19, .28)))
    _line(b, m, S(u(0, .32), u(-.035, .56), u(.02, .72)), r * .30, r * .24), _dot(b, m, u(.02, .74), r * .148)
    _poly(b, m, S(u(.10, .82), u(.24, .80), u(.31, .68), u(.27, .60)).tolist() + S(u(.25, .68), u(.18, .69), u(.10, .66)).tolist())
    _dot(b, m, u(.065, .765), r * .032, 0), _dot(b, m, u(.065, .765), r * .016)
    for k in range(4):
        _line(b, l, S(u(-.10 + .02 * k, .68 - .07 * k), u(-.02, .60 - .07 * k), u(.08, .63 - .07 * k)), r * .012)
    for y in (-.20, -.30, -.40):
        for x in (-.08, .0, .08):
            _line(b, l, S(u(x - .035, y + .03), u(x, y), u(x + .035, y + .03)), r * .012)
    _poly(b, m, C(u(0, .20), u(-.095, .12), u(-.07, -.10), u(0, -.15), u(.07, -.10), u(.095, .12)), 0), _poly(b, m, C(u(0, .17), u(-.072, .105), u(-.05, -.08), u(0, -.12), u(.05, -.08), u(.072, .105)))
    _dot(b, m, u(0, .065), r * .030, 0), _poly(b, m, [u(-.012, .06), u(.012, .06), u(.024, -.05), u(-.024, -.05)], 0)
    _done(b, m, l, into)


def banner(b, c, r, into='raised'):
    """What the eagle hangs on: a shield of cloth on a rod."""
    m, u = _new(b), _in(c, r)
    P = [(-.92, .90), (.92, .90), (.92, -.56), (0, -.98), (-.92, -.56)]
    for q, on in ((1.0, 255), (.945, 0), (.90, 255), (.875, 0)):
        _poly(b, m, [u(x * q, (y + .02) * q) for x, y in P], on)
    _line(b, m, [u(-1.0, .95), u(1.0, .95)], r * .055)
    for s in (1, -1):
        _dot(b, m, u(s * 1.02, .95), r * .05)
    _dark(b, m, [u(x * .9, y * .9) for x, y in P])
    return lay(b, m, into)


def wolf(b, c, r, into='raised'):
    """The beast the castle is named for: its head torn off at the neck, as heralds have it, snarling."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, [u(*p) for p in S((-.52, .98), (-.42, .70), (-.18, .56), (.10, .50), (.34, .40), (.62, .30), (.88, .24), (.95, .14), (.90, .02), (.74, -.04)).tolist() + S((.52, -.06), (.36, -.09), (.26, -.13)).tolist() + S((.40, -.24), (.56, -.26), (.70, -.28), (.72, -.38), (.60, -.46), (.36, -.48), (.16, -.44), (.04, -.52)).tolist()
                 + [(.10, -.72), (-.04, -.66), (-.02, -.92), (-.18, -.78), (-.24, -1.0), (-.36, -.80), (-.50, -.98), (-.54, -.74), (-.72, -.84), (-.70, -.58), (-.90, -.56), (-.80, -.34), (-.98, -.22), (-.82, -.08), (-.96, .10), (-.78, .18), (-.84, .40), (-.66, .42), (-.68, .66), (-.56, .66)]])
    _poly(b, m, [u(-.18, .54), u(-.20, .92), u(.02, .56)])                 # the other ear
    _poly(b, m, C(u(.30, .24), u(.39, .30), u(.47, .245), u(.38, .20)), 0), _dot(b, m, u(.395, .245), r * .028)
    _line(b, l, S(u(.22, .29), u(.36, .35), u(.54, .27)), r * .035, r * .012), _line(b, l, S(u(.56, .13), u(.68, .17), u(.80, .13)), r * .014)
    _poly(b, m, C(u(.82, .17), u(.92, .16), u(.90, .07), u(.83, .09)), 0)
    for x, h in ((.74, .16), (.63, .10), (.54, .09), (.46, .08), (.38, .07)):
        _poly(b, m, [u(x - .038, -.02), u(x + .038, -.02), u(x - .005, -.03 - h)])
    for x, h in ((.64, .13), (.54, .08), (.46, .07), (.38, .06)):
        _poly(b, m, [u(x - .030, -.28), u(x + .030, -.28), u(x + .004, -.28 + h)])
    _line(b, l, S(u(-.42, .82), u(-.34, .66), u(-.22, .60)), r * .035, r * .010)
    for P in (((-.10, .36), (-.34, .22), (-.42, .02)), ((-.02, .18), (-.26, .02), (-.32, -.20)), ((.06, .02), (-.14, -.16), (-.18, -.38)), ((-.34, .50), (-.56, .30), (-.62, .08)), ((-.46, -.08), (-.60, -.26), (-.60, -.50)), ((-.30, -.32), (-.40, -.50), (-.38, -.70)), ((-.10, -.44), (-.18, -.58), (-.14, -.76)), ((.12, .34), (.02, .26), (.04, .16)), ((.10, -.20), (.02, -.30), (.05, -.40))):
        _line(b, l, S(*[u(*p) for p in P]), r * .034, r * .008)
    _done(b, m, l, into)


def medal(b, c, r, number='9', into='raised'):
    """For nothing anybody did: a star of eight in an oak wreath, a number on it."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for s in (1, -1):
        for k in range(8):                                    # oak leaves up both sides, acorns between
            a = math.radians(-78 + 21 * k)
            o = np.array([s * .80 * math.cos(a), .80 * math.sin(a)])
            d = np.array([-s * math.sin(a - .35), math.cos(a - .35)])
            n = np.array([d[1], -d[0]])
            f = lambda t, q: u(*(o + d * (t - .5) * .36 + n * q))
            _poly(b, m, C(f(0, 0), f(.18, .055), f(.28, .035), f(.42, .095), f(.54, .060), f(.70, .100), f(.82, .055), f(1.05, .0), f(.82, -.055), f(.70, -.100), f(.54, -.060), f(.42, -.095), f(.28, -.035), f(.18, -.055)))
            _line(b, l, [f(.05, 0), f(.92, 0)], r * .014)
            for t in (.38, .66):
                _line(b, l, [f(t, 0), f(t + .10, .055)], r * .010), _line(b, l, [f(t, 0), f(t + .10, -.055)], r * .010)
            if k % 2:
                e = o * .84
                _dot(b, m, u(*e), r * .045), _line(b, l, [u(*(e - n * .045)), u(*(e + n * .045))], r * .012)
    for k in range(8):
        a = math.pi * k / 4
        L = .66 if k % 2 == 0 else .50
        d, n = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
        for q in (.0,):
            _poly(b, m, [u(0, 0), u(*(d * .28 + n * .115)), u(*(d * L)), u(*(d * .28 - n * .115))])
        _line(b, l, [u(*(d * .26)), u(*(d * L * .97))], r * .013)
    _dot(b, m, c, r * .31, 0), _dot(b, m, c, r * .28), _dot(b, m, c, r * .245, 0)
    _line(b, m, S(u(-.16, -.86), u(0, -.92), u(.16, -.86)), r * .07), _line(b, m, S(u(-.10, -.94), u(0, -.86), u(.10, -.94)), r * .05)
    _dark(b, m, _ring(c, r * .26))
    _done(b, m, l, into)
    figures(b, number, (c[0], c[1]), r * .32 if len(number) < 2 else r * .24, into)


def keys(b, c, r, into='raised'):
    """The gold one and the silver one, crossed."""
    m, l = _new(b), _new(b)
    for s in (1, -1):
        d, n = np.array([s * .70, .714]), np.array([.714, -s * .70])
        f = lambda t, q: np.asarray(c, float) + r * (d * t + n * q)
        if s < 0:
            _line(b, m, [f(-.62, 0), f(.42, 0)], r * .24, on=0)
        _line(b, m, [f(-.98, 0), f(.44, 0)], r * .10)
        for t in (.40, .30, -.50):
            _line(b, m, [f(t, -.085), f(t, .085)], r * .055)
        for a in range(3):                                    # a bow of three rings
            q = f(.66 + .15 * math.cos(2.094 * a), .17 * math.sin(2.094 * a) * 1.1)
            _dot(b, m, q, r * .165)
        for a in range(3):
            q = f(.66 + .15 * math.cos(2.094 * a), .17 * math.sin(2.094 * a) * 1.1)
            _dot(b, m, q, r * .088, 0)
        k = -s
        _poly(b, m, [f(-.94, 0), f(-.94, k * .34), f(-.82, k * .34), f(-.82, k * .22), f(-.76, k * .22), f(-.76, k * .34), f(-.62, k * .34), f(-.62, k * .16), f(-.56, k * .16), f(-.56, 0)])
        _dot(b, m, f(-.99, 0), r * .062)
        _line(b, l, [f(-.50, 0), f(.26, 0)], r * .018)
    _done(b, m, l, into)


# ================================================================ walls and doors
def blocks(b, xr, zr, size=.75, seed=4, into='raised', gap=.055, keep=None):
    """The castle's wall: stones of every size fitted to each other, none in a row for long. keep: an outline they stop at."""
    rng, m = np.random.default_rng(seed), _new(b)
    k = size / 3
    nx, nz = max(3, round((xr[1] - xr[0]) / k)), max(3, round((zr[1] - zr[0]) / k))
    sx, sz = (xr[1] - xr[0]) / nx, (zr[1] - zr[0]) / nz
    G = -np.ones((nz, nx), int)
    S_ = [(4, 3), (3, 4), (5, 2), (3, 3), (4, 2), (2, 4), (3, 2), (2, 3), (2, 2), (1, 3), (3, 1), (2, 1), (1, 2), (1, 1)]
    i = 0
    for j in range(nz):
        for q in range(nx):
            if G[j, q] >= 0:
                continue
            for a, h in sorted(S_, key=lambda t: -t[0] * t[1] * rng.uniform(.3, 1)):
                if j + h <= nz and q + a <= nx and (G[j:j + h, q:q + a] < 0).all():
                    G[j:j + h, q:q + a] = i
                    x0, x1, z0, z1 = xr[0] + q * sx, xr[0] + (q + a) * sx, zr[0] + j * sz, zr[0] + (j + h) * sz
                    g = gap / 2
                    w = lambda: rng.uniform(-.25, .6) * gap
                    c = min(x1 - x0, z1 - z0) * .16
                    _poly(b, m, spline([(x0 + g + w() + c, z0 + g + w()), (x1 - g - w() - c, z0 + g + w()), (x1 - g - w(), z0 + g + c), (x1 - g - w(), z1 - g - c), (x1 - g - c, z1 - g - w()), (x0 + g + c, z1 - g - w()), (x0 + g + w(), z1 - g - c), (x0 + g + w(), z0 + g + c)], 3, closed=True))
                    i += 1
                    break
    if keep is not None:
        m = np.minimum(m, 255 - (b.fill(keep) * 255).astype(np.uint8))
    _dark(b, m, box(xr, zr))
    return lay(b, m, into)


def niche(b, c, r, into='raised'):
    """An arch of wedge stones let into the wall: whatever goes in it, goes in the dark."""
    m, u = _new(b), _in(c, r)
    n = 9
    for k in range(n):
        a0, a1 = math.pi * k / n + .035, math.pi * (k + 1) / n - .035
        f = lambda a, q: u(-q * math.cos(a), .10 + q * math.sin(a))
        q = 1.0 if k != n // 2 else 1.10
        _poly(b, m, [f(a0, .66), f(a0, q * .98), f(a1, q * .98), f(a1, .66)])
    for s in (1, -1):
        for j in range(3):
            _poly(b, m, [u(s * .66, .06 - .33 * j), u(s * (.98 if j % 2 else .92), .06 - .33 * j), u(s * (.98 if j % 2 else .92), -.22 - .33 * j), u(s * .66, -.22 - .33 * j)])
    _poly(b, m, [u(-1.02, -.92), u(1.02, -.92), u(1.02, -1.04), u(-1.02, -1.04)])
    hole = [u(-.62, -.88)] + [u(-.62 * math.cos(a), .10 + .62 * math.sin(a)) for a in T(0, math.pi, 40)] + [u(.62, -.88)]
    _dark(b, m, hole)
    return lay(b, m, into)


def cell(b, xr, zr, bars=6, into='raised'):
    """A cell's door in its frame: bars, a rail across, the lock box."""
    m, l = _new(b), _new(b)
    x0, x1, z0, z1 = *xr, *zr
    w = (x1 - x0) * .06
    for P in (box((x0, x1), (z1 - w, z1)), box((x0, x1), (z0, z0 + w)), box((x0, x0 + w), zr), box((x1 - w, x1), zr)):
        _poly(b, m, P)
    s = (x1 - x0 - 2 * w) / (bars + 1)
    for k in range(bars):
        x = x0 + w + s * (k + 1)
        _poly(b, m, box((x - s * .17, x + s * .17), zr))
    for z in (z0 + (z1 - z0) * .20, z1 - (z1 - z0) * .16):
        _poly(b, m, box(xr, (z - w * .45, z + w * .45)))
        for k in range(bars):
            _dot(b, l, (x0 + w + s * (k + 1), z), w * .22)
    q, h = (x1 - x0) * .13, (z1 - z0) * .13
    c = (x1 - w * .8 - q * .6, (z0 + z1) / 2)
    _poly(b, m, box((c[0] - q - .02, c[0] + q + .02), (c[1] - h - .02, c[1] + h + .02)), 0), _poly(b, m, box((c[0] - q, c[0] + q), (c[1] - h, c[1] + h)))
    _dot(b, l, (c[0], c[1] + h * .22), q * .34), _poly(b, l, [(c[0] - q * .14, c[1] + h * .2), (c[0] + q * .14, c[1] + h * .2), (c[0] + q * .26, c[1] - h * .55), (c[0] - q * .26, c[1] - h * .55)])
    for dx in (-.76, .76):
        for dz in (-.80, .80):
            _dot(b, l, (c[0] + q * dx, c[1] + h * dz), q * .09)
    _dark(b, m, box(xr, zr))
    _done(b, m, l, into)


def vault(b, c, r, into='raised'):
    """The heavy lift door: four pressed wedges, rivets, a square lock at the crossing."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, box(*zip(u(-1, -1), u(1, 1)))), _poly(b, m, box(*zip(u(-.94, -.94), u(.94, .94))), 0), _poly(b, m, box(*zip(u(-.90, -.90), u(.90, .90))))
    for k in range(4):
        a = k * math.pi / 2
        f = lambda x, y: u(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))
        _poly(b, m, [f(-.46, .66), f(.46, .66), f(0, .22)], 0), _poly(b, m, [f(-.37, .625), f(.37, .625), f(0, .275)])
        for x, y in ((-.78, .78), (-.26, .78), (.26, .78), (.40, .40)):
            _dot(b, m, f(x, y), r * .062, 0), _dot(b, m, f(x, y), r * .046)
    _poly(b, m, box(*zip(u(-.13, -.16), u(.13, .16))), 0), _poly(b, m, box(*zip(u(-.105, -.135), u(.105, .135))))
    _dot(b, l, u(0, .035), r * .034), _line(b, l, [u(0, .03), u(0, -.075)], r * .030)
    _done(b, m, l, into)


def lift(b, c, r):
    """The lift's wall: which way, a hatch with a grip in it, a grating, a locker. The arrows go in as red paint (inlay)."""
    m, l, red, u = _new(b), _new(b), _new(b), _in(c, r)
    R = lambda x0, x1, y0, y1, on=255: _poly(b, m, box(*zip(u(x0, y0), u(x1, y1))), on)
    for y in (.68, -.68):
        R(-.20, .20, y - .19, y + .19), R(-.175, .175, y - .165, y + .165, 0), R(-.155, .155, y - .145, y + .145)
        s = 1 if y > 0 else -1
        _poly(b, red, [u(0, y + s * .11), u(-.115, y), u(-.045, y), u(-.045, y - s * .10), u(.045, y - s * .10), u(.045, y), u(.115, y)])
        for dx in (-.125, .125):
            for dz in (-.115, .115):
                _dot(b, l, u(dx, y + dz), r * .013)
    R(-.32, .32, -.36, .36), R(-.27, .27, -.31, .31, 0)
    P = [u(-.20, .06), u(-.20, -.18), u(.20, -.18), u(.20, .06)]
    for a, q in zip(P, P[1:]):
        _line(b, m, [a, q], r * .055)
    for x in (-.20, .20):
        _dot(b, m, u(x, .08), r * .05)
    R(-.96, -.44, .60, .92), R(-.92, -.48, .64, .88, 0)
    for k in range(7):
        x = -.88 + .06 * k
        R(x, x + .034, .66, .86)
    R(-.92, -.56, -.62, .34), R(-.885, -.595, -.585, .305, 0), R(-.87, -.61, -.57, .29)
    for k in range(5):
        _line(b, l, [u(-.83, .20 - .055 * k - .06), u(-.65, .20 - .055 * k)], r * .018)
    _dot(b, l, u(-.66, -.20), r * .022)
    for q in (.62, .80):                                      # pipes, strapped
        _line(b, m, [u(q, .98), u(q, .0 + (q - .62) * -.9)], r * .115), _line(b, m, S(u(q, .06 - (q - .62) * .9), u(q, -.06 - (q - .62) * 1.1), u(q - .10, -.14 - (q - .62) * 1.2)), r * .115)
        _line(b, m, [u(q - .10, -.14 - (q - .62) * 1.2), u(.46, -.14 - (q - .62) * 1.2)], r * .115)
    for z in (.72, .16):
        R(.50, .92, z - .045, z + .045), R(.52, .90, z - .012, z + .012, 0)
    b.put('ground', b.fill(box(*zip(u(-.27, -.31), u(.27, .31)))) * (1 - m.astype(np.float32) / 255) * .9)
    a = lay(b, m, 'raised')
    b.put('cut', l.astype(np.float32) / 255 * np.maximum(a, .6)), b.put('inlay', red.astype(np.float32) / 255)


def skull_course(b, xr, zr, into='raised'):
    """A course of the prison's stones with somebody's head in it."""
    m, l = _new(b), _new(b)
    x0, x1, z0, z1 = *xr, *zr
    h, c = z1 - z0, np.array([(x0 + x1) / 2, (z0 + z1) / 2])
    for z, q in ((z0 + h * .19, .012), (z1 - h * .19, .012)):
        _poly(b, m, box(xr, (z - h * .035, z + h * .035)))
    n = 3
    for row, z in enumerate((z0 + h * .07, z1 - h * .07)):
        for k in range(-1, n + 1):
            s = (x1 - x0) / n
            a, e = max(x0, x0 + (k + .5 * row) * s + .03), min(x1, x0 + (k + 1 + .5 * row) * s - .03)
            if e - a > .1:
                _poly(b, m, box((a, e), (z - h * .058, z + h * .058)))
    for s in (1, -1):
        _poly(b, m, box(sorted((c[0] + s * h * .30, c[0] + s * (x1 - x0) / 2)), (c[1] - h * .24, c[1] + h * .24)))
    k = h * .24
    u = lambda x, y: c + k * np.array([x, y])
    _poly(b, m, C(u(0, 1.0), u(-.62, .84), u(-.80, .30), u(-.66, -.10), u(-.52, -.30), u(-.46, -.80), u(-.20, -.98), u(.20, -.98), u(.46, -.80), u(.52, -.30), u(.66, -.10), u(.80, .30), u(.62, .84)))
    for s in (1, -1):
        _poly(b, m, C(u(s * .14, .02), u(s * .22, .30), u(s * .52, .30), u(s * .58, .04), u(s * .34, -.12)), 0)
        _line(b, l, S(u(s * .10, .34), u(s * .32, .44), u(s * .62, .36)), k * .07), _line(b, l, S(u(s * .60, -.14), u(s * .42, -.34), u(s * .40, -.70)), k * .05)
    _poly(b, m, [u(0, .02), u(-.13, -.28), u(0, -.22), u(.13, -.28)], 0)
    _line(b, m, S(u(-.36, -.54), u(0, -.58), u(.36, -.54)), k * .06, on=0)
    for x in T(-.27, .27, 5):
        _line(b, m, [u(x, -.44), u(x, -.70)], k * .035, on=0)
    _dark(b, m, box(xr, zr))
    _done(b, m, l, into)


# ================================================================ the plates
def notice(b, c, w, h, word='VERBOTEN!', into='raised', seed=2):
    """A red plate that says no, and then goes on about it."""
    rng, m, l, c = np.random.default_rng(seed), _new(b), _new(b), np.asarray(c, float)
    for q, on in ((0, 255), (.055, 0)):
        _poly(b, m, [c + np.array(p) for p in ((-w / 2 + q, -h / 2 + q), (w / 2 - q, -h / 2 + q), (w / 2 - q, h / 2 - q), (-w / 2 + q, h / 2 - q))], on)
    lay(b, m, into)
    size = b.words(word, c + (0, h * .32), cap=min(h * .155, w * .078), into=into, kind='roman', track=.02)
    z = h * .13
    while z > -h * .36:
        x = -w * .40
        end = w * (.40 if rng.random() < .8 else .05)
        while x < end:
            q = rng.uniform(.04, .16) * w
            q = min(q, end - x)
            if q > .02 * w:
                _line(b, l, [c + (x, z), c + (x + q, z)], h * .026)
            x += q + w * .022
        z -= h * .072
    _line(b, l, S(c + (w * .10, -h * .40), c + (w * .16, -h * .355), c + (w * .20, -h * .42), c + (w * .27, -h * .36), c + (w * .38, -h * .395)), h * .016)
    for sx in (1, -1):
        for sz in (1, -1):
            _dot(b, l, c + (sx * (w / 2 - .10), sz * (h / 2 - .10)), .032)
    b.put(into, l.astype(np.float32) / 255)


def rays(b, c, r, word='ACHTUNG!', into='inlay'):
    """The laboratory's yellow plate."""
    m, u = _new(b), _in(c, r)
    _poly(b, m, box(*zip(u(-.90, -1.0), u(.90, 1.0)))), _poly(b, m, box(*zip(u(-.84, -.94), u(.84, .94))), 0)
    o = np.array([0, .22])
    _dot(b, m, u(*o), r * .115)
    for k in range(3):
        a = math.radians(90 + 120 * k + 180)
        P = [u(*(o + q * np.array([math.cos(a + d), math.sin(a + d)]))) for q, D in ((.20, T(-.5, .5, 12)), (.60, T(.5, -.5, 16))) for d in D]
        _poly(b, m, P)
    b.put(into, m.astype(np.float32) / 255)
    b.words(word, u(0, -.68), cap=r * .145, into=into, kind='plain', track=r * .015)


def dials(b, c, r):
    """The box on the laboratory's wall: a needle, knobs, two lamps, a grille, a trembling line (inlay)."""
    m, l, i_, u = _new(b), _new(b), _new(b), _in(c, r)
    R = lambda M_, x0, x1, y0, y1, on=255: _poly(b, M_, box(*zip(u(x0, y0), u(x1, y1))), on)
    R(m, -1.0, 1.0, -.52, .52), R(m, -.90, -.24, .0, .42, 0), R(m, .36, .90, -.40, .42, 0)
    for k in range(9):
        a = math.radians(150 - 15 * k)
        _line(b, i_, [u(-.57 + .27 * math.cos(a), .02 + .27 * math.sin(a)), u(-.57 + (.33 if k % 2 == 0 else .30) * math.cos(a), .02 + (.33 if k % 2 == 0 else .30) * math.sin(a))], r * .016)
    _line(b, i_, [u(-.57, .04), u(-.40, .31)], r * .020), _dot(b, m, u(-.57, .03), r * .05)
    for x in (-.78, -.57, -.36):
        _dot(b, m, u(x, -.24), r * .10, 0), _dot(b, m, u(x, -.24), r * .082), _line(b, l, [u(x, -.24), u(x + .05, -.18)], r * .022)
    for x in (-.02, .20):
        _dot(b, m, u(x, .26), r * .09, 0), _dot(b, m, u(x, .26), r * .072), _dot(b, i_, u(x, .26), r * .055)
    for j in range(5):
        for k in range(7):
            _dot(b, l, u(-.09 + .055 * k + (.027 if j % 2 else 0), -.10 - .055 * j), r * .017)
    P = [u(.40 + .46 * t, .10 + .13 * math.sin(t * 21) * math.sin(t * 5 + .5) + .05 * math.sin(t * 57)) for t in T(0, 1, 70)]
    _line(b, i_, P, r * .024)
    for k in range(6):
        _line(b, i_, [u(.42 + .08 * k, -.32), u(.42 + .08 * k, -.32 + .10 * ((k * 5) % 4 + 1) / 4)], r * .030)
    for x in (-.95, .95):
        for y in (-.46, .46):
            _dot(b, l, u(x, y), r * .022)
    b.put('ground', np.maximum(b.fill(box(*zip(u(-.90, .0), u(-.24, .42)))), b.fill(box(*zip(u(.36, -.40), u(.90, .42))))) * (1 - m.astype(np.float32) / 255))
    a = lay(b, m, 'raised')
    b.put('cut', l.astype(np.float32) / 255 * a), b.put('inlay', i_.astype(np.float32) / 255)


# ================================================================ what was left on them
def tally(b, xr, zr, days=43, seed=5, into='cut'):
    """Scratched by the bed with a nail: days in fives, a window with the sun in it, the last one longer than the rest."""
    rng, m = np.random.default_rng(seed), _new(b)
    w, h = xr[1] - xr[0], zr[1] - zr[0]
    s, x, z, n = w / 34, xr[0] + w * .02, zr[1] - h * .16, 0
    while n < days and z > zr[0]:
        q = min(5, days - n)
        for k in range(min(q, 4)):
            j = rng.uniform(-.12, .12, 4) * s
            _line(b, m, [(x + k * s + j[0], z + h * .07 + j[1]), (x + k * s + j[2] + s * .15, z - h * .07 + j[3])], s * .30, s * .12)
        if q == 5:
            _line(b, m, [(x - s * .7, z - h * .05 + rng.uniform(-.1, .1) * s), (x + s * 3.8, z + h * .055)], s * .28, s * .10)
        n += q
        x += s * 6.2
        if x > xr[1] - s * 4:
            x, z = xr[0] + w * .02, z - h * .215
    c, k = np.array([xr[1] - w * .20, zr[0] + h * .20]), h * .17
    P = [c + k * np.array(p) for p in ((-1, -1), (1, -1), (1.05, 1), (-.95, 1.03), (-1, -1))]
    for a, e in zip(P, P[1:]):
        _line(b, m, [a, e], s * .22, s * .12)
    for q in (-.5, 0, .5):
        _line(b, m, [c + k * np.array([q, -1]), c + k * np.array([q + .03, 1])], s * .22, s * .12)
    for q in range(7):
        a = math.pi * (q + .5) / 7
        _line(b, m, [c + k * np.array([.62 * math.cos(a), -.95 + .62 * math.sin(a)]), c + k * np.array([1.5 * math.cos(a), -.95 + 1.7 * math.sin(a)])], s * .16, s * .06)
    return lay(b, m, into)


def slime(b, xr, z, long, seed=6, into='inlay'):
    """What comes through the lower walls, and hangs."""
    rng, m = np.random.default_rng(seed), _new(b)
    x = xr[0]
    top = [(xr[0], z + .02)]
    while x < xr[1]:
        w = rng.uniform(.10, .30)
        L = long * rng.uniform(.15, 1.0) ** 1.4
        P = [(x + w / 2 + .02 * math.sin(5 * t), z - L * t) for t in T(0, 1, 16)]
        _line(b, m, P, np.interp(T(0, 1, 16), [0, .25, .85, 1], [w * 1.5, w * .75, w * .42, w * .62])), _dot(b, m, P[-1], w * .36)
        if rng.random() < .4:
            _dot(b, m, (P[-1][0], P[-1][1] - w * rng.uniform(.8, 1.8)), w * .17)
        x += w * rng.uniform(.8, 1.3)
    _poly(b, m, [(xr[0], z + .10)] + [(q, z - .05 + .07 * math.sin(q * 9)) for q in T(xr[0], xr[1], 30)] + [(xr[1], z + .10)])
    b.put(into, m.astype(np.float32) / 255)


def shots(b, at, wide, n=7, seed=3):
    """A burst, stitched across white tile: holes, the glaze gone in a ragged flake round each with the brick showing, thin cracks."""
    rng, m, l, h = np.random.default_rng(seed), _new(b), _new(b), _new(b)
    for k in range(n):
        c = np.array([at[0] + wide * ((k + .5) / n - .5), at[1] + wide * .10 * math.sin(k * .9) + rng.uniform(-.09, .09)])
        r = rng.uniform(.10, .16)
        rag = lambda a, b_, n_: [c + r * rng.uniform(a, b_) * np.array([math.cos(q), math.sin(q)]) for q in T(0, 2 * math.pi, n_, endpoint=False) + rng.uniform(-.12, .12, n_)]
        _poly(b, m, rag(1.35, 2.25, 13)), _poly(b, h, rag(.80, 1.12, 11))
        for _ in range(2):                                    # a crack: straight, thin, one bend
            a = rng.uniform(0, 2 * math.pi)
            d, e = np.array([math.cos(a), math.sin(a)]), np.array([math.cos(a + .35), math.sin(a + .35)])
            _line(b, l, [c + d * r, c + d * r * 2.6, c + d * r * 2.6 + e * r * rng.uniform(.5, 1.6)], .016, .006)
    m, h, l = (q.astype(np.float32) / 255 for q in (m, h, l))
    b.put('inlay', m * (1 - h)), b.put('ground', h), b.put('cut', l * (1 - h))


def riches(b, xr, z, tall, into='raised'):
    """A border off the treasury: crown, cup, crown, cup, a stone between."""
    m, l = _new(b), _new(b)
    n = max(2, round((xr[1] - xr[0]) / (tall * .86)))
    s = (xr[1] - xr[0]) / n
    for q in (z + tall * .03, z + tall * .97):
        _line(b, m, [(xr[0], q), (xr[1], q)], tall * .05)
    for k in range(n):
        u = lambda x, y: (xr[0] + (k + .5) * s + x * tall, z + tall / 2 + y * tall)
        if k % 2:
            _poly(b, m, C(u(-.20, .28), u(-.21, .08), u(-.05, -.06), u(.05, -.06), u(.21, .08), u(.20, .28))), _poly(b, m, [u(-.05, -.02), u(.05, -.02), u(.045, -.20), u(-.045, -.20)]), _poly(b, m, C(u(-.15, -.31), u(-.08, -.22), u(.08, -.22), u(.15, -.31), u(0, -.33)))
            _line(b, l, S(u(-.18, .17), u(0, .12), u(.18, .17)), tall * .022), [_dot(b, l, u(x, .05), tall * .026) for x in (-.09, 0, .09)]
        else:
            _poly(b, m, [u(-.23, -.24), u(.23, -.24), u(.23, -.11), u(-.23, -.11)])
            _poly(b, m, [u(-.23, -.08), u(-.30, .22), u(-.15, .04), u(-.09, .30), u(0, .06), u(.09, .30), u(.15, .04), u(.30, .22), u(.23, -.08)])
            for x, y in ((-.30, .25), (-.09, .33), (.09, .33), (.30, .25)):
                _dot(b, m, u(x, y), tall * .042)
            for x in (-.13, 0, .13):
                _dot(b, l, u(x, -.175), tall * .030)
        if k:
            x = xr[0] + k * s
            _poly(b, m, [(x, z + tall * .62), (x + tall * .055, z + tall * .5), (x, z + tall * .38), (x - tall * .055, z + tall * .5)])
    _dark(b, m, box(xr, (z, z + tall)))
    _done(b, m, l, into)


_f = dict(proud='own')
_p = lambda gold, **k: dict(dict(paint=True, gold=gold), **k)
_g = dict(proud=(1.0, .70, .20), polish=.95)
W = (-1.75, 1.75)
CHUNKY = dict(zip('0123456789', ('01110 11011 11011 11011 11011 11011 01110', '00110 01110 00110 00110 00110 00110 01111', '11110 00011 00011 01110 11000 11000 11111', '11110 00011 00011 01110 00011 00011 11110', '11011 11011 11011 11111 00011 00011 00011',
                                   '11111 11000 11110 00011 00011 11011 01110', '01110 11000 11110 11011 11011 11011 01110', '11111 00011 00110 00110 01100 01100 01100', '01110 11011 11011 01110 11011 11011 01110', '01110 11011 11011 01111 00011 00011 01110')))


def counter(b, c, wide, text='64', word='AMMO', into='raised'):
    """The strip along the bottom of the screen, as an enamel plate: a word small, the number under it in blocks, dropping a square shadow. The display this castle's guns would have."""
    m, d, c = _new(b), _new(b), np.asarray(c, float)
    n = len(text) * 6 - 1
    q = wide * .78 / max(n, 11)
    w, h = wide / 2, q * 5.9
    for g, on in ((0, 255), (.055, 0)):
        _poly(b, m, [c + p for p in ((-w + g, -h + g), (w - g, -h + g), (w - g, h - g), (-w + g, h - g))], on)
    for M_, o in ((d, .32 * q), (m, 0)):
        for i, ch in enumerate(text):
            for j, row in enumerate(CHUNKY[ch].split()):
                for k, on in enumerate(row):
                    if on == '1':
                        x, z = c[0] - n * q / 2 + (i * 6 + k) * q + o, c[1] + q * (2.3 - j) - o
                        _poly(b, M_, [(x, z), (x + q * 1.03, z), (x + q * 1.03, z - q * 1.03), (x, z - q * 1.03)])
    b.put('ground', d.astype(np.float32) / 255 * (1 - m.astype(np.float32) / 255))
    lay(b, m, into)
    b.words(word, c + (0, q * 4.1), cap=q * 1.45, into=into, kind='plain', track=q * .5)


def over(b):
    """What stands on a dark field is not dark itself."""
    b.ground *= 1 - b.raised


# name: (how it is drawn, what on, blood, how it is cut)
SHEET = dict(eagle=(lambda b: (banner(b, (0, 0), 1.75), eagle(b, (0, .12), 1.28), over(b)), 'standard', 0, dict(proud=(.72, .67, .54), polish=.9)), wolf=(lambda b: wolf(b, (0, 0), 1.72), 'cell_steel', 0, _f), medal=(lambda b: (medal(b, (0, 0), 1.72), over(b)), 'hoard', 0, _f), keys=(lambda b: keys(b, (0, 0), 1.62), 'hall_panel', 0, _g),
             figures=(lambda b: (figures(b, '1943', (0, .72), 1.15), figures(b, '27/6', (0, -.82), 1.15)), 'sign_red', 0, dict(proud=(.82, .82, .84), polish=.95)), blocks=(lambda b: blocks(b, W, W, .85, 9), 'castle_stone', 0, _f), niche=(lambda b: niche(b, (0, 0), 1.62), 'castle_stone', 0, _f), skull_course=(lambda b: skull_course(b, W, W), 'prison_stone', 0, _f),
             cell=(lambda b: cell(b, W, W), 'cell_steel', 0, _f), vault=(lambda b: vault(b, (0, 0), 1.78), 'lift_steel', 0, _f), lift=(lambda b: lift(b, (0, 0), 1.75), 'lift_steel', 0, _p((.46, .012, .010), proud='own')), notice=(lambda b: notice(b, (0, 0), 3.4, 3.4), 'sign_red', 0, dict(proud=(.90, .62, .10), polish=.95)),
             rays=(lambda b: rays(b, (0, 0), 1.75), 'sign_yellow', 0, _p((.012, .012, .012))), dials=(lambda b: dials(b, (0, 0), 1.75), 'lift_steel', 0, dict(gold=(.10, .55, .14), wake=(.10, 1.0, .16), power=5.0, proud='own')),
             tally=(lambda b: tally(b, W, W), 'prison_stone', 0, dict(ground=(.40, .44, .62), stand=.03)), slime=(lambda b: slime(b, (-1.9, 1.9), 1.3, 2.6), 'castle_stone', 0, _p((.40, .36, .012))), shots=(lambda b: shots(b, (0, 0), 3.4), 'lab_white', 0, _p((.150, .040, .020))), riches=(lambda b: (riches(b, W, .10, 1.3), riches(b, W, -1.45, 1.1)), 'hoard', 0, _f),
             counter=(lambda b: counter(b, (0, 0), 3.4), 'score_blue', 0, dict(proud=(.84, .85, .88), polish=.9)))
