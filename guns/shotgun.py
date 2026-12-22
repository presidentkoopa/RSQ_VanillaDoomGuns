"""Doom 2's shotgun, from its own drawings.

Side: SHOTA0, 63 x 12 pixels, 1.55 cm each, read with MarcelusSK's hi-res redraw (twenty times the size). SHTGA0 and SHTGC0 (held) show the flat
black receiver, a step in its back, and the round barrel over a round magazine tube. The drawing is its right side: the port is there.
x = 0 at the trigger, z = 0 on the bore.
"""
import numpy as np

from forge2.gun import Grip, Gun, UNDER
from forge2.smooth import fillet
from forge2.wad import art
from shapes import MOSS, RUST, SOOT, across, boxy, moved, slot

S = 1.55
X = lambda p: (p - 19.6) * S
Z = lambda q: (2 - q) * S
P = lambda *a: [(X(p), Z(q)) for p, q in a]
HW = 1.95


def build(s):
    b = 'body'
    # ---- the stock: wood, a black pad, a dark pistol knob under the wrist. The wrist is waisted a little for the thumb
    s.plate(b, 'wood', P((.9, 4.75), (9.6, 3.35), (12.4, 3.7), (14.4, 4.0), (17.4, 2.6), (17.4, 6.1), (16.4, 6.85), (15.5, 8.2), (14.5, 9.15), (12.3, 8.35), (11.9, 8.0), (3.0, 11.5)), 1.5, soft=1.32, oval=2.5, seg=8, ends=[P((17.15, 1), (18, 1), (18, 7), (17.15, 7)), P((.3, 5.2), (1.7, 5.2), (3.6, 10.9), (2.2, 10.9))],
            corner=(.4, 2.0, 2.5, 2.5, .3, .3, 1.2, 1.5, .9, .8, .8, .5), edge=.05)
    stock = s.over
    s.plate(b, 'rubber', P((.15, 4.65), (1.05, 4.7), (1.9, 7.0), (2.65, 9.5), (3.1, 11.45), (2.35, 11.9), (1.6, 8.4), (.9, 6.4)), 1.54, soft=1.32, oval=2.3, seg=7, corner=(.3, .1, .8, .8, .1, .4, 1.0, 1.0), edge=.06, ends=[P((-1, 5.3), (5, 5.3), (5, 11.1), (-1, 11.1))])
    for i in range(5):
        s.box(b, 'black', X(.55 + i * .36), X(.75 + i * .36), -1.45, 1.45, Z(6.15 + i * 1.15), Z(5.85 + i * 1.15), edge=.04, turn=((0, 1, 0), 16))
    for y in (1, -1):
        s.screw(b, 'brass', (X(13.2), y * (float(stock(X(13.2), Z(5.7))) - .05), Z(5.7)), (0, y, 0), .30)
        for i in range(6):                              # chequering where the hand is
            for j in range(3):
                px, q = 13.3 + i * .34 + j * .5, 8.0 - i * .55 + j * .28
                s.plate(b, 'wood', P((px, q), (px + .22, q - .32), (px + .44, q), (px + .22, q + .32)), .10, y=y, on=stock, soft=.07, edge=.03)
        s.stain((.012, .008, .005), (X(3.5), y * 1.7, Z(10.8)), (7, 1.4, 1.8), .75, 1.4)
        s.stain((.012, .008, .005), (X(14.4), y * 1.5, Z(8.4)), (3.2, 1.6, 1.3), .75, 1.2)
        s.stain((.35, .17, .07), (X(9), y * 1.5, Z(4.4)), (12, 1.4, 1.2), .35, 1.0)
    s.lathe(b, 'steel', [(-.1, .42), (.45, .42), (.7, .3), (.7, 0)], (X(6.5), 0, Z(10.0)), (-.3, 0, -1), 16, .04)
    # ---- the receiver: a flat black block, rounded on top, with a step behind
    rec = s.plate(b, 'black', P((17.0, 2.0), (18.0, 1.6), (20.0, .95), (31.05, .95), (31.05, 6.1), (17.2, 6.1), (16.95, 5.6)), HW, soft=.75, oval=.9, seg=6, corner=(.4, .9, .9, .15, .15, .4, .3), edge=.08)
    s.plate(b, 'dark', P((17.6, 5.45), (31.1, 5.45), (31.1, 6.15), (17.6, 6.15)), HW + .05, soft=.2, corner=.15, edge=.07)
    s.plate(b, 'dark', P((30.2, .85), (31.2, .85), (31.2, 6.2), (30.2, 6.2)), HW + .07, soft=.5, seg=3, corner=.15, edge=.07)
    # the port, right side: cut in, the bolt in it, a brass head showing
    s.cut(rec, s.tool(s.plate, slot(P, S, 22.85, 26.1, 1.95, 3.0), 1.2, y=-HW))
    s.plate('bolt', 'bright', P((22.9, 2.0), (26.0, 2.0), (26.0, 2.95), (22.9, 2.95)), .5, y=-HW + 1.0, soft=.15, corner=.1, edge=.05)
    s.box('bolt', 'steel', X(23.3), X(23.8), -HW + .28, -HW + .75, Z(2.75), Z(2.2), edge=.06)
    s.plate(b, 'ink', P((22.6, 1.8), (26.4, 1.8), (26.4, 3.2), (22.6, 3.2)), .1, y=-HW + 1.6, edge=0)
    # the loading port underneath, a steel lifter in it
    s.cut(rec, s.tool(s.box, X(24.2), X(29.9), -1.15, 1.15, Z(7), Z(4.6)))
    s.cut([i[2] for i in s.items if i[1] == 'dark'][0], s.tool(s.box, X(24.2), X(29.9), -1.15, 1.15, Z(7), Z(4.6)))
    s.plate(b, 'steel', P((24.3, 5.0), (29.8, 4.75), (29.8, 4.95), (24.3, 5.25)), 1.05, edge=.04)
    for y in (1, -1):
        for px, q, r in ((18.9, 2.9, .3), (19.6, 4.9, .3), (28.4, 4.6, .32), (21.2, 4.4, .26)):
            s.screw(b, 'steel', (X(px), y * (HW - .02), Z(q)), (0, y, 0), r)
        s.stain(RUST, (X(30), y * HW, Z(5.9)), (3, 1, .7), .85, 1.5)
    # sight: a ramp with a groove, and a brass bead at the muzzle
    r_ = s.plate(b, 'dark', P((21.0, 1.1), (21.0, 0), (22.8, 0), (23.9, .8), (24.2, 1.1)), .85, corner=(.05, .25, .3, .3, .05), edge=.07)
    s.cut(r_, s.tool(s.box, X(20), X(23.2), -.24, .24, Z(.5), Z(-1)))
    for i in range(6):
        s.box(b, 'dark', X(24.6 + i * .95), X(25.1 + i * .95), -.62, .62, Z(1.02), Z(.86), edge=.03)
    # ---- barrel over magazine tube, a clamp round both, the cap
    s.lathe(b, 'black', [(0, 1.02 * S), (49.2, .96 * S), (49.5, .92 * S), (49.5, .66 * S), (44, .64 * S), (44, 0)], (X(31), 0, 0), (1, 0, 0), 30, .05)
    s.box(b, 'black', X(31.2), X(62.3), -.34, .34, Z(1.15), Z(.86), edge=.05)
    s.lathe(b, 'brass', [(-.1, .22), (.22, .22), (.36, .12), (.38, 0)], (X(62.0), 0, Z(.88)), (0, 0, 1), 14, .02)
    s.lathe(b, 'dark', [(0, .98 * S), (37.4, .98 * S), (37.4, 0)], (X(31), 0, Z(4)), (1, 0, 0), 26, .04)
    s.lathe(b, 'steel', [(0, 1.0 * S), (0, 1.08 * S), (1.5, 1.08 * S), (1.9, .9 * S), (1.9, 0)], (X(54.9), 0, Z(4)), (1, 0, 0), 26, .06)
    for i in range(12):
        a = np.radians(i * 30)
        s.box(b, 'black', X(55.0), X(55.8), -.09, .09, 1.05 * S, 1.11 * S, edge=.02)
        moved(s, dz=Z(4), turn=((1, 0, 0), i * 30))
    across(s, b, 'steel', fillet([(-1.72, Z(4.9)), (1.72, Z(4.9)), (1.72, Z(1.0)), (-1.72, Z(1.0))], .8), X(53.2), X(54.3), .10)
    s.stain((.075, .055, .015), (X(61), 0, Z(1.2)), (4, 3, 1.2), .7, 1.4)
    # ---- the pump: a round grip of wood with seven deep rings, a lip at each end to pull and push on. Bare steel behind it: that is how far it goes
    c = 'charge'
    L, n = 12.5 * S, 7
    prof = [(0, 0), (0, 2.62), (.25, 2.82), (1.25, 2.82), (1.6, 2.5)]
    step = (L - 1.6 * 2) / n
    for i in range(n):
        a = 1.6 + i * step
        prof += [(a + .06, 2.12), (a + .44, 2.12), (a + .52, 2.52), (a + .70, 2.66), (a + step - .20, 2.66), (a + step - .02, 2.52)]
    prof += [(L - 1.5, 2.3), (L - 1.25, 2.72), (L - .35, 2.72), (L - .1, 2.5), (L, 1.9), (L, 0)]
    w_ = s.lathe(c, 'wood', prof, (X(37.5), 0, Z(4)), (1, 0, 0), 36, .06)
    s.cut(w_, s.tool(s.lathe, [(-1, 0), (-1, 1.12 * S), (L + 1, 1.12 * S), (L + 1, 0)], (X(37.5), 0, 0), (1, 0, 0), 30))
    for x in (37.15, 50.0):
        s.lathe(c, 'steel', [(0, 1.0 * S), (0, 1.3 * S), (.15, 1.36 * S), (.45, 1.36 * S), (.6, 1.3 * S), (.6, 1.0 * S)], (X(x), 0, Z(4)), (1, 0, 0), 26, .05)
    for y in (1, -1):
        s.box(c, 'bright', X(30.4), X(37.6), y * 1.62 - .1, y * 1.62 + .1, Z(4.45), Z(3.75), edge=.05)
        s.stain((.35, .17, .07), (X(44), y * 2.3, Z(3.4)), (11, 1.6, 1.4), .4, 1.2)
        s.stain((.014, .009, .005), (X(44), y * 1.6, Z(5.6)), (13, 2.2, .8), .7, 1.4)
    s.lathe(b, 'bright', [(0, 0), (0, 1.0 * S), (9.6, 1.0 * S), (9.6, 0)], (X(31.3), 0, Z(4)), (1, 0, 0), 26, 0)
    # ---- guard and trigger
    s.pipe(b, 'black', fillet(P((17.2, 5.9), (17.4, 7.4), (18.3, 8.3), (21.0, 8.2), (22.0, 7.2), (22.2, 5.9)), 1.0), .5, .42, edge=.08)
    s.pipe('trigger', 'steel', fillet(P((18.4, 5.9), (18.05, 6.8), (18.5, 7.75)), .8, 6), .3, .4, edge=.09)
    # ---- a shell: red paper, a brass head
    t = 'shell'
    top, d = np.array([X(28.6), 0, Z(5.5)]), np.array([.88, 0, .475])
    a = top - d * 7
    s.lathe(t, 'brass', [(0, 0), (0, 1.12), (.22, 1.16), (.42, 1.02), (.6, 1.06), (2.1, 1.06), (2.1, .9)], a, d, 20, .03)
    s.lathe(t, 'red', [(2.0, 1.02), (6.6, 1.02), (7.0, .85), (7.0, .4), (6.85, 0)], a, d, 20, .03)
    s.lathe(t, 'dark', [(-.02, .3), (.03, .3), (.03, 0)], a, d, 12, 0)
    # the same shell inside the port: seen for a moment as it slides in
    a = np.array([X(24.9), 0, Z(4.55)])
    s.lathe('mag', 'brass', [(0, 0), (0, 1.0), (.3, .94), (2.1, .94), (2.1, 0)], a, (1, 0, 0), 18, .03)
    s.lathe('mag', 'red', [(2.0, 0), (2.0, .92), (6.4, .92), (6.8, .7), (6.8, 0)], a, (1, 0, 0), 18, .03)
    return s


# ---- what it has been through (forge2/patina.py): where hands go, where it is oiled, where it burns, what it hit
_S = [(X(px), y * (HW + .08), Z(q)) for y in (1, -1) for px, q in ((18.9, 2.9), (19.6, 4.9), (28.4, 4.6), (21.2, 4.4))]
LIFE = dict(
    no_touch=[((X(14.6), 0, Z(5.2)), (7, 5, 5), 1.0), ((X(43.7), 0, Z(4)), (9, 5, 4), .9), ((X(18.6), 0, Z(7)), (3, 3, 3), .9), ((X(28), 0, Z(6)), (5, 2.6, 2.4), .7), ((X(6), 0, Z(4)), (9, 4, 2.5), .5)],
    no_oil=[((X(24.5), -HW, Z(2.5)), (4.5, 2.5, 2.2), 1.0), ((X(34.5), 0, Z(4)), (7, 3, 2.4), 1.0), ((X(27), 0, Z(6.1)), (6, 2, 1.6), .8), ((X(18.6), 0, Z(6.3)), (3.5, 2, 1.6), .7), ((X(53.8), 0, Z(3)), (2, 3, 5), .5)],
    no_soot=[((X(63), 0, 0), (7, 3, 3), 1.0), ((X(25), -HW, Z(2.2)), (4, 1.2, 2.6), .55)],
    no_heat=[((X(63), 0, 0), (-1, 0, 0), 11.0)],
    no_rust=[((X(30.6), 0, Z(5.8)), (3, 4, 2), .7), ((X(54.5), 0, Z(4)), (5, 4, 5), .8), ((X(40), 0, Z(.2)), (16, 3, 1.6), .55), ((X(18), 0, Z(1.6)), (4, 4, 1.8), .5)],
    seeds=_S + [(X(53.7), y * 1.72, Z(2.6)) for y in (1, -1)] + [(X(24.4), -HW - .05, Z(3.0)), (X(30.7), HW + .1, Z(2.4)), (X(30.7), -HW - .1, Z(3.0))],
    blood=[((X(57), .6, Z(1)), (13, 5, 6), .42, .8), ((X(43), 1.5, Z(3)), (9, 5, 6), .16, .4), ((X(2), 0, Z(8)), (6, 4, 7), .28, .15)],
    tallies=[((X(9.6), 1.4, Z(6.6)), 13, 1)],
    dents=34, wood_dents=34, fine=750, cuts=70, gouges=6, rusty=-.05,
    worst=((X(45), 0, Z(0)), (34, 6, 6)))

_t, _d = np.array([X(28.6), 0, Z(5.5)]), np.array([.88, 0, .475])
GUN = Gun(
    name='Shotgun', tag='Shotgun', pickup='You got the shotgun!', build=build, slot=3, order=1300, art=art('SHOTA0'), likeness=.6,
    replaces='Shotgun', give=8, ammo=('Shell',), dice=True, damage=5, pellets=7, scatter=(5.6, 0),
    grips=dict(
        main=Grip(at=(X(14.4), 0, Z(6.3)), up=(.85, 0, 1), ahead=(1, 0, 0), trigger=(X(18.6), 0, Z(7.25)), thumb=(.75, 0, -.65), slip=(-1.5, 1.8)),
        support=Grip(at=(X(43.7), 0, Z(4)), slip=(-1.5, 1.5), part='charge', **UNDER),
        mag=Grip(at=tuple(_t - _d * 3.6), up=tuple(_d), ahead=(0, -1, 0), hand='L', slip=(-1.5, 1.5), wrap=False)),
    muzzle=(X(63), 0, 0), port=(X(24.5), -HW - .2, Z(2.5)),
    loading='shells', clip=7, shells_at_once=2, well=(X(27), 0, Z(6.3)), mag_top=tuple(_t), mag_bottom=tuple(_t - _d * 7),
    works='pump', rack=5.2 * S, bolt=2.6 * S, knob=(X(43.7), 0, Z(4)),
    wrist=dict(main=46), trigger=((X(18.4), 0, Z(5.9)), 12), modes='single', tics=37, spread=(1.1, .5), kick=(2.6, 3.4),
    life=LIFE, sight=(X(22), 0, Z(-.05)), flash=1.25, flash_colour=(255, 160, 60), casing=dict(radius=1.06, length=7, neck=1, hull='red'),
    sounds=dict(fire='doom:weapons/shotgf', up='doom:misc/w_pkup'))
