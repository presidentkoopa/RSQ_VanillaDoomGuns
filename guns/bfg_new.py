"""Doom 2's BFG 9000 again, forged (bfg_forged/): bfg.py's hands, numbers and sounds on the new body.

New on it: a throat open for 34 cm, with teeth round the hole at the back of it, a rotor and a green eye; the rotor turns when he pulls and when he drags a palm along the gun;
the red is lamps and only lamps; a patch where it burst; its shoulder arms stand up on the floor and are folded in the hand."""
import dataclasses
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bfg import GUN as OLD  # noqa: E402
from forge2.mounts import Mount  # noqa: E402

_s = importlib.util.spec_from_file_location('bfg_weapon', os.path.join(HERE, 'bfg_forged', 'weapon.py'))
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)


def flat(x0, x1, y0, y1, z):
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


# the lamps light up as it builds: the two ovals of BFGGB0, the eight bars, and the round one on each side. Each quad lies a hair over the glass of its lamp
_x, _y, _z = W.LAMP
_bx, _by, _bz = W.BALL
_r = 1.02
CHARGE = [flat(_x - .92, _x + .92, s * _y - .92, s * _y + .92, _z + .03) for s in (1, -1)]
CHARGE += [flat(W.X(px) + .02, W.X(px + .55) - .02, s * 1.25 - .50, s * 1.25 + .50, W.BAR_TOP + .03) for px, s in W.BARS]
CHARGE += [[(_bx - _r, s * (_by + .03), _bz - _r), (_bx + _r, s * (_by + .03), _bz - _r), (_bx + _r, s * (_by + .03), _bz + _r), (_bx - _r, s * (_by + .03), _bz + _r)] for s in (1, -1)]

# and with the shot, green: the windows between the bright bands, the gaps between the slats, and the hole behind the teeth
_h = W.HEAD - .70
_gaps = [(a[1] + .06, b[0] - .06) for a, b in zip(W.SLATS, W.SLATS[1:])]
GLOW = [[(a, s * _h, z0), (b, s * _h, z0), (b, s * _h, z1), (a, s * _h, z1)] for a, b in _gaps for s in (1, -1) for z0, z1 in ((-7.6, -2.0), (3.6, 5.8))]
GLOW += [[(a, s * 4.55, -2.7), (b, s * 4.55, -2.7), (b, s * 4.55, 3.1), (a, s * 4.55, 3.1)] for a, b in W.GAPS for s in (1, -1)]
_d = 4.3 * math.cos(math.radians(45))
GLOW += [[(W.R1 + .5, -_d, -_d), (W.R1 + .5, _d, -_d), (W.R1 + .5, _d, _d), (W.R1 + .5, -_d, _d)]]

GUN = dataclasses.replace(
    OLD, build=None, forged=os.path.join(HERE, 'bfg_forged'), picture=4096, life={}, art='', twin=True,
    develop=(1.08, 1.32, 1.18),
    wears=W.WEARS, lit=['eye'], alive='pulse',      # the eye: never out, and it breathes
    spin=((W.X(44), 0, 0), 27),                      # 27 degrees a tic: under half the way from one blade to the next, so it is never seen to stand still or run backwards
    charge_glow=CHARGE, extra_glow=GLOW,
    keep=(1.925, 0, 7.186),                          # as it sat in 0.99.3
    mounts={k: Mount(v, size=3) for k, v in W.MOUNTS.items()})
