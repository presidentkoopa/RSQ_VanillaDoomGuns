"""What the makers struck into the block under the barrels."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from weapon import X, Z  # noqa: E402
from forge2.forged.kit.ornament import Board  # noqa: E402


def stamps():
    boxes = {}
    for k, sg in (('stampr', 1), ('stampl', -1)):
        xs = sorted((sg * X(26.2), sg * X(31.6)))
        b = Board(xs, (Z(4.0), Z(1.6)), 200)
        w = lambda t, x, z, cap: b.words(t, (sg * X(x), z), cap=cap, into='cut')
        if sg > 0:
            w('2 x 12 GAUGE', 28.9, Z(2.92), .40)
            w('FIRES BOTH', 28.95, Z(3.42), .40)
        else:
            w('UAC DEIMOS YARD', 28.9, Z(2.92), .36)
            w('No. 0667', 29.0, Z(3.42), .36)
        b.save(os.path.join(HERE, k))
        boxes[k] = (b.x0, b.x1, b.z0, b.z1)
    json.dump(boxes, open(os.path.join(HERE, 'stamp.json'), 'w'))


stamps()
