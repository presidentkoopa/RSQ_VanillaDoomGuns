"""Doom 2's pistol again, forged (pistol_forged/), as the 92FS it is: pistol.py's hands, numbers and sounds on the new body.

New on it: every lever is a part the kit moves (hammer, slide stop, magazine button, safety); a window in the chamber with the round behind it; a magazine with a numbered slot for each
round; a place for every kind of attachment."""
import dataclasses
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from forge2.mounts import Mount  # noqa: E402
from pistol import GUN as OLD  # noqa: E402

_s = importlib.util.spec_from_file_location('pistol_weapon', os.path.join(HERE, 'pistol_forged', 'weapon.py'))
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)

GUN = dataclasses.replace(
    OLD, build=None, forged=os.path.join(HERE, 'pistol_forged'), picture=4096, life={}, art='', twin=True, pair=True, trick='twirl',
    develop=(1.08, 1.32, 1.18),
    wears=dict(body=['frame', 'barrel', 'rod', 'spring', 'bar', 'takedown', 'gripl', 'gripr', 'glue', 'screws', 'oddscrew', 'loop'], charge=['slide', 'reddots', 'extractor', 'loaded', 'sights', 'dots'],
               trigger=['trigger'], mag=['magazine', 'base'] + ['%s%d' % (k, i) for i in range(1, W.N + 1) for k in ('brass', 'lead')]),
    levers=dict(hammer=(['hammer'], W.HAMMER, W.FALL), stop=(['stop'], W.STOP, W.LIFT), button=(['button'], W.PUSH)),       # modelled cocked, down, out
    safety=(['safety'], W.SAFE, W.TURN),                              # modelled off: it fires
    stack=[['brass%d' % i, 'lead%d' % i] for i in range(1, W.N + 1)],       # its rounds: gone from the bottom slot up as they are fired
    tube=dict(shells=[['cbrass', 'clead']], step=1.0, end=8.0),       # the round in the chamber: there while the magazine has one behind it
    muzzle=(W.MUZZLE, 0, 0), sight=(-6.3, 0, 1.60), port=(.3, -.35, 1.0), casing=dict(radius=W.CASE, length=W.CASE_L, neck=1),
    keep=(3.142, 0, 3.042),                          # as it sat in 0.99.3
    mounts={k: Mount(at, size=1, on=on) for k, (at, on) in W.MOUNTS.items() if k != 'stock'})
