"""The only way a set leaves the workshop.    python -m forge2.ship <built.pk3> <where it goes.pk3> [finished]

It asks the card (forge2/card.py). One line failed or without proof, and nothing is copied. What does go out carries its card inside (CARD.txt), so a pk3 without
one was never graded. `finished` is the last step: his own lines answered too, "he has held it" among them. There is no switch to go round it: only he excuses a line."""
import os
import shutil
import sys
import zipfile


def main(pk3, to, finished=False):
    from . import card
    from .shipped import Shipped
    bad = card.whole()
    if bad:
        raise SystemExit('NOT SHIPPED: %s' % bad)
    s = Shipped(pk3)
    d = card.home(s)
    c = card.grade(s, d, card.known(s, d))
    card.write(s, d, c)
    stop = card.gate(c, finished)
    if stop:
        print('NOT SHIPPED. %d things stand in the way (%s):' % (len(stop), os.path.join(d, 'CARD.md')))
        for i, n, v in stop:
            print('  %-5s %s %s' % (v, i, '' if n == '*' else n))
        return 1
    if os.path.exists(to):
        raise SystemExit('NOT SHIPPED: %s is there already. A new build has a new name' % to)
    shutil.copy(pk3, to)
    with zipfile.ZipFile(to, 'a') as z:
        z.write(os.path.join(d, 'CARD.md'), 'CARD.txt')
    print('Shipped: %s, with its card inside' % to)
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2], 'finished' in sys.argv[3:]))
