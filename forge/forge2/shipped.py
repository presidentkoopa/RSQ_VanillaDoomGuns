"""Read a finished Forge2 weapon set back out of its pk3: its guns, their numbers, their models, pictures and sounds. Nothing here looks at a design or a
work folder, so what is graded is what the player gets, and a set made before today is read the same way.

    s = Shipped('Vanilla_Doom_VR_0.99.3.pk3');  s.guns -> ['Fist', 'Saw', ...];  s.g['Pistol'], s.fit['Pistol'];  s.text(...)"""
import hashlib
import io
import os
import re
import zipfile

NUM = r'-?[\d.]+'
KEYS = dict(rackCm='rack', clipSize='clip', grabs='shells_at_once', perShot='use', chargeTics='charge', chambers='chambers')


class Shipped:
    def __init__(self, pk3):
        self.pk3 = os.path.abspath(pk3)
        self.z = zipfile.ZipFile(pk3)
        self.names = self.z.namelist()
        self.low = {n.lower(): n for n in self.names}
        self.sha = hashlib.sha256(open(pk3, 'rb').read()).hexdigest()
        self.zs = {n: self.z.read(n).decode(errors='replace') for n in self.names if n.lower().endswith('.zs')}
        self.prefix = next((m[1] for t in self.zs.values() for m in [re.search(r'^class (\w+)_Gun\s*:\s*Weapon', t, re.M)] if m), '')
        if not self.prefix:
            raise SystemExit('%s: not made with Forge2 (no <SET>_Gun class in it). It can be graded, but only by pictures and by hand' % pk3)
        self.p = self.prefix.lower()
        self.code, self.guns, self.g, self.fit = {}, [], {}, {}
        for n, t in self.zs.items():
            for m in re.finditer(r'^class %s_(\w+)\s*:\s*%s_\w+ replaces \w+|^class %s_(\w+)\s*:\s*%s_Gun\b' % ((self.prefix,) * 4), t, re.M):
                k = m[1] or m[2]
                if 'override void Fit()' in t and 'code = "' in t:
                    self.code[k] = t
        for n, t in self.code.items():
            self.one(n, t)
        order = lambda n: (int((re.search(r'SlotNumber (\d)', self.code[n]) or [0, 9])[1]), n)
        self.guns = sorted(self.code, key=order)
        self.cvars = dict(re.findall(r'(\w+)\s*=\s*([^;]+);', self.lump('CVARINFO')))
        self.menudef, self.snd, self.lang = self.lump('MENUDEF'), self.lump('SNDINFO').replace('\r', ''), self.lump('LANGUAGE')
        self.title = (re.search(r'Title "([^"]+)"', self.menudef[self.menudef.find('OptionMenu "%s_Menu"' % self.prefix):]) or [0, ''])[1]

    def lump(self, name):
        n = next((v for k, v in self.low.items() if '/' not in k and k.split('.')[0] == name.lower() and k.split('.')[-1] in ('txt', name.lower())), None)
        return self.z.read(n).decode(errors='replace') if n else ''

    def one(self, n, t):
        fit = t[t.find('void Fit()'):]
        fit = fit[:fit.find('\n\t}')]
        val = lambda k, d='': (re.search(r'\b%s = ([^;]+);' % k, fit) or [0, str(d)])[1].strip().strip('"\'')
        self.fit[n] = {k: tuple(float(x) for x in re.findall(NUM, v)) for k, v in re.findall(r'\b(\w+) = \(([^)]*)\)', fit)}
        g = {b: float(val(a, 0)) for a, b in KEYS.items()}
        g = {k: int(v) if v == int(v) else v for k, v in g.items()}
        works = dict(HANDLE='handle', SLIDE='slide', PUMP='pump', BREAKS='break')[val('works', 'HANDLE')]
        if val('bareFist') == 'true':
            works = 'fist'
        elif val('feeds') == 'None':
            works = 'saw'
        tics = re.search(r'Shoot:\s*\n[^\n]*A_Shoot[^\n]*\n\s*\w{4} (A+) 1', t)
        feeds = [] if val('feeds') == 'None' else val('feeds').split(',')
        f = self.fit[n]
        flash_ = val('casingKind', 'None') != 'None'
        g.update(loading=dict(MAGAZINE='magazine', SHELLS='shells', BELT='belt')[val('loading')], works=works, modes=dict(SINGLE='single', FULLAUTO='auto', SELECTOR='selector')[val('modes')],
                 ammo=feeds, tics=1 + len(tics[1]) if tics else 1, missile='' if val('missileKind', 'None') == 'None' else val('missileKind'), trick='' if val('trick', 'None') == 'None' else val('trick'),
                 spin=(f.get('spinAt', (0, 0, 0)), float(val('spinRate', 0))) if val('hasSpin') == 'true' else None, muzzle=f.get('muzzleAt', (0, 0, 0)), knob=f.get('knobAt'), port=f.get('portAt') if flash_ else None, smokes=val('smokes') == 'true',
                 twin=val('twinKind', 'None') != 'None', has={k[3:].lower() for k in re.findall(r'(has\w+) = true', fit)}, two=False, sounds={}, flash=1 if val('smokes') == 'true' else 0, flash_kind='fire',
                 tag=(re.search(r'Tag "([^"]+)"', t) or [0, n])[1], replaces=(re.search(r'replaces (\w+)', t) or [0, ''])[1], loud=[x for x in val('loud').split(',') if x], doom2s=val('doom2s'))
        self.g[n] = g

    def files(self, n):
        """What belongs to this gun alone: its models, its pictures, its script. Their digest says whether a proof is still about the same gun."""
        k = n.lower()
        return sorted(f for f in self.names if re.search(r'(^|/)(%s_)?%s([_.][^/]*)?$' % (self.p, k), f.lower()) and f.lower().startswith(('models/%s/' % self.p, 'zscript/')))

    def digest(self, n):
        h = hashlib.sha256()
        for f in self.files(n) if n else [f for f in self.names if not f.endswith('/')]:
            h.update(f.encode() + self.z.read(f))
        return h.hexdigest()[:16]

    def model(self, n, parts):
        return [self.low[k] for k in ('models/%s/%s_%s.md3' % (self.p, n.lower(), q) for q in parts) if k in self.low]

    def skin(self, n):
        return next((self.low[k] for k in ('models/%s/%s%s' % (self.p, n.lower(), e) for e in ('.png', '.jpg')) if k in self.low), None)

    def out(self, f, d):
        to = os.path.join(d, os.path.basename(f))
        if not os.path.exists(to):
            open(to, 'wb').write(self.z.read(f))
        return to

    def sound(self, n, what):
        """The file, or the game's own lump, that is heard for this gun's `what`: with the louder set on when it has one."""
        s = '%s/%s/' % (self.p, n.lower()) + ('x/' if what in self.g[n]['loud'] else '') + what
        for _ in range(6):
            m = re.search(r'^\$alias\s+%s\s+(\S+)' % re.escape(s), self.snd, re.M | re.I) or re.search(r'^\$random\s+%s\s*\{\s*(\S+)' % re.escape(s), self.snd, re.M | re.I)
            if m:
                s = m[1]
                continue
            m = re.search(r'^%s\s+"?([^"\s]+)"?' % re.escape(s), self.snd, re.M | re.I)
            return m[1] if m else s
        return s

    def picture(self, f):
        from PIL import Image
        return Image.open(io.BytesIO(self.z.read(f)))
