"""What is struck into the casting, small, and what is left of the sign the back panel was sawn out of."""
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
        b = Board(sorted((sg * X(9.6), sg * X(21.7))), (Z(8.3), Z(7.2)), 170)
        w = lambda t, x, z, cap: b.words(t, (sg * X(x), z), cap=cap, into='cut')
        if sg > 0:
            w('CELLS ONLY', 18.6, Z(7.55), .42)
            w('40', 18.6, Z(8.02), .36)
        else:
            w('UAC DEIMOS LAB', 13.2, Z(7.55), .42)
            w('No. 0417', 12.0, Z(8.02), .34)
        b.save(os.path.join(HERE, k))
        boxes[k] = (b.x0, b.x1, b.z0, b.z1)
    # seen from behind: right is -y. It hung on a wall and read HANGAR; the saw did not care
    b = Board((-2.4, 2.4), (Z(8.4), Z(4.0)), 170)
    b.words('HANGAR', (.55, Z(6.15)), cap=2.5, into='inlay', turn=90, track=.12, kind='plain')
    b.save(os.path.join(HERE, 'sign'))
    boxes['sign'] = (b.x0, b.x1, b.z0, b.z1)
    json.dump(boxes, open(os.path.join(HERE, 'stamp.json'), 'w'))


stamps()
