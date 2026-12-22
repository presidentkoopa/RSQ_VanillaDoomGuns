"""Doom 2's fists: the black glove, and on the right hand the steel knuckle with a thorn that PUNGB0 to PUNGD0 show.

The knuckle is built round the closed fingers themselves: the numbers are where the hand solver puts each finger's first bone when the hand
closes on the bar (ahead, aside, along the bar, cm). x, y, z = 0 in the middle of the palm.
"""
import numpy as np

from forge2.gun import Grip, Gun
from shapes import RUST, SOOT

U, A = np.array([.638, 0, .770]), np.array([.770, 0, -.638])      # the handle of a controller held level, and where the knuckles point
N = np.cross(U, A)
at = lambda q: A * q[0] + N * q[1] + U * q[2]
BONES = dict(index=((-0.68, -1.85, 1.42), (2.92, -2.46, 1.23)), middle=((-0.93, -2.2, -0.6), (2.79, -0.85, -0.95)), ring=((-1.09, -1.96, -2.66), (2.31, -1.35, -2.93)), pinky=((-1.28, -1.43, -4.32), (1.39, -1.98, -4.79)))


def build(s):
    b = 'body'
    s.lathe(b, 'dark', [(0, 0), (0, .6), (.4, .95), (7.0, .95), (7.4, .6), (7.4, 0)], tuple(-U * 4.7), tuple(U), 20, .05)
    b = 'held'                                                    # the steel goes on over the fingers, so the hand must not close round it
    tops = []
    for f, (p, q) in BONES.items():
        p, q = np.array(p), np.array(q)
        d = (q - p) / np.linalg.norm(q - p)
        m = p + (q - p) * .52
        out = np.array([-d[1], d[0], 0]) * (1 if f else 1)
        out = out if out[0] - out[1] > 0 else -out
        out /= np.linalg.norm(out)
        s.ring(b, 'steel', tuple(at(m)), tuple(at(d)), 1.16, .24, 22, 8)
        s.ring(b, 'dark', tuple(at(m + d * .34)), tuple(at(d)), 1.15, .13, 22, 6)
        tops.append((m + out * 1.28, out))
    for (p, _), (q, _) in zip(tops, tops[1:]):                    # one bar of steel over all four
        for k in (-.28, .28):
            o = np.array([k * .6, k * .8, 0])
            s.rod(b, 'steel', tuple(at(p + o)), tuple(at(q + o)), .40, 12, .05)
    for i, (p, o) in enumerate(tops):                             # a dome over each finger; the thorn stands on the first
        s.lathe(b, 'steel', [(-.35, .92), (.10, .88), (.38, .62), (.52, .28), (.55, 0)], tuple(at(p)), tuple(at(o)), 20, .03)
    p, o = tops[0]
    s.lathe(b, 'bright', [(.2, .62), (.55, .52), (1.1, .30), (1.75, .10), (1.95, 0)], tuple(at(p)), tuple(at(o + np.array([0, 0, .28]))), 16, .02)
    p, o = tops[1]
    s.lathe(b, 'bright', [(.2, .48), (.5, .40), (.95, .16), (1.1, 0)], tuple(at(p)), tuple(at(o)), 14, .02)
    s.stain((.10, .008, .004), tuple(at(np.array(tops[0][0]) + tops[0][1] * .5)), (2.2, 2.2, 2.2), .85, 1.6)       # not all of it his
    s.stain(RUST, tuple(at(tops[2][0])), (1.6, 1.6, 2.4), .7, 1.6)
    s.stain(SOOT, tuple(at(tops[3][0])), (1.4, 1.4, 1.4), .6, 1.5)
    return s


GUN = Gun(
    name='Fist', tag='Fists', pickup='', build=build, slot=1, order=3700, replaces='Fist', loading='belt', ammo=('None',), works='fist',
    grips=dict(main=Grip(at=(0, 0, 0), up=tuple(U), ahead=tuple(A), slip=(-.6, .6))),
    life=dict(blood=[(tuple(A * 3.2 + U * 1.3), (3, 3, 3), .5, .5)]),
    muzzle=tuple(A * 3.6), modes='auto', tics=17, kick=(9, 0), flash=0, picture=1024, wrist=dict(main=4),
    sounds=dict(up='doom:misc/w_pkup', hit='doom:*fist'))
