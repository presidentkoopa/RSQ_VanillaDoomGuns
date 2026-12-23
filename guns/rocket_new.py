"""Doom 2's rocket launcher again, forged (rocket_forged/): rocket.py's hands, numbers and sounds on the new body.

New on it: five rockets seen in an open drum, from behind and through a slot in each chamber; a window on top that says how many are left; a chute from the drum
down to a bore that is open from end to end; a loop at the front to aim through; a second one for the other hand; six places for attachments."""
import dataclasses
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from forge2.mounts import Mount  # noqa: E402
from rocket import GUN as OLD  # noqa: E402

_s = importlib.util.spec_from_file_location('rocket_weapon', os.path.join(HERE, 'rocket_forged', 'weapon.py'))
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)

GUN = dataclasses.replace(
    OLD, build=None, forged=os.path.join(HERE, 'rocket_forged'), picture=4096, life={}, art='', twin=True,
    develop=(1.08, 1.32, 1.18),
    wears=dict(body=['arbor', 'shield', 'leaf', 'receiver', 'liner', 'frame', 'slab', 'sight', 'dots', 'loop', 'jacket', 'patch', 'lugs', 'fore', 'ribs', 'head', 'bands', 'grip', 'pads', 'guard', 'screws'],
               spin=['drum', 'rim', 'sleeve'], trigger=['trigger'], mag=['mtail', 'mnozzle', 'mmotor'], shell=['htail', 'hnozzle', 'hmotor', 'hogive', 'hfuze', 'hwire', 'hseal']),
    reloads=False,                                   # by hand only when he turns it on
    muzzle=(W.MUZZLE, 0, 0), sight=(W.X(14), 0, W.Z(.2)),
    keep=(3.933, 0, 7.597),                          # as it sat in 0.99.3
    mounts={k: Mount(v, size=3 if k in ('muzzle', 'side', 'under') else 2) for k, v in W.MOUNTS.items()})
