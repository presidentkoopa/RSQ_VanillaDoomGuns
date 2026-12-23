"""What Super Mario Doom's world prints, moulds and paints on things: fat lines, plain words, nobody's face and nobody's badge. Drawn new; docs/mods/mario/KIT.md says which picture each came from."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay
from ...kit.solids import spline
from .parts import star

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
W = (-1.78, 1.78)
WHITE, YELLOW, RED, BLUE, INK = (.88, .88, .86), (.92, .62, .020), (.72, .020, .012), (.030, .130, .70), (.010, .010, .016)


def _pol(c, r, a):
    return np.array([c[0] + r * math.cos(a), c[1] + r * math.sin(a)])


def _word(b, text, at, cap, fat=.0, turn=0.0, hop=0.0):
    """A word in fat letters that will not stand still: each leans and hops. Gives a mask 0..1."""
    keep, out = b.inlay.copy(), np.zeros((b.h, b.w), np.float32)
    n = len(text)
    step = cap * .86
    x = at[0] - step * (n - 1) / 2
    for i, ch in enumerate(text):
        b.inlay[:] = 0
        s = 1 if i % 2 else -1
        b.words(ch, (x + i * step + (.10 * cap if ch == '!' else 0), at[1] + s * hop * cap), cap * (1 + .08 * s), turn=turn + s * -7, kind='plain')
        out = np.maximum(out, b.inlay)
    b.inlay = keep
    if fat:
        k = int(fat * b.k) * 2 + 1
        out = cv2.dilate(out, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    return out


def bam(b, c, r, text='BAM!'):
    """Where something hits something: a spiky balloon with the noise in it."""
    m, e = _new(b), _new(b)
    n = 13
    P = []
    for k in range(2 * n):
        a = math.pi * k / n
        q = (1.0 + .13 * math.sin(5 * k)) if k % 2 == 0 else .68
        P.append((c[0] + r * q * math.cos(a), c[1] + r * q * .84 * math.sin(a)))
    P = np.array(P)
    _poly(b, m, P), _poly(b, e, c + (P - c) * .80)
    b.put('raised', np.clip(m.astype(np.float32) - e, 0, 255) / 255)
    w = _word(b, text, c, r * .52, .05, hop=.06)
    b.put('inlay', w)
    b.raised *= 1 - cv2.dilate(w, np.ones((11, 11)))
    b.put('cut', np.clip(cv2.dilate(w, np.ones((9, 9))) - w, 0, 1) * .9)


def ready(b, rows, at, cap, into='raised'):
    """Words blown up like balloons, standing off the plate, a groove round each."""
    a = np.zeros((b.h, b.w), np.float32)
    for i, t in enumerate(rows):
        a = np.maximum(a, _word(b, t, (at[0], at[1] + cap * 1.45 * ((len(rows) - 1) / 2 - i)), cap, .07, hop=.05))
    k = int(.09 * b.k) * 2 + 1
    b.put('ground', np.clip(cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) - a, 0, 1))
    b.put(into, a)


def sun_gate(b, c, r, into='raised'):
    """The way out: a sun in an eight-sided frame, long spikes and short ones between."""
    m, l = _new(b), _new(b)
    f = [_pol(c, r * 1.06, math.pi / 8 + math.pi * k / 4) for k in range(8)]
    _poly(b, m, f), _poly(b, m, np.asarray(c) + (np.array(f) - c) * .90, 0)
    for k in range(16):
        a = TAU * k / 16
        L, w = (.84, .105) if k % 2 == 0 else (.64, .080)
        _poly(b, m, [_pol(c, r * .46, a - w * 1.7), _pol(c, r * L, a), _pol(c, r * .46, a + w * 1.7)])
    _dot(b, m, c, r * .48, 0), _dot(b, m, c, r * .42)
    for k in range(7):
        a = TAU * k / 7
        _line(b, l, S(_pol(c, r * .10, a), _pol(c, r * .22, a + .5), _pol(c, r * .34, a + .35)), r * .04)
    a = lay(b, m, into, np.asarray(c) + (np.array(f) - c) * 1.01, rim=.0, mat=False)
    b.put('cut', l.astype(np.float32) / 255 * a)


TAU = 2 * math.pi


def blocks(b, xr, zr, w=.92, h=.52, into='raised', seed=2):
    """Fat stones laid in rows, no two the same length, corners rubbed round."""
    rng, m = np.random.default_rng(seed), _new(b)
    z, row = zr[0], 0
    while z < zr[1] - .1:
        x = xr[0] - (row % 2) * w * .5
        while x < xr[1]:
            q = w * rng.uniform(.80, 1.2)
            x0, x1 = max(x, xr[0]) + .045, min(x + q, xr[1]) - .045
            if x1 - x0 > .14:
                _poly(b, m, C(*[(x0 + (x1 - x0) * u, z + .04 + (h - .08) * v) for u, v in ((.02, .1), (.5, 0), (.98, .1), (1, .5), (.98, .9), (.5, 1), (.02, .9), (0, .5))]))
            x += q
        z += h
        row += 1
    return lay(b, m, into, box(xr, zr), mat=False)


def hills(b, xr, z0, into='inlay'):
    """The backs of three hills with a stripe down each, and two clouds over them: a landscape a child would sign."""
    m = _new(b)
    for x, r, t in ((xr[0] + 1.0, .95, 1.5), (xr[1] - .85, .80, 1.15), (.25, .62, .75)):
        P = [(x - r, z0)] + [(x - r * math.cos(a), z0 + t * math.sin(a) ** .8) for a in np.linspace(.02, math.pi - .02, 30)] + [(x + r, z0)]
        _poly(b, m, P)
        for s in (-.42, .02, .46):
            _line(b, m, S((x + s * r * .62, z0 + t * .78 * math.sqrt(1 - s * s)), (x + s * r * .95, z0 + t * .45), (x + s * r * 1.02, z0 + .1)), .035, .075, 0)
    _line(b, m, [(xr[0], z0 - .10), (xr[1], z0 - .10)], .10)
    for x, z, r in ((-.72, 1.12, .42), (.95, .78, .30)):
        for d, q, e in ((-1.0, .55, -.05), (-.25, .85, .20), (.55, .70, .10), (1.2, .45, -.08)):
            _dot(b, m, (x + d * r, z + e * r), q * r)
        _poly(b, m, box((x - 1.7 * r, x + 1.7 * r), (z - 1.0 * r, z - .42 * r)), 0)
    b.put(into, m.astype(np.float32) / 255)


def plank_arrow(b, c, r, into='raised'):
    """This way: an arrow sawn out of a board, two nails and the grain."""
    m, l = _new(b), _new(b)
    u = lambda x, z: (c[0] + r * x, c[1] + r * z)
    _poly(b, m, [u(-1.0, .42), u(.12, .48), u(.10, .92), u(1.06, .0), u(.14, -.90), u(.12, -.44), u(-1.0, -.40), u(-.82, .02)])
    for z, k in ((.27, 0), (.05, 1), (-.20, 2)):
        _line(b, l, S(u(-.72, z), u(-.2, z + .05 * math.cos(k)), u(.35, z - .05), u(.60 - .1 * abs(k - 1), z * .8)), r * .035, r * .012)
    _dot(b, l, u(.32, .10), r * .10, line=r * .03)
    for x in (-.58, -.02):
        _dot(b, l, u(x, .32 if x < -.3 else -.34), r * .075, 255), _dot(b, l, u(x, .32 if x < -.3 else -.34), r * .045, 0)
    a = lay(b, m, into)
    b.put('inlay', a * (1 - np.clip(l.astype(np.float32) / 255 * 1.3, 0, 1)))                    # painted, the grain left bare
    b.put('cut', l.astype(np.float32) / 255 * a), b.put('ground', np.clip(cv2.dilate(a, np.ones((13, 13))) - a, 0, 1) * .8)


def chop(b, xr, z, tall, into='raised', n=7):
    """Teeth that shut: two rows of fat triangles that fit each other."""
    m = _new(b)
    s = (xr[1] - xr[0]) / n
    for k in range(n + 1):
        x = xr[0] + s * k
        _poly(b, m, C((x - s * .40, z + tall / 2), (x, z + tall / 2), (x + s * .40, z + tall / 2), (x + s * .12, z - tall * .02), (x, z - tall * .20), (x - s * .12, z - tall * .02)))
        x += s / 2
        _poly(b, m, C((x - s * .40, z - tall / 2), (x, z - tall / 2), (x + s * .40, z - tall / 2), (x + s * .12, z + tall * .02), (x, z + tall * .20), (x - s * .12, z + tall * .02)))
    return lay(b, m, into, box(xr, (z - tall * .56, z + tall * .56)), rim=.07, mat=False)


def tumble(b, xr, zr, into='inlay', n=26, seed=4):
    """Stars let go of: big, small, each turned its own way, none touching."""
    rng, m, got = np.random.default_rng(seed), _new(b), []
    for _ in range(4000):
        r = rng.choice([.46, .32, .22, .14], p=[.10, .25, .30, .35])
        c = np.array([rng.uniform(xr[0] + r, xr[1] - r), rng.uniform(zr[0] + r, zr[1] - r)])
        if all(np.linalg.norm(c - q) > r + s + .04 for q, s in got):
            got.append((c, r))
            _poly(b, m, star(r, .54, c=c, turn=rng.uniform(0, TAU), fat=9))
        if len(got) >= n:
            break
    b.put(into, m.astype(np.float32) / 255)


def checks(b, xr, z, s, rows=3, into='inlay'):
    """A finishing line."""
    m = _new(b)
    for j in range(rows):
        for i in range(int((xr[1] - xr[0]) / s) + 1):
            if (i + j) % 2 == 0:
                x = xr[0] + i * s
                _poly(b, m, box((x, min(x + s, xr[1])), (z + j * s, z + (j + 1) * s)))
    for q in (z - s * .28, z + rows * s + s * .28):
        _line(b, m, [(xr[0], q), (xr[1], q)], s * .16)
    b.put(into, m.astype(np.float32) / 255)


def fire_line(b, xr, z, tall, into='inlay', n=6, seed=3):
    """Flames along the foot of a thing: fat ones, each with a little one inside it cut out."""
    rng, m = np.random.default_rng(seed), _new(b)
    s = (xr[1] - xr[0]) / n
    for k in range(n):
        x, t, d = xr[0] + s * (k + .5), tall * rng.uniform(.68, 1.0), rng.choice([-1, 1])
        f = lambda u, v, q: (x + d * s * .56 * u * q, z + t * v * q)
        P = lambda q: S(f(-1, .0, q), f(-1.02, .30, q), f(-.45, .62, q), f(.10, 1.0, q)).tolist() + S(f(.10, 1.0, q), f(.22, .66, q), f(.62, .52, q), f(1.0, .26, q), f(.95, 0, q)).tolist()
        _poly(b, m, P(1.0)), _poly(b, m, P(.50), 0)
    _line(b, m, [(xr[0], z), (xr[1], z)], tall * .10)
    b.put(into, m.astype(np.float32) / 255)


def fizz(b, c, r, text='FIZZ'):
    """The side of a drum: the word, a rule over and under, bubbles getting out."""
    m = _new(b)
    for q in (.62, -.62):
        _line(b, m, [(c[0] - r, c[1] + q * r), (c[0] + r, c[1] + q * r)], r * .10)
    for x, z, q in ((.72, .86, .10), (.45, .98, .06), (.92, 1.02, .05), (-.80, .84, .07), (-.62, 1.0, .045)):
        _dot(b, m, (c[0] + x * r, c[1] + z * r), q * r, line=r * .032)
    b.put('inlay', np.maximum(_word(b, text, c, r * .62, .055, hop=.03), m.astype(np.float32) / 255))


def bad_drink(b, c, r, into='inlay'):
    """Do not drink it: a round, silly skull with its tongue between two teeth, crossed spoons under it, in a triangle."""
    m = _new(b)
    u = lambda x, z: (c[0] + r * x, c[1] + r * z)
    T = lambda q: C(u(-.96 * q, .72 * q), u(-.98 * q, .86 * q), u(0, .88 * q), u(.98 * q, .86 * q), u(.96 * q, .72 * q), u(.10 * q, -.96 * q), u(0, -1.02 * q), u(-.10 * q, -.96 * q))
    _poly(b, m, T(1.0)), _poly(b, m, T(.86), 0)
    for s in (1, -1):
        _line(b, m, [u(s * .34, .02), u(-s * .26, -.42)], r * .07)
        _dot(b, m, u(s * .40, .07), r * .10)
    _dot(b, m, u(0, .34), r * .335)
    _poly(b, m, C(u(-.20, .10), u(.20, .10), u(.20, -.10), u(-.20, -.10)))
    for s in (1, -1):
        _dot(b, m, u(s * .135, .36), r * (.105 if s > 0 else .075), 0)
    _poly(b, m, C(u(-.05, .17), u(.05, .17), u(0, .25)), 0)
    _line(b, m, [u(-.07, -.10), u(-.07, .06)], r * .035, on=0), _line(b, m, [u(.07, -.10), u(.07, .06)], r * .035, on=0)
    b.put(into, m.astype(np.float32) / 255)


def pad(b, c, r, into='raised'):
    """A thing to press with both thumbs: a cross, two round buttons on the slant, a grille."""
    m, l = _new(b), _new(b)
    u = lambda x, z: (c[0] + r * x, c[1] + r * z)
    for q in (((-.80, .10), (-.14, .10)), ((-.47, .43), (-.47, -.23))):
        _line(b, m, [u(*q[0]), u(*q[1])], r * .26)
    _dot(b, l, u(-.47, .10), r * .07, line=r * .03)
    for x, z in ((.30, -.02), (.72, .26)):
        _dot(b, m, u(x, z), r * .19)
        _dot(b, l, u(x, z), r * .13, line=r * .02)
    for k in range(4):
        _line(b, m, [u(.18 + .20 * k, -.72), u(.34 + .20 * k, -.44)], r * .07)
    for x in (-.55, -.20):
        _line(b, m, [u(x, -.66), u(x + .20, -.56)], r * .10)
    a = lay(b, m, into, C(*[u(1.04 * np.sign(math.cos(q)) * abs(math.cos(q)) ** .35, .95 * np.sign(math.sin(q)) * abs(math.sin(q)) ** .35) for q in np.linspace(0, TAU, 20, endpoint=False)]), rim=.07, mat=False)
    b.put('cut', l.astype(np.float32) / 255 * a)


def ripples(b, xr, zr, s=.60, into='inlay'):
    """Water as it is drawn when nobody has time: rows of cups, each half under the next, two bubbles."""
    m = _new(b)
    row, z = 0, zr[1] - .1
    while z > zr[0]:
        for x in np.arange(xr[0] - s + (row % 2) * s / 2, xr[1] + s, s):
            _line(b, m, [(x + s * .47 * math.cos(a), z + s * .40 * math.sin(a)) for a in np.linspace(math.pi * 1.04, math.pi * 1.96, 16)], s * .13 * np.interp(np.linspace(0, 1, 16), [0, .5, 1], [.4, 1.2, .4]))
        z -= s * .62
        row += 1
    d = np.clip(b.inside(box(xr, zr)) * b.k / 2, 0, 1)
    b.put(into, m.astype(np.float32) / 255 * d)


# name: (how it is drawn, what on, blood thrown at it 0..1 (none here), how it is cut)
SHEET = dict(bam=(lambda b: bam(b, (0, 0), 1.8), 'toy_red', 0, dict(paint=True, gold=YELLOW, proud=WHITE, polish=.95, stand=.09)), ready=(lambda b: ready(b, ['GAME', 'ON'], (0, 0), .98), 'sunset', 0, dict(proud='own', stand=.14)), sun_gate=(lambda b: sun_gate(b, (0, 0), 1.75), 'toy_blue', 0, dict(proud=YELLOW, polish=.95, ground=(.012, .012, .090), stand=.10)),
             blocks=(lambda b: blocks(b, W, W), 'castle_block', 0, dict(proud='own', stand=.20)), hills=(lambda b: hills(b, W, -1.45), 'toy_blue', 0, dict(paint=True, gold=WHITE)), plank_arrow=(lambda b: plank_arrow(b, (0, 0), 1.6), 'honey_log', 0, dict(proud='own', paint=True, gold=(.60, .022, .012), stand=.16)), chop=(lambda b: chop(b, W, 0, 2.6, n=4), 'toy_red', 0, dict(proud=WHITE, polish=.95, stand=.14)),
             tumble=(lambda b: tumble(b, W, W), 'toy_green', 0, dict(paint=True, gold=YELLOW)), checks=(lambda b: (checks(b, W, .45, .445, 2), checks(b, W, -1.25, .445, 2)), 'toy_yellow', 0, dict(paint=True, gold=INK)), fire_line=(lambda b: fire_line(b, (-1.5, 1.5), -1.35, 2.7, n=4), 'fuse_black', 0, dict(paint=True, gold=(.95, .30, .010))),
             fizz=(lambda b: fizz(b, (0, -.05), 1.45), 'toy_blue', 0, dict(paint=True, gold=WHITE)), bad_drink=(lambda b: bad_drink(b, (0, .08), 1.55), 'toy_yellow', 0, dict(paint=True, gold=INK)), pad=(lambda b: pad(b, (0, 0), 1.75), 'toy_green', 0, dict(proud='own', stand=.14)), ripples=(lambda b: ripples(b, W, W), 'toy_blue', 0, dict(paint=True, gold=(.36, .66, .96))))
