"""A whole gun, from one small drawing: Project Brutality's UAC rifle.

    PB=<unpacked Project Brutality> python -m forge2.gun examples/uac_rifle.py -o out

Traced from its pickup drawing (113 pixels long, 0.74 cm each) and its first-person and reload art. x = 0 at the trigger, z = 0 at the
bore. X() and Z() turn a pixel of the drawing into cm, so every number below can be read off the picture. Nothing of Project
Brutality's is in this repository: without PB the gun comes out the same, less the colour match, with Doom's own sounds.
"""
import glob
import math
import os

import numpy as np

from forge2.gun import Grip, Gun, Set, UNDER
from forge2.smooth import fillet

PB = os.environ.get('PB', '')

S = .74
X = lambda p: (p - 42) * S
Z = lambda q: (19 - q) * S
P = lambda *a: [(X(p), Z(q)) for p, q in a]
HW = 2.15                                    # half the receiver's width


def build(s):
    b = 'body'
    # ---- stock: a fat polymer shell with a rubber pad, a cheek ridge and a groove down each side
    s.plate(b, 'polymer', P((2.2, 18.2), (30.6, 18.2), (30.6, 29.6), (27, 28.4), (16.4, 28.2), (11, 30.4), (7.2, 34.6), (2.2, 34.6)), 1.75, soft=.75, seg=4, corner=.5)
    s.plate(b, 'rubber', P((0, 19), (1.95, 18.1), (1.95, 34.8), (.2, 34.6)), 1.62, soft=.35, corner=.25)
    for i in range(7):
        s.box(b, 'rubber', X(-.12), X(.4), -1.25, 1.25, Z(20.6 + i * 2 + .55), Z(20.6 + i * 2), edge=.05)
    for y in (1, -1):
        s.plate(b, 'dark', P((5.5, 21.4), (28.6, 21.4), (28.6, 22.5), (6.5, 22.8)), .10, y=y * 1.72, edge=.04, corner=.15)
        s.plate(b, 'polymer', P((6, 24.2), (15, 24.2), (12.2, 27), (8.2, 30.2), (6, 30.2)), .13, y=y * 1.72, edge=.07, corner=.35)
        s.screw(b, 'steel', (X(27.2), y * 1.70, Z(25.6)), (0, y, 0), .30)
    # the wire loop the dog tags hang from
    s.ring(b, 'steel', (X(4.2), 0, Z(35.4)), (0, 1, 0), .75, .13, arc=(0, 360))
    # ---- the stepped block behind the receiver
    s.plate(b, 'dark', P((22, 18.4), (23.6, 15.4), (25.9, 14.2), (27.8, 12.4), (31.5, 12.2), (31.5, 18.4)), 1.35, soft=.3, edge=.07, corner=.15)
    for i in range(3):
        s.box(b, 'steel', X(24.6 + i * 1.9), X(25.6 + i * 1.9), -1.42, 1.42, Z(16.2 - i * .9), Z(15.0 - i * .9), edge=.05)
    # ---- receiver: four olive shells whose seams are real gaps over a dark core
    s.plate(b, 'ink', P((31.2, 15.4), (65.4, 15.4), (65.4, 30.2), (31.2, 30.2)), HW - .28, edge=0)
    ul = s.plate(b, 'olive', P((31, 14.9), (49, 14.9), (49, 19.25), (31, 19.25)), HW, soft=.95, seg=4, corner=.2, edge=.07)
    ur = s.plate(b, 'olive', P((49.6, 14.9), (65, 14.9), (65, 19.25), (49.6, 19.25)), HW, soft=.95, seg=4, corner=.2, edge=.07)
    s.plate(b, 'olive', P((31.4, 19.75), (49, 19.75), (49, 30.4), (40.5, 30.4), (33, 30.4), (31.4, 29)), HW + .06, soft=.35, corner=.3, edge=.07)
    lr = s.plate(b, 'olive', P((49.6, 19.75), (65, 19.75), (65.6, 30.6), (65.6, 31.3), (50.4, 31.3), (50.4, 33.8), (47.2, 33.8), (47.2, 30.8), (49.6, 30.4)), HW + .06, soft=.35, corner=.18, edge=.07)
    # the magazine well goes right through, with a flared lip
    s.cut(lr, s.tool(s.box, X(51.7), X(64.3), -1.42, 1.42, Z(33), Z(21)))
    s.box(b, 'ink', X(51.7), X(64.3), -1.40, 1.40, Z(21.4), Z(21), edge=0)
    lip = s.plate(b, 'dark', P((51.1, 30.7), (64.9, 30.7), (64.9, 31.9), (51.1, 31.9)), 1.86, soft=.2, corner=.2, edge=.06)
    s.cut(lip, s.tool(s.box, X(51.7), X(64.3), -1.42, 1.42, Z(33), Z(30)))
    # ejection port, right side (y < 0): cut in, framed, the bolt shows inside
    s.cut(ur, s.tool(s.box, X(53.0), X(63.2), -3, -.6, Z(18.6), Z(16.0)))
    core = next(i[2] for i in s.items if i[1] == 'ink')
    s.cut(core, s.tool(s.box, X(52.8), X(63.4), -3, -.55, Z(18.8), Z(15.6)))
    s.pipe(b, 'dark', P((52.9, 18.85), (63.4, 18.85)), .16, .16)
    s.items[-1][2].location = (0, -HW - .02, 0)
    s.plate('bolt', 'bright', P((53.4, 16.2), (62.8, 16.2), (62.8, 18.45), (53.4, 18.45)), (.55, .3), y=-.62, soft=.25, edge=.05, corner=.2)
    s.lathe('bolt', 'steel', [(0, .62), (.8, .62), (.8, .74), (1.5, .74)], (X(61.2), -.55, Z(17.3)), (1, 0, 0), 16)
    for i in range(3):
        s.box('bolt', 'dark', X(54.6 + i * .9), X(55.0 + i * .9), -1.2, -1.02, Z(18.2), Z(16.5), edge=.03)
    # brass deflector and forward assist
    s.plate(b, 'olive', P((50.2, 15.6), (52.4, 16.4), (52.4, 18.9), (50.2, 18.9)), .45, y=-HW - .15, soft=.3, corner=.2, edge=.06)
    s.lathe(b, 'steel', [(-.2, .62), (.75, .62), (.75, .82), (1.15, .82), (1.35, .55), (1.35, 0)], (X(45.5), -HW - .1, Z(17.4)), (-.55, -.84, 0), 18, .04)
    # raised panels, ribs and pins, both sides
    for y in (1, -1):
        f = y * (HW + .04)
        s.plate(b, 'olive', P((33.8, 21), (39.4, 21), (39.4, 23.6), (33.8, 23.6)), .12, y=f, corner=.3, edge=.06)
        s.plate(b, 'olive', P((52, 21.3), (63.6, 21.3), (63.6, 29.2), (54.4, 29.2), (52, 26.4)), .10, y=f, corner=.45, edge=.06)
        for i in range(4):
            s.box(b, 'olive', X(53.6 + i * 2.5), X(54.7 + i * 2.5), f - .2, f + .2 * 1, Z(28.4), Z(22.2), edge=.09)
        for px, pz, r in ((47.0, 21.8, .30), (62.8, 20.6, .26), (34.8, 27.4, .30), (44.2, 28.4, .24)):
            s.lathe(b, 'steel', [(-.3, r), (.16, r), (.22, r * .7), (.22, 0)], (X(px), f, Z(pz)), (0, y, 0), 14, .03)
        s.screw(b, 'dark', (X(42.4), f, Z(17.0)), (0, y, 0), .26)
        s.screw(b, 'dark', (X(33.2), f, Z(17.0)), (0, y, 0), .26)
    # stencils: what a UAC armourer paints on a gun
    for y in (1, -1):
        f, r = y * (HW + .07), (-y, 0, 0)
        s.text(b, 'white', 'UAC', (X(36.7), y * (HW + .17), Z(22.35)), r, (0, 0, 1), 1.0, .012)
    s.text(b, 'white', 'S', (X(39.9), HW + .07, Z(27.95)), (-1, 0, 0), (0, 0, 1), .5, .012)
    # the seam clamp in the middle of the art
    for y in (1, -1):
        s.plate(b, 'steel', P((47.6, 24), (51.4, 24), (51.4, 25.2), (47.6, 25.2)), .14, y=y * (HW + .10), corner=.12, edge=.05)
    # left side: magazine catch, bolt catch, and the selector
    s.box(b, 'dark', X(48.6), X(50.6), HW, HW + .32, Z(28.6), Z(26.2), edge=.08)
    s.plate(b, 'steel', P((51.6, 20.2), (53.4, 20.2), (53, 24), (52, 24)), .16, y=HW + .22, corner=.2, edge=.05)
    s.lathe(b, 'dark', [(-.1, .72), (.10, .72), (.10, 0)], (X(38), HW + .06, Z(26.4)), (0, 1, 0), 20, .03)
    s.lathe('selector', 'steel', [(0, .46), (.34, .46), (.40, .36), (.40, 0)], (X(38), HW + .10, Z(26.4)), (0, 1, 0), 18, .03)
    s.plate('selector', 'steel', P((37.6, 25.85), (41.2, 26.1), (41.4, 26.7), (37.6, 26.95)), .14, y=HW + .36, corner=.15, edge=.05)
    for a, m in ((0, 'white'), (90, 'red'), (180, 'red')):
        s.lathe(b, m, [(0, .11), (.03, .11), (.03, 0)], (X(38) + 1.05 * math.cos(math.radians(a)), HW + .06, Z(26.4) - 1.05 * math.sin(math.radians(a))), (0, 1, 0), 10, 0)
    s.lathe(b, 'red', [(0, .15), (.05, .13), (.08, 0)], (X(35.6), HW + .09, Z(28.2)), (0, 1, 0), 10, 0)
    # ---- the carry handle: a wide rear tower, an arch, a front leg
    arch = s.plate(b, 'olive', P((38, 7), (58.6, 7), (61, 8.2), (63.2, 11), (65, 15.2), (60.6, 15.2), (60.2, 13), (58, 11), (40, 11), (38, 11)), 1.15, soft=.55, seg=4, corner=(.2, 1.2, 1.6, 2.2, .2, .2, .9, 1.2, .2, .2), edge=.07)
    s.plate(b, 'olive', P((31, 15.2), (31, 9.4), (33, 7), (40.2, 7), (40.2, 11.4), (39.4, 15.2)), HW - .12, soft=.45, seg=4, corner=.4, edge=.07)
    for y in (1, -1):
        s.plate(b, 'olive', P((32.2, 9.4), (38.6, 9.4), (38.6, 13.8), (32.2, 13.8)), .10, y=y * (HW - .10), corner=.5, edge=.06)
        s.lathe(b, 'steel', [(-.1, .85), (.22, .85), (.34, .62), (.34, 0)], (X(36.4), y * (HW - .04), Z(10.9)), (0, y, 0), 22, .04)
        for i in range(5):
            s.box(b, 'dark', X(36.4) - .46, X(36.4) + .46, y * (HW + .27) - .05, y * (HW + .27) + .05, Z(10.9) - .42 + i * .19, Z(10.9) - .36 + i * .19, edge=.01)
    # its back plate: UAC, two screws, the notch with two silver studs
    s.plate(b, 'olive', P((30.55, 7.6), (31.4, 7.6), (31.4, 11), (30.55, 11)), HW - .35, edge=.12)
    s.text(b, 'ink', 'UAC', (X(30.5), 0, Z(8.95)), (0, -1, 0), (0, 0, 1), 1.12)
    for y in (1, -1):
        s.screw(b, 'dark', (X(30.6), y * 1.32, Z(9.9)), (-1, 0, 0), .24)
        s.box(b, 'bright', X(30.4), X(31.2), y * .46 - .34, y * .46 + .34, Z(13.4), Z(12.2), edge=.08)
    # ---- rail on the handle, and the flip-up sight
    s.box(b, 'dark', X(36.4), X(56.4), -.75, .75, Z(7.2), Z(6.1), edge=.05)
    for i in range(12):
        s.plate(b, 'dark', [(X(36.6 + i * 1.65), Z(6.2)), (X(37.55 + i * 1.65), Z(6.2)), (X(37.55 + i * 1.65), Z(5.2)), (X(36.6 + i * 1.65), Z(5.2))], 1.05, edge=.07)
    s.plate(b, 'dark', P((40.6, 5.6), (50.4, 5.6), (50.4, 3.9), (48.6, 3.3), (42, 3.3), (40.6, 4.2)), 1.45, soft=.25, corner=.25, edge=.07)
    s.lathe(b, 'steel', [(-1.8, .42), (1.8, .42)], (X(49.3), 0, Z(3.7)), (0, 1, 0), 14, .05)
    for y in (1, -1):
        s.lathe(b, 'steel', [(0, .5), (.35, .5), (.35, .2), (.25, 0)], (X(44), y * 1.42, Z(4.6)), (0, y, 0), 6, .04)
    for i in range(6):
        s.box(b, 'steel', X(42.2 + i * .75), X(42.5 + i * .75), -1.0, 1.0, Z(3.38), Z(3.18), edge=.02)
    frame = fillet([(-2.05, Z(3.4)), (2.05, Z(3.4)), (2.05, Z(-1.9)), (-2.05, Z(-1.9))], .5)
    hole = fillet([(-1.62, Z(2.7)), (1.62, Z(2.7)), (1.62, Z(-1.3)), (-1.62, Z(-1.3))], .28)
    fr = s._mesh(*slab(frame, X(48.6), X(49.9)))
    s.add(b, 'dark', fr, .08)
    s.cut(fr, s.add('_', 'ink', s._mesh(*slab(hole, X(47), X(52))), 0))
    s.items = [i for i in s.items if i[0] != '_']
    # ---- charging handle: a carrier rail in the handle's window and the slanted knob on the right
    s.box(b, 'dark', X(41.2), X(59.6), -.62, .62, Z(15.1), Z(14.3), edge=.05)
    s.box(b, 'ink', X(41.8), X(59.2), -.2, .2, Z(14.4), Z(14.24), edge=0)
    s.box('charge', 'steel', X(54.4), X(58.8), -.55, .55, Z(14.35), Z(13.3), edge=.10)
    a = np.array([0, -.80, .60])
    c = np.array([X(56.6), -.25, Z(13.7)])
    s.lathe('charge', 'steel', [(0, .34), (1.5, .34), (1.6, .56), (1.8, .62), (3.0, .62), (3.2, .52), (3.24, 0)], c, a, 18, .04)
    for i in range(12):
        t = 2 * math.pi * i / 12
        u, w = np.array([1.0, 0, 0]), np.cross(a, (1.0, 0, 0))
        q = c + a * 2.4 + (u * math.cos(t) + w * math.sin(t)) * .62
        s.rod('charge', 'dark', q - a * .5, q + a * .5, .055, 6, 0)
    # ---- forend: olive shell above, ribbed grip below, a rail on top
    s.plate(b, 'olive', P((65.4, 15.4), (95.6, 15.4), (95.6, 19.3), (65.4, 19.3)), HW - .08, soft=.95, seg=4, corner=.15, edge=.07)
    s.plate(b, 'polymer', P((65.4, 19.8), (96.4, 19.8), (97, 25), (95.4, 26.4), (89, 27), (80, 28), (72, 29.2), (66, 30.2), (65.4, 30.2)), HW - .28, soft=.7, seg=4, corner=.3, edge=.07)
    for i in range(8):
        x0, bot = 67.2 + i * 3.55, 28.7 - i * .42
        for y in (1, -1):
            s.plate(b, 'polymer', P((x0 + 1.4, 21.3), (x0 + 3.2, 21.3), (x0 + 2.0, bot), (x0 + .2, bot)), .24, y=y * (HW - .24), soft=.16, corner=.22, edge=.06)
    s.box(b, 'steel', X(65.6), X(95.8), -HW + .02, HW - .02, Z(19.85), Z(19.25), edge=.08)
    s.box(b, 'dark', X(65.8), X(95.6), -.72, .72, Z(15.6), Z(14.9), edge=.04)
    for i in range(10):
        s.plate(b, 'dark', [(X(66.2 + i * 3), Z(15)), (X(67.9 + i * 3), Z(15)), (X(67.9 + i * 3), Z(13.9)), (X(66.2 + i * 3), Z(13.9))], 1.05, edge=.08)
    # front sight, end cap, sling loop
    s.plate(b, 'dark', P((94.6, 14.4), (96.4, 14.4), (96.0, 11.6), (95.2, 11.6)), .16, edge=.04)
    for y in (1, -1):
        s.plate(b, 'dark', P((94.2, 14.6), (96.8, 14.6), (96.2, 11.2), (95, 11.2)), .14, y=y * .78, edge=.05, corner=.1)
    s.plate(b, 'dark', P((95.8, 15.8), (97.4, 16.4), (97.4, 25.2), (95.8, 26.2)), HW - .35, soft=.25, corner=.15, edge=.07)
    s.ring(b, 'steel', (X(93.4), HW + .55, Z(21.4)), (1, 0, .25), .62, .12)
    s.plate(b, 'dark', P((92.6, 26), (95, 26), (95, 29.8), (92.6, 29.8)), .42, corner=.3, edge=.07)
    # ---- barrel: a collar, a tapered shroud, a ported muzzle with a real bore
    s.lathe(b, 'dark', [(0, 1.45), (.9, 1.45), (1.1, 1.28), (1.1, 1.0)], (X(97), 0, 0), (1, 0, 0), 28, .05)
    tube = s.lathe(b, 'dark', [(0, 1.16), (6.2, 1.04), (6.2, .92), (6.7, .92), (6.7, 1.06), (11.2, 1.06), (11.6, .86), (11.6, .46), (6.0, .46), (6.0, 0)], (X(97.6), 0, 0), (1, 0, 0), 28, .05)
    for i in range(3):
        for t in range(6):
            q = math.radians(t * 60 + 30)
            p0 = np.array([X(97.6) + 7.6 + i * 1.15, 0, 0])
            s.lathe(b, 'ink', [(0, .21), (.02, .21), (.02, 0)], p0 + 1.055 * np.array([0, math.cos(q), math.sin(q)]), (0, math.cos(q), math.sin(q)), 10, 0)
    # ---- pistol grip and trigger
    s.plate(b, 'polymer', P((33.4, 30.2), (40.4, 30.2), (40.2, 33.2), (39.6, 37), (38.0, 41.8), (36.6, 45.2), (33.6, 45.9), (29.6, 44), (28.4, 42.2), (30, 38), (32.6, 34)), 1.42, soft=.72, seg=5, corner=(.2, .2, .6, 1.6, 2.0, 1.0, .8, .9, .8, 2.0, 1.2), edge=.07)
    for y in (1, -1):
        for i in range(6):
            k = i * 1.45
            s.plate(b, 'rubber', P((33.6 - k * .42, 34.6 + k), (37.9 - k * .36, 34.6 + k), (37.7 - k * .36, 35.5 + k), (33.3 - k * .42, 35.5 + k)), .09, y=y * 1.40, corner=.12, edge=.05)
    s.pipe(b, 'dark', fillet(P((39.6, 34.2), (41, 34.7), (46.2, 34.7), (47.6, 33.4)), .5), .42, .30)
    path = fillet(P((40.9, 30.6), (40.8, 32.2), (41.6, 33.7)), .8, 5)     # 1 cm nearer the grip than it is drawn: a finger has to reach it
    s.pipe('trigger', 'steel', path, .30, .36, edge=.08)
    # ---- magazine: ribbed box, a floor plate, a round showing at the top
    s.plate('mag', 'dark', P((52.2, 22.2), (63.8, 22.2), (63.8, 47.2), (52.2, 47.2)), 1.16, soft=.22, corner=.25, edge=.06)
    for y in (1, -1):
        for x0 in (54.4, 57.4, 60.4):
            s.plate('mag', 'dark', P((x0, 32.4), (x0 + 1.5, 32.4), (x0 + 1.5, 45.6), (x0, 45.6)), .16, y=y * 1.14, soft=.1, corner=.3, edge=.05)
        for i in range(5):
            s.lathe('mag', 'brass', [(0, .14), (.03, .14), (.03, 0)], (X(56.7), y * 1.16, Z(34 + i * 2.6)), (0, y, 0), 8, 0)
    s.plate('mag', 'rubber', P((51.6, 46.8), (64.4, 46.8), (64.4, 48.6), (63.6, 49.2), (52.4, 49.2), (51.6, 48.6)), 1.42, soft=.25, corner=.2, edge=.07)
    s.lathe('mag', 'brass', [(0, .52), (.35, .52), (.4, .56), (5.0, .53), (5.6, .32), (6.0, .32)], (X(52.8), 0, Z(21.7)), (1, 0, 0), 16, .02)
    s.lathe('mag', 'steel', [(6.0, .30), (6.9, .24), (7.9, 0)], (X(52.8), 0, Z(21.7)), (1, 0, 0), 14, 0)
    return s


def slab(pts, x0, x1):
    """An outline in (y, z) from x0 to x1."""
    n = len(pts)
    return ([(x0, *p) for p in pts] + [(x1, *p) for p in pts],
            [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def sound(*names):
    """A sound of Project Brutality's by its file name, wherever it lies in the mod."""
    out = []
    for n in names:
        out += sorted(f for f in glob.glob(os.path.join(PB, '[Ss][Oo][Uu][Nn][Dd][Ss]', '**', '*'), recursive=True) if os.path.splitext(os.path.basename(f))[0].lower() == n.lower())[:1] if PB else []
    return out


SET = Set(
    title='Brutality Rifle', prefix='RSBR',
    credits='''The gun is after Project Brutality's UAC DMR. Sprites: Metalman, iamcarrotmaster, Koff Zerno. Animation: Galdoc. Design inspired by
Mike12's. The model here is new; no Project Brutality picture is in this file. The sounds are Project Brutality's, as its team credits
them (several come from commercial games: see its DetailedCredits.txt).''',
    guns=[Gun(
        name='Rifle', tag='UAC DMR', pickup='You got the UAC DMR! Brutal!', build=build, slot=4,
        art=os.path.join(PB, 'SPRITES/WEAPONS/Slot 4/DMR/Pickup/RIFLA0.png') if PB else '',
        grips=dict(
            main=Grip(at=(X(35.6), 0, Z(36.6)), up=(.27, 0, .96), ahead=(1, 0, 0), trigger=(X(41.85), 0, Z(32.3)), slip=(-1.5, 1.8)),
            support=Grip(at=(X(80), 0, Z(23.6)), slip=(-1.5, 1.5), **UNDER),
            mag=Grip(at=(X(58), 0, Z(41.5)), up=(0, 0, 1), ahead=(1, 0, 0), hand='L', slip=(-2, 1.5))),
        muzzle=(X(97.6) + 11.6, 0, 0), port=(X(58), -2.3, Z(17.3)),
        loading='magazine', clip=30, well=(X(58), 0, Z(31.5)), mag_top=(X(58), 0, Z(22.2)), mag_bottom=(X(58), 0, Z(49.2)),
        works='handle', rack=6.6, bolt=5.6, knob=(X(56.6), -2.2, Z(13.7) + 1.4),
        trigger=((X(40.9), 0, Z(30.6)), 13), selector=((X(38), 0, Z(26.4)), 90), modes='selector',
        damage=30, tics=4, spread=(1.1, .35), kick=(1.5, 1.7), ammo=('RSQGW_RifleAmmo', 'Clip'),
        sight=(X(49.2), 0, Z(.7)), glass=dict(half=1.68, low=Z(2.8), high=Z(-1.4)),
        sounds=dict(fire=sound('arf4'), dry=sound('DRYFIRE'), up=sound('RIFCL_UP'), magout=sound('RIFCL_OUT'), magin=sound('RIFCL_IN'), magslap=sound('RFLMSLP'),
                    magup=sound('RFMAGPL'), magdrop=sound('DSAOUNC1', 'DSAOUNC2', 'DSAOUNC3', 'DSAOUNC4'), rack=sound('RIFCL_CK'), close=sound('RFLMSLP'),
                    select=sound('RIFCL_CLIK'), case=sound('DSCASIN1', 'DSCASIN2', 'DSCASIN3')))])
