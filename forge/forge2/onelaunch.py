"""The whole set in ONE launch, with every little test of the long check played one after another inside it (the owner, 2026-12-22: "godmode, spawn in whatever you
need", "done once at the end"). And one more launch, left-handed, because rule 19 asks for one.

The tests are forge2/check.py's own. Each runs in a thread that thinks it has a robot to itself; what it asks for is written down, all of it is played in one go,
and each is handed its own piece of the log.    run(shipped, folder) -> {(gun, test): (rows, log)}, frames"""
import os
import re
import threading

from . import check
from .robot import IWAD, Robot, sheet

GAP, FIRST, EVERY = 30, 40, 5


class Asked(Robot):
    """Stands where a Robot stands in a test: takes the orders and waits."""
    book = None

    def run(self, name, tics, pictures=0, console='', every=1, secs=280, start='', sound=False):
        self.stopped = []
        me = dict(robot=self, name=name, tics=tics, console=self.always + console, done=threading.Event(), log='')
        Asked.book.take(me)
        me['done'].wait()
        return me['log']


class Book:
    def __init__(self, jobs):
        self.jobs, self.cond, self.out, self.active, self.pages = jobs, threading.Condition(), {}, 0, []

    def take(self, me):
        with self.cond:
            me['key'] = threading.current_thread().name
            self.pages.append(me)
            self.active -= 1
            self.cond.notify_all()

    def start(self, key, fn):
        def go():
            try:
                self.out[key] = fn()
            except Exception as e:
                self.out[key] = [(False, '%s could not be played: %s: %s' % (key, type(e).__name__, e))], ''
            with self.cond:
                self.active -= 1
                self.cond.notify_all()
        with self.cond:
            self.active += 1
        t = threading.Thread(target=go, name=key, daemon=True)
        t.start()
        return t

    def settle(self):
        with self.cond:
            self.cond.wait_for(lambda: self.active == 0)


# ================================================================ tests the long check does not have
def easy(made, n, g, fit):
    """Point it down and pull: it reloads. As he plays it: his settings, reload by hand on."""
    if g['loading'] == 'belt' or g['works'] in ('saw', 'fist'):
        return None
    p = check.Play(made, n, g, fit)
    t = 44
    for _ in range(2 if g['works'] == 'pump' else 1):
        p.shoot(t)
        t += g['tics'] + 12
        if g['works'] == 'pump':
            G = p.r.gun
            p.r.hand('R', t, G()), p.r.hand('R', t + 4, G(dy=-.25)), p.r.hand('R', t + 8, G())
            t += 40
    p.say(t, 'fired')
    t += 2
    p.r.hand('R', t, p.r.gun()), p.r.hand('R', t + 8, p.r.gun(pitch=-50)), p.r.hand('R', t + 10, p.r.gun(pitch=-50), 1), p.r.hand('R', t + 13, p.r.gun(pitch=-50), 0)
    p.r.hand('R', t + 24, p.r.gun())
    e = t + 80 + (14 * g['clip'] if g['loading'] == 'shells' else 0)
    p.say(e, 'after')
    log = p.r.run('easy', e + 2)
    s = check.states(log)
    if 'after' not in s or 'fired' not in s:
        return [(False, 'pointing it down could be played')], log
    k = lambda x: x['rounds'] + x['chamber']
    if g['loading'] == 'magazine':
        return [(s['after']['mag'] == 0 or k(s['after']) > k(s['fired']), 'pointed down and pulled, %s' % ('it lets its magazine go, for a hand to put the next one in' if s['after']['mag'] == 0 else 'nothing happens' if k(s['after']) <= k(s['fired']) else 'it reloads'))], log
    if g['works'] == 'break':
        return [(s['after']['rack'] > 0 or k(s['after']) > k(s['fired']), 'pointed down and pulled, %s' % ('it drops open for a hand to load' if s['after']['rack'] > 0 else 'it reloads' if k(s['after']) > k(s['fired']) else 'nothing happens'))], log
    return [(k(s['after']) > k(s['fired']), 'pointed down and pulled, it reloads: %d, then %d' % (k(s['fired']), k(s['after'])))], log


def quick(made, n, g, fit):
    """He pulls 5 or 6 times a second: every pull is a shot."""
    slow = g['charge'] or (g['chambers'] and g['works'] != 'break')             # a launcher, the BFG: let go too when the rates are unlocked
    if g['modes'] != 'single' and not slow or g['works'] in ('saw', 'fist', 'break', 'pump'):
        return None
    gap = 6 + (g['charge'] + 2) // 3 + 2 * bool(g['charge'])
    pulls = 5 if not g['charge'] else 3                                     # (three is all the cells the test gives it)
    p = check.Play(made, n, g, fit)
    p.say(40, 'was')
    for i in range(pulls):
        p.r.hand('R', 44 + i * gap, p.place, 1), p.r.hand('R', 47 + i * gap, p.place, 0)
    end = 52 + pulls * gap
    p.say(end, 'now')
    log = p.r.run('quick', end + 2, console='%s_rate 1; ' % made['prefix'].lower())
    s = check.states(log)
    if 'now' not in s:
        return [(False, 'pulling fast could be played')], log
    k = lambda x: x['rounds'] + x['chamber'] + (x['spare'] if g['loading'] == 'belt' else 0)
    shots = (k(s['was']) - k(s['now'])) // max(1, g['use'])
    return [(shots >= pulls, '%d pulls in %.1f s: %d shots' % (pulls, pulls * gap / 35, shots))], log


def look(made, n, g, fit):
    """For the eye: held as he sees it, both hands on it, shooting; then turned to its side, nose and back."""
    p = check.Play(made, n, g, fit)
    hold = check.at_gun(fit['supportAt'] if 'supportAt' in fit else (fit['knobAt'] if g['works'] == 'pump' else (fit['muzzleAt'][0] * .55, 0, fit['muzzleAt'][2] - 5)))
    p.r.hand('L', 24, hold), p.r.hand('L', 30, hold, 0, 1)
    p.shoot(50, 10 if p.auto else 3)
    G = p.r.gun
    p.r.hand('L', 80, hold, 0, 1), p.r.hand('L', 81, check.at_gun(check.AWAY))
    for i, q in enumerate((dict(dx=-.02, dy=.12, dz=.1, yaw=72), dict(dx=.05, dy=.12, dz=.1, yaw=-72), dict(dx=-.05, dy=.10, dz=-.05, yaw=165), dict(dx=-.08, dy=.14, dz=.16, pitch=10))):
        p.r.hand('R', 84 + i * 14, G(**q)), p.r.hand('R', 94 + i * 14, G(**q))
    log = p.r.run('look', 146)
    return [], log


def boom(made, n, g, fit):
    """What it does to what it hits, everything turned up: for the eye."""
    if g['works'] in ('saw', 'fist'):
        return None
    p = check.Play(made, n, g, fit)
    p.r.do(36, 'spawn HellKnight 300')
    p.shoot(46, 4 if p.auto else 3)
    return [], p.r.run('boom', 110 + g['charge'], console='%s_ballistics 2; ' % made['prefix'].lower())


aim_low = lambda *a: None if a[2]['works'] in ('saw', 'fist') else check.aiming(*a, pitches=(-3,))
aim_high = lambda *a: None if a[2]['works'] in ('saw', 'fist') else check.aiming(*a, pitches=(12,))


def dual(made, n, g, fit):
    """One in each hand, taken out with the Dual button: each shoots by its own trigger, and is loaded and pumped with no hand to spare."""
    if not g['twin']:
        return None
    p = check.Play(made, n, g, fit)
    G, L = p.r.gun, lambda **k: p.r.gun(**dict(k, dx=k.get('dx', 0) - .42))
    p.r.hand('L', 30, L())
    p.r.press(44, 'user3')
    p.say(70, 'both')
    p.r.hand('R', 74, G(), 1), p.r.hand('R', 77, G(), 0), p.r.hand('L', 82, L(), 1), p.r.hand('L', 85, L(), 0)
    p.say(100, 'shot')
    t = 104
    if g['works'] == 'pump':                                  # flicked down and up, one after the other
        for h, q in (('R', G), ('L', L)):
            p.r.hand(h, t, q()), p.r.hand(h, t + 4, q(dy=-.25)), p.r.hand(h, t + 8, q())
            t += 26
        p.say(t, 'pumped')
        t += 4
    p.r.hand('R', t, G()), p.r.hand('L', t, L())
    p.r.hand('L', t + 8, L(pitch=-50)), p.r.hand('L', t + 10, L(pitch=-50), 1), p.r.hand('L', t + 13, L(pitch=-50), 0), p.r.hand('L', t + 24, L())      # the left one alone: pointed down, pulled
    e = t + 90 + 14 * g['clip'] * (g['loading'] == 'shells')
    p.say(e, 'loaded')
    p.r.press(e + 4, 'user3')
    p.say(e + 40, 'away')
    log = p.r.run('dual', e + 42, console='%s_dual 2; ' % made['prefix'].lower())
    s = check.states(log)
    off = {m[1]: dict((a, float(b)) for a, b in re.findall(r'(\w+) (-?[\d.]+)', m[2])) for m in re.finditer(r'ROBOT t\d+\s+(\w+) \|[^\n]*\n(?:GUN[^\n]*\n)?OFF t\d+ ([^\n]*)', log)}
    if 'both' not in off:
        return [(False, 'the Dual button takes out a second one')], log
    k = lambda x: x['rounds'] + x['chamber']
    out = [(True, 'the Dual button takes out a second one'), (k(s['shot']) < k(s['both']) and k(off['shot']) < k(off['both']), 'two at once: each shoots by its own trigger (%d to %d, %d to %d)' % (k(s['both']), k(s['shot']), k(off['both']), k(off['shot'])))]
    if g['works'] == 'pump':
        out.append((s['shot']['chamber'] == 0 and off['shot']['chamber'] == 0, 'two at once: neither pumps itself'))
        out.append((s['pumped']['chamber'] == 1 and off['pumped']['chamber'] == 1, 'two at once: a flick pumps each'))
    if g['loading'] == 'shells' and 'loaded' in off:
        out.append((k(off['loaded']) > k(off['pumped']) and k(s['loaded']) <= k(s['pumped']), 'two at once: the one pointed down is the one that loads (%d to %d, the other stays at %d)' % (k(off['pumped']), k(off['loaded']), k(s['loaded']))))
    out.append(('Twin' not in re.search(r'away \| main \S+ off (\S+)', log)[1], 'the Dual button puts it away'))
    return out, log


TESTS = ('look', 'firing', 'reloading', 'one_hand', 'easy', 'quick', 'button', 'aim_low', 'aim_high', 'playing', 'loud', 'boom', 'dual')


def run(s, d, size=400, every=EVERY, only=None, guns=None):
    os.makedirs(d, exist_ok=True)
    made = dict(prefix=s.prefix, pk3=s.pk3, set=[(n, s.g[n]) for n in s.guns], loud={n: s.g[n]['loud'] for n in s.guns})
    was, check.Robot = check.Robot, Asked
    book = Asked.book = Book([])
    try:
        for n in guns or s.guns:
            for t in only or TESTS:
                if t == 'one_hand' and s.g[n]['works'] != 'pump':
                    continue
                book.start('%s %s' % (n, t), lambda n=n, t=t: (globals().get(t) or getattr(check, t))(made, n, s.g[n], s.fit[n]))
        frames, rounds, faults = {}, 0, []
        while True:
            book.settle()
            pages, book.pages = book.pages, []
            if not pages:
                break
            rounds += 1
            assert rounds < 4
            play(s, pages, d, size, every, frames, faults, book, rounds)
    finally:
        check.Robot = was
    return {k: v for k, v in book.out.items() if v is not None}, frames, faults, rounds


def play(s, pages, d, size, every, frames, faults, book, which):
    """All the pages in one launch."""
    r = Robot(IWAD, [s.pk3])
    base = {c.split()[0]: None for q in pages for c in q['console'].split(';') if c.strip()}
    base = {c: s.cvars.get(c, '0').strip().replace('true', '1').replace('false', '0') for c in base}
    t, chain = FIRST, []
    for i, q in enumerate(pages):
        q['at'] = t
        r.does += [(t, 'wipe'), (t + 2, 'say PAGE%d' % i)]
        me = dict(base, **{c.split()[0]: c.split()[1] for c in q['console'].split(';') if c.strip()})
        chain.append((t + 1, '; '.join('%s %s' % x for x in me.items())))
        b = q['robot']
        r.keys += [(k[0] + t + 4, *k[1:]) for k in b.keys]
        for h in 'LR':                                         # hands wait where this one starts, and do not drift there from the last
            mine = sorted((k for k in b.keys if k[1] == h), key=lambda k: k[0])
            if mine:
                r.keys.append((t, h, *mine[0][2:8], 0, 0))
                r.keys.append((t + 4 + q['tics'], h, *mine[-1][2:8], 0, 0))
        r.does += [(a + t + 4, w) for a, w in b.does]
        r.presses += [(a + t + 4, w) for a, w in b.presses]
        t += q['tics'] + GAP
    r.presses += chain
    print('  one launch: %d little tests, %d tics' % (len(pages), t), flush=True)
    log, pics = r.run('all%d' % which, t, pictures=size, every=every, secs=3400, sound=True)
    open(os.path.join(d, 'log%d.txt' % which), 'w').write(log)
    faults += r.stopped + sorted({l.strip() for l in log.splitlines() if re.search(r'script error|VM execution|unknown class|fatal|bad syntax|ROBOT no ', l, re.I)})
    cut = re.split(r'^(?=ROBOT t\d+\s+PAGE\d+ )', log, flags=re.M)
    piece = {int(re.match(r'ROBOT t\d+\s+PAGE(\d+)', c)[1]): c for c in cut[1:]}
    r.shots = pics
    late = 0
    for i, q in enumerate(pages):
        a, b = (q['at'] + 4) // every, (q['at'] + 4 + q['tics']) // every
        frames.setdefault(q['key'], []).extend(pics[a:b])
        q['log'] = '\n' + re.sub(r'^(ROBOT|GUN|HEARD|MARK) t(\d+)', lambda m: '%s t%d' % (m[1], int(m[2]) - q['at'] - 4), piece.get(i, ''), flags=re.M)
        with book.cond:
            book.active += 1
    for q in pages:
        q['done'].set()


def left_handed(s, d, size=480):
    """One launch with his left hand as the main one: each gun out, shot, and put away with its button."""
    r = Robot(IWAD, [s.pk3])
    m = lambda q: (-q[0], q[1], q[2], q[3], -q[4], -q[5])
    r.always = 'vr_control_scheme 10; ' + check.plain(dict(prefix=s.prefix, set=[(n, s.g[n]) for n in s.guns], loud=1))
    hold, side = r.gun(), r.gun(dx=-.02, dy=.12, dz=.1, yaw=72)
    r.hand('L', 0, m(hold)), r.hand('R', 0, m(check.at_gun(check.AWAY)))
    for a in sorted({a for n in s.guns for a in s.g[n]['ammo']}):
        r.do(10, 'give %s 200' % a)
    L = 140                                                    # (one that builds up first takes 30 tics longer: at 60 it was asked too soon, and called a fault)
    for i, n in enumerate(s.guns):
        t = 20 + i * L
        r.do(t, 'right %s_%s' % (s.prefix, n)), r.do(t + 30, 'say up_%s' % n)
        r.hand('L', t + 32, m(hold), 1), r.hand('L', t + 35, m(hold), 0)
        r.do(t + 98, 'say shot_%s' % n)
        r.hand('L', t + 100, m(hold)), r.hand('L', t + 104, m(side)), r.hand('L', t + 126, m(side)), r.hand('L', t + 132, m(hold))
    log, f = r.run('left', 24 + L * len(s.guns), pictures=size, secs=1500)
    open(os.path.join(d, 'left.txt'), 'w').write(log)
    st = check.states(log)
    rows = {}
    for n in s.guns:
        a, b = st.get('up_' + n), st.get('shot_' + n)
        k = lambda x: x.get('rounds', 0) + x.get('chamber', 0) + x.get('spare', 0)
        belt = s.g[n]['works'] in ('saw', 'fist')
        ok = bool(a and b and a['main'] == '%s_%s' % (s.prefix, n) and (belt or k(b) < k(a)))
        rows[n] = (ok, 'left-handed it comes up%s' % ('' if belt else ' and shoots (%d, then %d)' % (k(a), k(b)) if a and b else '') if ok else 'left-handed it did not come up and shoot')
    return rows, f, L, r.stopped
