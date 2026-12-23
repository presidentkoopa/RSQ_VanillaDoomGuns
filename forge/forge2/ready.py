"""May any work start? The bridge to the owner's PC, the real doom2.wad, and the mod a set stands on. One of them missing: NO WORK.

The owner, 2026-12-22 14:34: "always use bridge. if not bridge, do not work. if no doom2.wad, do not work, if the weaponset needs a parent mod a la brutal wolf and it is missing, do not work"

    python -m forge2.ready                       says what is there and what is missing
    python -m forge2.ready bridge <answer.out>   records that the bridge answered: the .out file it wrote for a request of today (its last line is EXIT=0)

How to ask the bridge: put a request `<name>.req` in its requests folder (E:\\DOOMWork\\_tools\\claude_bridge_UZDXREMA; forge2/forged/bridge/order.py says how), line 1 `blender`, line 2 `forge_probe.py`, CRLF.
It answers in responses\\<name>.out while its window is open on his PC. No answer: ask him to open it, and wait. Do not go on without it.

forge2.gun, forge2.once, forge2.check and forged.mods.sheet all ask here first. There is no switch to turn it off."""
import os
import sys
import time

HOME = os.environ.get('F2_HOME', os.path.expanduser('~/forge2'))
MARK, HOURS = os.path.join(HOME, 'bridge_answered'), 12


def doom2():
    """'' when the real Doom 2 is there, or what is wrong."""
    f = os.environ.get('F2_IWAD') or os.path.join(HOME, 'doom2.wad')
    if os.path.basename(f).lower() != 'doom2.wad' or not os.path.exists(f):
        return 'no doom2.wad. Put his in %s and `source %s/env.sh` again. Freedoom does not count' % (HOME, HOME)
    b = open(f, 'rb').read()
    if b[:4] != b'IWAD' or b'FREEDOOM' in b or b'MAP30' not in b:
        return '%s is not the real Doom 2' % f
    return ''


def bridge():
    if not os.path.exists(MARK) or time.time() - os.path.getmtime(MARK) > HOURS * 3600:
        return 'the bridge to his PC has not answered in the last %d hours. Ask it (python -m forge2.ready: how), and record the answer' % HOURS
    return ''


def parent(needs):
    """needs: the files a set stands on. [] for none. None: nobody has said, and that stops it too."""
    if needs is None:
        return 'the set does not say what mod it stands on: Set(needs=[<its pk3>]), or needs=[] when it stands on Doom alone'
    lost = [f for f in needs if not os.path.exists(f)]
    return 'the mod it stands on is missing: %s. Ask him for it' % ', '.join(lost) if lost else ''


def missing(needs=()):
    return [w for w in (bridge(), doom2(), parent(needs)) if w]


def stop(needs=()):
    """Called before any work. Ends the program when something is missing."""
    lost = missing(needs)
    if lost:
        raise SystemExit('NO WORK. The owner, 2026-12-22: "if not bridge, do not work. if no doom2.wad, do not work". Tell him in one line what is missing, and wait.\n  - ' + '\n  - '.join(lost))


def answered(out):
    t = open(out, errors='replace').read().strip().splitlines()
    if not t or t[-1].strip() != 'EXIT=0':
        raise SystemExit('that is not a good answer: its last line is %r, not EXIT=0' % (t[-1] if t else ''))
    if time.time() - os.path.getmtime(out) > HOURS * 3600:
        raise SystemExit('that answer is old. Ask again')
    os.makedirs(HOME, exist_ok=True)
    open(MARK, 'w').write('\n'.join(t))
    print('The bridge answered. Good for %d hours.' % HOURS)


if __name__ == '__main__':
    if sys.argv[1:2] == ['bridge']:
        answered(sys.argv[2])
    else:
        lost = missing()
        print('Ready to work.' if not lost else 'NO WORK until these are there:\n  - ' + '\n  - '.join(lost))
        sys.exit(bool(lost))
