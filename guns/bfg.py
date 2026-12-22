"""Doom 2's BFG 9000, from its own drawings.

Side: BFUGA0, 61 x 36 pixels, 1.55 cm each, read with MarcelusSK's hi-res redraw. BFGGA0 (from behind and above) gives the rest: a black slatted
dome in front, a bright pipe along each side of the top, red bars and an amber window between them, a round port, an oval lamp at each side
that lights while it builds up (BFGGB0), and BFG in black on the right shoulder. The shoulder arms stand up on the floor, as drawn, and are
folded along its sides in the hand, where they would be in the player's face. x = 0 at the trigger, z = 0 in the middle of the head.
"""
import math

import numpy as np

from forge2.gun import Grip, Gun, UNDER
from forge2.smooth import fillet
from forge2.wad import art
from shapes import RUST, SOOT, across, boxy, dome, moved, slot

S = 1.55
X = lambda p: (p - 29.9) * S
Z = lambda q: (25 - q) * S
P = lambda *a: [(X(p), Z(q)) for p, q in a]
HW, HEAD = 5.4, 6.3


def arm(s, part, y, a, b, w=1.15, mat='pale', pins=True):
    """A flat link from a to b (pixels), a groove down it, a pin at each end."""
    a, b = np.array([X(a[0]), Z(a[1])]), np.array([X(b[0]), Z(b[1])])
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]])
    w *= S
    q = [a - d * w * .55 - n * w * .5, a - d * w * .9, a - d * w * .55 + n * w * .5, b + d * w * .55 + n * w * .5, b + d * w * .9, b + d * w * .55 - n * w * .5]
    q = [a - d * w * .8 - n * w * .62, a - d * w * .8 + n * w * .62, b + d * w * .8 + n * w * .62, b + d * w * .8 - n * w * .62]
    s.plate(part, mat, [tuple(p) for p in q], .42, y=y, soft=.12, corner=.5, edge=.08)
    sy = 1 if y > 0 else -1
    s.plate(part, 'ink', fillet([tuple(a + d * w * .9 - n * .22), tuple(a + d * w * .9 + n * .22), tuple(b - d * w * .9 + n * .22), tuple(b - d * w * .9 - n * .22)], .2, 4), .04, y=y + sy * .41, edge=0)
    if pins:
        for c in (a, b):
            s.lathe(part, 'dark', [(-.62, .62), (.6, .62), (.72, .45), (.66, .22), (.66, 0)], (c[0], y, c[1]), (0, sy, 0), 18, .04)


def pad(s, part, y, pts, w=.95):
    """The black shoulder piece with its teeth."""
    s.pipe(part, 'black', fillet(P(*pts), 1.0), .75, w * S, edge=.12)
    a, b = np.array(P(*pts)[-2]), np.array(P(*pts)[-1])
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]])
    n = n if n[1] > 0 else -n
    for i in range(6):
        c = a + (b - a) * (.12 + .15 * i) + n * w * S * .48
        s.plate(part, 'rubber', [tuple(c - d * .32 - n * .2), tuple(c - d * .2 + n * .32), tuple(c + d * .2 + n * .32), tuple(c + d * .32 - n * .2)], .7, y=y, edge=.06)
    for it in s.items[-7:-6]:
        for v in it[2].data.vertices:
            v.co.y += y


def build(s):
    b = 'body'
    # ---- the black frame under everything
    s.plate(b, 'black', P((1.2, 24.3), (51.4, 24.3), (51.4, 31), (30.4, 31), (30.4, 28.9), (18.2, 28.9), (17, 30), (12.2, 30), (7.8, 26.1), (1.2, 26.1)), 3.0, soft=.4, corner=(.2, .2, .4, .2, .2, .3, .4, .5, .3, .4), edge=.09)
    for px, w in ((14.0, 2.3), (11.2, 1.9)):
        across(s, b, 'dark', boxy(3.3, Z(29.6 if px > 12 else 28.4), Z(26.2), .3, .7), X(px), X(px + w), .12)
    # ---- the tail: a low pale deck, and a wing at each side
    s.plate(b, 'pale', P((1.1, 21.4), (4, 20.6), (18.6, 20.1), (19.6, 24.6), (1.1, 24.6)), HW - .5, soft=.6, seg=4, corner=(.5, 1.0, .2, .2, .3), edge=.09)
    for y in (1, -1):
        s.plate(b, 'pale', P((2.4, 20.5), (13.4, 20.0), (16.2, 21.5), (16.2, 23.4), (2.4, 23.7)), 1.0, y=y * (HW + .35), soft=.45, seg=4, corner=(.8, .6, .5, .4, .5), edge=.09)
        s.box(b, 'ink', X(3), X(14.6), y * (HW - .62) - .16, y * (HW - .62) + .16, Z(20.75), Z(20.05), edge=.03)
        # the oval lamp of BFGGB0 in its black collar
        s.lathe(b, 'black', [(-.3, 1.75), (.35, 1.75), (.5, 1.5), (.42, 1.25), (.1, 1.2)], (X(15.6), y * 3.35, Z(20.25)), (0, 0, 1), 30, .06, flat=None)
        s.lathe(b, 'red', [(-.1, 1.22), (.12, 1.18), (.28, .8), (.32, 0)], (X(15.6), y * 3.35, Z(20.25)), (0, 0, 1), 26, .03)
        s.box(b, 'pale', X(11.0), X(13.4), y * 3.2 - 1.15, y * 3.2 + 1.15, Z(20.6), Z(19.75), edge=.15)
        for i in range(4):
            s.box(b, 'ink', X(4.4 + i * 1.5), X(5.2 + i * 1.5), y * 3.1 - 1.2, y * 3.1 + 1.2, Z(20.8), Z(20.28), edge=.04)
    s.text(b, 'ink', 'BFG', (X(8.4), -(HW + .4), Z(20.12)), (0, -1, 0), (1, 0, 0), 1.9, .03)
    moved(s, turn=((0, 1, 0), -2.6), about=(X(8.4), 0, Z(20.12)))
    # the round port in its three cornered plate, in the middle of the deck
    s.plate(b, 'pale', P((14.4, 20.4), (18.8, 20.2), (18.8, 19.3), (14.8, 19.6)), 1.75, soft=.15, corner=.15, edge=.09)
    s.lathe(b, 'silver', [(-.2, 1.35), (.35, 1.35), (.5, 1.1), (.4, .75), (-.1, .7)], (X(16.6), 0, Z(19.45)), (-.12, 0, 1), 28, .05)
    s.lathe(b, 'ink', [(-.12, .72), (-.05, .72), (-.05, 0)], (X(16.6), 0, Z(19.45)), (-.12, 0, 1), 20, 0)
    # behind: vents in the end of the tail
    for i in range(5):
        s.box(b, 'ink', X(1.05), X(1.3), -3.6 + i * 1.6, -2.7 + i * 1.6, Z(23.9), Z(21.9), edge=.04)
    # ---- the big pale body
    main = s.plate(b, 'pale', P((18, 18), (37.3, 18), (37.3, 20.8), (39.2, 20.8), (39.2, 27), (19.3, 27), (19.3, 24.6), (18, 24.2)), HW, soft=.7, seg=4, corner=(.4, .3, .3, .3, .3, .3, .4, .3), edge=.09)
    for y in (1, -1):
        f = y * HW
        s.cut(main, s.tool(s.plate, fillet(P((19.8, 19.1), (33.0, 19.1), (33.0, 26.3), (19.8, 26.3)), .5), .5, y=y * (HW + .28)))
        s.plate(b, 'pale', fillet(P((33.35, 18.7), (33.95, 18.7), (33.95, 26.9), (33.35, 26.9)), .2), .16, y=f, soft=.08, edge=.05)
        # the red ball in its ring
        s.lathe(b, 'dark', [(-.4, 1.35 * S), (.1, 1.35 * S), (.22, 1.22 * S), (-.12, 1.08 * S)], (X(26.6), f - y * .22, Z(20.55)), (0, y, 0), 34, .05)
        s.lathe(b, 'lamp', [(-.3, 1.06 * S), (.0, 1.04 * S), (.45, .88 * S), (.8, .6 * S), (.98, .3 * S), (1.03, 0)], (X(26.6), f - y * .26, Z(20.55)), (0, y, 0), 30, 0)
        # the dark hatch, pressed ribs, bolts
        s.plate(b, 'dark', P((22, 23.1), (26.1, 23.1), (26.1, 28.8), (22, 28.8)), .5, y=f - y * .1, soft=.3, seg=4, corner=.6, edge=.08)
        s.plate(b, 'dark', P((22.6, 23.7), (25.5, 23.7), (25.5, 28.1), (22.6, 28.1)), .12, y=f + y * .4, soft=.08, corner=.4, edge=.05)
        s.plate(b, 'pale', slot(P, S, 30.4, 32.0, 22.8, 26), .24, y=f - y * .2, soft=.16, seg=4, edge=.05)
        s.plate(b, 'pale', slot(P, S, 36.8, 37.6, 22.9, 25.6), .16, y=f, soft=.08, edge=.04)
        for px, q in ((20.6, 19.9), (35.6, 19.2), (38.2, 21.8), (35.6, 25.9), (20.6, 25.4)):
            s.screw(b, 'dark', (X(px), f - y * (.22 if px < 33 else .02), Z(q)), (0, y, 0), .28)
        s.stain(RUST, (X(21.5), f, Z(24.2)), (1.8, 1.3, 3.4), .95, 1.5)
        s.stain(RUST, (X(30.2), f, Z(26.4)), (6.5, 1.3, .9), .95, 1.6)
        s.stain(SOOT, (X(36), f, Z(27)), (8, 1.3, 1.6), .6, 1.8)
        # a bright pipe along each side of the top, dark collars on it
        s.lathe(b, 'bright', [(0, 0), (0, 1.0), (.3, 1.25), (27.5, 1.25), (27.8, 1.0), (27.8, 0)], (X(19.6), y * 4.35, Z(17.85)), (1, 0, 0), 24, .05)
        for px in (20.6, 25.4, 31.4, 36.2):
            s.lathe(b, 'dark', [(0, 1.2), (0, 1.5), (.9, 1.5), (.9, 1.2)], (X(px), y * 4.35, Z(17.85)), (1, 0, 0), 24, .05)
    # ---- on top: two long plates with a gap between them, a tongue down each side, the amber window, red bars
    s.box(b, 'pale', X(22), X(30.4), -2.6, 2.6, Z(18.1), Z(17.05), edge=.12)
    s.plate(b, 'pale', P((22.2, 17.4), (24.1, 15.9), (35.1, 15.9), (35.1, 17.3), (22.2, 17.3)), 2.0, soft=.35, corner=(.1, .3, .15, .1, .1), edge=.09)
    s.plate(b, 'pale', P((36.1, 15.9), (46.2, 15.9), (46.2, 17.4), (36.1, 17.4)), 2.0, soft=.35, corner=.15, edge=.09)
    s.box(b, 'black', X(30), X(47), -2.2, 2.2, Z(20.6), Z(17.1), edge=.06)
    s.box(b, 'dark', X(27.6), X(31.4), -1.55, 1.55, Z(16.1), Z(15.72), edge=.12)
    s.box(b, 'amber', X(28.1), X(30.9), -1.2, -.12, Z(15.9), Z(15.6), edge=.10)
    s.box(b, 'amber', X(28.1), X(30.9), .12, 1.2, Z(15.9), Z(15.6), edge=.10)
    for y in (1, -1):
        s.box(b, 'pale', X(38), X(45), y * 2.55 - .55, y * 2.55 + .55, Z(19.8), Z(17.95), edge=.10)
        s.box(b, 'pale', X(40.4), X(43.2), y * 2.2 - .45, y * 2.2 + .45, Z(18.2), Z(16.9), edge=.08)
        s.plate(b, 'silver', slot(P, S, 45.8, 47.3, 15.7, 20.0), .55, y=y * 2.65, soft=.4, seg=5, edge=.04)
        for px in (48.55, 50.45):
            s.lathe(b, 'silver', [(-.6, .9 * S * .62), (.2, .62 * S), (.55, .45 * S), (.72, 0)], (X(px), y * 2.3, Z(18.5)), (0, y, 0), 20, 0)
        s.box(b, 'pale', X(47.4), X(51.1), y * 1.25 - 1.0, y * 1.25 + 1.0, Z(19.2), Z(15.95), edge=.2)
        for i, px in enumerate((25.4, 32.6)):                    # the red bars of BFGGA0
            s.box(b, 'ink', X(px) - .15, X(px + 1.5) + .15, y * 1.25 - .62, y * 1.25 + .62, Z(16.0), Z(15.78), edge=.04)
            s.box(b, 'red', X(px), X(px + .55), y * 1.25 - .5, y * 1.25 + .5, Z(15.95), Z(15.7), edge=.05)
            s.box(b, 'red', X(px + .9), X(px + 1.45), y * 1.25 - .5, y * 1.25 + .5, Z(15.95), Z(15.7), edge=.05)
        for i in range(3):
            s.box(b, 'ink', X(37.2 + i * 1.6), X(38.1 + i * 1.6), y * 1.0 - .55, y * 1.0 + .55, Z(16.0), Z(15.84), edge=.03)
    # ---- the drum: four bright bands over black, a bracket under it, a bright column in front
    across(s, b, 'ink', boxy(HW - .9, Z(27.6), Z(20.9), .8, .8), X(39), X(51.2), 0)
    for i in range(4):
        across(s, b, 'bright', boxy(HW - .1, Z(27.2), Z(20.55), 1.0, 1.0, .5), X(39.85 + i * 2.05), X(41.0 + i * 2.05), .16)
    across(s, b, 'pale', boxy(HW - .05, Z(27.1), Z(20.6), 1.1, 1.1, .6), X(47.9), X(50.3), .2)
    for y in (1, -1):
        s.pipe(b, 'dark', fillet(P((40.2, 27), (40.2, 28.75), (47.0, 28.75), (47.0, 27)), .8), .5, .75, edge=.10)
        for v in s.items[-1][2].data.vertices:
            v.co.y += y * 3.3
        for px in (47.3, 49.5):
            s.lathe(b, 'dark', [(-.3, .62 * S), (.2, .62 * S), (.5, .4 * S), (.6, 0)], (X(px), y * 2.95, Z(30.2)), (0, y, 0), 20, .03)
    # ---- the head: a black dome of slats, a crossbar, a gap, the lower rack
    lo, hi = Z(33), Z(17.7)
    sk = lambda k, z0, z1, low=.5: dome(HEAD - k, z0, z1, low, 2.35, 26)
    across(s, b, 'ink', sk(1.0, lo + .8, hi - 1.0), X(50.8), X(60.4), 0)
    across(s, b, 'black', sk(.12, lo + .1, hi - .12, 1.0), X(50.6), X(51.5), .12)
    for i in range(5):
        across(s, b, 'dark', sk(0, Z(23.0), hi), X(51.75 + i * 1.95), X(52.75 + i * 1.95), .13)
        across(s, b, 'dark', boxy(HEAD - .02, Z(30.6), Z(25.6), .2, .2, .15), X(51.75 + i * 1.95), X(52.75 + i * 1.95), .11)
    s.box(b, 'dark', X(51.2), X(60.6), -1.1, 1.1, Z(19), Z(17.45), edge=.12)
    for q0, q1, m in ((22.2, 23.1, 'dark'), (25.25, 26.1, 'dark'), (30.1, 31.1, 'dark')):
        across(s, b, m, boxy(HEAD + .1, Z(q1), Z(q0), .15, .15, .12), X(51.3), X(60.7), .10)
    across(s, b, 'black', boxy(HEAD - .3, Z(33.1), Z(31.4), .2, 1.2, .5), X(50.9), X(60.6), .12)
    rim = across(s, b, 'dark', sk(-.12, lo, hi + .1, 1.1), X(60.1), X(61), .13)
    s.cut(rim, across(s, '_', 'ink', dome(HEAD - 1.5, Z(31.2), Z(19.0), .8, 2.35, 26), X(59), X(62), 0))
    across(s, b, 'ink', dome(HEAD - 1.35, Z(31.3), Z(18.9), .8, 2.35, 26), X(59.6), X(59.75), 0)
    s.lathe(b, 'steel', [(0, 2.6), (1.5, 2.6), (1.7, 2.3), (1.7, 1.8), (.6, 1.5), (.6, 0)], (X(59.7), 0, Z(25)), (1, 0, 0), 30, .07)
    for k in range(4):
        a = math.radians(k * 90 + 45)
        u = np.array([0, math.cos(a), math.sin(a)])
        s.rod(b, 'silver', np.array([X(59.8), 0, Z(25)]) + u * 4.0, np.array([X(60.9), 0, Z(25)]) + u * 2.4, .28, 10, .04)
    s.items = [i for i in s.items if i[0] != '_']
    s.stain((.050, .028, .012), (X(56), 0, Z(24.3)), (9, 14, 1.8), .8, 1.3)
    s.stain((.050, .028, .012), (X(56), 0, Z(32.4)), (9, 14, 1.6), .8, 1.3)
    # ---- the black foregrip under the drum, three ribs, and the brown wedge in front of it
    s.plate(b, 'black', P((37.2, 30.8), (43, 30.8), (43, 34.2), (39.9, 34.2)), 1.7, soft=.35, corner=(.1, .1, .5, .4), edge=.09)
    for y in (1, -1):
        for x0, q1 in ((37.9, 31.9), (39.4, 33.2), (41.2, 33.7)):
            s.plate(b, 'dark', slot(P, S, x0, x0 + 1.2, 30.2, q1), .2, y=y * 1.66, soft=.1, edge=.05)
    s.plate(b, 'black', P((43.2, 30.9), (53, 30.9), (53, 33.9), (45.8, 33.9)), 2.6, soft=.35, corner=(.1, .1, .3, .4), edge=.09)
    s.stain((.050, .028, .012), (X(49), 0, Z(33)), (6, 6, 2), .8, 1.3)
    # ---- grip: ribs across it, a rusty back, a row of silver studs down the front. Guard and trigger
    s.plate(b, 'dark', P((25.1, 28.4), (29.4, 28.4), (28.9, 31), (29.4, 36.3), (27.3, 36.3), (26.2, 34.0), (25.6, 31.6)), 1.45, soft=1.1, oval=1.6, seg=7, corner=(.2, .3, 1.4, .9, .9, 1.4, 1.2), edge=.08, ends=[P((24, 28), (31, 28), (31, 28.9), (24, 28.9))])
    hold = s.over
    for y in (1, -1):
        for i in range(7):
            k = i * .82
            s.plate(b, 'black', P((26.1 + k * .22, 29.9 + k), (27.9, 29.9 + k), (27.9, 30.35 + k), (26.2 + k * .22, 30.35 + k)), .10, y=y, on=hold, soft=.08, corner=.1, edge=.05)
            s.plate(b, 'silver', P((28.2, 29.85 + k), (28.75, 29.85 + k), (28.75, 30.4 + k), (28.2, 30.4 + k)), .10, y=y, on=hold, soft=.08, corner=.12, edge=.05)
    s.stain(RUST, (X(26.1), 0, Z(31.5)), (1.6, 5, 7), .9, 1.5)
    s.pipe(b, 'dark', fillet(P((28.9, 32.5), (30.0, 32.5), (33.4, 32.4), (34.3, 31.4), (34.3, 28.8)), .9), .6, .5, edge=.09)
    s.pipe('trigger', 'steel', fillet(P((29.5, 28.4), (29.2, 30.0), (29.75, 31.6)), 1.2, 6), .36, .44, edge=.10)
    # ---- the shoulder arms: standing up on the floor
    t = 'stand'
    arm(s, t, HW + 1.3, (2.0, 21.8), (16.4, 14.2))
    arm(s, t, HW + 2.2, (17.4, 13.3), (8.7, 4.8))
    pad(s, t, HW + 1.2, ((8.9, 5.0), (15.0, 5.0), (19.5, 2.2)))
    arm(s, t, -HW - 1.3, (9.4, 19.4), (17.2, 16.6))
    arm(s, t, -HW - 2.2, (16.8, 16.2), (5.6, 13.2))
    pad(s, t, -HW - 1.2, ((5.8, 13.0), (9.2, 11.0), (10.6, 8.2)))
    for y, a, c in ((HW + 1.3, 15.5, 14.3), (-HW - 2.2, 7, 13.4), (-HW - 1.3, 13.5, 18)):
        s.stain(RUST, (X(a), y, Z(c)), (3.4, 1.6, 2.4), .9, 1.5)
    # ---- and folded along the tail in the hand
    t = 'held'
    for y in (1, -1):
        arm(s, t, y * (HW + 1.85), (2.6, 22.1), (17.6, 21.7), 1.0)
        arm(s, t, y * (HW + 2.75), (17.6, 21.7), (6.0, 22.0), .95, pins=False)
        s.stain(RUST, (X(16.4), y * (HW + 2.2), Z(21.8)), (3.2, 1.8, 1.8), .85, 1.5)
    return s


_g = lambda x0, x1, y0, y1, z: [(X(x0), y0, Z(z)), (X(x1), y0, Z(z)), (X(x1), y1, Z(z)), (X(x0), y1, Z(z))]
CHARGE = [q for y in (1, -1) for q in (_g(14.95, 16.25, y * 3.35 - .95, y * 3.35 + .95, 19.98), *[_g(px + d, px + d + .55, y * 1.25 - .5, y * 1.25 + .5, 15.66) for px in (25.4, 32.6) for d in (0, .9)])]
_ring = [p for p in dome(HEAD - .75, Z(23), Z(17.7) - .85, .5, 2.35, 12) if p[1] > Z(22.4)]
GLOW = [[(X(51.8), *a), (X(60), *a), (X(60), *c), (X(51.8), *c)] for a, c in zip(_ring, _ring[1:])]

GUN = Gun(
    name='Bfg', tag='BFG 9000', pickup='You got the BFG9000!  Oh, yes.', build=build, slot=7, order=2800, art=art('BFUGA0'), likeness=.5,
    replaces='BFG9000', give=40, use=40, ammo=('Cell',), missile='BFGBall', charge=30, charge_glow=CHARGE, extra_glow=GLOW,
    grips=dict(
        main=Grip(at=(X(27.6), 0, Z(33.0)), up=(-.08, 0, 1), ahead=(1, 0, 0), trigger=(X(29.8), 0, Z(31.2)), slip=(-1.5, 1.8)),
        support=Grip(at=(X(40.6), 0, Z(32.4)), slip=(-1.5, 1.5), **UNDER)),
    life=dict(blood=[((X(57), 3, Z(24)), (9, 5, 9), .10, .2)], chips=.07),
    muzzle=(X(61), 0, 0), trick='thump', loading='belt', trigger=((X(29.5), 0, Z(28.4)), 9), modes='auto', tics=10, spread=(.3, .1), kick=(4.0, 3.4),
    sight=(X(36), 0, Z(15.4)), flash=1.9, flash_kind='plasma', flash_colour=(70, 255, 80),
    sounds=dict(fire='doom:weapons/bfgf', up='doom:misc/w_pkup'))
