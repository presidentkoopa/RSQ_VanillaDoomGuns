"""The shapes of the ammo display's figures and words, as flat triangles: forge2/kit/ammo.npz. Made once, and again only for a new font.
    python3 forge2/ammo_glyphs.py <RSQ_UBQSeries checkout>          (wants cv2 and mapbox_earcut)
Three fonts: 0 the series' own (JFO: JDUI by Zedas, edit by Blackmore1014, out of RSQ Gun Cards), 1 Ermac's figures (the same mod's), its words JFO's, 2 clean (Roboto Condensed).
A glyph stands on z = 0, 1 high, and starts at x = 0; <key>_w is how wide it is."""
import os
import sys

import cv2
import mapbox_earcut as earcut
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = ['SHELLS', 'BULLETS', 'ROCKETS', 'CELLS', 'RELOAD', 'SHOTS']


def flat(mask, up=1, soft=1.0):
    """[(verts, triangles)] of what is lit in a picture, in its own dots, y down."""
    m = cv2.resize(mask, None, fx=up, fy=up, interpolation=cv2.INTER_NEAREST if up == 16 else cv2.INTER_CUBIC)
    if up == 10:                                               # scratched metal: scratches closed, edges drawn smooth
        m = cv2.morphologyEx(cv2.copyMakeBorder(m, 40, 40, 40, 40, cv2.BORDER_CONSTANT), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27)))
        m = cv2.GaussianBlur(m, (0, 0), 8)
    m = cv2.copyMakeBorder((m > 127).astype(np.uint8), 2, 2, 2, 2, cv2.BORDER_CONSTANT)
    cs, hi = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    V, T, o = [], [], 0
    for i, c in enumerate(cs):
        if hi[0][i][3] != -1:
            continue
        rings, j = [c], hi[0][i][2]
        while j != -1:
            rings.append(cs[j])
            j = hi[0][j][0]
        rings = [cv2.approxPolyDP(r, soft, True)[:, 0].astype(np.float32) for r in rings]
        rings = [r for r in rings if len(r) > 2]
        if not rings:
            continue
        v = np.concatenate(rings)
        t = earcut.triangulate_float32(v, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3)
        V.append(v), T.append(t + o)
        o += len(v)
    return (np.concatenate(V) - 2) / up, np.concatenate(T)


def main(hub):
    art, out = os.path.join(hub, 'GunCards', 'tools', 'card_art'), {}

    def keep(k, mask, **kw):
        v, t = flat(mask, **kw)
        lo, hi = v.min(0), v.max(0)
        h = hi[1] - lo[1]
        out[k + '_v'] = np.c_[(v[:, 0] - lo[0]) / h, (hi[1] - v[:, 1]) / h].astype(np.float32)
        out[k + '_t'], out[k + '_w'] = t.astype(np.int32), np.float32((hi[0] - lo[0]) / h)
    lit = lambda im: np.where(np.asarray(im.convert('RGBA'))[..., 3] > 127, np.asarray(im.convert('RGB')).max(-1), 0).astype(np.uint8)
    solid = lambda im: (np.asarray(im.convert('RGBA'))[..., 3] > 127).astype(np.uint8) * 255
    metal = lambda im: (lambda a, l: np.clip((l.astype(float) - 40) * 3.2, 0, 255).astype(np.uint8))(None, lit(im))      # (its rim is dark and shuts the holes; the big figures are scratched and have a second rim, so the small ones, which are the same, are drawn big)
    jfo = [metal(Image.open(os.path.join(art, 'jfo', 'small', 'stcfn%03d.png' % (48 + i)))) for i in range(10)]
    letters = {c: metal(Image.open(os.path.join(art, 'jfo', 'small', 'stcfn%03d.png' % ord(c)))) for c in set(''.join(WORDS))}
    erm = [lit(Image.open(os.path.join(art, 'digit_%d.png' % i))) for i in range(10)]
    face = lambda s, w: (lambda f: (f.set_variation_by_axes([w, 75]), f)[1])(ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf', s))
    for i in range(10):
        keep('0_%d' % i, jfo[i], up=10, soft=1.7)
        keep('1_%d' % i, (erm[i] > 110).astype(np.uint8) * 255, up=16, soft=1.0)
        im = Image.new('L', (400, 400))
        ImageDraw.Draw(im).text((60, 30), str(i), font=face(300, 560), fill=255)
        keep('2_%d' % i, np.asarray(im), up=1, soft=.8)
    for k, w in enumerate(WORDS):
        row = []
        for c in w:
            g = letters[c]
            x = np.flatnonzero(g.max(0))
            row += [g[:, x[0]:x[-1] + 1], np.zeros((g.shape[0], 3), np.uint8)]
        m = np.hstack(row[:-1])
        keep('0_w%d' % k, m, up=10, soft=1.7), keep('1_w%d' % k, m, up=10, soft=1.7)
        im = Image.new('L', (1200, 260))
        ImageDraw.Draw(im).text((20, 10), w, font=face(200, 500), fill=255)
        keep('2_w%d' % k, np.asarray(im), up=1, soft=.8)
    np.savez_compressed(os.path.join(HERE, 'kit', 'ammo.npz'), **out)
    print({f: sum(len(out[k]) for k in out if k.startswith(f + '_') and k.endswith('_t')) for f in '012'}, [round(float(out['0_%d_w' % i]), 2) for i in range(10)], [round(float(out['0_w%d_w' % i]), 2) for i in range(6)])


if __name__ == '__main__':
    main(sys.argv[1])
