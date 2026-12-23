"""The gate. A gun made by forge2.gun is not finished until this says PASS and somebody has looked at the pictures it leaves.

    python -m forge2.check out            (docs/RECIPE.md: what has to be in place first)

The robot plays each gun in the real QuestZDoom: it loads without a script error, shoots, stops when the trigger is let go, hits what the
sight is on, runs dry, is reloaded by hand and by the button, goes away and comes back, and makes every sound it should. It writes
out/check/report.txt and a sheet of pictures for each gun, and ends with 1 if anything failed.
"""
import math
import multiprocessing as mp
import os
import pickle
import re
import shutil
import sys
import zipfile
from types import SimpleNamespace

from . import gun as gunmod
from .robot import GUN, IWAD, Robot, sheet

FIST = (-1.5, 0.0, -4.2)
SCALE = 1.02                                                  # vr_weaponScale as it comes
BELT = (5, 14, -52)
AWAY = (-6, 24, -6)


def at_gun(point, own=FIST, pitch=30):
    """Where the free hand's controller is when `own` (a point in its own frame) is on `point` of the gun held level."""
    a = math.radians(pitch - 30)
    x, y, z = own
    q = (x * math.cos(a) - z * math.sin(a), -y, x * math.sin(a) + z * math.cos(a))
    f, l, u = [SCALE * (p - o) for p, o in zip(point, q)]
    return (GUN[0] - l / 100, GUN[1] + u / 100, GUN[2] - f / 100, pitch, 0, 0)


add = lambda a, b, k=1.0: tuple(x + k * y for x, y in zip(a, b))


def plain(made):
    """Doom's own sounds and nothing in the air, so a test hears and sees the gun itself. ('fresh' and 'loud' try it as a player gets it.)"""
    p = made['prefix'].lower()
    return ('%s_ballistics 0; ' % p if made.get('loud') else '') + '%s_rate 0; %s_keepammo 0; ' % (p, p) + ''.join('%s_rl_%s 1; ' % (p, n.lower()) for n, g in made['set'] if dict(g)['loading'] != 'belt')


class Play:
    """One gun, one run: the things a player does, as the robot's hands do them."""
    def __init__(self, made, name, g, fit, start=30):
        self.g, self.fit, self.cls = g, fit, '%s_%s' % (made['prefix'], name)
        self.snd = '%s/%s/' % (made['prefix'].lower(), name.lower())
        self.r = Robot(IWAD, [made['pk3']])
        self.r.always = plain(made)
        for a in g['ammo'] if start != 'new game' else ():
            self.r.do(10, 'give %s 100' % a)
        self.r.do(14, 'right ' + self.cls)
        self.place = self.r.gun()
        self.r.hand('R', 0, self.place)
        self.r.hand('L', 0, at_gun(AWAY))
        self.auto = g['modes'] != 'single'

    def aim(self, t, pitch=30, roll=0):
        self.place = self.r.gun(pitch=pitch, roll=roll)
        self.r.hand('R', t, self.place)

    def shoot(self, t, tics=0):
        tics = tics or (3 if self.g.get('tics', 4) > 3 else 2)      # one pull: as long as it can be without a second shot
        self.r.hand('R', t, self.place, 1)
        self.r.hand('R', t + tics, self.place, 0)
        return t + tics

    def say(self, t, word):
        self.r.do(t, 'say ' + word)

    def rack(self, t):
        """Take the handle, slide or pump, pull it all the way and let it go home."""
        k, back, L = self.fit['knobAt'], self.g['rack'] * 1.15 + .6, self.r.hand
        pump = self.g['works'] == 'pump'
        if pump:                                              # no button, pulled far too far, and only part of the way home
            L('L', t, at_gun(k)), L('L', t + 3, at_gun(k)), L('L', t + 11, at_gun(add(k, (-12, 0, 0)))), L('L', t + 18, at_gun(add(k, (-6, 0, 0))))
            L('L', t + 21, at_gun(add(k, (-6, 0, 0)))), L('L', t + 30, at_gun(AWAY))
            return t + 30
        L('L', t, at_gun(k)), L('L', t + 3, at_gun(k), 1), L('L', t + 11, at_gun(add(k, (-back, 0, 0))), 1)
        L('L', t + 14, at_gun(add(k, (-back, 0, 0))), 0)
        L('L', t + 21, at_gun(k), 0), L('L', t + 30, at_gun(AWAY))
        return t + 30

    def pull_mag(self, t):
        m, w, L = self.fit['magGrabAt'], self.fit['magWay'], self.r.hand
        L('L', t, at_gun(add(m, w, 12))), L('L', t + 8, at_gun(m), 1), L('L', t + 16, at_gun(m), 1), L('L', t + 26, at_gun(add(m, w, 17)), 0)
        return t + 26

    def load(self, t, hard=False):
        """From the belt to the gun. A magazine is pushed home; shells are touched to the port, `n` of them."""
        f, L = self.fit, self.r.hand
        hx, _, hz = f['heldAxis']
        w = f['magWay']
        turn = 30 + math.degrees(math.atan2(-w[2], -w[0]) - math.atan2(hz, hx))
        turn = (turn + 180) % 360 - 180
        if self.g['works'] == 'break':
            turn = 30                                          # it asks how near, not which way: held as a person would, not stood on end
        top = lambda p: at_gun(p, f['heldTopAt'], turn)
        L('L', t, at_gun(BELT)), L('L', t + 3, at_gun(BELT), 1)
        if self.g['loading'] == 'magazine':
            L('L', t + 16, top(add(f['wellAt'], w, 22)), 1), L('L', t + 24, top(add(f['wellAt'], w, 8)), 1)
            L('L', t + 34, top(add(f['magTopAt'], w, .3)), 1), L('L', t + 38, top(add(f['magTopAt'], w, -.4)), 1), L('L', t + 40, top(add(f['magTopAt'], w, 2)), 0)
            return t + 42
        if self.g['works'] == 'break':
            L('L', t + 16, top(add(f['wellAt'], w, 16)), 1), L('L', t + 24, top(f['wellAt']), 1), L('L', t + 28, at_gun(AWAY), 0)
            return t + 28
        for i in range(self.g['shells_at_once']):
            L('L', t + 14 + i * 14, top(add(f['wellAt'], w, 16)), 1), L('L', t + (17 if hard else 21) + i * 14, top(f['wellAt']), 1)
        e = t + 21 + (self.g['shells_at_once'] - 1) * 14
        L('L', e + 1, top(f['wellAt']), 1), L('L', e + 6, top(add(f['wellAt'], w, 14)), 0), L('L', e + 12, at_gun(AWAY), 0)      # back out the way it came
        return e + 12


def states(log):
    """{word: {rounds: 30, ...}} from the robot's log"""
    out, word = {}, ''
    for l in log.split('\n'):
        m = re.match(r'ROBOT t(\d+)\s+(\S+) \| main (\S+) off (\S+) layers (\d+)', l)
        if m:
            word = m[2]
            out[word] = dict(main=m[3], off=m[4], layers=int(m[5]), others=[])
        elif l.startswith('GUN') and word:
            out[word].update({k: float(v) for k, v in re.findall(r'(\w+) (-?[\d.]+)', l.split(' ', 2)[2])})
        elif l.startswith('ROBOT   ') and word:
            m = re.search(r'(\S+) hp (-?\d+)', l)
            out[word]['others'].append(int(m[2]) if m else 0)
    return out


def melee(made, n, g, fit):
    """Something soft in reach: the trigger, and for fists a real punch from each hand."""
    p = Play(made, n, g, fit)
    p.r.do(24, 'listen ' + ' '.join(p.snd + x + s for s in gunmod.needs(g) for x in ('', 'x/')))
    out = []
    if g['works'] == 'saw':
        p.r.do(36, 'spawn HellKnight 58')
        p.say(40, 'ready')
        p.shoot(50, 24)
        p.say(80, 'cut')
        p.say(110, 'after')
        words, end = [('ready', 'cut', 'the bar cuts what it touches')], 112
    else:
        G = p.r.gun
        p.r.do(36, 'spawn Cyberdemon 62')                       # a punch does not knock this one out of reach
        p.say(40, 'ready')
        p.r.hand('R', 48, G(dz=.12)), p.r.hand('R', 53, G(dz=-.36)), p.r.hand('R', 62, G())
        p.say(66, 'right')
        away = lambda dz: (-.12, 1.42, -.34 + dz, 30, 0, 0)
        p.r.hand('L', 70, away(.12)), p.r.hand('L', 76, away(.12)), p.r.hand('L', 81, away(-.36)), p.r.hand('L', 90, away(0))
        p.say(94, 'left')
        p.shoot(100), p.shoot(124)
        p.say(146, 'trig')
        words, end = [('ready', 'right', 'a punch with the right hand lands'), ('right', 'left', 'and with the left'), ('left', 'trig', 'and with the trigger')], 148
    log = p.r.run('firing', end, sound=True)
    s = states(log)
    if words[-1][1] not in s:
        return [(False, 'it loads and can be held (see the log)')], log
    out.append((s['ready']['main'] == p.cls, 'it loads and comes up in the hand'))
    hp = lambda w: s[w]['others'][0] if s[w]['others'] else 0
    for a, b, what in words:
        out.append((hp(b) < hp(a), '%s: %d hurt' % (what, hp(a) - hp(b))))
    if g['works'] == 'saw':
        out.append((hp('after') == hp('cut'), 'it stops when the trigger is let go'))
    return out, log


def firing(made, n, g, fit):
    if g['works'] in ('saw', 'fist'):
        return melee(made, n, g, fit)
    p = Play(made, n, g, fit)
    p.aim(20, 26)
    p.r.do(24, 'listen ' + ' '.join(p.snd + x + s for s in gunmod.needs(g) for x in ('', 'x/')))
    p.r.do(40, 'spawn HellKnight 180')
    p.say(44, 'ready')
    p.shoot(46, 14 if p.auto else 0)
    w = g['charge']                                            # one that builds up first takes that much longer
    p.say(70 + w, 'let_go'), p.say(100 + w, 'later')
    end = 104 + w
    if g['loading'] == 'belt':                                 # and dry, with nothing left to shoot
        p.r.do(end, 'take %s' % g['ammo'][0])
        p.shoot(end + 6), p.shoot(end + 14)
        end += 22
    if g['modes'] == 'selector':
        p.r.press(106, 'altattack')
        p.say(112, 'single')
        p.shoot(114, 14)
        p.say(136, 'one')
        end = 138
    log = p.r.run('firing', end + 4, sound=True)
    s, out = states(log), []
    if 'later' not in s:
        return [(False, 'it loads and can be held (see the log)')], log
    a, b, c = s['ready'], s['let_go'], s['later']
    out.append((a['main'] == p.cls, 'it loads and comes up in the hand'))
    if g['loading'] == 'belt':
        out.append((b['spare'] < a['spare'], 'it shoots: %d used' % (a['spare'] - b['spare'])))
        out.append((b['spare'] == c['spare'], 'it stops when the trigger is let go'))
    else:
        left = lambda x: x['rounds'] + x['chamber']
        out.append((left(b) < left(a), 'it shoots: %d fired' % (left(a) - left(b))))
        out.append((left(b) == left(c), 'it stops when the trigger is let go'))
        if g['modes'] == 'selector':
            out.append((left(s['single']) - left(s['one']) == 1, 'the selector: single shots, one a pull'))
    out.append((bool(b['others']) and b['others'][0] < 500, 'what it is pointed at is hurt'))
    return out, log


def swung(g, fit):
    """A gun that breaks open: where its breech is when it is."""
    a, h = math.radians(g['rack']), fit['hingeAt']
    s, c = math.sin(a), math.cos(a)
    turn = lambda d: (d[0] * c + d[2] * s, d[1], d[2] * c - d[0] * s)
    return dict(fit, wellAt=add(h, turn(add(fit['wellAt'], h, -1))), magWay=turn(fit['magWay']))


def breaking(made, n, g, fit):
    """Shoot, drop it open, two in from the belt, shut it, shoot."""
    p = Play(made, n, g, fit)
    p.r.do(24, 'listen ' + ' '.join(p.snd + x + s for s in gunmod.needs(g) for x in ('', 'x/')))
    t = 46
    for _ in range(g['clip'] if g['chambers'] else 1):         # a revolver is emptied
        p.shoot(t)
        t += g['tics'] + 6
    if not g['chambers']:
        p.shoot(52)                                            # a safeguard: it cannot fire twice this fast
    p.say(t, 'fired')
    t += 54
    p.shoot(t), p.shoot(t + 8)
    p.r.press(t + 14, 'reload')
    p.say(t + 24, 'open')
    p.fit = swung(g, fit)
    t = p.load(t + 28)
    p.say(t + 2, 'home')
    p.fit = fit
    p.r.press(t + 6, 'reload')
    p.say(t + 18, 'shut')
    p.shoot(t + 22)
    p.say(t + 30, 'again')
    log = p.r.run('reloading', t + 34, sound=True)
    s, out = states(log), []
    if 'again' not in s:
        return [(False, 'the reload could be played')], log
    out.append((s['fired']['rounds'] == 0, 'all %d chambers go' % g['chambers'] if g['chambers'] else 'both barrels go'))
    out.append((s['open']['rack'] >= g['rack'] - 1, 'it drops open'))
    out.append((s['home']['rounds'] == g['clip'], 'a hand puts %d in from the belt' % s['home']['rounds']))
    out.append((s['shut']['rack'] == 0, 'it shuts'))
    out.append((s['again']['rounds'] == (g['clip'] - 1 if g['chambers'] else 0), 'and it shoots again'))
    return out, log


def reloading(made, n, g, fit):
    """Empty it, load it by hand, work the action, and shoot again."""
    if g['loading'] == 'belt':
        return [], ''
    if g['works'] == 'break':
        return breaking(made, n, g, fit)
    p = Play(made, n, g, fit)
    p.r.do(24, 'listen ' + ' '.join(p.snd + x + s for s in gunmod.needs(g) for x in ('', 'x/')))
    if g['loading'] == 'magazine':
        p.shoot(46)                                      # it is up by 40: not on the very tic
        p.say(54, 'fired')
        t = p.pull_mag(56)
        p.say(t + 2, 'pulled')
        for k in (4, 12, 20, 28):                             # one shot and then dry pulls: a tap can be lost when this machine is slow
            p.shoot(t + k)
        p.say(t + 34, 'dry')
        t = p.load(t + 36)
        p.say(t, 'home')
        if g['rack']:
            t = p.rack(t + 2)
        p.say(t, 'racked')
    else:
        t = 46
        for i in range(2):
            p.shoot(t)
            t = p.rack(t + 4) + 4 if g['works'] == 'pump' else t + 14
        p.say(t, 'fired')
        t = p.load(t + 2)
        p.say(t, 'home')
    fast = p.auto and g['tics'] < 6                            # a fast gun may put two or three out in one tap: that is still shooting
    p.shoot(t + 4, 4 if fast else 0)
    p.say(t + 12, 'again')
    if g['works'] == 'pump':
        t += g['tics']
        p.shoot(t + 8, 3), p.shoot(t + 16, 3)
        p.say(t + 22, 'dry')
    if g['loading'] == 'shells' and g['works'] != 'pump':     # to the last one, and then a dry pull
        for i in range(g['clip'] + 5):
            t += g['tics'] + 3
            p.shoot(t + 12)
    log = p.r.run('reloading', t + 26, sound=True)
    s, out = states(log), []
    if 'again' not in s:
        return [(False, 'the reload could be played')], log
    if g['loading'] == 'magazine':
        out.append((s['pulled']['mag'] == 0, 'a hand pulls the magazine out'))
        out.append((s['dry']['chamber'] == 0, 'the round in the chamber still fires, and then it is empty'))
        out.append((s['home']['mag'] == 1 and s['home']['rounds'] >= g['clip'] - 1 and s['home']['phase'] == 0, 'a hand takes a magazine from the belt and seats it'))
        if g['rack']:
            out.append((s['racked']['chamber'] == 1 and s['racked']['locked'] == 0 and s['racked']['rounds'] == g['clip'] - 1, 'a hand racks it'))
    else:
        was, now = s['fired']['rounds'], s['home']['rounds']
        out.append((now - was == min(g['shells_at_once'], g['clip'] - was), 'a hand loads %d from the belt, one at a time' % (now - was)))
    if g['works'] == 'pump':
        out.append((s['fired']['chamber'] == 1, 'a hand works the pump'))
        out.append((s['dry']['rounds'] == s['again']['rounds'], 'it will not shoot again until it is pumped'))
    k = lambda x: x['rounds'] + x['chamber']
    used = k(s.get('racked', s['home'])) - k(s['again'])
    out.append((1 <= used <= (3 if fast else 1), 'and it shoots again'))
    return out, log


def one_hand(made, n, g, fit):
    """A pump worked with the gun hand alone: a snap down and up, and the toss."""
    p = Play(made, n, g, fit)
    G, R = p.r.gun, lambda t, dz: p.r.hand('R', t, G(dy=dz))
    p.shoot(40)
    p.say(56, 'one')
    R(60, 0), R(64, -.25), R(68, 0)
    p.say(92, 'two')
    p.shoot(94)
    p.say(108, 'three')
    R(112, 0), R(115, .24), R(122, .20)
    p.say(130, 'held')
    R(136, .20), R(139, -.02), R(146, 0)
    p.say(170, 'four')
    p.shoot(174)
    p.say(182, 'five')
    log = p.r.run('one_hand', 186)
    s = states(log)
    if 'five' not in s:
        return [(False, 'pumping it with one hand could be played')], log
    return [(s['one']['chamber'] == 0 and s['two']['chamber'] == 1, 'one hand: a snap down and up pumps it'),
            (s['three']['chamber'] == 0 and s['held']['toss'] == 1, 'tossed up, it is caught by the pump'),
            (s['four']['chamber'] == 1 and s['four']['toss'] == 0 and s['five']['chamber'] == 0, 'a jerk works it, it goes back in the grip, and it shoots')], log


def playing(made, n, g, fit):
    """The trick this gun has for your hands, and the smoke blown off its barrel."""
    p = Play(made, n, g, fit)
    G, R, L, out = p.r.gun, (lambda t, *a, **k: p.r.hand('R', t, p.r.gun(*a, **k))), (lambda t, q, *b: p.r.hand('L', t, q, *b)), []
    p.r.do(24, 'listen ' + ' '.join(p.snd + x + s for s in gunmod.needs(g) for x in ('', 'x/')))
    t = 40
    p.say(t, 'was')
    if g['works'] == 'fist':
        what = 'fists knocked together ring'
        L(44, (-.20, 1.42, -.34, 30, 0, 0)), R(44, .08), R(50, .08), L(50, (-.20, 1.42, -.34, 30, 0, 0))
        R(54, -.08), L(54, (-.06, 1.42, -.34, 30, 0, 0)), R(62), L(62, (-.25, 1.42, -.34, 30, 0, 0))
        t = 66
    elif g['works'] == 'saw':
        what, k = 'a yank on the cord starts it', fit['knobAt']
        L(46, at_gun(k)), L(49, at_gun(k), 1), L(56, at_gun(add(k, (-28, 0, 0))), 1), L(60, at_gun(add(k, (-28, 0, 0))), 0), L(70, at_gun(AWAY))
        p.shoot(80, 24)                                        # and in the air it screams
        t = 116
    elif g['trick'] == 'twirl':
        what = 'a flick, and it twirls round the finger'
        R(46), R(50, pitch=115), R(58)
        t = 76
        if g['chambers']:
            what += ', and a palm sends the open cylinder round'
            p.r.press(t, 'reload')
            a, h = math.radians(g['rack']), fit['hingeAt']
            d = add([a_ - b + c for a_, b, c in zip(g['spin'][0], g['muzzle'], fit['muzzleAt'])], h, -1)
            up = (math.sin(a), 0, math.cos(a))
            c = add(h, (d[0] * math.cos(a) + d[2] * math.sin(a), d[1], d[2] * math.cos(a) - d[0] * math.sin(a)))
            L(t + 16, at_gun(add(add(c, up, 7), (0, 12, 0)))), L(t + 21, at_gun(add(add(c, up, 7), (0, -12, 0)))), L(t + 30, at_gun(AWAY))
            p.r.press(t + 60, 'reload')
            t += 80
    elif g['trick'] == 'ram':
        what = 'one rocket rammed in takes the rest with it'
        p.shoot(42), p.shoot(66), p.shoot(90)
        t = p.load(116, True)
    elif g['trick'] == 'thump':
        what, z = 'a thump, and the lamps flicker', fit['muzzleAt'][2]
        L(46, at_gun((15, 45, z))), L(51, at_gun((15, 10, z))), L(60, at_gun((15, 45, z)))
        t = 64
    elif g['works'] == 'break':
        what = 'snapped down it opens, snapped up it shuts'
        p.shoot(42), p.shoot(48)
        t = 70
        if g['chambers']:                                      # only an empty revolver drops open on a snap
            for i in range(g['clip']):
                p.shoot(46 + i * (g['tics'] + 6))
            t = 46 + g['clip'] * (g['tics'] + 6) + 10
        R(t), R(t + 4, dy=-.25), R(t + 16)
        p.fit = swung(g, fit)
        t = p.load(t + 22)
        p.fit = fit
        R(t + 4), R(t + 8, dy=.22), R(t + 18)
        t += 24
    elif g['spin']:
        c = [a - b + c for a, b, c in zip(g['spin'][0], g['muzzle'], fit['muzzleAt'])]
        what = 'a palm across the barrels spins them'
        L(46, at_gun(add(c, (0, 16, 13)))), L(50, at_gun(add(c, (0, -16, 13)))), L(60, at_gun(AWAY))
        t = 64
    elif g['loading'] == 'magazine':
        what = 'snapped sideways, it throws its empty magazine'
        p.shoot(42, g['clip'] * g['tics'] + 30)
        t = 42 + g['clip'] * g['tics'] + 36
        R(t), R(t + 4, dx=.26), R(t + 14)
        t += 20
    else:
        what = ''
    p.say(t, 'did')
    if gunmod.smokes(SimpleNamespace(**g)):
        if g['works'] == 'break':
            p.r.do(t + 1, 'say -')
        ahead = fit['muzzleAt'][0] / 100
        p.shoot(t + 4), p.shoot(t + 12)
        for i in range(8):                                    # its muzzle brought up slowly past the mouth
            R(t + 24 + i * 9, -.12, -.25 + i * .07, .34 + ahead)
        t += 100
    p.say(t, 'end')
    log = p.r.run('playing', t + 4, sound=True)
    s = states(log)
    if 'end' not in s:
        return [(False, 'its trick could be played')], log
    k = lambda w: s[w].get('tricks', 0)
    need = 2 if g['works'] == 'break' else 1
    if what:
        out.append((k('did') - k('was') >= need, what))
    if gunmod.smokes(SimpleNamespace(**g)):
        out.append((k('end') - k('did') >= 1, 'the smoke is blown off its barrel'))
    return out, log


def button(made, n, g, fit):
    """The setting that does it all, then away and back."""
    p = Play(made, n, g, fit)
    p.shoot(46)
    p.say(54, 'fired')
    t = 56 + g['charge'] + (g['tics'] if g['works'] in ('break', 'pump') else 0)
    if g['loading'] != 'belt':
        p.r.press(t, 'reload')
        t = 126 if g['loading'] == 'magazine' else t + 60 + 13 * g['clip']
        p.say(t, 'loaded')
    p.r.do(t + 2, 'right Pistol')
    p.say(t + 6, 'going'), p.say(t + 44, 'away')
    p.r.do(t + 46, 'right ' + p.cls)
    p.say(t + 96, 'back')
    log = p.r.run('button', t + 100, console='%s_reload 1' % made['prefix'].lower())
    s, out = states(log), []
    if 'back' not in s:
        return [(False, 'putting it away and taking it out could be played')], log
    if g['loading'] != 'belt':
        f, l = s['fired'], s['loaded']
        out.append(((l['chamber'] == 1 or g['works'] == 'break' and l['rack'] == 0) and l['rounds'] >= g['clip'] - 1 and l['phase'] == 0, 'the button reloads it: %d and one in the chamber' % l['rounds']))
    out.append((s['going']['main'] == p.cls and s['going']['layers'] > 0, 'on its way down it is still in the hand (%d parts)' % s['going']['layers']))
    out.append((s['away']['main'] == 'Pistol' and s['away']['layers'] == 0, 'put away, nothing of it is left on the screen'))
    out.append((s['back']['main'] == p.cls and s['back']['layers'] >= (1 if g['works'] == 'fist' else 2), 'and it comes back whole'))
    return out, log


def aiming(made, n, g, fit, pitches=(-3, 12)):
    """Shots with no spread, against the line of the sight."""
    out, logs = [], ''
    if g['works'] in ('saw', 'fist'):
        return out, logs
    for pitch in pitches:
        p = Play(made, n, g, fit)
        p.aim(16, 30 + pitch)
        p.r.do(40, 'ask exact')
        p.shoot(44, 8 if g['charge'] else 2)
        p.r.do(50, 'marks')
        log = p.r.run('aim', 56 + g['charge'] * 2)
        logs += log
        if g['missile']:
            b, m = re.search(r'BARREL slope (\S+) sight up (\S+) zero (\S+)', log), re.search(r'BALL slope (\S+) turn (\S+)', log)
            if not b or not m:
                out.append((False, 'a missile aimed %+d degrees leaves the gun' % pitch))
                continue
            slope, sight, zero = map(float, b.groups())
            up, turn = map(float, m.groups())
            off = math.degrees(math.atan(up) - math.atan(slope + (sight / zero if zero else 0)))
            out.append((abs(off) < .4 and abs(turn) < .4, 'aimed %+d degrees, its missile flies %.2f degrees from where the sight says' % (pitch, math.hypot(off, turn))))
            continue
        b, m = re.search(r'BARREL slope (\S+) sight up (\S+) zero (\S+)', log), re.search(r'ahead (\S+) left (\S+) up (\S+)', log)
        if not b or not m:
            out.append((False, 'a shot aimed %+d degrees leaves a mark' % pitch))
            continue
        slope, sight, zero = map(float, b.groups())
        d, left, up = map(float, m.groups())
        want = slope * d + (sight * d / zero if zero else 0)
        out.append((abs(up - want) < 2.5 and abs(left) < 2, 'aimed %+d degrees, it lands %.1f units from where the sight says at %.0f' % (pitch, math.hypot(up - want, left), d)))
    return out, logs


def fresh(made, n, g, fit):
    """AS HE GETS IT: a new game, every gun, nothing given and no setting touched. It shoots, the button lets the magazine go, and it shoots again.
    (2026-12-22: every other test gave itself a hundred rounds first, and nine guns shared fifty bullets and forty cells: two could not be loaded.)"""
    p = Play(made, n, g, fit, 'new game')
    p.say(30, 'start'), p.shoot(40)
    t = 48 + g['charge']
    p.say(t, 'fired')
    out = []
    if g['loading'] == 'magazine':
        p.r.press(t + 8, 'reload')
        p.say(t + 24, 'open')
        t = p.load(t + 28)
        if g['rack']:
            t = p.rack(t + 2)
    else:
        t += g['tics'] + 8
        if g['loading'] == 'shells':
            p.r.press(t, 'reload' if g['works'] != 'break' else 'reload')
            t += 60
    p.say(t + 2, 'ready')
    log = p.r.run('fresh', t + 4, console='%s_ballistics 2; %s_begin_test 2' % ((made['prefix'].lower(),) * 2), start='notarget')
    s = states(log)
    if 'ready' not in s:
        return [(False, 'a new game could be played with it')], log
    a, f = s['start'], s['fired']
    have = lambda q: q.get('rounds', 0) + q.get('chamber', 0)
    if g['works'] in ('saw', 'fist'):
        return [(a['main'] == p.cls, 'a new game puts it in the hand')], log
    if g['loading'] == 'belt':
        return [(a['spare'] >= 3 * max(1, g['use']) and f['spare'] < a['spare'], 'in a new game it has %d shots, and it shoots' % (a['spare'] // max(1, g['use'])))], log
    out.append((have(a) >= min(g['clip'], g['clip'] - 1 + (g['works'] != 'break')) and a['spare'] >= g['clip'], 'in a new game it is loaded (%d) with %d to spare' % (have(a), a['spare'])))
    out.append((have(f) < have(a), 'and it shoots'))
    if g['loading'] == 'magazine':
        out.append((s['open']['mag'] == 0 and s['open']['spare'] >= g['clip'], 'the button lets the magazine go, and there is one to put in'))
        out.append((s['ready']['mag'] == 1 and have(s['ready']) >= g['clip'] - 1, 'and a fresh one goes in (%d)' % have(s['ready'])))
    return out, log


def loud(made, n, g, fit):
    """With everything turned up: the bigger sounds are really there, and nothing breaks."""
    big = [e for e in (made.get('loud') or {}).get(n, []) if e not in ('up', 'dry')]      # (those are heard elsewhere: raised, and pulled when empty)
    if not big:
        return [], ''
    p = Play(made, n, g, fit)
    p.r.always = '%s_rl_%s 1; ' % (made['prefix'].lower(), n.lower()) if g['loading'] != 'belt' else ''
    for ev in big:
        p.r.do(1, 'listen %sx/%s' % (p.snd, ev))
    t = p.shoot(40, 24 if g['spin'] else 0) + g['charge'] + 8
    if g['loading'] == 'magazine':
        t = p.load(p.pull_mag(t + 30) + 6)
        t = p.rack(t + 2) if g['rack'] else t
    elif g['works'] == 'break':
        t += 50
        p.r.press(t, 'reload')
        p.fit = swung(g, fit)
        t = p.load(t + 14)
        p.r.press(t + 6, 'reload')
        t += 30
    elif g['loading'] == 'shells':
        t = p.load(p.rack(t + 4) + 2) if g['rack'] else p.load(t + 10)
    log = p.r.run('loud', t + 20, console='%s_ballistics 2' % made['prefix'].lower(), sound=True)
    got = set(re.findall(r'^HEARD t\d+ \S+/x/(\S+)', log, re.M))
    return [(set(big) <= got, 'turned up, every bigger sound plays (%d)' % len(big) if set(big) <= got else 'turned up, never heard: ' + ', '.join(sorted(set(big) - got)))], log


def moving(made, n, g, fit):
    """THE GUN WHILE IT WORKS, FROM THE SIDE, all of it in view: what turns has to stay on the gun.
    (2026-12-22: barrels that swung off the gun and barrels that ran round the outside of it went to a player twice. Every test asked the code
    whether it was open or turning; none looked.)"""
    import numpy as np
    from PIL import Image
    from scipy import ndimage as nd
    turns = g['works'] == 'break' or g['spin']
    if g['works'] == 'fist' or not (turns or g['rack'] or g['loading'] == 'magazine'):
        return [], ''
    p = Play(made, n, g, fit)
    side = p.r.gun(.22, .16, -.62, 30, 88, 0)
    far = (-.5, .9, .5, 30, 0, 0)
    p.r.hand('R', 0, far), p.r.hand('R', 22, far), p.r.hand('R', 23, side), p.r.hand('L', 0, far)
    if g['works'] == 'break':
        p.r.press(36, 'attack', 2), p.r.press(96, 'reload', 3)
        end, a, b = 116, 90, 112
    elif g['spin']:
        p.r.press(36, 'attack', 14)
        end, a, b = 74, 30, 54
    elif g['loading'] == 'magazine':
        p.r.press(36, 'reload', 3)
        end, a, b = 50, 30, 41
    else:
        p.r.press(36, 'attack', 3)
        end, a, b = 82, 30, 60
    lo = made['prefix'].lower()
    con = '%s_ballistics 0; %s_casings 0; %s_tricks 0; ' % (lo, lo, lo) + ('%s_pump 1; ' % lo if g['works'] == 'pump' else '')
    log, f = p.r.run('moving', end, pictures=600, console=con)
    try:
        late = len(f) - end                                    # a frame a tic, and a few before the game is up
        im = lambda t: np.asarray(Image.open(f[int(np.clip(round(t + late), 0, len(f) - 1))]).convert('RGB'), np.int16)[60:540, 30:570]
        strip = [im(t) for t in np.linspace(a, end - 1, 8)]
        W = Image.fromarray(np.vstack([np.hstack(strip[:4]), np.hstack(strip[4:])]).astype(np.uint8))
        path = os.path.join(os.path.dirname(made['pk3']), 'check', 'moving_%s.png' % n.lower())
        os.makedirs(os.path.dirname(path), exist_ok=True)
        W.resize((W.width * 3 // 4, W.height * 3 // 4)).save(path)
        if not turns:
            return [], log
        bg = im(20)
        mask = lambda t: nd.binary_opening(abs(im(t) - bg).max(2) > 26)
        rest, work = mask(a), [mask(t) for t in (np.linspace(b - 4, b + 2, 4) if g['works'] == 'break' else np.linspace(b, b + 10, 6))]
        if rest.sum() < 800:
            return [(False, 'its moving parts could be looked at from the side')], log
        whole = min(np.sort(nd.sum(m, *(lambda q: (q[0], range(1, q[1] + 1)))(nd.label(nd.binary_dilation(m, iterations=2)))))[-1] / max(1, m.sum()) for m in work)
        rows = [(whole > .93, 'while it works it stays in one piece (%.0f%% of it holds together, from the side)' % (100 * min(1, whole)))]
        if g['spin']:
            def tall(m):                                       # the gun alone, not the smoke of its own shot
                q, k = nd.label(nd.binary_dilation(m, iterations=2))
                return np.ptp(np.where((q == 1 + int(np.argmax(nd.sum(m, q, range(1, k + 1))))).any(1))[0])
            r = max(tall(m) for m in work) / tall(rest)
            rows.append((r < 1.07, 'its barrels turn on their own axle: the gun stands %.0f%% as tall turning as still' % (100 * r)))
        return rows, log
    finally:
        shutil.rmtree(os.path.dirname(os.path.dirname(f[-1])), ignore_errors=True)


def pictures(made, n, g, fit, which):
    p = Play(made, n, g, fit)
    if which == 0:                                            # both hands on it, shooting
        at = fit['knobAt'] if g['works'] == 'pump' and g['knob'] else None
        if g['two']:
            hold = at_gun(at or fit['supportAt'])
            p.r.hand('L', 6, hold), p.r.hand('L', 24, hold, 0, 1)
        p.r.hand('R', 34, p.place, 1)
        if not p.auto:
            for t in range(36, 90, 6):
                p.r.hand('R', t, p.place, (t // 6) % 2)
        p.r.do(16, 'spawn %s 70 14' % p.cls)
        end = 92
    elif g['loading'] == 'magazine':
        end = p.load(p.pull_mag(28) + 6)
        if g['rack']:
            end = p.rack(end + 2)
    elif g['works'] == 'break':
        p.shoot(24)
        p.r.press(84, 'reload')
        p.fit = swung(g, fit)
        end = p.load(96)
        p.r.press(end + 6, 'reload')
        end += 20
    elif g['loading'] == 'shells':
        p.shoot(24)
        end = p.load(p.rack(28) + 2) if g['rack'] else p.load(30)
    else:
        return []
    return p.r.run('pictures', end, pictures=640, secs=280)[1]


def static(made, n, g):
    r, out = made['report'][n], []
    out.append((r['triangles'] <= (400000 if g.get('forged') else gunmod.BIG), '%d triangles' % r['triangles']))
    d = os.path.join(os.path.dirname(made['pk3']), 'pk3', 'models', made['prefix'].lower())
    skin = [f for f in (os.path.join(d, n.lower() + e) for e in ('.png', '.jpg')) if os.path.exists(f)]
    mine = [f for f in (os.path.join(d, '%s_%s.md3' % (n.lower(), k)) for k in ('body', 'charge', 'spin', 'bolt', 'trigger')) if os.path.exists(f)]
    if skin and mine:                                         # a forged gun must be as rich as the weapons that set the bar; a plain one is only told
        from . import bar
        rich = bar.judge(mine, skin[0])
        out += rich if g.get('forged') else [(True, 'a plain finish: %d of 5 marks of the Castlevania set (forge2/bar.py)' % sum(ok for ok, _ in rich))]
    if not g.get('forged'):                                   # the owner, 2026-12-22: the hard way, every time
        why = made.get('plain')
        out.append((bool(why), 'not forged, and that is allowed: ' + why if why else 'NOT FORGED. Every gun is: forge2/forged/README.md. Only the owner says when one need not be (Set(plain=))'))
    if skin:                                                  # (2026-12-22: the rules said 4096 and the test gun had 2048, and nothing said so)
        from PIL import Image
        w = Image.open(skin[0]).width
        out.append((w >= 4096 or bool(made.get('plain')), 'its picture is %d across%s' % (w, '' if w >= 4096 else ': a finished gun has 4096, Gun(picture=4096)')))
    for h, q in r['hands'].items():
        on = q['pad'] is not None and q['pad'] < .85             # the finger on the trigger is holding it too
        out.append((q['touch'] + on >= (3 if h == 'mag' else 4), '%s hand: %d of 5 fingers touch it%s' % (h, q['touch'], ', and one the trigger' if on else '')))
        out += [(ok, '%s hand: %s' % (h, w)) for ok, w in q.get('judged', [])]
        if q['pad'] is not None and not q.get('judged'):
            out.append((q['pad'] < .85, 'the index finger is %.1f mm from the trigger' % (q['pad'] * 10)))
    return out


def whole(made):
    """The set in a game: what a player starts with, and what lies on the floor, are its guns and not Doom's."""
    raw = [os.path.basename(f) for z in (zipfile.ZipFile(made['pk3']),) for f in z.namelist() if f.endswith('.zs') and re.search(r'^[^/\n]*\bp\.(Attack|Offhand)(Angle|Pitch|Roll)\b', z.read(f).decode(errors='replace'), re.M)]
    # (2026-12-22: on a PC those are the bare controller's, not the drawn gun's, once two hands hold it: a pump that worked here could not be found there)
    first = [(not raw, 'a hand is asked for by AttackDir and OffhandDir, as the gun is drawn%s' % (': not in ' + ', '.join(raw) if raw else ''))]
    # (2026-12-22: two of these went, and with the avatar's body on every gun hung in the air; without it nothing showed)
    z = zipfile.ZipFile(made['pk3'])
    zs = {f: z.read(f).decode(errors='replace') for f in z.namelist() if f.endswith('.zs')}
    asked = set(re.findall(r'\bLayer\(p, \w+, "(\w+)"', '\n'.join(zs.values())))
    every = '\n'.join(t for t in zs.values() if re.search(r'^class %s_Gun\b' % made['prefix'], t, re.M))          # states every gun has
    for n, _ in made['set']:
        own = every + '\n'.join(t for t in zs.values() if re.search(r'^class %s_%s\b' % (made['prefix'], n), t, re.M))
        lost = sorted(x for x in asked if x != 'Show' and not re.search(r'^\s*%s:' % x, own, re.M))
        if lost:
            first.append((False, '%s has no state for %s: that part of it would not be drawn' % (n, ', '.join(lost))))
    # (2026-12-22: every gun was drawn with the same sound, and he heard it before anything else)
    snd = ' '.join(z.read(f).decode(errors='replace') for f in z.namelist() if os.path.basename(f).upper().startswith('SNDINFO'))
    ups = {}
    for n, _ in made['set']:
        q = re.search(r'Weapon\.UpSound "([^"]*)"', next((t for t in zs.values() if re.search(r'^class %s_%s\b' % (made['prefix'], n), t, re.M)), ''))
        if q and q[1]:
            to = re.search(r'^\$alias %s (\S+)' % re.escape(q[1]), snd.replace('\r', ''), re.M)
            ups.setdefault(to[1] if to else q[1], []).append(n)
    same = [v for v in ups.values() if len(v) > 1]
    first.append((not same, 'every gun is drawn with a sound of its own' + (': the same for ' + '; '.join(', '.join(v) for v in same) if same else '')))
    guns = {'%s_%s' % (made['prefix'], n): dict(g)['replaces'] for n, g in made['set'] if dict(g).get('replaces')}
    if not guns:
        return first
    r = Robot(IWAD, [made['pk3']])
    r.always = plain(made)
    r.hand('R', 0, r.gun()), r.hand('L', 0, at_gun(AWAY))
    r.do(2, 'say start')
    for i, k in enumerate(guns.values()):
        r.do(20, 'spawn %s %d %d' % (k, 150 + i * 10, -35 + i * 10))
    r.do(34, 'say floor')
    log = r.run('whole', 40, console='%s_begin_test 0' % made['prefix'].lower())
    s, floor = states(log), re.findall(r'^ROBOT   (\S+) hp', log, re.M)
    if 'floor' not in s:
        return first + [(False, 'a new game could be played')]
    out = first + [(sorted(floor) == sorted(guns), 'on the floor, %d of %d are ours' % (len(set(floor) & set(guns)), len(guns)))]
    if 'Pistol' in guns.values():
        a = s['floor']
        out.append((a['main'] in guns and a.get('rounds', 0) + a.get('chamber', 0) + a.get('spare', 0) == 50, 'a new game starts with our pistol and 50 bullets (%s, %d)' % (a['main'], a.get('rounds', 0) + a.get('chamber', 0) + a.get('spare', 0))))
    sg = next((c for c, was in guns.items() if was == 'Shotgun'), '')
    if sg:
        r = Robot(IWAD, [made['pk3']])
        r.always = plain(made)
        r.hand('R', 0, r.gun()), r.hand('L', 0, at_gun(AWAY))
        r.do(14, 'right ' + sg), r.do(56, 'say both')
        b = states(r.run('both', 60, console='%s_begin_test 1' % made['prefix'].lower())).get('both', {})
        clip = dict(dict(made['set'])[sg[len(made['prefix']) + 1:]])['clip']
        out.append((b.get('main') == sg and b.get('rounds', 0) + b.get('chamber', 0) == clip and 0 < b.get('spare', 0) <= 16, 'and with a loaded shotgun too, if he picks it (%s, %d and %d)' % (b.get('main'), b.get('rounds', 0) + b.get('chamber', 0), b.get('spare', 0))))
    return out


def job(a):
    kind, made, n, g, fit, *k = a
    try:
        return kind, n, globals()[kind](made, n, g, fit, *k)
    except Exception as e:                                    # a test that cannot run is a failure, not a pass
        return kind, n, ([(False, '%s: %s: %s' % (kind, type(e).__name__, e))], '')


def main(out, workers=2):
    made = pickle.load(open(os.path.join(out, 'work', 'made.pkl'), 'rb'))
    from . import ready
    ready.stop(made.get('needs'))
    d = os.path.join(out, 'check')
    os.makedirs(d, exist_ok=True)
    if not os.path.exists(IWAD):
        print('NOT CHECKED: the game is not here. See docs/RECIPE.md, Setting up. Then: python -m forge2.check %s' % out)
        return 3
    jobs, guns = [], dict(made['set'])
    for n, g in guns.items():
        g['two'] = 'support' in made['report'][n]['hands']
        jobs += [(k, made, n, g, made['fits'][n]) for k in ('firing', 'reloading', 'button', 'aiming', 'fresh', 'moving', 'loud')]
        jobs += [('playing', made, n, g, made['fits'][n])]
        jobs += [('one_hand', made, n, g, made['fits'][n])] * (g['works'] == 'pump')
        jobs += [('pictures', made, n, g, made['fits'][n], w) for w in (0, 1)]
    with mp.get_context('spawn').Pool(workers) as p:
        done = p.map(job, jobs, 1)
        # a slow moment can lose a hand's movement: what failed is played once more, by itself, before it counts
        for i, (kind, _, got) in enumerate(done):
            for _ in range(2):
                if kind != 'pictures' and any(not ok for ok, _ in done[i][2][0]):
                    done[i] = p.apply(job, (jobs[i],))
                    print('played again: %s %s' % (jobs[i][2], kind), flush=True)
    text, fails = [], 0
    for n, g in guns.items():
        text.append('%s (%s)' % (g['tag'], n))
        rows, heard, wanted, frames = static(made, n, g), set(), set(), []
        for kind, m, got in done:
            if m != n:
                continue
            if kind == 'pictures':
                if isinstance(got, tuple):
                    rows += got[0]
                else:
                    frames.append(got)
                continue
            res, log = got
            rows += res
            open(os.path.join(d, '%s_%s.log' % (n, kind)), 'w').write(log)
            heard |= set(re.findall(r'^HEARD t\d+ \S+?/\S+?/(?:x/)?(\S+)', log, re.M))
        silent = {ev for m, ev, to in made['fell_back'] if m == n and not to}
        wanted = set(gunmod.needs(g)) - silent
        rows.append((not wanted - heard, 'every sound plays (%d)' % len(wanted) if not wanted - heard else 'never heard: ' + ', '.join(sorted(wanted - heard))))
        if silent:
            text.append('  note  silent, the design gives no sound: ' + ', '.join(sorted(silent)))
        for ok, what in rows:
            fails += not ok
            text.append('  %s  %s' % ('ok  ' if ok else 'FAIL', what))
        if frames:
            pic = os.path.join(d, 'pictures_%s.png' % n.lower())
            shots(frames, pic)
            text.append('  LOOK  %s' % pic)
        if os.path.exists(os.path.join(d, 'moving_%s.png' % n.lower())):
            text.append('  LOOK  %s' % os.path.join(d, 'moving_%s.png' % n.lower()))
    rows = whole(made)
    text += ['The set in a game'] * bool(rows)
    for ok, what in rows:
        fails += not ok
        text.append('  %s  %s' % ('ok  ' if ok else 'FAIL', what))
    text.append('')
    text.append('FAIL: %d' % fails if fails else 'PASS. Now look at the pictures: the robot cannot tell a wrong hold from a right one.')
    open(os.path.join(d, 'report.txt'), 'w').write('\n'.join(text) + '\n')
    print('\n'.join(text))
    return 1 if fails else 0


def shots(runs, path):
    """Four of it shooting, eight of it being loaded."""
    import numpy as np
    from PIL import Image
    pick = []
    fire = runs[0]
    if fire:
        late = fire[len(fire) // 2:]
        lit = [(np.asarray(Image.open(f).convert('RGB'))[::4, ::4] > 235).all(2).sum() for f in late]
        o = np.argsort(lit)[::-1]
        pick += [late[i] for i in sorted(o[:3])] + [late[int(o[-1])]]
    if len(runs) > 1 and runs[1]:
        f = runs[1]
        a = len(f) // 3
        pick += [f[i] for i in np.linspace(a, len(f) - 1, 8).astype(int)]
    if pick:
        sheet(pick, path, 4, 480, range(len(pick)))


if __name__ == '__main__':
    sys.exit(main(os.path.abspath(sys.argv[1])))
