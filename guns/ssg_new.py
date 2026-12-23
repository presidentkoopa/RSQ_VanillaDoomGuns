"""Doom 2's super shotgun again, forged (ssg_forged/): ssg.py's hands, numbers and sounds on the new body.

New on it: both barrels open from end to end; a slit over each chamber, red when it is loaded; a thumb piece that is part of the barrels and goes up with them; a second one for the other hand; six
places for attachments (all but the magazine: it has none)."""
import dataclasses
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from forge2.mounts import Mount  # noqa: E402
from ssg import GUN as OLD  # noqa: E402

_s = importlib.util.spec_from_file_location('ssg_weapon', os.path.join(HERE, 'ssg_forged', 'weapon.py'))
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)

GUN = dataclasses.replace(
    OLD, build=None, forged=os.path.join(HERE, 'ssg_forged'), picture=4096, life={}, art='', twin=True,
    develop=(1.08, 1.32, 1.18),
    wears=dict(body=['stock', 'straps', 'butt', 'action', 'face', 'firing', 'discs', 'guard', 'tang', 'screws', 'pivot', 'eye'],
               charge=['barrell', 'barrelr', 'lump', 'iron', 'rib', 'bead', 'underrib', 'bands', 'forend', 'screwsup'], trigger=['trigger'],
               mag=['mbrass1', 'mred1', 'mbrass2', 'mred2'], shell=['hbrass1', 'hred1', 'hbrass2', 'hred2']),
    muzzle=(W.MOUTH, 0, 0), casing=dict(radius=W.SHELL_R, length=W.SHELL_L, neck=1, hull='red'),
    keep=(6.176, 0, 3.867),                          # as it sat in 0.99.3
    mounts={k: Mount(v, size=2, on=on) for k, (v, on) in W.MOUNTS.items() if k != 'stock'})
