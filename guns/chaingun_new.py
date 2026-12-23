"""Doom 2's chaingun again, forged (chaingun_forged/): chaingun.py's hands, numbers and sounds on the new body.

New on it: the last eight rounds lie across the top and go one by one; the motor turns behind its slots under his eye; six open barrels, one of them newer than the rest;
a second one for the other hand; a place for every kind of attachment."""
import dataclasses
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from forge2.gun import Grip  # noqa: E402,F401
from forge2.mounts import Mount  # noqa: E402
from chaingun import GUN as OLD  # noqa: E402

_s = importlib.util.spec_from_file_location('chaingun_weapon', os.path.join(HERE, 'chaingun_forged', 'weapon.py'))
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)

GUN = dataclasses.replace(
    OLD, build=None, forged=os.path.join(HERE, 'chaingun_forged'), picture=4096, life={}, art='', twin=True,
    develop=(1.08, 1.32, 1.18),
    wears=dict(body=['wedge', 'backplate', 'housing', 'sheets', 'box', 'louvres', 'tray', 'bridge', 'frame', 'port', 'drum', 'bead', 'drumbolts', 'grip', 'scales', 'guard', 'handle', 'sleeve', 'cables', 'tape', 'glands',
                     'nameplate', 'patch', 'rivets', 'screws', 'brasses'],
               spin=['armature', 'axle', 'bolts', 'rods', 'studs', 'disc1', 'disc2', 'disc3', 'barrel1', 'barrel2', 'barrel3', 'barrel4', 'barrel5', 'oddbarrel'],
               trigger=['trigger'], mag=['ammobox'] + W.IN_MAG),
    stack=[['m%s%d' % (q, k) for q in ('case', 'ball', 'link')] for k in W.M],      # the six at the top of the box: none left, none seen
    tube=dict(shells=[list(q) for q in W.ROUNDS], step=0, end=23.4),      # not a tube: the belt across the top. What is gone is a point inside the steel ahead of it
    keep=(3.003, 0, 6.02),                           # as it sat in 0.99.3
    mounts={k: Mount(v, size=2, on='mag' if k == 'magazine' else 'body') for k, v in W.MOUNTS.items()})
