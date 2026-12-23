"""THE CARD: every rule there is, for every gun of a set, and beside each the proof. And the gate: a set whose card has a hole in it is not handed over.

The owner, 2026-12-22 21:33: "i just need convincing that you can hold sets to this standard". So:

  - The rules are read out of his own two pages each time (docs/WEAPON_RULES.md, the sheet; docs/LEARNED_IN_HIS_HANDS.md, the points). None is copied here, so none can be
    cut short here. docs/rules.lock remembers them: one gone or reworded, and nothing can be graded until his words for it are written down (`lock`).
  - A line passes only with every kind of proof it asks for: FILE (read out of the finished pk3), LAUNCH (the one launch), EYE (somebody who did not make it looked at a
    picture), HIM (his own words). No proof is not a pass. It is OPEN.
  - A line that has nothing to do with a gun says so, and why. It never just goes missing.
  - Only he excuses a line, in his words (`excuse`).
  - Proof belongs to the gun as it was. Change the gun's files and its EYE and HIM proofs are gone.

    python -m forge2.card grade  <set.pk3> [cards/<name>]        read it, play it once, write what is known; then the pictures wait for eyes
    python -m forge2.card show   <set.pk3>                       the card again from what is known: CARD.md, CARD.json
    python -m forge2.card gate   <set.pk3>                       may it be handed over?  python -m forge2.ship is the only way out, and asks this
    python -m forge2.card excuse <set.pk3> <rule> <gun|all> "<his words>"
    python -m forge2.card him    <set.pk3> <rule> <gun|all> yes|no "<his words>"
    python -m forge2.card eyes   <set.pk3>                       what is to be looked at: read/eyes/<gun>.md, for somebody who did not make it
    python -m forge2.card saw    <set.pk3> <who> <file.json...>  what they saw: [{"rule","gun","ok": true, false or null (cannot be told),"why","picture"}]
    python -m forge2.card lock   "<his words>"                   the rules were changed, and he said so"""
import hashlib
import json
import os
import re
import sys
import time

from .shipped import Shipped

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES, POINTS, LOCK = (os.path.join(TOP, 'docs', f) for f in ('WEAPON_RULES.md', 'LEARNED_IN_HIS_HANDS.md', 'rules.lock'))
PASS, FAIL, OPEN, NOT, EXCUSED = 'PASS', 'FAIL', 'OPEN', 'DOES NOT APPLY', 'EXCUSED'
FILE, LAUNCH, EYE, HIM = 'file', 'launch', 'eye', 'him'


# ================================================================ the rules, from his pages
def rules():
    """[(id, group, whole text, must, how it is judged)], every line of the sheet and every point, in his words."""
    out, group = [], ''
    t = open(RULES).read()
    t = t[t.index('## The sheet'):]
    for l in t.splitlines()[1:]:
        if l.startswith('## '):
            break
        c = [x.strip() for x in re.split(r'(?<!\\)\|', l)[1:-1]] if l.startswith('|') else []
        m = re.match(r'(\d+[a-z]?)\. (.*)', c[1]) if len(c) >= 4 else None
        if m:
            group = c[0].strip('* ') or group
            out.append((m[1], group, m[2], c[2], c[3]))
    section = ''
    for l in open(POINTS).read().splitlines():
        if l.startswith('## '):
            section = l[3:].split(' ([')[0]
        m = re.match(r'(\d+)\. (.*)', l)
        if m:
            out.append(('P' + m[1], 'POINTS: ' + section, m[2], 'point', ''))
        elif out and out[-1][0].startswith('P') and re.match(r'\s{3,}\S', l):
            i, g, x, k, h = out[-1]
            out[-1] = (i, g, x + ' ' + l.strip(), k, h)
    return out


def mark(r):
    return hashlib.sha256((r[2] + r[3] + r[4]).encode()).hexdigest()[:12]


def whole():
    """'' when the rules are the ones that were locked, or what is wrong."""
    if not os.path.exists(LOCK):
        return 'the rules were never locked'
    was, now = json.load(open(LOCK))['rules'], {r[0]: mark(r) for r in rules()}
    gone, new = [k for k in was if k not in now], [k for k in now if k not in was]
    other = [k for k in now if k in was and now[k] != was[k]]
    return '; '.join(['%s: %s' % (w, ', '.join(x)) for w, x in (('RULES ARE GONE', gone), ('reworded', other), ('new, and not locked', new)) if x])


def lock(words):
    old = json.load(open(LOCK)) if os.path.exists(LOCK) else dict(said=[])
    r = {x[0]: mark(x) for x in rules()}
    json.dump(dict(rules=r, said=old['said'] + [dict(when=time.strftime('%Y-%m-%d %H:%M'), words=words, count=len(r))]), open(LOCK, 'w'), indent=1)
    print('%d rules locked' % len(r))


# ================================================================ what each line needs, and when it has nothing to do with a gun
NEEDS = {
    '1': (EYE,), '2': (FILE,), '2a': (EYE,), '3': (EYE,), '4': (EYE,), '5': (EYE,), '5a': (EYE,), '6': (EYE,), '7': (LAUNCH,), '8': (LAUNCH, EYE), '9': (FILE, LAUNCH), '9a': (FILE, LAUNCH),
    '9b': (FILE, LAUNCH), '9c': (FILE,), '9d': (FILE, EYE), '9e': (FILE, LAUNCH), '10': (LAUNCH,), '11': (LAUNCH,), '12': (LAUNCH,), '13': (LAUNCH,), '14': (FILE,), '15': (LAUNCH, EYE), '16': (LAUNCH,),
    '16a': (FILE,), '17': (FILE,), '17a': (EYE,), '17b': (FILE, HIM), '17c': (FILE,), '17d': (FILE,), '17e': (FILE,), '18': (FILE, EYE), '18a': (EYE, HIM), '18b': (FILE, LAUNCH, HIM), '19': (LAUNCH, EYE), '19a': (FILE,), '20': (FILE,), '21': (FILE,),
    '22': (FILE,), '23': (FILE,), '24': (FILE,), '24a': (LAUNCH,), '25': (HIM,)}
SAME = {                                                       # a point that is a line of the sheet said again passes when that line does
    'P1': '3', 'P2': '4', 'P3': '4', 'P4': '8', 'P5': '18', 'P6': '16a', 'P7': '16a', 'P8': '17', 'P9': '12', 'P10': '9', 'P12': '24a', 'P19': '24', 'P21': '9d', 'P22': '9d', 'P23': '17a', 'P24': '17a', 'P25': '9a', 'P26': '8',
    'P27': '9c', 'P28': '19a', 'P29': '17d', 'P35': '17e', 'P36': '23', 'P17': '24a'}
NEEDS.update({k: () for k in SAME})
NEEDS.update(P11=(FILE,), P13=(FILE,), P14=(FILE,), P15=(LAUNCH,), P16=(FILE,), P20=(EYE,), P30=(LAUNCH,), P31=(LAUNCH,), P32=(LAUNCH,), P33=(LAUNCH,), P34=(FILE,), P18=(), P37=(), P38=())
WHOLE_SET = {'9c', '17b', '17c', '17d', '17e', '18', '18a', '18b', '21', '23', '24', '24a', 'P5', 'P11', 'P12', 'P13', 'P14', 'P15', 'P17', 'P18', 'P19', 'P27', 'P29', 'P30', 'P31', 'P32', 'P33', 'P34', 'P35', 'P36', 'P37', 'P38'}


def apart(rule, s, n):
    """Why this line has nothing to do with this gun, or ''."""
    if rule in ('P18', 'P37', 'P38'):
        return 'this is about how the work is done, not about the set'
    if n is None:
        return ''
    g = s.g[n]
    tool, belt = g['works'] in ('saw', 'fist'), g['loading'] == 'belt'
    slide = g['works'] == 'slide' or 'bolt' in g['has'] and g['works'] == 'handle'
    if tool and rule in ('3', '4', '9', '9a', '9b', '9d', '9e', '10', '11', '12', '13', '22'):
        return 'it is not a gun: nothing to load, aim or look down'
    if rule in ('9', '9a', '9b', '9d', '9e', '10', '11') and belt:
        return 'it is not loaded: it shoots straight from what you carry'
    if rule == '4' and belt:
        return 'it holds no rounds of its own'
    if rule == '7' and not slide:
        return 'it has no slide or bolt'
    if rule in ('9a', '9d') and g['loading'] != 'magazine':
        return 'it has no magazine'
    if rule == '9b' and g['loading'] != 'shells':
        return 'it is not loaded a shell at a time'
    if rule == 'P20' and g['works'] != 'fist':
        return 'it is not worn on the fist'
    if rule == '17a' and g['works'] == 'fist':
        return 'it has no blast and throws nothing'
    return ''


# ================================================================ FILE: read out of the finished pk3
def by_file(s, d):
    """{(rule, gun or None): [(ok, what)]}"""
    out = {}
    say = lambda r, n, ok, w: out.setdefault((r, n), []).append((None if ok is None else bool(ok), w))
    zs = '\n'.join(s.zs[n] for n in s.zs if '/' + s.p + '_' in '/' + n.lower())
    tmp = os.path.join(d, 'read')
    os.makedirs(tmp, exist_ok=True)
    from . import bar
    # 2: the bar, on the model and the picture the player gets
    for n in s.guns:
        skin, mine = s.skin(n), s.model(n, ('body', 'charge', 'spin', 'bolt', 'trigger') + (('heldbody',) if s.g[n]['works'] == 'fist' else ()))
        if not skin:
            say('2', n, False, 'no picture of its own')
            continue
        w = s.picture(skin).width
        say('2', n, w >= 4096, 'its picture is %d across; a finished gun has 4096' % w)
        for ok, what in bar.judge([s.out(f, tmp) for f in mine], s.out(skin, tmp)):
            say('2', n, ok, what)
    # loading, and what is on from the start
    on = lambda c, d='': s.cvars.get('%s_%s' % (s.p, c), d).strip()
    start_on = {'Pistol', 'Shotgun', 'SuperShotgun', 'Chaingun', 'PlasmaRifle'}
    num = lambda k: float((re.search(r'const %s = ([\d.]+)' % k, zs) or [0, 0])[1])
    cap, reach, tilt, seat = num('CAPTURE'), num('REACH'), num('TILT'), num('MOUTH')
    assist = float(on('assist', '1') or 1)
    for n in s.guns:
        g = s.g[n]
        sw = on('rl_' + n.lower())
        if g['loading'] != 'belt':
            want = 'true' if g['replaces'] in start_on else 'false'
            say('9', n, sw != '', 'it has a switch of its own' if sw else 'it has no switch of its own')
            say('9', n, sw == want, 'it starts %s, and he asked for %s' % ('on' if sw == 'true' else 'off', 'on' if want == 'true' else 'off'))
            say('9e', n, on('gesture') == '1', 'point down and shoot is %s from the start' % ('on' if on('gesture') == '1' else 'OFF'))
            if g['works'] in ('pump', 'break'):
                say('9e', n, on('flick') not in ('', '0'), 'the flick down is %s from the start' % ('on' if on('flick') not in ('', '0') else 'OFF'))
        if g['loading'] == 'magazine':
            say('9a', n, seat * assist >= 8, 'home from %.0f cm short, with Reload Assist as it comes (%.1f)' % (seat * assist, assist))
            say('9a', n, min(cap, reach) * assist >= 11, 'caught within %.0f cm' % (min(cap, reach) * assist))
            say('9a', n, tilt >= 180, 'caught however it is held' if tilt >= 180 else 'it must be within %.0f degrees of the well: he asked for any tilt' % min(85, tilt * assist))
            say('9d', n, on('keepammo') == '1', 'magazines keep their rounds and glow, %s from the start' % ('on' if on('keepammo') == '1' else 'OFF'))
        if g['loading'] == 'shells':
            any_part = bool(re.search(r'double HeldNear\(', zs))
            say('9b', n, any_part, 'the whole shell is measured, not its tip' if any_part else 'only one point of the shell counts')
        second = [w for ok, w in ((g['modes'] == 'selector', 'fire modes'), (g['twin'], 'alt fire takes out a second one'), (g['works'] == 'fist', 'a punch with either hand, or the trigger'), (g['works'] == 'break' and g['chambers'], 'its cylinder can be spun'),
                                  (re.search(r'\b(butt|bayonet|Strike)\b', s.code[n]), 'it hits')) if ok]
        say('14', n, second, 'a second thing to do: ' + ', '.join(second) if second else 'nothing but its one way of shooting: no fire mode, alt fire, second barrel or hit')
        say('19a', n, g['twin'] or g['works'] == 'fist', 'both hands have one' if g['works'] == 'fist' else 'there is a second one for the other hand' if g['twin'] else 'only one of it can be held')
        say('20', n, False, 'it has no place for an attachment') if not re.search(r'mountAt|Mounts\(|_Mount', s.code[n]) else say('20', n, True, 'it has places for attachments')
        say('22', n, 'glass' in g['has'], 'it has a mark that floats' if 'glass' in g['has'] else 'it has a sight line, but no floating mark and no scope')
    say('21', None, any('_attach' in f.lower() or '/part_' in f.lower() for f in s.names), 'attachments of its own in the pk3') if any('_attach' in f.lower() or '/part_' in f.lower() for f in s.names) else say('21', None, False, 'there is no attachment in it')
    say('9c', None, on('grab') in ('0', '1', '2') and not re.search(r'BT_USER\w+ *\| *BT_USE\b', zs), 'one button takes ammo, set in the options (%s as it comes)' % ({'0': 'Trigger', '1': 'Grip', '2': 'Use Key'}.get(on('grab'), '?')))
    # sounds of its own
    heard = {}
    for n in s.guns:
        for what in ('up', 'fire', 'rack', 'close') + (() if s.g[n]['works'] in ('saw', 'fist') else ('dry',)):
            if what == 'fire' and s.g[n]['missile'] or what in ('rack', 'close') and 'rack' not in s.g[n]['has'] or what in ('up', 'fire') and s.g[n]['works'] in ('saw', 'fist') and what == 'fire':
                continue
            to = s.sound(n, what)
            f = s.low.get(to.lower())
            heard.setdefault((what, hashlib.md5(s.z.read(f)).hexdigest() if f else to.lower()), []).append(n)
    for n in s.guns:
        same = sorted({'%s with %s' % (w, ', '.join(x for x in v if x != n)) for (w, _), v in heard.items() if w != 'dry' and n in v and len(v) > 1})
        say('16a', n, not same, 'shares no sound for being drawn, fired, opened or shut' if not same else 'the same sound: ' + '; '.join(same))
        if s.g[n]['works'] not in ('saw', 'fist'):
            to = s.sound(n, 'dry')
            say('16a', n, to.lower() in s.low, 'its empty click is a file of the set: %s' % to if to.lower() in s.low else 'its empty click is the game\'s: %s' % to)
        looped = [m for m in re.findall(r'A_StartSound\([^;]*CHANF_LOOP[^;]*;', s.code[n])]
        kind = s.g[n]['works'] == 'saw' and re.findall(r'A_StartSound\((\w+), CHAN_\w+, CHANF_LOOPING', zs)
        say('17', n, not looped, 'nothing of it is looped' if not looped and not kind else 'only the engine\'s own running sound is looped' if not looped else 'looped: ' + looped[0])
    # the page of options
    try:
        want = json.load(open(os.path.join(TOP, 'examples', 'vanilla', 'menu.json')))
        labels = [r['label'] for q in want['sections'] for r in q['rows']]
        mine = re.findall(r'^\s*(?:Option|Slider)\s+"([^"]+)"', s.menudef[s.menudef.find('OptionMenu "%s_Menu"' % s.prefix):s.menudef.find('OptionMenu "%s_Guns"' % s.prefix)], re.M)
        guns = {s.g[n]['tag'] for n in s.guns}
        lost, extra = [x for x in labels if x not in mine and x not in guns], [x for x in mine if x not in labels]
        say('17b', None, not lost and not extra, 'the page he passed (examples/vanilla/menu.json), row for row: %d rows' % len(mine) if not lost and not extra else 'not the page he passed. Missing: %s. Not on it: %s' % (', '.join(lost) or 'none', ', '.join(extra) or 'none'))
        bare = []
        for menu, body in re.findall(r'OptionMenu "(%s_\w+)"\s*\{(.*?)\n\}' % s.prefix, s.menudef, re.S):
            for label in re.findall(r'^\s*(?:Option|Slider)\s+"([^"]+)"', body, re.M):
                if 'RSTIP_%s_%s = "' % (menu, re.sub(r'\W', '', label)) not in s.lang:
                    bare.append(label)
        say('17c', None, not bare, 'every row has a tooltip' if not bare else 'no tooltip: ' + ', '.join(bare))
        off = [r['label'] for q in want['sections'] for r in q['rows'] if '%s_%s' % (s.p, r['id']) in s.cvars and
               float(s.cvars['%s_%s' % (s.p, r['id'])].replace('true', '1').replace('false', '0')) != float(r['default'])]
        say('17d', None, not off, 'every setting starts where the page he passed has it' if not off else 'they start another way than he passed: ' + ', '.join(off))
    except (OSError, ValueError) as e:
        say('17b', None, False, 'the page could not be read: %s' % e)
    number = re.search(r'(\d[\d.]*\d|\bTEST \d+)\s*$', s.title)
    say('17e', None, number and number[1].lower().replace(' ', '_') in os.path.basename(s.pk3).lower(), 'the page says "%s", and the file is %s' % (s.title, os.path.basename(s.pk3)))
    say('P11', None, 'Alt fire' in s.lang, 'what alt fire does is said on the page' if 'Alt fire' in s.lang else 'nothing says what alt fire does')
    raw = [os.path.basename(n) for n, t in s.zs.items() if '/' + s.p + '_' in '/' + n.lower() and re.search(r'^[^/\n]*\bp\.(Attack|Offhand)(Angle|Pitch|Roll)\b', t, re.M)]
    say('P13', None, not raw, 'hands are asked for by AttackDir and OffhandDir' if not raw else 'the bare controller is asked for in ' + ', '.join(raw))
    piv = re.findall(r'ModifyBobPivotLayer3D\([^)]*\)', zs)
    say('P14', None, 'ModifyBobLayer3D' in zs, 'the layer is kept from ModifyBobLayer3D' if 'ModifyBobLayer3D' in zs else 'no layer is kept')
    asked = set(re.findall(r'\bLayer\(p, \w+, "(\w+)"', zs)) - {'Show'}
    every = next((t for t in s.zs.values() if re.search(r'^class %s_Gun\b' % s.prefix, t, re.M)), '')
    lost = {n: sorted(x for x in asked if not re.search(r'^\s*%s:' % x, every + s.code[n], re.M)) for n in s.guns}
    lost = {k: v for k, v in lost.items() if v}
    say('P16', None, not lost, 'every gun has every state the kit asks for' if not lost else '; '.join('%s lacks %s' % (k, ', '.join(v)) for k, v in lost.items()))
    say('P34', None, re.search(r'\bPuff\(', zs), 'every particle goes through Puff(), which has a ceiling' if re.search(r'\bPuff\(', zs) else 'nothing holds the air under a ceiling')
    # the newest avatar inside
    av = os.path.join(d, 'read', 'RSQ_Avatar.pk3')
    if os.path.exists(av):
        import zipfile
        a = zipfile.ZipFile(av)
        have = {hashlib.md5(s.z.read(n)).hexdigest() for n in s.names if not n.endswith('/')}
        text = lambda n: '/' not in n and n.lower().endswith(('.txt', '.md'))
        lost = [n for n in a.namelist() if not n.endswith('/') and not text(n) and hashlib.md5(a.read(n)).hexdigest() not in have]
        say('18', None, not lost, 'the RSQ Avatar inside is the one on RSQ_UBQSeries main today: all %d of its files' % sum(not n.endswith('/') and not text(n) for n in a.namelist()) if not lost else 'its RSQ Avatar is not the newest: %d files differ, such as %s' % (len(lost), lost[0]))
    series(s, zs, say)
    note = os.path.join(d, 'HANDOVER.md')
    t = open(note).read() if os.path.exists(note) else ''
    for r, head, w in (('23', 'New', 'what is new and which button does it'), ('24', 'Not tried', 'what was not tried')):
        ok = re.search(r'^#+ %s\b.*\n+\S' % head, t, re.M | re.I)
        say(r, None, ok, '%s is written down (HANDOVER.md)' % w if ok else 'nobody wrote down %s: HANDOVER.md, under "%s"' % (w, head))
    return out


UBQ = os.environ.get('F2_UBQ', '/tmp/ubq')                     # a checkout of RSQ_UBQSeries: its scripts are enough
KNOWS = dict(Wheel='Wheel/zscript', LaserSight='LaserSight/zscript', Score='Score/zscript', VisualRewards='VisualRewards/pk3/zscript', GunCards='GunCards/zscript', DistanceGrab='DistanceGrab/zscript', Ballistics='Ballistics/zscript')


def series(s, zs, say):
    """18b: does the series find these guns? It goes by name, so the names are read out of both."""
    # what RSQ Melee takes for a fist (Melee/zscript/rsqml/gloves.zs, IsFist; core.zs, IsGloveName)
    def fist(c):
        for _ in range(6):
            if c.lower() in ('fist', 'melee_attacks', 'rsq_hands') or c.lower().startswith(('rsq_glove', 'spo_glove')):
                return True
            m = re.search(r'^class %s\s*:\s*(\w+)' % c, zs, re.M | re.I)
            if not m:
                return False
            c = m[1]
        return False
    hands = ['%s_%s' % (s.prefix, n) for n in s.guns if s.g[n]['works'] == 'fist'] + re.findall(r'^class (%s_FreeHand)\b' % s.prefix, zs, re.M)
    for c in hands:
        say('18b', None, fist(c), 'RSQ Melee %s %s for a fist' % ('takes' if fist(c) else 'does not take', c))
    if not os.path.isdir(UBQ):
        return
    for mod, where in KNOWS.items():
        t = ''
        for a, _, fs in os.walk(os.path.join(UBQ, where)):
            t += ''.join(open(os.path.join(a, f), errors='replace').read() for f in fs if f.lower().endswith(('.zs', '.zsc', '.txt')))
        if t:
            say('18b', None, s.prefix + '_' in t or None, 'RSQ %s knows this set by name' % mod if s.prefix + '_' in t else 'RSQ %s does not know this set by name: what still works shows only with it loaded' % mod)


# ================================================================ LAUNCH: the one launch, and the one left-handed
ROWS = (('it loads and comes up', '24a'), ('every bigger sound', '16'), ('never heard', '16'), ('on its way down', '8'), ('put away, nothing', '8'), ('comes back whole', '10'), ('the button reloads', '9'), ('aimed ', '13'), ('a shot aimed', '13'),
        ('a missile aimed', '13'), ('one hand:', '9e'), ('tossed up', '11'), ('a jerk works', '11'), (' pulls in ', '12'), ('pointed down', '9e'), ('smoke is blown', '15'), ('hand pulls the magazine', '9a'), ('takes a magazine from', '9a'),
        ('chamber still fires', '10'), ('hand racks it', '7'), ('hand loads', '9b'), ('puts', '9b'), ('hand works the pump', '8'), ('not shoot again until', '12'), ('drops open', '9'), ('it shuts', '9'), ('and it shoots again', '9'), ('barrels go', '12'),
        ('it shoots:', '24a'), ('it stops when', '24a'), ('pointed at is hurt', '24a'), ('a punch', '24a'), ('and with', '24a'), ('the bar cuts', '24a'), ('could not be played', '24a'), ('could be played', '24a'), ('can be held', '24a'))
CLIP = 9000


def by_launch(s, got, left, faults, launches):
    from . import gun as gunmod
    out = {}
    say = lambda r, n, ok, w: out.setdefault((r, n), []).append((None if ok is None else bool(ok), w))
    for n in s.guns:
        heard = set()
        for key, (rows, log) in got.items():
            if key.split()[0] != n:
                continue
            test = key.split()[1]
            heard |= set(re.findall(r'^HEARD t-?\d+ \S+?/\S+?/(?:x/)?(\S+)', log, re.M))
            for ok, w in rows:
                r = next((r for a, r in ROWS if a in w), '15' if test == 'playing' else '24a')
                say(r, n, ok, w)
                if test == 'playing' and r != '15':
                    say('15', n, ok, w)
                if test == 'playing' and 'smoke' not in w and s.g[n]['loading'] != 'belt':
                    say('11', n, ok, w)
            if test == 'reloading' and s.g[n]['works'] == 'slide':
                from .check import states
                q = states(log)
                if 'dry' in q and 'racked' in q:
                    say('7', n, q['dry']['locked'] == 1, 'it locks open on the last round' if q['dry']['locked'] else 'it does not lock open on the last round')
                    say('7', n, q['racked']['locked'] == 0 and q['racked']['rack'] < .5, 'it shuts on a fresh magazine, and has sprung back')
        if s.g[n]['works'] in ('pump', 'break'):
            say('12', n, None, 'it fires again once it is fed; how soon was not measured (the test plays with Fire Rate off)')
        if s.g[n]['modes'] == 'auto' and s.g[n]['works'] not in ('saw', 'fist'):
            if s.g[n]['tics'] <= 7:                               # (a slower one is pulled fast in the launch: onelaunch.quick)
                say('12', n, 35 / s.g[n]['tics'] >= 5 or s.cvars.get(s.p + '_rate', '0').strip() not in ('0', 'false') and s.g[n]['tics'] <= 7, 'held down it fires %.1f a second' % (35 / (s.g[n]['tics'] + (s.g[n].get('charge') or 0))))
        want = set(gunmod.needs(s.g[n]))
        lost = sorted(want - heard)
        say('16', n, not lost, 'all %d of its sounds were heard' % len(want) if not lost else 'never heard: ' + ', '.join(lost))
        if left:
            say('19', n, *left[0][n]) if n in left[0] else None
    say('24a', None, launches == 1 and not faults, 'one launch for the whole set%s' % ('' if not faults else '. The game says: ' + '; '.join(faults[:3])))
    say('P31', None, not faults, 'the game loads every script of it' if not faults else faults[0])
    return out


# ================================================================ putting it together
def home(s, d=None):
    d = d or os.path.join(TOP, 'cards', os.path.splitext(os.path.basename(s.pk3))[0])
    os.makedirs(d, exist_ok=True)
    return d


def load(f, d=None):
    return json.load(open(f)) if os.path.exists(f) else d


def grade(s, d, proofs):
    """{rule: {gun: dict(verdict, why=[(kind, ok, what)])}}. '*' is the set as a whole."""
    eyes, hims, exc = (load(os.path.join(d, f), []) for f in ('eyes.json', 'him.json', 'excused.json'))
    digest = {n: s.digest(n) for n in s.guns}
    digest['*'] = s.digest(None)
    maker = load(os.path.join(d, 'maker.json'), {}).get('made_by', '')
    card = {}
    for i, _, _, _, _ in rules():
        card[i] = {}
        for n in ['*'] if i in WHOLE_SET else s.guns:
            why = apart(i, s, None if n == '*' else n)
            if why:
                card[i][n] = dict(verdict=NOT, why=[('', True, why)])
                continue
            if i in SAME:
                continue
            got = [(k, ok, w) for k in (FILE, LAUNCH) for ok, w in proofs[k].get((i, None if n == '*' else n), [])]
            for e in eyes:
                if e['rule'] == i and e['gun'] in (n, 'all') and n in e['digest'] and e['digest'][n] == digest[n] and e['by'] != maker:
                    got.append((EYE, e['ok'], e['why'] + (' (%s)' % e['picture'] if e.get('picture') else '') + ', ' + e['by']))
            for e in hims:
                if e['rule'] == i and e['gun'] in (n, 'all') and e['digest'].get(n) == digest[n]:
                    got.append((HIM, e['ok'], '"%s" (%s)' % (e['words'], e['when'])))
            lost = [k for k in NEEDS.get(i, (EYE,)) if not any(g[0] == k for g in got)]
            v = FAIL if any(g[1] is False for g in got) else OPEN if lost or any(g[1] is None for g in got) else PASS
            got += [(k, None, 'no proof yet') for k in lost]
            for e in exc:
                if e['rule'] == i and e['gun'] in (n, 'all') and v != PASS:
                    v, got = EXCUSED, got + [(HIM, True, 'excused: "%s" (%s)' % (e['words'], e['when']))]
            card[i][n] = dict(verdict=v, why=got)
    for i, to in SAME.items():
        for n in card[i] or (['*'] if i in WHOLE_SET else s.guns):
            if n in card[i]:
                continue
        for n in card[to]:
            card[i].setdefault(n, dict(verdict=card[to][n]['verdict'], why=[('', None, 'the same as line %s' % to)]))
    return card


def count(card):
    out = {}
    for c in card.values():
        for v in c.values():
            out[v['verdict']] = out.get(v['verdict'], 0) + 1
    return out


def write(s, d, card):
    N = count(card)
    done = sum(all(v['verdict'] in (PASS, NOT, EXCUSED) for v in c.values()) for c in card.values())
    R = rules()
    head = ['# The card: %s' % (s.title or os.path.basename(s.pk3)), '', '`%s`, graded %s. Written by `python -m forge2.card`; the rules are his pages\' own words, all %d of them.' % (os.path.basename(s.pk3), time.strftime('%Y-%m-%d %H:%M'), len(R)), '',
            '**%s.** %d of %d lines have nothing left to do. Boxes: %s.' % ('MAY BE HANDED OVER' if gate(card) == [] else 'NOT TO BE HANDED OVER', done, len(R), ', '.join('%d %s' % (N.get(k, 0), k) for k in (PASS, FAIL, OPEN, EXCUSED, NOT))), '',
            'PASS has every proof it asks for. FAIL was looked at and is wrong. OPEN has no proof yet, which is not a pass.', '']
    sign = {PASS: 'ok', FAIL: '**X**', OPEN: '?', NOT: '-', EXCUSED: 'e'}
    head += ['## All of it at once', '', 'ok, **X** wrong, ? no proof yet, - does not apply, e excused by him.', '', '| Line | ' + ' | '.join(s.guns) + ' | set |', '|---|' + '---|' * (len(s.guns) + 1)]
    for r in R:
        c = card[r[0]]
        head.append('| %s | ' % r[0] + ' | '.join(sign[c[n]['verdict']] if n in c else '' for n in s.guns) + ' | %s |' % (sign[c['*']['verdict']] if '*' in c else ''))
    body, group = [''], None
    for i, g, t, must, how in R:
        if g != group:
            body += ['', '## ' + g, '']
            group = g
        body += ['**%s.** %s' % (i, t), '', '*%s*' % ', '.join(x for x in (must, how and 'judged: ' + how) if x), '']
        for n, v in card[i].items():
            body.append('- **%s** %s: %s' % (v['verdict'], 'the set' if n == '*' else n, '; '.join((('%s: ' % k) if k else '') + ('NO, ' if ok is False else '') + w for k, ok, w in v['why'])))
        body.append('')
    also = load(os.path.join(d, 'notes.json'), [])            # seen on the way, and no line asks about it: [{gun, what}]
    if also:
        body += ['', '## Seen on the way', '', 'Faults and causes the graders came on that no line asks about by itself.', ''] + ['- **%s**: %s' % (e['gun'], e['what']) for e in also]
    open(os.path.join(d, 'CARD.md'), 'w').write('\n'.join(head + body) + '\n')
    json.dump(dict(set=s.title, pk3=os.path.basename(s.pk3), sha=s.sha, guns=s.guns, when=time.strftime('%Y-%m-%d %H:%M'), rules=[list(r) for r in R], card=card, count=N), open(os.path.join(d, 'CARD.json'), 'w'), indent=1)
    print('%s: %s' % (os.path.basename(s.pk3), ', '.join('%d %s' % (N.get(k, 0), k) for k in (PASS, FAIL, OPEN, EXCUSED, NOT))))


def ask_eyes(s, d):
    """One page a gun: each line that eyes must judge, in his words, and the pictures there are."""
    to = os.path.join(d, 'read', 'eyes')
    os.makedirs(to, exist_ok=True)
    R = {r[0]: r for r in rules()}
    for n in s.guns:
        t = ['# %s (%s), of %s' % (n, s.g[n]['tag'], s.title), '', 'It takes the place of %s. %s' % (s.g[n]['replaces'], 'Loading: %s, works: %s.' % (s.g[n]['loading'], s.g[n]['works'])), '', 'Pictures:', '']
        t += ['- ' + os.path.join(d, 'pictures', f) for f in sorted(os.listdir(os.path.join(d, 'pictures'))) if f.startswith(n.lower() + '_')]
        sp = os.path.join(d, 'read', 'drawn_%s.png' % n.lower())
        t += ['- %s (the game\'s own drawing of it: for you, never copied anywhere)' % sp] * os.path.exists(sp) + ['', 'Judge each of these lines, for this gun:', '']
        for i, need in NEEDS.items():
            if EYE in need and i not in WHOLE_SET and not apart(i, s, n):
                t += ['**%s.** %s' % (i, R[i][2]), '', '*judged: %s*' % (R[i][4] or 'by eye'), '']
        open(os.path.join(to, n + '.md'), 'w').write('\n'.join(t))
    print('%d pages in %s' % (len(s.guns), to))


HIS = {'25', '17b', '18a', '18b'}                       # what only he can say, after it is in his hands


def gate(card, finished=False):
    """What stands between this set and him. finished: nothing may be open at all, his own lines too."""
    return [(i, n, v['verdict']) for i, c in card.items() for n, v in c.items() if v['verdict'] == FAIL or v['verdict'] == OPEN and (finished or i not in HIS or any(k != HIM and ok is None for k, ok, _ in v['why']))]


def known(s, d):
    got = load(os.path.join(d, 'read', 'launch.json'))
    L = {}
    if got and got['sha'] == s.sha:
        L = by_launch(s, got['tests'], got['left'], got['faults'], got['launches'])
    return {FILE: by_file(s, d), LAUNCH: L}


def main(a):
    if a[0] == 'lock':
        return lock(a[1])
    bad = whole()
    if bad:
        raise SystemExit('NOTHING IS GRADED: %s.\nThe list is his. Put it back, or write down his words for the change: python -m forge2.card lock "<his words>"' % bad)
    s = Shipped(a[1])
    d = home(s)
    os.makedirs(os.path.join(d, 'read'), exist_ok=True)
    if a[0] in ('him', 'excuse'):
        rule, gun = a[2], a[3]
        assert rule in {r[0] for r in rules()} and (gun == 'all' or gun in s.guns), 'no such line or gun'
        f = os.path.join(d, 'him.json' if a[0] == 'him' else 'excused.json')
        e = dict(rule=rule, gun=gun, words=a[-1], when=time.strftime('%Y-%m-%d %H:%M'), digest={**{n: s.digest(n) for n in s.guns}, '*': s.digest(None)})
        if a[0] == 'him':
            e['ok'] = a[4] == 'yes'
        json.dump(load(f, []) + [e], open(f, 'w'), indent=1)
    if a[0] == 'eyes':
        return ask_eyes(s, d)
    if a[0] == 'saw':
        f = os.path.join(d, 'eyes.json')
        digest = {**{n: s.digest(n) for n in s.guns}, '*': s.digest(None)}
        new = [dict(e, by=a[2], when=time.strftime('%Y-%m-%d %H:%M'), digest=digest) for x in a[3:] for e in json.load(open(x))]
        old = [e for e in load(f, []) if not any((e['rule'], e['gun']) == (q['rule'], q['gun']) for q in new)]
        json.dump(old + new, open(f, 'w'), indent=1)
    if a[0] == 'grade':
        from . import evidence, ready
        ready.stop([])
        evidence.gather(s, d)
    card = grade(s, d, known(s, d))
    write(s, d, card)
    if a[0] == 'gate':
        stop = gate(card)
        for i, n, v in stop[:400]:
            print('  %-5s %s %s' % (v, i, '' if n == '*' else n))
        print('%d things stand in the way' % len(stop) if stop else 'It may be handed over')
        return bool(stop)


if __name__ == '__main__':
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1:]))
