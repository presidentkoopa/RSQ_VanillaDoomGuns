"""The Vanilla Doom weapon set.    python -m forge2.gun ../guns/set.py -o out"""
import importlib
import os

from forge2.gun import Set

ALL = ['fist', 'chainsaw', 'pistol', 'shotgun', 'ssg', 'chaingun', 'rocket', 'plasma', 'bfg']
SET = Set(
    title='Vanilla Doom VR', prefix='VDVR', guns=[importlib.import_module(m).GUN for m in ALL], start=True, fingers=1.25, icon='Shotgun', materials='worn',
    effects=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fx'),
    menu=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'menu.json'),
    credits='''The guns of Doom 2 by id Software, rebuilt in 3D from the game's own drawings. Every gun and its paint is new; no picture or sound of that
game is in this file, and it plays the game's own sounds from your doom2.wad.
The effects (Ballistics): pictures and most of the sounds from PresidentKoopa's RS_CombatFX and RS_Ballistics libraries, chosen, put in register and
evened out by fx_make.py; the echoes, and the hits on wood and some of those on metal, were made here.
Fine details were read off MarcelusSK's "Enhanced classic weapons sprites" (ModDB). None of its pictures are in here.''')
