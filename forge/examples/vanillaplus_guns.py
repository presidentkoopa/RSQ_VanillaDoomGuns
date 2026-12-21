"""Hands for three guns of Vanilla+ (github.com/presidentkoopa/RSQ_VanillaVRPlus_Reloaded), for forge2.fit.

Set VPLUS to a folder its pk3 is unpacked in. No model or picture of the set is kept here.

Sizes: the set draws its guns at Scale 1.35 and its hands 1.34 times this skeleton's size, so one gun model unit is one
centimetre of the hand here.
"""
import glob
import os

from forge2.contract import Grip
from forge2.fit import Gun, handle

M = os.environ['VPLUS'] + '/models/rsvp/plus/'
S = 'Scale 1.3500 1.3500 1.3500'

def skins(folder):
    p = [f for f in glob.glob(M + folder + '/*.png') if 'clear' not in f]
    return {'*': max(p, key=os.path.getsize)}

def pistol_grip(trigger, **more):
    def f(g):
        at, up = handle(g, trigger)
        return dict(main=Grip(at=at, up=up, ahead=(1, 0, 0), trigger=trigger, slip=(-3.0, 1.5)), **more)
    return f

UNDER = dict(up=(1, 0, 0), ahead=(0, -1, 0), hand='L', arm=(-0.74, 0.55, -0.38))          # palm up under the gun, thumb on its left
OVER = dict(up=(-1, 0, 0), ahead=(0, -1, 0), hand='L')          # palm down over the top, thumb back on its left

def guns():
    return [
        Gun('pistolet', 'RSVP_Pistolet', M + 'pistolet/gun.md3', S, hide=('casing', 'mag.001'), skins=skins('pistolet'),
            grips=pistol_grip((23.6, 0, -5.6), slide=Grip(at=(18.2, 0, -1.6), part='slide', **OVER))),
        Gun('m16', 'RSVP_M16', M + 'm16/gun.md3', S, hide=('casing',), skins=skins('m16'),
            grips=pistol_grip((23.3, 0, -5.4), support=Grip(at=(44, 0, 0.2), slip=(-1.5, 1.5), **UNDER))),
        Gun('pumpdoom', 'RSVP_ShotgunPlus', M + 'pumpdoom/gun.md3', S, hide=('shotshl',), skins=skins('pumpdoom'),
            grips=dict(pump=Grip(at=(47, 0, -3.0), part='doomshot.001', slip=(-1.5, 1.5), **UNDER))),
    ]
