"""What is painted and stamped on the rocket launcher: numbers on the drum, a stencil or two, and what the factory wrote on a rocket.    python draw.py"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from weapon import D0, DF, LOW, RD, X, Z  # noqa: E402
from forge2.forged.kit.ornament import Board  # noqa: E402

OUT = {}


def stencil(b, text, at, cap, turn=0.0):
    """Letters cut in a sheet of card: each stands alone, and what is round has a bridge through it."""
    u, step = np.array([math.cos(math.radians(turn)), math.sin(math.radians(turn))]), cap * .98
    wide = [.55 if c in ' ' else .60 if c in 'I1.-' else 1.22 if c in 'MW' else 1.0 for c in text]
    o = -sum(wide) / 2
    for c, w in zip(text, wide):
        p = np.asarray(at, float) + u * step * (o + w / 2)
        o += w
        if c == ' ':
            continue
        b.words(c, tuple(p), cap=cap, turn=turn, kind='plain')
        if c in 'ABCDGOPQR0689S':
            n, k = np.array([-u[1], u[0]]), .055 * cap
            q = b.fill(np.array([p + u * k - n * cap, p + u * k + n * cap, p - u * k + n * cap, p - u * k - n * cap]))
            b.inlay = b.inlay * (1 - q)


def save(b, k):
    b.save(os.path.join(HERE, k))
    OUT[k] = (b.x0, b.x1, b.z0, b.z1)


def round_drum():
    C = 2 * math.pi * RD
    b, r = Board((D0, D0 + 10), (0, C), 90), Board((D0 + 9.93, DF), (0, C), 120)
    for i in range(5):                                # chamber 5 is the one on top when it is full: the window then says how many are left
        s = C * ((.5 - i / 5) % 1)
        t = '5' if i == 0 else str(i)
        stencil(b, t, (D0 + 4.1, s), 1.5, -90)
        r.words(t, ((D0 + 9.93 + DF) / 2, s), cap=.74, turn=-90, kind='plain')
    save(b, 'drum'), save(r, 'rim')


def sides():
    for k, sg in (('r', 1), ('l', -1)):
        b = Board(sorted((sg * X(10.9), sg * X(28.4))), (LOW + 1.3, Z(8.3)), 90)
        stencil(b, 'DANGER', (sg * X(14.4), -3.85), 1.15)
        stencil(b, 'BACKBLAST', (sg * X(21.8), -3.30), .72)
        stencil(b, 'STAND CLEAR OF REAR', (sg * X(21.8), -4.42), .46)
        save(b, 'recv' + k)
        b = Board(sorted((sg * 30.0, sg * 37.7)), (-2.4, 2.6), 110)
        stencil(b, 'UAC', (sg * 33.9, .72), 1.55)
        stencil(b, '40 MM ROCKET', (sg * 33.9, -.85), .50)
        save(b, 'jack' + k)
        b = Board(sorted((sg * X(16.4), sg * X(30.3))), (Z(8.1), Z(4.8)), 130)                              # struck in the slab
        b.words('UAC DEIMOS ANOMALY   LAUNCHER 40 MM   No. 0357', (sg * X(23.0), Z(7.76)), cap=.27, into='cut', kind='plain')
        save(b, 'slab' + k)


def rocket():
    """Unrolled round it: written twice, so that it reads from either side. x is from its tail."""
    C = 2 * math.pi * 1.92
    b, h = Board((4.2, 10.7), (0, C), 150), Board((10.7, 15.7), (0, C), 150)
    for v, turn in ((.25, 0), (.75, 180)):
        s = -1 if turn else 1
        stencil(b, 'ROCKET 40MM', (7.74, C * v + s * .56), .42, turn)
        stencil(b, 'HE LOT 12-93', (7.74, C * v - s * .06), .35, turn)
        stencil(b, 'KEEP DRY', (7.74, C * v - s * .60), .29, turn)
        stencil(h, 'HE', (12.55, C * v), .95, turn)
    save(b, 'motor'), save(h, 'nose')


if __name__ == '__main__':
    round_drum(), sides(), rocket()
    json.dump(OUT, open(os.path.join(HERE, 'stamp.json'), 'w'))
