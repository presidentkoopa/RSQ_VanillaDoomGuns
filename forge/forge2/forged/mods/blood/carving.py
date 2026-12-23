"""What Blood cuts, hangs, paints and bleeds on its walls. Drawn new; see docs/mods/blood.md for which wall each came from."""
import math

import cv2
import numpy as np

from ...kit.carving import _dot, _line, _new, _poly, box, lay, skull  # noqa: F401  (skull: the flat one)
from ...kit.solids import spline

C = lambda *P: spline(P, 8, closed=True)
S = lambda *P: spline(P, 10)


def _in(c, r):
    c = np.asarray(c, float)
    return lambda x, y: c + r * np.array([x, y])


# ---- the six keys' signs, and the other seals
def eye(b, c, r, into='raised'):
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, C(u(-.92, .02), u(-.45, .44), u(.10, .50), u(.62, .30), u(.92, -.04), u(.45, -.36), u(-.10, -.40), u(-.60, -.26)))
    _dot(b, m, u(0, .03), r * .40, 0), _dot(b, m, u(0, .03), r * .345), _dot(b, m, u(0, .03), r * .18, 0), _dot(b, m, u(.05, .08), r * .06)
    for k in range(18):                                       # the threads of it
        a = 2 * math.pi * k / 18
        _line(b, l, [u(.20 * math.cos(a), .03 + .20 * math.sin(a)), u(.32 * math.cos(a + .1), .03 + .32 * math.sin(a + .1))], r * .022)
    _line(b, m, S(u(-.86, .30), u(-.40, .66), u(.15, .70), u(.70, .48)), r * .10, r * .05)
    _line(b, m, S(u(-.70, -.42), u(-.10, -.60), u(.55, -.48)), r * .07, r * .03)
    for x, y, d in ((-.55, .02, -.2), (.62, .0, .15), (-.50, -.10, -.18)):
        _line(b, l, S(u(x, y), u(x + d * .5, y + .06), u(x + d * 1.1, y - .02)), r * .03, r * .012)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def moon(b, c, r, into='raised'):
    m, u = _new(b), _in(c, r)
    t = np.linspace(math.radians(58), math.radians(302), 60)
    _poly(b, m, [u(.86 * math.cos(a), .86 * math.sin(a)) for a in t] + [u(.30 + .66 * math.cos(a) * 1.0, .70 * math.sin(a)) for a in np.linspace(math.radians(292), math.radians(68), 60)])
    l = _new(b)
    _line(b, l, S(u(-.42, .20), u(-.28, .27), u(-.16, .20)), r * .045), _line(b, l, S(u(-.36, -.30), u(-.22, -.36), u(-.12, -.28)), r * .045), _line(b, l, S(u(-.14, .06), u(-.05, -.08), u(-.16, -.12)), r * .035)      # it has a face
    for x, y, q in ((-.66, .0, .07), (-.55, -.36, .05), (-.52, .44, .045)):
        _dot(b, l, u(x, y), r * q, line=r * .02)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def flame(b, c, r, into='raised'):
    m, u = _new(b), _in(c, r)
    _poly(b, m, C(u(0, -.84), u(-.52, -.60), u(-.62, -.10), u(-.40, .28), u(-.44, .60), u(-.16, .36), u(-.05, .92), u(.20, .52), u(.26, .20), u(.48, .44), u(.62, -.05), u(.48, -.60)))
    _poly(b, m, C(u(0, -.66), u(-.26, -.42), u(-.20, -.10), u(-.02, .20), u(.12, -.02), u(.26, -.36)), 0)
    _poly(b, m, C(u(.0, -.62), u(-.13, -.42), u(-.03, -.12), u(.12, -.40)))
    lay(b, m, into)


def dagger(b, c, r, into='raised'):
    """Point down, a short fat blade, light on one half of it."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, [u(-.20, .22), u(.20, .22), u(.17, -.45), u(0, -.98), u(-.17, -.45)])
    _line(b, m, S(u(-.46, .20), u(-.30, .31), u(0, .30), u(.30, .31), u(.46, .20)), r * .13), _dot(b, m, u(-.47, .19), r * .085), _dot(b, m, u(.47, .19), r * .085)
    _line(b, m, [u(0, .30), u(0, .80)], r * .17), _dot(b, m, u(0, .90), r * .13)
    _line(b, l, [u(0, .17), u(0, -.80)], r * .035)
    for z in (.44, .54, .64, .74):
        _line(b, l, [u(-.09, z - .02), u(.09, z + .02)], r * .025)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def spider(b, c, r, into='raised'):
    """Seen from above, legs drawn up, a mark on its back."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, C(u(0, .16), u(-.27, .02), u(-.33, -.30), u(-.16, -.62), u(0, -.70), u(.16, -.62), u(.33, -.30), u(.27, .02))), _poly(b, m, C(u(0, .48), u(-.17, .36), u(-.18, .18), u(0, .08), u(.18, .18), u(.17, .36)))
    for s in (1, -1):
        for a, k, e in (((.10, .36), (.52, .80), (.40, 1.0)), ((.14, .28), (.74, .46), (.98, .74)), ((.14, .18), (.72, .06), (.98, -.34)), ((.10, .12), (.56, -.42), (.60, -.96))):
            P = S(u(s * a[0], a[1]), u(s * k[0] * .72, k[1] * .86), u(s * k[0], k[1]), u(s * (k[0] + e[0]) / 2 + s * .04, (k[1] + e[1]) / 2), u(s * e[0], e[1]))
            _line(b, m, P, np.interp(np.linspace(0, 1, len(P)), [0, .5, 1], [r * .085, r * .075, r * .018]))
        _line(b, m, [u(s * .07, .46), u(s * .11, .60)], r * .06, r * .02)
        _poly(b, l, [u(0, -.28), u(s * .13, -.12), u(s * .13, -.44)])                       # two halves of a glass that has run out
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def octagon(c, r, turn=22.5):
    return [(c[0] + r * math.cos(math.radians(45 * k + turn)), c[1] + r * math.sin(math.radians(45 * k + turn))) for k in range(8)]


def seal(b, c, r, what='eye', spikes=0):
    """One of the keys: an iron eight-sided ring with its sign in it. spikes: points all round."""
    m = _new(b)
    _poly(b, m, octagon(c, r)), _poly(b, m, octagon(c, r * .80), 0)
    for k in range(8):
        a = math.radians(45 * k + 22.5)
        _dot(b, m, (c[0] + r * .90 * math.cos(a), c[1] + r * .90 * math.sin(a)), r * .045, 0)
    for k in range(spikes):
        a = 2 * math.pi * k / spikes
        u = lambda q, d: (c[0] + r * q * math.cos(a + d), c[1] + r * q * math.sin(a + d))
        _poly(b, m, [u(.93, -.13), u(1.32, 0), u(.93, .13)])
    lay(b, m, 'raised')
    if what == 'skull':
        skull(b, (c[0], c[1] - r * .02), r * .56, bones=False)
    else:
        dict(eye=eye, moon=moon, flame=flame, dagger=dagger, spider=spider)[what](b, c, r * .62)


def axes(b, c, r, into='raised'):
    """Two double axes crossed behind a skull, a dagger straight down through them."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, [u(-.085, .30), u(.085, .30), u(.065, -.86), u(0, -1.08), u(-.065, -.86)]), _line(b, m, [u(-.22, .56), u(.22, .56)], r * .08), _line(b, m, [u(0, .5), u(0, .88)], r * .08), _dot(b, m, u(0, .96), r * .085)
    for s in (1, -1):
        w = np.array([s * .70, .714])                         # along the haft, up and out
        n = np.array([w[1], -w[0]])
        f = lambda t, d: u(*(w * t + n * d))
        _line(b, m, [f(-1.02, 0), f(1.02, 0)], r * .075), _dot(b, m, f(-1.04, 0), r * .065)
        for y in (1, -1):                                     # both sides of it are blades: a narrow neck, horns, a round edge
            edge = [f(.70 + .36 * math.sin(t), y * (.30 + .13 * math.cos(t))) for t in np.linspace(-1.45, 1.45, 24)]
            _poly(b, m, [f(.62, 0), f(.60, y * .10)] + spline([f(.60, y * .10), f(.50, y * .20), edge[0]], 6).tolist() + edge + spline([edge[-1], f(.90, y * .20), f(.80, y * .10)], 6).tolist() + [f(.78, 0)])
            _line(b, l, [f(.70 + .27 * math.sin(t), y * (.22 + .13 * math.cos(t))) for t in np.linspace(-1.2, 1.2, 20)], r * .02)
    big = _new(b)
    _dot(b, big, u(0, .06), r * .42)
    m = np.minimum(m, 255 - big)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)
    skull(b, u(0, .02), r * .38, into, bones=False)


def goat(b, c, r, into='raised'):
    """A horned skull."""
    m, l, u = _new(b), _new(b), _in(c, r)
    for s in (1, -1):
        P = S(u(s * .14, .42), u(s * .46, .60), u(s * .86, .48), u(s * 1.02, .14), u(s * .86, -.10), u(s * .72, .04))
        _line(b, m, P, np.interp(np.linspace(0, 1, len(P)), [0, .5, 1], [r * .20, r * .15, r * .03]))
        for k in range(4, len(P) - 8, 3):
            t = P[k + 1] - P[k - 1]
            t /= np.linalg.norm(t)
            n = np.array([-t[1], t[0]])
            w = r * np.interp(k / len(P), [0, .5, 1], [.10, .075, .015])
            _line(b, l, [P[k] + n * w, P[k] - n * w], r * .018)
    _poly(b, m, C(u(0, .52), u(-.24, .46), u(-.34, .18), u(-.22, -.10), u(-.15, -.62), u(-.10, -.96), u(.10, -.96), u(.15, -.62), u(.22, -.10), u(.34, .18), u(.24, .46)))
    for s in (1, -1):
        _poly(b, m, C(u(s * .12, .12), u(s * .22, .22), u(s * .30, .12), u(s * .20, .0)), 0)
        _poly(b, m, C(u(s * .02, -.62), u(s * .09, -.60), u(s * .07, -.84), u(s * .02, -.80)), 0)
        _line(b, l, S(u(s * .10, .42), u(s * .06, .05), u(s * .03, -.45)), r * .022)
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


# ---- borders
def teeth(b, xr, z, tall, into='raised', n=None, both=True, seed=3):
    """A row of fangs, or two that shut on each other."""
    rng, m = np.random.default_rng(seed), _new(b)
    n = n or max(2, int((xr[1] - xr[0]) / (tall * .30)))
    s = (xr[1] - xr[0]) / n
    for side in ((1, -1) if both else (1,)):
        foot, d = (z, 1) if side > 0 else (z + tall, -1)
        _line(b, m, [(xr[0], foot), (xr[1], foot)], tall * .16)
        for k in range(n):
            x = xr[0] + (k + (.5 if side > 0 else 0)) * s
            if not xr[0] < x < xr[1]:
                continue
            h, q = tall * rng.uniform(.50, .74) * (1.12 if k % 4 == 1 else 1), rng.uniform(-.10, .10) * s
            _poly(b, m, S((x - s * .30, foot), (x - s * .24, foot + d * h * .5), (x + q, foot + d * h)).tolist() + S((x + q, foot + d * h), (x + s * .24, foot + d * h * .5), (x + s * .30, foot)).tolist())
    return lay(b, m, into, box(xr, (z - tall * .1, z + tall * 1.1)) if into == 'raised' else None, mat=False)


def rose_window(b, c, r, into='raised', n=12):
    """The church's round window: petals of light, a ring of small ones, the hammer's cross in the middle."""
    m, u = _new(b), _in(c, r)
    _dot(b, m, c, r), _dot(b, m, c, r * .93, 0), _dot(b, m, c, r * .90)
    for k in range(n):
        a = 2 * math.pi * k / n
        f = lambda q, d: u(q * math.sin(a + d), q * math.cos(a + d))
        _poly(b, m, C(f(.40, 0), f(.60, -.17), f(.76, -.19), f(.84, 0), f(.76, .19), f(.60, .17)), 0)
        _dot(b, m, f(.345, math.pi / n), r * .052, 0)
    _dot(b, m, c, r * .27, 0), _dot(b, m, c, r * .24)
    for k in range(4):
        a = k * math.pi / 2
        _poly(b, m, C(u(.03 * math.sin(a), .03 * math.cos(a)), u(.15 * math.sin(a - .5), .15 * math.cos(a - .5)), u(.20 * math.sin(a), .20 * math.cos(a)), u(.15 * math.sin(a + .5), .15 * math.cos(a + .5))), 0)
    t = np.linspace(0, 2 * math.pi, 90, endpoint=False)
    return lay(b, m, into, [u(1.02 * math.cos(a), 1.02 * math.sin(a)) for a in t] if into == 'raised' else None, mat=False)


def maw(b, c, r, into='raised'):
    """The hearth that is a skull with its mouth open: hollow eyes over an arch full of teeth."""
    m, l, u = _new(b), _new(b), _in(c, r)
    _poly(b, m, C(u(-.80, -.95), u(-.98, -.3), u(-.96, .40), u(-.60, .90), u(0, .98), u(.60, .90), u(.96, .40), u(.98, -.3), u(.80, -.95)))
    for s in (1, -1):
        _poly(b, m, C(u(s * .12, .30), u(s * .20, .48), u(s * .50, .62), u(s * .80, .60), u(s * .76, .30), u(s * .42, .16)), 0)
        _line(b, l, S(u(s * .07, .44), u(s * .22, .64), u(s * .54, .78), u(s * .86, .72)), r * .04, r * .02)
        _line(b, l, S(u(s * .84, .16), u(s * .82, -.30), u(s * .72, -.80)), r * .035, r * .015)
    _poly(b, m, C(u(0, .26), u(-.12, .04), u(0, .09), u(.12, .04)), 0)
    arch = lambda a, q=1.0: u(-.66 * q * math.cos(a), -.62 + .52 * q * math.sin(a))
    _poly(b, m, [u(-.66, -1.1)] + [arch(a) for a in np.linspace(0, math.pi, 40)] + [u(.66, -1.1)], 0)
    for k in range(9):                                        # its upper teeth, all pointing at what goes in
        a = math.pi * (k + .5) / 9
        _poly(b, m, [arch(a - .15, 1.06), arch(a, .60 if k % 2 else .72), arch(a + .15, 1.06)])
    a = lay(b, m, into)
    b.put('cut', l.astype(np.float32) / 255 * a)


def coffins(b, xr, z, tall, into='cut'):
    """Coffins side by side, each with its cross."""
    n = max(1, int((xr[1] - xr[0]) / (tall * .52)))
    s, m = (xr[1] - xr[0]) / n, _new(b)
    for k in range(n):
        u = lambda x, y: (xr[0] + (k + .5) * s + x * tall, z + y * tall)
        P = [u(-.11, .02), u(-.21, .70), u(-.12, .98), u(.12, .98), u(.21, .70), u(.11, .02), u(-.11, .02)]
        for p, q in zip(P, P[1:]):
            _line(b, m, [p, q], tall * .045)
        _line(b, m, [u(0, .28), u(0, .84)], tall * .05), _line(b, m, [u(-.10, .66), u(.10, .66)], tall * .05)
    return lay(b, m, into)


# ---- decals: for engraved(..., paint=True, gold=BLOOD), or as a picture of their own
FRESH, OLD = (.20, .004, .003), (.060, .010, .005)


def _ragged(b, m, rng, much=.5, cell=.05):
    """What blood does at its edges: eaten into by the grain of what it lies on, thin where there was little of it."""
    n = sum(w * cv2.resize(rng.random((max(4, int(b.h / b.k / (cell * q))), max(4, int(b.w / b.k / (cell * q))))).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC) for q, w in ((1, .30), (3, .35), (9, .35)))
    d = (cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(255 - m, cv2.DIST_L2, 5)) / b.k
    return np.clip((d + (n - .5) * much * .42) * b.k * .45 + .5, 0, 1).astype(np.float32)


def runs(b, at, wide, long, seed=1, into='inlay'):
    """Blood that hit and ran down: many small hits run together, thin tracks from them, a drop at the foot of each."""
    rng, m = np.random.default_rng(seed), _new(b)
    for _ in range(34):
        x, z = rng.normal(0, .25) * wide, rng.normal(0, .13) * wide
        _dot(b, m, (at[0] + x, at[1] + z), wide * rng.uniform(.02, .11) * (1.2 - min(1, abs(x) / wide * 2)))
    for k in range(max(5, int(wide / .15))):
        x = at[0] + wide * float(np.clip(rng.normal(0, .24), -.46, .46))
        L, w = long * rng.uniform(.12, 1) ** 1.5 * (1 - abs(x - at[0]) / wide), rng.uniform(.035, .085)
        t = np.linspace(0, 1, 26)
        P = np.c_[x + .035 * np.sin(rng.uniform(3, 8) * t + k), at[1] - L * t]
        _line(b, m, P, w * np.interp(t, [0, .15, .8, 1], [2.0, .9, .65, 1.0])), _dot(b, m, P[-1], w * rng.uniform(.6, .95))
    b.put(into, _ragged(b, m, rng, .16))


def burst(b, at, r, seed=2, into='inlay'):
    """Blood thrown at a wall: a wet middle that is not round, arms of all lengths, drops that kept going and drew tails."""
    rng, m, at = np.random.default_rng(seed), _new(b), np.asarray(at, float)
    lean = rng.uniform(0, 2 * math.pi)                                    # it came from one side, so most of it went to the other
    for _ in range(26):
        a, q = rng.uniform(0, 2 * math.pi), r * abs(rng.normal(0, .22))
        _dot(b, m, at + q * np.array([math.cos(a), math.sin(a)]), r * rng.uniform(.06, .19))
    for _ in range(95):
        a = lean + rng.normal(0, 1.15) if rng.random() < .6 else rng.uniform(0, 2 * math.pi)
        u, q = np.array([math.cos(a), math.sin(a)]), r * (.25 + rng.exponential(.38))
        w, L = r * rng.uniform(.008, .040), r * rng.uniform(.03, .30)
        if q + L < 1.5 * r:
            _line(b, m, [at + u * q, at + u * (q + L * .7), at + u * (q + L)], [w * .5, w * 1.1, w * 2.0]), _dot(b, m, at + u * (q + L), w * 1.25)
    for _ in range(16):                                                    # joined to the middle still
        a = rng.uniform(0, 2 * math.pi)
        u, L = np.array([math.cos(a), math.sin(a)]), r * rng.uniform(.35, .95)
        _line(b, m, [at, at + u * L * .6, at + u * L], [r * .16, r * .05, r * .012])
    b.put(into, _ragged(b, m, rng, .14))


STROKES = dict(A='0,0 .5,1 1,0|.2,.4 .8,.4', B='0,0 0,1 .7,.85 .1,.52 .8,.25 0,0', C='.95,.8 .5,1 .05,.5 .5,0 .95,.2', D='0,0 0,1 .8,.7 .8,.3 0,0', E='.9,1 0,1 0,0 .9,0|0,.52 .7,.52', F='.9,1 0,1 0,0|0,.52 .7,.52', G='.95,.8 .5,1 .05,.5 .5,0 .95,.15 .95,.45 .6,.45', H='0,0 0,1|.9,0 .9,1|0,.5 .9,.5',
               I='.3,0 .3,1', J='.8,1 .8,.2 .4,0 .05,.2', K='0,0 0,1|.8,1 .05,.5 .85,0', L='0,1 0,0 .8,0', M='0,0 .1,1 .5,.4 .9,1 1,0', N='0,0 0,1 .9,0 .9,1', O='.5,1 .02,.6 .3,0 .85,.15 .95,.7 .5,1', P='0,0 0,1 .8,.8 .1,.45', Q='.5,1 .02,.5 .5,0 .95,.5 .5,1|.6,.3 1,-.1', R='0,0 0,1 .8,.8 .1,.5 .85,0',
               S='.9,.85 .4,1 .1,.75 .8,.35 .5,0 .02,.15', T='0,1 1,1|.5,1 .5,0', U='0,1 .1,.1 .5,0 .85,.1 .9,1', V='0,1 .5,0 .95,1', W='0,1 .2,0 .5,.6 .8,0 1,1', X='0,0 .9,1|0,1 .9,0', Y='0,1 .48,.5 .95,1|.48,.5 .45,0', Z='0,1 .9,1 0,0 .95,0')


def scrawl(b, text, at, tall, seed=5, into='inlay'):
    """Written on the wall with a hand, in what was on it. It runs."""
    rng, m, x = np.random.default_rng(seed), _new(b), 0.0
    out = []
    for ch in text.upper():
        if ch in STROKES:
            j = lambda: rng.uniform(-.05, .05, 2)
            out += [np.array([np.array([float(v) for v in p.split(',')]) * (.62, 1) + j() + (x, rng.uniform(-.03, .03)) for p in s.split(' ')]) for s in STROKES[ch].split('|')]
            x += .62 * (.55 if ch == 'I' else 1) + .24
        else:
            x += .45
    o = np.asarray(at, float) - (x * tall / 2, tall / 2)
    for q in out:
        P = spline(o + q * tall, 9) if len(q) > 2 else np.linspace(o + q[0] * tall, o + q[1] * tall, 10)
        w = tall * rng.uniform(.11, .16)
        _line(b, m, P, w * np.interp(np.linspace(0, 1, len(P)), [0, .3, 1], [1.15, 1, .55]) * (1 + .12 * np.sin(np.linspace(0, 9, len(P)))))
        for _ in range(int(rng.integers(1, 3))):
            p = P[int(rng.integers(len(P)))]
            d = tall * rng.uniform(.2, .75)
            _line(b, m, [p, p - (0, d)], w * .32, w * .18), _dot(b, m, p - (0, d), w * .16)
    b.put(into, m.astype(np.float32) / 255)


def hand(b, at, size, turn=0.0, seed=7, into='inlay', drag=0.0):
    """A bloody hand. drag: how far it slid down, times its size."""
    rng, m, at = np.random.default_rng(seed), _new(b), np.asarray(at, float)
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    u = lambda x, y: at + size * np.array([x * c - y * s, x * s + y * c])
    _poly(b, m, C(u(-.30, -.34), u(-.32, .02), u(-.10, .10), u(.24, .08), u(.30, -.10), u(.18, -.42)))
    for k, (x, L) in enumerate(((-.27, .52), (-.10, .64), (.08, .60), (.24, .44))):
        for a, e in ((.16, .38), (.42, .70), (.74, 1.0)):
            _line(b, m, [u(x * (1 + .25 * a), .06 + L * a), u(x * (1 + .25 * e), .06 + L * e)], size * .115)
    _line(b, m, [u(.30, -.16), u(.50, .06)], size * .13), _line(b, m, [u(.53, .10), u(.62, .24)], size * .12)
    a = m.astype(np.float32) / 255
    y, x = np.mgrid[0:b.h, 0:b.w] / b.k
    n = cv2.resize(rng.random((max(4, b.h // 9), max(4, b.w // 9))).astype(np.float32), (b.w, b.h), interpolation=cv2.INTER_CUBIC)
    a = a * np.clip((n - .22) * 5, 0, 1)                      # skin does not print all over
    if drag:                                                  # where it slid: streaks up from each finger, thinning
        q = _new(b)
        for x, L in ((-.27, .52), (-.10, .64), (.08, .60), (.24, .44)):
            for _ in range(5):
                o = x * 1.25 + rng.uniform(-.05, .05)
                e = u(o, .06 + L)
                _line(b, q, [e, u(o + rng.uniform(-.03, .03), .06 + L + drag * rng.uniform(.35, 1))], size * .035, size * .008)
        a = np.maximum(a, q.astype(np.float32) / 255)
    b.put(into, a)


def claws(b, at, long, n=4, turn=-20.0, seed=8, into='cut'):
    """Four nails dragged through it."""
    rng, m = np.random.default_rng(seed), _new(b)
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    for k in range(n):
        x, L = (k - (n - 1) / 2) * long * .15, long * rng.uniform(.75, 1.0) * (1 - .12 * abs(k - (n - 1) / 2))
        P = [np.array(at) + ((x + .03 * long * math.sin(3 * t)) * c + (t - .5) * L * s, -(x * s) + (t - .5) * L * c) for t in np.linspace(0, 1, 20)]
        _line(b, m, P, np.interp(np.linspace(0, 1, 20), [0, .3, 1], [.02, .07, .012]) * long * .5)
    b.put(into, m.astype(np.float32) / 255)


_f = dict(proud='own')
_b = dict(paint=True, gold=FRESH)
_o = dict(paint=True, gold=OLD)
W = (-1.7, 1.7)
# name: (how it is drawn, what on, blood thrown at it 0..1, how it is cut)
SHEET = dict(dagger=(lambda b: seal(b, (0, 0), 1.75, 'dagger'), 'crypt_iron', 0, _f), spider=(lambda b: seal(b, (0, 0), 1.35, 'spider', 14), 'crypt_iron', 0, _f), eye=(lambda b: seal(b, (0, 0), 1.75, 'eye'), 'crypt_iron', 0, _f), moon=(lambda b: seal(b, (0, 0), 1.75, 'moon'), 'crypt_iron', 0, _f), skull=(lambda b: seal(b, (0, 0), 1.75, 'skull'), 'crypt_iron', .3, _f), flame=(lambda b: seal(b, (0, 0), 1.35, 'flame', 14), 'crypt_iron', 0, _f),
             axes=(lambda b: axes(b, (0, 0), 1.65), 'crypt_bronze', 0, _f), goat=(lambda b: goat(b, (0, .1), 1.65), 'blood_planks', 0, _f), fangs=(lambda b: teeth(b, W, -.75, 1.5), 'crypt_iron', .5, _f), rose_window=(lambda b: rose_window(b, (0, 0), 1.75), 'grave_marble', 0, _f),
             hearth=(lambda b: maw(b, (0, 0), 1.75), 'grave_marble', .35, _f), coffins=(lambda b: coffins(b, W, -1.5, 3.0), 'grave_marble', 0, {}), runs=(lambda b: runs(b, (0, 1.1), 2.4, 2.8), 'grave_marble', 0, _b), burst=(lambda b: burst(b, (0, 0), 1.3), 'grave_marble', 0, _b),
             scrawl=(lambda b: scrawl(b, 'I LIVE', (0, .3), .80), 'blood_planks', 0, dict(paint=True, gold=(.34, .010, .006))), hand=(lambda b: hand(b, (0, -.4), 1.8), 'hide', 0, _o), slid=(lambda b: hand(b, (0, -.9), 1.4, 6, drag=1.0), 'crypt_iron', 0, _b), claws=(lambda b: claws(b, (0, 0), 3.0), 'hide', 0, {}))
