# Doom's own guns against a set's, on the same range: how often each fires, what a shot does, how many pellets, how wide they go.
#   python tests/run_doom.py out/set [game.wad ...] [--bullets]      give it a Doom and a Doom 2 (Freedoom's will do). --bullets: True Bullets on
import os
import pickle
import re
import statistics as st
import sys
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from forge2.robot import IWAD, Robot, doom2  # noqa: E402

METER = '''version "4.8"
class F2Meter : Actor
{
	Default { Radius 200; Height 400; Health 1000000; Mass 1000000; +SOLID +SHOOTABLE +NOBLOOD +DONTTHRUST +NOTAUTOAIMED +CANTSEEK }
	override int DamageMobj(Actor i, Actor s, int d, Name m, int f, double a) { Console.Printf("METER %d %d", level.maptime, d); return 0; }
	States { Spawn: TNT1 A -1; Stop; }
}
class F2Mark : BulletPuff replaces BulletPuff
{
	override void PostBeginPlay() { Super.PostBeginPlay(); Console.Printf("MARK %d %.3f %.3f", level.maptime, pos.y, pos.z); }
	Default { VSpeed 0; }
}
'''


def shoot(a):
    iwad, pk3, add, p, cls, near, tics, fly = a
    r = Robot(iwad, [pk3, add])
    r.hand('R', 0, r.gun()), r.hand('L', 0, (-.45, 1.1, -.1, 30, 0, 0))
    r.do(4, 'right ' + cls), r.do(30, 'spawn F2Meter %d' % (200 + near))
    r.press(70, 'attack', tics)
    log = r.run('doom', 80 + tics + 40, console='sv_infiniteammo 1; %s_reload 2; %s_spread 1; %s_begin_test 0; %s_rate 0; %s_tricks 0; %s_switch 1; %s_bullets %d' % ((p,) * 7 + (fly,)))
    hits = [(int(t), int(d)) for t, d in re.findall(r'^METER (\d+) (\d+)', log, re.M)]
    marks = [(int(t), float(y), float(z)) for t, y, z in re.findall(r'^MARK (\d+) (\S+) (\S+)', log, re.M)]
    return hits, marks


def told(hits, marks, near):
    """(tics from shot to shot, shots seen, damage of one hit: mean least most, hits a shot, sideways and up: degrees)"""
    if not hits:
        return None
    by = {}
    for t, d in hits:
        by.setdefault(t, []).append(d)
    ts = sorted(by)
    gaps = [b - a for a, b in zip(ts, ts[1:])]
    one = [d for v in by.values() for d in v]
    out = dict(dev=st.pstdev(one), hits=len(one), tics=st.median(gaps) if gaps else 0, shots=len(ts), mean=st.mean(one), low=min(one), high=max(one), pellets=st.mean(len(v) for v in by.values()))
    m = [x for x in marks if x[0] > ts[0]] or marks             # Doom's first shot goes straight
    if len(m) > 8:
        import math
        out['side'], out['up'] = (math.degrees(math.atan(st.pstdev(x[i] for x in m) / near)) for i in (1, 2))
    return out


if __name__ == '__main__':
    from multiprocessing import get_context
    out, games = os.path.abspath(sys.argv[1]), [a for a in sys.argv[2:] if a[:2] != '--'] or [IWAD]
    made = pickle.load(open(os.path.join(out, 'work', 'made.pkl'), 'rb'))
    add = '/tmp/f2meter.pk3'
    with zipfile.ZipFile(add, 'w') as z:
        z.writestr('zscript.txt', METER)
    P, fails, text = made['prefix'], 0, []
    for iwad in games:
        two = doom2(iwad)
        jobs, names = [], []
        for n, g in made['set']:
            g = dict(g)
            if not g.get('replaces') or (g['replaces'] == 'SuperShotgun' and not two):
                continue
            near = 40 if g['works'] in ('saw', 'fist') else 256
            tics = max(700, g['tics'] * 22)
            names.append((n, near))
            jobs += [(iwad, made['pk3'], add, P.lower(), c, near, tics, '--bullets' in sys.argv) for c in (g['replaces'], '%s_%s' % (P, n))]
        with get_context('spawn').Pool(2) as pool:
            got = pool.map(shoot, jobs, 1)
        text.append('%s (Doom %d)' % (os.path.basename(iwad), 1 + two))
        for i, (n, near) in enumerate(names):
            a, b = (told(*got[2 * i + k], near) for k in (0, 1))
            why = []
            if not a or not b:
                why.append('no hits: %s' % ('Doom\'s' if not a else 'ours'))
            else:
                if abs(a['tics'] - b['tics']) > .5:
                    why.append('rate')
                if a['low'] != b['low'] and a['shots'] > 60 or abs(a['mean'] - b['mean']) > max(.12 * a['mean'], 3 * a['dev'] * (2 / min(a['hits'], b['hits'])) ** .5):
                    why.append('damage')
                if abs(a['pellets'] - b['pellets']) > .35 + .06 * a['pellets']:
                    why.append('hits a shot')
                for k in ('side', 'up') if near > 100 else ():             # (a fist and a saw have nothing to spread)
                    if k in a and k in b and abs(a[k] - b[k]) > .35 + .2 * a[k]:
                        why.append('spread ' + k)
            fails += bool(why)
            say = lambda q: '-' if not q else '%4.1f tics  %5.1f a hit (%d to %d)  %4.1f hits%s' % (q['tics'], q['mean'], q['low'], q['high'], q['pellets'], '  spread %.1f/%.1f' % (q['side'], q['up']) if 'side' in q else '')
            text.append('  %-9s Doom %-62s ours %-62s %s' % (n, say(a), say(b), 'DIFFERENT: ' + ', '.join(why) if why else 'same'))
    print('\n'.join(text))
    print('DOOM %s' % ('%d DIFFERENT' % fails if fails else 'ok'))
    sys.exit(bool(fails))
