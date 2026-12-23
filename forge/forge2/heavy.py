"""Heavy jobs take turns on this machine (two cores, 8 GB; two big sculpts at once and both are killed).    python -m forge2.heavy <command...>
Waits its turn, then runs the command. Two lanes: the big one for what fills the memory (weapon.py at full quality, kit.low, a script that does several), the small one for kit.detail and studio.py."""
import fcntl
import subprocess
import sys
import time

if __name__ == '__main__':
    t, what = time.time(), ' '.join(sys.argv[1:])
    small = ('kit.detail' in what or 'studio.py' in what) and not any(k in what for k in ('weapon.py', 'kit.low', '.sh', 'run.py'))
    with open('/tmp/f2_heavy%s.lock' % ('_small' if small else ''), 'w') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        if time.time() - t > 5:
            print('waited %d s for its turn' % (time.time() - t), flush=True)
        sys.exit(subprocess.call(['nice'] + sys.argv[1:]))
