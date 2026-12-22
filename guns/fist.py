"""Doom 2's fists: the black glove, and on the right hand the steel knuckle with thorns that PUNGB0 to PUNGD0 show.

One solid thing. The hand is closed into a fist first (forge2.gun.FIST), and the steel is built on that very fist: each finger is measured
where the steel goes over it. Nothing is posed in the game, so nothing can slip (his idea, 2026-12-22, after a ring hung beside his fingers).
"""
import numpy as np

from forge2 import gamehand, hand as handmod
from forge2.gun import FIST, FREE_BEND, HAND, Grip, Gun
from shapes import RUST, SOOT


def fingers(long=1.25):                                             # as long as set.py draws them
    """Each finger's first bone in the closed fist: (middle, along it, out of its back, how thick it is that way, how thick sideways). x ahead, y left, z up."""
    gh = gamehand.GameHand(handmod.Hand(handmod.SKELETON).lengthen(long), style='glove')
    v = gh.pose(FIST, FREE_BEND)[0][1]
    w, joints, out = gh.weights(), gh.hand.place(FIST), {}
    for f in ('index', 'middle', 'ring', 'pinky'):
        mine = v[w[:, gamehand.KEYS.index((f, 0))] > .75] @ HAND.T
        c = mine.mean(0)
        d = np.linalg.svd(mine - c, full_matrices=False)[2][0]
        d = d * np.sign(d @ np.array([0, 1, 0]) or 1)
        face = np.array([1.0, 0, 0]) - d * d[0]                      # the way he punches
        face /= np.linalg.norm(face)
        side = np.cross(d, face)
        near = mine[np.abs((mine - c) @ d) < .55] - c
        mid = c + face * ((near @ face).max() + (near @ face).min()) / 2 + side * ((near @ side).max() + (near @ side).min()) / 2      # the middle of the finger, not of its points
        near = near + c - mid
        out[f] = mid, d, face, float((near @ face).max()), float(np.median(np.linalg.norm(near - np.outer(near @ d, d), axis=1)))
    return out


def loft(s, part, mat, pts, faces, wide, thick, edge=.05, n=10):
    """A bar through `pts`, its flat to `faces`: rounded, `wide` along the fingers and `thick` through."""
    P, F = np.array(pts), np.array(faces)
    t = np.linspace(0, len(P) - 1, n * (len(P) - 1) + 1)
    cat = lambda Q, u: (lambda i, a: .5 * ((2 * Q[i]) + (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]) * a + (2 * Q[max(i - 1, 0)] - 5 * Q[i] + 4 * Q[min(i + 1, len(Q) - 1)] - Q[min(i + 2, len(Q) - 1)]) * a * a
                                                + (3 * Q[i] - Q[max(i - 1, 0)] - 3 * Q[min(i + 1, len(Q) - 1)] + Q[min(i + 2, len(Q) - 1)]) * a ** 3))(min(int(u), len(Q) - 2), u - min(int(u), len(Q) - 2))
    C, G = np.array([cat(P, u) for u in t]), np.array([cat(F, u) for u in t])
    T = np.gradient(C, axis=0)
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    prof = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .55 * wide / 2, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .55 * thick / 2], 1)
    vs = []
    for i, (c, g, h) in enumerate(zip(C, G, T)):
        h = h / np.linalg.norm(h)
        g = g - h * (g @ h)
        g /= np.linalg.norm(g)
        e = min(i, len(C) - 1 - i) / 3
        k = np.sqrt(max(.05, 1 - max(0, 1 - e) ** 2))                # round ends
        vs += [c + np.cross(h, g) * p * k + g * q * k for p, q in prof]
    m, N = len(prof), len(C)
    fs = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(N - 1) for j in range(m)]
    fs += [tuple(range(m))[::-1], tuple((N - 1) * m + j for j in range(m))]
    return s.add(part, mat, s._mesh(vs, fs), edge)


def build(s):
    F = fingers()
    s.box('body', 'dark', -.3, .3, -.3, .3, -.3, .3, edge=.05)        # (something has to be the gun: a bead inside the fist)
    b, tops, out = 'held', [], []
    for f, (c, d, face, up, side) in F.items():
        s.ring(b, 'steel', tuple(c), tuple(d), side + .10, .19, 28, 10)
        tops.append(c + face * (max(up, side) + .16)), out.append(face)
    end = lambda i, j: tops[i] + (tops[i] - tops[j]) * .42
    pts, fc = [end(0, 1), *tops, end(3, 2)], [out[0], *out, out[3]]
    loft(s, b, 'steel', pts, fc, 1.25, .52, .05)
    loft(s, b, 'dark', [p + f * .24 for p, f in zip(pts, fc)], fc, .62, .16, .03)      # a line cut along it, black with dirt
    for i, (p, o) in enumerate(zip(tops, out)):                      # a thorn on every knuckle, on a collar
        big = (1.15, 1.25, 1.1, .92)[i]
        s.lathe(b, 'steel', [(.10, 0), (.10, .56 * big), (.36, .54 * big), (.46, .42 * big), (.46, 0)], tuple(p), tuple(o), 22, .04)
        s.lathe(b, 'bright', [(.40, 0), (.40, .36 * big), (.8 * big, .25 * big), (1.35 * big, .11 * big), (1.75 * big, 0)], tuple(p), tuple(o), 18, .01)
    s.stain((.10, .008, .004), tuple(tops[1] + out[1] * .8), (1.5, 2.0, 2.2), .85, 1.6)       # not all of it his
    s.stain((.10, .008, .004), tuple(tops[0] + out[0] * 1.2), (1.2, 1.2, 1.0), .7, 1.6)
    s.stain(RUST, tuple(tops[2]), (1.3, 1.6, 1.4), .6, 1.6)
    s.stain(SOOT, tuple(tops[3]), (1.4, 1.4, 1.4), .5, 1.5)
    return s


GUN = Gun(
    name='Fist', tag='Fists', pickup='', build=build, slot=1, order=3700, replaces='Fist', loading='belt', ammo=('None',), works='fist',
    grips=dict(main=Grip(at=(0, 0, 0), up=(0, 0, 1), ahead=(1, 0, 0))),
    muzzle=(5.2, 1.2, -1.0), modes='auto', tics=17, kick=(9, 0), flash=0, picture=2048,
    sounds=dict(hit='doom:*fist'))
