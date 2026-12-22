"""The Vanilla Doom weapon set.    python -m forge2.gun ../guns/set.py -o out"""
import importlib

from forge2.gun import Set

ALL = ['fist', 'chainsaw', 'pistol', 'shotgun', 'ssg', 'chaingun', 'rocket', 'plasma', 'bfg']
SET = Set(
    title='Vanilla Doom VR', prefix='VDVR', guns=[importlib.import_module(m).GUN for m in ALL], start=True, fingers=1.25, icon='Shotgun', materials='worn',
    credits='''The guns of Doom 2 by id Software, rebuilt in 3D from the game's own drawings. Every gun and its paint is new; no picture or sound of that
game is in this file, and it plays the game's own sounds from your doom2.wad.
Fine details were read off MarcelusSK's "Enhanced classic weapons sprites" (ModDB). None of its pictures are in here.''')
