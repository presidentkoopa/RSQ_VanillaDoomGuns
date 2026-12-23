"""The whole set in ONE launch of the game.    python -m forge2.once <out> [compile]

The owner, 2026-12-22 12:46: "one check per game / mod batched at the end. godmode, spawn in whatever you need." So: godmode, every gun and all the ammo, and each gun in turn is
taken out, shot and reloaded with the button. It says what the game complained of, which gun did not come out, and leaves one sheet of pictures: <out>/once.png. LOOK at it. It never stops at the first fault: it flags them all, and you go from there.
    compile   for a milestone: does the game load it, its scripts and models read? Nothing is played, no pictures. A few seconds.
`python -m forge2.check` plays every gun a dozen times over. That is for a finished set, once, and never while he waits."""
import os
import pickle
import re
import sys

from .check import AWAY, IWAD, at_gun, plain
from . import ready
from .robot import Robot, sheet

EACH = 100                                                    # tics a gun


def faults(log):
    return sorted({l.strip() for l in log.splitlines() if re.search(r'script error|VM execution|unknown class|not found|fatal|invalid|bad syntax', l, re.I)})


def compiles(out):
    made = pickle.load(open(os.path.join(out, 'work', 'made.pkl'), 'rb'))
    ready.stop(made.get('needs'))
    r = Robot(IWAD, [*made.get('needs', []), made['pk3']])
    log = r.run('compile', 12, secs=120)
    wrong = r.stopped + faults(log) + ([] if 'MAP' in log or r.stopped else ['it never reached the level'])
    for w in wrong:
        print('  the game says: ' + w)
    print('DOES NOT COMPILE' if wrong else 'Compiles and loads: %s' % made['title'])
    return bool(wrong)


def main(out):
    made = pickle.load(open(os.path.join(out, 'work', 'made.pkl'), 'rb'))
    ready.stop(made.get('needs'))
    r = Robot(IWAD, [*made.get('needs', []), made['pk3']])
    r.always = plain(made)
    hold, side = r.gun(), r.gun(dx=-.02, dy=.12, dz=.1, yaw=72)
    r.hand('L', 0, at_gun(AWAY)), r.hand('R', 0, hold)
    for a in sorted({a for _, g in made['set'] for a in g['ammo']}):
        r.do(10, 'give %s 200' % a)
    pick = []
    for i, (n, _) in enumerate(made['set']):
        t = 20 + i * EACH
        r.do(t, 'right %s_%s' % (made['prefix'], n))
        r.do(t + 22, 'say %s' % n)
        r.hand('R', t + 24, hold, 1), r.hand('R', t + 28, hold, 0)
        r.press(t + 44, 'reload')
        r.hand('R', t + 76, hold), r.hand('R', t + 80, side), r.hand('R', t + 94, side), r.hand('R', t + 98, hold)
        pick += [t + 23, t + 26, t + 60, t + 90]
    log, frames = r.run('once', 24 + EACH * len(made['set']), pictures=480, console='%s_begin_test 2' % made['prefix'].lower(), secs=600)
    wrong = r.stopped + faults(log)
    frames = [frames[i] for i in pick if i < len(frames)]
    pic = os.path.join(out, 'once.png')
    sheet(frames, pic, cols=4)
    lost = [n for n, _ in made['set'] if not re.search(r'\b%s\b' % n, log)]
    for w in wrong:
        print('  the game says: ' + w)
    for n in lost:
        print('  never came out: ' + n)
    print('%s: %d guns, one launch. LOOK: %s' % ('SOMETHING IS WRONG' if wrong or lost or len(frames) < len(pick) else 'Loads and plays', len(made['set']), pic))
    return bool(wrong or lost or len(frames) < len(pick))


if __name__ == '__main__':
    sys.exit(compiles(sys.argv[1]) if 'compile' in sys.argv[2:] else main(sys.argv[1]))
