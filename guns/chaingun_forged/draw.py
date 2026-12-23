"""What is struck into the brass plate on the lid. It reads for whoever holds the gun: across it, from behind."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from weapon import B  # noqa: E402,F401  (it finds the forge)
from forge2.forged.kit.ornament import Board  # noqa: E402

b = Board((2.8, 8.4), (1.0, 2.8), 240)
for text, x, cap in (('UAC', 7.48, .37), ('PHOBOS', 6.78, .19), ('No.', 5.90, .25), ('0668', 5.32, .33), ('100', 4.36, .36), ('RDS', 3.72, .28)):
    b.words(text, (x, 1.9), cap=cap, into='cut', turn=-90, kind='plain', track=.035)
for x in (6.38, 4.90):
    b.lines([(x, 1.36), (x, 2.44)], .035)
b.save(os.path.join(HERE, 'plate'))
json.dump(dict(plate=(b.x0, b.x1, b.z0, b.z1)), open(os.path.join(HERE, 'stamp.json'), 'w'))
