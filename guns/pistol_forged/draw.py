"""What was struck into it: the slide and the frame, small, a letter at a time; and the magazine, a number beside each slot. Brass at 9 means nine are in it."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from weapon import MX, ROUNDEL, ROUNDS  # noqa: E402
from forge2.forged.kit.ornament import Board  # noqa: E402


def stamps():
    boxes = {}
    for k, sg in (('slider', 1), ('slidel', -1)):
        b = Board(sorted((sg * -.4, sg * 10.2)), (-1.0, .20), 200)
        if sg > 0:
            b.words('UAC  PROPERTY OF THE MARINES', (sg * 4.9, -.40), cap=.25, into='cut', track=.03)
        else:
            b.words('UAC  MOD. 92  CAL. 9 MM  PHOBOS ARMORY', (sg * 4.9, -.40), cap=.25, into='cut', track=.022)
        b.save(os.path.join(HERE, k))
        boxes[k] = (b.x0, b.x1, b.z0, b.z1)
    b = Board((-9.6, -4.4), (-2.6, -1.3), 200)
    b.words('UAC 0666092', (-7.2, -1.88), cap=.30, into='cut', track=.035)
    b.save(os.path.join(HERE, 'framel'))
    boxes['framel'] = (b.x0, b.x1, b.z0, b.z1)
    for k, sg in (('gripr', 1), ('gripl', -1)):                # the roundel in the grips, where another gun has its maker's: three letters and no more
        x = sg * ROUNDEL[0]
        b = Board((x - .7, x + .7), (ROUNDEL[1] - .7, ROUNDEL[1] + .7), 400)
        b.words('UAC', (x, ROUNDEL[1]), cap=.31, into='cut', track=.03)
        b.save(os.path.join(HERE, k))
        boxes[k] = (b.x0, b.x1, b.z0, b.z1)
    for k, sg in (('magr', 1), ('magl', -1)):
        b = Board(sorted((sg * -7.7, sg * -3.4)), (-12.1, -1.0), 200)
        for i, (y, z) in enumerate(ROUNDS, 1):
            if y * sg < 0:
                b.words(str(i), (sg * (MX(z) + 1.10), z), cap=.25, into='cut')
        b.save(os.path.join(HERE, k))
        boxes[k] = (b.x0, b.x1, b.z0, b.z1)
    json.dump(boxes, open(os.path.join(HERE, 'stamp.json'), 'w'))


stamps()
