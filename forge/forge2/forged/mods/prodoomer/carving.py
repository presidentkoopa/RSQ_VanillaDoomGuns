"""What PRODOOMER pins on you, stamps on its cards and paints on its walls. Drawn new; docs/mods/prodoomer/KIT.md says which picture each came from.

Two things it does to a gun: gives it a grade (`grade(b, 'S')`) and an upgrade card (`card(b, plus=3)`). And it promotes you: `rank(b, up, down, sign)`."""
import math

import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay  # noqa: F401
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)
TAU = 2 * math.pi


def _in(c, r):
    c = np.asarray(c, float)
    return lambda x, y: c + r * np.array([x, y])


def _letters(b, text, at, cap, kind='plain', track=.02):
    """Letters as a drawing of their own."""
    from ...kit.ornament import Board
    q = Board((b.x0, b.x1), (b.z0, b.z1), b.k)
    q.words(text, at, cap, 'inlay', kind=kind, track=track)
    return (q.inlay * 255).astype(np.uint8)


def grade(b, what='S', c=(0, 0), r=1.75, into='raised'):
    """The grade you were given: a fat letter in two steps."""
    m = _letters(b, what, c, r * 1.36)
    d = b.inside((m > 127).astype(np.float32))
    o = np.zeros_like(m)
    import cv2
    out = cv2.dilate(m, np.ones((int(b.k * r * .12),) * 2, np.uint8))
    out = cv2.GaussianBlur(out, (0, 0), b.k * r * .02)
    b.put('raised', np.maximum((out > 127).astype(np.float32) * .55, np.clip(d / (r * .07), 0, 1) * (m > 127)))
    b.put('cut', ((d > 0) & (d < r * .022)).astype(np.float32))
    return o


def rank(b, up=3, down=3, sign='diamond', c=(0, 0), r=1.75, into='inlay'):
    """Stripes: `up` chevrons, `down` rockers under them, and what sits between."""
    u, m = _in(c, r), _new(b)
    w, g = .135, .215
    top = .98 - .03 * (3 - up)
    for k in range(up):
        z = top - k * g
        _poly(b, m, [u(0, z), u(.74, z - .52), u(.74, z - .52 - w * 1.15), u(0, z - w * 1.25), u(-.74, z - .52 - w * 1.15), u(-.74, z - .52)])
    base = top - (up - 1) * g - .52 - w * 1.15
    for k in range(down):
        z = base - .10 - k * g * .92
        P = S(u(-.74, z), u(0, z - .30), u(.74, z))
        _poly(b, m, P.tolist() + (P - (0, w * r)).tolist()[::-1])
        for s in (1, -1):
            _line(b, m, [u(s * .705, z), u(s * .705, z + .10)], r * .07)
    q = (0, base - .06 + .20)
    if sign == 'diamond':
        _poly(b, m, [u(q[0], q[1] + .17), u(q[0] + .13, q[1]), u(q[0], q[1] - .17), u(q[0] - .13, q[1])])
    if sign == 'star':
        _poly(b, m, _star(u(*q), r * .20))
    b.put(into, m.astype(np.float32) / 255)


def _star(c, r, n=5, deep=.40, turn=90):
    return [(c[0] + r * (1 if k % 2 == 0 else deep) * math.cos(math.radians(turn) + math.pi * k / n), c[1] + r * (1 if k % 2 == 0 else deep) * math.sin(math.radians(turn) + math.pi * k / n)) for k in range(2 * n)]


def card(b, plus=3, c=(0, 0), r=1.75, into='inlay'):
    """An upgrade card: a chipped frame inside a bright line, the thing it makes better, and how many times it has been made better."""
    u, m, e = _in(c, r), _new(b), _new(b)
    Q = [(-.98, .74), (-.98, .98), (-.62, .98), (-.54, .88), (.54, .88), (.62, .98), (.98, .98), (.98, .62), (.88, .54)]
    F = Q + [(.88, -.54), (.98, -.62), (.98, -.98), (.62, -.98), (.54, -.88), (-.54, -.88), (-.62, -.98), (-.98, -.98), (-.98, -.62), (-.88, -.54), (-.88, .54), (-.98, .62)]
    P = np.array([u(*p) for p in F])
    for a, q in zip(P, np.roll(P, -1, 0)):
        _line(b, m, [a, q], r * .045)
    I = np.array([u(*p) for p in [(-.62, -.72), (.62, -.72)] + [tuple(p) for p in S((.62, -.72), (.70, -.70), (.72, -.62))] + [(.72, .62)] + [tuple(p) for p in S((.72, .62), (.70, .70), (.62, .72))] + [(-.62, .72)] + [tuple(p) for p in S((-.62, .72), (-.70, .70), (-.72, .62))] + [(-.72, -.62)] + [tuple(p) for p in S((-.72, -.62), (-.70, -.70), (-.62, -.72))]])
    for a, q in zip(I, np.roll(I, -1, 0)):
        _line(b, e, [a, q], r * .06)
    g = [(-.52, .02), (.50, .02), (.50, -.13), (.05, -.15), (.0, -.24), (-.14, -.24), (-.24, -.58), (-.50, -.58), (-.36, -.16), (-.52, -.18)]
    _poly(b, e, [u(*p) for p in g])
    for k in range(plus):
        x = (k - (plus - 1) / 2) * .40
        _line(b, m, [u(x - .13, .38), u(x + .13, .38)], r * .09), _line(b, m, [u(x, .25), u(x, .51)], r * .09)
    b.put('raised', e.astype(np.float32) / 255), b.put(into, m.astype(np.float32) / 255)


def oak(b, c=(0, 0), r=1.75, into='raised'):
    """A major's leaf: seven lobes, each folded down its middle."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for a, L in ((90, .92), (48, .86), (132, .86), (4, .82), (176, .82), (-38, .62), (218, .62)):
        t = math.radians(a)
        f = lambda q, d: u(q * math.cos(t) - d * math.sin(t), -.06 + q * math.sin(t) + d * math.cos(t))
        _poly(b, m, C(f(.02, 0), f(.30, .13), f(L * .72, .24), f(L, .0), f(L * .72, -.24), f(.30, -.13)))
        _line(b, l, [f(.06, 0), f(L * .94, 0)], r * .035)
        for q in (.40, .58, .74):
            for s in (1, -1):
                _line(b, l, [f(L * q, 0), f(L * (q + .13), s * .13)], r * .014)
    _line(b, m, S(u(0, -.1), u(.02, -.6), u(.10, -.95)), r * .13, r * .09)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def scorpion(b, c=(0, 0), r=1.75, into='raised'):
    m, l, u = _new(b), _new(b), _in(c, r)
    T = S(u(0, .02), u(-.06, .40), u(.10, .78), u(.44, .90), u(.62, .66), u(.46, .46))
    _line(b, m, T, np.linspace(r * .20, r * .13, len(T)))
    _poly(b, m, [T[-1] + r * np.array(q) for q in ((.05, .10), (.10, -.06), (-.17, -.22), (-.07, .06))])
    for k in range(4, len(T) - 4, 6):
        d = T[k + 1] - T[k - 1]
        d /= np.linalg.norm(d)
        n = np.array([-d[1], d[0]]) * r * .12
        _line(b, l, [T[k] - n, T[k] + n], r * .030)
    _poly(b, m, C(u(0, .16), u(-.20, -.02), u(-.24, -.36), u(0, -.56), u(.24, -.36), u(.20, -.02)))
    for k in range(4):
        _line(b, l, S(u(-.20, .0 - k * .12), u(0, -.05 - k * .12), u(.20, .0 - k * .12)), r * .028)
    for s in (1, -1):
        for k in range(4):
            z = .02 - k * .13
            _line(b, m, S(u(s * .16, z), u(s * (.50 + .05 * k), z + .20 - .10 * k), u(s * (.74 - .03 * k), z - .16 - .08 * k)), r * .075, r * .018)
        _line(b, m, S(u(s * .16, -.40), u(s * .44, -.46), u(s * .56, -.62)), r * .10, r * .13)
        _poly(b, m, C(u(s * .50, -.56), u(s * .72, -.62), u(s * .70, -.86), u(s * .40, -1.0), u(s * .52, -.84), u(s * .44, -.72)))
        _poly(b, m, C(u(s * .44, -.62), u(s * .30, -.76), u(s * .28, -.96), u(s * .40, -.82), u(s * .50, -.74)))
        _dot(b, l, u(s * .07, -.46), r * .03)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


THORN = dict(A='0,0 .28,.55 .5,1|.5,1 .74,.5 1,0|.2,.36 .55,.42 .86,.34', B='.18,0 .12,.5 .2,1|.2,1 .85,.86 .2,.54|.2,.54 .98,.28 .18,0', D='.2,0 .1,.5 .2,1|.2,1 1,.6 .2,0', E='.95,1 .3,.92 .1,.5 .3,.08 .95,0|.12,.52 .5,.56 .82,.5', F='.95,1 .3,.9 .2,0|.22,.5 .5,.56 .82,.5', G='.95,.9 .4,1 .05,.5 .4,0 .9,.14 .88,.48 .5,.44',
             H='.12,0 .2,.5 .1,1|.9,0 .8,.5 .92,1|.18,.5 .5,.44 .82,.5', I='.5,0 .44,.5 .5,1|.2,1 .5,.92 .8,1|.2,0 .5,.08 .8,0', K='.15,0 .22,.5 .12,1|.95,1 .5,.66 .22,.5|.3,.52 .7,.3 1,0', L='.3,1 .2,.5 .16,.06|.16,.06 .6,.1 1,0', M='.05,0 .2,.6 .16,1|.16,1 .4,.6 .5,.3|.5,.3 .6,.6 .84,1|.84,1 .8,.6 .95,0',
             N='.12,0 .2,.5 .14,1|.14,1 .5,.5 .86,0|.86,0 .8,.5 .9,1', O='.5,1 .06,.76 .06,.24 .5,0|.5,0 .94,.24 .94,.76 .5,1', P='.2,0 .16,.5 .2,1|.2,1 1,.76 .2,.46', R='.2,0 .16,.5 .2,1|.2,1 .98,.8 .22,.52|.3,.52 .7,.3 1,0', S='.95,.92 .4,1 .1,.76 .5,.52|.5,.52 .95,.3 .6,.02 .05,.1', T='.0,.95 .5,1 1,.95|.5,1 .44,.5 .5,0', U='.1,1 .14,.4 .5,0 .86,.4 .9,1',
             V='.05,1 .3,.5 .5,0|.5,0 .72,.5 .95,1', W='0,1 .14,.4 .28,0|.28,0 .42,.3 .5,.6|.5,.6 .6,.3 .72,0|.72,0 .86,.4 1,1', X='.05,0 .5,.5 .95,1|.05,1 .5,.5 .95,0', Y='.05,1 .3,.7 .5,.5|.95,1 .7,.7 .5,.5|.5,.5 .46,.25 .5,0', C='.95,.92 .4,1 .05,.5 .4,0 .95,.08', Z='.1,.95 .5,1 .95,.95|.95,.95 .5,.5 .06,.05|.06,.05 .5,0 .95,.06', J='.7,1 .74,.4 .5,0 .1,.14', Q='.5,1 .06,.76 .06,.24 .5,0|.5,0 .94,.24 .94,.76 .5,1|.6,.3 .8,.1 1,-.1')


def thorns(b, text, at, tall, into='inlay', wide=.80):
    """Its red letters: every stroke a claw, thick in the middle, and barbed where it meets another."""
    m, x = _new(b), 0.0
    out = []
    for ch in text.upper():
        if ch in THORN:
            out += [np.array([[float(v) for v in p.split(',')] for p in s.split(' ')]) * (wide, 1) + (x, 0) for s in THORN[ch].split('|')]
            x += wide + .16
        else:
            x += .45
    o = np.asarray(at, float) - ((x - .16) * tall / 2, tall / 2)
    for q in out:
        P = spline(o + q * tall, 10)
        n = len(P)
        t = np.linspace(0, 1, n)
        _line(b, m, P, tall * np.interp(t, [0, .12, .45, .85, 1], [.03, .12, .175, .11, .02]))
        for k, s in ((0, 1), (n - 1, -1)):                    # a barb at each end, bent back
            d = (P[min(n - 1, 3)] - P[0]) if k == 0 else (P[-1] - P[-4])
            d /= np.linalg.norm(d)
            e = np.array([-d[1], d[0]])
            for h in (1, -1):
                B = spline([P[k] + d * s * tall * .10, P[k] + d * s * tall * .02 + e * h * tall * .10, P[k] - d * s * tall * .10 + e * h * tall * .15], 6)
                _line(b, m, B, tall * .09, tall * .010)
    b.put(into, m.astype(np.float32) / 255)


def forward(b, xr, z, tall, n=2, into='inlay'):
    """The menu's arrow: glass squares in a steel frame, going on."""
    m, e = _new(b), _new(b)
    L = xr[1] - xr[0]
    h = tall
    body = [(xr[0], z + .20 * h), (xr[1] - .62 * h, z + .20 * h), (xr[1] - .62 * h, z), (xr[1], z + .5 * h), (xr[1] - .62 * h, z + h), (xr[1] - .62 * h, z + .80 * h), (xr[0], z + .80 * h)]
    for a, q in zip(body, body[1:] + body[:1]):
        _line(b, e, [a, q], h * .08)
    s = (L - .62 * h) / (n + .6)
    for k in range(n):
        x = xr[0] + .09 * h + k * s
        P = box((x, x + s - .10 * h), (z + .30 * h, z + .70 * h))
        _poly(b, m, P)
        for a in P:
            _line(b, e, [a, (x + (s - .10 * h) / 2, z + .5 * h)], h * .02)
    x = xr[0] + .09 * h + n * s
    _poly(b, m, [(x, z + .30 * h), (xr[1] - .52 * h, z + .30 * h), (xr[1] - .52 * h, z + .18 * h), (xr[1] - .14 * h, z + .5 * h), (xr[1] - .52 * h, z + .82 * h), (xr[1] - .52 * h, z + .70 * h), (x, z + .70 * h)])
    b.put(into, m.astype(np.float32) / 255), b.put('raised', e.astype(np.float32) / 255)


def plating(b, c=(0, 0), r=1.75, into='raised'):
    """Its walls: machine parts folded round each other the same on both sides, arrows down the middle."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for s in (1, -1):
        for P in ([(.10, .95), (.55, .95), (.68, .80), (.68, .52), (.50, .38), (.10, .38)], [(.76, .95), (1.0, .95), (1.0, .10), (.60, .10), (.60, .28), (.76, .44)], [(.10, .28), (.42, .28), (.42, .0), (1.0, .0), (1.0, -.40), (.55, -.40), (.36, -.58), (.10, -.58)], [(.46, -.62), (.60, -.50), (1.0, -.50), (1.0, -.95), (.28, -.95), (.28, -.70)]):
            _poly(b, m, [u(s * x, y) for x, y in P])
            q = np.mean(P, 0)
            I = [u(s * (x + (q[0] - x) * .22), y + (q[1] - y) * .22) for x, y in P]
            for a, e in zip(I, I[1:] + I[:1]):
                _line(b, l, [a, e], r * .022)
        for x, y in ((.30, .66), (.86, .30), (.74, -.20), (.66, -.74)):
            _dot(b, m, u(s * x, y), r * .055, 0), _dot(b, l, u(s * x, y), r * .075, line=r * .015)
    for k in range(4):
        z = -.42 - k * .15
        _line(b, m, [u(-.07, z), u(0, z - .08)], r * .05), _line(b, m, [u(.07, z), u(0, z - .08)], r * .05)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def fivefold(b, c=(0, 0), r=1.75):
    """The switch: a star in five hot wedges, let into a cut square."""
    e, i, u = _new(b), _new(b), _in(c, r)
    P = [u(*p) for p in ((-.95, -.6), (-.6, -.95), (.6, -.95), (.95, -.6), (.95, .6), (.6, .95), (-.6, .95), (-.95, .6))]
    for q, w in ((1.0, .09), (.84, .04)):
        for a, d in zip(P, P[1:] + P[:1]):
            _line(b, e, [(np.array(a) - c) * q + c, (np.array(d) - c) * q + c], r * w)
    for k in range(5):
        t = math.radians(90 + 72 * k)
        f = lambda q, d: u(q * math.cos(t + d), -.03 + q * math.sin(t + d))
        _poly(b, i, [f(.72, 0), f(.27, .50), f(.14, .30), f(.14, -.30), f(.27, -.50)]), _line(b, e, [f(.80, math.pi / 5 - .0), f(.44, math.pi / 5)], r * .035)
    _dot(b, i, u(0, -.03), r * .085)
    b.put('raised', e.astype(np.float32) / 255), b.put('inlay', i.astype(np.float32) / 255)


def critical(b, c=(0, 0), r=1.75, into='inlay', text=('CRITICAL', 'HIT')):
    """What it shouts at you when you do it right."""
    rng, m = np.random.default_rng(3), _new(b)
    P = []
    for k in range(32):
        a = TAU * k / 32
        q = r * ((1.0 + rng.uniform(-.10, .06)) if k % 2 == 0 else .74 + rng.uniform(-.03, .05))
        P.append((c[0] + q * math.cos(a), c[1] + q * .80 * math.sin(a)))
    _poly(b, m, P)
    t = np.maximum(_letters(b, text[0], (c[0], c[1] + r * .17), r * .19), _letters(b, text[1], (c[0], c[1] - r * .24), r * .30))
    b.put(into, np.minimum(m, 255 - t).astype(np.float32) / 255)
    e = _new(b)
    for a, q in zip(P, P[1:] + P[:1]):
        _line(b, e, [a, q], r * .035)
    b.put('raised', e.astype(np.float32) / 255)


_f = dict(proud='own')
W = (-1.75, 1.75)
INK, CYAN, ACID, YEL = (.010, .010, .011), (.03, .82, .86), (.38, .85, .01), (.86, .60, .02)
# name: (how it is drawn, what on, blood 0..1, how it is cut)
SHEET = dict(grade_s=((lambda b: grade(b, 'S')), 'medal_gold', 0, _f), grade_d=((lambda b: grade(b, 'D')), 'medal_steel', 0, _f), rank=((lambda b: rank(b, 3, 3)), 'digi_camo', 0, dict(paint=True, gold=INK)), corporal=((lambda b: rank(b, 2, 0, None, (0, -.4))), 'digi_camo', 0, dict(paint=True, gold=INK)),
             card=(card, 'launcher_yellow', 0, dict(proud=(.86, .84, .76), polish=1.0, wake=CYAN, gold=CYAN)), oak=(oak, 'medal_gold', 0, _f), scorpion=(scorpion, 'dragon_iron', 0, dict(proud=(.95, .84, .58), polish=1.6, stand=.07)), thorns=((lambda b: thorns(b, 'PRO', (0, 0), 1.12)), 'dragon_iron', 0, dict(paint=True, gold=(.72, .008, .005))),
             forward=((lambda b: (forward(b, W, .25, 1.35), forward(b, W, -1.45, 1.10, 4))), 'medal_steel', 0, dict(proud='own', paint=True, gold=(.72, .085, .010))), plating=(plating, 'zeus_grey', 0, _f), fivefold=(fivefold, 'dragon_iron', 0, dict(proud=(.12, .30, .24), polish=.9, wake=(1.0, .30, .02), gold=(1.0, .30, .02))),
             critical=(critical, 'zeus_grey', 0, dict(paint=True, gold=YEL)))
