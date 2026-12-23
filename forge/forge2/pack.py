"""The parts of a pk3 that are worked out: MODELDEF blocks, the blank sprites the engine wants for every model frame, the zip."""
import os
import struct
import zipfile
import zlib

# everything held is modelled in the controller's own frame (cm): the engine puts a held model 30 cm ahead and 5 cm down, and draws its
# +y to the RIGHT unless Scale's first number is negative
HELD = '\tScale -1.0 1.0 1.0\n\tOffset 0.0 -30.0 -5.0\n\tNoInterpolation\n'
FLYING = '\tScale %(s)s %(s)s %(s)s\n\tUseActorPitch\n\tUseActorRoll\n\tCorrectPixelStretch\n' % dict(s=.36)
FLOOR = '\tScale 0.36 0.36 0.36\n\tZOffset 12\n'


def block(path, cls, models, frames, place=HELD):
    """models: [(md3, [skin for each surface])]; frames: [(sprite, letter, [frame of each model])]"""
    out = ['Model %s' % cls, '{', '\tPath "%s"' % path]
    for i, (m, skins) in enumerate(models):
        out.append('\tModel %d "%s"' % (i, m))
        out += ['\tSurfaceSkin %d %d "%s"' % (i, k, s) for k, s in enumerate(skins)]
    out.append(place.rstrip('\n'))
    for spr, l, fr in frames:
        out += ['\tFrameIndex %s %s %d %d' % (spr, l, i, f) for i, f in enumerate(fr)]
    return '\n'.join(out + ['}', ''])


def blank():
    raw = b'\0' * 5
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    return b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b'')


def dot(path, size=33, colour=(255, 40, 24)):
    """A soft lit spot, hung by its middle: a laser's dot."""
    c = size // 2
    raw = b''
    for y in range(size):
        raw += b'\0'
        for x in range(size):
            r = min(1.0, ((x - c) ** 2 + (y - c) ** 2) ** .5 / c)
            k, core = (1 - r) ** 2, max(0.0, 1 - r * 3.2)
            raw += bytes([min(255, int(q * k + (255 - q) * core)) for q in colour] + [int(255 * min(1, k * 1.4))])
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0)) + ch(b'grAb', struct.pack('>ii', c, c)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b''))


def zip_up(folder, out):
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for r, _, fs in sorted(os.walk(folder)):
            for f in sorted(fs):
                p = os.path.join(r, f)
                i = zipfile.ZipInfo(os.path.relpath(p, folder).replace(os.sep, '/'), (2026, 1, 1, 0, 0, 0))
                i.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(i, open(p, 'rb').read())
