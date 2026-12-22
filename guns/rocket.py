"""Doom 2's rocket launcher, from its own drawings.

Side: LAUNA0, 62 x 16 pixels, 1.45 cm each, read with MarcelusSK's hi-res redraw. MISGA0 (from behind): two crescent vents on top, five rings
before the head, a block standing out at each side. The rocket is ROCKA0. It is loaded from behind, where the drawing shows an open tube.
x = 0 at the trigger, z = 0 on the bore.
"""
import math

import numpy as np

from forge2.gun import Grip, Gun, UNDER
from forge2.smooth import fillet
from forge2.wad import art
from shapes import RUST, SOOT, across, boxy, moved, slot

S = 1.45
X = lambda p: (p - 19.0) * S
Z = lambda q: (6.5 - q) * S
P = lambda *a: [(X(p), Z(q)) for p, q in a]
R = 3.5 * S                                         # the tube
RD, RC, RB = 6.5, 3.85, 2.12                        # the drum, how far out its chambers are, and their bore
HW = 5.0                                            # half the receiver


def octagon(h, lo, hi, c=1.5):
    return boxy(h, lo, hi, c, c, .5)


def build(s):
    b = 'body'
    # ---- the tube: open behind, where the rocket goes in
    s.lathe(b, 'steel', [(0, 0), (0, R + .02), (2.6, R + .02), (2.6, 0)], (X(0) + 11.4, 0, 0), (1, 0, 0), 44, .05)
    s.lathe(b, 'dark', [(0, 0), (0, RD - .2), (.25, RD + .12), (.9, RD + .12), (1.15, RD - .2), (1.15, 0)], (X(0) + 11.3, 0, 0), (1, 0, 0), 48, .05)
    # the drawing's silver tube is a drum: five chambers right through it, a rocket in each, and it goes round one a shot
    drum = s.lathe('spin', 'steel', [(0, 0), (0, RD - .25), (.25, RD), (11.1, RD), (11.1, 0)], (X(0), 0, 0), (1, 0, 0), 60, .06)
    for k in range(5):
        a = math.radians(k * 72)
        y, z = -RC * math.sin(a), RC * math.cos(a)
        s.cut(drum, s.tool(s.lathe, [(-1, 0), (-1, RB), (10.6, RB), (10.6, 0)], (X(0), y, z), (1, 0, 0), 32))
        s.lathe('spin', 'ink', [(2.2, 0), (2.2, RB + .03), (10.7, RB + .03), (10.7, 0)], (X(0), y, z), (1, 0, 0), 32, 0)            # black a thumb's width in: a hole, not a dish
        s.stain((.010, .009, .008), (X(0) + 1.6, y, z), (1.7, RB + .25, RB + .25), .95, 1.2)
        y, z = -(RD + .75) * math.sin(a + math.pi / 5), (RD + .75) * math.cos(a + math.pi / 5)      # flutes between them
        s.cut(drum, s.tool(s.lathe, [(2.0, 0), (2.0, 1.3), (9.4, 1.3), (9.4, 0)], (X(0), y, z), (1, 0, 0), 24))
    s.lathe('spin', 'dark', [(-.55, 0), (-.55, .75), (-.35, .95), (.1, .95), (.1, 0)], (X(0), 0, 0), (1, 0, 0), 24, .05)
    s.lathe('spin', 'dark', [(0, 0), (0, RD - .1), (.12, RD + .14), (.75, RD + .14), (.87, RD - .1), (.87, 0)], (X(0) + 10.2, 0, 0), (1, 0, 0), 60, .05)
    # ---- the receiver: an eight sided box round it
    across(s, b, 'dark', octagon(HW - .12, Z(11.1), Z(1.85)), X(9.1), X(29), .12)
    across(s, b, 'black', octagon(HW + .12, Z(11.2), Z(1.75)), X(9.1), X(11), .12)
    for y in (1, -1):
        f = y * (HW - .12)
        # the bright frame along the top that turns down at the front, a sunk rusty panel under it
        s.plate(b, 'steel', P((11.2, 2.9), (29.05, 2.9), (29.05, 5.5), (27.75, 5.5), (27.75, 3.55), (11.2, 3.55)), .32, y=f, soft=.12, corner=(.2, .3, .1, .1, .3, .1), edge=.07)
        s.plate(b, 'dark', P((12.9, 3.65), (27.6, 3.65), (27.6, 5.6), (12.9, 5.6)), .10, y=f, corner=.15, edge=.05)
        # the long slab with a step up at its front end
        s.plate(b, 'steel', P((16.3, 5.7), (27.6, 5.7), (27.6, 4.75), (30.4, 4.75), (30.4, 8.2), (16.3, 8.2)), .75, y=f, soft=.3, seg=4, corner=(.3, .1, .3, .3, .3, .3), edge=.08)
        for i in range(3):
            s.plate(b, 'ink', slot(P, S, 17.6 + i * 3.1, 19.9 + i * 3.1, 6.65, 7.25), .05, y=f + y * .74, edge=0)
        for px, q in ((17.0, 7.6), (29.6, 5.5), (29.6, 7.6)):
            s.screw(b, 'dark', (X(px), f + y * .72, Z(q)), (0, y, 0), .27)
        s.lathe(b, 'steel', [(-.2, .7), (.3, .7), (.42, .5), (.42, 0)], (X(27.9), f - y * .4, Z(9.6)), (0, y, -.55), 18, .04)
        s.stain(RUST, (X(15), f, Z(4.3)), (6, 1.2, 2.6), .95, 1.4)
        s.stain((.055, .036, .008), (X(23), f, Z(4.6)), (7, 1.2, 1.4), .9, 1.1)
        s.stain(RUST, (X(11.3), f, Z(6.5)), (1.4, 1.4, 6), .7, 1.4)
    s.stain(RUST, (X(1), 0, Z(4.5)), (3.4, 12, 3.8), .9, 1.5)
    # ---- the sight on top: a base, a block with a notch, a small post forward
    s.box(b, 'dark', X(12), X(19), -1.5, 1.5, Z(1.9), Z(1.0), edge=.10)
    blk = s.box(b, 'dark', X(13.1), X(15), -1.25, 1.25, Z(1.2), Z(-.1), edge=.12)
    s.cut(blk, s.tool(s.box, X(12), X(16), -.42, .42, Z(.62), Z(-1)))
    s.box(b, 'white', X(13.0), X(13.12), -.95, -.6, Z(.55), Z(.3), edge=.01)
    s.box(b, 'white', X(13.0), X(13.12), .6, .95, Z(.55), Z(.3), edge=.01)
    for i in range(4):
        s.box(b, 'steel', X(15.6 + i * .85), X(16.0 + i * .85), -1.1, 1.1, Z(1.05), Z(.85), edge=.04)
    # the two crescent vents on top (MISGA0), forward of the sight
    for px in (22, 26):
        s.lathe(b, 'steel', [(0, 1.75), (.22, 1.75), (.22, 1.45), (0, 1.45)], (X(px), 0, Z(1.86)), (0, 0, 1), 30, .04)
        s.lathe(b, 'ink', [(0, 1.45), (.10, 1.45), (.10, 0)], (X(px), 0, Z(1.86)), (0, 0, 1), 30, 0)
        for i in range(3):
            s.box(b, 'dark', X(px) - .95 + i * .8, X(px) - .65 + i * .8, -1.1, 1.1, Z(1.9), Z(1.76), edge=.03)
    # ---- the front tube, a collar, five rings, and the head
    s.lathe(b, 'dark', [(0, R - .05), (32.4, R - .05), (32.4, R - .6)], (X(28.6), 0, 0), (1, 0, 0), 44, .05)
    s.lathe(b, 'steel', [(0, R - .1), (0, R + .32), (.55, R + .32), (.55, R - .1)], (X(31.6), 0, 0), (1, 0, 0), 44, .06)
    for i in range(5):
        s.lathe(b, 'dark', [(0, R - .1), (.18, R + .30), (.62, R + .30), (.8, R - .1)], (X(45.1 + i * .95), 0, 0), (1, 0, 0), 44, .05)
    head = s.lathe(b, 'dark', [(0, R - .3), (0, R + .1), (2.0 * S, 5.35 * S), (4.5 * S, 5.35 * S), (10.65 * S, 1.72 * S), (10.9 * S, 1.5 * S), (10.9 * S, 1.14 * S), (6.2 * S, 1.14 * S), (6.2 * S, 0)], (X(50.1), 0, 0), (1, 0, 0), 52, .08)
    for px in (52.25, 54.45):
        s.lathe(b, 'steel', [(0, 5.3 * S), (0, 5.42 * S), (.28, 5.42 * S), (.28, 5.3 * S)], (X(px), 0, 0), (1, 0, 0), 52, .04)
    for k in range(4):                              # a slot in each side of the nose and above and below
        a = math.radians(k * 90)
        u = np.array([0, math.cos(a), math.sin(a)])
        w = np.cross((1.0, 0, 0), u)
        for x0, x1 in ((57.9, 60.0),):
            t = s.box('_', 'ink', X(x0), X(x1), 0, 12, -.72 * S, .72 * S, edge=0)
            moved(s, turn=((1, 0, 0), k * 90))
            s.cut(head, t)
            t = s.lathe('_', 'ink', [(0, .72 * S), (12, .72 * S)], (X(x0), 0, 0), u, 18, 0)
            s.cut(head, t)
        s.box(b, 'steel', X(50.35), X(51.7), 5.2, 6.75, -.6 * S, .6 * S, edge=.08)
        moved(s, turn=((1, 0, 0), k * 90 + 45))
    s.lathe(b, 'ink', [(0, 1.1 * S), (0, 0)], (X(57.2), 0, 0), (1, 0, 0), 20, 0)
    s.items = [i for i in s.items if i[0] != '_']
    s.stain(RUST, (X(51.8), 0, 0), (1.7, 14, 9), .85, 1.5)
    s.stain(RUST, (X(60), 0, 0), (3.0, 9, 9), .85, 1.4)
    s.stain(SOOT, (X(58.3), 0, 0), (3.2, 4, 9), .9, 1.6)
    # ---- under the front tube: the ribbed grip for the other hand and the block in front of it
    across(s, b, 'black', boxy(2.55, Z(11.0), Z(6.6), .2, .8, .4), X(35.2), X(46), .10)
    for i in range(4):
        across(s, b, 'steel', boxy(2.95, Z(11.15), Z(6.0), .3, .95, .45), X(35.15 + i * 2.05), X(36.3 + i * 2.05), .12)
    across(s, b, 'steel', boxy(2.95, Z(11.15), Z(7.8), .4, .95, .45), X(43.3), X(46), .12)
    across(s, b, 'steel', boxy(2.95, Z(11.15), Z(7.8), .4, .95, .45), X(47.3), X(50.2), .12)
    s.box(b, 'ink', X(45.8), X(47.5), -2.2, 2.2, Z(10.4), Z(8.2), edge=.05)
    for y in (1, -1):                               # the blocks at the sides of MISGA0
        s.plate(b, 'dark', P((33.2, 5.2), (38.6, 5.2), (39.4, 6.4), (38.6, 7.7), (33.2, 7.7)), .55, y=y * (R + .12), soft=.25, corner=.3, edge=.08)
        for px in (34.2, 37.8):
            s.screw(b, 'steel', (X(px), y * (R + .66), Z(6.45)), (0, y, 0), .3)
    # ---- grip with its diamond panels, guard, trigger
    s.plate(b, 'black', P((13.9, 10.6), (19.4, 10.6), (18.2, 13), (16.9, 16.9), (13.3, 16.9), (13.35, 14.2), (13.75, 12.2)), 1.46, soft=1.14, oval=1.65, seg=7, corner=(.2, .2, 1.0, 1.0, 1.0, 1.6, 1.2), edge=.08, ends=[P((13, 10), (20, 10), (20, 11.1), (13, 11.1))])
    hold = s.over
    for y in (1, -1):
        s.plate(b, 'rubber', P((14.55, 11.6), (17.9, 11.6), (16.3, 16.1), (14.2, 16.1), (14.3, 14)), .10, y=y, on=hold, soft=.08, corner=.3, edge=.05)
        for i in range(5):
            for j in range(3):
                px, q = 14.75 + j * .98 - i * .12 + (i % 2) * .3, 12.15 + i * .85
                if px < 17.6 - (q - 11.6) * .36:
                    s.plate(b, 'dark', P((px, q), (px + .42, q - .4), (px + .84, q), (px + .42, q + .4)), .17, y=y, on=hold, soft=.09, edge=.05)
    s.pipe(b, 'black', fillet(P((17.6, 14.5), (18.6, 14.5), (21.3, 14.4), (23.8, 11.1)), .9), .62, .55, edge=.09)
    s.pipe('trigger', 'steel', fillet(P((18.55, 10.8), (18.2, 12.3), (18.75, 13.7)), 1.2, 6), .36, .44, edge=.10)
    # ---- the rocket (ROCKA0): brown, a blunt nose, four fins, a green band of old paint
    t = 'shell'
    c = (X(0), 0, 0)
    s.lathe(t, 'tan', [(0, 0), (0, 1.35), (.4, 1.7), (1.1, 1.92), (10.4, 1.92), (10.6, 1.72), (11.0, 1.72), (11.2, 1.9), (13.5, 1.55), (15.2, .95), (16.0, .55)], c, (1, 0, 0), 30, .05)
    s.lathe(t, 'steel', [(15.9, .56), (16.5, .45), (16.95, .22), (17.0, 0)], c, (1, 0, 0), 18, .04)
    s.lathe(t, 'moss', [(7.0, 0), (7.0, 1.98), (9.4, 1.98), (9.4, 0)], c, (1, 0, 0), 30, .03)
    s.lathe(t, 'ink', [(-.03, 0), (-.03, 1.0), (.02, 1.0), (.02, 0)], c, (1, 0, 0), 20, 0)
    for k in range(4):                                                  # fins that lie folded in the chamber
        s.plate(t, 'tan', [(X(0) + .2, 1.6), (X(0) + 3.6, 1.8), (X(0) + 2.9, 2.08), (X(0) + .2, 2.08)], .16, corner=.08, edge=.04)
        moved(s, turn=((1, 0, 0), k * 90 + 45))
    # one that is loaded (the kit puts it in every chamber): its tail is what is seen
    m = (X(0) + .35, 0, RC)
    s.lathe('mag', 'tan', [(0, 0), (0, 1.35), (.4, 1.7), (1.1, 1.92), (9.6, 1.92), (9.6, 0)], m, (1, 0, 0), 26, .05)
    s.lathe('mag', 'brass', [(-.12, 0), (-.12, .92), (.05, 1.05), (.05, 0)], m, (1, 0, 0), 20, .03)
    s.lathe('mag', 'ink', [(-.16, 0), (-.16, .62), (-.05, .62), (-.05, 0)], m, (1, 0, 0), 16, 0)
    s.stain(SOOT, (X(0) + .5, 0, 0), (2.4, 9, 9), .7, 1.4)
    return s


GUN = Gun(
    name='Rocket', tag='Rocket Launcher', pickup='You got the rocket launcher!', build=build, slot=5, order=2500, art=art('LAUNA0'), likeness=.75,
    replaces='RocketLauncher', give=2, ammo=('RocketAmmo',), missile='Rocket',
    grips=dict(
        main=Grip(at=(X(15.6), 0, Z(14.2)), up=(.3, 0, 1), ahead=(1, 0, 0), trigger=(X(18.8), 0, Z(13)), slip=(-1.5, 1.8)),
        support=Grip(at=(X(40.5), 0, Z(9.4)), slip=(-1.5, 1.5), **UNDER),
        mag=Grip(at=(X(0) + 8.6, 0, 0), up=(1, 0, 0), ahead=(0, -.6, .8), hand='L', slip=(-2, 2))),
    life=dict(blood=[((X(18), 4, Z(5)), (9, 4, 6), .10, .1)], soot=[((X(0), 0, 0), (3, 6, 6), .7)]),
    muzzle=(X(61), 0, 0),
    reloads=False, chambers=5, spin=((X(0), 0, 0), 0), trick='ram', loading='shells', clip=5, shells_at_once=1, well=(X(0) + 1, 0, 0), mag_top=(X(0) + 17.0, 0, 0), mag_bottom=(X(0), 0, 0),
    trigger=((X(18.55), 0, Z(10.8)), 9), modes='auto', tics=20, spread=(.4, .1), kick=(3.2, 3.6),
    sight=(X(14), 0, Z(.2)), flash=1.5, flash_colour=(255, 110, 30), casing={},
    sounds=dict(up='doom:misc/w_pkup'))
