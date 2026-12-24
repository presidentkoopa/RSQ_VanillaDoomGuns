"""The Vanilla Doom weapon set.    python -m forge2.gun examples/vanilla/set.py -o out"""
import importlib
import json
import os

from forge2.gun import Set
from forge2.mounts import Attachment

ALL = [k + '_new' for k in ('fist', 'chainsaw', 'pistol', 'shotgun', 'ssg', 'chaingun', 'rocket', 'plasma', 'bfg')]
HERE = os.path.dirname(os.path.abspath(__file__))


def att(name, tag, place, folder, does, size=2, **k):
    """One of attach/make.py's nine: forged, baked, all its parts one piece."""
    d = os.path.join(HERE, 'attach', folder)
    parts = list(json.load(open(os.path.join(d, 'weapon.json')))['parts'])
    return Attachment(name, tag, place, does=does, size=size, forged=d, wears=dict(body=parts), picture=2048, develop=(1.08, 1.32, 1.18), **k)


ATTACH = [
    att('Holo', 'Holographic Sight', 'top', 'holo', dict(sight=(0, 0, 4.22), spread=.80), glass=dict(at=(1.6, 0, 4.22), half=1.50, tall=1.45, colour=(255, 48, 32))),
    att('RedDot', 'Open Red Dot', 'top', 'kobra', dict(sight=(0, 0, 2.95), spread=.88), glass=dict(at=(2.8, 0, 2.95), half=1.30, tall=1.45, colour=(255, 48, 32))),
    att('PistolDot', 'Pistol Dot', 'top', 'dot', dict(sight=(0, 0, 1.38), spread=.88), size=1, most=1, glass=dict(at=(1.35, 0, 1.38), half=.84, tall=.52, colour=(255, 48, 32))),
    att('LaserBox', 'Laser Box', 'side', 'laser', dict(laser=1, light=1)),
    att('Foregrip', 'Foregrip', 'under', 'grip', dict(kick=.72, spread=.88)),
    att('Suppressor', 'Rifle Suppressor', 'muzzle', 'can', dict(quiet=.85, long=15.4, spread=.85), most=2),
    att('PistolSuppressor', 'Pistol Suppressor', 'muzzle', 'canp', dict(quiet=.85, long=11.4, spread=.88), size=1, most=1),
    att('FlashHider', 'Flash Hider', 'muzzle', 'brake', dict(quiet=.30, long=4.4, kick=.80), size=1, most=2),
    att('SkeletonStock', 'Folding Skeleton Stock', 'stock', 'stock', dict(kick=.60, spread=.88))]

SET = Set(
    attachments=ATTACH,
    title='Vanilla Doom VR', prefix='VDVR', guns=[importlib.import_module(m).GUN for m in ALL], needs=[], plain='the owner cleared Vanilla Doom as it is, 2026-12-22 12:10', fingers=1.25, icon='Shotgun', materials='worn',
    effects=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fx'),
    gauntlets=os.environ.get('F2_GAUNTLETS', ''),      # Vanilla_Doom_VR_0.99.3.pk3, whose avatar hands are used again while the body's own file is not here
    menu=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'menu.json'),
    credits='''The guns of Doom 2 by id Software, rebuilt in 3D from the game's own drawings. Every gun and its paint is new; no picture or sound of that
game is in this file, and it plays the game's own sounds from your doom2.wad.
The effects (Ballistics): pictures and most of the sounds from PresidentKoopa's RS_CombatFX and RS_Ballistics libraries, chosen, put in register and
evened out by fx_make.py; the echoes, and the hits on wood and some of those on metal, were made here.
Fine details were read off MarcelusSK's "Enhanced classic weapons sprites" (ModDB). None of its pictures are in here.
Enemy True Bullets: after NoMoreHitscans by Agent_Ash and jekyllgrim (MIT), by way of RSQ Optimization. Written anew here.''')
