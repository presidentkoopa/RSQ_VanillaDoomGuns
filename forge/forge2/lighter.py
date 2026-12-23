"""A finished gun made lighter, for a weaker PC.    python -m forge2.lighter <set.pk3> [medium low]

The owner, 2026-12-22: "we want the hard way being taken all the time, with later choices for lower quality verssions". So a gun is made once, at its best, and
this makes the others out of the finished file: <set>_Medium.pk3 and <set>_Low.pk3 beside it. Nothing is modelled or painted again, and nothing about how the gun
works changes: same classes, same hands, same sounds. Load one of them, not two.

            picture   carving   shine maps   triangles
    full    4096      4096      2048         all
    medium  2048      2048      1024         half
    low     1024      none      none         one in six: the light that was baked into the picture stays"""
import io
import os
import re
import struct
import sys
import zipfile

import numpy as np
from PIL import Image

LEVELS = dict(medium=dict(picture=2048, n=2048, maps=1024, keep=.5, hand=1024), low=dict(picture=1024, n=0, maps=0, keep=1 / 6, hand=512))
SMALL = 1500                                                  # triangles: a part with no more than this is left as it is


def thinner(raw, keep):
    """An md3 with fewer triangles: (file, triangles before, after). Corners are only taken out, never moved, so every frame, normal and place on the picture stays right."""
    import meshoptimizer as mo
    if raw[:4] != b'IDP3':
        return raw, 0, 0
    head = bytearray(raw[:108])
    surfs, tags, at, end = struct.unpack_from('<i', raw, 84)[0], struct.unpack_from('<i', raw, 80)[0], *struct.unpack_from('<2i', raw, 100)
    out, was, now = b'', 0, 0
    for _ in range(surfs):
        S = list(struct.unpack_from('<4s64s10i', raw, at))
        frames, shaders, nv, nt, o_t, o_s, o_st, o_v, o_e = S[3:12]
        tri = np.frombuffer(raw, '<i4', nt * 3, at + o_t).astype(np.uint32)
        uv = np.frombuffer(raw, '<f4', nv * 2, at + o_st).reshape(-1, 2)
        vert = np.frombuffer(raw, '<i2', frames * nv * 4, at + o_v).reshape(frames, nv, 4)
        shade = raw[at + o_s:at + o_s + 68 * shaders]
        if nt > SMALL:
            p = np.ascontiguousarray(vert[0, :, :3].astype(np.float32) / 64)
            goal, got = max(SMALL, int(nt * keep)) * 3, np.zeros(len(tri), np.uint32)
            n = mo.simplify(got, tri, p, target_index_count=goal, target_error=.02)
            tri = got[:n]
        used, new = np.unique(tri, return_inverse=True)
        t, v, u = new.astype('<i4').tobytes(), vert[:, used].tobytes(), uv[used].tobytes()
        S[5], S[6] = len(used), len(tri) // 3
        S[8] = 108
        S[7] = S[8] + len(shade)
        S[9] = S[7] + len(t)
        S[10] = S[9] + len(u)
        S[11] = S[10] + len(v)
        out += struct.pack('<4s64s10i', *S) + shade + t + u + v
        was, now, at = was + nt, now + len(tri) // 3, at + o_e
    first = struct.unpack_from('<i', raw, 100)[0]
    struct.pack_into('<i', head, 104, first + len(out))
    return bytes(head) + raw[108:first] + out, was, now


def less(im, size):
    return im if max(im.size) <= size else im.reduce(max(im.size) // size)


def make(pk3, level):
    """Writes <pk3>_<Level>.pk3 and returns (path, {triangles before, after, card before, after in MB})."""
    L, src = LEVELS[level], zipfile.ZipFile(pk3)
    to = '%s_%s.pk3' % (os.path.splitext(pk3)[0], level.capitalize())
    names, gone, sum_ = src.namelist(), set(), dict(before=0, after=0, card_before=0, card_after=0)
    gl = {n: src.read(n).decode() for n in names if re.match(r'gldefs', os.path.basename(n), re.I)}
    skins, kind = set(), {}                                   # the big pictures, and what each map is
    for n, t in list(gl.items()):
        def block(m):
            body, skin = m.group(2), m.group(1).lower()
            maps = re.findall(r'^\s*(normal|specular|metallic|roughness|ao|texture \w+|brightmap)\s+"([^"]+)"', body, re.M)
            if not any(k == 'normal' for k, _ in maps):
                return m.group(0)
            skins.add(skin)
            kind.update({f.lower(): 'n' if k == 'normal' else 'g' if k == 'brightmap' else 'm' for k, f in maps})
            if L['n']:
                return m.group(0)
            gone.update(f.lower() for k, f in maps if k != 'brightmap')
            glow = [f for k, f in maps if k == 'brightmap']
            return 'material texture "%s"\n{\n\tbrightmap "%s"\n}\n' % (m.group(1), glow[0]) if glow else ''
        gl[n] = re.sub(r'material texture "([^"]+)"\s*\{(.*?)\n\}\n?', block, t, flags=re.S)
    with zipfile.ZipFile(to, 'w', zipfile.ZIP_DEFLATED) as z:
        for i in src.infolist():
            n, raw = i.filename, src.read(i)
            low = n.lower()
            if n in gl:
                raw = gl[n].encode()
            elif low.endswith('.md3'):
                raw, a, b = thinner(raw, L['keep'])
                sum_['before'] += a
                sum_['after'] += b
            elif low.startswith('models/') and low.endswith('.png'):
                im = Image.open(io.BytesIO(raw))
                sum_['card_before'] += im.width * im.height * 16 / 3 / 1e6
                if low in gone:
                    continue
                k = kind.get(low)
                size = L['n'] if k == 'n' else L['maps'] if k == 'm' else L['picture'] if k == 'g' or 'hand' not in low else L['hand']
                small = less(im.convert('RGBA') if im.mode == 'P' and size < max(im.size) else im, size)
                if small is not im:
                    b = io.BytesIO()
                    small.save(b, 'PNG')
                    raw = b.getvalue()
                sum_['card_after'] += small.width * small.height * 16 / 3 / 1e6
            z.writestr(zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)), raw, zipfile.ZIP_STORED if low.endswith('.png') else zipfile.ZIP_DEFLATED)
    return to, sum_


if __name__ == '__main__':
    for lv in sys.argv[2:] or list(LEVELS):
        f, s = make(sys.argv[1], lv)
        print('%s: %d triangles of %d, %d MB on the card of %d, a file of %d MB' % (f, s['after'], s['before'], s['card_after'], s['card_before'], os.path.getsize(f) / 1e6))
