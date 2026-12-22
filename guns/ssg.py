"""Doom 2's super shotgun, from its own drawings.

Side: SGN2A0, 54 x 14 pixels, 1.6 cm each, read with MarcelusSK's hi-res redraw (twenty times the size). SHT2A0..H0 (held) show two barrels side
by side with a rib between them, and how it is loaded: it breaks open and takes both shells. x = 0 at the trigger, z = 0 between the bores.
"""
import numpy as np

from forge2.gun import Grip, Gun, UNDER
from forge2.smooth import fillet
from forge2.wad import art
from shapes import MOSS, RUST, SOOT, across, boxy, moved, slot

S = 1.6
X = lambda p: (p - 24.0) * S
Z = lambda q: (1.35 - q) * S
P = lambda *a: [(X(p), Z(q)) for p, q in a]
BORE, R = 1.98, 1.9                                 # how far each barrel is from the middle, and its radius
DARKWOOD = (.012, .008, .005)


def build(s):
    b, c = 'body', 'charge'                          # what stays, and what swings
    # ---- the stock: heavy brown wood, scorched along its edges. The wrist is brought a little forward, to where a hand reaches the trigger
    s.plate(b, 'wood', P((.25, 2.25), (14.0, 2.1), (15.0, 3.2), (18.2, 4.35), (20.6, 3.0), (22.2, 1.3), (24.05, 1.05), (24.05, 4.3), (22.2, 5.0), (20.9, 5.6), (19.5, 7.2), (18.3, 10.7), (15.9, 9.85), (14.6, 9.0), (11.5, 9.0),
                         (8.2, 10.6), (1.6, 13.55), (2.0, 9.5), (1.9, 6.0)), 1.4, soft=1.25, oval=2.4, seg=8, ends=[P((23.6, 0), (25, 0), (25, 5), (23.6, 5)), P((-.3, 3.0), (1.3, 3.0), (2.5, 6), (2.8, 9.5), (2.6, 12.8), (.9, 12.8), (1.2, 9.5), (1.0, 6))],
            corner=(.4, 1.0, 1.2, 1.5, 1.5, .8, .1, .1, .8, 1.5, 2, .8, .8, 1.5, 2.0, 3, .5, 3, 3), edge=.05)
    stock = s.over
    s.plate(b, 'black', P((.1, 2.15), (.95, 2.15), (2.0, 5.6), (2.45, 9.4), (2.1, 13.4), (1.4, 13.7), (1.8, 9.5), (1.5, 6.0)), 1.6, soft=1.35, oval=2.4, seg=7, corner=(.2, .1, 2, 2, .2, .3, 2, 2), edge=.06, ends=[P((-1, 3.0), (5, 3.0), (5, 12.8), (-1, 12.8))])
    for q in (4.2, 11.2):
        s.screw(b, 'steel', (X(1.15 if q < 5 else 1.75), 0, Z(q)), (-1, 0, .1), .32)
    for y in (1, -1):
        for i in range(7):                           # chequering
            for j in range(3):
                px, q = 16.5 + i * .36 + j * .55, 8.6 - i * .62 + j * .30
                s.plate(b, 'wood', P((px, q), (px + .22, q - .34), (px + .44, q), (px + .22, q + .34)), .10, y=y, on=stock, soft=.07, edge=.03)
        s.screw(b, 'brass', (X(8), y * (float(stock(X(8), Z(6.2))) - .04), Z(6.2)), (0, y, 0), .42)
        s.stain(DARKWOOD, (X(1.8), y * 1.6, Z(9)), (3.4, 1.6, 9), .8, 1.3)
        s.stain(DARKWOOD, (X(12.6), y * 1.4, Z(8.7)), (7, 1.6, 1.7), .85, 1.3)
        s.stain(DARKWOOD, (X(18.4), y * 1.4, Z(9.6)), (3.4, 1.6, 2.4), .7, 1.4)
        s.stain((.30, .14, .055), (X(8), y * 1.5, Z(3.2)), (14, 1.4, 1.6), .5, 1.2)
        s.stain((.30, .14, .055), (X(16.4), y * 1.5, Z(6.2)), (3, 1.4, 1.8), .55, 1.4)
    # ---- the standing breech, the lever on it, the bottom plate, and the knuckle it turns on
    s.plate(b, 'black', P((23.7, 1.1), (24.3, .1), (25.95, .1), (25.95, 4.4), (23.7, 4.4)), 2.85, soft=.55, seg=4, corner=(.3, .5, .1, .1, .3), edge=.08)
    s.plate(b, 'steel', P((23.0, 1.15), (23.6, .15), (24.6, -.15), (25.9, -.1), (25.9, .35), (24.6, .5)), .6, soft=.3, seg=4, corner=(.3, .4, .5, .2, .2, .4), edge=.07)
    s.lathe(b, 'steel', [(0, .75), (.35, .75), (.5, .5), (.5, 0)], (X(23.4), 0, Z(.75)), (-.35, 0, 1), 18, .05)
    s.plate(b, 'dark', P((21.9, 5.15), (23.4, 4.35), (31.3, 4.25), (31.9, 4.6), (31.6, 5.15)), 2.5, soft=.3, corner=(.1, .4, .3, .4, .3), edge=.08)
    s.box(b, 'bright', X(25.9), X(26.02), -2.6, 2.6, Z(3.9), Z(.35), edge=.03)
    for y in (1, -1):
        s.lathe(b, 'steel', [(0, .5), (.14, .5), (.14, 0)], (X(26.0), y * BORE, 0), (1, 0, 0), 16, .02)       # firing pin plates
        s.lathe(b, 'steel', [(-.7, .78 * S), (.32, .78 * S), (.46, .62 * S), (.46, .32 * S), (.2, .28 * S), (.2, 0)], (X(31.1), y * 2.5, Z(4.6)), (0, y, 0), 28, .05)
        for px, q in ((24.6, 1.5), (24.6, 3.6)):
            s.screw(b, 'steel', (X(px), y * 2.82, Z(q)), (0, y, 0), .32)
        s.stain(MOSS, (X(24.8), y * 2.8, Z(2.6)), (2.4, 1, 2.4), .8, 1.4)
        s.stain(RUST, (X(28), y * 2.5, Z(5)), (8, 1.2, .8), .9, 1.5)
    # ---- what swings: the green lump, two barrels with a rib, the forend
    lump = s.plate(c, 'black', P((26.1, 1.0), (31.0, 1.0), (31.85, 1.7), (31.85, 4.15), (26.1, 4.15)), 2.9, soft=.4, seg=4, corner=(.15, .5, .5, .2, .15), edge=.08)
    for y in (1, -1):
        s.plate(c, 'dark', P((26.6, 1.55), (30.9, 1.55), (31.2, 2.1), (31.2, 3.7), (26.6, 3.7)), .12, y=y * 2.88, corner=.35, edge=.06)
        for px, q in ((27.1, 2.0), (30.7, 3.3)):
            s.screw(c, 'steel', (X(px), y * 2.98, Z(q)), (0, y, 0), .26)
        s.stain(SOOT, (X(28.6), y * 2.9, Z(3.8)), (6, 1, 1.0), .7, 1.6)
        s.cut(lump, s.tool(s.lathe, [(-1, R * .80), (14, R * .80)], (X(26.0), y * BORE, 0), (1, 0, 0), 28))
        tube = s.lathe(c, 'dark', [(0, 0), (0, R + .12), (.9, R + .12), (1.3, R), (44.0, R * .97), (44.6, R * 1.0), (44.85, R * .95), (44.85, R * .76), (44.2, R * .72), (30, R * .70), (30, 0)], (X(26.06), y * BORE, 0), (1, 0, 0), 36, .05)
        s.cut(tube, s.tool(s.lathe, [(-1, 0), (-1, R * .78), (14, R * .74), (14, 0)], (X(26.06), y * BORE, 0), (1, 0, 0), 32))       # a real hole for a shell
        s.lathe(c, 'ink', [(0, R * .73), (0, 0)], (X(26.06) + 40, y * BORE, 0), (1, 0, 0), 24, 0)
        s.stain((.045, .035, .055), (X(53), y * BORE, 0), (4.5, 3, 3), .55, 1.1)             # heat colours at the muzzles
        s.stain(RUST, (X(47), y * BORE * 1.5, Z(2.2)), (6, 2.2, 1.0), .65, 1.6)
    s.plate(c, 'dark', P((26.1, .15), (53.6, .05), (53.6, .7), (26.1, .8)), .62, soft=.12, corner=.1, edge=.06)
    for i in range(26):
        s.box(c, 'steel', X(27.0 + i * 1.02), X(27.35 + i * 1.02), -.42, .42, Z(.13), Z(-.01), edge=.02)
    s.lathe(c, 'brass', [(-.1, .27), (.3, .27), (.5, .16), (.54, 0)], (X(53.2), 0, Z(.05)), (0, 0, 1), 16, .02)
    s.box(c, 'dark', X(32), X(53.6), -.8, .8, Z(2.3), Z(1.2), edge=.05)
    for px in (40.0, 52.2):                                            # bands round both
        across(s, c, 'steel', fillet([(-BORE - R - .16, -R * .5), (-BORE, -R - .16), (BORE, -R - .16), (BORE + R + .16, -R * .5), (BORE + R + .16, R * .5), (BORE, R + .16), (-BORE, R + .16), (-BORE - R - .16, R * .5)], .9), X(px), X(px + .75), .10)
    s.plate(c, 'wood', P((32.1, 2.15), (50.9, 2.15), (50.9, 3.95), (49.0, 5.0), (32.6, 5.0), (32.1, 4.4)), 3.05, soft=1.9, oval=2.4, seg=8, corner=(.3, .4, .5, .9, .5, .3), edge=.05, ends=[P((31, 0), (32.5, 0), (32.5, 6), (31, 6)), P((31, 1), (52, 1), (52, 2.6), (31, 2.6))])
    fore = s.over
    for y in (1, -1):
        s.plate(c, 'wood', P((36, 3.0), (47.5, 3.0), (46.8, 4.2), (36.6, 4.2)), .12, y=y, on=fore, soft=.09, corner=.5, edge=.05)
        s.stain((.30, .14, .055), (X(41), y * 3, Z(2.6)), (15, 1.6, 1.1), .45, 1.3)
        s.stain(DARKWOOD, (X(50), y * 2.8, Z(3.6)), (2.4, 2, 3), .7, 1.4)
        s.stain((.05, .045, .015), (X(41), y * 2.6, Z(4.9)), (16, 2.6, .8), .7, 1.4)
    s.lathe(c, 'steel', [(-.1, .5), (.25, .5), (.4, .3), (.3, 0)], (X(41.5), 0, Z(4.98)), (0, 0, -1), 16, .04)
    # ---- guard and trigger
    s.pipe(b, 'black', fillet(P((21.5, 5.2), (21.8, 6.7), (22.6, 7.8), (24.6, 8.0), (26.2, 7.0), (28.0, 5.9), (28.7, 5.1)), 1.1), .52, .46, edge=.08)
    s.pipe('trigger', 'steel', fillet(P((22.75, 4.9), (22.35, 5.9), (22.8, 7.1)), .8, 6), .34, .42, edge=.09)
    # ---- the two shells: loaded (their brass in the breech), and in the hand
    for y in (1, -1):
        s.lathe('mag', 'brass', [(-.10, 0), (-.10, R * .82), (.10, R * .84), (.3, R * .72), (2.1, R * .72), (2.1, 0)], (X(26.1), y * BORE, 0), (1, 0, 0), 24, .03)
        s.lathe('mag', 'red', [(2.0, 0), (2.0, R * .70), (6.6, R * .70), (7.0, R * .5), (7.0, 0)], (X(26.1), y * BORE, 0), (1, 0, 0), 24, .03)
        s.lathe('mag', 'dark', [(-.14, .34), (-.05, .34), (-.05, 0)], (X(26.1), y * BORE, 0), (1, 0, 0), 14, 0)
        a = (X(26) - 2.0, y * 1.2, 0)
        s.lathe('shell', 'brass', [(0, 0), (0, 1.15), (.22, 1.19), (.42, 1.04), (.6, 1.08), (2.1, 1.08), (2.1, .9)], a, (1, 0, 0), 20, .03)
        s.lathe('shell', 'red', [(2.0, 1.04), (6.6, 1.04), (7.0, .86), (7.0, .4), (6.85, 0)], a, (1, 0, 0), 20, .03)
        s.lathe('shell', 'dark', [(-.02, .3), (.03, .3), (.03, 0)], a, (1, 0, 0), 12, 0)
    return s


GUN = Gun(
    name='Super', tag='Super Shotgun', pickup='You got the super shotgun!', build=build, slot=3, order=400, art=art('SGN2A0'), likeness=.6,
    replaces='SuperShotgun', give=8, use=2, ammo=('Shell',), dice=True, damage=5, pellets=20, scatter=(11.2, 7.1),
    grips=dict(
        main=Grip(at=(X(18.6), 0, Z(6.0)), up=(.65, 0, 1), ahead=(1, 0, 0), trigger=(X(22.8), 0, Z(6.7)), thumb=(.75, 0, -.65), slip=(-1.5, 1.8)),
        support=Grip(at=(X(41), 0, Z(3.5)), slip=(-1.5, 1.5), part='charge', **UNDER),
        mag=Grip(at=(X(26) + 1.2, 0, 0), up=(1, 0, 0), ahead=(0, -.5, .86), hand='L', slip=(-1.5, 1.5), wrap=False)),
    life=dict(blood=[((X(50), 1.5, Z(1)), (12, 6, 5), .34, .7), ((X(4), 0, Z(9)), (7, 4, 8), .22, .1)]),
    muzzle=(X(54.2), 0, 0), port=(X(25.2), 0, 1.5),
    loading='shells', clip=2, shells_at_once=2, well=(X(26), 0, 0), mag_top=(X(26) + 5.0, 0, 0), mag_bottom=(X(26) - 2.0, 0, 0),
    works='break', rack=44, hinge=(X(31.1), 0, Z(4.6)), knob=(X(41), 0, Z(3.6)),
    wrist=dict(main=42), trigger=((X(22.75), 0, Z(4.9)), 12), modes='single', tics=51, spread=(1.1, .5), kick=(4.2, 5.2),
    sight=(X(30), 0, Z(-.15)), flash=1.7, flash_colour=(255, 160, 60), casing=dict(radius=1.08, length=7, neck=1, hull='red'),
    sounds=dict(fire='doom:weapons/sshotf', up='doom:misc/w_pkup'))
