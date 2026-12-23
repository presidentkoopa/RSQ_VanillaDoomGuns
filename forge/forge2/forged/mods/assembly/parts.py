"""Assembly Line's own fittings: what rolls, lifts, opens and drops in a factory that only makes crates. Only this level's. In cm, facing -y, up +z, middle at 0."""
import math

import numpy as np

from ...kit.bin import at, ring, tube
from ...kit.solids import join, spline, turned
from ..knack import C3, ball, balls, bush, fret
from ..mud import Mud
from . import carving as K

TAU = 2 * math.pi
L = np.linspace
FWD = (0, 0, -90)
B = K.box


def lens(c, r, deep=.5):
    P = [(-r * deep * math.cos(t), r * math.sin(t)) for t in L(0, math.pi / 2, 10)]
    return turned(P + [(.12, r), (.12, 0)], c, 'y', 28)


def studs(P, r=.07, axis='y'):
    """Dome heads, facing you (or up)."""
    Q = [(-r * .75 * math.cos(t), r * math.sin(t)) for t in L(0, math.pi / 2, 6)] + [(.05, r), (.05, 0)]
    if axis == 'y':
        return join([turned(Q, p, 'y', 12) for p in P])
    return join([turned([(-a, b) for a, b in Q[::-1]], p, 'z', 12) for p in P])


# ================================================================ what it makes, and what it makes it on
def _crate(v, c, r, slat=5):
    x, y, z = c
    v.add(v.box((x - r * .93, x + r * .93), (y - r * .93, y + r * .93), (z - r * .93, z + r * .93), .02))
    for k in range(1, slat):
        q = z - r * .8 + 1.6 * r * k / slat
        v.cut(v.box((x - 9, x + 9), (y - 9, y - r * .85), (q - .025, q + .025))), v.cut(v.box((x - 9, x - r * .85), (y - 9, y + 9), (q - .025, q + .025))), v.cut(v.box((x + r * .85, x + 9), (y - 9, y + 9), (q - .025, q + .025)))
        q = x - r * .8 + 1.6 * r * k / slat
        v.cut(v.box((q - .025, q + .025), (y - 9, y + 9), (z + r * .85, z + 9)))
    w = r * .17
    for a in (1, -1):
        for b in (1, -1):
            v.add(v.box(sorted((x + a * (r - w), x + a * r)) if False else (x + a * (r - w / 2) - w / 2 - .01, x + a * (r - w / 2) + w / 2 + .01), (y + b * (r - w / 2) - w / 2 - .01, y + b * (r - w / 2) + w / 2 + .01), (z - r, z + r), .02))
            v.add(v.box((x + a * (r - w / 2) - w / 2 - .01, x + a * (r - w / 2) + w / 2 + .01), (y - r, y + r), (z + b * (r - w / 2) - w / 2 - .01, z + b * (r - w / 2) + w / 2 + .01), .02))
            v.add(v.box((x - r, x + r), (y + a * (r - w / 2) - w / 2 - .01, y + a * (r - w / 2) + w / 2 + .01), (z + b * (r - w / 2) - w / 2 - .01, z + b * (r - w / 2) + w / 2 + .01), .02))
    return v


def crate(vox=.036):
    """crate.obj: the product."""
    v = Mud((-1.85, 1.85), (-1.85, 1.85), (-1.85, 1.85), vox)
    _crate(v, (0, 0, 0), 1.7)
    for s in (1, -1):
        d = v.side([(-1.25, s * 1.25 - .14), (-1.25, s * 1.25 + .14), (1.25, -s * 1.25 + .14), (1.25, -s * 1.25 - .14)]) if s > 0 else None
        if d is not None:
            v.add(v.meet(np.broadcast_to(np.minimum(v.Y + 1.68, -1.50 - v.Y), v.F.shape), d[:, None, :], .02))
    return at(v.mesh(), scale=.74)


def crate_nails():
    P = [(s * 1.56, -1.72, t * z) for s in (1, -1) for t in (1, -1) for z in (1.56, 1.32)] + [(s * 1.30, -1.72, t * 1.56) for s in (1, -1) for t in (1, -1)]
    return at(studs(P, .055), scale=.74)


def belt_frame(vox=.038):
    """The line itself: two orange rails, legs, rollers (belt_rolls, belt_loop, belt_load)."""
    v = Mud((-2.6, 2.6), (-1.35, 1.35), (-1.9, .35), vox)
    for y in (-1.12, 1.12):
        v.add(v.box((-2.45, 2.45), (y - .12, y + .12), (-.62, .12), .05))
        v.cut(v.box((-2.15, 2.15), sorted((y * 1.05, y * 9)), (-.42, -.10), .04), .02)
        for x in (-1.75, 1.75):
            v.add(v.box((x - .16, x + .16), (y - .16, y + .16), (-1.72, -.5), .04), .03).add(v.box((x - .30, x + .30), (y - .24, y + .24), (-1.82, -1.66), .04), .03)
    for x in (-1.75, 1.75):
        v.add(v.box((x - .08, x + .08), (-1.1, 1.1), (-1.35, -1.18), .03), .03)
    return v.mesh()


def belt_loop():
    v = Mud((-2.5, 2.5), (-.42, .42), (-1.1, 1.1), .036)
    w = lambda e: [(-2.05 + (.30 + e) * math.cos(t), (.30 + e) * math.sin(t)) for t in L(math.pi / 2, 3 * math.pi / 2, 14)] + [(2.05 + (.30 + e) * math.cos(t), (.30 + e) * math.sin(t)) for t in L(-math.pi / 2, math.pi / 2, 14)]
    P = np.array(w(.0) + w(.0)[:1])
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    m = Mud((-2.6, 2.6), (-1.02, 1.02), (-.55, .55), .034)
    m.add(m.plate(np.array(w(.05)), .96, .03)).cut(m.plate(np.array(w(-.05)), 2, .0))
    for s in np.arange(0, d[-1] - .05, d[-1] / 34):
        p = np.array([np.interp(s, d, P[:, j]) for j in (0, 1)])
        q = np.array([np.interp((s + .02) % d[-1], d, P[:, j]) for j in (0, 1)]) - p
        n = np.array([-q[1], q[0]]) / (np.hypot(*q) + 1e-9)
        n = -n if n @ (p - np.array([np.clip(p[0], -2.05, 2.05), 0])) < 0 else n
        m.add(m.worm([(*(p + n * .07),)[:1] + (-.88,) + (p[1] + n[1] * .07,), (p[0] + n[0] * .07, .88, p[1] + n[1] * .07)], .055), .02)
    return at(m.mesh(), (0, 0, -.10))


def belt_rolls():
    return join([turned([(-1.02, 0), (-1.02, .10), (-.96, .24), (.96, .24), (1.02, .10), (1.02, 0)], (x, 0, -.10), 'y', 24) for x in (-2.05, -1.23, -.41, .41, 1.23, 2.05)] + [studs([(x, -1.24, -.52) for x in L(-2.1, 2.1, 7)], .06)])


def belt_load():
    v = Mud((-1.75, 1.65), (-.95, .95), (.2, 1.75), .036)
    _crate(v, (-.92, .05, .92), .64, 4), _crate(v, (.88, -.10, .88), .60, 4)
    return v.mesh()


def jump_pad(vox=.036):
    """OJUMPA1: the quick way up (pad_plate, pad_lines, pad_lit)."""
    v = Mud((-2.15, 2.15), (-2.15, 2.15), (-.62, .42), vox)
    v.add(v.box((-2.0, 2.0), (-2.0, 2.0), (-.50, -.05), .08))
    for i in range(8):
        for j in range(8):
            if i in (0, 7) or j in (0, 7):
                x, y = -1.75 + .5 * i, -1.75 + .5 * j
                v.add(v.box((x - .22, x + .22), (y - .22, y + .22), (-.2, .10), .05))
    for s in (1, -1):
        for t in (1, -1):
            v.add(v.box(sorted((s * .42, s * .82)), sorted((t * .42, t * .82)), (-.2, .10), .04))
    return at(v.mesh(), (0, 0, 0), (38, 0, 0))


def pad_lines():
    t = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    return at(join([tube([(x * r, y * r, .0) for x, y in t], .038, 8, close=True) for r in L(.98, 1.40, 5)]), (0, 0, 0), (38, 0, 0))


def pad_lit():
    v = Mud((-.95, .95), (-.95, .95), (-.2, .25), .030)
    for x0, x1, y0, y1 in ((-.38, .38, -.82, .82), (-.82, .82, -.38, .38)):
        v.add(v.box((x0, x1), (y0, y1), (-.1, .13), .04))
    for q in (-.38, .0, .38):
        v.cut(v.box((q - .015, q + .015), (-9, 9), (.10, 9))), v.cut(v.box((-9, 9), (q - .015, q + .015), (.10, 9)))
    return at(v.mesh(), (0, 0, 0), (38, 0, 0))


# ================================================================ the building
def _struts(b, m):
    for P, w in (([(-1.86, -1.86), (1.86, -1.86), (1.86, 1.86), (-1.86, 1.86), (-1.86, -1.86)], .42), ([(-1.7, .16), (1.7, .16)], .28), ([(-1.6, -1.7), (-.46, .16), (.46, .16), (1.6, -1.7)], .26), ([(-1.3, 1.7), (-.46, .16)], .24), ([(1.3, 1.7), (.46, .16)], .24), ([(-1.7, .98), (1.7, .98)], .18)):
        K._line(b, m, P, w)
    K._poly(b, m, B((-9, 9), (2.03, 9)), 0)


def blast_door():
    """ODOORA02: it goes up, fast, and it does not look first (door_mesh, door_studs)."""
    return fret(_struts, 2.15, .30, vox=.034, edge=.06)


def door_mesh():
    def draw(b, m):
        K._poly(b, m, B((-1.80, 1.80), (-1.80, 1.80)))
        for i in range(-10, 11):
            for j in range(-11, 12):
                x, z = i * .21 + (.105 if j % 2 else 0), j * .182
                K._poly(b, m, [K.pol((x, z), .088, TAU * k / 6 + math.pi / 6) for k in range(6)], 0)
    return fret(draw, 1.95, .06, y=.10, vox=.030, edge=.01, dots=90)


def door_studs():
    P = [(s * 1.86, -.32, z) for s in (1, -1) for z in L(-1.6, 1.6, 7)] + [(x, -.32, s * 1.86) for s in (1, -1) for x in L(-1.25, 1.25, 5)] + [(s * .46, -.32, .16) for s in (1, -1)]
    return studs(P, .085)


def lever_box(vox=.034):
    """OSWTCHI0: down is stop. It is down (lever_arm, lever_red)."""
    v = Mud((-1.2, 1.2), (-.8, .7), (-2.2, 2.2), vox)
    v.add(v.box((-.95, .95), (-.42, .55), (-2.05, 2.05), .08)).add(v.box((-.80, .80), (-.56, -.3), (-1.85, .55), .05), .02).add(v.box((-.80, .80), (-.54, -.3), (.70, 1.88), .05), .02)
    v.cut(v.box((-.13, .13), (-9, -.2), (-1.55, -.35), .05), .03).cut(v.box((-.48, .48), (-9, -.48), (-.05, .36), .05), .02)
    for k in range(4):
        v.cut(v.box((-.55, .55), (-9, -.46), (.90 + .22 * k, 1.00 + .22 * k), .03), .02)
    for s in (1, -1):
        for z in (-1.70, .40, .85, 1.74):
            v.add(v.egg((s * .66, -.56, z), (.075, .06, .075)), .02)
    return v.mesh()


def lever_arm():
    return join([tube([(0, -.30, -.95), (0, -1.0, -1.38)], .11, 14), ball((0, -1.06, -1.42), .27, 20), bush([(-.10, .16), (-.10, .24), (.10, .24), (.10, .16)], 'y', (0, -.50, -1.10))])


def lever_red():
    v = Mud((-.6, .6), (-.7, -.4), (-.15, .45), .024)
    v.add(v.box((-.42, .42), (-.60, -.45), (.0, .31), .05))
    return v.mesh()


_RNG = np.random.default_rng(3)
_ON = _RNG.integers(0, 5, 16)


def button_plate(vox=.034):
    """OSWTCHC0: sixteen, and it does matter which (button_a to _d)."""
    v = Mud((-2.05, 2.05), (-.62, .55), (-2.05, 2.05), vox)
    v.add(v.box((-1.9, 1.9), (-.25, .42), (-1.9, 1.9), .10))
    for k in range(16):
        x, z = -1.29 + .86 * (k % 4), -1.29 + .86 * (k // 4)
        v.add(v.rody(x, z, .37, -.40, .1, .05), .02).cut(v.rody(x, z, .28, -9, -.24), .02)
    return v.mesh()


def _btn(which):
    out = []
    for k in range(16):
        if which(k):
            x, z = -1.29 + .86 * (k % 4), -1.29 + .86 * (k // 4)
            y = -.34 if _ON[k] == 0 else -.46
            v = Mud((x - .32, x + .32), (-.62, -.1), (z - .32, z + .32), .022)
            v.add(v.rody(x, z, .25, y, -.15, .05))
            for j in range(3):
                a = TAU * j / 3 + math.pi / 2
                v.cut(v.egg((x + .11 * math.cos(a), y, z + .11 * math.sin(a)), (.05, .06, .05)), .01)
            out.append(v.mesh())
    return join(out)


def button_a():
    return _btn(lambda k: _ON[k] in (0, 1))


def button_b():
    return _btn(lambda k: _ON[k] == 2)


def button_c():
    return _btn(lambda k: _ON[k] == 3)


def button_d():
    return _btn(lambda k: _ON[k] == 4)


def truss():
    """ind1brij.obj: a length of the bridge: two beams, a deck of plate, braces under (truss_deck)."""
    def draw(b, m):
        for z in (.62, -.92):
            K._line(b, m, [(-2.5, z), (2.5, z)], .22)
        for k in range(5):
            x = -2.4 + 1.2 * k
            K._line(b, m, [(x, .62), (x, -.92)], .16)
            if k < 4:
                K._line(b, m, [(x, -.92), (x + 1.2, .62)] if k % 2 else [(x, .62), (x + 1.2, -.92)], .13)
    f = fret(draw, 2.7, .11, vox=.032, tall=1.3, edge=.03)
    return at(join([at(f, (0, -.95, 0)), at(f, (0, .95, 0))] + [tube([(x, -.95, -.92), (x, .95, -.92)], .08, 6) for x in L(-2.4, 2.4, 5)]), (0, 0, 0), (10, 0, 0))


def truss_deck():
    v = Mud((-2.6, 2.6), (-1.2, 1.2), (.6, 1.0), .032)
    v.add(v.box((-2.5, 2.5), (-1.1, 1.1), (.72, .86), .02))
    for i in range(12):
        for j in range(5):
            x, y = -2.25 + .41 * i, -.84 + .42 * j
            v.add(v.worm([(x - .09, y - (.09 if (i + j) % 2 else -.09), .87), (x + .09, y + (.09 if (i + j) % 2 else -.09), .87)], .035))
    return at(v.mesh(), (0, 0, 0), (10, 0, 0))


def _rock(seed, r=(1.55, 1.15, 1.25), n=20):
    rng = np.random.default_rng(seed)
    v = Mud(*[(-q * 1.5, q * 1.5) for q in r], .040)
    P = rng.normal(0, 1, (n, 3))
    P /= np.linalg.norm(P, axis=1)[:, None]
    v.add(v.hull(P * np.array(r) * rng.uniform(.86, 1.14, (n, 1))))
    for _ in range(7):
        d = rng.normal(0, 1, 3)
        d /= np.linalg.norm(d)
        c = d * np.array(r) * .98
        e = np.cross(d, rng.normal(0, 1, 3))
        e /= np.linalg.norm(e)
        v.cut(v.worm([c - e * .9, c + rng.normal(0, .08, 3), c + e * .9], [.03, rng.uniform(.10, .18), .03]), .04)
    return v.mesh()


def void_rocks():
    """voidrock.obj: three pieces of somewhere, going round (rock_chain)."""
    return join([at(_rock(4), (-.35, 0, -.25), (12, 20, 0)), at(_rock(9), (1.55, -.35, 1.35), (30, 0, 40), scale=.42), at(_rock(13), (-1.62, -.2, 1.42), (0, 50, 10), scale=.27)])


def rock_slab():
    """There is still a bit of floor stuck to it."""
    v = Mud((-1.8, 1.8), (-1.5, 1.5), (-.4, .5), .036)
    v.add(v.hull([(x, y, z) for x, y in ((-.95, -.62), (.15, -.95), (.98, -.40), (.72, .55), (-.30, .82), (-1.05, .30)) for z in (-.15, .10)]))
    return at(v.mesh(), (-.38, -.1, .98), (12, 14, 0))


def fern_pot():
    """fern.obj: somebody waters it (fern, fern_soil)."""
    v = Mud((-1.2, 1.2), (-1.2, 1.2), (-2.1, -.3), .034)
    v.add(v.hull([(s * .72, t * .72, -1.95) for s in (1, -1) for t in (1, -1)] + [(s * .95, t * .95, -.55) for s in (1, -1) for t in (1, -1)])).add(v.box((-1.05, 1.05), (-1.05, 1.05), (-.72, -.42), .05), .02).cut(v.box((-.82, .82), (-.82, .82), (-.70, 9), .04), .03)
    return v.mesh()


def fern():
    rng, out = np.random.default_rng(6), []
    for k in range(11):
        a, r, h = TAU * k / 11 + rng.uniform(-.2, .2), rng.uniform(1.1, 1.85), rng.uniform(1.2, 2.3)
        d, n = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        P = C3((*(d[:2] * .12), -.62), (*(d[:2] * r * .35), -.62 + h * .85), (*(d[:2] * r * .8), -.62 + h), (*(d[:2] * r * 1.18), -.62 + h * .72))
        out.append(tube(P, L(.045, .012, len(P)), 6))
        for i in range(3, len(P) - 1):
            t = i / len(P)
            w = .62 * math.sin(math.pi * min(1, t * 1.02)) ** .7 * r / 1.6 + .04
            f = P[min(i + 1, len(P) - 1)] - P[i - 1]
            f /= np.linalg.norm(f)
            for s in (1, -1):
                q = P[i] + n * s * w + f * w * .55 - np.array((0, 0, .18 * w))
                c = (P[i] + q) / 2 + f * w * .02
                u = f * .085
                V = np.array([P[i] - u * .4, c + u * 1.0, q, c - u * 1.0], np.float32)
                V = np.r_[V + (0, 0, .008), V - (0, 0, .008)].astype(np.float32)
                F = np.array([(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (0, 4, 5), (0, 5, 1), (1, 5, 6), (1, 6, 2), (2, 6, 7), (2, 7, 3), (3, 7, 4), (3, 4, 0)], np.int32)
                if s < 0:
                    F = F[:, ::-1]
                out.append((V, np.ascontiguousarray(F), np.zeros(8, np.float32)))
    return join(out)


def fern_soil():
    v = Mud((-.9, .9), (-.9, .9), (-.95, -.4), .036)
    v.add(v.box((-.84, .84), (-.84, .84), (-.9, -.62), .05)).add(v.egg((0, 0, -.66), (.6, .6, .14)), .1)
    return v.mesh()


def water_box(vox=.036):
    """0WATER01, OFALLW11: a sluice: it comes in at the top and goes out at the bottom, lit (water_run)."""
    v = Mud((-1.75, 1.75), (-1.15, 1.35), (-2.1, 2.0), vox)
    v.add(v.box((-1.6, 1.6), (-.2, 1.2), (-1.95, 1.85), .06)).add(v.box((-1.6, 1.6), (-1.05, .3), (-1.95, -1.0), .06), .02)
    v.cut(v.box((-1.12, 1.12), (-9, .55), (-.9, 1.35), .05), .03).cut(v.box((-1.30, 1.30), (-.80, .3), (-1.45, 9), .04), .03) if False else v.cut(v.box((-1.18, 1.18), (-.82, .62), (-1.52, 1.36), .05), .03)
    for s in (1, -1):
        for z in L(-1.70, 1.62, 6):
            v.add(v.egg((s * 1.40, -.20 if z > -.95 else -1.05, z), (.075, .06, .075)), .02)
    return v.mesh()


def water_run():
    v = Mud((-1.2, 1.2), (-.9, .7), (-1.6, 1.4), .036)
    v.add(v.box((-1.17, 1.17), (.20, .62), (-1.5, 1.35), .02)).add(v.box((-1.17, 1.17), (-.81, .5), (-1.51, -1.18), .02), .35)
    for k in range(9):
        x = -1.0 + .25 * k
        v.add(v.worm(C3((x, .20, 1.3), (x + .03, .16, .2), (x - .02, .10, -.8), (x, -.25, -1.22)), .055 + .02 * (k % 3)), .05)
    return v.mesh()


def light_ladder():
    """OLGHTB02: they are on, so the line is running (ladder_rungs)."""
    v = Mud((-.95, .95), (-.42, .42), (-2.4, 2.4), .034)
    v.add(v.box((-.80, .80), (-.05, .32), (-2.25, 2.25), .05))
    for s in (1, -1):
        v.add(v.box(sorted((s * .58, s * .80)), (-.32, .1), (-2.25, 2.25), .05), .02)
    for t in (1, -1):
        v.add(v.box((-.80, .80), (-.34, .1), sorted((t * 2.0, t * 2.25)), .05), .02)
    return v.mesh()


def ladder_rungs():
    return join([turned([(-.52, 0), (-.52, .06), (-.46, .10), (.46, .10), (.52, .06), (.52, 0)], (0, -.16, z), 'x', 16) for z in L(-1.80, 1.80, 14)])


# ================================================================ on a gun
def square_brake():
    """Muzzle: a door off the line, wrapped round the end: square, three ways out each side."""
    v = Mud((-.05, 4.0), (-1.35, 1.35), (-1.35, 1.35), .030)
    v.add(v.rodx(0, 0, .95, 0, .9, .06)).add(v.box((.6, 3.8), (-1.15, 1.15), (-1.15, 1.15), .16), .06)
    v.cut(v.rodx(0, 0, .52, -9, 9), .05).cut(v.box((1.1, 3.35), (-.82, .82), (-.82, .82), .10), .03)
    for k in range(3):
        for s in (1, -1):
            Q = [(1.22 + .74 * k, -.72), (1.22 + .74 * k + .34, -.72), (1.22 + .74 * k + .56, .72), (1.22 + .74 * k + .22, .72)]
            v.cut(v.hull([(x, y, z) for y in (s * .6, s * 2) for x, z in Q]), .03), v.cut(v.hull([(x, z, y) for y in (s * .6, s * 2) for x, z in Q]), .03)
    return v.mesh()


def brake_studs():
    P = [(x, y, z) for x in (.80, 3.60) for y in (-.85, 0, .85) for z in (0,)]
    out = []
    for t, a in (((0, 0, 0), 0), ((90, 0, 0), 1), ((180, 0, 0), 2), ((270, 0, 0), 3)):
        out.append(at(studs([(x, -1.16, y) for x, y, _ in P], .075), (0, 0, 0), t))
    return join(out)


def brake_ring():
    return bush([(3.70, .50), (3.70, .98), (3.90, 1.0), (4.02, .92), (4.02, .54), (3.92, .50)])


def door_sight():
    """Top: the struts of the blast door with the middle left out."""
    def draw(b, m):
        K._line(b, m, [(-1.30, -1.05), (1.30, -1.05), (1.30, 1.25), (-1.30, 1.25), (-1.30, -1.05), (1.0, -1.05)], .24)
        for s in (1, -1):
            for t in (1, -1):
                K._line(b, m, [(s * 1.3, .1 + t * 1.15), (s * .40, .1 + t * .40)], .10)
    return at(fret(draw, 1.55, .13, vox=.024, edge=.03, tall=1.5), (0, 0, 1.80), FWD)


def sight_foot():
    v = Mud((-1.3, 1.3), (-1.0, 1.0), (-.05, .75), .030)
    v.add(v.box((-1.15, 1.15), (-.60, .60), (0, .38), .05)).add(v.box((-.36, .36), (-.95, .95), (.28, .66), .05), .03)
    for x in (-.80, .80):
        v.add(v.rody(x, .19, .14, -.72, .72, .03), .02)
    return v.mesh()


def sight_lamps():
    return join([ball((-.02, s * 1.30, 1.90 + t * 1.15), .085, 12) for s in (1, -1) for t in (1, -1)] + [ball((0, 0, 1.90), .055, 14), tube([(0, 0, .78), (0, 0, 1.88)], [.04, .02], 8)])


_LT = dict(to=(.35, .52, .10), turn=(0, 90, 0), scale=.62)


def side_ladder():
    return join([at(at(light_ladder(), (0, 0, 0), (0, 0, 180)), **_LT), _plate()])


def _plate():
    v = Mud((-.8, 1.5), (-.02, .4), (-.6, .8), .030)
    v.add(v.box((-.65, 1.35), (0, .36), (-.38, .58), .05))
    return v.mesh()


def side_rungs():
    return at(at(ladder_rungs(), (0, 0, 0), (0, 0, 180)), **_LT)


def pry_bar():
    """Under: it opens crates. You are a crate."""
    P = C3((.2, 0, -.95), (2.5, 0, -.95), (5.2, 0, -.95), (6.3, 0, -1.0), (6.95, 0, -1.45), (6.75, 0, -2.05))
    v = Mud((-.1, 7.5), (-.45, .45), (-2.6, -.6), .030)
    n = len(P)
    v.add(v.worm(P[:n - 6], .21))
    v.add(v.hull([(7.08, y, -1.30) for y in (-.2, .2)] + [(6.62, y, -1.35) for y in (-.2, .2)] + [(6.45, y, -2.45) for y in (-.32, .32)] + [(6.60, y, -2.45) for y in (-.32, .32)]), .10)
    v.add(v.worm(P[n - 9:n - 3], .21), .05)
    v.cut(v.hull([(6.0, 0, -2.0), (7.2, 0, -2.0)] + [(x, y, -2.7) for x in (6.0, 7.2) for y in (-.12, .12)]), .02)
    return v.mesh()


def bar_clamps():
    v = Mud((.1, 3.9), (-.62, .62), (-1.45, .05), .030)
    v.add(v.box((.3, 3.5), (-.36, .36), (-.40, 0), .05))
    for x in (.85, 2.95):
        v.add(v.box((x - .30, x + .30), (-.46, .46), (-1.32, -.1), .08), .03).cut(v.rodx(0, -.95, .20, x - 1, x + 1), .02)
        v.add(v.rody(x, -.62, .13, -.55, .55, .04), .02)
    return v.mesh()


def crate_mag():
    """Magazine: the product, at last useful."""
    v = Mud((-1.55, 1.55), (-1.2, 1.2), (-4.0, .1), .034)
    w = Mud((-1.55, 1.55), (-1.55, 1.55), (-1.55, 1.55), .034)
    _crate(w, (0, 0, 0), 1.35)
    a, f, b = w.mesh()
    return at((a * np.array((1, .72, 1), np.float32), f, b), (0, 0, -2.35))


def mag_iron():
    v = Mud((-1.55, 1.55), (-1.15, 1.15), (-1.25, .1), .032)
    v.add(v.box((-1.15, 1.15), (-.74, .74), (-.75, 0), .06)).add(v.box((-1.42, 1.42), (-1.03, 1.03), (-1.12, -.70), .05), .03).cut(v.box((-.90, .90), (-.48, .48), (-.45, 9), .03), .02)
    return v.mesh()


def mag_paint():
    def draw(b, m):
        x = 0
        K._poly(b, m, [(x, -.85), (x + .55, -.15), (x + .22, -.15), (x + .22, .85), (x - .22, .85), (x - .22, -.15), (x - .55, -.15)])
    f = fret(draw, .95, .02, vox=.020, edge=.0)
    return join([at(f, (0, -.955, -2.35)), at(f, (0, .955, -2.35))])


def _hang(p):
    return at(p, (.05, 0, -1.95), (0, 0, 14))


def tiny_crate():
    v = Mud((-.78, .78), (-.78, .78), (-.78, .78), .024)
    _crate(v, (0, 0, 0), .70, 4)
    return _hang(v.mesh())


def tiny_paint():
    def draw(b, m):
        for x in (-.24, .24):
            K._poly(b, m, [(x, -.40), (x + .19, -.12), (x + .08, -.12), (x + .08, .34), (x - .08, .34), (x - .08, -.12), (x - .19, -.12)])
    f = fret(draw, .5, .014, vox=.014, edge=.0, dots=150)
    return _hang(join([at(f, (0, .665, 0)), at(f, (0, -.665, 0))]))


def tiny_rope():
    t = [(0, 0, -.45), (.02, 0, -.8), (.04, 0, -1.22)]
    return join([at(ring(.24, .05), (0, 0, -.25)), tube(C3(*t), .04, 10), _hang(join([tube([(-.72, 0, .72), (0, 0, .735), (.72, 0, .72), (.735, 0, 0), (.72, 0, -.72), (0, 0, -.735), (-.72, 0, -.72), (-.735, 0, 0)], .035, 8, close=True)]))])


SHEET = dict(crate=(crate, 'crate_slat', 0), belt_frame=(belt_frame, 'line_orange', 0), jump_pad=(jump_pad, 'coal_plate', 0), blast_door=(blast_door, 'line_orange', 0), lever_box=(lever_box, 'coal_plate', 0), button_plate=(button_plate, 'press_steel', 0), truss=(truss, 'line_orange', 0), void_rocks=(void_rocks, 'void_rock', 0),
             fern_pot=(fern_pot, 'orange_tile', 0), water_box=(water_box, 'coal_plate', 0), light_ladder=(light_ladder, 'coal_plate', 0))
WITH = dict(crate=[('crate_nails', crate_nails, 'press_steel')], belt_frame=[('belt_loop', belt_loop, 'belt_rubber'), ('belt_rolls', belt_rolls, 'press_steel'), ('belt_load', belt_load, 'crate_slat')], jump_pad=[('pad_lines', pad_lines, 'run_lamp'), ('pad_lit', pad_lit, 'run_lamp')], blast_door=[('door_mesh', door_mesh, 'coal_plate'), ('door_studs', door_studs, 'coal_plate')],
            lever_box=[('lever_arm', lever_arm, 'line_orange'), ('lever_red', lever_red, 'stop_lamp')], button_plate=[('button_a', button_a, 'coal_plate'), ('button_b', button_b, 'stop_lamp'), ('button_c', button_c, 'go_lamp'), ('button_d', button_d, 'run_lamp')], truss=[('truss_deck', truss_deck, 'coal_plate')], void_rocks=[('rock_slab', rock_slab, 'orange_tile')],
            fern_pot=[('fern', fern, 'fern_leaf'), ('fern_soil', fern_soil, 'void_rock')], water_box=[('water_run', water_run, 'vein_water')], light_ladder=[('ladder_rungs', ladder_rungs, 'run_lamp')])

# what this level puts on a gun. It has no guns and no shots of its own, so nothing here fires
ATTACH = dict(
    SquareBrake=dict(tag='Blast Door Brake', place='muzzle', size=3, does=dict(hurt=1.1, kick=.7, long=4.0), parts=[('box', square_brake, 'line_orange', 0.0), ('studs', brake_studs, 'coal_plate', 0.0), ('ring', brake_ring, 'coal_plate', 0.0)]),
    DoorSight=dict(tag='Door Sight', place='top', size=2, does=dict(sight=(0, 0, 1.90)), parts=[('door', door_sight, 'line_orange', 0.0), ('foot', sight_foot, 'coal_plate', 0.0), ('lamps', sight_lamps, 'run_lamp', 0.0)]),
    LadderLight=dict(tag='Line Light', place='side', size=2, does=dict(light=1), parts=[('case', side_ladder, 'coal_plate', 0.0), ('rungs', side_rungs, 'run_lamp', 0.0)]),
    PryBar=dict(tag='Crate Opener', place='under', size=2, does=dict(blade=85), parts=[('bar', pry_bar, 'line_orange', 0.0), ('clamps', bar_clamps, 'coal_plate', 0.0)]),
    CrateMag=dict(tag='The Product', place='magazine', size=3, does=dict(more=40), parts=[('crate', crate_mag, 'crate_slat', 0.0), ('iron', mag_iron, 'coal_plate', 0.0), ('paint', mag_paint, 'line_orange', 0.0)]),
    TinyCrate=dict(tag='This Side Up', place='charm', size=1, does={}, parts=[('crate', tiny_crate, 'crate_slat', 0.0), ('paint', tiny_paint, 'coal_plate', 0.0), ('rope', tiny_rope, 'press_steel', 0.0)]))
