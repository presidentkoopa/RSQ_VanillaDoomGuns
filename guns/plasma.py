"""Doom 2's plasma rifle, from its own drawings.

    python -m forge2.gun examples/vanilla/plasma.py -o out          (F2_IWAD: a doom2.wad, for the colour match only)

The side is traced from the pickup, PLASA0, 54 x 16 pixels at 1.5 cm each: X() and Z() turn its pixels into cm. What those pixels stand
for (the bent frame, the bezel, the round-ended slots, the rust) was read off MarcelusSK's hi-res redraw of it. What a side view cannot show comes from the held frames: PLSGB0 (the coil is a box with cut corners, a silver strip along its top corners) and PLSGA0 (slats over
the head with a dark block down the middle, olive fittings and silver blocks behind the coil). x = 0 at the trigger.
"""
import numpy as np

from forge2.gun import Grip, Gun, Set, UNDER
from forge2.smooth import fillet
from forge2.wad import art

S = 1.5
X = lambda p: (p - 8.9) * S
Z = lambda q: (6.5 - q) * S
P = lambda *a: [(X(p), Z(q)) for p, q in a]
HW = 2.9                                     # half the receiver's width
COIL, HEAD = 3.7, 4.1


def across(s, part, mat, pts, x0, x1, edge=.06):
    """An outline in (y, z) from x0 to x1: what is seen from behind, not from the side."""
    n = len(pts)
    vs = [(x0, *p) for p in pts] + [(x1, *p) for p in pts]
    fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return s.add(part, mat, s._mesh(vs, fs), edge)


def boxy(h, lo, hi, top, low, r=.35):
    """A box seen from behind, its top corners cut by `top` cm and its lower ones by `low`."""
    return fillet([(-h + low, lo), (h - low, lo), (h, lo + low), (h, hi - top), (h - top, hi), (-h + top, hi), (-h, hi - top), (-h, lo + low)], r)


def dome(h, lo, hi, low=.9, square=2.35, n=22):
    """The head seen from behind: straight sides, a broad round top."""
    top = [(h * np.sign(np.cos(a)) * abs(np.cos(a)) ** (2 / square), hi - 4.4 + 4.4 * abs(np.sin(a)) ** (2 / square)) for a in np.linspace(0, np.pi, n)]
    return [(-h + low, lo), (h - low, lo), (h, lo + low)] + [tuple(p) for p in top] + [(-h, lo + low)]


def pill(x0, x1, q0, q1):
    """A slot with round ends, in pixels of the drawing."""
    return fillet(P((x0, q0), (x1, q0), (x1, q1), (x0, q1)), min(x1 - x0, q1 - q0) * S * .49, 5)


def build(s):
    b = 'body'
    RUST, MOSS = (.088, .040, .011), (.060, .075, .038)
    # ---- the shell: one long black box, its back cut away above and below
    shell = s.plate(b, 'black', P((0, 3.9), (1.9, 2), (23.9, 2), (23.9, 10.6), (14.6, 10.6), (14.6, 9), (1.1, 9), (0, 8.4)), HW, soft=.95, oval=1.05, seg=6, corner=(1.0, 1.1, .2, .1, .1, .1, .8, .7), edge=.07, ends=[P((23.3, 0), (25, 0), (25, 12), (23.3, 12))])
    # the long shoulder that catches the light, and the seam under it
    for y in (1, -1):
        ledge = s.plate(b, 'dark', P((1.4, 3.1), (23.6, 3.1), (23.6, 4.5), (2.2, 4.5)), .14, y=y * HW, soft=.06, corner=.3, edge=.06)
        s.cut(ledge, s.tool(s.plate, pill(13.85, 18.2, 3.15, 4.1), 1, y=y * HW))
        s.box(b, 'ink', X(6.8), X(23.2), y * HW - .03, y * HW + .03, Z(6.12), Z(5.95), edge=0)
    # ---- the frame: grip and lower arm are one bent casting, proud of the shell, with a leg down its front
    arm = s.plate(b, 'dark', P((3.1, 6.2), (23.9, 6.2), (23.9, 11), (21.9, 11), (21.4, 8.85), (8.6, 8.85), (7.9, 9.7), (7.9, 10.2), (3.6, 10.2), (3.1, 9)), HW + .34, soft=.6, seg=5,
                  corner=(3.0, .15, .15, .15, .9, .9, .3, .1, .4, .4), edge=.09)
    for y in (1, -1):
        f = y * (HW + .34)
        s.plate(b, 'steel', P((6.2, 6.35), (23.6, 6.35), (23.6, 6.75), (6.2, 6.75)), .05, y=f, corner=.15, edge=.04)          # its bright upper edge
        for px, pz in ((6.2, 7.7), (22.9, 7.6), (22.9, 10.1)):
            s.lathe(b, 'dark', [(-.1, .5), (.05, .5), (.05, .36), (-.02, .34)], (X(px), f, Z(pz)), (0, y, 0), 18, .03)
            s.screw(b, 'steel', (X(px), f, Z(pz)), (0, y, 0), .31)
        s.stain(RUST, (X(16.5), f, Z(7.5)), (9.5, .9, 1.5), .85, 1.3)
        s.stain(RUST, (X(12), f, Z(8.3)), (3.5, .9, 1.0), .7, 1.6)
    # the black block under the arm: the cell's well goes up through all of it
    box = s.plate(b, 'ink', P((14.3, 8.8), (21.7, 8.8), (21.7, 11), (14.9, 11), (14.3, 10.5)), HW + .05, soft=.3, corner=.15, edge=.06)
    for o in (shell, arm, box):
        s.cut(o, s.tool(s.box, X(14.95), X(21.05), -2.0, 2.0, Z(12), Z(6.3)))
    lip = s.plate(b, 'steel', P((14.5, 10.85), (21.5, 10.85), (21.5, 11.3), (14.5, 11.3)), 2.4, soft=.15, corner=.15, edge=.05)
    s.cut(lip, s.tool(s.box, X(14.95), X(21.05), -2.0, 2.0, Z(12), Z(10)))
    # ---- high on each side: the slot in its raised rim, and the red light in its bezel
    for y in (1, -1):
        rim = s.plate(b, 'dark', pill(13.2, 18.8, 2.72, 4.5), .22, y=y * (HW + .08), soft=.1, edge=.06)
        for o in (rim, shell):
            s.cut(o, s.tool(s.plate, pill(13.85, 18.2, 3.15, 4.1), .9, y=y * (HW + .1)))
        s.plate(b, 'ink', pill(13.7, 18.4, 3.05, 4.2), .05, y=y * (HW - .72), edge=0)
        for i in range(4):
            s.box(b, 'steel', X(14.6 + i * .9), X(14.85 + i * .9), y * (HW - .5) - .12, y * (HW - .5) + .12, Z(4.15), Z(3.1), edge=.03)
        bez = s.plate(b, 'steel', pill(4.0, 7.0, 4.55, 6.15), .2, y=y * (HW + .04), edge=.07)
        s.cut(bez, s.tool(s.plate, pill(4.28, 6.72, 4.83, 5.87), .8, y=y * (HW + .1)))
        s.plate(b, 'lamp', pill(4.25, 6.75, 4.8, 5.9), .8, y=y * (HW - .52), soft=.74, seg=8, edge=0)
        for px, pz in ((2.3, 5.4), (9.4, 5.2), (20.6, 5.2)):
            s.screw(b, 'steel', (X(px), y * (HW - .02), Z(pz)), (0, y, 0), .27)
    # ---- the back: a plate let into it, four screws, louvres
    across(s, b, 'dark', boxy(2.1, Z(8.1), Z(4.3), .5, .5), X(-.16), X(.2), .08)
    for i in range(4):
        across(s, b, 'ink', boxy(1.25, Z(7.35 - i * .72), Z(7.0 - i * .72), .08, .08, .05), X(-.19), X(0), 0)
        across(s, b, 'steel', boxy(1.3, Z(7.0 - i * .72), Z(6.88 - i * .72), .04, .04, .02), X(-.24), X(0), .02)
    for y in (1, -1):
        for q in (4.85, 7.6):
            s.screw(b, 'steel', (X(-.14), y * 1.66, Z(q)), (-1, 0, 0), .24)
    # the light ring that ends the shell
    across(s, b, 'steel', boxy(HW + .42, Z(11.05), Z(1.95), .95, .4), X(23.3), X(24.1), .10)
    # ---- the low handle on top, daylight under it (columns 11 to 18)
    grip = s.plate(b, 'dark', P((5.9, 2.2), (5.9, .1), (20.9, .1), (20.9, 2.2)), 1.0, soft=.65, oval=.7, seg=5, corner=(.05, 2.3, .15, .05), edge=.07)
    s.cut(grip, s.tool(s.plate, fillet(P((10.9, .95), (18.05, .95), (18.05, 1.95), (10.9, 1.95)), .15), 3))
    for y in (1, -1):
        s.pipe(b, 'dark', P((10.6, 1.98), (10.6, .75), (18.4, .75), (18.4, 1.98)), .07, .3, edge=.04)
        s.items[-1][2].location = (0, 0, 0)
        for v in s.items[-1][2].data.vertices:
            v.co.y += y * .98
    for i in range(10):
        s.box(b, 'steel', X(8.6 + i * 1.18), X(9.1 + i * 1.18), -.62, .62, Z(.16), Z(-.03), edge=.03)
    # ---- behind the coil, seen from above (PLSGA0): an olive spine with a silver cross on it, brown clips with silver tops, black boxes outside
    s.plate(b, 'moss', P((21.1, 2.2), (25.9, 2.2), (25.9, 1.7), (24.6, 1.25), (21.1, 1.25)), 1.05, soft=.15, corner=.1, edge=.05)
    s.box(b, 'moss', X(23.6), X(26.1), -.28, .28, Z(1.5), Z(1.02), edge=.06)
    s.box(b, 'silver', X(21.2), X(23.6), -.17, .17, Z(1.4), Z(1.08), edge=.05)
    for i in range(3):
        s.box(b, 'silver', X(21.35 + i * .85), X(21.75 + i * .85), -.82, .82, Z(1.4), Z(1.14), edge=.05)
    for y in (1, -1):
        s.box(b, 'tan', X(21.2), X(23.2), y * 1.62 - .36, y * 1.62 + .36, Z(2.2), Z(1.62), edge=.09)
        for i in range(2):
            s.box(b, 'silver', X(21.45 + i * .95), X(21.95 + i * .95), y * 1.62 - .27, y * 1.62 + .27, Z(1.7), Z(1.52), edge=.05)
        s.box(b, 'ink', X(20.8), X(23.2), y * 2.42 - .36, y * 2.42 + .36, Z(2.7), Z(1.72), edge=.09)
        s.box(b, 'silver', X(21.1), X(22.6), y * 2.42 - .27, y * 2.42 + .27, Z(1.8), Z(1.62), edge=.05)
    # ---- the two necks: black boxes, polished corners, a grey rib on every other row
    for a, c in ((23.9, 26), (41, 43.1)):
        across(s, b, 'ink', boxy(COIL - .75, Z(10), Z(3), .25, .8), X(a) - .1, X(c) + .1, .05)
        for q in (4.05, 6.05, 8.05):
            across(s, b, 'steel', boxy(COIL - .52, Z(q + .72), Z(q), .12, .12, .1), X(a), X(c), .06)
        for y in (1, -1):
            s.box(b, 'silver', X(a), X(c), y * (COIL - .82) - .11, y * (COIL - .82) + .11, Z(3.2), Z(2.93), edge=.05)
    # ---- the coil: eight tan fins, a thin lip at each end, a silver tab over each of the top corners
    lo, hi, cut = Z(10.95), Z(2), .95
    across(s, b, 'ink', boxy(COIL - .85, lo + .7, hi - .8, .6, .7), X(26), X(41), 0)
    across(s, b, 'tan', boxy(COIL - .42, Z(4.2), hi - .34, .8, .1), X(26.2), X(40.8), .05)
    for y in (1, -1):
        s.rod(b, 'moss', (X(26), y * (COIL - .75), Z(5.6)), (X(41), y * (COIL - .75), Z(5.6)), .34, 10, 0)
        s.rod(b, 'moss', (X(26), y * (COIL - .75), Z(9.0)), (X(41), y * (COIL - .75), Z(9.0)), .34, 10, 0)
    for i in range(8):
        a, c = X(25.95 + i * 2), X(27.05 + i * 2) + .32
        across(s, b, 'tan', boxy(COIL, lo, hi, cut, .8, .85), a, c, .13)
        for y in (1, -1):
            m = np.array([y * (COIL - cut / 2), hi - cut / 2])
            d, n = np.array([y, -1.0]) / 2 ** .5, np.array([y, 1.0]) / 2 ** .5
            across(s, b, 'silver', [tuple(m + d * u + n * w) for u, w in ((-.50, -.3), (.50, -.3), (.50, .10), (-.50, .10))], a + .16, c - .16, .08)
    across(s, b, 'tan', boxy(COIL + .1, lo - .05, hi + .06, cut, .8, .85), X(40.72), X(41.1), .06)
    s.stain(MOSS, (X(28.5), 0, Z(7)), (4.5, 6, 9), .62, 1.7)
    s.stain(MOSS, (X(35.5), 0, Z(10.5)), (7, 6, 4), .55, 1.7)
    # ---- the head: a hood with four slots over its rounded top, a spine down the middle, a black gap, a smooth jaw
    lo, hi = Z(11), Z(2)
    across(s, b, 'ink', dome(HEAD - .85, lo + .4, hi - .95), X(43), X(52.5), 0)
    across(s, b, 'dark', dome(HEAD - .02, lo + .02, hi - .02), X(43), X(44.1), .10)
    hood = across(s, b, 'dark', dome(HEAD + .02, Z(7.15), hi, .18), X(44), X(52.6), .10)
    inner = dome(HEAD - .55, Z(8), hi - .6, .1)
    s.cut(hood, across(s, '_', 'ink', inner, X(43.5), X(53.5), 0))
    for i in range(4):
        x0 = 45.1 + i * 1.95
        for y in (1, -1):
            ys = sorted((y * 1.05, y * (HEAD + 2)))
            t = s.box('_', 'ink', X(x0), X(x0 + .92), *ys, Z(5.75), Z(0), edge=0)
            s.cut(hood, t)
            u = s.lathe('_', 'ink', [(1.0, .69), (8, .69)], (X(x0 + .46), 0, Z(5.75)), (0, y, 0), 16, 0)
            s.cut(hood, u)
    for y in (1, -1):
        for i in range(4):
            s.box(b, 'silver', X(44.6 + i * 1.95) - .14, X(44.6 + i * 1.95) + .14, y * .82 - .12, y * .82 + .12, Z(2.05), Z(1.86), edge=.04)
        s.plate(b, 'steel', P((44.6, 8.15), (51.6, 8.15), (51.6, 8.65), (44.6, 8.65)), .16, y=y * (HEAD - .06), corner=.3, edge=.07)
        s.screw(b, 'steel', (X(50.9), y * (HEAD - .03), Z(9.9)), (0, y, 0), .30)
    across(s, b, 'black', boxy(HEAD - .02, lo, Z(8.0), .15, 1.1, 1.0), X(43.6), X(52.6), .10)
    s.stain(RUST, (X(47), 0, Z(10.8)), (5, 6, 1.6), .7, 1.4)
    s.plate(b, 'dark', P((43.6, 1.8), (52.5, 1.8), (52.5, 2.6), (43.6, 2.6)), .6, soft=.12, edge=.06)
    ring = across(s, b, 'steel', dome(HEAD + .12, lo - .02, hi + .08), X(52.1), X(53), .12)
    nose = across(s, b, 'steel', boxy(2.9, Z(6), Z(3), .8, .8, .8), X(52.6), X(54), .12)
    for o in (ring, nose):
        s.cut(o, across(s, '_', 'ink', boxy(2.25, Z(5.6), Z(3.4), .55, .55, .3), X(51), X(55), 0))
    across(s, b, 'ink', boxy(2.3, Z(5.7), Z(3.3), .5, .5, .3), X(51.2), X(51.6), 0)
    for y in (1, -1):
        s.rod(b, 'silver', (X(51.5), y * 1.15, Z(4.5)), (X(53.3), y * 1.15, Z(4.5)), .28, 12, .05)
        s.rod(b, 'blue', (X(52.0), y * 1.15 - .001, Z(4.5)), (X(52.5), y * 1.15, Z(4.5)), .40, 12, .05)
        for q in (3.2, 9.6):
            s.screw(b, 'dark', (X(52.96), y * 2.55 if q < 5 else y * 2.7, Z(q)), (1, 0, 0), .26)
    s.items = [i for i in s.items if i[0] != '_']
    # ---- grip, guard, trigger. Drawn five pixels deep; its back is brought in one so that a hand goes round it
    s.plate(b, 'dark', P((3.4, 8.4), (8.0, 8.4), (7.7, 11), (7.95, 15.95), (5.0, 16), (4.0, 14.2), (3.95, 12), (3.65, 10.4)), 1.42, soft=1.12, oval=1.7, seg=7, corner=(.2, .3, 1.5, .9, .9, .8, 1.5, 1.2), edge=.08, ends=[P((3, 8), (9, 8), (9, 8.9), (3, 8.9))])
    hold = s.over
    for y in (1, -1):
        for i, (q0, q1) in enumerate(((10.9, 14.6), (11.1, 15.0), (11.3, 15.2))):       # the flutes drawn down its side
            s.plate(b, 'rubber', pill(4.75 + i * .95, 5.3 + i * .95, q0, q1), .09, y=y, on=hold, soft=.07, edge=.05)
    s.plate(b, 'rubber', P((4.9, 15.75), (8.05, 15.75), (8.05, 16.15), (5.15, 16.15)), 1.2, soft=.5, oval=.8, seg=4, corner=.25, edge=.06)
    s.pipe(b, 'dark', fillet(P((7.7, 11.55), (8.3, 11.55), (13.2, 11.55), (14.7, 10.5)), .8), .55, .42, edge=.08)
    s.pipe('trigger', 'steel', fillet(P((8.35, 8.7), (8.15, 10.0), (8.7, 11.05)), 1.2, 6), .34, .42, edge=.10)
    # ---- the cell: a black wedge with three round-ended ribs; it goes up into the gun
    s.plate('mag', 'black', P((15.2, 6.7), (20.8, 6.7), (20.8, 14.05), (17.9, 14.05), (15.2, 11.35)), 1.78, soft=.3, corner=(.25, .25, .55, .2, .2), edge=.08)
    for y in (1, -1):
        for x0, q1 in ((15.6, 11.7), (17.2, 13.1), (19.1, 13.6)):
            s.plate('mag', 'steel', pill(x0, x0 + 1.25, 7.5, q1), .17, y=y * 1.77, soft=.1, seg=3, edge=.06)
    s.box('mag', 'ink', X(15.7), X(20.4), -1.25, 1.25, Z(6.8), Z(6.6), edge=.05)
    for x0 in (16.1, 18.6):
        s.box('mag', 'silver', X(x0), X(x0 + 1.4), -.95, .95, Z(6.7), Z(6.42), edge=.08)
    s.plate('mag', 'rubber', P((17.7, 13.85), (20.95, 13.85), (20.95, 14.25), (18.1, 14.25)), 1.9, soft=.12, corner=.15, edge=.06)
    return s


# what shows blue through the slots while it fires (PLSFA0): strips just inside the hood
_ring = [p for p in dome(HEAD - .68, Z(8), Z(2) - .74, n=12) if p[1] > Z(6.6)]
_ring = [(_ring[0][0], Z(6.6))] + _ring + [(_ring[-1][0], Z(6.6))]
GLOW = [[(X(44.6), *a), (X(52), *a), (X(52), *c), (X(44.6), *c)] for a, c in zip(_ring, _ring[1:])]

GUN = Gun(
    name='Plasma', tag='Plasma Rifle', pickup='You got the plasma gun!', build=build, slot=6, order=100, art=art('PLASA0'),
    grips=dict(
        main=Grip(at=(X(5.95), 0, Z(12.7)), up=(.05, 0, 1), ahead=(1, 0, 0), trigger=(X(8.6), 0, Z(10.6)), slip=(-1.5, 1.8)),
        support=Grip(at=(X(33.5), 0, Z(9)), slip=(-1.5, 1.5), **UNDER),
        mag=Grip(at=(X(18.2), 0, Z(11.6)), up=(0, 0, 1), ahead=(1, 0, 0), hand='L', slip=(-2.5, 1.5))),
    life=dict(blood=[((X(48), 2, Z(8)), (9, 5, 6), .16, .3)]),
    muzzle=(X(54), 0, Z(4.5)), extra_glow=GLOW, flash_kind='plasma', likeness=.9,
    loading='magazine', clip=40, well=(X(18), 0, Z(11.3)), mag_top=(X(18), 0, Z(6.6)), mag_bottom=(X(18), 0, Z(14)),
    trigger=((X(8.35), 0, Z(8.7)), 10), modes='auto',
    replaces='PlasmaRifle', give=40, missile='PlasmaBall', tics=3, spread=(.5, .15), kick=(.5, .4), ammo=('Cell',),
    sight=(X(14), 0, Z(-.3)), flash=.75, flash_colour=(80, 110, 255),
    sounds=dict(up='doom:misc/w_pkup'))

SET = Set(title='Vanilla Doom VR Plasma Test 1', prefix='VDPL', guns=[GUN],
          credits='After the plasma rifle of Doom 2 by id Software. The model is new; no picture or sound of the game is in this file.\nDetails were read off MarcelusSK\'s Enhanced classic weapons sprites (ModDB); none of its pictures are in here either.')
