"""Paint the light into a hand's picture: colour, creases, and the shadow each finger and the weapon throw on it.

A game lights a held model flat, so a hand with only its colours looks like paper. Here every pose gets its own picture.
Blender works out the LIGHT ONLY, small and quick: a soft sky (brighter from above, dimmer from below, the same from every
side, so it stays right whichever way you turn) with the weapon really there to cast its contact shadow. The skin's own
detail (colour, pores, creases, nails, veins) never changes with the pose, so it is worked out once and multiplied in.

    run([Job(surfaces, solid, up, out)], game_hand)          (Blender's Python)
"""
import os
import tempfile
import sys
from dataclasses import dataclass

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')


@dataclass
class Job:
    surfaces: list              # GameHand.pose(...)
    solid: list                 # [(verts, triangles)] of the weapon, hand space
    up: tuple                   # which way is up while it is held, hand space
    out: str                    # hand picture
    cuff_out: str = ''          # and the bracer's, if wanted


TAN = np.array([1.0, .84, .70])        # the paint is a pale hand; this is the mod's own Simon


def lin(a):
    return np.where(a <= .04045, a / 12.92, ((np.maximum(a, 0) + .055) / 1.055) ** 2.4)


def srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)


def _over(uv, tri, val, size):
    """A per-point value spread over the unwrapping."""
    out = np.zeros((size, size, val.shape[1]), np.float32)
    P = np.asarray(uv)[tri] * size - .5
    V = val[tri]
    for p, v in zip(P, V):
        x0, y0 = np.maximum(np.floor(p.min(0)).astype(int) - 1, 0)
        x1, y1 = np.minimum(np.ceil(p.max(0)).astype(int) + 2, size)
        if x1 <= x0 or y1 <= y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
        a, b, c = p
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9:
            continue
        s = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d
        t = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d
        m = (s > -.12) & (t > -.12) & (s + t < 1.12)
        w = np.stack([1 - s - t, s, t], -1)[m]
        out[y0:y1, x0:x1][m] = w @ v
    return out


PAINT = 'paint 2'            # change this when a hand should be painted again though its hold is the same


def skin_detail(gh, size):
    """The skin itself, linear colour, before any light."""
    from scipy import ndimage as nd
    path = os.path.join(tempfile.gettempdir(), 'forge2_skin2_%s_%g_%d.npy' % (gh.style, gh.hand.long, size))
    if os.path.exists(path):
        return np.load(path)
    sys.path.insert(0, os.path.join(ROOT, 'examples', 'detailed_hand'))
    import sculpt
    from base import TEX
    col, hgt, nail = sculpt.maps(TEX, gh.uv[gh.t])
    v = gh.v.astype(float)
    _, vein, knuckle = sculpt.body(v, gh.normals(v, gh.t, gh.weld), gh.hand.joint)
    # relief: hollows darken, ridges catch light
    cav = nd.gaussian_filter(hgt, 7) - hgt
    fine = nd.gaussian_filter(hgt, 2.2) - hgt
    relief = np.clip(1 - cav * 6.5 - fine * 5, .45, 1.18)
    c = lin(np.clip(col, 0, 1)) * relief[..., None] * TAN
    c *= (1 + nail * .16)[..., None]
    k = 2048 // size
    c = c.reshape(size, k, size, k, 3).mean((1, 3)) if k > 1 else c
    m = _over(gh.uv, gh.t, np.c_[vein, knuckle], size)
    c *= 1 - m[..., :1] * np.array([.24, .10, .02])
    c *= 1 + m[..., 1:] * np.array([.06, -.12, -.12])
    if gh.style in ('glove', 'dawn'):
        c = _glove(gh, c, size)
    np.save(path, c.astype(np.float32))
    return c


def _fabric(size, seed=3):
    """Black glove leather, linear: soft grain, a little sheen worn into it."""
    from scipy import ndimage as nd
    rng = np.random.default_rng(seed)
    n = sum(nd.zoom(rng.random((2 ** k + 3, 2 ** k + 3)), size / 2 ** k, order=1)[:size, :size] * .62 ** (k - 2) for k in range(2, 9))
    n = (n - n.min()) / np.ptp(n)
    grain = nd.gaussian_filter(rng.random((size, size)), size / 1024 * .9)
    grain = (grain - grain.mean()) / grain.std()
    c = np.array([.0125, .013, .0155]) * (.45 + 1.1 * n)[..., None]
    return c * (1 + .13 * np.clip(grain, -2, 2))[..., None]


def _knit(gh, size, m):
    """Dawn's glove: a charcoal herringbone. The stripes run on the hand itself (cm), so they do not break at the picture's seams."""
    f = _fabric(size) * 1.55
    x, z = m[..., 3], m[..., 4]
    col = np.floor(z / .26)
    d = np.where(col % 2 > 0, 1, -1) * (z / .26 - col) * .20 + x
    st = .5 + .5 * np.sin(d * 2 * np.pi / .125)
    return f * (.62 + .85 * st)[..., None]


def _glove(gh, c, size):
    """The glove over the painted skin: leather, a rolled hem, a line of stitches, a pad across the knuckles."""
    from scipy import ndimage as nd
    v = gh.v.astype(float)
    J = gh.hand.joint
    kn = np.full(len(v), 9.0)
    a, b = J[('index', 0)], J[('pinky', 0)]
    t = np.clip(((v - a) @ (b - a)) / ((b - a) @ (b - a)), -.08, 1.08)
    q = a + np.outer(t, b - a)
    kn = np.linalg.norm((v - q)[:, [0, 2]], axis=1)
    n = gh.normals(v, gh.t, gh.weld)
    back = np.where(n[:, 1] < -.2, 1.0, 0.0)
    m = _over(gh.uv, gh.t, np.c_[gh.glove, kn, back, v[:, 0] + v[:, 2] * .0, v[:, 2], np.ones(len(v))], size)
    m = m[tuple(nd.distance_transform_edt(m[..., 5] < .5, return_distances=False, return_indices=True))]     # past each seam, what is beside it: skin there shines through the leather's edges
    g = m[..., 0]
    f = _fabric(size) if gh.style != 'dawn' else _knit(gh, size, m)
    f *= (1 + .55 * np.exp(-((g - .10) / .075) ** 2))[..., None]                      # the hem catches light
    f *= (1 - .60 * np.exp(-((g - .27) / .035) ** 2))[..., None]                      # the seam behind it
    dash = np.sin((m[..., 3] * 1.7 + m[..., 4] * 2.3) * 9) > .1
    f = np.where((np.abs(g - .36) < .028)[..., None] & dash[..., None], .075, f)
    pad = (m[..., 1] < .78) & (m[..., 2] > .5)
    edge = np.exp(-((m[..., 1] - .78) / .06) ** 2) * (m[..., 2] > .5)
    f = np.where(pad[..., None], f * 1.5, f) * (1 - .6 * edge)[..., None]
    w = np.clip(g / .02, 0, 1)[..., None]
    shade = 1 - .45 * np.exp(-(np.clip(-g, 0, 9) / .10) ** 2)[..., None] * (g < 0)[..., None]  # the skin just past the hem is in its shadow
    return c * shade * (1 - w) + f * w


def leather(gh, size):
    """The bracer's leather, linear colour: mottled, cracked, darker at its rolled edges."""
    from scipy import ndimage as nd
    rng = np.random.default_rng(7)
    n = sum(nd.zoom(rng.random((2 ** k + 3, 2 ** k + 3)), size / 2 ** k, order=1)[:size, :size] * .6 ** (k - 2) for k in range(2, 8))
    n = (n - n.min()) / np.ptp(n)
    pts = rng.random((2600, 2)) * size
    from scipy.spatial import cKDTree
    y, x = np.mgrid[0:size, 0:size]
    q = np.c_[x.ravel(), y.ravel()]
    d = cKDTree(np.concatenate([pts + (a * size, b * size) for a in (-1, 0, 1) for b in (-1, 0, 1)])).query(q, 2)[0]
    crack = np.clip((d[:, 1] - d[:, 0]).reshape(size, size) / (size * .0045), 0, 1)
    a, b = np.array([.020, .008, .004]), np.array([.150, .062, .026])
    c = a + (b - a) * np.clip(n * 1.5 - .3, 0, 1)[..., None]
    c *= (.72 + .28 * crack)[..., None]
    return c


def light(gh, job, size, samples):
    """{surface: light falling on it, size x size}, 1 = open sky."""
    import bpy
    from scipy import ndimage as nd
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 2
    up = np.asarray(job.up, float)
    up /= np.linalg.norm(up)
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    g, dp, mr = (nt.nodes.new(t) for t in ('ShaderNodeTexCoord', 'ShaderNodeVectorMath', 'ShaderNodeMapRange'))
    dp.operation = 'DOT_PRODUCT'
    dp.inputs[1].default_value = up
    for i, v in enumerate((-1, 1, .30, 1.70)):
        mr.inputs[i + 1].default_value = v
    nt.links.new(g.outputs['Generated'], dp.inputs[0])
    nt.links.new(dp.outputs['Value'], mr.inputs[0])
    nt.links.new(mr.outputs[0], nt.nodes['Background'].inputs[1])
    nt.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)

    def obj(name, v, t, grey):
        me = bpy.data.meshes.new(name)
        me.from_pydata(np.asarray(v, float).tolist(), [], np.asarray(t).tolist())
        o = bpy.data.objects.new(name, me)
        sc.collection.objects.link(o)
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bs = m.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value = (grey, grey, grey, 1)
        bs.inputs['Roughness'].default_value = 1
        bs.inputs['Specular IOR Level'].default_value = 0
        me.materials.append(m)
        return o, m

    for v, t in job.solid:
        obj('gun', v, t, .25)
    obs = {}
    for name, v, n, uv, t in job.surfaces:
        if name == 'plate':                                   # it casts its shadow; its picture is its own
            obj(name, v, t, .7)
            continue
        weld = gh.weld if name == 'hand' else gh.cweld
        f1 = np.unique(weld, return_index=True)[1]
        o, m = obj(name, np.asarray(v)[f1], weld[t], .5)
        f = np.asarray(uv)[t].reshape(-1, 2).astype(np.float32).copy()
        f[:, 1] = 1 - f[:, 1]
        o.data.uv_layers.new().data.foreach_set('uv', f.ravel())
        o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
        im = bpy.data.images.new(name, size, size, float_buffer=True)
        im.colorspace_settings.name = 'Non-Color'
        n = m.node_tree.nodes.new('ShaderNodeTexImage')
        n.image = im
        m.node_tree.nodes.active = n
        obs[name] = (o, im)
    out = {}
    for name, (o, im) in obs.items():
        if name == 'cuff' and not job.cuff_out:
            continue
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=8)
        a = np.empty(size * size * 4, np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(size, size, 4)[::-1, :, 0]
        ok = (a > 1e-5).astype(np.float32)
        s = .9
        out[name] = nd.gaussian_filter(a * ok, s) / np.maximum(nd.gaussian_filter(ok, s), 1e-3)
    return out


def _brass(a, part=0.125):
    """The studs share one corner of the bracer's picture: a dome of brass, lit from above."""
    n = int(a.shape[0] * part)
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    r2 = x * x + y * y
    z = np.sqrt(np.clip(1 - r2 * .92, .02, 1))
    d = np.clip(x * -.35 + y * -.45 + z * .82, 0, 1)
    v = np.array([.78, .52, .20]) * (.30 + .75 * d[..., None]) + (d ** 26)[..., None] * np.array([.55, .50, .36])
    a[:n, :n] = np.clip(v * np.clip(1.25 - r2 ** 3 * .75, .35, 1)[..., None], 0, 1)
    return a


def run(jobs, gh, size=1024, light_size=384, samples=48, bright=1.12):
    from scipy import ndimage as nd
    skin = skin_detail(gh, size)
    for job in jobs:
        L = light(gh, job, light_size, samples)
        for name, path in (('hand', job.out), ('cuff', job.cuff_out)):
            if name not in L:
                continue
            k = size if name == 'hand' else size // 2
            l = np.clip(nd.zoom(L[name], k / light_size, order=1), 0, 1.7) * bright
            if name == 'hand':                                # light that goes through skin comes out red: shadows stay warm
                c = skin * np.stack([l ** .82, l ** 1.02, l ** 1.10], -1)
            else:
                c = (_fabric(k, 5) * 1.1 if gh.style in ('glove', 'dawn') else leather(gh, k)) * l[..., None] * 1.25
            a = srgb(c)
            if name == 'cuff' and gh.style == 'bracer':
                a = _brass(a)
            Image.fromarray((a * 255 + .5).astype(np.uint8)).save(path)
            print('painted', os.path.basename(path), flush=True)
