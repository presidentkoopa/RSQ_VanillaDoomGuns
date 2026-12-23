"""What is painted on it: BFG on the right shoulder, as BFGGA0 has it, and what a man should know before he stands anywhere near it.    python draw.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from weapon import WING, X, Z  # noqa: E402
from forge2.forged.kit.ornament import Board  # noqa: E402


def paint():
    boxes = {}
    b = Board((X(5.0), X(12.0)), (-WING, -4.9), 180)                       # seen from above, read from behind
    b.words('BFG', (X(8.6), -6.33), cap=.92, into='inlay', kind='LiberationSans-Bold.ttf', turn=-90)
    boxes['shoulder'] = b
    for k, sg in (('right', 1), ('left', -1)):                             # the left one's board runs the other way (on_board)
        b = Board(sorted((sg * X(20.0), sg * X(37.4))), (Z(26.4), Z(18.6)), 110)
        w = lambda t, p, q, cap: b.words(t, (sg * X(p), Z(q)), cap=cap, into='inlay', kind='LiberationSans-Bold.ttf')
        if sg > 0:
            w('40', 23.1, 20.55, .95), w('CELLS', 23.1, 21.45, .42), w('A SHOT', 23.1, 22.05, .42)
        else:
            w('UAC', 30.6, 21.35, 1.15), w('DEIMOS', 30.6, 22.5, .46)
        for i, t in enumerate(('KEEP', 'CLEAR', 'OF BORE')):
            w(t, 35.15 if sg > 0 else 35.1, 22.7 + i * .62, .44)
        boxes[k] = b
    b = Board(sorted((-X(28.2), -X(32.6))), (Z(26.2), Z(25.15)), 170)       # struck, not painted: the maker's line and its number, low on the left
    b.words('UAC  No. 9000', (-X(30.4), Z(25.68)), cap=.46, into='cut', kind='LiberationSans-Bold.ttf')
    boxes['stamp'] = b
    for k, b in boxes.items():
        b.save(os.path.join(HERE, 'paint_' + k))
    json.dump({k: (b.x0, b.x1, b.z0, b.z1) for k, b in boxes.items()}, open(os.path.join(HERE, 'paint.json'), 'w'))


paint()
