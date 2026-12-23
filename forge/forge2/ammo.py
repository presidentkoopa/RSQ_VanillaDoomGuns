"""Ammo shown on the gun: put into a pack that is built.    python -m forge2.ammo <pack.pk3> <new.pk3> ["<the menu's title>"]

The figures are flat shapes of light beside the gun (kit/ammo.npz, made by forge2/ammo_glyphs.py), a layer of the gun's own like its trigger: no model is touched and nothing is baked. What shows when is in
kit/gun.zs, Signs. The kit's scripts in the pack are brought up to now first (forge2/patch.py). Menu rows: Ammo Display (which look: this one, the big arc, and the six of forge2/ammo_looks.py), Ammo Font, Ammo Color...
The owner, 2026-12-23: "a dead-space style display"; "it can start green or blue or white when full ... so long as it goes yellow and red"; the series' own font, and the first one as a choice."""
import io
import os
import re
import sys
import zipfile

import numpy as np

from .ammo_looks import MINE, frame_picture, looks

HERE = os.path.dirname(os.path.abspath(__file__))
HUES = [(255, 0, 0), (0, 255, 0), (0, 0, 255)]                # the three lights every shade is mixed from (gun.zs, SignColour)
BIG, SMALL = (2.10, 2.25, 3.10), (.95, 1.00, 1.25)            # how high the figures stand, a font each (gun.zs has the same)
WORD, WORDS = .66, ['SHELLS', 'BULLETS', 'ROCKETS', 'CELLS', 'RELOAD', 'SHOTS']
OF = dict(Pistol=1, Shotgun=0, Super=0, Chaingun=1, Rocket=2, Plasma=3, Bfg=5)
MARKS = dict(Pistol=14, Shotgun=8, Super=2, Chaingun=10, Rocket=10, Plasma=10, Bfg=10)
AT_X, SIZE = dict(Pistol=1.5), dict(Pistol=.62)
A, B = np.array((.042, -.999, 0)), np.array((.295, .012, .955))
B_, G_ = .25, .8                                              # on the picture: the bright column and the dim one


def wide(D, f, k):
    return min(3.3, WORD * float(D['%d_w%d_w' % (f, k)]))


def shapes(D, keys, high, glow, flip=True):
    """One model, a frame a glyph and then each again turned round; the ones that are not shown are a point."""
    P, T, U, own, o = [], [], [], [], 0
    for i, k in enumerate(keys):
        v, h = D[k + '_v'], high[i]
        P.append(np.c_[(v[:, 0] - float(D[k + '_w']) / 2) * h, (v[:, 1] - .5) * h])
        T.append(D[k + '_t'] + o), U.append(np.c_[np.full(len(v), glow) if np.ndim(glow) == 0 else glow[o:o + len(v)], 1 - v[:, 1]]), own.append((o, o + len(v)))
        o += len(v)
    F = []
    for way in (1, -1)[:2 if flip else 1]:
        for a, b in own:
            q = np.zeros((o, 2))
            q[a:b] = P[own.index((a, b))] * (way, 1)
            F.append(q)
    return F, np.concatenate(T), np.concatenate(U)


def ring(n):
    """The arc, a frame for every number of marks lit, from the bottom; a mark that is out is a hair. And the line between the two numbers."""
    F, T, U = [], [], []
    for lit in range(n + 1):
        q = []
        for k in range(n):
            a0, a1 = 112 + k * 136 / n + min(1.6, 30 / n), 112 + (k + 1) * 136 / n - min(1.6, 30 / n)
            r0, r1 = (3.18, 3.60) if k < lit else (3.36, 3.46)
            for a in np.radians(np.linspace(a0, a1, max(3, 36 // n))):
                q += [(np.cos(a) * r0, -np.sin(a) * r0), (np.cos(a) * r1, -np.sin(a) * r1)]
        q += [(3.72, -1.9), (3.77, -1.9), (3.72, 1.9), (3.77, 1.9)]
        F.append(np.array(q))
    m = max(3, 36 // n)
    for k in range(n):
        for i in range(m - 1):
            o = 2 * (k * m + i)
            T += [(o, o + 1, o + 2), (o + 1, o + 3, o + 2)]
    o = 2 * n * m
    T += [(o, o + 1, o + 2), (o + 1, o + 3, o + 2)]
    U = np.c_[np.r_[np.full(o, B_), np.full(4, G_)], np.full(o + 4, .5)]
    return F, np.array(T), U


def picture(c):
    from PIL import Image
    a = np.zeros((128, 16, 3))
    y = np.arange(128)
    lines = np.where(y % 9 < 2, .62, 1.0) * np.linspace(1.0, .86, 128)
    c = np.array(c, float) / 255
    a[:, :8] = (c * lines[:, None])[:, None]
    a[:, 8:] = (c * .55)[None, None]
    a[:, 14:] = (c * .13)[None, None]                          # a breath of light, for a pane
    f = io.BytesIO()
    Image.fromarray((a * 255).astype(np.uint8)).save(f, 'PNG')
    return f.getvalue()


def others(z, S, P, p, path, guns, D, new, md, md3, names, L):
    """The six looks of forge2/ammo_looks.py: their models, which sprite is which, and a line for each gun (gun.zs, SignLoad)."""
    import tempfile
    from . import mesh, pack
    taken = {os.path.basename(n)[:4] for n in z.namelist() if n.startswith('sprites/')} | set(names)
    free = (S + a + b for a in 'BCDEKMNOPQRSTUV' for b in '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ' if S + a + b not in taken)
    table, recs, made = {}, [], {}
    new[path + 'ammo_frame.png'] = frame_picture()

    def write(name, F, N, U, T, tex):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'x.md3')
            mesh.write_md3_tris(f, [('ammo', np.array(F), np.array([N] * len(F)), U, T)], tex)
            new[path + name] = open(f, 'rb').read()

    def flats(name, F, n):
        """Frames of flat light. A frame with fewer pieces has the rest of them folded to a point."""
        m = max(len(f.V) for f in F)
        big = next(f for f in F if len(f.V) == m)
        V = [np.array(f.V + [f.V[0]] * (m - len(f.V))) for f in F]
        same = all(f.U == big.U[:len(f.U)] for f in F)
        T = np.array(big.T)
        if same:
            U = np.array(big.U)
        else:                                                   # a piece that goes from bright to dim: both are there, and the one that is not wanted is a point
            U = np.array([(.25, v) for _, v in big.U] + [(.8, v) for _, v in big.U])
            V = [np.concatenate([np.where(np.array([u for u, _ in f.U])[:, None] < .5, q, q[:1]), np.where(np.array([u for u, _ in f.U])[:, None] >= .5, q, q[:1])]) for f, q in zip(F, V)]
            T = np.r_[T, T + m]
        T = np.r_[T, T[:, ::-1]]
        write(name, V, np.repeat(np.asarray(n, float)[None], len(U), 0), U, T, 'ammo.png')
    for st in range(6):                                          # L 3, H 9, I 9, J 9, gauge 3, line 3, frame 1
        table[st] = ['TNT1'] * 37
    use = lambda st, i, n: [table[st].__setitem__(i + k, table[st][i + k] if table[st][i + k] != 'TNT1' else next(free)) for k in range(n)]
    for g in guns:
        V = []
        for k in ('body', 'charge', 'spin'):
            f = path + '%s_%s.md3' % (g.lower(), k)
            if f in z.namelist():
                with tempfile.TemporaryDirectory() as d:
                    q = os.path.join(d, 'x.md3')
                    open(q, 'wb').write(z.read(f))
                    V += [v[t].astype(float) for _, v, t, _ in mesh.read_md3(q)]
        cls = ['%s_%s' % (P, g)] + (['%s_%sTwin' % (P, g)] if 'zscript/%s_%stwin.zs' % (p, g.lower()) in z.namelist() else [])
        show = lambda spr, m, skin, frames: md.extend(pack.block(path[:-1], c, [(m, [skin])], [(spr, L[i], [f]) for i, f in frames]) for c in cls)
        for key, o in looks(g, np.concatenate(V)).items():
            if isinstance(o, int):
                recs.append((g, key, '@%d' % o))
                continue
            st, n = key % 10, 'ammo%d_%s' % (key, g.lower())
            big, small = o.get('big', (0, 0)), o.get('small')
            size = o['s'] if isinstance(o['s'], tuple) else (o['s'],) * 3
            recs.append((g, key, ' '.join('%.3f' % v for v in (*o['C'], *o['A'], *o['B'], *size, *big, *(small or (0, 0)))) + ' %d %d %d %d' % (o['d'], o.get('ride', 0), bool(small), o.get('pad', 0))))
            face = np.cross(o['A'], o['B'])
            at = 10 if key >= 10 else 0                          # its frames, when something is on top, come after the others
            for what, i in (('decor', 0), ('gauge', 30), ('line', 33)):
                if not o.get(what):
                    continue
                use(st, i, 3)
                flats('%s_%s.md3' % (n, what), o[what], face)
                for c in range(3):
                    show(table[st][i + c], '%s_%s.md3' % (n, what), 'ammo_%d.png' % c, [(k + at, k) for k in range(len(o[what]))])
            if o.get('metal'):
                use(st, 36, 1)
                MV, MN, MU, MT = o['metal'].done()
                write(n + '_frame.md3', [np.r_[MV, MV]], np.r_[MN, MN], np.r_[MU, MU], np.r_[MT, MT[:, ::-1] + len(MV)], 'ammo_frame.png')
                show(table[st][36], n + '_frame.md3', 'ammo_frame.png', [(0, 0)])
            if o.get('noglow') or key >= 10:
                continue
            for kind, i, high in (('big', 3, BIG), ('small', 12, SMALL))[:2 if small else 1]:
                use(st, i, 9)
                for f in range(3):
                    A_, B2 = o['A'], o['B']
                    code = (kind, f, tuple(np.round(np.r_[A_, B2, size[f]], 4)))
                    if code not in made:
                        made[code] = 'ammo_%s%d_%d.md3' % (kind, f, len(made))
                        F, T, U = shapes(D, ['%d_%d' % (f, q) for q in range(10)], [high[f]] * 10, B_)
                        write(made[code], [q[:, :1] * A_ * size[f] + q[:, 1:] * B2 * size[f] for q in F], np.repeat(face[None], len(U), 0), U, np.r_[T, T[:, ::-1]], 'ammo.png')
                    for c in range(3):
                        show(table[st][i + f * 3 + c], made[code], 'ammo_%d.png' % c, [(k, k) for k in range(20)])
    names += [n for t in table.values() for n in t if n != 'TNT1']
    return table, recs


def add(src, out, title=None):
    from . import mesh, pack, patch
    import tempfile
    z = zipfile.ZipFile(src)
    p = re.search(r'zscript/(\w+?)_gun\.zs', z.read('zscript.txt').decode())[1]
    P, D, new = p.upper(), np.load(os.path.join(HERE, 'kit', 'ammo.npz')), {}
    S = re.search(r'const L_HAND.*', z.read('zscript/%s_gun.zs' % p).decode()) and re.search(r'"?(\w\w)XG', z.read('zscript/%s_extras.zs' % p).decode())[1]
    path, guns = 'models/%s/' % p, [g for g in OF if 'zscript/%s_%s.zs' % (p, g.lower()) in z.namelist()]
    n = np.cross(A, B)

    def md3(name, F, T, U, s):
        V = [np.array([A * q[0] * s + B * q[1] * s for q in f]) for f in F]
        T = np.r_[T, T[:, ::-1]]                              # seen from both sides
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'x.md3')
            mesh.write_md3_tris(f, [('ammo', np.array(V), np.array([np.repeat(n[None], len(U), 0)] * len(V)), U, T)], 'ammo.png')
            new[path + name] = open(f, 'rb').read()
    for tag, s in {('_s' if x < 1 else ''): x for x in [1.0] + [SIZE.get(g, 1.0) for g in guns]}.items():
        for f in range(3):
            md3('ammo%s_big%d.md3' % (tag, f), *shapes(D, ['%d_%d' % (f, i) for i in range(10)], [BIG[f]] * 10, B_), s)
            md3('ammo%s_small%d.md3' % (tag, f), *shapes(D, ['%d_%d' % (f, i) for i in range(10)], [SMALL[f]] * 10, B_), s)
            high = [(4.6 if k == 4 else wide(D, f, k)) / float(D['%d_w%d_w' % (f, k)]) for k in range(6)]
            md3('ammo%s_word%d.md3' % (tag, f), *shapes(D, ['%d_w%d' % (f, k) for k in range(6)], high, np.where(np.concatenate([np.full(len(D['%d_w%d_v' % (f, k)]), k == 4) for k in range(6)]), B_, G_)), s)
    for g in guns:
        md3('ammo_ring_%s.md3' % g.lower(), *ring(MARKS[g]), SIZE.get(g, 1.0))
    for c in range(3):
        new[path + 'ammo_%d.png' % c] = picture(HUES[c])
    # ---- which frame is which, for every gun and the one in the other hand
    L, md = 'ABCDEFGHIJKLMNOPQRSTU', []
    for g in guns:
        t = '_s' if g in SIZE else ''
        for cls in ['%s_%s' % (P, g)] + (['%s_%sTwin' % (P, g)] if 'zscript/%s_%stwin.zs' % (p, g.lower()) in z.namelist() else []):
            for c in range(3):
                skin = ['ammo_%d.png' % c]
                md.append(pack.block(path[:-1], cls, [('ammo_ring_%s.md3' % g.lower(), skin)], [(S + 'L' + 'ABC'[c], L[k], [k]) for k in range(MARKS[g] + 1)]))
                for f in range(3):
                    ch = chr(65 + f * 3 + c)
                    md.append(pack.block(path[:-1], cls, [('ammo%s_big%d.md3' % (t, f), skin)], [(S + 'H' + ch, L[k], [k]) for k in range(20)]))
                    md.append(pack.block(path[:-1], cls, [('ammo%s_small%d.md3' % (t, f), skin)], [(S + 'I' + ch, L[k], [k]) for k in range(20)]))
                    md.append(pack.block(path[:-1], cls, [('ammo%s_word%d.md3' % (t, f), skin)], [(S + 'J' + ch, L[k + 10 * m], [k + 6 * m]) for m in (0, 1) for k in range(6)]))
    names = [S + 'L' + c for c in 'ABC'] + [S + k + chr(65 + i) for k in 'HIJ' for i in range(9)]
    arc = names[:3] + names[3:30] + ['TNT1'] * 7
    table, recs = others(z, S, P, p, path, guns, D, new, md, md3, names, L)
    table[6] = arc
    new['MODELDEF.%sammo' % p] = ('// the ammo display: written by forge2/ammo.py\n' + '\n'.join(md)).encode()
    for s in names:
        for l in L:
            new['sprites/%s%s0.png' % (s, l)] = pack.blank()
    # ---- where it hangs: beside the widest of the gun, on the free hand's side, a little over its top
    spots = []
    for g in guns:
        V = []
        for k in ('body', 'charge', 'spin'):
            if path + '%s_%s.md3' % (g.lower(), k) in z.namelist():
                with tempfile.TemporaryDirectory() as d:
                    f = os.path.join(d, 'x.md3')
                    open(f, 'wb').write(z.read(path + '%s_%s.md3' % (g.lower(), k)))
                    V += [q[1] for q in mesh.read_md3(f)]
        V, x, s = np.concatenate(V), AT_X.get(g, 9.0), SIZE.get(g, 1.0)
        near = V[(V[:, 0] > x - 40) & (V[:, 0] < x + 8)]
        at = (x, np.percentile(near[:, 1], 99.8) + 12.4 * s, np.percentile(near[:, 2], 99.8) + 2.2 * s)
        spots.append((g, '%.2f %.2f %.2f %.2f %d %d' % (*at, s, MARKS[g], OF[g])))
        print('  %-9s %s' % spots[-1])
    new['zscript/%s_ammo.zs' % p] = ('''// The ammo display's places and pictures: written by forge2/ammo.py, do not edit. What shows when: %s_gun.zs, Signs.
class %s_SignSpots : Service
{
	override String GetString(String request, String stringArg, int intArg, double doubleArg, Object objectArg, Name nameArg)
	{
		if (request == "names") switch (intArg)
		{
%s		}
		if (request == "mine")
		{
%s			return "2";
		}
		if (request == "look")
		{
%s			return "";
		}
		if (request != "spot") return "";
%s		return "";
	}
}
class %s_SignNames : Actor
{
	States
	{
	Names:
%s		Stop;
	}
}
''' % (p, P, ''.join('\t\tcase %d: return "%s";\n' % (k, ' '.join(v)) for k, v in sorted(table.items())), ''.join('\t\t\tif (objectArg is "%s_%s") return "%d";\n' % (P, g, v) for g, v in MINE.items() if g in guns),
       ''.join('\t\t\tif (intArg == %d && objectArg is "%s_%s") return "%s";\n' % (k, P, g, v) for g, k, v in recs), ''.join('\t\tif (objectArg is "%s_%s") return "%s";\n' % (P, g, v) for g, v in spots), P, ''.join('\t\t%s %s 0;\n' % (s, L) for s in names))).encode()
    t = z.read('zscript.txt').decode()
    inc = '#include "zscript/%s_ammo.zs"\n' % p
    new['zscript.txt'] = (t if inc in t else t.replace('#include "zscript/%s_fx.zs"\n' % p, '#include "zscript/%s_fx.zs"\n' % p + inc)).encode()
    # ---- settings and the two rows, at the top with whose hands
    cv, mn, la = (z.read(f + '.txt').decode() for f in ('CVARINFO', 'MENUDEF', 'LANGUAGE'))
    if p + '_ammo_show' not in cv:
        cv = cv.rstrip('\n') + '\nuser int %s_ammo_show = 1;\nuser int %s_ammo_font = 0;\nuser color %s_ammo_color = "1a ff 48";\nuser bool %s_ammo_warn = true;\nuser bool %s_ammo_breathe = true;\n' % (p, p, p, p, p)
        a = '\tOption "VR Hands", "%s_hands", "%s_MHands"\n' % (p, P)
        assert mn.count(a) == 1, 'the menu has no row for the hands'
        mn = mn.replace(a, a + '\tOption "Ammo Display", "%s_ammo_show", "%s_MAmmoLook"\n\tOption "Ammo Font", "%s_ammo_font", "%s_MAmmoFont"\n\tColorPicker "Ammo Color", "%s_ammo_color"\n\tOption "Ammo Warning Colors", "%s_ammo_warn", "OnOff"\n\tOption "Ammo Breathing", "%s_ammo_breathe", "OnOff"\n' % (p, P, p, P, p, p, p))
        a = 'OptionValue "%s_MRate"' % P
        assert mn.count(a) == 1
        mn = mn.replace(a, 'OptionValue "%s_MAmmoLook"\n{\n\t0, "Off"\n\t1, "Mixed"\n\t2, "Small Box"\n\t3, "Number in the Gun"\n\t4, "Screen"\n\t5, "Side Counter"\n\t6, "Light Bar"\n\t7, "Number on a Line"\n\t8, "Big Arc"\n}\nOptionValue "%s_MAmmoFont"\n{\n\t0, "RSQ"\n\t1, "Ermac"\n\t2, "Clean"\n}\n' % (P, P) + a)
        k = 'RSTIP_%s_Menu_' % P
        la = la.rstrip('\n') + '\n' + ''.join('%s%s = "%s";\n%s%s_D = "%s";\n%s%s_V = "%s";\n' % (k, r, tip, k, r, d, k, r, v) for r, tip, d, v in (
            ('AmmoDisplay', 'How the gun shows what is loaded. Mixed: each gun has the look that suits it.', 'Mixed', '1'),
            ('AmmoColor', 'Pick any color. This is the color when full.', 'Green', '1a ff 48'),
            ('AmmoWarningColors', 'Sinks through yellow and orange to red as the gun runs dry. Off: it keeps your color.', 'On', '1'),
            ('AmmoBreathing', 'The display breathes slowly, and faster as the gun runs dry.', 'On', '1'),
            ('AmmoFont', 'The figures of the ammo display.', 'RSQ', '0')))
    if p + '_parts_from' in cv and 'Attachments From' not in mn and '_Holo.' not in mn:       # the set has attachments: where they come from
        a = '\tOption "Ammo Breathing", "%s_ammo_breathe", "OnOff"\n' % p
        mn = mn.replace(a, a + '\tOption "Attachments From", "%s_parts_from", "%s_MPartsFrom"\n' % (p, P))
        mn = mn.replace('OptionValue "%s_MAmmoLook"' % P, 'OptionValue "%s_MPartsFrom"\n{\n\t0, "The Start"\n\t1, "Big Monsters"\n}\nOptionValue "%s_MAmmoLook"' % (P, P))
        la = la.rstrip('\n') + '\n' + ''.join('RSTIP_%s_Menu_AttachmentsFrom%s = "%s";\n' % (P, k, v) for k, v in (('', 'The Start: you have all of them. Big Monsters: the strong ones drop them.'), ('_D', 'The Start'), ('_V', '0')))
    if title:
        mn, c = re.subn(r'(OptionMenu "\w+_Menu"\s*\{[^}]*?Title ")[^"]*"', lambda m: m[1] + title + '"', mn, count=1)
        assert c == 1
    new.update({'CVARINFO.txt': cv.encode(), 'MENUDEF.txt': mn.encode(), 'LANGUAGE.txt': la.encode()})
    cr = z.read('CREDITS.txt').decode()
    if 'JDUI' not in cr:
        new['CREDITS.txt'] = (cr.rstrip('\n') + '\n\nThe ammo display: its figures are drawn after the JFO font (JDUI by Zedas, edit by Blackmore1014) and Ermac\'s holo digits, both as RSQ Gun Cards has them, and Roboto Condensed (Google, Apache 2.0).\n').encode()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as o:
        for i in z.infolist():
            if not i.is_dir():
                o.writestr(i, new.pop(i.filename) if i.filename in new else z.read(i))
        for f, d in new.items():
            o.writestr(f, d)
    patch.main(out)
    print(out, '%.0f MB' % (os.path.getsize(out) / 1e6))


if __name__ == '__main__':
    add(*sys.argv[1:4])
