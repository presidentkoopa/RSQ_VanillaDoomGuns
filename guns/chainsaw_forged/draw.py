"""What is written on it: on the bar, on the plate, and what a storeman sprayed on the casing. The manual says some wiseguy shipped a load of chainsaws to Mars by mistake."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from weapon import X, Z  # noqa: E402
from forge2.forged.kit.ornament import Board  # noqa: E402


def board(name, p0, p1, q0, q1, sg, write, dots=130):
    """sg 1: read from the right; -1: from the left, so the board runs the other way."""
    b = Board(sorted((sg * X(p0), sg * X(p1))), (Z(q1), Z(q0)), dots)
    write(b, lambda t, p, q, cap, **k: b.words(t, (sg * X(p), Z(q)), cap=cap, **k))
    b.save(os.path.join(HERE, name))
    boxes[name] = (b.x0, b.x1, b.z0, b.z1)


def etched(b, w):
    w('UAC', 40.6, 14.45, .82, into='cut')
    w('TIMBER DIVISION', 33.6, 14.45, .52, into='cut')
    w('16 IN.   3/8   61 DL', 33.4, 18.45, .46, into='cut')


def warned(b, w):
    w('DANGER', 15.25, 13.95, .44, into='cut')
    for i, t in enumerate(('KEEP', 'HANDS OFF', 'THE CHAIN')):
        w(t, 15.25, 14.68 + i * .50, .29, into='cut')
    w('UAC', 15.25, 16.36, .32, into='cut')
    w('No. 0665', 15.35, 16.95, .28, into='cut')


def sprayed(b, w):
    w('SHIPPED IN ERROR', 8.0, 19.6, .52)


boxes = {}
if __name__ == '__main__':
    board('barr', 26, 45, 13.2, 19.6, 1, etched)
    board('barl', 26, 45, 13.2, 19.6, -1, etched)
    board('plate', 13.8, 16.7, 12.9, 17.7, 1, warned, 200)
    board('stenl', 4.0, 12.4, 19.0, 21.7, -1, sprayed)
    json.dump(boxes, open(os.path.join(HERE, 'boards.json'), 'w'))
