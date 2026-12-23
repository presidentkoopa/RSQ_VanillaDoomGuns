"""Doom 2's pistol. The game only ever draws it from behind (PISGA0 to PISGE0): a black slide with a round back, a notch sight, a raised pale plate
in the middle of it, a lever standing out at each side, the bottom of a magazine. id Software photographed a toy of a 9 mm service pistol for it
(id's own archive, shown on tcrf.net), so its side is that kind of gun's: a slide cut open over the barrel. No maker's marks. All in cm.
x = 0 at the trigger, z = 0 on the bore.
"""
import numpy as np

from forge2.gun import OVER, Grip, Gun
from forge2.smooth import fillet
from forge2.wad import art
from shapes import MOSS, RUST, SOOT, boxy, across

HW = 1.55
PALE = (.13, .14, .10)


def build(s):
    b, c = 'body', 'charge'
    # ---- the slide: round shouldered, open over the barrel, serrated behind
    sl = across(s, c, 'black', fillet([(-HW, -1.0), (HW, -1.0), (HW, .75), (.95, 1.55), (-.95, 1.55), (-HW, .75)], .8, 6), -7.4, 13.0, .07)
    s.cut(sl, s.tool(s.box, 1.6, 10.2, -1.12, 1.12, .30, 3))                  # the opening
    s.cut(sl, s.tool(s.box, -8, -1.2, -1.02, 1.02, -2, .45))                  # hollow over the frame
    s.cut(sl, s.tool(s.lathe, [(0, .80), (30, .80)], (-1, 0, 0), (1, 0, 0), 24))
    for y in (1, -1):
        for i in range(9):
            s.cut(sl, s.tool(s.box, -6.7 + i * .42, -6.48 + i * .42, y * (HW + .4), y * (HW - .13), -.85, .85))
        s.box(c, 'ink', 1.6, 10.2, y * 1.13 - .02, y * 1.13 + .02, .28, .75, edge=0)
        # the lever at each side (PISGA0)
        s.lathe(c, 'steel', [(-.2, .42), (.34, .42), (.42, .3), (.42, 0)], (-5.6, y * HW, .15), (0, y, 0), 18, .04)
        s.plate(c, 'steel', [(-5.9, .0), (-4.35, -.28), (-4.25, .05), (-5.7, .48)], .16, y=y * (HW + .28), corner=.12, edge=.05)
        s.lathe(c, 'lamp' if y == 7 else 'red', [(0, .13), (.02, .13), (.02, 0)], (-6.25, y * HW, .55), (0, y, 0), 10, 0)
    # its back: the raised pale plate, the notch sight, the little studs under them
    s.box(c, 'dark', -7.55, -7.3, -1.05, 1.05, -.75, 1.1, edge=.12)
    s.box(c, 'moss', -7.72, -7.4, -.62, .62, -.15, .48, edge=.10)
    s.plate(c, 'black', [(-7.2, 1.45), (-7.0, 2.05), (-5.9, 2.05), (-5.5, 1.45)], .62, corner=(.05, .15, .15, .05), edge=.05)
    s.cut(s.items[-1][2], s.tool(s.box, -8, -5, -.2, .2, 1.72, 3))
    for y in (1, -1):
        s.lathe(c, 'white', [(0, .11), (.02, .11), (.02, 0)], (-7.12, y * .4, 1.86), (-1, 0, .3), 10, 0)
    s.plate(c, 'black', [(11.3, 1.45), (11.7, 2.0), (12.4, 1.95), (12.7, 1.45)], .17, corner=.1, edge=.04)
    s.lathe(c, 'white', [(0, .11), (.02, .11), (.02, 0)], (11.62, 0, 1.84), (-1, 0, .6), 10, 0)
    s.stain(RUST, (12.6, 0, -.4), (1.6, 2.2, .9), .6, 1.7)
    # ---- the barrel, bright where the slide has rubbed it, and the locking block in the opening
    s.lathe(b, 'steel', [(0, .74), (13.6, .74), (14.2, .74), (14.35, .66), (14.35, .47), (6, .45), (6, 0)], (-.6, 0, 0), (1, 0, 0), 26, .04)
    s.plate(b, 'steel', [(-.9, -.8), (2.2, -.8), (2.2, .72), (-.9, .72)], .95, soft=.25, corner=.12, edge=.05)
    s.stain((.05, .04, .06), (13.4, 0, 0), (1.8, 1.4, 1.4), .6, 1.2)
    # ---- the frame: dust cover, guard, a round hammer with a hole in it
    s.plate(b, 'black', [(-7.6, -.95), (12.0, -.95), (12.0, -1.55), (11.4, -2.35), (2.5, -2.45), (1.6, -2.45), (-2.6, -2.7), (-6.6, -2.9), (-8.3, -1.9), (-8.5, -1.35)], HW - .1, soft=.5, seg=5,
            corner=(.3, .1, .4, .5, .3, .3, .3, .8, .5, .2), edge=.06)
    s.rod(b, 'steel', (-.2, 0, -1.95), (11.9, 0, -1.85), .42, 16, .04)
    s.pipe(b, 'black', fillet([(4.4, -2.3), (4.35, -4.4), (3.6, -5.35), (.2, -5.5), (-2.2, -5.35), (-3.1, -5.2)], 1.0), .55, .42, edge=.07)
    s.lathe(b, 'dark', [(-.24, .30), (-.24, .62), (.24, .62), (.24, .30)], (-8.2, 0, -.55), (0, 1, 0), 22, .05)
    s.plate(b, 'dark', [(-8.4, -1.0), (-7.4, -2.2), (-6.8, -2.0), (-7.7, -.8)], .24, corner=.1, edge=.05)
    for y in (1, -1):
        s.plate(b, 'steel', [(-3.6, -1.35), (.4, -1.35), (.8, -1.6), (.5, -1.95), (-1.5, -1.8), (-3.6, -1.75)], .14, y=y * (HW - .02), corner=.12, edge=.05)       # slide catch
        s.lathe(b, 'steel', [(0, .38), (.16, .38), (.24, .28), (.24, 0)], (1.8, y * (HW - .1), -1.65), (0, y, 0), 16, .03)
        s.lathe(b, 'steel', [(-.1, .34), (.12, .34), (.18, .24), (.18, 0)], (-2.6, y * 1.30, -4.0), (0, y, 0), 16, .03)
    # ---- the grip: chequered black panels with a bright screw each, worn to brown where the palm goes
    s.plate(b, 'black', [(-7.3, -2.6), (-2.3, -2.6), (-2.75, -5.6), (-3.7, -11.6), (-8.5, -11.9), (-8.6, -10.6), (-7.5, -6.2), (-7.2, -4.4)], 1.36, soft=1.0, oval=1.25, seg=7, corner=(.4, .2, .9, .6, .6, .9, 2, 1.4), edge=.06, ends=[[(-9, -3.0), (-1, -3.0), (-1, -2), (-9, -2)]])
    hold = s.over
    well = [(-6.4, -1.0), (-3.6, -1.0), (-4.55, -12.4), (-7.75, -12.4)]
    s.cut(s.items[-1][2], s.tool(s.plate, well, .98))
    s.plate(b, 'ink', [(p[0] + .05 * (1 if p[0] < -5 else -1), p[1] + (.5 if p[1] < -9 else 0)) for p in well], .03, y=1.0, edge=0)
    s.plate(b, 'ink', [(p[0] + .05 * (1 if p[0] < -5 else -1), p[1] + (.5 if p[1] < -9 else 0)) for p in well], .03, y=-1.0, edge=0)
    for y in (1, -1):
        s.plate(b, 'polymer', [(-6.6, -3.6), (-3.5, -3.6), (-3.55, -6.2), (-4.5, -10.8), (-7.9, -10.9), (-7.0, -6.6)], .20, y=y, on=hold, soft=.16, oval=.35, seg=4, corner=(.5, .4, .7, .5, .6, 1.4), edge=.05)
        for i in range(9):
            for j in range(4):
                z = -4.9 - i * .62
                x = -6.25 + j * .72 + (i % 2) * .36 - (-z - 4.9) * .21
                s.plate(b, 'polymer', [(x, z), (x + .27, z + .27), (x + .54, z), (x + .27, z - .27)], .27, y=y, on=hold, soft=.07, edge=.03)
        for x, z in ((-5.1, -4.2), (-6.2, -10.2)):
            s.screw(b, 'steel', (x, y * (float(hold(x, z)) + .16), z), (0, y, 0), .27)
        s.stain((.035, .022, .012), (-6.6, y * 1.4, -8), (1.7, .7, 3), .6, 1.5)
        s.stain(MOSS, (2, y * HW, .2), (4, .7, .8), .35, 1.8)
    s.pipe('trigger', 'steel', fillet([(-.35, -2.3), (-.72, -3.5), (-.1, -4.75)], 1.0, 6), .30, .36, edge=.08)
    # ---- the magazine
    s.plate('mag', 'steel', [(-6.25, -1.9), (-3.75, -1.7), (-4.5, -12.0), (-7.65, -12.0)], .86, soft=.2, corner=.2, edge=.05)
    s.plate('mag', 'black', [(-8.75, -11.9), (-3.6, -11.75), (-3.55, -12.35), (-8.7, -12.65)], 1.22, soft=.25, corner=.18, edge=.07)
    for y in (1, -1):
        for i in range(6):
            s.lathe('mag', 'brass', [(0, .15), (.02, .15), (.02, 0)], (-5.35 - i * .26, y * .86, -4 - i * 1.25), (0, y, 0), 10, 0)
    s.lathe('mag', 'brass', [(0, .45), (.2, .45), (.25, .40), (.35, .45), (1.9, .45)], (-6.1, 0, -1.45), (1, 0, .06), 16, .02)
    s.lathe('mag', 'brass', [(1.9, .44), (2.4, .34), (2.75, .12), (2.8, 0)], (-6.1, 0, -1.45), (1, 0, .06), 14, .02)
    return s


GUN = Gun(
    name='Pistol', tag='Pistol', pickup='', build=build, slot=2, order=1900, art=art('PISGA0', box=(12, 0, 46, 30)), likeness=.45,
    replaces='Pistol', give=20, ammo=('Clip',), dice=True, damage=5, scatter=(5.6, 0),
    grips=dict(
        main=Grip(at=(-5.3, 0, -6.6), up=(.2, 0, 1), ahead=(1, 0, 0), trigger=(0, 0, -3.7), slip=(-1.0, 1.4)),
        mag=Grip(at=(-5.7, 0, -8.6), up=(.22, 0, .97), ahead=(1, 0, 0), hand='L', slip=(-2.5, 2.0)),
        slide=Grip(at=(-3.4, 0, .3), slip=(-1.5, 1.5), part='charge', **OVER)),
    life=dict(blood=[((12, .8, .6), (6, 4, 4), .16, .3)], no_rust=[((12.6, 0, -.8), (2, 2.2, 1), .5)], cuts=110, fine=1100),
    muzzle=(13.9, 0, 0), port=(3.4, -.6, .9),
    loading='magazine', clip=14, well=(-6.15, 0, -12.2), mag_top=(-5.0, 0, -1.5), mag_bottom=(-6.15, 0, -12.2),
    twin=True, pair=True, trick='twirl', works='slide', rack=4.4, knob=(-5.2, 0, .6), trigger=((-.35, 0, -2.3), 14), modes='single', tics=14, spread=(1.0, .5), kick=(1.0, 4.0),
    sight=(-6.4, 0, 1.95), flash=.6, flash_colour=(255, 165, 60), casing=dict(radius=.46, length=1.9, neck=1),
    sounds=dict(fire='doom:weapons/pistol', up='doom:misc/w_pkup'))
