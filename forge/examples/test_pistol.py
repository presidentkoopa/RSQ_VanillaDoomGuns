"""A made-up service pistol, only to prove the tool: a slide to rack, a magazine to pull, a trigger, a hammer, and two hands.

Centimetres. x = 0 is the back of the slide, z = 0 the bottom of the slide.
"""
import numpy as np

from forge2.contract import Grip, Hinge, Slide, Weapon
from forge2.grid import CELL, Grid

STEEL, STEEL_LIGHT, STEEL_DARK = (92, 97, 106), (132, 138, 148), (48, 51, 58)
FRAME, FRAME_LIGHT = (62, 64, 70), (84, 87, 94)
WOOD, WOOD_DARK, BRASS = (128, 78, 44), (88, 50, 28), (206, 164, 74)
RAKE = 0.20                 # the grip leans back this much for every cm down


def build():
    g = Grid('pistol', (-5, 21, -2.5, 2.5, -13, 5))
    X, Y, Z = np.ix_(*g.centres())
    leaned = lambda x0, x1, hw, z0, z1: g.lean(g.box(x0, x1, -hw, hw, z0, z1), 0.0, RAKE)
    # ---- the frame: dust cover, trigger guard, grip
    g.put('frame', g.box(1.2, 16.0, -1.15, 1.15, -1.55, 0.0), FRAME)
    g.put('frame', g.box(5.4, 10.3, -0.5, 0.5, -4.6, -1.5) & ~g.box(5.9, 9.75, -1, 1, -4.05, -1.5), FRAME)
    grip = leaned(1.5, 6.0, 1.4, -10.4, -1.2)
    well = leaned(2.2, 5.3, 0.75, -10.6, 0.0)
    g.put('frame', grip & ~well, FRAME)
    panel = leaned(2.2, 5.4, 1.55, -9.6, -2.2) & (np.abs(Y) > 1.15)
    g.put('frame', panel, WOOD)
    check = (np.floor((X + Z) / (2 * CELL)) + np.floor((X - Z) / (2 * CELL))) % 2 == 0
    g.put('frame', panel & check, WOOD_DARK)
    for dz in (-3.0, -8.8):
        g.put('frame', leaned(3.7, 4.1, 1.8, dz - 0.2, dz + 0.2) & (np.abs(Y) > 1.3), BRASS)
    g.cut(well)
    # ---- barrel, inside the slide
    g.put('frame', g.rod(5.0, 18.6, 0, 1.45, 0.72) & ~g.rod(5.0, 19, 0, 1.45, 0.38), STEEL_DARK)
    # ---- the slide: a channel over the barrel, serrated at the back, cut open at the port
    s = g.box(0, 18.4, -1.3, 1.3, 0.0, 2.75) & ~(g.box(0, 18.4, 1.0, 1.4, 2.4, 2.8) | g.box(0, 18.4, -1.4, -1.0, 2.4, 2.8))
    s &= ~(g.box(1.6, 18.6, -0.86, 0.86, -0.1, 2.32))
    s &= ~g.box(8.6, 11.6, -1.4, 0.2, 1.3, 2.9)
    g.put('slide', s, STEEL, keep=True)
    g.put('slide', s & (Z > 2.4), STEEL_LIGHT)
    ribs = s & (X > 0.7) & (X < 4.2) & (np.abs(Y) > 1.12) & (Z < 2.3) & (np.floor(X / (2 * CELL)) % 2 == 0)
    g.cut(ribs)
    g.put('slide', s & (X > 0.7) & (X < 4.2) & (np.abs(Y) > 0.95) & (np.abs(Y) < 1.12) & (Z < 2.3), STEEL_DARK)
    g.put('slide', g.box(16.9, 17.5, -0.2, 0.2, 2.7, 3.3), STEEL_DARK)
    g.put('slide', (g.box(0.6, 1.3, -0.7, 0.7, 2.7, 3.3) & ~g.box(0, 2, -0.18, 0.18, 2.9, 3.4)), STEEL_DARK)
    # ---- the magazine, in the grip
    g.put('magazine', leaned(2.4, 5.1, 0.62, -10.4, -1.0), STEEL)
    g.put('magazine', leaned(2.0, 5.6, 1.05, -11.1, -10.6), STEEL_DARK)
    g.put('magazine', leaned(2.6, 4.8, 0.4, -1.0, -0.6), BRASS)
    # ---- trigger and hammer
    g.put('trigger', g.box(7.1, 7.6, -0.35, 0.35, -3.6, -1.7), STEEL_LIGHT)
    g.put('hammer', g.box(-0.9, -0.1, -0.35, 0.35, 0.2, 1.9), STEEL_DARK)
    down = (-RAKE, 0.0, -1.0)
    return Weapon('test_pistol', 'pistol', g,
                  moves=dict(slide=Slide((-1, 0, 0), 3.4, through=('hammer',), spring=True),
                             magazine=Slide(down, 11.5),
                             trigger=Hinge((0, 1, 0), 14.0, (7.35, 0, -1.6), spring=True),
                             hammer=Hinge((0, 1, 0), -38.0, (0.0, 0, 0.0), through=('slide',), spring=True)),
                  spots=dict(muzzle=(18.6, 0, 1.45), magwell=(1.8, 0, -10.6), eject_port=(10.1, -1.3, 2.2), slide_grab=(2.4, 0, 1.4)),
                  grips=dict(main=Grip(at=(3.75 - 4.6 * RAKE, 0.95, -4.6), up=(RAKE, 0, 1), ahead=(1, 0, 0), trigger=(7.8, 0, -2.7), slip=(-1.5, 1.5)),
                             slide=Grip(at=(2.6, 0, 1.4), up=(-1, 0, 0), ahead=(0, -1, 0), hand='L', part='slide')))
