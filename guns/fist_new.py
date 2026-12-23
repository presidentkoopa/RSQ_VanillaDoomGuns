"""Doom 2's fists again, forged (fist_forged/): fist.py's numbers and sounds, new iron, made on the same closed hand.

One solid thing on the fist: rings, the strap over the knuckles with four thorns, the bar in the palm. The bead that floated beside it is gone.
Blood stays on the thorns after a blow and dries; with Berserk they glow. With RSQ Avatar's hands on, all of it sits on the gauntlet's fingers (suited). Mounts on a fist are not built in the kit, so it has none."""
import dataclasses
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fist import GUN as OLD  # noqa: E402

GUN = dataclasses.replace(
    OLD, build=None, forged=os.path.join(HERE, 'fist_forged'), picture=4096, life={}, art='',
    develop=(1.08, 1.32, 1.18),
    wears=dict(body=['iron', 'braze']), marks=[['blood1'], ['blood2'], ['blood3'], ['dry1'], ['dry2'], ['dry3']], hot=['hot'],
    suited=((1.24, 1.2, 1.04), (.25, -3.45, 0)),     # measured on the gauntlet's fingers (renders/2026-12-23)
    keep=(-2.527, 0, -3.982))                        # as it sat in 0.99.3
