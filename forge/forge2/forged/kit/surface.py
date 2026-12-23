"""A forged weapon's body as a game takes it: its parts, its picture, its material maps. For kit/game.py and forge2/gun.py."""
import json
import os

import numpy as np
from PIL import Image

from ... import materials


def srgb(a):
    return np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)


def corners(v, f, uv, n):
    """One corner for each different (place, picture, normal)."""
    a = np.c_[v[f].reshape(-1, 3), uv.reshape(-1, 2), n.reshape(-1, 3)]
    k = np.round(a * np.r_[[512] * 3, [16384] * 2, [40] * 3]).astype(np.int64)
    _, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    a = a[first]
    return a[:, :3], a[:, 3:5], a[:, 5:], inv.reshape(-1, 3)


def parts(job, wears):
    """{the kit's part: (verts, normals, uv, triangles)} out of low.npz; wears: {the kit's part: [the forge's parts]}"""
    D, out = np.load(os.path.join(job, 'low.npz')), {}
    have = {k[:-2] for k in D.files if k.endswith('_v')}
    lost = have - {q for w in wears.values() for q in w}
    if lost:
        raise SystemExit('%s: nothing wears %s' % (job, ', '.join(sorted(lost))))
    for part, names in wears.items():
        V, N, U, T, o = [], [], [], [], 0
        for k in names:
            if k not in have:
                raise SystemExit('%s: there is no part %s (there is %s)' % (job, k, ', '.join(sorted(have))))
            v, uv, n, f = corners(D[k + '_v'], D[k + '_f'], D[k + '_uv'], D[k + '_n'])
            V.append(v), N.append(n), U.append(uv), T.append(f + o)
            o += len(v)
        out[part] = tuple(np.concatenate(q) for q in (V, N, U, T))
    return out


def develop(a, bright=1.0, colour=1.0, depth=1.0):
    """The light in a bake, developed as a photograph is: colour and depth about a middle grey, the brightest rolled off instead of cut off."""
    if colour == depth == 1:
        return a * bright
    w = np.float32([.2126, .7152, .0722])
    g = (a @ w)[..., None]
    a = np.clip(g + (a - g) * colour, 0, None) * bright
    a *= (np.maximum(a @ w, 1e-5)[..., None] / .18) ** (depth - 1)
    return a / (1 + np.maximum(a - .6, 0) * .7)


def grade(a, metal, steel=.35, wood=(1.16, .98, .74)):
    """A bake is lit by a blue sky, and the game lights it again: steel went navy and walnut went pink. Blue is taken out of the steel, and what is brown is warmed."""
    m = np.clip(metal, 0, 1)[..., None]
    g = (a @ np.float32([.2126, .7152, .0722]))[..., None]
    blue = np.clip((a[..., 2:3] - a[..., 0:1]) / np.maximum(a.max(-1, keepdims=True), 1e-4) * 6, 0, 1)
    cool = g + (a - g) * steel
    a = a * (1 - m * blue) + cool * .92 * m * blue
    brown = (1 - m) * np.clip((a[..., 0:1] - a[..., 2:3]) / np.maximum(a[..., 0:1], 1e-4) * 3, 0, 1) * np.clip((a[..., 1:2] / np.maximum(a[..., 0:1], 1e-4) - .22) * 8, 0, 1)
    return a * (1 - brown + brown * np.float32(wood))


def pictures(job, skin, size=4096, bright=1.0, look='calm', colour=1.0, depth=1.0):
    """The baked look as a picture at `skin`, and what it is made of beside it (n r m c.npy, if they were baked)."""
    L = lambda k: np.load(os.path.join(job, k + '.npy')).astype(np.float32)
    low = os.path.join(job, 'low.npz')
    for k in (look, 'n', 'r', 'm', 'c'):                     # a bake says which mesh it was made from (kit/studio.py)
        f = os.path.join(job, k + '.npy.json')
        if os.path.exists(f):
            from .studio_sha import sha
            if json.load(open(f))['low'] != sha(low):
                raise SystemExit('%s was baked from another low.npz than the one beside it: bake it again' % f[:-5])
    fit = lambda p: p if p.size[0] == size else p.resize((size, size), Image.LANCZOS)
    lit = develop(L(look), bright, colour, depth)
    if os.path.exists(os.path.join(job, 'm.npy')):
        lit = grade(lit, L('m')[..., 0])
    fit(Image.fromarray((np.clip(srgb(lit), 0, 1) * 255 + .5).astype(np.uint8))).save(skin)
    if not all(os.path.exists(os.path.join(job, k + '.npy')) for k in 'nrmc'):
        return False
    n, r, m, col = L('n') * 2 - 1, L('r')[..., 0], np.clip(L('m')[..., 0], 0, 1), np.clip(L('c'), 0, 1)
    same = lambda f: np.asarray(Image.open(os.path.join(job, f)).resize((n.shape[1], n.shape[0])))
    flat = np.linalg.norm(n, axis=-1) < .5
    n[flat] = (0, 0, 1)
    on = same('on.png') > 0 if os.path.exists(os.path.join(job, 'on.png')) else ~((r <= 0) & (m <= 0) & (col.max(-1) <= 0))
    if os.path.exists(os.path.join(job, 'detail_n.png')):    # the carving the game's mesh lost, and the grain and engraving on it
        det = (same('detail_n.png').astype(np.float32) - 128) / 127
        n = np.stack([det[..., 0] + n[..., 0], det[..., 1] + n[..., 1], np.maximum(det[..., 2], .05)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    tint = srgb(col)
    tint = tint / np.maximum(tint.max(-1, keepdims=True), 1e-3) * np.clip(.55 + .6 * tint.max(-1, keepdims=True), 0, 1)
    spec = (m[..., None] * tint + (1 - m[..., None]) * .22) * (1 - .45 * r[..., None])
    spec[~on] = 0
    materials.save(skin, dict(n=n, r=np.where(on, np.clip(r, .06, 1), 1), s=spec, m=np.where(on, m, 0)))
    for k, _ in materials.KINDS:
        p = materials.path(skin, k)
        if os.path.exists(p) and Image.open(p).size[0] != size:
            Image.open(p).resize((size, size), Image.LANCZOS).save(p)
    return True


def lit(job, skin, names, size=1024):
    """The glow map beside the picture `skin`: where the parts called `names` lie on it, as bright as they were painted. None: no map (and an old one goes)."""
    to = os.path.splitext(skin)[0] + '_g.png'
    if not names:
        if os.path.exists(to):
            os.remove(to)
        return
    from PIL import ImageDraw, ImageFilter
    D, im = np.load(os.path.join(job, 'low.npz')), Image.new('L', (size, size), 0)
    dr = ImageDraw.Draw(im)
    for k in names:
        for t in (D[k + '_uv'].reshape(-1, 3, 2) * (size, size)):
            dr.polygon([tuple(q) for q in t], fill=255, outline=255)
    a = np.asarray(im, np.float32) / 255
    c = np.asarray(Image.open(skin).convert('RGB').resize((size, size), Image.BOX), np.float32).max(-1) / 255
    Image.fromarray((np.clip(a * np.clip(c * 1.5 - .15, 0, 1), 0, 1) * 255).astype(np.uint8)).save(to)
