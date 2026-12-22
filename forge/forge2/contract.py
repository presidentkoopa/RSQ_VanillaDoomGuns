"""What a weapon of each kind must have before it counts as a VR weapon, and the check that it does.

A design gives:
  moves   {part: Slide(axis, cm) | Hinge(axis, degrees, pivot)}   parts a hand (or the gun) works
  spots   {name: (x, y, z)}                                       places: muzzle, magwell, eject_port ...
  grips   {name: Grip(...)}                                       places a hand closes on
"""
import math
from dataclasses import dataclass, field

import numpy as np

from .grid import CELL


@dataclass
class Slide:
    axis: tuple                 # the way it goes, model axes
    cm: float
    through: tuple = ()         # parts it is meant to run inside (a magazine in the grip)
    spring: bool = False        # goes back by itself


@dataclass
class Hinge:
    axis: tuple
    degrees: float
    pivot: tuple
    through: tuple = ()
    spring: bool = False


@dataclass
class Grip:
    at: tuple                   # the middle of what the hand closes round
    up: tuple                   # along the handle, toward the thumb and index finger
    ahead: tuple                # the way the knuckles point
    trigger: tuple = None       # where the index finger's pad goes (none: the index grips too)
    hand: str = 'R'
    part: str = None            # a support or racking hand: the part it holds
    slip: tuple = (-1.0, 1.0)   # how far the hand may move along `up` to find its seat, cm
    arm: tuple = None           # the way the forearm should leave the hand (a support hand: back, out and down)
    wrap: bool = True           # the thumb has to end up on the far side (False: something that lies in the palm)
    rest: tuple = None          # a trigger hand of the detailed kind: the way its thumb lies, chosen together with the hold
    thumb: tuple = field(default=None, repr=False)     # the way the thumb lies (none: forward along the gun)
    bends: bool = field(default=False, repr=False)      # the wrist may bend to send the forearm along `arm` (the detailed hand only)


@dataclass
class Dial:
    """A part that turns on an axis and stops at clicks: a lamp's wick wheel. A hand turns it by a click or two, lets go and
    takes it again, so `degrees` is one reach of the wrist, not the whole wheel."""
    axis: tuple
    pivot: tuple
    stops: int = 12             # clicks in a whole turn
    degrees: float = 60.0       # how far one hold of it turns it
    through: tuple = ()
    spring: bool = False


@dataclass
class Work:
    """A moving part that a finger works while a hand is on the object (forge2/work.py).

      ride True    the hand that has `hold` is ON the part and goes with it: a pinched dial, a book's cover
      ride False   the hand holds something else and `fingers` follow the part through its travel: a thumb pushing a tray
    """
    part: str
    hold: str
    fingers: tuple = ('thumb',)
    ride: bool = False
    share: tuple = (0.0, 1.0)   # the stretch of the part's travel this covers. A hold that rides from part way along is
                                # given (its `at`) and solved with the part where the stretch starts.


HOLDS = ('pinch', 'bail', 'wrap', 'palm', 'edge')


@dataclass
class Hold:
    """A hand on something that is not a gun (forge2/hold.py closes it). What `axis` and `out` mean goes by the type:

      pinch   at: between the two pads, inside the thin part    axis: the thin way, thumb's side to index's    out: toward the wrist
      bail    at: on the bar, where the middle of the hand is   axis: along the bar                          out: the way the object hangs
      wrap    at: the middle of the handle                      axis: along it, toward the thumb             out: the way the knuckles point
      palm    at: the middle of what lies in the palm           axis: from the palm through the object       out: the way the fingers point
      edge    at: on the edge, half way through the slab        axis: out of the face the thumb is on        out: from the edge into the slab
    """
    type: str
    at: tuple
    axis: tuple
    out: tuple
    hand: str = 'R'
    part: str = None            # the part it holds (bail: the bar, which the fingers must touch)
    slip: tuple = (-1.0, 1.0)   # how far the hand may move along `axis` (wrap, bail) to find its seat, cm
    other: str = None           # a two-handed hold: the name of the hold the other hand has at the same time


NEEDS = {
    'pistol':     dict(moves=('slide', 'magazine', 'trigger'), spots=('muzzle', 'magwell', 'eject_port'), trigger=True),
    'pump':       dict(moves=('pump', 'trigger'), spots=('muzzle', 'load_port', 'eject_port'), trigger=True),
    'break':      dict(moves=('barrel', 'trigger'), spots=('muzzle', 'chamber'), trigger=True),
    'rifle':      dict(moves=('bolt', 'magazine', 'trigger'), spots=('muzzle', 'magwell', 'eject_port'), trigger=True),
    'revolver':   dict(moves=('cylinder', 'hammer', 'trigger'), spots=('muzzle', 'chamber'), trigger=True),
    'launcher':   dict(moves=('trigger',), spots=('muzzle', 'load_port'), trigger=True),
    'melee':      dict(moves=(), spots=('tip', 'blade_base')),
    'throwable':  dict(moves=(), spots=('centre',)),
    'whip':       dict(moves=(), spots=('thong_root',)),
    'prop':       dict(moves=(), spots=(), grip=False),         # anything that is not a weapon: no muzzle, no trigger, holds for grips
}


@dataclass
class Weapon:
    name: str
    kind: str
    grid: object
    moves: dict = field(default_factory=dict)
    spots: dict = field(default_factory=dict)
    grips: dict = field(default_factory=dict)
    notes: list = field(default_factory=list)
    holds: dict = field(default_factory=dict)       # {name: Hold}: a prop's hands
    works: dict = field(default_factory=dict)       # {name: Work}: moving parts a finger works


def turn(axis, deg):
    a = np.asarray(axis, float) / np.linalg.norm(axis)
    t = math.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K


def moved(move, pts, v):
    """Points of a part when it is `v` (0..1) of the way through its travel."""
    if isinstance(move, Slide):
        a = np.asarray(move.axis, float)
        return pts + a / np.linalg.norm(a) * move.cm * v
    c = np.asarray(move.pivot, float)
    return (pts - c) @ turn(move.axis, move.degrees * v).T + c


def cells_of(g, part):
    i = np.argwhere(g.part == g.names.index(part))
    return (i + g.lo + 0.5) * CELL


def middle(g, part, z0=-1e9, z1=1e9):
    """The middle of a part, or of the piece of it between two heights."""
    c = cells_of(g, part)
    c = c[(c[:, 2] > z0) & (c[:, 2] < z1)]
    return tuple((c.min(0) + c.max(0)) / 2)


def check(w):
    """[(ok, what)]. Every needed part, place and grip; and every moving part run through its whole travel in the grid
    to see that it hits nothing."""
    out, need = [], NEEDS[w.kind]
    have = w.grid.parts()
    for p in need['moves']:
        out.append((p in have and p in w.moves, 'moving part: ' + p))
    for s in need['spots']:
        out.append((s in w.spots, 'place: ' + s))
    main = w.grips.get('main')
    if need.get('grip', True):
        out.append((main is not None, 'main grip'))
    else:
        out.append((bool(w.holds), 'a hold'))
        for n, h in w.holds.items():
            out.append((h.type in HOLDS, 'hold %s: type %s' % (n, h.type)))
            out.append((h.part is None or h.part in have, 'hold %s: its part is there' % n))
        for n, k in w.works.items():
            out.append((k.part in w.moves and k.hold in w.holds, 'work %s: its part moves and its hold is there' % n))
    if main:
        out.append((bool(w.grid.solid_at([main.at])[0]), 'the main grip is inside the model'))
        if need.get('trigger'):
            out.append((main.trigger is not None, 'the main grip has a trigger point'))
    for p, mv in w.moves.items():
        if p not in have:
            out.append((False, 'no cubes in moving part: ' + p))
            continue
        pts = cells_of(w.grid, p)
        ok_ids = [0, w.grid.names.index(p)] + [w.grid.names.index(t) for t in mv.through if t in w.grid.names]
        worst, where = 0, None
        for v in np.linspace(0, 1, 25)[1:]:
            i = np.round(moved(mv, pts, v) / CELL - 0.5).astype(int) - w.grid.lo
            i = i[((i >= 0) & (i < w.grid.part.shape)).all(1)]
            hit = w.grid.part[i[:, 0], i[:, 1], i[:, 2]]
            hit = hit[~np.isin(hit, ok_ids)]
            if len(hit) > worst:
                worst, where = len(hit), '%s at %d%%' % (w.grid.names[np.bincount(hit).argmax()], round(v * 100))
        out.append((worst == 0, '%s moves freely' % p + ('' if not worst else ': %d cubes hit %s' % (worst, where))))
    return out
