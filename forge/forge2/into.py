"""One gun made again, put into a set that is there. The other guns keep every file they have.

    python -m forge2.into <the set.pk3> <a build of the one gun: out/pk3> <Gun> <new.pk3> "<the menu's title>"

The build is `python -m forge2.gun <the set's design> -o out --only <gun>`. What goes over: its models and pictures, its MODELDEF blocks, its script, the kit's script (newer than the set's; the
guns that were not made again are read by it as they are), new settings, the new menu rows. The hands made for the old one stay (Gun(keep=)): gloves in one model for all guns, gauntlets a model a gun.
RSQ Avatar's arms and Doomguy's hands are not put in here: avatar/arms_pack.py in RSQ_VanillaDoomGuns does that, between the two halves of this (step=models, then step=script)."""
import os
import re
import sys
import zipfile

BLOCK = re.compile(r'(?ms)^Model (\S+)\n\{.*?^\}\n?')


def blocks(t):
    return [(m[1], m[0]) for m in BLOCK.finditer(t)]


def models(src, made, gun, out, press=6):
    """Its body in, its old body out; everything else in the pack as it was."""
    z, n = zipfile.ZipFile(src), gun.lower()
    md, new = z.read('MODELDEF.txt').decode(), open(os.path.join(made, 'MODELDEF.txt')).read()
    p = re.search(r'Model (\w+)_%s\n' % gun, new)[1]
    path = 'models/%s/' % p.lower()
    own = {'%s_%s%s' % (p, gun, x) for x in ('', 'Casing', 'Mag')}
    hand = lambda b: 'models/rsqav' in b                       # a gauntlet: made before, kept
    keep = [b for c, b in blocks(md) if not (c in own and not hand(b)) and '"%s_held.md3"' % n not in b]
    old = [b for c, b in blocks(md) if c in own and hand(b)]
    add = [b for c, b in blocks(new) if c in own or c == '%s_%sTwin' % (p, gun)]
    # what he carries, drawn with the gauntlet: the old block, the new picture
    carried = [b.replace(n + '.jpg', n + '.png') for c, b in blocks(md) if '"%s_held.md3"' % n in b]
    # the second gun's gauntlet: the first one's, its faces turned (the engine mirrors the off hand)
    twin = []
    for b in old:
        if '_main' in b and ('%s_%sTwin' % (p, gun)) in new:
            b = b.replace('Model %s_%s\n' % (p, gun), 'Model %s_%sTwin\n' % (p, gun), 1)
            twin.append(b.replace('_main_l.md3', '_MAIN.md3').replace('_main.md3', '_main_l.md3').replace('_MAIN.md3', '_main.md3'))
    head = md[:md.index('Model ')]
    put = {'MODELDEF.txt': (head + '\n'.join(keep + add + carried + twin) + '\n').encode()}
    gone = {path + n + x for x in ('.jpg', '_fx.jpg', '_n.jpg', '_case.png')}
    M = os.path.join(made, path)
    for f in sorted(os.listdir(M)):
        if f.startswith(n + '_') or f.startswith(n + '.'):
            if f in (n + '_hand.png', n + '_off_hand.png', n + '_carry_hand.png', n + '_held.iqm'):
                continue                                       # the gloves': one model for all the guns, posed on the old one
            put[path + f] = open(os.path.join(M, f), 'rb').read()
    for a, b in (('GLDEFS.txt', 'GLDEFS.txt'),):
        t = z.read(a).decode()
        t = re.sub(r'(?ms)^material texture "%s%s\.jpg"\n\{.*?^\}\n' % (re.escape(path), n), '', t)
        g = open(os.path.join(made, b)).read()
        put[a] = (t.rstrip() + '\n\n' + '\n'.join(re.findall(r'(?ms)^material texture "%s%s\.png"\n\{.*?^\}\n?' % (re.escape(path), n), g))).encode()
    for r, _, fs in os.walk(os.path.join(made, 'shaders', 'f2')):
        for f in fs:
            put['shaders/f2/' + os.path.relpath(os.path.join(r, f), os.path.join(made, 'shaders', 'f2')).replace(os.sep, '/')] = open(os.path.join(r, f), 'rb').read()
    have = {x.lower() for x in z.namelist()}
    for f in os.listdir(os.path.join(made, 'sprites')):
        if 'sprites/' + f.lower() not in have:
            put['sprites/' + f] = open(os.path.join(made, 'sprites', f), 'rb').read()
    write(z, put, gone, out, press)


def script(src, made, gun, out, title, menu=(), press=6):
    """The kit's script, the gun's, settings and rows. menu: [(what the pack's MENUDEF or LANGUAGE says, what it is to say)]"""
    z = zipfile.ZipFile(src)
    Z = os.path.join(made, 'zscript')
    t = z.read('zscript.txt').decode()
    p = re.search(r'zscript/(\w+?)_gun\.zs', t)[1]
    put = {'zscript/' + f: open(os.path.join(Z, f), 'rb').read() for f in os.listdir(Z)}
    order = re.findall(r'"zscript/(\S+)"', open(os.path.join(made, 'zscript.txt')).read())
    kit = [f for f in order if not f.startswith('%s_%s' % (p, gun.lower()))]
    rest = [f for f in re.findall(r'"zscript/(\S+)"', t) if f not in kit]
    i = rest.index('%s_%s.zs' % (p, gun.lower())) + 1
    twin = '%s_%stwin.zs' % (p, gun.lower())
    if twin in order and twin not in rest:
        rest.insert(i, twin)
    put['zscript.txt'] = ('version "4.14"\n' + ''.join('#include "zscript/%s"\n' % f for f in kit + rest)).encode()
    cv = z.read('CVARINFO.txt').decode()
    has = set(re.findall(r'(\w+)\s*(?:=|;)', cv))
    more = [l for l in open(os.path.join(made, 'CVARINFO.txt')).read().splitlines() if re.search(r'(\w+)\s*(?:=|;)', l) and re.search(r'(\w+)\s*(?:=|;)', l)[1] not in has]
    put['CVARINFO.txt'] = (cv.rstrip() + '\n' + '\n'.join(more) + '\n').encode()
    mi = z.read('MAPINFO.txt').decode()
    P = p.upper()
    if P + '_PartsGame' not in mi and '%s_items.zs' % p in order:
        mi = mi.replace('AddEventHandlers = "%s_Game"' % P, 'AddEventHandlers = "%s_Game", "%s_PartsGame"' % (P, P))
    put['MAPINFO.txt'] = mi.replace('"%s_%s",' % (P, gun), '"%s_%s", "%s_%sTwin",' % (P, gun, P, gun), 1).encode()
    snd, new = z.read('SNDINFO.txt').decode(), open(os.path.join(made, 'SNDINFO.txt')).read()
    put['SNDINFO.txt'] = (snd.rstrip() + '\n' + '\n'.join(l for l in new.splitlines() if re.search('/parts/|/magslap|/magdrop', l) and l not in snd) + '\n').encode()
    for f in os.listdir(os.path.join(made, 'sounds')):
        if f.startswith('parts_') or re.search('_magslap|_magdrop', f):
            put['sounds/' + f] = open(os.path.join(made, 'sounds', f), 'rb').read()
    h = z.read('RSQAVHND.txt').decode() if 'RSQAVHND.txt' in z.namelist() else ''
    if h and '%s_%sTwin' % (P, gun) not in h:                  # the second one is in the other hand: the first one's wrist, which the avatar mirrors
        h = h.rstrip('\n') + '\n' + '\n'.join(l.replace('%s_%s ' % (P, gun), '%s_%sTwin ' % (P, gun)).replace(' mainglove ', ' offglove ').replace(' main ', ' off ') for l in h.splitlines() if re.match(r'%s_%s (main|mainglove) ' % (P, gun), l)) + '\n'
        put['RSQAVHND.txt'] = h.encode()
    for f in ('MENUDEF.txt', 'LANGUAGE.txt'):
        q = z.read(f).decode()
        if f == 'MENUDEF.txt':
            q, k = re.subn(r'(OptionMenu "\w+_Menu"\s*\{[^}]*?Title ")[^"]*"', lambda m: m[1] + title + '"', q, count=1)
            assert k == 1, 'the menu has no title'
        for g, a, b in menu:
            if g == f:
                assert q.count(a) == 1, '%s: %d of %r' % (f, q.count(a), a)
                q = q.replace(a, b)
        put[f] = q.encode()
    write(z, put, (), out, press)


def write(z, put, gone, out, press=6):
    assert not os.path.exists(out), out + ' is there already'
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=press) as o:
        for i in z.infolist():
            if i.is_dir() or i.filename in gone:
                continue
            o.writestr(i, put.pop(i.filename) if i.filename in put else z.read(i))
        for f, d in put.items():
            o.writestr(f, d)
    print('%s  %.1f MB' % (out, os.path.getsize(out) / 1e6))
