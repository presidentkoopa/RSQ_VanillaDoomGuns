"""Doom 2's chaingun, from its own drawings.

Side: MGUNA0, 54 x 16 pixels, 1.5 cm each. What the pixels stand for was read off MarcelusSK's hi-res redraw. CHGGA0 (from behind) shows the
barrels round an axle between broad bright discs with studs in their rims. x = 0 at the trigger, z = 0 on the axle.
"""
import math

import numpy as np

from forge2.gun import Grip, Gun, UNDER
from forge2.smooth import fillet
from forge2.wad import art
from shapes import RUST, SOOT, across, boxy, slot

S = 1.5
X = lambda p: (p - 9.3) * S
Z = lambda q: (6 - q) * S
P = lambda *a: [(X(p), Z(q)) for p, q in a]
HW = 3.5
DISC, RING, BAR = 5.95 * S, 3.62 * S, 1.36 * S        # radius of the discs, of the circle of barrels, of a barrel


BARZ = -DISC - 4.0                                    # the bar the other hand holds


def framed(s, pts, half, mat_in, y0, soft=.45, corner=.7, lip=1.0):
    """A cast block whose two sides have a sunk panel in a raised steel rim, as every block of this gun is drawn."""
    b = 'body'
    o = s.plate(b, 'steel', pts, half, soft=soft, seg=4, corner=corner, edge=.09)
    c, size = np.mean(pts, 0), np.ptp(np.array(pts), 0)
    c = (np.min(pts, 0) + np.max(pts, 0)) / 2
    inner = [tuple(c + (np.array(p) - c) * (1 - 2 * lip / size)) for p in pts]
    for y in (1, -1):
        s.cut(o, s.tool(s.plate, fillet(inner, corner * .7), .5, y=y * (half + .22)))
    for y in (1, -1):
        s.plate(b, mat_in, inner, .1, y=y * (half - .28), corner=corner * .7, edge=.05)
    return o


def build(s):
    b = 'body'
    # ---- the black frame everything is bolted to, with its scoop behind the box
    s.plate(b, 'black', P((9, 9.2), (15, 2), (28.4, 1.2), (28.4, 11.9), (26.3, 11.9), (25.6, 13), (16.7, 13), (15.9, 12.0), (13.8, 11.9), (12.6, 12.6), (9, 12.6), (9, 11.9), (12.4, 11.9), (12.4, 9.4)), HW - .75,
            soft=.4, corner=(.1, .3, .3, .2, .6, .4, .5, .6, 1.2, .8, .2, .1, .3, .2), edge=.07)
    # ---- the wedge at the back: a steel rim round worn black paint
    framed(s, P((.2, 5.3), (8.7, 2.55), (10.5, 9.4), (.2, 9.4)), HW - .35, 'black', 0, corner=.6, lip=.95)
    # ---- the rear housing and the big box, rusted through their paint
    framed(s, P((9.1, 1.2), (10, .3), (15.8, .3), (15.8, 9.4), (11.1, 9.4), (9.1, 3)), HW, 'dark', 0, corner=.8, lip=.85)
    framed(s, P((16.4, .75), (26.4, .75), (26.4, 10.2), (16.4, 10.2)), HW + .35, 'dark', 0, corner=.7, lip=1.0)
    for y in (1, -1):
        f = y * (HW + .35)
        for px in (17.95, 21.2):
            for q in (2.85, 4.75):
                s.plate(b, 'steel', slot(P, S, px, px + 2.1, q, q + .98), .34, y=f - y * .12, soft=.22, seg=4, edge=.04)
        s.stain(RUST, (X(12.8), y * HW, Z(4.6)), (5.2, 1.1, 7.5), .95, 1.5)
        s.stain(RUST, (X(23.5), f, Z(3)), (7, 1.1, 5), .9, 1.5)
        s.stain((.062, .036, .010), (X(20), f, Z(8.6)), (8.5, 1.1, 3.4), .9, 1.3)
        s.stain(SOOT, (X(4.8), y * (HW - .4), Z(7)), (7, 1.2, 3.6), .8, 1.8)
        for px, pz in ((16.95, 1.35), (25.85, 1.35), (16.95, 9.6), (25.85, 9.6)):
            s.screw(b, 'steel', (X(px), f - y * .02, Z(pz)), (0, y, 0), .24)
        for px, pz in ((14.8, 10.9), (24.9, 12.1), (17.4, 12.2)):
            s.screw(b, 'steel', (X(px), y * (HW - .78), Z(pz)), (0, y, 0), .3)
    # the lid of the box: a hinge along its top and a latch, and ridges to look along
    s.lathe(b, 'steel', [(0, .42), (12.6, .42)], (X(17.2), HW - .9, Z(.62)), (1, 0, 0), 14, .05)
    for i in range(7):
        s.box(b, 'steel', X(17.6 + i * 1.22), X(18.1 + i * 1.22), -1.5, 1.5, Z(.8), Z(.55), edge=.05)
    s.box(b, 'dark', X(20.2), X(22.6), -HW + .2, -HW + 1.5, Z(.9), Z(.35), edge=.1)
    for px in (10.4, 14.6):
        s.screw(b, 'steel', (X(px), 0, Z(.32)), (0, 0, 1), .34)
    # behind the shell: a plate with four screws and a hole for the feed's axle
    across(s, b, 'dark', boxy(2.3, Z(9), Z(5.75), .5, .5), X(.02), X(.3), .07)
    for y in (1, -1):
        for q in (6.25, 8.5):
            s.screw(b, 'steel', (X(.04), y * 1.8, Z(q)), (-1, 0, 0), .26)
    s.lathe(b, 'steel', [(-.35, .55), (.3, .75), (.3, 0)], (X(.05), 0, Z(7.35)), (1, 0, 0), 18, .05)
    # ---- where the empties come out, right side, in the gap in front of the box
    s.box(b, 'steel', X(26.35), X(28.1), -HW + .5, -HW + 1.1, Z(7.6), Z(4.4), edge=.08)
    s.box(b, 'ink', X(26.6), X(27.85), -HW + .42, -HW + .8, Z(7.2), Z(4.8), edge=.03)
    # ---- the drum the barrels turn in
    s.lathe(b, 'steel', [(0, 0), (0, DISC * .82), (.35, DISC * .94), (1.1, DISC + .1), (1.6, DISC + .1), (1.6, DISC - .28), (7.0, DISC - .28), (7.0, DISC + .12), (7.9, DISC + .12), (8.6, DISC * .95), (8.8, DISC * .84), (8.8, 0)],
            (X(28), 0, 0), (1, 0, 0), 48, .10)
    for i in range(12):
        a = math.radians(i * 30 + 15)
        u = np.array([0, math.cos(a), math.sin(a)])
        s.lathe(b, 'dark', [(-.1, .34), (.12, .34), (.18, .22), (.18, 0)], np.array([X(28) + 4.3, 0, 0]) + u * (DISC - .28), u, 10, .03)
    s.stain(SOOT, (X(31), 0, Z(10.5)), (5, 12, 4.5), .8, 1.6)
    s.stain(RUST, (X(33.4), 0, Z(9)), (1.6, 12, 6), .6, 1.6)
    # ---- a carrying bar under the drum. The drawing has none: the drum is too fat for a hand to close on, and this is what a hand can hold
    s.lathe(b, 'black', [(0, 0), (0, 1.25), (.3, 1.5), (10.6, 1.5), (10.9, 1.25), (10.9, 0)], (X(26.5), 0, BARZ), (1, 0, 0), 28, .05)
    for i in range(9):
        s.lathe(b, 'rubber', [(0, 1.4), (0, 1.62), (.55, 1.62), (.55, 1.4)], (X(26.5) + 1.55 + i * .93, 0, BARZ), (1, 0, 0), 28, .04)
    for x0, x1, top in ((-.5, 1.1, Z(12.2)), (9.9, 11.4, -DISC + .5)):
        s.plate(b, 'steel', [(X(26.5) + x0, BARZ - 1.75), (X(26.5) + x1, BARZ - 1.75), (X(26.5) + x1, top), (X(26.5) + x0, top)], 1.0, soft=.3, seg=4, corner=(.6, .6, .1, .1), edge=.08)
        s.screw(b, 'dark', (X(26.5) + (x0 + x1) / 2, 0, BARZ - 1.75), (0, 0, -1), .34)
    # ---- the barrels: six round an axle, two discs together, one near the muzzles. All of this turns
    t = 'spin'
    s.lathe(t, 'dark', [(0, 1.7), (26.5, 1.7), (27.4, 1.2), (27.4, 0)], (X(33.6), 0, 0), (1, 0, 0), 20, .06)
    for k in range(6):
        a = math.radians(k * 60 + 90)
        c = np.array([X(33.7), RING * math.cos(a), RING * math.sin(a)])
        s.lathe(t, 'steel', [(0, BAR * .92), (13.4 * S, BAR * .92), (13.7 * S, BAR * 1.0), (19.6 * S, BAR * 1.0), (20.3 * S, BAR * .93), (20.3 * S, BAR * .60), (17.6 * S, BAR * .56), (17.6 * S, 0)], c, (1, 0, 0), 32, .05)
    for x0, x1 in ((37, 39), (41, 43), (50, 52)):
        w = (x1 - x0) * S
        s.lathe(t, 'bright', [(0, 0), (0, DISC - .55), (.28, DISC - .12), (.7, DISC), (w - .7, DISC), (w - .28, DISC - .12), (w, DISC - .55), (w, 0)], (X(x0), 0, 0), (1, 0, 0), 60, .05)
        for i in range(6):
            a = math.radians(i * 60 + 60)
            u = np.array([0, math.cos(a), math.sin(a)])
            s.lathe(t, 'dark', [(-.1, .42), (.10, .42), (.18, .28), (.18, 0)], np.array([X((x0 + x1) / 2), 0, 0]) + u * DISC, u, 10, .03)
    for i in range(3):                                             # tie rods between the pair of discs
        a = math.radians(i * 120)
        s.rod(t, 'brass', (X(38.8), 6.9 * math.cos(a), 6.9 * math.sin(a)), (X(41.2), 6.9 * math.cos(a), 6.9 * math.sin(a)), .38, 10, .04)
    s.lathe(t, 'bright', [(0, 1.9), (.5, 1.9), (.9, 1.5), (1.4, .9), (1.4, 0)], (X(52), 0, 0), (1, 0, 0), 20, .06)
    # ---- grip: wood in a steel frame. Drawn seven pixels deep; brought in to what a hand goes round
    g = P((3.7, 9.2), (8.45, 9.2), (8.1, 11.5), (8.35, 16.35), (5.4, 16.4), (4.4, 14.6), (4.3, 12.4), (4.0, 10.8))
    s.plate(b, 'steel', g, 1.4, soft=1.08, oval=1.6, seg=7, corner=(.2, .3, 1.5, .9, .9, .9, 1.5, 1.2), edge=.08, ends=[P((3, 8.8), (9, 8.8), (9, 9.7), (3, 9.7))])
    hold = s.over
    for y in (1, -1):
        s.plate(b, 'wood', P((4.75, 10.6), (7.7, 10.6), (7.7, 15.7), (5.75, 15.7), (4.95, 14.4)), .18, y=y, on=hold, soft=.15, oval=.4, seg=4, corner=(.4, .4, .6, .6, .8), edge=.05)
        s.screw(b, 'brass', (X(6.3), y * (float(hold(X(6.3), Z(13.1))) + .14), Z(13.1)), (0, y, 0), .28)
    s.pipe(b, 'black', fillet(P((8.0, 12.0), (8.6, 12.0), (12.4, 12.0), (13.2, 11.2), (13.2, 9.3)), .8), .6, .44, edge=.08)
    s.pipe('trigger', 'steel', fillet(P((8.75, 9.1), (8.5, 10.4), (9.1, 11.5)), 1.2, 6), .36, .44, edge=.10)
    # ---- the ammo box: steel, two pressed ribs a side, the belt showing at its mouth
    s.plate('mag', 'black', P((18.6, 7.6), (24, 7.6), (24, 16), (18.6, 16)), 1.95, soft=.35, corner=.45, edge=.08)
    for y in (1, -1):
        s.plate('mag', 'steel', P((19.1, 11.1), (23.9, 11.1), (23.9, 15.3), (19.1, 15.3)), .16, y=y * 1.92, soft=.1, corner=.5, edge=.06)
        for x0 in (19.75, 21.95):
            s.plate('mag', 'steel', slot(P, S, x0, x0 + 1.15, 10.5, 14.8), .3, y=y * 1.98, soft=.2, seg=4, edge=.05)
    s.box('mag', 'ink', X(19.1), X(23.5), -1.5, 1.5, Z(7.8), Z(7.5), edge=.05)
    for i in range(4):
        s.lathe('mag', 'brass', [(-1.45, .48), (.35, .48), (.55, .30), (.95, .30)], (X(19.75 + i * 1.02), 0, Z(7.35)), (0, 1, 0), 12, .02)
        s.lathe('mag', 'bright', [(.95, .29), (1.35, .2), (1.55, 0)], (X(19.75 + i * 1.02), 0, Z(7.35)), (0, 1, 0), 10, 0)
    return s


GUN = Gun(
    name='Chaingun', tag='Chaingun', pickup='You got the chaingun!', build=build, slot=4, order=700, art=art('MGUNA0'), likeness=.8,
    replaces='Chaingun', give=20, ammo=('Clip',), dice=True, damage=5, scatter=(5.6, 0),
    grips=dict(
        main=Grip(at=(X(6.35), 0, Z(13.15)), up=(.05, 0, 1), ahead=(1, 0, 0), trigger=(X(8.95), 0, Z(11.05)), slip=(-1.5, 1.8)),
        support=Grip(at=(X(26.5) + 5.45, 0, BARZ), slip=(-1.5, 1.5), **UNDER),
        mag=Grip(at=(X(21.3), 0, Z(13.6)), up=(0, 0, 1), ahead=(1, 0, 0), hand='L', slip=(-2.5, 1.5))),
    life=dict(blood=[((X(20), 3, Z(5)), (8, 4, 6), .14, .2)], no_heat=[], no_soot=[((X(54.2), 0, 0), (9, 12, 12), .8), ((X(27.2), -HW, Z(6)), (4, 2, 3), .5)]),
    muzzle=(X(54.2), 0, RING), port=(X(27.2), -HW + .3, Z(6)),
    loading='magazine', clip=100, well=(X(21.3), 0, Z(12.6)), mag_top=(X(21.3), 0, Z(7.4)), mag_bottom=(X(21.3), 0, Z(16)),
    trigger=((X(8.75), 0, Z(9.1)), 10), modes='auto', tics=4, spread=(1.1, .45), kick=(.7, .5),
    spin=((X(40), 0, 0), 34), sight=(X(21), 0, Z(-.1)), flash=.95, flash_colour=(255, 150, 40),
    sounds=dict(fire='doom:weapons/chngun', up='doom:misc/w_pkup'))
