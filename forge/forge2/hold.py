"""Hands on things that are not guns:  python -m forge2.hold <out folder> <props.py> [--only name[:hold] ...]

props.py has a `build()` that returns contract.Weapon(s) of kind 'prop', each with `holds` {name: contract.Hold}.
For each one this writes:
  <name>.md3 / <name>.png        the object itself (a stand-in is a cube model; a real model keeps its own file)
  <name>_<hold>.md3              that hand, closed on it, in the object's own space (cm, as every Forge 2 model)
  <name>.vrhold                  every hold, for VRealms: METRES, VRealms' hand frame, its joint turns (docs/HOLDS.md)
  <name>_check.png               the pictures to look at
  hands.png                      the cube hands' one texture

THE FINGER SOLVER IS hand.Hand.close, UNCHANGED IN WHAT IT DOES: a finger closes a step at a time and stops where its
cubes would enter the object's. What is new here is which fingers take part, where the hand sits, what counts as a good
hold, and three things a gun never needed:
  * a finger can stop BETWEEN two steps (the last step is cut into eighths), so a pad ends on the surface, not 3 mm off;
  * something thinner than a finger (a 3 mm wire, a key) is felt with every cube of the finger, not only its skin: a wire
    passes between skin cubes without ever being "inside" 3.5% of them;
  * a finger can start straighter than the open hand (fingers flat behind a book).
Weapon builds never come through this file.
"""
import argparse
import importlib.util
import math
import os
from dataclasses import dataclass, field

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

from . import contract, hand as handmod, make, mesh, view
from .contract import Grip, Hold, turn
from .grid import CELL
from .hand import FINGERS, PALM_SOFT, SOFT, STEPS, _axis_angle, _mat_quat, _unit

FOUR = ('index', 'middle', 'ring', 'pinky')
FINE = (0.5, 0.25, 0.125)           # the last step, cut smaller: 0.125 of a step is about 0.3 degrees at a knuckle
TOUCH = 0.2                         # cm: a finger this near the object is touching it
MIRROR = np.array([1.0, -1.0, 1.0])
# VRealms' grip socket (its vr_handpose_math.h HandFrameFromJoints, from UZDXREMA): the knuckles' middle plus the palm's
# width times this, along the hand, out of the BACK of the hand, and away from the thumb. Here: x along, y out of the palm,
# z toward the thumb, so the last two change sign.
SOCKET = np.array([-0.107, 0.455, -0.138])


class Shape:
    """What a hand closes on: a grid's cubes (all of them, one part, or all but one part), solid or not and how far off."""

    def __init__(self, grid, mirror=False, part=None, skip=None):
        self.g, self.m = grid, MIRROR if mirror else np.ones(3)
        self.mask = (grid.part > 0) if part is None else (grid.part == grid.names.index(part))
        if skip is not None:
            self.mask = self.mask & (grid.part != grid.names.index(skip))
        s = np.pad(self.mask, 1)
        inner = np.all([np.roll(s, d, a) for a in range(3) for d in (1, -1)], 0)
        i = np.argwhere((s & ~inner)[1:-1, 1:-1, 1:-1])
        self.cells = (i + grid.lo + 0.5) * CELL * self.m
        self.tree = cKDTree(self.cells) if len(i) else None
        used = np.argwhere(self.mask)
        self.lo, self.hi = ((used.min(0) + grid.lo) * CELL, (used.max(0) + 1 + grid.lo) * CELL) if len(used) else (np.zeros(3), np.zeros(3))

    def solid_at(self, pts):
        i = np.floor(np.asarray(pts) * self.m / CELL).astype(int) - self.g.lo
        ok = ((i >= 0) & (i < self.mask.shape)).all(-1)
        out = np.zeros(ok.shape, bool)
        j = i[ok]
        out[ok] = self.mask[j[:, 0], j[:, 1], j[:, 2]]
        return out

    def dist(self, pts):
        """How far each point is from the nearest cube, cm; 0 inside. Exact for cubes."""
        pts = np.atleast_2d(np.asarray(pts, float))
        if self.tree is None:
            return np.full(len(pts), 1e9)
        k = min(8, len(self.cells))
        j = self.tree.query(pts, k=k)[1].reshape(len(pts), k)
        d = np.linalg.norm(np.maximum(np.abs(pts[:, None] - self.cells[j]) - CELL / 2, 0), axis=2).min(1)
        return np.where(self.solid_at(pts), 0.0, d)

    def through(self, at, way):
        """How thick the object is along `way` through `at`, cm (0: `at` is not inside it)."""
        way, n = _unit(np.asarray(way, float)), 0
        for s in (1, -1):
            k = 0
            while k < 4000 and self.solid_at((np.asarray(at, float) + s * way * (k + 0.5) * CELL / 4)[None])[0]:
                k += 1
            n += k
        return n * CELL / 4


class With:
    """An object with another hand already on it: solid where either is, but touching and distance mean the object."""

    def __init__(self, shape, cloud):
        self.shape, self.cloud = shape, cloud

    def solid_at(self, pts):
        return self.shape.solid_at(pts) | self.cloud.solid_at(pts)

    def __getattr__(self, k):
        return getattr(self.shape, k)


class Cloud:
    """Loose cubes (another hand, this hand's other fingers): solid within three quarters of a cube of any of them."""

    def __init__(self, pts):
        self.tree = cKDTree(pts)

    def solid_at(self, pts):
        return self.tree.query(np.asarray(pts), distance_upper_bound=CELL * 0.75)[0] < CELL * 0.75


def both(*solids):
    return lambda p: np.any([s.solid_at(p) for s in solids], 0)


class HoldHand(handmod.Hand):
    """hand.Hand, with fingers that can stop between steps, start straighter than open, and feel thin things."""

    def __init__(self, path=handmod.SKELETON, open_frame=1, fist_frame=319):
        super().__init__(path, open_frame, fist_frame)
        self.turns = {k: _axis_angle(v[STEPS]) for k, v in self.step.items()}      # each joint's whole close: axis, degrees
        # A THIRD MOVE AT THE THUMB'S BASE, beside Hand's two (swung across the palm, opened away from it): it turns about
        # its own first bone. That is what brings its pad round to FACE a fingertip; without it this thumb can lay its pad
        # against the side of the index finger and nothing else. Used by the holds here only, as a third number.
        self.thumb_axis = _unit(self.joint[('thumb', 1)] - self.joint[('thumb', 0)])
        self.vol = {k: (np.argwhere(g.part > 0) + g.lo + 0.5) * CELL for k, g in self.grids.items()}
        q = handmod._Iqm(path)
        J = {n: i for i, (n, _, _) in enumerate(q.joints)}
        W = q.world(open_frame)
        k = handmod.LENGTH / np.linalg.norm(W[J['MIDDLE_F_UP_TOP_joint']][:3, 3] - W[J['Root_joint']][:3, 3])
        to = lambda n: (W[J[n]][:3, 3] - W[J['MIDDLE_F_BASE_joint']][:3, 3]) * k @ self.basis.T
        self.wrist, self.palm_joint = to('Root_joint'), to('HANDPALM_joint')
        kn = np.array([self.joint[(f, 0)] for f in FOUR])
        self.socket = kn.mean(0) + np.linalg.norm(kn[0] - kn[3]) * SOCKET          # VRealms' grip socket, in this hand's space
        body = self.vol[None]
        self.palm_vol = body[body[:, 0] > self.wrist[0] - 1.0]                     # the palm, without the forearm and cuff
        sk = self.all_skin[None]
        sk = sk[sk[:, 0] > self.wrist[0] + 1.0]
        self.palm_face = sk[sk[:, 1] > np.percentile(sk[:, 1], 70)]                # the skin of the palm's own face
        self.flat = {fn: self._flat(fn) for fn in FOUR}
        self._pad, self._pinch = {}, None
        # A bone's cubes without the round knuckle it shares with the bone before it. With the knuckle, a wire lying
        # against one bone is "touched" by the next bone before that bone has moved, and the finger never folds over it.
        self.bone = dict(self.vol)
        for fn, _ in FINGERS:
            for j in (1, 2):
                a = self.joint[(fn, j)]
                X = _unit((self.joint[(fn, j + 1)] if j < 2 else self.open[fn]) - a)
                self.bone[(fn, j)] = self.vol[(fn, j)][(self.vol[(fn, j)] - a) @ X > 0.1]

    def _turn(self, fn, j, s):
        v = s[j]
        if float(v).is_integer() and 0 <= v <= STEPS:
            T = self.step[(fn, j)][int(v)]
        else:
            ax, deg = self.turns[(fn, j)]
            T = turn(ax, deg * v / STEPS)
        if j == 0 and len(s) > 3:
            b = s[3]
            if not isinstance(b, tuple):
                return self.base[fn][b] @ T
            B = turn((0, 0, 1), b[1]) @ turn((1, 0, 0), -b[0])      # Hand's own two: swung across the palm, opened from it
            return (B @ turn(self.thumb_axis, b[2]) if len(b) > 2 and b[2] else B) @ T
        return T

    def chain(self, fn, s):
        """[(R, t)] of the finger's three bones, hand space."""
        out, Rp, tp = [], np.eye(3), np.zeros(3)
        for j in range(3):
            T, o = self._turn(fn, j, s), self.joint[(fn, j)]
            tp = Rp @ (o - T @ o) + tp
            Rp = Rp @ T
            out.append((Rp, tp))
        return out

    def _flat(self, fn):
        """The steps (below 0) that lay a finger out straight along the hand."""
        s = [0.0, 0.0, 0.0]
        for j in range(3):
            a = self.joint[(fn, j)]
            b = self.joint[(fn, j + 1)] if j < 2 else self.open[fn]
            best = (9, 0)
            for v in np.arange(-14, 2.01, 0.25):
                s[j] = v
                R, _ = self.chain(fn, s)[j]
                best = min(best, (abs((R @ (b - a))[1]), v))
            s[j] = best[1]
        return tuple(s)

    def pad_of(self, fn, s, seat=None):
        """The finger's pad and the way it faces: the side of its last bone that its own last joint closes toward. (For
        the four fingers that is out of the palm, as Hand.pad; for the thumb it is across the palm, which is where a
        thumb's pad is.)"""
        R, t = self.chain(fn, s)[2]
        j, tip = self.joint[(fn, 2)], self.open[fn]
        n = _unit(np.cross(self.turns[(fn, 2)][0], _unit(tip - j)))
        mid = j + (tip - j) * 0.55
        reach = max(((self.all_skin[(fn, 2)] - mid) @ n).max() * 0.9, 0.3)
        p, n = R @ (mid + n * reach) + t, R @ n
        return (p, n) if seat is None else (seat[0] @ p + seat[1], seat[0] @ n)

    def tip_of(self, fn, s, tip=1.0, seat=None):
        """A point further out on the pad, and the way it faces: `tip` 0 is pad_of, 1 is half way round to the fingertip.
        A thumb meets a fingertip with its own tip, not with the middle of its pad."""
        R, t = self.chain(fn, s)[2]
        j, e = self.joint[(fn, 2)], self.open[fn]
        X = _unit(e - j)
        m = _unit(_unit(np.cross(self.turns[(fn, 2)][0], X)) * (1 - 0.5 * tip) + X * 0.5 * tip)
        mid = j + (e - j) * (0.55 + 0.3 * tip)
        reach = max(((self.all_skin[(fn, 2)] - mid) @ m).max() * 0.95, 0.2)
        p, m = R @ (mid + m * reach) + t, R @ m
        return (p, m) if seat is None else (seat[0] @ p + seat[1], seat[0] @ m)

    def pad_skin(self, fn, s, seat):
        """The skin of the finger's pad, in the object's space: the palm side of its last bone, from a third of the way
        along it to the tip and round the tip."""
        if fn not in self._pad:
            j, e = self.joint[(fn, 2)], self.open[fn]
            X = _unit(e - j)
            n = _unit(np.cross(self.turns[(fn, 2)][0], X))
            p = self.all_skin[(fn, 2)]
            self._pad[fn] = p[((p - j) @ X > 0.33 * np.linalg.norm(e - j)) & ((p - j) @ n > 0.1)]
        R, t = self.chain(fn, s)[2]
        return (self._pad[fn] @ R.T + t) @ seat[0].T + seat[1]

    def at(self, closed, seat, pts, keys=None):
        """{segment: its points in the object's space}. A finger left out of `closed` is open."""
        P = self.place(dict({f: (0, 0, 0) for f, _ in FINGERS}, **closed))
        return {k: (pts[k] @ P[k][0].T + P[k][1]) @ seat[0].T + seat[1] for k in (keys or P)}

    def shut(self, fn, solid, seat, base=None, start=(0, 0, 0), pts=None, soft=None):
        """Hand.close, with a start, a choice of points, a choice of how many may sink, and a last step cut fine.
        Returns (steps, segments that touched); (steps, None) when it starts inside."""
        R0, t0 = seat
        pts = self.skin if pts is None else pts
        more = () if base is None else (base,)

        def sunk(s):
            bad = []
            for j, (R, t) in enumerate(self.chain(fn, tuple(s) + more)):
                p = pts[(fn, j)]
                n = int(solid((p @ R.T + t) @ R0.T + t0).sum())
                if n > (max(2, SOFT * len(p)) if soft is None else soft):
                    bad.append(j)
            return bad

        at, hit = list(start[:3]), set()
        if sunk(at):
            return tuple(at) + more, None
        for d in (1,) + FINE:
            stop = [a + d > STEPS for a in at]
            while not all(stop):
                nxt = [a if s else a + d for a, s in zip(at, stop)]
                bad = sunk(nxt)
                if bad:
                    hit.update(bad)
                    stop = [True] * 3 if max(bad) == 2 else [j <= max(bad) or s for j, s in enumerate(stop)]
                    continue
                at = nxt
                if d < 1:
                    break
                stop = [a + d > STEPS for a in at]
        return tuple(at) + more, hit


def frame(F, N):
    """Where the hand's own axes point in the object's space: columns F (along the hand), N (out of the palm), K (thumb)."""
    F = _unit(np.asarray(F, float))
    N = np.asarray(N, float)
    N = _unit(N - F * (N @ F))
    return np.array([F, N, np.cross(F, N)]).T


@dataclass
class Held:
    hold: Hold
    seat: tuple = None
    closed: dict = None
    score: float = 0.0
    report: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    extra: dict = field(default_factory=dict)


LAID = (-30, -25, 0)                # a thumb laid back out of the way: swung out and down, which flattens its ball


def come_in(hand, solid, R, point, at, way, pose=None, far=6.0, step=CELL / 2, give=0.0, thumb=None):
    """Bring the hand in along `way` (object space) until the palm, and the fingers as `pose` has them, would touch.
    `point` (hand space) ends on the line through `at`. `give`: the share of those cubes that may sink (flesh gives, as
    PALM_SOFT in Hand.seat_on). Returns t, or None if it is never clear."""
    pts = [hand.palm_vol]
    Rb, tb = hand.chain('thumb', (0, 0, 0) + ((thumb,) if thumb else ()))[0]
    ball = (hand.all_skin[('thumb', 0)] @ Rb.T + tb) @ R.T      # the ball of the thumb is part of the palm, and gives a little too
    if pose:
        P = hand.place(dict({f: (0, 0, 0) for f, _ in FINGERS}, **pose))
        pts += [hand.vol[k] @ P[k][0].T + P[k][1] for k in P if k and k[0] in pose]
    pts = np.concatenate(pts)[::2] @ R.T
    way = _unit(np.asarray(way, float))
    t0 = np.asarray(at, float) - R @ np.asarray(point, float)
    last = None
    for off in np.arange(far, -far, -step):
        if solid(pts + t0 - way * off).sum() > give * len(pts) or solid(ball + t0 - way * off).sum() > 3 * give * len(ball):
            return last
        last = t0 - way * off
    return last


def palm_lies(hand, shape, seat):
    """How the palm lies on something: the nearest the skin of its own face comes (the ball of the thumb does not count: a
    thing can sit on that with the palm a centimetre below it), and how far off the middle of its face is, cm. A palm is
    hollow and things are round, so the middle always stands off a little; it is told, not judged."""
    R, t = seat
    face = shape.dist(hand.palm_face @ R.T + t)
    return float(face.min()), float(np.median(face))


def fingers_shut(hand, solid, seat, which, start=None, pts=None, soft=None):
    got, hits = {}, {}
    for fn in which:
        s, hit = hand.shut(fn, solid, seat, start=(start or {}).get(fn, (0, 0, 0)), pts=pts, soft=soft)
        if hit is None:
            return None, None
        got[fn], hits[fn] = s, hit
    return got, hits


def cloud_of(hand, closed, seat, fingers):
    P = hand.at(dict({f: (0, 0, 0) for f, _ in FINGERS}, **closed), seat, hand.vol,
                [(f, j) for f in fingers for j in range(3)])
    return Cloud(np.concatenate(list(P.values())))


def thumb_press(hand, solid, others, seat, swing, flex=(4, 4, 4), high=75.0, low=-10.0, soft=0, roll=0.0, rise=False):
    """A thumb's way onto something is not its fist: it swings across the palm, stands open, and comes DOWN toward the
    fingers until it touches. `swing` and `flex` are held; the opening is what closes. `rise`: it starts low, beside the
    palm, and comes UP instead (onto something that lies on the palm and is too big to reach over). `others`: the fingers
    it may not pass through (felt with its last two bones only; its first lies in the palm beside them). Returns
    (steps, touched), or (None, False) when it is never clear."""
    R0, t0 = seat
    a, b, sign = (low, high, 1.0) if rise else (high, low, -1.0)

    def sunk(o):
        for j, (R, t) in enumerate(hand.chain('thumb', tuple(flex) + ((swing, o, roll),))):
            p = (hand.vol[('thumb', j)] @ R.T + t) @ R0.T + t0
            if soft and j == 0:                                 # where the palm is let give, the ball of the thumb gives with it
                sk = hand.all_skin[('thumb', 0)]
                if solid((sk @ R.T + t) @ R0.T + t0).sum() > 0.09 * len(sk):
                    return True
            elif solid(p).sum() > soft:
                return True
            if others is not None and j and others.solid_at(p[::2]).any():
                return True
        return False

    o = a
    while sunk(o):
        o += 5 * sign
        if (o - b) * sign > -40:
            return None, False
    for d in (5.0, 1.25, 0.3125):
        while (b - (o + d * sign)) * sign >= 0 and not sunk(o + d * sign):
            o += d * sign
    return tuple(flex) + ((swing, round(o, 4), roll),), (b - (o + 0.3125 * sign)) * sign >= 0 and sunk(o + 0.3125 * sign)


# ---------------------------------------------------------------------------------------------------------------- wrap
def solve_wrap(hand, shape, h, say):
    """Today's handle grip without a trigger: Hand.seat_on itself. Hand.seat_on can back the palm off 5 cm from the middle
    of what it holds and no more, so something wider than that is spanned instead (below)."""
    K = _unit(np.asarray(h.axis, float))
    if shape.through(h.at, np.cross(K, frame(h.out, np.cross(K, h.out))[:, 0])) > 9.0:
        return solve_span(hand, shape, h, say)
    grip = Grip(at=h.at, up=h.axis, ahead=h.out, slip=h.slip)
    try:
        seat, closed = hand.seat_on(shape, grip, say)
    except ValueError as e:
        return None, str(e)
    return Held(h, seat, closed), None


def solve_span(hand, shape, h, say):
    """Something too wide to get round: the palm lies on its side, the fingers go as far round as they reach and the thumb
    comes down on it. One hand like this holds nothing by itself; two of them, on opposite sides, do."""
    solid, K, best = shape.solid_at, _unit(np.asarray(h.axis, float)), None
    c = hand.palm_face
    for lean in (0, -20, 20):                                   # the hand turned in its own palm, across the object
        for yaw in (-30, 0, 30):                                # and carried round the object
            R = turn(K, yaw) @ frame(h.out, np.cross(K, h.out)) @ turn((0, 1, 0), lean)
            for back in (-5.5, -4.0, -2.5):
                for up in np.arange(h.slip[0], h.slip[1] + 0.01, 1.0):
                    t = come_in(hand, solid, R, (back, c[:, 1].max(), 0.0), np.asarray(h.at, float) + K * up, R[:, 1],
                                far=max(shape.hi - shape.lo) / 2 + 3, give=PALM_SOFT, thumb=LAID)
                    if t is None:
                        continue
                    seat = (R, t)
                    got, hits = fingers_shut(hand, solid, seat, FOUR, pts=hand.some_skin)
                    if got is None:
                        continue
                    rest = (shape.dist((c @ R.T + t)[::4]) < TOUCH).mean()
                    score = sum({0: -4}.get(len(v), 1.0 + 1.5 * (2 in v) + 0.8 * (1 in v) + 0.5 * (0 in v)) for v in hits.values())
                    score += 8 * min(rest, 0.25) - 0.01 * abs(yaw) - 0.02 * abs(lean) - 0.1 * abs(up)
                    if best is None or score > best[0]:
                        best = (score, seat, yaw, lean)
    if best is None:
        return None, 'nowhere to lay the palm on it'
    score, seat, yaw, lean = best
    got, hits = fingers_shut(hand, solid, seat, FOUR)
    if got is None:
        got, hits = fingers_shut(hand, solid, seat, FOUR, pts=hand.some_skin)
    others, pick = cloud_of(hand, got, seat, FOUR), None
    for swing in (-60, -45, -30, -15, 0):
        th, on = thumb_press(hand, solid, others, seat, swing, (2, 2, 2), high=60.0, low=-40.0, rise=True,
                             soft=max(2, SOFT * len(hand.vol[('thumb', 2)])))
        if th is None:
            continue
        p, n = hand.pad_of('thumb', th, seat)
        v = (2.0 if on else 0.0) - 2 * float(shape.dist(p)[0]) - 0.01 * abs(swing + 30)
        if pick is None or v > pick[0]:
            pick = (v, th)
    if pick is None:
        return None, 'the thumb has nowhere to go'
    got['thumb'] = pick[1]
    say('spanned, not wrapped: score %.1f, carried %d degrees round, leaning %d' % (score, yaw, lean))
    r = Held(h, seat, got, score)
    r.extra['span'] = True
    return r, None


def check_wrap(hand, shape, r):
    h, out = r.hold, []
    K = _unit(np.asarray(h.axis, float))
    tp, _ = hand.pad_of('thumb', r.closed['thumb'], r.seat)
    fp = np.mean([hand.pad_of(f, r.closed[f], r.seat)[0] for f in FOUR], 0)
    a, b = (tp - h.at) - K * ((tp - h.at) @ K), (fp - h.at) - K * ((fp - h.at) @ K)
    apart = math.degrees(math.acos(np.clip(_unit(a) @ _unit(b), -1, 1)))
    r.extra['apart'] = apart
    if r.extra.get('span'):
        wide = shape.through(h.at, r.seat[0][:, 1])
        near, mid = palm_lies(hand, shape, r.seat)
        out.append((near < 0.3, 'the palm lies on it: the nearest of its face is %.1f mm off (under 3); its middle stands %.0f mm off' % (near * 10, mid * 10)))
        if h.other:
            out.append((True, '%.0f cm across, too wide for one hand: this is one of two hands (the pair is checked below)' % wide))
        else:
            out.append((apart >= 120, 'too wide to get a thumb round (%.0f cm across): thumb and fingers are %.0f degrees apart round it, '
                        'and one hand holds nothing under 120. Not a hold' % (wide, apart)))
        return out
    over = hand.thumb_across(r.closed['thumb'], r.seat, h.at)
    r.extra['thumb_over'] = over
    return [(over > 0, 'thumb %s' % ('round the far side (%.0f mm past the middle)' % (over * 10) if over > 0 else
                                     'on the near side, %.0f mm short' % (-over * 10)))]


# ---------------------------------------------------------------------------------------------------------------- palm
def solve_palm(hand, shape, h, say):
    """The object lies in the palm and the fingers come round it."""
    solid = shape.solid_at
    N, best = _unit(np.asarray(h.axis, float)), None
    c = hand.palm_face
    for yaw in (-30, -15, 0, 15, 30):
        R = frame(h.out, N) @ turn((0, 1, 0), yaw)
        for back in np.arange(-6.0, -1.4, 0.75):
            for side in (-1.5, -0.5, 0.5):
                t = come_in(hand, solid, R, (back, c[:, 1].max(), side), h.at, N, far=max(shape.hi - shape.lo) / 2 + 2, give=PALM_SOFT, thumb=LAID)
                if t is None:
                    continue
                seat = (R, t)
                got, hits = fingers_shut(hand, solid, seat, FOUR, pts=hand.some_skin)
                if got is None:
                    continue
                rest = (shape.dist((c @ R.T + t)[::4]) < TOUCH).mean()
                score = sum({0: -4}.get(len(v), 1.0 + 1.5 * (2 in v) + 0.8 * (1 in v) + 0.5 * (0 in v)) for v in hits.values())
                score += 8 * min(rest, 0.25) - 0.01 * abs(yaw)
                if best is None or score > best[0]:
                    best = (score, seat, yaw, back, side)
    if best is None:
        return None, 'nowhere for it to lie in the palm'
    score, seat, yaw, back, side = best
    got, hits = fingers_shut(hand, solid, seat, FOUR)
    if got is None:
        got, hits = fingers_shut(hand, solid, seat, FOUR, pts=hand.some_skin)
    others, pick = cloud_of(hand, got, seat, FOUR), None
    give = max(2, SOFT * len(hand.vol[('thumb', 2)]))
    for swing, rise in [(c, False) for c in (0, 15, 30, 45, 60)] + [(c, True) for c in (-60, -45, -30, -15, 0)]:
        for flex in ((2, 2, 2), (10, 10, 10)):                  # over the top of it and down, or from beside the palm and up
            th, on = thumb_press(hand, solid, others, seat, swing, flex, soft=give, rise=rise, **(dict(high=60.0, low=-40.0) if rise else {}))
            if th is None:
                continue
            p, _ = hand.pad_of('thumb', th, seat)
            v = (2.0 if on else 0.0) - 2 * float(shape.dist(p)[0]) - 0.01 * abs(swing - 30) - (0.5 if rise else 0)
            if pick is None or v > pick[0]:
                pick = (v, th)
    if pick is None:
        return None, 'the thumb has nowhere to go'
    got['thumb'] = pick[1]
    say('score %.1f, turned %d degrees, %.1f cm back from the knuckles' % (score, yaw, -back))
    return Held(h, seat, got, score), None


def check_palm(hand, shape, r):
    R, t = r.seat
    N = _unit(np.asarray(r.hold.axis, float))
    near, off = palm_lies(hand, shape, r.seat)
    mid = (shape.lo + shape.hi) / 2 * shape.m
    m, f = (mid - t) @ R, hand.palm_face
    over = bool(f[:, 0].min() < m[0] < f[:, 0].max() + 3 and f[:, 2].min() < m[2] < f[:, 2].max())
    P = hand.at(r.closed, r.seat, hand.all_skin)
    round_ = 0
    for fn in FOUR:
        p = np.concatenate([P[(fn, j)] for j in range(3)])
        on = p[shape.dist(p) < TOUCH]
        round_ += bool(len(on) and ((on - mid) @ N).max() > -0.1 * (shape.hi - shape.lo).min())
    r.extra.update(palm_mm=near * 10, round=round_)
    return [(near < 0.3 and over, 'rests in the palm: the nearest of the palm\'s face is %.1f mm off (under 3), its middle stands %.0f mm off, '
             'and the thing\'s middle is %s the palm' % (near * 10, off * 10, 'over' if over else 'NOT over')),
            (round_ >= 3, 'fingers round it: %d of 4 touch it at or past its middle' % round_)]


# ---------------------------------------------------------------------------------------------------------------- edge
def solve_edge(hand, shape, h, say):
    """A slab held by its edge: fingers laid flat on the far face, thumb on the near one, the edge in the web between."""
    solid = shape.solid_at
    n = _unit(np.asarray(h.axis, float))
    thick = shape.through(np.asarray(h.at, float) + _unit(np.asarray(h.out, float)) * 0.6, n)
    best = None
    for slip in sorted(np.arange(h.slip[0], h.slip[1] + 0.01, 1.0), key=abs):      # the hand moved along the edge: nearest first
        if best is not None and abs(slip) > abs(best[6]):
            break                                               # it holds nearer the place asked for: look no further off
        for yaw in (-15, 0, 15):
            R = frame(h.out, n) @ turn((0, 1, 0), yaw)
            for deep in np.arange(-3.5, 0.6, 0.5):              # where the edge lies along the hand: 0 is the knuckles
                t = come_in(hand, solid, R, (deep, 0.0, 0.5), np.asarray(h.at, float) + R[:, 2] * slip, n, pose=hand.flat, far=thick + 6)
                if t is None:
                    continue
                seat = (R, t)
                got, hits = fingers_shut(hand, solid, seat, FOUR, start=hand.flat, pts=hand.vol, soft=0)
                if got is None:
                    continue
                pads = [hand.pad_of(f, got[f], seat)[0] for f in FOUR]
                on = sum(d < 0.3 for d in shape.dist(pads))
                if on < 3:
                    continue
                others = cloud_of(hand, got, seat, FOUR)
                for swing in (45, 60, 75, 90):
                    s, touched = thumb_press(hand, solid, others, seat, swing, high=85.0)
                    if s is None:
                        continue
                    b = s[3]
                    p, pn = hand.pad_of('thumb', s, seat)
                    d = float(shape.dist(p)[0])
                    if (p - np.asarray(h.at, float)) @ n <= 0 or d > TOUCH:
                        continue
                    score = on - 4 * max(0, d - 0.1) + 1.5 * max(0, -(pn @ n)) - 0.25 * deep - 0.01 * abs(yaw) - 0.01 * b[1]
                    if best is None or score > best[0]:
                        best = (score, seat, dict(got, thumb=s), yaw, deep, b, slip)
    if best is None:
        return None, 'no way to get the thumb on one face and the fingers flat on the other (it is %.1f cm thick here)' % thick
    score, seat, got, yaw, deep, b, slip = best
    say('score %.1f, %.1f cm thick, edge %.1f cm behind the knuckles, %.0f cm along the edge, thumb swung %d and opened %d degrees' % (score, thick, -deep, slip, b[0], b[1]))
    return Held(h, seat, got, score), None


def bend(hand, fn, s):
    """How far a finger's last bone has turned from its first, degrees: 0 is a finger laid out straight."""
    C = hand.chain(fn, s)
    a = C[0][0] @ _unit(hand.joint[(fn, 1)] - hand.joint[(fn, 0)])
    b = C[2][0] @ _unit(hand.open[fn] - hand.joint[(fn, 2)])
    return math.degrees(math.acos(np.clip(a @ b, -1, 1)))


def check_edge(hand, shape, r):
    n, at = _unit(np.asarray(r.hold.axis, float)), np.asarray(r.hold.at, float)
    tp, _ = hand.pad_of('thumb', r.closed['thumb'], r.seat)
    td = float(shape.dist(tp)[0])
    pads = np.array([hand.pad_of(f, r.closed[f], r.seat)[0] for f in FOUR])
    fd = shape.dist(pads)
    behind = int(sum(d < 0.3 and (p - at) @ n < 0 for d, p in zip(fd, pads)))
    worst = max(bend(hand, f, r.closed[f]) for f in FOUR)
    r.extra.update(thumb_mm=td * 10, behind=behind, bend=worst)
    return [(td < TOUCH and (tp - at) @ n > 0, 'thumb on the near face: its pad %.1f mm from it (under 2)' % (td * 10)),
            (behind >= 3, 'fingers behind: %d of 4 pads on the far face (%s mm)' % (behind, ' '.join('%.1f' % (d * 10) for d in fd))),
            (worst < 35, 'fingers flat: the most bent is %.0f degrees from straight (under 35)' % worst)]


# --------------------------------------------------------------------------------------------------------------- pinch
def pinch_poses(hand):
    """Every way this hand can bring its thumb's tip to its index finger's pad: (index steps, thumb steps, the two points
    and the ways they face). Worked out once from the skeleton alone."""
    if hand._pinch is None:
        ix = [(a, b, round(b * k, 2)) for a in range(0, 37, 3) for b in range(0, 33, 4) for k in (0.3, 0.7)]
        th = [(s, s, s, (c, o, r)) for c in (15, 30, 45, 60) for o in (10, 20, 30, 40, 50) for r in (-50, -25, 0) for s in (0, 8, 16, 24)]
        I = [hand.tip_of('index', s, 0.5) for s in ix]
        T = [hand.tip_of('thumb', s, 1.0) for s in th]
        hand._pinch = (ix, th, np.array([p for p, _ in I]), np.array([n for _, n in I]), np.array([p for p, _ in T]), np.array([n for _, n in T]))
    return hand._pinch


def pinch_measure(hand, shape, closed, seat, at, axis):
    """Each pad's nearest point to the object and how far off it is, and how far apart the two are sideways."""
    out = []
    for fn in ('thumb', 'index'):
        p = hand.pad_skin(fn, closed[fn], seat)
        d = shape.dist(p)
        out += [p[d.argmin()], float(d.min())]
    side = (out[2] - out[0]) - axis * ((out[2] - out[0]) @ axis)
    return out[0], out[1], out[2], out[3], float(np.linalg.norm(side))


def solve_pinch(hand, shape, h, say):
    """The thumb's tip and the index finger's pad meet the object from opposite sides; the other three curl out of its way."""
    ix, th, Ip, In, Tp, Tn = pinch_poses(hand)
    at, axis = np.asarray(h.at, float), _unit(np.asarray(h.axis, float))
    thick = shape.through(at, axis)
    if thick <= 0:
        return None, 'the pinch point is not inside the object'
    gap = Ip[:, None] - Tp[None]                                # thumb to index, every pair
    d = np.linalg.norm(gap, axis=2)
    u = gap / np.maximum(d[..., None], 1e-9)
    face = (u * Tn[None]).sum(2) - (u * In[:, None]).sum(2)     # 2 when the two face each other squarely
    cost = (np.abs(d - thick - 0.1) + 3 * (2 - face) + 0.006 * np.array([a + b for a, b, _ in ix])[:, None]
            + 0.004 * np.array([abs(t[3][2]) + t[0] for t in th])[None])
    cost[d > thick + 0.8] = 99
    tuck = {f: (36, 36, 30) for f in ('middle', 'ring', 'pinky')}
    order = np.dstack(np.unravel_index(np.argsort(cost, None)[:4000], cost.shape))[0]
    best, seen = None, set()
    o = np.asarray(h.out, float)
    o = _unit(o - axis * (o @ axis))
    Fo = np.array([axis, o, np.cross(axis, o)]).T
    back = lambda s, n: tuple(max(v - n, min(v, 0)) for v in s[:3]) + tuple(s[3:])
    for i, k in order:
        if (i, th[k][3]) in seen or len(seen) >= 30:            # one try for each pair of finger shape and thumb stance
            continue
        seen.add((i, th[k][3]))
        m, a = (Ip[i] + Tp[k]) / 2, u[i, k]
        w = hand.wrist - m
        w = _unit(w - a * (w @ a))
        Fh = np.array([a, w, np.cross(a, w)]).T
        for roll in (0, -25, 25):
            R = turn(axis, roll) @ Fo @ Fh.T
            seat = (R, at - R @ m)
            got = dict(tuck)
            P = hand.at(dict({f: (0, 0, 0) for f, _ in FINGERS}, **tuck), seat, hand.vol, [(f, j) for f in tuck for j in range(3)])
            rest = np.concatenate(list(P.values()) + [hand.palm_vol @ R.T + seat[1]])
            if shape.dist(rest[::3]).min() < 0.25:              # the curled fingers and the palm keep clear of it
                continue
            s, hit = hand.shut('index', shape.solid_at, seat, start=back(ix[i], 5), pts=hand.vol, soft=0)
            if hit is None:
                continue
            got['index'] = s
            c_, o_, r_ = th[k][3]
            s, on = thumb_press(hand, shape.solid_at, cloud_of(hand, got, seat, ['index', 'middle']), seat, c_, th[k][:3], high=min(85.0, o_ + 20), roll=r_)
            if s is None:
                continue
            got['thumb'] = s
            ct, dt, ci, di, side = pinch_measure(hand, shape, got, seat, at, axis)
            sides = (ci - at) @ axis > 0 > (ct - at) @ axis
            c = cost[i, k] + 10 * max(0, di - 0.05) + 10 * max(0, dt - 0.05) + 3 * max(0, side - 0.3) + (0 if sides else 9) + 0.004 * abs(roll)
            if best is None or c < best[0]:
                best = (c, seat, got, roll, di, dt)
    if best is None:
        return None, 'no way to bring the two pads onto it with the rest of the hand clear'
    c, seat, got, roll, di, dt = best
    say('%.1f mm thick, rolled %d degrees, pads %.1f and %.1f mm off' % (thick * 10, roll, dt * 10, di * 10))
    return Held(h, seat, got, -c), None


def check_pinch(hand, shape, r):
    at, axis = np.asarray(r.hold.at, float), _unit(np.asarray(r.hold.axis, float))
    ct, dt, ci, di, side = pinch_measure(hand, shape, r.closed, r.seat, at, axis)
    P = hand.at(r.closed, r.seat, hand.vol)
    clear = min(float(shape.dist(np.concatenate([P[(f, j)] for j in range(3)])).min()) for f in ('middle', 'ring', 'pinky'))
    r.extra.update(index_mm=di * 10, thumb_mm=dt * 10, clear_mm=clear * 10, side_mm=side * 10)
    return [(di <= 0.2 and dt <= 0.2, 'both pads within 2 mm of the surface: thumb %.1f mm, index %.1f mm' % (dt * 10, di * 10)),
            ((ci - at) @ axis > 0 > (ct - at) @ axis and side < 0.6,
             'the pads meet it from opposite sides: where they touch is %.1f mm apart sideways (under 6)' % (side * 10)),
            (clear > 0.2, 'the other three fingers curl clear of it: nearest %.1f mm' % (clear * 10))]


# ---------------------------------------------------------------------------------------------------------------- bail
def winding(hand, fn, s, bar):
    """How far round the bar a finger goes, degrees, seen along the bar: knuckle, two joints and tip, in hand space.
    A straight finger lying across a bar goes up to 180 round it; a hook goes further. `bar`: the bar's cubes, hand space."""
    C = hand.chain(fn, s)
    pts = [hand.joint[(fn, 0)], C[0][0] @ hand.joint[(fn, 1)] + C[0][1], C[1][0] @ hand.joint[(fn, 2)] + C[1][1], C[2][0] @ hand.open[fn] + C[2][1]]
    near = bar[np.abs(bar[:, 2] - np.mean([p[2] for p in pts])) < 0.5]      # the bar where it passes this finger
    if not len(near):
        return 0.0
    b = near.mean(0)
    a = [math.atan2(p[1] - b[1], p[0] - b[0]) for p in pts]
    return abs(sum(math.degrees((y - x + math.pi) % (2 * math.pi) - math.pi) for x, y in zip(a, a[1:])))


def solve_bail(hand, shape, h, say):
    """Four fingers hooked under a thin bar, the thumb closed over them, and the rest of the object clear of the hand."""
    bar = Shape(shape.g, shape.m[1] < 0, part=h.part) if h.part else shape
    rest = Shape(shape.g, shape.m[1] < 0, skip=h.part) if h.part else None
    solid = shape.solid_at
    along, down = _unit(np.asarray(h.axis, float)), np.asarray(h.out, float)
    down = _unit(down - along * (down @ along))
    at, best = np.asarray(h.at, float), None
    for sk in (1, -1):
        K = along * sk
        for tilt in (0, -20, 20, -40, 40):                      # palm down on the bar, then leaning either way
            N = turn(K, tilt) @ down
            for xb, skew in [(x, k) for x in (1.0, 1.6, 2.2, 2.8) for k in (0, 12, 24)]:
                # xb: how far past the knuckles the bar lies. skew: the hand turned in its own palm, so the bar runs along
                # the knuckles as they really lie (the little finger's is further back, and the finger shorter)
                R = np.array([np.cross(N, K), N, K]).T @ turn((0, 1, 0), skew)
                for slip in np.arange(h.slip[0], h.slip[1] + 0.01, 1.0):
                    t = come_in(hand, solid, R, (xb, 0.0, -0.9), at + along * slip, N, pose={f: (0, 0, 0) for f in FOUR})
                    if t is None:
                        continue
                    seat = (R, t)
                    got, hits = fingers_shut(hand, solid, seat, FOUR, pts=hand.bone, soft=0)
                    if got is None:
                        continue
                    b = (bar.cells - t) @ R
                    P = hand.at(got, seat, hand.vol, [(f, j) for f in FOUR for j in range(3)])
                    on = sum(min(bar.dist(P[(f, j)][::2]).min() for j in range(3)) < TOUCH for f in FOUR)
                    hook = [winding(hand, f, got[f], b) for f in FOUR]
                    free = 9.0 if rest is None or rest.tree is None else float(rest.dist(np.concatenate([hand.palm_vol @ R.T + t] + list(P.values()))[::5]).min())
                    score = 2 * on + 3 * sum(w >= 225 for w in hook) + sum(min(w, 300) for w in hook) / 100 + min(free, 2.0) - 0.02 * abs(tilt) - 0.2 * abs(slip) - 0.01 * skew
                    if best is None or score > best[0]:
                        best = (score, seat, got, tilt, xb, slip, b, skew)
    if best is None:
        return None, 'no way to get four fingers under the bar'
    score, seat, got, tilt, xb, slip, b, skew = best
    others, pick = cloud_of(hand, got, seat, FOUR), None
    for swing in (30, 45, 60, 75):
        for flex in ((4, 4, 4), (14, 14, 14), (24, 24, 24)):
            th, on = thumb_press(hand, solid, others, seat, swing, flex, high=60.0)
            if th is None:
                continue
            v = (2.0 if on else 0.0) + flex[0] / 30 - 0.01 * abs(swing - 45) - 0.01 * th[3][1]
            if pick is None or v > pick[0]:
                pick = (v, th)
    if pick is None:
        return None, 'the thumb has nowhere to go'
    got['thumb'] = pick[1]
    say('score %.1f, leaning %d degrees, bar %.1f cm past the knuckles, hand turned %d degrees to lie along it' % (score, tilt, xb, skew))
    r = Held(h, seat, got, score)
    r.extra['bar'] = b
    return r, None


def check_bail(hand, shape, r):
    h, mir = r.hold, shape.m[1] < 0
    bar = Shape(shape.g, mir, part=h.part) if h.part else shape
    rest = Shape(shape.g, mir, skip=h.part) if h.part else None
    P = hand.at(r.closed, r.seat, hand.vol)
    b = r.extra['bar']
    under = [f for f in FOUR if min(bar.dist(P[(f, j)]).min() for j in range(3)) < TOUCH and winding(hand, f, r.closed[f], b) >= 225]
    wind = [winding(hand, f, r.closed[f], b) for f in FOUR]
    four = Cloud(np.concatenate([P[(f, j)] for f in FOUR for j in range(3)]))
    th = np.concatenate([P[('thumb', j)] for j in (1, 2)])
    near = float(min(four.tree.query(th)[0].min(), bar.dist(th).min()))
    out = [(len(under) == 4, 'four fingers hooked under the bar: %d are (round it by %s degrees; a straight finger lying across it makes 180, 225 needed)' % (len(under), ' '.join('%.0f' % w for w in wind))),
           (near < 0.35, 'thumb closed over: %.1f mm from the fingers or the bar' % (near * 10))]
    if rest is not None and rest.tree is not None:
        kn = np.concatenate([hand.palm_vol @ r.seat[0].T + r.seat[1]] + [P[(f, 0)] for f in FOUR])
        free = float(rest.dist(kn[::2]).min())
        r.extra['free_cm'] = free
        out.append((free >= 1.0, 'the object hangs free of the knuckles: nearest %.1f cm' % free))
    return out


SOLVE = dict(wrap=(solve_wrap, check_wrap), palm=(solve_palm, check_palm), edge=(solve_edge, check_edge),
             pinch=(solve_pinch, check_pinch), bail=(solve_bail, check_bail))


def mirrored(h):
    f = lambda v: (v[0], -v[1], v[2])
    return Hold(h.type, f(h.at), f(h.axis), f(h.out), 'R', h.part, h.slip, h.other)


def solve(hand, grid, name, h, say=print, there=None):
    """One hold. A left hand is the right hand on the object in a mirror, as everywhere in Forge 2.
    `there`: the cubes of a hand that is on the object already (in the object's space); this one keeps out of it."""
    left = h.hand == 'L'
    shape, hh = Shape(grid, left), mirrored(h) if left else h
    lines = []
    r, why = SOLVE[h.type][0](hand, shape if there is None else With(shape, Cloud(there * MIRROR if left else there)), hh, lines.append)
    if r is None:
        return Held(h, report=[(False, '%s (%s): %s' % (name, h.type, why))])
    hand.skin = hand.all_skin
    deep = hand.deepest(shape.solid_at, r.seat, r.closed)
    worst = max(deep, key=deep.get)
    sunk = int(sum(shape.solid_at(p).sum() for p in hand.at(r.closed, r.seat, hand.all_skin).values()))
    P = hand.at(r.closed, r.seat, hand.all_skin)
    r.extra['touch'] = {f: bool(min(shape.dist(P[(f, j)]).min() for j in range(3)) < TOUCH) for f, _ in FINGERS}
    rep = [(deep[worst] < 0.12, 'deepest %.0f%% of %s inside (%d skin cubes in all)' % (
        100 * deep[worst], 'the palm' if worst is None else '%s joint %d' % (worst[0], worst[1] + 1), sunk))]
    rep += SOLVE[h.type][1](hand, shape, r)
    if h.type in ('wrap', 'palm'):
        n = sum(r.extra['touch'].values())
        rep.append((n >= 4, '%d of 5 fingers touch' % n))
    r.report = [(bool(ok), '%s (%s): %s' % (name, h.type, what)) for ok, what in rep]
    r.notes, r.hold, r.extra['left'], r.extra['mirror_hold'] = lines, h, left, hh
    return r


# ------------------------------------------------------------------------------------------------------------ writing
def in_object(hand, r, pts=None):
    """Every cube of a solved hand, where it really is on the object (a left hand turned back out of the mirror)."""
    P = np.concatenate(list(hand.at(r.closed, r.seat, pts or hand.vol).values()))
    return P * MIRROR if r.extra['left'] else P


def opened(hand, r, part):
    """A solved hand part of the way open: 0 as it holds, 1 the open hand. Its seat does not move."""
    out = {}
    for fn, s in r.closed.items():
        c = tuple(v * (1 - part) for v in s[:3])
        if len(s) > 3:
            b = s[3] if isinstance(s[3], tuple) else handmod.THUMB[s[3]] + (0,)
            c += (tuple(v * (1 - part) for v in (tuple(b) + (0,))[:3]),)
        out[fn] = c
    o = Held(r.hold, r.seat, out)
    o.extra['left'] = r.extra['left']
    return o


def handover(hand, a, b, stages=10):
    """Hand `a` lets go while hand `b` holds: the most cubes of one inside the other at any stage of a's opening, and
    the nearest they come, cm."""
    B = in_object(hand, b)
    tree, worst, near = cKDTree(B), 0, 1e9
    for k in range(stages + 1):
        A = in_object(hand, opened(hand, a, k / stages))
        d = tree.query(A[::2])[0]
        worst, near = max(worst, int((d < CELL * 0.75).sum())), min(near, float(d.min()))
    return worst, near


def pairs(hand, w, results):
    """Two hands on one object at once: neither inside the other, and for two spanning hands, the palms facing each other
    through it."""
    out, done = [], set()
    for name, r in results.items():
        o = results.get(r.hold.other)
        if r.seat is None or o is None or o.seat is None or (r.hold.other, name) in done:
            continue
        done.add((name, r.hold.other))
        a, b = in_object(hand, r), in_object(hand, o)
        n = int(Cloud(b).solid_at(a).sum())
        gap = float(cKDTree(b).query(a[::3])[0].min())
        out.append((n == 0, '%s with %s: %d cubes of one hand inside the other (nearest %.1f cm)' % (name, r.hold.other, n, gap)))
        # The hand-over: whichever of the two comes first in the design was solved alone, and the other was solved with it
        # there. So the first may now let go. (The other way round is not claimed: the first has made no room for the second.)
        order = list(results)
        a1, b1, n1, n2 = (r, o, name, r.hold.other) if order.index(name) < order.index(r.hold.other) else (o, r, r.hold.other, name)
        hit, near = handover(hand, a1, b1)
        out.append((hit == 0, 'hand-over: %s opens while %s holds: at most %d cubes of one hand inside the other through '
                    '11 stages of opening (nearest %.1f mm)' % (n1, n2, hit, near * 10)))
        if r.extra.get('span') and o.extra.get('span'):
            na = r.seat[0][:, 1] * (MIRROR if r.extra['left'] else 1)
            nb = o.seat[0][:, 1] * (MIRROR if o.extra['left'] else 1)
            face = math.degrees(math.acos(np.clip(-(na @ nb), -1, 1)))
            out.append((face <= 30, '%s with %s: the two palms face each other through it, %.0f degrees off square (30 allowed)' % (name, r.hold.other, face)))
    return [(bool(ok), what) for ok, what in out]


def vr_seat(hand, r):
    """The object's space (METRES) -> VRealms' hand frame (vr_handpose_math.h HandFrameFromJoints): origin the grip
    socket, X wrist to knuckles, Y out of the BACK of the hand, Z = X x Y (away from the thumb on a right hand, toward it
    on a left). Column-major 4 x 4, as VSMatrix and VRHandPose_SetActorSeat take it."""
    R, t = r.seat
    A = np.diag([1.0, -1.0, -1.0])                              # this hand's (F, N, K) -> VRealms' (X, Y, Z), right hand
    Rh, o = R @ A, R @ hand.socket + t                          # hand frame -> object, cm
    if r.extra['left']:
        Rh, o = np.diag(MIRROR) @ R @ np.diag([1.0, -1.0, 1.0]), MIRROR * o
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = Rh.T, -Rh.T @ o / 100
    return M


def vrhold_text(hand, w, results, pair=()):
    used = np.argwhere(w.grid.part > 0)
    size = (used.max(0) - used.min(0) + 1) * CELL / 100
    L = ['vrhold 1', '// Made by Forge 2 (forge2.hold). Metres. The layout and every convention: docs/HOLDS.md',
         'object   %s' % w.name, 'size     %.4f %.4f %.4f' % tuple(size), 'grid     %s.vrgrid' % w.name]
    for name, r in results.items():
        if r.seat is None:
            L += ['', '// hold %s: not made. %s' % (name, r.report[0][1])]
            continue
        if not all(a for a, _ in r.report):                     # a hold that failed a check is not handed on as a hold
            L += ['', '// hold %s: REFUSED' % name] + ['//   %s  %s' % ('ok  ' if ok else 'FAIL', what) for ok, what in r.report]
            continue
        side = r.hold.hand
        L += ['', 'hold     %s  type %s  hand %s  score %.1f' % (name, r.hold.type, side, r.score)]
        if r.hold.other:
            L.append('with     %s' % r.hold.other)
        L.append('seat     ' + ' '.join('%.6f' % (v + 0.0) for v in vr_seat(hand, r).T.ravel()))
        for fn, _ in FINGERS:
            q = []
            for j in range(3):
                T, F = hand._turn(fn, j, r.closed[fn]), hand.frame[(fn, j)]
                x, y, z, qw = _mat_quat(F.T @ T @ F)
                q.append('%+.6f %+.6f %+.6f %+.6f' % ((-x, -y, z, qw) if side == 'L' else (x, y, z, qw)))
            L.append('finger   %-6s %s  touch %d' % (fn, '  '.join(q), r.extra['touch'][fn]))
        L += ['check    %s  %s' % ('ok  ' if ok else 'FAIL', what) for ok, what in r.report]
        L += ['// ' + n for n in r.notes]
    if pair:
        L += [''] + ['pair     %s  %s' % ('ok  ' if ok else 'FAIL', what) for ok, what in pair]
    return '\n'.join(L) + '\n'


def work_tiles(w, out, hand, hm, results, found):
    """Three stages of every work, drawn: the start, the middle and the end of its travel."""
    from . import work
    tex, tiles = hm.tex, []
    for n, x in found.items():
        k = w.works[n]
        r = results[k.hold]
        mates = [m for m in found if found[m]['ride'] and x['ride']] if x['ride'] else [n]
        for v in (0.0, 0.5, 1.0):
            ms = []
            for m in mates:
                g, seat, closed = work.staged(hand, w, m, found[m], results[w.works[m].hold], v)
                rm = results[w.works[m].hold]
                _, V, N, UV = hm.surface('hand', hand, seat, [closed], rm.extra['left'])
                mesh.write_md3(os.path.join(out, '_w.md3'), [('hand', V, N, UV)], 'hands.png')
                ms += [(V2, T2, UV2, tex, None) for _, V2, T2, UV2 in mesh.read_md3(os.path.join(out, '_w.md3'))]
            parts, otex = mesh.build(g)
            mesh.write_md3(os.path.join(out, '_w.md3'), make.flat(parts), '_w.png')
            mesh.save_texture(os.path.join(out, '_w.png'), otex)
            ms += [(V2, T2, UV2, x2, None) for _, V2, T2, UV2, x2 in make.load(os.path.join(out, '_w.md3'), os.path.join(out, '_w.png'))]
            R = r.seat[0] if not r.extra['left'] else np.diag(MIRROR) @ r.seat[0]
            K = R[:, 2] * (-1 if r.extra['left'] else 1)
            if x['ride'] and len(mates) > 1:
                used = (np.argwhere(w.grid.part > 0) + w.grid.lo) * CELL
                c, way, up, span = (used.min(0) + used.max(0)) / 2, np.array([0.25, -1.0, 0.7]), (0, 0, 1), 40
            else:
                c, way, up, span = np.asarray(r.hold.at, float), R[:, 1] * 0.5 + K * 0.8 - R[:, 0] * 0.35, tuple(-R[:, 0]), 16
            im = view.draw(ms, c + _unit(way) * span * 1.75, c, (420, 420), up=up)
            ImageDraw.Draw(im).text((8, 6), '%s: work %s (%s), %d%% of its travel' % (w.name, n, 'rides' if x['ride'] else 'follows', round(v * 100)), fill=(255, 235, 150))
            tiles.append(im)
        if x['ride'] and len(mates) > 1:
            break                                               # the hands that ride together are drawn together, once
    for f in ('_w.md3', '_w.png'):
        if os.path.exists(os.path.join(out, f)):
            os.remove(os.path.join(out, f))
    return tiles


def picture(w, out, hand, made, results, pair=(), found=None, hm=None):
    obj = make.load(os.path.join(out, w.name + '.md3'), os.path.join(out, w.name + '.png'))
    plain = [(V, T, UV, x, None) for _, V, T, UV, x in obj]
    tex = np.asarray(Image.open(os.path.join(out, 'hands.png')))
    allv = np.concatenate([m[0] for m in plain])
    report = [x for r in results.values() for x in r.report] + list(pair)
    rows, tiles = [], []
    for name, f in made.items():
        hs = [(V, T, UV, tex, None) for _, V, T, UV in mesh.read_md3(os.path.join(out, f))]
        r = results[name]
        R = r.seat[0] if not r.extra['left'] else np.diag(MIRROR) @ r.seat[0]
        c = (np.concatenate([m[0] for m in hs]).min(0) + np.concatenate([m[0] for m in hs]).max(0)) / 2
        if r.hold.other in made:
            hs += [(V, T, UV, tex, None) for _, V, T, UV in mesh.read_md3(os.path.join(out, made[r.hold.other]))]
            c = (allv.min(0) + allv.max(0)) / 2
        span = 34 if r.hold.other in made else 26
        if r.hold.type == 'pinch':                              # small: look at the pinch itself
            c, span = np.asarray(r.hold.at, float) - R[:, 0] * 1.5, 19
        F, N, K = R[:, 0], R[:, 1], R[:, 2] * (-1 if r.extra['left'] else 1)
        top = {'bail': -_unit(np.asarray(r.hold.out, float)), 'palm': _unit(np.asarray(r.hold.axis, float)),
               'wrap': _unit(np.asarray(r.hold.axis, float))}.get(r.hold.type, K)       # which way is up in the picture
        side = lambda v: v if abs(_unit(v) @ top) < 0.9 else v + F * 0.6 + N * 0.3
        for title, way, up in (('palm side', side(N * 0.9 + K * 0.35 + F * 0.3), top), ('back of the hand', side(-N * 0.9 + K * 0.4 - F * 0.2), top),
                               ('from the fingertips', side(F * 0.9 + K * 0.45 + N * 0.15), top),
                               ('thumb side', side(K * 0.95 + N * 0.25 - F * 0.2), top if abs(K @ top) < 0.9 else -F)):
            im = view.draw(plain + hs, c + _unit(way) * span * 1.75, c, (420, 420), up=tuple(up))
            ImageDraw.Draw(im).text((8, 6), '%s: %s (%s, %s hand): %s' % (w.name, name, r.hold.type, r.hold.hand, title), fill=(255, 235, 150))
            tiles.append(im)
    if found:
        while len(tiles) % 4:
            tiles.append(Image.new('RGB', (420, 420), (28, 31, 38)))
        tiles += work_tiles(w, out, hand, hm, results, found)
    n = max(1, (len(tiles) + 3) // 4)
    sheet = Image.new('RGB', (1680, 420 * n + 40 + 20 * len(report)), (28, 31, 38))
    for i, im in enumerate(tiles):
        sheet.paste(im, (420 * (i % 4), 420 * (i // 4)))
    d = ImageDraw.Draw(sheet)
    for i, (ok, what) in enumerate(report):
        d.text((10, 420 * n + 12 + 20 * i), ('ok    ' if ok else 'FAIL  ') + what, fill=(150, 220, 150) if ok else (255, 120, 110))
    sheet.save(os.path.join(out, w.name + '_check.png'))


def build(w, out, hand, hm, only=None, say=print, solved=None):
    os.makedirs(out, exist_ok=True)
    if not os.path.exists(os.path.join(out, 'hands.png')):
        mesh.save_texture(os.path.join(out, 'hands.png'), hm.tex)
    report = contract.check(w)
    parts, tex = mesh.build(w.grid)
    mesh.write_md3(os.path.join(out, w.name + '.md3'), make.flat(parts), w.name + '.png')
    mesh.save_texture(os.path.join(out, w.name + '.png'), tex)
    results, made = {}, {}
    from . import work                                          # parts a finger works (forge2/work.py)
    # a hand that holds still while a part slides past it is solved on the object with that part everywhere it will be
    clear_of = {k.hold: work.swept(w, [k.part]) for k in w.works.values() if not k.ride}
    # and a hand that takes hold of a part when it is part way along is solved with the part there
    clear_of.update({k.hold: work.at_travel(w, {k.part: k.share[0]}) for k in w.works.values() if k.ride and k.share[0] > 0})
    for name, h in w.holds.items():
        if only and name not in only:
            continue
        first = results.get(h.other)
        r = results[name] = (solved or {}).get(name) or solve(hand, clear_of.get(name, w.grid), name, h,
                                                              there=in_object(hand, first) if first is not None and first.seat is not None else None)
        if r.seat is not None:
            f = '%s_%s.md3' % (w.name, name)
            mesh.write_md3(os.path.join(out, f), [hm.surface('hand', hand, r.seat, [r.closed], r.extra['left'])], 'hands.png')
            made[name] = f
    pair = pairs(hand, w, results)
    found, worked = work.solve(hand, w, results) if w.works and not only else ({}, [])
    pair = pair + worked
    make.write_text(os.path.join(out, w.name + '.vrhold'), vrhold_text(hand, w, results, pair) + '\n'.join(work.text(hand, w, results, found)) + ('\n' if found else ''))
    from . import live                                          # the distance grid the live solver closes on (forge2/live.py)
    with open(os.path.join(out, w.name + '.vrgrid'), 'wb') as f:
        f.write(live.grid_bytes(w.grid))
    if made:
        picture(w, out, hand, made, results, list(pair), found, hm)
    report += [x for r in results.values() for x in r.report] + pair
    say('%-10s %s' % (w.name, 'ok' if all(a for a, _ in report) else 'LOOK'))
    for ok, what in report:
        say('    %-5s %s' % ('ok' if ok else 'FAIL', what))
    return results, report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('props')
    ap.add_argument('--hand', default=handmod.SKELETON, help='another hand skeleton')
    ap.add_argument('--only', nargs='*', help='name or name:hold')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    hand = HoldHand(a.hand)
    hm = make.HandMesh(hand)
    mesh.save_texture(os.path.join(a.out, 'hands.png'), hm.tex)
    spec = importlib.util.spec_from_file_location('props', a.props)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    got = mod.build()
    want = {x.split(':')[0]: [y.split(':')[1] for y in a.only if ':' in y and y.split(':')[0] == x.split(':')[0]] for x in a.only or []}
    good = True
    for w in got if isinstance(got, list) else [got]:
        if not want or w.name in want:
            good &= all(ok for ok, _ in build(w, a.out, hand, hm, want.get(w.name) or None)[1])
    raise SystemExit(0 if good else 1)


if __name__ == '__main__':
    main()
