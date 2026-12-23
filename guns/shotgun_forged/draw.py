"""What the makers struck into the receiver. (A skull and thirteen notches were on the butt: he took them off, 2026-12-23 00:01: "the noatches and skull can go but the other side i like".)"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from weapon import X, Z  # noqa: E402
from forge2.forged.kit.ornament import Board  # noqa: E402

def stamps():
    """What the makers struck into the receiver, uneven as a hand and a hammer leave it. Small: you find it when you turn the gun over."""
    boxes = {}
    for k, sg in (('stampr', 1), ('stampl', -1)):
        xs = sorted((sg * X(18.2), sg * X(30.6)))
        b = Board(xs, (Z(5.6), Z(1.6)), 170)
        w = lambda t, x, z, cap: b.words(t, (sg * X(x), z), cap=cap, into='cut')
        if sg > 0:
            w('12 GAUGE', 21.6, Z(5.0), .42)
        else:
            w('UAC PHOBOS ARMORY', 25.6, Z(4.62), .40)
            w('No. 0666  12 GA.', 26.6, Z(5.12), .34)
        b.save(os.path.join(HERE, k))
        boxes[k] = (b.x0, b.x1, b.z0, b.z1)
    json.dump(boxes, open(os.path.join(HERE, 'stamp.json'), 'w'))


stamps()
