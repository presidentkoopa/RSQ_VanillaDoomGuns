"""Doom 2's chainsaw again, forged (chainsaw_forged/): chainsaw.py's hands, numbers and sounds on the new body.

New on it: the bar runs into the engine, sixty-one real links go round it, the cord is a rope with a T handle that comes out as far as it is yanked; a second saw for the other hand; four places for attachments."""
import dataclasses
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from forge2.mounts import Mount  # noqa: E402
from chainsaw import GUN as OLD  # noqa: E402

_s = importlib.util.spec_from_file_location('chainsaw_weapon', os.path.join(HERE, 'chainsaw_forged', 'weapon.py'))
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)

GUN = dataclasses.replace(
    OLD, build=None, forged=os.path.join(HERE, 'chainsaw_forged'), picture=4096, life={}, art='', twin=True,
    develop=(1.08, 1.32, 1.18),
    wears=dict(body=['casing', 'trim', 'filter', 'starter', 'eye', 'crank', 'engine', 'clutch', 'stripe', 'nuts', 'muffler', 'gauze', 'dogs', 'bar', 'rivets', 'handle', 'hoop', 'sleeve', 'splint', 'clamps', 'strap',
                     'fuelcap', 'oilcap', 'tether', 'plug', 'lead', 'plate', 'screws', 'odd', 'pins'],
               charge=['pull', 'cord'], trigger=['trigger'], spin=W.ALL),
    chain=dict(path=W.LOOP, pitch=W.PITCH), knob=W.KNOB,
    keep=(1.618, 0, -15.702),                        # as it sat in 0.99.3
    mounts={})      # W.MOUNTS has four places: the kit carries nothing on a saw yet
