"""Parts a finger works while a hand is on the object: a dial, a book's cover, a tray. Run by forge2.hold for any prop that
has `works` (contract.Work).

Two ways a finger stays on a part through its travel:

  the hand RIDES the part     The hand's hold is on the part itself (a pinched wick wheel, a cover held by its edge). The part
                              carries the hand: at every stage the hand is where the part's own move puts it. What has to be
                              proved is that nothing is in the way: no cube of the hand inside the rest of the object, or inside
                              another hand, at any stage.
  a finger FOLLOWS the part   The hand holds something else (a matchbox's sleeve) and one finger keeps on the part as it goes
                              (the thumb on the tray's end). The finger is solved again at every stage.

Either way the pass mark is the same and is measured, stage by stage: every working finger within 3 mm of the part.
"""
import copy
import math

import numpy as np

from . import contract, hold
from .contract import Slide, turn
from .grid import CELL
from .hand import FINGERS, _mat_quat, _unit

STAGES = 13
NEAR = 0.3                          # cm: the working finger must stay this near its part


def motion(mv, v):
    """A part's move at `v` of its travel, as (R, t): a point p of it goes to R p + t."""
    if isinstance(mv, Slide):
        return np.eye(3), _unit(np.asarray(mv.axis, float)) * mv.cm * v
    R, c = turn(mv.axis, mv.degrees * v), np.asarray(mv.pivot, float)
    return R, c - R @ c


def between(mv, v0, v):
    """The part's move from where it is at v0 to where it is at v."""
    R0, t0 = motion(mv, v0)
    R1, t1 = motion(mv, v)
    R = R1 @ R0.T
    return R, t1 - R @ t0


def at_travel(w, vs):
    """The object's grid with each part of `vs` {part: v} moved. Every cell asks where it came from, so a turned part has
    no holes."""
    g = copy.copy(w.grid)
    g.part, g.rgb = w.grid.part.copy(), w.grid.rgb.copy()
    for part, v in vs.items():
        if not v:
            continue
        pid = w.grid.names.index(part)
        R, t = motion(w.moves[part], v)
        was = np.argwhere(w.grid.part == pid)
        now = ((was + w.grid.lo + 0.5) * CELL) @ R.T + t
        lo = np.maximum(np.floor(now.min(0) / CELL).astype(int) - w.grid.lo - 1, 0)
        hi = np.minimum(np.ceil(now.max(0) / CELL).astype(int) - w.grid.lo + 1, w.grid.part.shape)
        g.part[w.grid.part == pid] = 0
        I = np.stack(np.meshgrid(*[np.arange(a, b) for a, b in zip(lo, hi)], indexing='ij'), -1).reshape(-1, 3)
        src = np.floor((((I + w.grid.lo + 0.5) * CELL - t) @ R) / CELL).astype(int) - w.grid.lo
        ok = ((src >= 0) & (src < w.grid.part.shape)).all(1)
        I, src = I[ok], src[ok]
        hit = w.grid.part[src[:, 0], src[:, 1], src[:, 2]] == pid
        I, src = I[hit], src[hit]
        free = g.part[I[:, 0], I[:, 1], I[:, 2]] == 0
        I, src = I[free], src[free]
        g.part[I[:, 0], I[:, 1], I[:, 2]] = pid
        g.rgb[I[:, 0], I[:, 1], I[:, 2]] = w.grid.rgb[src[:, 0], src[:, 1], src[:, 2]]
        if len(I) < 0.9 * len(was):
            raise ValueError('%s: part %r goes out of the grid at %.0f%% of its travel (or into another part): give the design '
                             'bounds that hold it everywhere it goes' % (w.name, part, v * 100))
    return g


def swept(w, parts, stages=7):
    """The object with those parts everywhere they ever are: what a hand that must stay out of their way is solved on."""
    g = copy.copy(w.grid)
    g.part, g.rgb = w.grid.part.copy(), w.grid.rgb.copy()
    for v in np.linspace(0, 1, stages)[1:]:
        m = at_travel(w, {p: v for p in parts})
        add = (m.part > 0) & (g.part == 0)
        g.part[add], g.rgb[add] = m.part[add], m.rgb[add]
    return g


def finger_skin(hand, r, fn, closed=None):
    """A finger's skin where it really is on the object (a left hand out of its mirror)."""
    P = hand.at(closed or r.closed, r.seat, hand.all_skin, [(fn, j) for j in range(3)])
    P = np.concatenate(list(P.values()))
    return P * hold.MIRROR if r.extra['left'] else P


def ride(hand, w, group, results):
    """Hands that ride their parts, all through the travel together. Returns {work: dict(near, hit, clear)}."""
    out = {n: dict(near=0.0, hit=0, stages=[]) for n in group}
    cubes = {n: hold.in_object(hand, results[k.hold]) for n, k in group.items()}
    skins = {n: {f: finger_skin(hand, results[k.hold], f) for f in k.fingers} for n, k in group.items()}
    for u in np.linspace(0, 1, STAGES):
        at = {n: k.share[0] + (k.share[1] - k.share[0]) * u for n, k in group.items()}
        g = at_travel(w, {k.part: at[n] for n, k in group.items()})
        there = {}
        for n, k in group.items():
            v = at[n]
            R, t = between(w.moves[k.part], k.share[0], v)
            there[n] = cubes[n] @ R.T + t
            own = hold.Shape(g, part=k.part)
            rest = hold.Shape(g, skip=k.part)
            near = max(float(own.dist(p @ R.T + t).min()) for p in skins[n].values())
            hit = int(rest.solid_at(there[n]).sum()) if rest.tree is not None else 0
            out[n]['near'] = max(out[n]['near'], near)
            out[n]['stages'].append((float(v), near, hit))
            out[n]['hit'] = max(out[n]['hit'], hit)
        for n, k in group.items():                              # nor inside a hand that holds still meanwhile
            o = results.get(results[k.hold].hold.other)
            if o is not None and o.seat is not None and results[k.hold].hold.other not in [kk.hold for kk in group.values()]:
                out[n]['hit'] = max(out[n]['hit'], int(hold.Cloud(hold.in_object(hand, o)).solid_at(there[n][::2]).sum()))
        names = list(group)
        for i, a in enumerate(names):                           # and no hand inside another
            for b in names[i + 1:]:
                n = int(hold.Cloud(there[b]).solid_at(there[a][::2]).sum())
                out[a]['hit'], out[b]['hit'] = max(out[a]['hit'], n), max(out[b]['hit'], n)
    return out


def follow(hand, w, name, k, r):
    """One finger kept on a part through its travel while the rest of the hand holds still. The thumb only, so far: it is
    the finger with a base that can go where a part goes. Returns dict(near, stages=[(v, steps, near mm)], reach)."""
    assert k.fingers == ('thumb',), 'only a thumb can follow a part yet'
    mv = w.moves[k.part]
    left = r.extra['left']
    mir = hold.MIRROR if left else np.ones(3)
    others = hold.cloud_of(hand, r.closed, r.seat, hold.FOUR)
    pid = w.grid.names.index(k.part)
    cells0 = (np.argwhere(w.grid.part == pid) + w.grid.lo + 0.5) * CELL
    way = _unit(np.asarray(mv.axis, float)) if isinstance(mv, Slide) else None
    # the face the thumb pushes: the part's cells furthest back along the way it goes
    back = cells0[cells0 @ way < (cells0 @ way).min() + CELL] if way is not None else cells0
    stages, last, worst, reach = [], None, 0.0, 0.0
    # swing, open, roll, and how far its last two joints bend. The fist only bends them 17 and 18 degrees (45 steps), which is
    # nothing like what a thumb can do; to press on something beside the fist it may bend them to 150 steps, about 55 and 60.
    grid = [(c, o, ro, f) for c in range(-20, 91, 10) for o in range(-30, 51, 8) for ro in (-50, -25, 0, 25) for f in range(0, 151, 25)]
    for v in np.linspace(k.share[0], k.share[1], STAGES):
        g = at_travel(w, {k.part: v})
        shape, part = hold.Shape(g, left), hold.Shape(g, left, part=k.part)
        R, t = motion(mv, v)
        target = (back.mean(0) @ R.T + t - (way * (CELL / 2 + 0.12) if way is not None else 0)) * mir   # just off the middle of that face, now
        Rs, ts = r.seat

        def cost(p):
            f = min(max(p[3], 0.0), 150.0)
            s = (min(f, 30.0), f, f, (p[0], p[1], p[2]))
            tip, n = hand.tip_of('thumb', s, 1.0, r.seat)
            return np.linalg.norm(tip - target) + (0.004 * sum(abs(a - b) for a, b in zip(p, last)) if last else 0), s

        def clear(s):
            for j, (Rj, tj) in enumerate(hand.chain('thumb', s)):
                p = (hand.vol[('thumb', j)] @ Rj.T + tj) @ Rs.T + ts
                if shape.solid_at(p).sum() > (0.09 * len(p) if j == 0 else 0) or (j and others.solid_at(p[::2]).any()):
                    return False
            return True

        best = None
        for c, p in sorted(((cost(p)[0], p) for p in grid), key=lambda x: x[0])[:400]:
            if clear(cost(p)[1]):
                best = (c, p)
                break
        if best is not None:
            step = [10.0, 7.5, 12.5, 20.0]
            for _ in range(5):                                  # then nearer, a little at a time
                for i in range(4):
                    for d in (step[i], -step[i]):
                        q = list(best[1])
                        q[i] += d
                        c, s = cost(q)
                        if c < best[0] and clear(s):
                            best = (c, tuple(q))
                step = [x / 2 for x in step]
        if best is None:
            stages.append((float(v), None, None))
            worst = max(worst, 9.9)
            continue
        last = best[1]
        s = cost(best[1])[1]
        near = float(part.dist(hand.pad_skin('thumb', s, r.seat)).min())
        stages.append((float(v), s, near))
        worst = max(worst, near)
    for v, s, near in stages:                                   # how far it gets before it first loses the part
        if s is None or near > NEAR:
            break
        reach = v
    return dict(near=worst, stages=stages, reach=reach)


def solve(hand, w, results):
    """Every work of a prop. Returns ({name: what was found}, [(ok, what)])."""
    found, report = {}, []
    riders = {n: k for n, k in w.works.items() if k.ride and results.get(k.hold) is not None and results[k.hold].seat is not None}
    if riders:
        got = ride(hand, w, riders, results)
        for n, k in riders.items():
            x = got[n]
            mv = w.moves[k.part]
            span = k.share[1] - k.share[0]
            far = '%.0f degrees' % (mv.degrees * span) if not isinstance(mv, Slide) else '%.0f mm' % (mv.cm * span * 10)
            if span < 1:
                far += ' (from %.0f%% to %.0f%% of its travel)' % (k.share[0] * 100, k.share[1] * 100)
            report.append((x['near'] <= NEAR, 'work %s: the hand rides the %s through %s: its working fingers are never more than %.1f mm '
                           'from it (3 allowed), at %d stages' % (n, k.part, far, x['near'] * 10, STAGES)))
            report.append((x['hit'] == 0, 'work %s: nothing in the way: at most %d cubes of the hand inside the rest of the object or '
                           'another hand at any stage' % (n, x['hit'])))
            found[n] = dict(x, ride=True)
    for n, k in w.works.items():
        r = results.get(k.hold)
        if k.ride or r is None or r.seat is None:
            if not k.ride or n not in riders:
                report.append((False, 'work %s: its hold (%s) was not made' % (n, k.hold)))
            continue
        x = follow(hand, w, n, k, r)
        mv = w.moves[k.part]
        whole = mv.cm if isinstance(mv, Slide) else mv.degrees
        unit = 'mm' if isinstance(mv, Slide) else 'degrees'
        scale = 10 if isinstance(mv, Slide) else 1
        a, b = k.share[0] * whole * scale, k.share[1] * whole * scale
        report.append((x['near'] <= NEAR, 'work %s: the %s follows the %s from %.0f to %.0f %s of its %.0f: it stays on it as far as '
                       '%.0f %s; furthest off %.1f mm (3 allowed)' % (n, k.fingers[0], k.part, a, b, unit, whole * scale,
                                                                     x['reach'] * whole * scale, unit, min(x['near'], 9.9) * 10)))
        found[n] = dict(x, ride=False)
    return found, [(bool(a), b) for a, b in report]


def text(hand, w, results, found):
    """The `work` lines of a .vrhold. Metres."""
    L = []
    for n, x in found.items():
        k = w.works[n]
        mv, r = w.moves[k.part], results[k.hold]
        if isinstance(mv, Slide):
            how = 'slide  axis %s  metres %.4f' % (' '.join('%.4f' % a for a in _unit(np.asarray(mv.axis, float))), mv.cm / 100)
        else:
            how = '%s  axis %s  pivot %s  degrees %.1f' % ('dial' if isinstance(mv, contract.Dial) else 'hinge',
                                                          ' '.join('%.4f' % a for a in _unit(np.asarray(mv.axis, float))),
                                                          ' '.join('%.4f' % (a / 100) for a in mv.pivot), mv.degrees)
            if isinstance(mv, contract.Dial):
                how += '  stops %d' % mv.stops
        how += '  share %.3f %.3f' % tuple(k.share)
        L += ['', 'work     %s  part %s  %s' % (n, k.part, how),
              'by       hold %s  fingers %s  %s' % (k.hold, ' '.join(k.fingers), 'rides' if x['ride'] else 'follows')]
        if x['ride']:
            L.append('// the hand goes with the part: its hold\'s seat is for the part at the start of the share, and from there the part\'s own move carries it')
            continue
        for v, s, near in x['stages']:
            if s is None:
                L.append('stage    %.4f  none' % v)
                continue
            q = []
            for j in range(3):
                T, F = hand._turn(k.fingers[0], j, s), hand.frame[(k.fingers[0], j)]
                a, b, c, d = _mat_quat(F.T @ T @ F)
                q.append('%+.6f %+.6f %+.6f %+.6f' % ((-a, -b, c, d) if r.hold.hand == 'L' else (a, b, c, d)))
            L.append('stage    %.4f  %s  %s  near %.4f' % (v, k.fingers[0], '  '.join(q), near / 100))
    return L


def staged(hand, w, n, x, r, v):
    """For a picture: (the object's grid, the hand's seat, its fingers) at stage v of work n."""
    k = w.works[n]
    at = k.share[0] + (k.share[1] - k.share[0]) * v
    g = at_travel(w, {k.part: at})
    if x['ride']:
        R, t = between(w.moves[k.part], k.share[0], at)
        if r.extra['left']:
            M = np.diag(hold.MIRROR)
            R, t = M @ R @ M, hold.MIRROR * t
        return g, (R @ r.seat[0], R @ r.seat[1] + t), r.closed
    i = int(round(v * (STAGES - 1)))
    s = x['stages'][i][1]
    return g, r.seat, dict(r.closed, thumb=s) if s is not None else r.closed
