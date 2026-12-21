"""Outlines the vanilla guns share. A pixel of the drawings is one unit; each gun has its own X() and Z()."""
import numpy as np

from forge2.smooth import fillet

RUST, MOSS, SOOT = (.088, .040, .011), (.060, .075, .038), (.006, .006, .006)


def across(s, part, mat, pts, x0, x1, edge=.06):
    """An outline in (y, z) from x0 to x1: what is seen from behind, not from the side."""
    n = len(pts)
    vs = [(x0, *p) for p in pts] + [(x1, *p) for p in pts]
    fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return s.add(part, mat, s._mesh(vs, fs), edge)


def boxy(h, lo, hi, top, low, r=.35):
    """A box seen from behind, its top corners cut by `top` cm and its lower ones by `low`."""
    return fillet([(-h + low, lo), (h - low, lo), (h, lo + low), (h, hi - top), (h - top, hi), (-h + top, hi), (-h, hi - top), (-h, lo + low)], r)


def dome(h, lo, hi, low=.9, square=2.35, n=22):
    """Seen from behind: straight sides, a broad round top."""
    top = [(h * np.sign(np.cos(a)) * abs(np.cos(a)) ** (2 / square), hi - 4.4 + 4.4 * abs(np.sin(a)) ** (2 / square)) for a in np.linspace(0, np.pi, n)]
    return [(-h + low, lo), (h - low, lo), (h, lo + low)] + [tuple(p) for p in top] + [(-h, lo + low)]


def slot(P, S, x0, x1, q0, q1):
    """A slot with round ends, in pixels."""
    return fillet(P((x0, q0), (x1, q0), (x1, q1), (x0, q1)), min(x1 - x0, q1 - q0) * S * .49, 5)


def moved(s, dx=0, dy=0, dz=0, turn=None, about=(0, 0, 0)):
    """The last thing made, somewhere else. turn: (axis, degrees)"""
    from forge2.contract import turn as T
    ob = s.items[-1][2]
    v = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get('co', v)
    v = v.reshape(-1, 3).astype(float)
    if turn:
        v = (v - about) @ T(*turn).T + about
    ob.data.vertices.foreach_set('co', (v + (dx, dy, dz)).astype(np.float32).ravel())
    ob.data.update()
    return ob
