"""Pull a drawing out of a Doom WAD, to trace a gun from.    python -m forge2.wad doom2.wad out SHOTA0 SHTGA0

Needs only Pillow. The pictures belong to the game: work from them, never commit them.
"""
import os
import struct
import sys


def lumps(path):
    d = open(path, 'rb').read()
    n, o = struct.unpack_from('<ii', d, 4)
    out = {}
    for i in range(n):
        p, s = struct.unpack_from('<ii', d, o + i * 16)
        out[d[o + i * 16 + 8:o + i * 16 + 16].split(b'\0')[0].decode('latin1')] = d[p:p + s]
    return out


def picture(L, name):
    """A sprite in Doom's own format, as an RGBA image."""
    from PIL import Image
    b, pal = L[name], L['PLAYPAL'][:768]
    w, h = struct.unpack_from('<HH', b, 0)
    im = Image.new('RGBA', (w, h))
    px = im.load()
    for x in range(w):
        q = struct.unpack_from('<I', b, 8 + 4 * x)[0]
        while b[q] != 255:
            top, n = b[q], b[q + 1]
            for y in range(n):
                c = b[q + 3 + y]
                px[x, top + y] = (*pal[c * 3:c * 3 + 3], 255)
            q += n + 4
    return im


def art(name, wad=None, box=None):
    """The file of one drawing out of the game F2_IWAD points at, or '' if there is none here. box: only this part of it (left, top,
    right, bottom), so a colour match is not thrown by a hand in the picture."""
    import tempfile
    wad = wad or os.environ.get('F2_IWAD', '')
    if not os.path.exists(wad):
        return ''
    L = lumps(wad)
    if name not in L or 'PLAYPAL' not in L:
        return ''
    f = os.path.join(tempfile.gettempdir(), 'forge2_%s.png' % name)
    im = picture(L, name)
    (im.crop(box) if box else im).save(f)
    return f


if __name__ == '__main__':
    L = lumps(sys.argv[1])
    os.makedirs(sys.argv[2], exist_ok=True)
    for n in sys.argv[3:]:
        im = picture(L, n)
        im.save(os.path.join(sys.argv[2], n + '.png'))
        print(n, im.size)
