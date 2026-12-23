"""Doom 2's shotgun again, forged (shotgun_forged/): shotgun.py's hands, numbers and sounds on the new body.

New on it: seven windows in the tube, a shell in each; the empty rides back on the bolt and leaves by the side port; a second one for the other hand; a place for every kind of attachment."""
import dataclasses
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from forge2.gun import Grip  # noqa: E402
from forge2.mounts import Mount  # noqa: E402
from shotgun import GUN as OLD  # noqa: E402

_s = importlib.util.spec_from_file_location('shotgun_weapon', os.path.join(HERE, 'shotgun_forged', 'weapon.py'))
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)

GUN = dataclasses.replace(
    OLD, build=None, forged=os.path.join(HERE, 'shotgun_forged'), picture=4096, life={}, art='', twin=True,
    develop=(1.08, 1.32, 1.18),
    wears=dict(body=['stock', 'patch', 'pad', 'receiver', 'guard', 'barrel', 'bead', 'tube', 'clamp', 'lifter', 'screws', 'pins'], charge=['pump', 'bars'], bolt=['bolt'], trigger=['trigger'],
               mag=['mbrass', 'mred'], shell=['hbrass', 'hred'], hull=['sbrass', 'shull']),
    tube=dict(shells=[list(q) for q in W.SHELLS], follower=['follower'], spring=['spring'], step=W.PITCH, end=W.TUBE_END + 1.85),
    bolt=W.RACK, port=(7.4, -.2, 0), muzzle=(W.MUZZLE, 0, 0), sight=(W.X(22), 0, W.Z(.10)),
    keep=(5.508, 0, 2.375),                          # as it sat in 0.99.3
    mounts={k: Mount(v, size=2) for k, v in W.MOUNTS.items() if k != 'stock'})
