"""The set's effects, made once from the owner's own two libraries: RS_CombatFX (pictures, gun sounds) and RS_Ballistics (sparks, chips, hits, echoes).
    python3 ../guns/fx_make.py <rs_combatfx> <rs_ballistics>   ->  ../guns/fx/   (committed: a build does not need the libraries)
A flipbook's frames are put back in register by their own offsets, on one square, and smoothed up; every sound is cut to its start, trimmed, evened out."""
import glob, json, os, struct, subprocess, sys
import numpy as np
import cv2
from PIL import Image
CF, BA = sys.argv[1:3]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fx')
os.makedirs(OUT, exist_ok=True)

# code: (library, sprite, frames kept, tics a frame, pixels)
BOOKS = dict(SG=(BA, 'RSSG', 12, 4, 160), SK=(BA, 'RSSK', 12, 5, 192), D1=(CF, 'RSK6', 12, 3, 128), D2=(CF, 'RSK8', 12, 3, 128),
             F1=(CF, 'RSI5', 16, 2, 160), F2=(CF, 'RSE1', 16, 2, 160), MU=(CF, 'RSE0', 18, 3, 192), F4=(BA, 'RSFB', 8, 1, 128),
             EC=(BA, 'RSEC', 8, 1, 128), LX=(BA, 'RSL0', 10, 2, 192), P6=(CF, 'RSP6', 12, 2, 160), P9=(CF, 'RSP9', 4, 2, 128),
             GB=(CF, 'RSEA', 7, 2, 192), GL=(CF, 'RSE4', 4, 3, 96), RD=(CF, 'RSED', 6, 2, 160), SP=(BA, 'RSSP', 7, 1, 192), WI=(BA, 'RSSW', 8, 3, 128))
STILL = dict(ST=(CF, 'RSU1', 4), SU=(CF, 'RSU2', 4), KB=(BA, 'RSKB', 1), KT=(BA, 'RSKT', 1), KE=(BA, 'RSKE', 1), CH=(BA, 'RSCH', 4), CL=(BA, 'RSCL', 4), SL=(BA, 'RSSL', 4), GS=(BA, 'RSGS', 4))


def offset(f):
    d = open(f, 'rb').read(200)
    i = d.find(b'grAb')
    return struct.unpack('>ii', d[i + 4:i + 12]) if i > 0 else None


def frames(lib, spr, n):
    L = sorted(f for f in glob.glob(lib + '/**/%s[A-Z][0-9]*.png' % spr, recursive=True) if '/catalog/' not in f and '/docs/' not in f)
    seen = {}
    for f in L:
        seen.setdefault(os.path.basename(f)[4], f)
    L = [seen[k] for k in sorted(seen)]
    L = [f for f in L if min(Image.open(f).size) > 2 and np.asarray(Image.open(f).convert('RGBA'))[..., 3].max() > 8]
    return [L[int(round(i * (len(L) - 1) / max(1, n - 1)))] for i in range(min(n, len(L)))]


def register(L):
    box, ims = [1e9, 1e9, -1e9, -1e9], []
    for f in L:
        im = Image.open(f).convert('RGBA')
        x, y = offset(f) or (im.width // 2, im.height // 2)
        if abs(x) > 2 * im.width + 8 or abs(y) > 2 * im.height + 8:
            x, y = im.width // 2, im.height // 2
        ims.append((im, -x, -y))
        box = [min(box[0], -x), min(box[1], -y), max(box[2], im.width - x), max(box[3], im.height - y)]
    s = int(max(box[2] - box[0], box[3] - box[1])) + 4
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    out = []
    for im, x, y in ims:
        c = Image.new('RGBA', (s, s))
        c.paste(im, (int(x - cx + s / 2), int(y - cy + s / 2)))
        out.append(c)
    return out


def smooth(im, px):
    """Pixels up to `px`, soft: colour carried by its alpha, so an edge does not go dark."""
    a = np.asarray(im, np.float32) / 255
    a[..., :3] *= a[..., 3:]
    k = px / im.width
    a = np.clip(cv2.GaussianBlur(cv2.resize(a, (px, px), interpolation=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA), (0, 0), max(.4, k * .42)), 0, 1)
    a[..., :3] = np.clip(a[..., :3] / np.maximum(a[..., 3:], 1e-3), 0, 1)
    return Image.fromarray((a * 255 + .5).astype(np.uint8), 'RGBA')


def round_off(im, soft=0):
    a = np.asarray(im, np.float32).copy()
    if soft:                                                   # a cut-out made into smoke: thin at its edge, thick inside
        k = cv2.GaussianBlur(a[..., 3], (0, 0), soft * 1.6)
        c = cv2.GaussianBlur(a[..., :3] * a[..., 3:] / 255, (0, 0), soft) / np.maximum(cv2.GaussianBlur(a[..., 3], (0, 0), soft) / 255, .02)[..., None]
        a[..., :3], a[..., 3] = np.clip(c, 0, 255), np.minimum(a[..., 3], 255) * .25 + np.clip(k * 1.35 - 70, 0, 255) * .75
    y, x = np.mgrid[-1:1:im.width * 1j, -1:1:im.width * 1j]
    a[..., 3] *= np.clip((1.0 - (abs(x) ** 3 + abs(y) ** 3) ** (1 / 3)) / .22, 0, 1) ** .8
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


anim = {}
for code, (lib, spr, n, tics, px) in BOOKS.items():
    F = [smooth(im, px) for im in register(frames(lib, spr, n))]
    if code in ('SG', 'SK', 'D1', 'D2', 'F1', 'F2', 'P6'):       # no straight edge where the drawing met its own border
        F = [round_off(im, 5 if code == 'SK' else 0) for im in F]
    for i, im in enumerate(F):
        im.save(os.path.join(OUT, '%s%02d.png' % (code, i)))
    anim[code] = (len(F), tics)
for code, (lib, spr, n) in STILL.items():
    L = frames(lib, spr, n)
    for i, f in enumerate(L):
        smooth(register([f])[0], 128 if code[0] in 'SK' and code != 'SL' else 96).save(os.path.join(OUT, '%s%02d.png' % (code, i)))
    anim[code] = (len(L), 0)
# one soft round light, tinted as it is used; and a hard little streak for a spark
y, x = np.mgrid[-1:1:128j, -1:1:128j]
r = np.hypot(x, y)
for code, a in (('GW00', np.clip(1 - r, 0, 1) ** 2.2), ('DT00', np.clip((1 - r) * 2.2, 0, 1) ** 1.5)):
    Image.fromarray(np.dstack([np.full((128, 128, 3), 255), a * 255]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, code + '.png'))
# a ring of pushed air
Image.fromarray(np.dstack([np.full((128, 128, 3), 255), np.exp(-((r - .82) / .07) ** 2) * 255 * (r < 1)]).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'RG00.png'))
for k in ('GW', 'DT', 'RG'):
    anim[k] = (1, 0)

S, T = CF + '/sounds/', BA + '/sounds/rsb/'
g = lambda *p: sorted(q for x in p for q in glob.glob(x))
# name: (files, seconds kept, loudness 0..1[, how much of the file's own start to keep])
SOUNDS = {
    'pistol/fire': (g(S + 'pistol/fire/2XPFIRE*'), 1.0, 1), 'shotgun/fire': (g(S + 'shotgun/fire/3AWFIRE*'), 1.6, 1), 'super/fire': (g(S + 'breakaction/fire/SHFIRE2*', S + 'breakaction/fire/SSHFIRE0*', S + 'breakaction/fire/SSHFIRE3*'), 1.9, 1),
    'chaingun/fire': (g(S + 'rifle/fire/4AFLFIR*'), .8, .92), 'rocket/fire': (g(S + 'launcher/fire/RLSHOT[2-5]*'), 1.7, 1), 'bfg/fire': (g(S + 'bfg/fire/BFGFire[1-3]*'), 2.8, 1, 9),
    'plasma/fire': ([(a, S + 'plasma/fire/PLSFIRE.ogg') for a in g(S + 'plasma/fire/PLSSHOT*')], .55, .95),
    'boom': (g(S + 'launcher/explode/RKTEXP*'), 3.0, 1), 'roll': (g(T + 'blast/roll*'), 5.0, .8), 'plasma/hit': (g(S + 'plasma/explode/PEXPLO*'), 1.1, .8), 'bfg/boom': (g(S + 'bfg/explode/BFGEXPLO.ogg', S + 'bfg/explode/bhexplo*'), 4.0, 1),
    'pistol/magout': (g(S + 'pistol/magout/DeagleOut*'), .5, .8), 'pistol/magin': (g(S + 'pistol/magin/DeagleIn*'), .5, .8), 'pistol/rack': (g(S + 'pistol/cycle/DeagleSlideBack*'), .5, .8), 'pistol/close': (g(S + 'pistol/cycle/DeagleSlideForward*'), .5, .85),
    'chaingun/magout': (g(S + 'chaingun/magout/*'), .5, .85), 'chaingun/magin': (g(S + 'chaingun/magin/*'), .7, .85), 'chaingun/spinup': (g(S + 'chaingun/spinup/MGSPINU*'), .9, .7), 'chaingun/spindown': (g(S + 'chaingun/stop/CHAINSTO_2*'), 1.7, .7),
    'shotgun/magin': (g(S + 'shotgun/load/SHTLOAD?_2*'), .4, .8), 'super/magin': (g(S + 'breakaction/magin/CLIPINQS*'), .4, .85), 'super/rack': (g(S + 'breakaction/open/SSGOPEN2*'), .6, .85), 'super/close': (g(S + 'breakaction/close/SSGCLOSE*'), .8, .9),
    'plasma/magout': (g(S + 'plasma/magout/CELLOUT*'), .5, .8), 'plasma/magin': (g(S + 'plasma/magin/CLKICKIN*'), .6, .85), 'rocket/magin': (g(S + 'launcher/load/5OCKLOADs*'), .6, .85),
    # drawn, and pulled on nothing: his choice (2026-12-22), a different one for each gun
    'pistol/up': (g(S + 'pistol/cycle/9mmslide*'), .5, .8), 'shotgun/up': (g(S + 'shotgun/draw/STGNDRAW*'), .75, .8), 'super/up': (g(S + 'breakaction/draw/SSGDRAW*'), .65, .8), 'chaingun/up': (g(S + 'chaingun/draw/CHGNDRAW*'), .7, .8),
    'rocket/up': (g(S + 'launcher/draw/RLANDRAW.ogg'), .55, .8), 'plasma/up': (g(S + 'plasma/draw/PLSDRAW.ogg'), 1.2, .75), 'bfg/up': (g(S + 'bfg/draw/BFGDRAW*'), .5, .85),
    **{n + '/dry': (g(S + 'shared/dry/AKEMPT*'), .1, .7) for n in ('pistol', 'shotgun', 'super', 'chaingun', 'rocket', 'plasma', 'bfg')},
    'hit/stone': (g(T + 'impact_concrete/*'), .8, .75), 'hit/metal': (g(T + 'impact_pipe/*'), .9, .75), 'hit/electric': (g(T + 'impact_electric/*'), 1.0, .7), 'hit/glass': (g(T + 'glass/*'), 1.2, .7),
    'whine': (g(T + 'ricochet/*'), 1.4, .6),
    'case_small': (g(T + 'casing_small/*'), .8, .55), 'case_medium': (g(T + 'casing_medium/*'), .8, .55), 'case_shell': (g(T + 'casing_shell/*'), .8, .6),
}
def pcm(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '44100', '-f', 'f32le', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def cut(x, secs, loud, lead=0):
    x = x - x.mean()
    x /= abs(x).max() + 1e-9
    if lead == 0:                                              # a shot starts when the trigger is pulled
        x = x[max(0, int(np.argmax(abs(x) > .06)) - 60):]
    x = x[:int(secs * 44100)]
    n = min(len(x), int(.25 * secs * 44100))
    x[-n:] *= np.linspace(1, 0, n) ** 1.6
    x[:30] *= np.linspace(0, 1, 30)
    e = np.sqrt(np.convolve(x ** 2, np.ones(2205) / 2205, 'same').max())
    return np.tanh(x * min(2.2, .42 / max(e, 1e-6))) * loud    # evened by its loudest 50 ms, soft at the top


man = {}
for name, (files, secs, loud, *lead) in SOUNDS.items():
    if not files:
        raise SystemExit('nothing for ' + name)
    for i, f in enumerate(files):
        if isinstance(f, tuple):
            a, b = [cut(pcm(q), secs, 1) for q in f]
            n = max(len(a), len(b))
            x = np.pad(a, (0, n - len(a))) * .75 + np.pad(b, (0, n - len(b))) * .6
            x = x / max(1, abs(x).max()) * loud
        else:
            x = cut(pcm(f), secs, loud, *lead)
        o = '%s_%d.ogg' % (name.replace('/', '_'), i)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '44100', '-ac', '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', '5', os.path.join(OUT, o)], input=x.astype(np.float32).tobytes(), check=True)
        man.setdefault(name, []).append(o)
def put(name, i, x):
    o = '%s_%d.ogg' % (name.replace('/', '_'), i)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '44100', '-ac', '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', '5', os.path.join(OUT, o)], input=np.clip(x, -1, 1).astype(np.float32).tobytes(), check=True)
    man.setdefault(name, []).append(o)


# MADE HERE, from nothing or from the shots above. The echo of a shot: itself, dulled, thrown back by a room or by open ground
rng = np.random.default_rng(7)


def low(x, hz):                                                # one pole, twice
    k = 1 - np.exp(-2 * np.pi * hz / 44100)
    from scipy.signal import lfilter
    return lfilter([k], [1, k - 1], lfilter([k], [1, k - 1], x))


def echo(x, secs, first, dull, hits):
    n = int(secs * 44100)
    t = np.arange(n) / 44100
    ir = rng.normal(0, 1, n) * np.exp(-t * 5.5 / secs) * np.clip((t - first) / .04, 0, 1) * .02
    for at, how in hits:
        ir[int(at * 44100)] += how
    y = np.fft.irfft(np.fft.rfft(x, len(x) + n) * np.fft.rfft(ir, len(x) + n))
    y = low(y, dull)[:n]
    y[-(n // 4):] *= np.linspace(1, 0, n // 4) ** 1.5
    return y / abs(y).max()


for gun, loud in (('pistol', .5), ('shotgun', .62), ('super', .72), ('chaingun', .42), ('rocket', .6)):
    f = SOUNDS[gun + '/fire'][0][0]
    x = cut(pcm(f), .5, 1)
    put('tail/%s_int' % gun, 0, echo(x, 1.1, .015, 2600, ((.019, .5), (.031, .4), (.047, .3), (.071, .2))) * loud)
    put('tail/%s_ext' % gun, 0, echo(x, 2.8, .09, 1100, ((.16, .5), (.31, .35), (.52, .22), (.80, .13), (1.2, .07))) * loud)
t = np.arange(int(.35 * 44100)) / 44100
for i in range(5):                                             # a round into wood: a knock, and the splinters
    f0 = 170 * 2 ** rng.uniform(-.4, .4)
    x = sum(np.sin(2 * np.pi * f0 * m * t + rng.uniform(0, 6)) * np.exp(-t * d) * a for m, d, a in ((1, 38, 1), (2.3, 60, .6), (4.1, 90, .4)))
    x += rng.normal(0, 1, len(t)) * np.exp(-t * 130) * 1.2 + rng.normal(0, 1, len(t)) * (rng.uniform(0, 1, len(t)) > .997) * np.exp(-t * 16) * 2.5
    put('hit/wood', i, np.tanh(x / abs(x).max() * 1.6) * .75)
for i in range(6):                                             # and into plate: bright, not in tune with itself
    f0 = 900 * 2 ** rng.uniform(-.7, .7)
    x = sum(np.sin(2 * np.pi * f0 * m * t + rng.uniform(0, 6)) * np.exp(-t * rng.uniform(9, 30)) * a for m, a in ((1, .6), (1.51, .8), (2.27, .7), (3.42, .6), (4.9, .5), (6.6, .4)))
    x += rng.normal(0, 1, len(t)) * np.exp(-t * 160) * 3
    put('hit/metal', len(man['hit/metal']), np.tanh(x / abs(x).max() * 1.7) * np.minimum(1, (t[-1] - t) / .08) * .7)
# a pump's stroke in two halves, back and forward, cut where it is quietest between them
x = pcm(S + 'shotgun/cycle/STGNPUMP.ogg')
e = np.convolve(abs(x), np.ones(661) / 661, 'same')
a, b = int(np.argmax(e > .12 * e.max())), len(e) - int(np.argmax(e[::-1] > .12 * e.max()))
m = a + int((b - a) * .25) + int(np.argmin(e[a + int((b - a) * .25):a + int((b - a) * .75)]))
for name, y in (('shotgun/rack', x[max(0, a - 200):m]), ('shotgun/close', x[m:])):
    o = name.replace('/', '_') + '_0.ogg'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '44100', '-ac', '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', '5', os.path.join(OUT, o)], input=cut(y, .6, .9).astype(np.float32).tobytes(), check=True)
    man[name] = [o]
json.dump(dict(pictures=anim, sounds=man), open(os.path.join(OUT, 'fx.json'), 'w'), indent=1)
print(len(glob.glob(OUT + '/*.png')), 'pictures,', len(glob.glob(OUT + '/*.ogg')), 'sounds')
