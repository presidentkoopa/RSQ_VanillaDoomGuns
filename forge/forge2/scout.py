"""Look a mod over before making anything for it.    python -m forge2.scout <mod.pk3|.wad|.zip|.7z> [iwad.wad ...] -o <folder>

Reads it, changes nothing, runs nothing. The first file is the mod; the others are what it stands on (doom2.wad, heretic.wad), for the palette, the sprites and
the textures it uses but does not carry. Writes:

    weapons.png    every weapon: its pickup, its icon, its held frames in the order its states show them
    places.png     every weapon beside the walls and floors of the first level that has it: what belongs with it
    models.png     the 3D models it already carries, from the side
    walls.png      the textures the levels use most, most used first
    colours.png    the colours of the weapons, and of the walls
    scout.md       names, slots, ammo, first level, frames, and what could not be read
    sprites/       the weapons' pictures at their own size, to trace

It guesses nothing: a weapon whose script it cannot follow is listed as that."""
import collections
import glob
import io
import math
import os
import re
import shutil
import struct
import sys
import tempfile
import zipfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

IMG = ('.png', '.jpg', '.jpeg', '.pcx', '.tga', '.lmp', '.gif', '.bmp', '.webp', '')
BASE = dict(                                                  # weapons an IWAD keeps in its program and not in a script: name, pickup, held, number in a map
    doom=[('Fist', None, 'PUNG', None), ('Chainsaw', 'CSAW', 'SAWG', 2005), ('Pistol', None, 'PISG', None), ('Shotgun', 'SHOT', 'SHTG', 2001), ('SuperShotgun', 'SGN2', 'SHT2', 82), ('Chaingun', 'MGUN', 'CHGG', 2002),
          ('RocketLauncher', 'LAUN', 'MISG', 2003), ('PlasmaRifle', 'PLAS', 'PLSG', 2004), ('BFG9000', 'BFUG', 'BFGG', 2006)],
    heretic=[('Staff', None, 'STFF', None), ('GoldWand', None, 'GWND', None), ('Crossbow', 'WBOW', 'CRBW', 2001), ('Blaster', 'WBLS', 'BLSR', 53), ('PhoenixRod', 'WPHX', 'PHNX', 2003), ('SkullRod', 'WSKL', 'HROD', 2004), ('Mace', 'WMCE', 'MACE', 2002), ('Gauntlets', 'WGNT', 'GAUN', 2005)],
    hexen=[('FWeapFist', None, 'FPCH', None), ('FWeapAxe', 'WFAX', 'FAXE', 8010), ('FWeapHammer', 'WFHM', 'FHMR', 123), ('FWeapQuietus', 'WFR1', 'FSRD', 12), ('CWeapMace', None, 'CMCE', None), ('CWeapStaff', 'WCSS', 'CSSF', 10), ('CWeapFlame', 'WCFM', 'CFLM', 8009),
           ('CWeapWraithverge', 'WCH1', 'CHLY', 18), ('MWeapWand', None, 'MWND', None), ('MWeapFrost', 'WMCS', 'CONE', 53), ('MWeapLightning', 'WMLG', 'MLNG', 8040), ('MWeapBloodscourge', 'WMS1', 'MSTF', 21)])


KNOWN = {'sprites', 'textures', 'flats', 'patches', 'graphics', 'sounds', 'music', 'maps', 'models', 'hires', 'acs', 'zscript', 'decorate', 'actors', 'filter', 'voxels', 'shaders', 'brightmaps'}


class Lump:
    def __init__(self, name, space, read, path=''):
        self.name, self.space, self.read, self.path = name, space, read, path


class Files:
    """Everything in a wad or a pk3, wads inside it too, the later one winning."""

    def __init__(self):
        self.all, self.maps, self.said = [], collections.OrderedDict(), []

    def add(self, path, data=None):
        if data is None and os.path.isdir(path):              # already unpacked
            for d, ds, fs in os.walk(path):
                ds[:] = sorted(q for q in ds if not q.startswith('.'))
                for n in sorted(fs):
                    q = os.path.join(d, n)
                    self.file(os.path.relpath(q, path), lambda q=q: open(q, 'rb').read())
            return self
        if data is None:
            more = sorted(glob.glob(glob.escape(path[:-3]) + '[0-9][0-9][0-9]')) if path.endswith('.001') else [path]      # a 7z in pieces
            data = b''.join(open(p, 'rb').read() for p in more)
        if data[:4] in (b'IWAD', b'PWAD'):
            self.wad(data, path)
        elif data[:2] == b'PK':
            z = zipfile.ZipFile(io.BytesIO(data))
            L = [i for i in z.infolist() if not i.is_dir() and i.file_size < 3e8]
            tops = {i.filename.replace('\\', '/').split('/')[0] for i in L if '/' in i.filename}
            cut = len(tops) == 1 and all('/' in i.filename for i in L) and next(iter(tops)).lower() not in KNOWN      # all of it in one folder, as a download from GitHub is
            for i in L:
                self.file(i.filename.replace('\\', '/').split('/', 1)[1] if cut else i.filename, lambda i=i: z.read(i))
        elif data[:6] == b"7z\xbc\xaf'\x1c":
            import py7zr
            d = tempfile.mkdtemp(prefix='scout_')
            with py7zr.SevenZipFile(io.BytesIO(data)) as z:   # py7zr refuses a name that would land outside the folder
                z.extractall(d)
            top = os.listdir(d)
            top = os.path.join(d, top[0]) if len(top) == 1 and os.path.isdir(os.path.join(d, top[0])) and top[0].lower() not in KNOWN else d
            for a, _, fs in os.walk(top):
                for n in sorted(fs):
                    p = os.path.join(a, n)
                    if os.path.islink(p):
                        continue
                    b = open(p, 'rb').read()
                    self.file(os.path.relpath(p, top), lambda b=b: b)
            shutil.rmtree(d, ignore_errors=True)
        else:
            self.said.append('%s: not a wad, a pk3 or a 7z' % os.path.basename(path))
        return self

    def file(self, name, read):
        p = name.replace('\\', '/').lstrip('/')
        base, ext = os.path.splitext(os.path.basename(p))
        top = p.split('/')[0].lower() if '/' in p else ''
        if ext.lower() in ('.wad', '.pk3', '.ipk3', '.pk7', '.zip', '.7z'):
            d = read()
            if ext.lower() == '.wad':
                self.wad(d, p, named=base.upper() if top == 'maps' else None)
            elif d[:2] == b'PK' or d[:2] == b'7z':
                self.add(p, d)
            return
        self.all.append(Lump(base.upper()[:64], top, read, p))

    def wad(self, d, path, named=None):
        n, o = struct.unpack_from('<ii', d, 4)
        L = []
        for i in range(max(0, min(n, (len(d) - o) // 16))):
            a, s, nm = struct.unpack_from('<ii8s', d, o + 16 * i)
            L.append((nm.split(b'\0')[0].decode('latin-1').upper(), a, s))
        space, k = '', 0
        while k < len(L):
            nm, a, s = L[k]
            nxt = L[k + 1][0] if k + 1 < len(L) else ''
            if nxt in ('THINGS', 'TEXTMAP'):
                m = {}
                j = k + 1
                while j < len(L) and (L[j][0] in ('THINGS', 'LINEDEFS', 'SIDEDEFS', 'VERTEXES', 'SEGS', 'SSECTORS', 'NODES', 'SECTORS', 'REJECT', 'BLOCKMAP', 'BEHAVIOR', 'SCRIPTS', 'TEXTMAP', 'ZNODES', 'DIALOGUE', 'ENDMAP', 'LIGHTMAP') or L[j][0].startswith('GL_')):
                    m[L[j][0]] = d[L[j][1]:L[j][1] + L[j][2]]
                    j += 1
                    if L[j - 1][0] == 'ENDMAP':
                        break
                self.maps[named or nm] = m
                k = j
                continue
            if nm.endswith('_START'):
                space = {'S': 'sprites', 'SS': 'sprites', 'F': 'flats', 'FF': 'flats', 'P': 'patches', 'PP': 'patches', 'TX': 'textures', 'HI': 'hires'}.get(nm[:-6], space if re.fullmatch(r'[FPS]\d', nm[:-6]) else '')
            elif nm.endswith('_END') and not re.fullmatch(r'[FPS]\d_END', nm):
                space = ''
            elif s > 0:
                self.all.append(Lump(nm, space, lambda a=a, s=s: d[a:a + s], path + ':' + nm))
            k += 1

    def find(self, name, *spaces):
        for l in reversed(self.all):
            if l.name == name and (not spaces or l.space in spaces):
                return l

    def index(self):
        self.by = collections.defaultdict(dict)
        for l in self.all:
            self.by[l.space][l.name] = l


# ================================================================ pictures
def patch(d, pal):
    """Doom's own column pictures."""
    if len(d) < 12:
        return None
    w, h, ox, oy = struct.unpack_from('<hhhh', d)
    if not (0 < w <= 4096 and 0 < h <= 4096) or len(d) < 8 + 4 * w:
        return None
    im = np.zeros((h, w, 4), np.uint8)
    try:
        for x in range(w):
            p, top = struct.unpack_from('<I', d, 8 + 4 * x)[0], -1
            while d[p] != 255:
                t = d[p]
                top = top + t if t <= top else t
                n = d[p + 1]
                c = np.frombuffer(d, np.uint8, n, p + 3)
                e = min(h, top + n)
                if e > top:
                    im[top:e, x, :3], im[top:e, x, 3] = pal[c[:e - top]], 255
                p += n + 4
    except (IndexError, ValueError, struct.error):
        return None
    return Image.fromarray(im), (ox, oy)


def critical(d):
    """A png with nothing in it but what makes the picture."""
    out, p = d[:8], 8
    while p + 8 <= len(d):
        n, k = struct.unpack('>I4s', d[p:p + 8])
        if k in (b'IHDR', b'PLTE', b'tRNS', b'IDAT', b'IEND'):
            out += d[p:p + n + 12]
        p += n + 12
    return out


def picture(l, pal, flat=False):
    try:
        d = l.read()
    except Exception:
        return None
    if d[:8] == b'\x89PNG\r\n\x1a\n':
        off, p = (0, 0), 8
        while p + 8 <= len(d):
            n, k = struct.unpack('>I4s', d[p:p + 8])
            if k == b'grAb':
                off = struct.unpack('>ii', d[p + 8:p + 16])
            if k == b'IDAT':
                break
            p += n + 12
        for q in (d, critical(d)):                            # SLADE leaves a wrong checksum on grAb: the picture itself is whole
            try:
                return Image.open(io.BytesIO(q)).convert('RGBA'), off
            except Exception:
                pass
        return None
    if flat and len(d) in (4096, 4160, 8192, 16384, 65536):
        s = {4096: 64, 4160: 64, 8192: 64, 16384: 128, 65536: 256}[len(d)]
        return Image.fromarray(pal[np.frombuffer(d, np.uint8, s * s).reshape(s, s)]).convert('RGBA'), (0, 0)
    q = patch(d, pal)
    if q:
        return q
    try:
        return Image.open(io.BytesIO(d)).convert('RGBA'), (0, 0)
    except Exception:
        return None


class Art:
    def __init__(self, f):
        self.f, self.kept = f, {}
        p = f.find('PLAYPAL')
        d = p.read() if p else b''
        self.pal = np.frombuffer(d[:768], np.uint8).reshape(256, 3) if len(d) >= 768 else np.repeat(np.arange(256, dtype=np.uint8)[:, None], 3, 1)
        self.sprites = {}
        for l in f.all:
            if l.space == 'sprites' and len(l.name) >= 6:
                self.sprites[l.name] = l
        self.frames = collections.defaultdict(dict)
        for n, l in self.sprites.items():
            self.frames[n[:4]].setdefault(n[4], []).append(n)
        self.tex = self.composed()

    def composed(self):
        """TEXTURE1, TEXTURE2 and TEXTURES: {name: (w, h, [(patch, x, y)])}"""
        out, pn = {}, self.f.find('PNAMES')
        names = []
        if pn:
            d = pn.read()
            names = [d[4 + 8 * i:12 + 8 * i].split(b'\0')[0].decode('latin-1').upper() for i in range(struct.unpack_from('<i', d)[0])]
        for t in ('TEXTURE1', 'TEXTURE2'):
            l = self.f.find(t)
            if not l or not names:
                continue
            d = l.read()
            for i in range(struct.unpack_from('<i', d)[0]):
                o = struct.unpack_from('<i', d, 4 + 4 * i)[0]
                nm, _, w, h, _, n = struct.unpack_from('<8sihhih', d, o)
                P = [struct.unpack_from('<hhh', d, o + 22 + 10 * k) for k in range(n)]
                out[nm.split(b'\0')[0].decode('latin-1').upper()] = (w, h, [(names[p], x, y) for x, y, p in P if 0 <= p < len(names)])
        for l in self.f.all:
            if l.name.split('.')[0] == 'TEXTURES' and l.space in ('', 'textures') and not l.path.lower().endswith(('.png', '.jpg')):
                s = l.read().decode('latin-1')
                for m in re.finditer(r'(?is)\b(?:wall|flat|)texture\s+(?:optional\s+)?"?([^"\s,]+)"?\s*,\s*(\d+)\s*,\s*(\d+)\s*\{(.*?)\n\s*\}', s):
                    P = [(a.upper(), int(x), int(y)) for a, x, y in re.findall(r'(?i)(?:patch|graphic|sprite)\s+"?([^"\s,]+)"?\s*,\s*(-?\d+)\s*,\s*(-?\d+)', m[4])]
                    out[m[1].upper()] = (int(m[2]), int(m[3]), P)
        return out

    def sprite(self, n):
        return self.get(('s', n), lambda: picture(self.sprites[n], self.pal) if n in self.sprites else None)

    def get(self, k, make):
        if k not in self.kept:
            self.kept[k] = make()
        return self.kept[k]

    def loose(self, n, *spaces):
        n = n.upper()
        for s in spaces:
            l = self.f.by[s].get(n)
            if l:
                q = picture(l, self.pal, flat=s == 'flats')
                if q:
                    return q[0]

    def wall(self, n):
        n = n.upper()

        def make():
            b = os.path.splitext(os.path.basename(n))[0]
            im = self.loose(b, 'textures', 'hires') or (None if n in self.tex else self.loose(b, 'flats', 'patches', ''))
            if im is None and n in self.tex:
                w, h, P = self.tex[n]
                if not (0 < w <= 4096 and 0 < h <= 4096):
                    return None
                im = Image.new('RGBA', (w, h))
                for p, x, y in P:
                    q = self.loose(os.path.splitext(os.path.basename(p))[0], 'patches', '', 'textures', 'flats', 'graphics')
                    if q:
                        im.paste(q, (x, y), q)
            return im
        return self.get(('w', n), make)


# ================================================================ scripts
def scripts(f):
    """{class: dict(parent, number, props, states, body)} from DECORATE and ZScript, comments out."""
    out, more = collections.OrderedDict(), []
    for l in f.all:
        low = l.path.lower()
        if low.endswith(IMG[:-1]) or low.endswith(('.wav', '.ogg', '.mp3', '.flac', '.md3', '.md2', '.obj', '.iqm', '.voc', '.mid', '.it', '.xm', '.acs', '.o', '.fp', '.vp')) or l.space in ('sprites', 'flats', 'patches', 'sounds', 'music'):
            continue
        try:
            d = l.read()
        except Exception:
            continue
        if len(d) > 6e6 or b'\0' in d[:400]:
            continue
        s = d.decode('latin-1')
        if not re.search(r'(?i)\b(actor|class)\s+\w', s):
            continue
        s = re.sub(r'(?s)/\*.*?\*/', ' ', s)
        s = re.sub(r'//[^\n]*', ' ', s)
        for m in re.finditer(r'(?i)(?<![\w"])(actor|class)\s+"?([\w~\.\+\-]+)"?((?:\s*:\s*"?[\w\.]+"?)?)([^{};]*)\{', s):
            i, k = m.end(), 1
            while i < len(s) and k:
                k += (s[i] == '{') - (s[i] == '}')
                i += 1
            body = s[m.end():i - 1]
            num = re.search(r'\b(\d{1,5})\b', m[4])
            if re.search(r'(?i)\bextend\s*$', s[max(0, m.start() - 20):m.start()]):      # more of a class that is written somewhere else
                more.append((m[2].lower(), body))
                continue
            swap = re.search(r'(?i)\breplaces\s+"?(\w+)', m[4])
            out[m[2].lower()] = dict(swap=swap[1].lower() if swap else None, name=m[2], parent=re.sub(r'[\s:"]', '', m[3]).lower(), number=int(num[1]) if num else None, body=body, where=l.path, zs=m[1].lower() == 'class')
    for c, b in more:
        if c in out:
            out[c]['body'] += '\n' + b
    return out


PLACED = {w[0].lower(): w[3] for g in BASE.values() for w in g if w[3]}
ROOTS = {'weapon', 'doomweapon', 'hereticweapon', 'hexenweapon', 'fighterweapon', 'clericweapon', 'mageweapon', 'strifeweapon'} | {w[0].lower() for g in BASE.values() for w in g}


def is_weapon(c, S, seen=()):
    p = S.get(c, {}).get('parent', '')
    return p in ROOTS or (p in S and p not in seen and is_weapon(p, S, seen + (c,)))


def prop(c, S, *names):
    seen = set()
    while c in S and c not in seen:
        seen.add(c)
        for n in names:
            m = re.search(r'(?im)(?:^|[;{\s])%s\s+("([^"]*)"|[^;\n}]+)' % re.escape(n), S[c]['body'])
            if m:
                return (m[2] if m[2] is not None else m[1]).strip()
        c = S[c]['parent']


def states(c, S):
    """{label: [sprite+frame, ...]} in the order they are shown, a parent's under its own."""
    chain, out = [], collections.OrderedDict()
    while c in S and c not in chain:
        chain.append(c)
        c = S[c]['parent']
    for c in reversed(chain):
        for m in re.finditer(r'(?i)\bstates\b\s*(?:\([^)]*\))?\s*\{', S[c]['body']):
            i, k, b = m.end(), 1, S[c]['body']
            while i < len(b) and k:
                k += (b[i] == '{') - (b[i] == '}')
                i += 1
            t, lab = b[m.end():i - 1], None
            for q in re.finditer(r'(?<![\w".])(?:([A-Za-z_][\w\.]*)\s*:(?!:)|"?([A-Za-z0-9_\-\[\]\\\^#]{4})"?\s+"?([A-Za-z\[\]\\\^#]+)"?\s+(?:-?\d+|random|[A-Za-z_]\w*\s*\())', t):
                if q[1]:
                    lab = q[1].lower()
                    out[lab] = []
                elif lab is not None and '####' not in q[2] and '-' not in q[2] and q[2].upper() not in ('GOTO', 'LOOP', 'STOP', 'WAIT', 'FAIL'):
                    out[lab] += [q[2].upper() + x for x in q[3].upper() if x not in '#']
    return out


# ================================================================ levels
def level(m):
    """(things' numbers, how often each texture and flat is used)"""
    T, W = collections.Counter(), collections.Counter()
    if 'TEXTMAP' in m:
        s = m['TEXTMAP'].decode('latin-1')
        for b in re.finditer(r'(?is)\b(thing|sidedef|sector)\b[^{]*\{(.*?)\}', s):
            if b[1].lower() == 'thing':
                q = re.search(r'(?i)\btype\s*=\s*(\d+)', b[2])
                if q:
                    T[int(q[1])] += 1
            else:
                for q in re.findall(r'(?i)texture\w*\s*=\s*"([^"]+)"', b[2]):
                    W[q.upper()] += 1
    else:
        hexen = 'BEHAVIOR' in m
        d, n = m.get('THINGS', b''), 20 if hexen else 10
        for i in range(len(d) // n):
            T[struct.unpack_from('<h', d, i * n + (10 if hexen else 6))[0]] += 1
        d = m.get('SIDEDEFS', b'')
        for i in range(len(d) // 30):
            for k in (4, 12, 20):
                W[d[i * 30 + k:i * 30 + k + 8].split(b'\0')[0].decode('latin-1').upper()] += 1
        d = m.get('SECTORS', b'')
        for i in range(len(d) // 26):
            for k in (4, 12):
                W[d[i * 26 + k:i * 26 + k + 8].split(b'\0')[0].decode('latin-1').upper()] += 2
    for k in ('-', '', 'F_SKY1'):
        W.pop(k, None)
    return T, W


def numbers(f):
    out = {}
    for l in f.all:
        if l.name in ('MAPINFO', 'ZMAPINFO', 'UMAPINFO') or 'mapinfo' in l.path.lower():
            try:
                s = l.read().decode('latin-1')
            except Exception:
                continue
            for b in re.finditer(r'(?is)doomednums\s*\{(.*?)\}', s):
                for n, c in re.findall(r'(\d+)\s*=\s*"?(\w+)', b[1]):
                    out[c.lower()] = int(n)
    return out


# ================================================================ 3D models it already carries
def models(f):
    """[(class, [model files], [skins])] from MODELDEF, in order."""
    out, files = [], {}
    for l in f.all:
        if l.path.lower().endswith(('.md3', '.md2', '.obj', '.iqm', '.dmd', '.kvx')):
            files[l.path.split(':')[0].lower()] = l
    for l in f.all:
        if not l.name.startswith('MODELDEF') and not os.path.basename(l.path).lower().startswith('modeldef'):
            continue
        s = re.sub(r'(?s)/\*.*?\*/|//[^\n]*', ' ', l.read().decode('latin-1'))
        for m in re.finditer(r'(?is)\bmodel\s+"?([\w~\.\+\-]+)"?\s*\{(.*?)\}', s):
            d = (re.search(r'(?im)^\s*path\s+"([^"]*)"', m[2]) or [0, ''])[1].strip('/').lower()
            j = lambda n: (d + '/' + n).lower().replace('\\', '/').replace('//', '/').strip('/')
            M = [files[j(a or b)] for a, b in re.findall(r'(?im)^\s*model\s+\d+\s+(?:"([^"]+)"|(\S+))', m[2]) if j(a or b) in files]
            K = [j(a or b) for a, b in re.findall(r'(?im)^\s*(?:skin\s+\d+|surfaceskin\s+\d+\s+\d+)\s+(?:"([^"]+)"|(\S+))', m[2])]
            if M:
                out.append((m[1], M, K))
    return out


def md3(d):
    """(corners, triangles, uv) of the first frame, all its surfaces together."""
    ns, o = struct.unpack_from('<i', d, 84)[0], struct.unpack_from('<i', d, 100)[0]
    V, F, U, k = [], [], [], 0
    for _ in range(ns):
        _, _, nv, nt, ot, _, ost, oxyz, end = struct.unpack_from('<9i', d, o + 72)
        V.append(np.frombuffer(d, '<i2', nv * 4, o + oxyz).reshape(-1, 4)[:, :3] / 64.)
        U.append(np.frombuffer(d, '<f4', nv * 2, o + ost).reshape(-1, 2))
        F.append(np.frombuffer(d, '<i4', nt * 3, o + ot).reshape(-1, 3) + k)
        k += nv
        o += end
    return np.concatenate(V), np.concatenate(F), np.concatenate(U)


def side(V, F, U, skin, w, h):
    """Its side, as a flat picture: every triangle filled, far to near."""
    import cv2
    span = np.ptp(V, 0)
    a, up = int(np.argmax(span[:2])), 2
    b = 1 - a
    q = V[:, [a, up]] - V[:, [a, up]].min(0)
    k = min((w - 8) / max(q[:, 0].max(), 1e-6), (h - 8) / max(q[:, 1].max(), 1e-6))
    P = np.c_[q[:, 0] * k + 4, h - 4 - q[:, 1] * k]
    im = np.full((h, w, 3), 42, np.uint8)
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    lit = .45 + .55 * np.abs(n @ np.array([.35, .55, .75])[[0, 1, 2]])
    if skin is not None:
        s = np.asarray(skin.convert('RGB'))
        c = U[F].mean(1) % 1
        col = s[(c[:, 1] * s.shape[0]).astype(int).clip(0, s.shape[0] - 1), (c[:, 0] * s.shape[1]).astype(int).clip(0, s.shape[1] - 1)].astype(float)
    else:
        col = np.full((len(F), 3), 150.)
    for i in np.argsort(V[F][:, :, b].mean(1)):
        cv2.fillPoly(im, [np.round(P[F[i]] * 16).astype(np.int32)], tuple(int(v) for v in col[i] * lit[i]), cv2.LINE_AA, 4)
    return Image.fromarray(im)


# ================================================================ sheets
FONT = lambda s: ImageFont.load_default(s)


def fit(im, w, h, up=3):
    b = im.getbbox() if im.mode == 'RGBA' else None
    im = im.crop(b) if b else im
    k = min(w / im.width, h / im.height, up)
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.NEAREST if k >= 1 else Image.LANCZOS)


def colours(ims, n=12):
    """[(rgb, share)] of a pile of pictures, in Lab."""
    from .bar import lab
    P = []
    for im in ims:
        a = np.asarray(im.convert('RGBA')).reshape(-1, 4)
        a = a[a[:, 3] > 128][:, :3]
        if len(a):
            P.append(a[np.random.default_rng(1).choice(len(a), min(len(a), 1500))])
    if not P:
        return []
    P = np.concatenate(P).astype(float)
    L = lab(P)
    r = np.random.default_rng(2)
    c = L[r.choice(len(L), min(n, len(L)), replace=False)]
    for _ in range(20):
        k = np.argmin(((L[:, None] - c[None]) ** 2).sum(-1), 1) if len(L) * len(c) < 4e6 else np.concatenate([np.argmin(((q[:, None] - c[None]) ** 2).sum(-1), 1) for q in np.array_split(L, 20)])
        c = np.array([L[k == i].mean(0) if (k == i).any() else c[i] for i in range(len(c))])
    return sorted(((tuple(int(v) for v in P[k == i].mean(0)), float((k == i).mean())) for i in range(len(c)) if (k == i).any()), key=lambda q: -q[1])


def main(paths, out):
    os.makedirs(out, exist_ok=True)
    f = Files()
    for p in paths[1:]:
        f.add(p)
    base, base_maps = len(f.all), dict(f.maps)
    f.maps.clear()
    f.add(paths[0])
    f.index()
    art, S, nums = Art(f), scripts(f), numbers(f)
    maps = {n: level(m) for n, m in (f.maps if f.maps or len(paths) > 1 else base_maps).items()}
    W = []                                                    # name, title, slot, ammo, number, pickup sprite, icon, held frames, where
    for c in S:
        if not is_weapon(c, S):
            continue
        st = states(c, S)
        got = lambda *l: next(([x for x in st[k] if x[:4] not in ('TNT1', 'NULL')] for k in l if st.get(k) and any(x[:4] not in ('TNT1', 'NULL') for x in st[k])), [])
        held = []
        for k in ('ready', 'select', 'fire', 'altfire', 'reload', 'hold'):
            held += [x for x in got(k) if x not in held]
        held += [x for k, v in st.items() if k not in ('spawn', 'flash') for x in v if x not in held and x[:4] not in ('TNT1', 'NULL')]
        W.append(dict(name=S[c]['name'], title=prop(c, S, 'Tag', 'Obituary') if prop(c, S, 'Tag') else '', slot=prop(c, S, 'Weapon.SlotNumber'), ammo=prop(c, S, 'Weapon.AmmoType', 'Weapon.AmmoType1'), number=nums.get(c, S[c]['number'] or PLACED.get(S[c]['swap'] or '')),
                      pickup=got('spawn')[:1], icon=prop(c, S, 'Inventory.Icon'), held=held, where=S[c]['where'], message=prop(c, S, 'Inventory.PickupMessage') or ''))
    if not W:
        game = 'hexen' if 'FAXE' in art.frames else 'heretic' if 'GWND' in art.frames else 'doom'
        own = {l.name[:4] for l in f.all[base:]} if len(paths) > 1 else set(art.frames)
        for n, pick, held, num in BASE[game]:
            if held in art.frames and (held in own or pick in own):
                W.append(dict(name=n, title='', slot=None, ammo=None, number=num, pickup=[pick + 'A'] if pick else [], icon=None, held=[held + x for x in sorted(art.frames[held])], where='in the program', message=''))
        f.said.append('No weapon in a script' + (': the weapons of %s it draws again.' % game if W else ', and it does not draw the weapons of %s again: it brings none.' % game))

    def frame(x):
        n = art.frames.get(x[:4], {}).get(x[4], [])
        n = sorted(n, key=lambda q: (q[5] not in '01', q))
        q = art.sprite(n[0]) if n else None
        return q[0] if q and q[0].getbbox() else None
    for w in W:
        w['maps'] = [m for m, (T, _) in maps.items() if w['number'] and T[w['number']]]
        w['ims'] = [i for i in (frame(x) for x in w['held']) if i is not None]
        w['pim'] = frame(w['pickup'][0]) if w['pickup'] else None
        w['iim'] = art.loose(w['icon'], 'graphics', '', 'sprites', 'patches') if w['icon'] else None
        d = os.path.join(out, 'sprites', re.sub(r'\W', '_', w['name']))
        if w['ims'] or w['pim']:
            os.makedirs(d, exist_ok=True)
            for k, im in [('pickup', w['pim']), ('icon', w['iim'])] + [('held_%02d_%s' % (i, re.sub(r'\W', '_', x)), frame(x)) for i, x in enumerate(w['held'][:60])]:
                if im is not None:
                    im.save(os.path.join(d, k + '.png'))
    order = list(maps)
    seen = [w for w in W if w['ims'] or w['pim']]
    seen.sort(key=lambda w: (order.index(w['maps'][0]) if w['maps'] else 999, str(w['slot'])))
    # ---- weapons.png
    cols, cw, ch = 7, 210, 150
    if seen:
        o = Image.new('RGB', (230 + cw * (cols + 1), ch * len(seen)), (38, 38, 42))
        dr = ImageDraw.Draw(o)
        for r, w in enumerate(seen):
            y = r * ch
            dr.rectangle((0, y, o.width, y + ch - 2), fill=(44, 44, 49) if r % 2 else (36, 36, 40))
            dr.text((8, y + 8), w['name'][:24], (240, 232, 215), font=FONT(17))
            for k, t in enumerate((w['title'][:30], 'slot %s   %s' % (w['slot'] or '?', (w['ammo'] or '')[:18]), 'first in ' + w['maps'][0] if w['maps'] else 'in no level', '%d frames' % len(w['ims']))):
                dr.text((8, y + 34 + 20 * k), t, (180, 176, 166), font=FONT(13))
            pics = [w['pim'] or w['iim']] + ([w['ims'][i] for i in np.unique(np.linspace(0, len(w['ims']) - 1, min(cols, len(w['ims']))).astype(int))] if w['ims'] else [])
            for k, im in enumerate(pics):
                if im is not None:
                    q = fit(im, cw - 12, ch - 12)
                    o.paste(q, (230 + k * cw + (cw - q.width) // 2, y + (ch - q.height) // 2), q)
        o.save(os.path.join(out, 'weapons.png'))
        # ---- places.png
        n = 9
        o = Image.new('RGB', (cw + 40 + 130 * n, 140 * len(seen)), (30, 30, 34))
        dr = ImageDraw.Draw(o)
        for r, w in enumerate(seen):
            im = w['pim'] or w['iim'] or w['ims'][0]
            q = fit(im, cw, 100)
            o.paste(q, (10 + (cw - q.width) // 2, r * 140 + 4 + (100 - q.height) // 2), q)
            dr.text((10, r * 140 + 110), '%s: %s' % (w['name'][:20], w['maps'][0] if w['maps'] else 'no level'), (225, 218, 200), font=FONT(14))
            k = 0
            for t, _ in (maps[w['maps'][0]][1].most_common(40) if w['maps'] else []):
                im = art.wall(t)
                if im is None or k >= n:
                    continue
                im = im.convert('RGB')
                im = im.crop((0, 0, min(im.size), min(im.size))).resize((126, 126), Image.LANCZOS)
                o.paste(im, (cw + 30 + k * 130, r * 140 + 6))
                k += 1
        o.save(os.path.join(out, 'places.png'))
    # ---- models.png
    M, done, cells = models(f), set(), []
    for c, ms, ks in M:
        for m in ms:
            if m.path in done or not m.path.lower().endswith('.md3') or len(cells) >= 60:
                continue
            done.add(m.path)
            try:
                V, F, U = md3(m.read())
                near = [l for l in f.all if l.path.lower().startswith(os.path.dirname(m.path).lower() + '/') and l.path.lower().endswith(('.png', '.jpg', '.tga', '.pcx'))]
                k = next((l for x in ks for l in f.all if l.path.lower() == x), None) or next((l for l in near if l.name == os.path.splitext(os.path.basename(m.path))[0].upper()), near[0] if near else None)
                q = picture(k, art.pal) if k else None
                cells.append((side(V, F, U, q[0] if q else None, 300, 190), os.path.basename(m.path), '%s, %d triangles' % (c, len(F))))
            except Exception as e:
                f.said.append('%s: %s' % (m.path, e))
    if cells:
        o = Image.new('RGB', (6 * 306, -(-len(cells) // 6) * 232), (28, 28, 32))
        dr = ImageDraw.Draw(o)
        for i, (im, a, b) in enumerate(cells):
            x, y = i % 6 * 306, i // 6 * 232
            o.paste(im, (x + 3, y + 3)), dr.text((x + 6, y + 195), a[:36], (235, 228, 210), font=FONT(13)), dr.text((x + 6, y + 211), b[:44], (170, 166, 156), font=FONT(12))
        o.save(os.path.join(out, 'models.png'))
    # ---- walls.png
    use = collections.Counter()
    for _, w in maps.values():
        for t, c in w.items():
            use[t] += min(c, 400)
    walls, lost = [], []
    for t, c in use.most_common(400):
        im = art.wall(t)
        (walls if im is not None else lost).append((t, im))
    show = walls[:120]
    if show:
        o = Image.new('RGB', (12 * 140, -(-len(show) // 12) * 158), (24, 24, 27))
        dr = ImageDraw.Draw(o)
        for i, (t, im) in enumerate(show):
            q = fit(im.convert('RGB'), 134, 134, up=4)
            o.paste(q, (i % 12 * 140 + 3, i // 12 * 158 + 3))
            dr.text((i % 12 * 140 + 4, i // 12 * 158 + 139), os.path.basename(t)[:18], (190, 186, 176), font=FONT(11))
        o.save(os.path.join(out, 'walls.png'))
    # ---- colours.png
    cw_, cl = colours([i for w in seen for i in (w['ims'][:8] + ([w['pim']] if w['pim'] else []))]), colours([im for _, im in walls[:120]])
    o = Image.new('RGB', (1200, 260), (24, 24, 27))
    dr = ImageDraw.Draw(o)
    for r, (t, c) in enumerate((('weapons', cw_), ('walls', cl))):
        x = 0.0
        dr.text((8, r * 130 + 4), t, (225, 218, 200), font=FONT(14))
        for rgb, s in c:
            dr.rectangle((int(x), r * 130 + 26, int(x + s * 1200), r * 130 + 124), fill=rgb)
            x += s * 1200
    o.save(os.path.join(out, 'colours.png'))
    # ---- scout.md
    esc = lambda t: str(t or '').replace('|', '/')
    t = ['# %s' % os.path.basename(paths[0]), '', '%d files in it, %d levels, %d weapons in its scripts, %d of them with pictures.' % (len(f.all) - base, len(maps), len(W), len(seen)), '',
         '| Weapon | Tag | Slot | Ammo | Levels | Pickup | Held sprites | Defined in |', '|---|---|---|---|---|---|---|---|']
    for w in seen + [w for w in W if w not in seen]:
        fam = collections.Counter(x[:4] for x in w['held'])
        t.append('| %s | %s | %s | %s | %s | %s | %s | %s |' % (w['name'], esc(w['title']), w['slot'] or '', esc(w['ammo']), (', '.join(w['maps'][:4]) + (' and %d more' % (len(w['maps']) - 4) if len(w['maps']) > 4 else '')) if w['maps'] else '-', (w['pickup'] or ['-'])[0],
                                                                    ', '.join('%s x%d' % x for x in fam.most_common(4)) or '**none read**', esc(w['where'])))
    hexs = lambda c: ' '.join('#%02x%02x%02x (%d%%)' % (*rgb, round(100 * s)) for rgb, s in c)
    t += ['', '**Weapon colours:** ' + hexs(cw_), '', '**Wall colours:** ' + hexs(cl), '', '**Most used textures:** ' + ', '.join(t_ for t_, _ in walls[:40])]
    if M:
        t += ['', '**It already has %d 3D models** (models.png): ' % len({m.path for _, ms, _ in M for m in ms}) + ', '.join(sorted({c for c, _, _ in M}))[:900]]
    if lost:
        t += ['', 'Used in its levels but not found (they are in the game it stands on, or in a form this does not read): ' + ', '.join(x for x, _ in lost[:40])]
    if f.said:
        t += [''] + f.said
    open(os.path.join(out, 'scout.md'), 'w').write('\n'.join(t) + '\n')
    print('\n'.join(t[:3] + t[4:40]))
    return W


if __name__ == '__main__':
    a = sys.argv[1:]
    if '-o' not in a or len(a) < 3:
        sys.exit(__doc__)
    i = a.index('-o')
    main(a[:i] + a[i + 2:], a[i + 1])
