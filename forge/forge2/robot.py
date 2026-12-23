"""Try a weapon in the real QuestZDoom with nobody wearing the headset: two scripted hands, a log, and pictures.

    r = Robot(iwad, [pk3, ...], rig)
    r.hand('R', 0, r.gun())                          a hand's place at a tic; it moves in a straight line to the next one
    r.hand('L', 60, r.near_gun((14, 0, -8)), trigger=1)
    r.do(40, 'spawn DoomImp 200')                    also: give, take, right <weapon>, left <weapon>, go x y angle, say <words>
    log = r.run('reload', 200)                       a quick run; log is the text it printed
    frames = r.run('look', 200, pictures=640)[1]     one picture a tic, in order

The engine is the RSQ series' headless rig: QuestZDoom 17.3 built for Linux (RSQ_UBQSeries tools/rig/bin beside its PINS file). Places
are the rig's: metres, x right, y up, -z ahead; a pitch of 30 is a level aim. It never touches a PC.
"""
import glob
import os
import shutil
import subprocess
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.environ.get('F2_HOME', os.path.expanduser('~/forge2'))        # docs/RECIPE.md says what goes in it: rig/, doom2.wad
RIG = os.environ.get('F2_RIG', os.path.join(HOME, 'rig'))
IWAD = os.environ.get('F2_IWAD', os.path.join(HOME, 'doom2.wad'))
GUN = (0.12, 1.42, -0.34)
PALM = (-1.5, 0.0, -4.2)                # the middle of the fist from the controller, cm: ahead, left, up


def range_map():
    """The robot's own range: one long plain room, so a test is the same whatever game it runs in."""
    import struct
    c = [(-256, -640), (-256, 640), (1400, 640), (1400, -640)]
    t = 'namespace = "zdoom";\nthing { x = 0.0; y = 0.0; angle = 0; type = 1; skill1 = true; skill2 = true; skill3 = true; skill4 = true; skill5 = true; single = true; coop = true; dm = true; }\n'
    t += ''.join('vertex { x = %d.0; y = %d.0; }\n' % p for p in c)
    t += ''.join('linedef { v1 = %d; v2 = %d; sidefront = %d; blocking = true; }\nsidedef { sector = 0; texturemiddle = "STARTAN2"; }\n' % (i, (i + 1) % 4, i) for i in range(4))
    t += 'sector { heightfloor = 0; heightceiling = 1024; texturefloor = "FLOOR0_1"; textureceiling = "CEIL3_5"; lightlevel = 184; }\n'
    lumps, body, d = [('MAP01', b''), ('TEXTMAP', t.encode()), ('ENDMAP', b'')], b'', b''
    for n, b in lumps:
        d += struct.pack('<ii8s', 12 + len(body), len(b), n.encode())
        body += b
    return struct.pack('<4sii', b'PWAD', len(lumps), 12 + len(body)) + body + d


def boned(rig=RIG):
    """Boned models bend in this rig only with forge2/robot/nestedmap.c in place (it says why). Put there once, on first use."""
    lib, src = os.path.join(rig, 'libGLESv3.so'), os.path.join(HERE, 'robot', 'nestedmap.c')
    if os.path.exists(lib) and not os.path.islink(lib) and os.path.getmtime(lib) >= os.path.getmtime(src):
        return
    new = lib + '.new%d' % os.getpid()
    r = subprocess.run(['gcc', '-O2', '-shared', '-fPIC', '-o', new, src, '-Wl,--no-as-needed', '-l:libGLESv2.so.2', '-ldl'], capture_output=True, text=True) if shutil.which('gcc') else None
    if r is None or r.returncode:
        print('ROBOT: boned models will stand in their rest pose here: ' + ('there is no gcc' if r is None else r.stderr.strip()[-300:]))
        return
    os.replace(new, lib)


def clock(rig=RIG):
    """forge2/robot/clock.c, built on first use: the game's clock waits for every frame, so a slow machine loses nothing and every run is the same."""
    lib, src = os.path.join(rig, 'robotclock.so'), os.path.join(HERE, 'robot', 'clock.c')
    if not os.path.exists(lib) or os.path.getmtime(lib) < os.path.getmtime(src):
        new = '%s.%d' % (lib, os.getpid())
        r = subprocess.run(['gcc', '-O2', '-shared', '-fPIC', '-o', new, src, '-ldl'], capture_output=True, text=True) if shutil.which('gcc') else None
        if r is None or r.returncode:
            print('ROBOT: the game runs on the real clock, and a busy machine can fail a good gun: ' + ('there is no gcc' if r is None else r.stderr.strip()[-300:]))
            return {}
        os.replace(new, lib)
    return dict(LD_PRELOAD=lib)


def doom2(iwad):
    """Its levels are called MAP01, and it knows a super shotgun."""
    import struct
    with open(iwad, 'rb') as f:
        _, n, at = struct.unpack('<4sii', f.read(12))
        f.seek(at)
        d = f.read(16 * n)
    return b'MAP01' in (d[i * 16 + 8:i * 16 + 16].rstrip(b'\0') for i in range(n))


class Robot:
    def __init__(self, iwad, files, rig=RIG):
        self.iwad, self.files, self.rig, self.keys, self.does, self.presses = iwad, list(files), rig, [], [], []

    def gun(self, dx=0, dy=0, dz=0, pitch=30, yaw=0, roll=0):
        """The gun hand held level in front of the right shoulder, moved by metres."""
        return (GUN[0] + dx, GUN[1] + dy, GUN[2] + dz, pitch, yaw, roll)

    def near_gun(self, cm, pitch=30, yaw=0, roll=0, palm=True):
        """The other hand with its fist on a point of the gun (ahead, left, up in cm, the frame the models are made in)."""
        f, l, u = [a - (b if palm else 0) for a, b in zip(cm, PALM)]
        return (GUN[0] - l / 100, GUN[1] + u / 100, GUN[2] - f / 100, pitch, yaw, roll)

    def hand(self, which, tic, place, trigger=0, grip=0):
        self.keys.append((tic, which, *place, trigger, grip))
        return self

    def do(self, tic, what):
        self.does.append((tic, what))
        return self

    def press(self, tic, button, tics=3):
        """Hold a button (reload, altattack, use, ...) from about this tic."""
        self.presses += [(tic, '+' + button), (tic + tics, '-' + button)]
        return self

    always = ''                                                 # said at the start of every run

    def run(self, name, tics, pictures=0, console='', every=1, secs=280, start='god; notarget', sound=False):
        """Play `tics` of it. With pictures (their size), one frame a tic, in order: frame i is tic i, near enough. every: keep one in so many."""
        boned(self.rig)
        d = tempfile.mkdtemp(prefix='robot_')
        pk = os.path.join(d, 'robot.pk3')
        with zipfile.ZipFile(pk, 'w') as z:
            for f in ('zscript.txt', 'CVARINFO.txt', 'MAPINFO.txt'):
                z.write(os.path.join(HERE, 'robot', f), f)
            z.writestr('maps/map01.wad', range_map())
            z.writestr('ROBOT.txt', '\n'.join(['at %d %s ' % k[:2] + ' '.join('%.4f' % v for v in k[2:]) for k in sorted(self.keys)]
                                              + ['do %d %s' % x for x in self.does]) + '\n')
        log, shots = os.path.join(d, name + '.log'), os.path.join(d, 'shots')
        ini = os.path.join(d, 'robot.ini')                      # its own settings, so no test leaves one behind for the next
        clean = os.path.join(self.rig, 'config', 'clean.ini')
        shutil.copy(os.environ.get('F2_INI') or (clean if os.path.exists(clean) else os.path.join(self.rig, 'config', 'qzdoom.ini')), ini)      # F2_INI: a player's own settings
        env = dict(os.environ, EGL_PLATFORM='surfaceless', LIBGL_ALWAYS_SOFTWARE='1', ALSOFT_DRIVERS='null', QZ_RES=str(pictures or 160), **clock(self.rig))
        if pictures:
            os.makedirs(shots)
            env.update(QZ_DUMP_EVERY=str(every), QZ_DUMP_DIR=shots)
        console = self.always + console
        chain, now = [console] if console else [], 0
        for t, c in sorted(self.presses, key=lambda x: x[0]) + [(tics, 'quit')]:
            chain += (['wait %d' % (t - now)] if t > now else []) + [c]
            now = max(now, t)
        # a frame a tic; and what is in the hands is drawn only if somebody will look at it, because a forged gun is hundreds of thousands of triangles
        script = '%s; qz_hz 35; screenblocks 12; crosshair 0; %s%s' % (start, 'gl_texture_filter 4; ' if pictures else 'r_drawplayersprites 0; ', '; '.join(chain))
        cmd = ['timeout', str(secs), os.path.join(self.rig, 'qz'), '-iwad', self.iwad, '-config', ini, '-file', *self.files, pk, *([] if sound else ['-nosound']), *(['-warp', '1'] if doom2(self.iwad) else ['+map', 'map01']), '-skill', '3',
               '+logfile', log, '+' + script]
        out = subprocess.run(cmd, cwd=self.rig, env=env, capture_output=True, text=True, errors='replace')
        text = open(log, errors='replace').read() if os.path.exists(log) else out.stdout
        bad = [l for l in (out.stdout + out.stderr).split('\n') if 'FATAL' in l or 'Script error' in l or 'VM execution aborted' in l]
        said = (out.stdout + out.stderr + '\n' + text).split('\n')      # what stopped it, each with the line after it, which says what was wrong (forge2/once.py)
        self.stopped = list(dict.fromkeys((l + ' ' + said[i + 1]).strip() for i, l in enumerate(said[:-1]) if 'FATAL' in l or 'Script error' in l or 'VM execution aborted' in l))
        if out.returncode not in (0, 124) and not self.stopped:
            self.stopped = ['the engine stopped, rc %d' % out.returncode]
        if out.returncode not in (0, 124) or bad:
            print('ROBOT: the engine stopped (rc %d)\n%s' % (out.returncode, '\n'.join(text.split('\n')[-14:])))
        text = text[text.rfind('\nMAP'):]
        if not pictures:
            shutil.rmtree(d, ignore_errors=True)
            return text
        return text, sorted(glob.glob(shots + '/*.ppm'))


def sheet(frames, path, cols=4, size=480, pick=None):
    from PIL import Image, ImageDraw
    n = len(frames)
    pick = pick if pick is not None else list(range(0, n, max(1, n // 12)))
    pick = [i % n for i in pick if -n <= i < n]
    W = Image.new('RGB', (cols * size, (len(pick) + cols - 1) // cols * size))
    for k, i in enumerate(pick):
        im = Image.open(frames[i]).convert('RGB').resize((size, size))
        ImageDraw.Draw(im).text((6, 6), str(i), fill=(255, 255, 0))
        W.paste(im, (k % cols * size, k // cols * size))
    W.save(path)
    from .keep import keep
    keep(path)
    return n
