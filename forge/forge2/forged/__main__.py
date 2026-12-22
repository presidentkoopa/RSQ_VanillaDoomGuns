import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) == 3 and sys.argv[1] == 'new':
    to = os.path.abspath(sys.argv[2])
    if os.path.exists(to):
        sys.exit(to + ' is already there')
    shutil.copytree(os.path.join(HERE, '..', '..', 'examples', 'castlevania', 'dagger'), to, ignore=shutil.ignore_patterns('*.npz', '*.npy', '__pycache__'))
    print('A weapon to make, in %s. It is the Castlevania dagger until you change design.py. README: %s' % (to, os.path.join(HERE, 'README.md')))
else:
    sys.exit(__import__('forge2.forged').forged.__doc__)
