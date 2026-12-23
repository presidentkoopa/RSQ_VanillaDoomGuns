"""Doom 2's plasma rifle again, forged (plasma_forged/): plasma.py's hands, numbers and sounds on the new body.

New on it: the front is hollow, and the cage in it goes round while it fires; the coil is open between its rings; the cell is a thing of its own, the charge behind glass, and it sinks as it is used; seven lamps a side
count the last seven shots; a second one for the other hand; a place for every kind of attachment."""
import dataclasses
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from forge2.mounts import Mount  # noqa: E402
from plasma import GUN as OLD  # noqa: E402

_s = importlib.util.spec_from_file_location('plasma_weapon', os.path.join(HERE, 'plasma_forged', 'weapon.py'))
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)

GUN = dataclasses.replace(
    OLD, build=None, forged=os.path.join(HERE, 'plasma_forged'), picture=4096, life={}, art='', twin=True,
    develop=(1.08, 1.32, 1.18),
    wears=dict(body=W.BODY, trigger=['trigger'], spin=['cage', 'tips'], mag=['cell', 'pad', 'contacts', 'heel'] + W.CHARGE),
    spin=((W.X(48), 0, W.BORE), 26),                 # it winds up in a tenth of a second, and runs on for most of one after the trigger is let go
    stack=[[k] for k in W.CHARGE],                   # ten layers of charge, four shots each; the level sinks in the windows
    tube=dict(shells=[['lamp%d' % i] for i in range(1, 8)], step=0, end=W.X(16)),      # seven lamps: one goes out for each of the last seven shots, the front one first
    lit=W.CHARGE + ['lamp%d' % i for i in range(1, 8)] + ['pilot', 'lens'], alive='flow',      # the charge moves in its glass, and stays lit in the dark
    keep=(2.994, 0, 5.597),                          # as it sat in 0.99.3
    mounts=dict({k: Mount(v, size=2) for k, v in W.MOUNTS.items()}, magazine=Mount(W.MAG_MOUNT, size=2, on='mag')))
