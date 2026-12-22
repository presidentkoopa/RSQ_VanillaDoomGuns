"""Doom 2's chainsaw, from its own drawings.

Side: CSAWA0, 62 x 24 pixels, 1.3 cm each. SAWGA0 and SAWGC0 (held) show the black hoop over it, the bright choke lever, the toothed bar. It was
drawn from a real one, a McCulloch Eager Beaver. Its red patch is the trigger, under the back handle. x = 0 at the trigger, z = 0 in the
middle of the bar.
"""
import math

import numpy as np

from forge2.gun import Grip, Gun
from forge2.smooth import fillet
from forge2.wad import art
from shapes import MOSS, RUST, SOOT, across, boxy, moved, slot

S = 1.3
X = lambda p: (p - 9.6) * S
Z = lambda q: (16.4 - q) * S
P = lambda *a: [(X(p), Z(q)) for p, q in a]
HW = 4.0
R, X1, X2 = 4.15 * S, X(25), X(57.4)                    # the bar: half its height, its back and nose centres
OIL = (.006, .005, .004)

_nose = [(X2 + R * math.cos(a), R * math.sin(a)) for a in np.radians(np.linspace(90, -90, 25))]
_back = [(X1 + R * math.cos(a), R * math.sin(a)) for a in np.radians(np.linspace(-90, -270, 17))]
LOOP = _nose + _back[:-1]                               # the way the chain runs: forward along the top
LOOP = [(X1, R)] + _nose + _back[:-1]
PITCH = 1.95


def along(s_):
    """A place on the loop and the way it runs there."""
    p = np.array(LOOP)
    d = np.roll(p, -1, 0) - p
    l = np.linalg.norm(d, axis=1)
    c = np.r_[0, np.cumsum(l)]
    j = min(len(p) - 1, np.searchsorted(c, s_ % c[-1], 'right') - 1)
    return p[j] + d[j] * ((s_ % c[-1] - c[j]) / l[j]), d[j] / l[j], c[-1]


def build(s):
    b = 'body'
    # ---- the bar: a long steel tongue, a slot down it, a sprocket in its nose, oil all over it
    bar = [(X1, R - .55)] + [(X2 + (R - .55) * math.cos(a), (R - .55) * math.sin(a)) for a in np.radians(np.linspace(90, -90, 19))] + [(X1, -R + .55)]
    s.plate(b, 'steel', bar, .26, edge=.07)
    for y in (1, -1):
        s.plate(b, 'dark', slot(P, S, 26, 44, 15.3, 17.5), .05, y=y * .25, edge=.03)
        s.lathe(b, 'dark', [(0, 1.7), (.08, 1.7), (.08, .5), (.2, .5), (.2, 0)], (X2 + 1.6, y * .24, 0), (0, y, 0), 24, .03)
        for i in range(6):
            a = math.radians(i * 60)
            s.lathe(b, 'ink', [(0, .22), (.10, .22), (.10, 0)], (X2 + 1.6 + 1.15 * math.cos(a), y * .3, 1.15 * math.sin(a)), (0, y, 0), 10, 0)
        for px in (46.5, 50, 53.5):
            s.lathe(b, 'ink', [(0, .42), (.03, .42), (.03, 0)], (X(px), y * .25, 0), (0, y, 0), 14, 0)
        s.stain(OIL, (X(40), y * .26, Z(20)), (24, .8, 2.6), .9, 1.5)
        s.stain(RUST, (X(52), y * .26, Z(14)), (8, .8, 2.4), .75, 1.6)
        s.stain((.10, .008, .004), (X(47), y * .26, Z(17.5)), (13, .8, 3.0), .8, 1.7)              # it has been used
    # ---- the chain
    total = along(0)[2]
    n = round(total / PITCH)
    for i in range(n):
        c, d, _ = along(i * total / n)
        u = np.array([-d[1], d[0]])                                  # outward: the loop runs clockwise, so left of travel is out
        f = lambda *q: [tuple(c + d * a + u * h) for a, h in q]
        s.plate('spin', 'dark', f((-.86, -.42), (.86, -.42), (.86, .22), (-.86, .22)), .42, edge=.05)
        s.plate('spin', 'steel', f((-.62, .15), (.55, .15), (.70, .98), (.30, .80), (-.55, .62)), .30, edge=.04)
        for y in (1, -1):
            s.lathe('spin', 'bright', [(0, .2), (.07, .2), (.07, 0)], (*(c + d * .5 - u * .1),)[:1] + (y * .41,) + (*(c + d * .5 - u * .1),)[1:], (0, y, 0), 8, 0)
    # ---- the orange casing: a fat shell, a yellow edge along its top and down its front, a sunk black grille
    s.plate(b, 'orange', P((.4, 13.0), (2.6, 12.1), (12.9, 12.6), (12.9, 19.6), (14.9, 21.4), (14.0, 22.6), (5.6, 22.6), (2.6, 21.6), (.3, 18.8)), HW, soft=1.3, seg=6, corner=(1.0, 1.2, .3, .6, .6, .6, 1.4, 1.4, 1.4), edge=.10)
    for y in (1, -1):
        f = y * HW
        s.plate(b, 'yellow', P((4.6, 12.75), (12.95, 12.75), (12.95, 19.9), (12.05, 19.4), (12.05, 13.75), (4.6, 13.75)), .16, y=f - y * .06, soft=.08, corner=(.3, .3, .2, .3, .3, .3), edge=.06)
        s.plate(b, 'ink', P((5.7, 14.8), (10.2, 14.8), (10.2, 18.4), (5.7, 18.4)), .06, y=f, corner=.5, edge=.03)
        for i in range(6):
            s.plate(b, 'black', slot(P, S, 6.0 + i * .7, 6.4 + i * .7, 15.0, 18.2), .22, y=f, edge=.06)
        s.plate(b, 'orange', fillet(P((5.2, 14.3), (10.7, 14.3), (10.7, 18.9), (5.2, 18.9)), .7), .14, y=f - y * .1, soft=.07, edge=.06)
        for px, q in ((2.6, 14.4), (2.4, 19.2), (11.3, 20.9), (7.6, 21.5)):
            s.screw(b, 'steel', (X(px), f - y * (.28 if 13 < q < 20 else .7), Z(q)), (0, y, 0), .36)
        s.stain(OIL, (X(6), f, Z(22)), (9, 2, 2.6), .85, 1.7)
        s.stain(OIL, (X(8), f, Z(16.6)), (4.6, 1.2, 3.6), .55, 1.9)
        s.stain((.10, .008, .004), (X(12.5), f, Z(15)), (3.4, 1.4, 4), .65, 1.9)
    # behind: the starter's round cover and its cord
    s.lathe(b, 'black', [(-.6, 2.7), (.3, 2.7), (.55, 2.3), (.55, 1.2), (.35, 1.0), (.35, 0)], (X(.3), 0, Z(16.6)), (-1, 0, 0), 34, .07)
    for i in range(10):
        a = math.radians(i * 36)
        s.box(b, 'dark', X(.3) - .62, X(.3) - .4, -.14, .14, 1.35, 2.2, edge=.03)
        moved(s, dz=Z(16.6), turn=((1, 0, 0), i * 36))
    c = 'charge'                                        # its handle, and the cord behind it that comes out when it is pulled
    s.rod(c, 'rubber', (X(.3) - 1.15, -2.3, Z(16.6)), (X(.3) - 1.15, 2.3, Z(16.6)), .62, 16, .18)
    s.lathe(c, 'rubber', [(0, 0), (0, .5), (.8, .42), (1.0, .3), (1.0, 0)], (X(.3) - 1.0, 0, Z(16.6)), (1, 0, 0), 12, .05)
    s.rod(c, 'tan', (X(.3) - .6, 0, Z(16.6)), (X(.3) + 23.5, 0, Z(16.6)), .17, 8, 0)
    # ---- the engine: black, finned, a bright muffler in front of it
    s.plate(b, 'black', P((11.2, 11), (13.2, 4.4), (20.2, 4.2), (21.2, 11), (22.3, 12), (22.3, 22.4), (19.6, 23.7), (15.9, 23.7), (13, 20.8), (12.8, 12)), HW - .55, soft=.6, seg=4, corner=(.4, .7, .7, .5, .3, .5, .6, .6, .5, .3), edge=.10)
    for i in range(6):
        s.plate(b, 'dark', P((12.9 + i * .1, 5.6 + i * 1.0), (20.9 + i * .05, 5.6 + i * 1.0), (20.9 + i * .05, 6.05 + i * 1.0), (12.9 + i * .1, 6.05 + i * 1.0)), HW - .15, soft=.25, corner=.1, edge=.06)
    for y in (1, -1):
        s.plate(b, 'dark', P((13.6, 12.6), (16.9, 12.6), (16.9, 20.4), (13.6, 20.4)), .22, y=y * (HW - .5), soft=.1, corner=.4, edge=.07)
        for q in (13.6, 16.5, 19.4):
            s.screw(b, 'steel', (X(15.2), y * (HW - .3), Z(q)), (0, y, 0), .34)
        # the clutch cover: orange with a yellow stripe, and the two bright nuts that hold the bar
        s.plate(b, 'orange', P((18.9, 12.2), (22.2, 12.2), (22.2, 22.0), (19.0, 22.0), (17.2, 19.4), (17.2, 16.2), (18.4, 14.6)), .7, y=y * (HW - .6), soft=.35, seg=4, corner=(.5, .3, .3, .6, .6, .6, .5), edge=.09)
        s.plate(b, 'yellow', P((19.9, 12.4), (21.1, 12.4), (21.1, 21.8), (19.9, 21.8)), .12, y=y * (HW + .08), corner=.2, edge=.05)
        s.lathe(b, 'silver', [(-.1, 1.2), (.25, 1.2), (.4, 1.0), (.4, .72), (1.0, .72), (1.1, .6), (1.1, 0)], (X(18.95), y * (HW + .05), Z(17.9)), (0, y, 0), 6, .05)
        s.lathe(b, 'silver', [(-.1, .8), (.2, .8), (.3, .55), (.75, .55), (.75, 0)], (X(18.95), y * (HW + .05), Z(15.4)), (0, y, 0), 6, .05)
        s.stain(OIL, (X(20.5), y * HW, Z(21)), (3, 1.6, 2.6), .85, 1.6)
        s.stain((.10, .008, .004), (X(21.6), y * HW, Z(16.4)), (2.2, 1.6, 6), .8, 1.7)
    s.plate(b, 'steel', P((20.2, 6.6), (23.4, 7.2), (26.8, 8.1), (26.8, 11.4), (21, 11.9), (20.2, 11.4)), 3.0, soft=.6, seg=4, corner=(.5, .8, .5, .5, .4, .3), edge=.10)
    for i in range(4):
        s.box(b, 'ink', X(26.6), X(26.95), -2.2 + i * 1.2, -1.5 + i * 1.2, Z(11), Z(8.8), edge=.04)
        s.plate(b, 'steel', P((21.0 + i * 1.35, 6.4 + i * .3), (21.45 + i * 1.35, 6.45 + i * .3), (21.45 + i * 1.35, 11.6), (21.0 + i * 1.35, 11.6)), 3.2, soft=.3, edge=.06)
    s.stain(SOOT, (X(26.4), 0, Z(9.8)), (3, 6, 3), .85, 1.5)
    s.stain(RUST, (X(22.5), 0, Z(8)), (4.5, 6, 3), .75, 1.6)
    # the bumper spikes where the wood is braced
    for q in (13.6, 16.0, 18.6):
        s.plate(b, 'steel', P((22.1, q - .8), (24.0, q), (22.1, q + .8)), .3, y=1.4, edge=.06)
        s.plate(b, 'steel', P((22.1, q - .8), (24.0, q), (22.1, q + .8)), .3, y=-1.4, edge=.06)
    # the filler caps on top, and the bright choke lever of SAWGA0
    s.lathe(b, 'black', [(-.3, 1.25), (.55, 1.25), (.7, 1.05), (.7, 0)], (X(9.0), 1.9, Z(12.5)), (0, 0, 1), 12, .08)
    s.lathe(b, 'yellow', [(-.3, 1.0), (.5, 1.0), (.62, .8), (.62, 0)], (X(9.0), -1.9, Z(12.5)), (0, 0, 1), 12, .08)
    s.rod(b, 'silver', (X(15.3), -3.4, Z(10.6)), (X(15.3), -5.4, Z(10.2)), .34, 12, .08)
    # ---- the back handle: a thick black bow with the trigger under it
    s.plate(b, 'black', P((1.0, 12.8), (1.3, 9.9), (3.2, 7.2), (6.2, 5.3), (13.6, 3.6), (13.8, 6.9), (10.4, 7.6), (7.2, 8.6), (5.2, 10.4), (5.0, 12.8)), 1.5, soft=1.25, oval=1.7, seg=7, corner=(.2, 1.6, 2.2, 2.4, .5, .4, 1.5, 1.6, 1.2, .2), edge=.08, ends=[P((0, 12.2), (6, 12.2), (6, 14), (0, 14)), P((12.9, 3), (15, 3), (15, 8), (12.9, 8))])
    s.pipe('trigger', 'red', fillet(P((9.4, 7.4), (9.0, 8.5), (9.7, 9.9)), 1.0, 6), .42, .62, edge=.12)
    s.plate(b, 'dark', P((6.4, 5.35), (11.0, 4.25), (11.0, 3.85), (6.6, 4.9)), .45, soft=.15, corner=.2, edge=.06)             # the safety bar the palm presses
    # ---- the hoop over the top and down the front, set to the left as a hand wants it
    hoop = fillet(P((13.4, 4.6), (19.6, 2.2), (24, .8), (29.6, .8), (32.6, 3.2), (32.6, 11.0), (30.8, 12.6)), 4.0, 8)
    q = np.array(hoop)
    for a, c in zip(q, q[1:]):
        s.rod(b, 'black', (a[0], 0, a[1]), (c[0], 0, c[1]), 1.5, 18, 0)
    for c in q[1:-1]:
        s.lathe(b, 'black', [(-1.5, 0), (-1.3, .75), (-.75, 1.3), (0, 1.5), (.75, 1.3), (1.3, .75), (1.5, 0)], (c[0], 0, c[1]), (1, 0, 0), 16, 0)
    s.plate(b, 'black', P((22.2, 12.0), (32.4, 10.6), (32.4, 12.6), (24, 13.4), (22.2, 13.4)), 1.7, y=0, soft=.5, corner=(.2, .8, .8, .5, .2), edge=.08)
    for i in range(9):
        s.lathe(b, 'rubber', [(0, 1.5), (0, 1.66), (.5, 1.66), (.5, 1.5)], (X(21.6 + i * .82), 0, Z(1.05 if i > 2 else 1.6 - i * .2)), (1, 0, -.02 if i > 2 else .32), 20, .05)
    return s


GUN = Gun(
    name='Saw', tag='Chainsaw', pickup='A chainsaw!  Find some meat!', build=build, slot=1, order=2200, art=art('CSAWA0'), likeness=.35,
    replaces='Chainsaw', loading='belt', ammo=('None',), works='saw', rack=22, knob=(X(.3) - 1.2, 0, Z(16.6)), chain=dict(path=LOOP, pitch=PITCH),
    grips=dict(
        main=Grip(at=(X(6.6), 0, Z(6.9)), up=(.86, 0, .5), ahead=(.5, 0, -.86), trigger=(X(9.9), 0, Z(9.0)), slip=(-1.5, 1.8)),
        support=Grip(at=(X(25.6), 0, Z(.8)), up=(1, 0, 0), ahead=(0, -.8, -.6), hand='L', arm=(-.70, .55, .45), slip=(-2, 2))),
    life=dict(blood=[((X(48), 0, 0), (17, 4, 5), .75, .75), ((X(24), 2, Z(13)), (7, 6, 7), .30, .35)], oil=[((X(38), 0, Z(19.5)), (24, 2, 2), .7), ((X(25), 0, Z(17)), (4, 4, 5), .7)], chips=.12),
    wrist=dict(main=48), muzzle=(X2 + R, 0, 0), well=(X(26), 0, 0), trigger=((X(9.4), 0, Z(7.4)), 9), modes='auto', tics=4, kick=(.5, .3), flash=0,
    sounds=dict(up='doom:weapons/sawup', idle='doom:weapons/sawidle', full='doom:weapons/sawfull', hit='doom:weapons/sawhit'))
