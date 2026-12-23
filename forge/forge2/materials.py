"""Material maps: what a made thing's surface is, beside the picture of what it looks like.

smooth.Shop.finish(picture, maps=...) calls this. From what the painter knows of each texel (what it is made of, how worn, how dirty,
how open, the grain of its material) it writes pictures of the same size on the same UVs:

    <name>_n.png    normal     the grain of each material and the lip where a coat has worn off. Tangent space, GREEN UP: red is the
                               lean toward the picture's right, green toward its top. Worked out in the picture's own coordinates, so
                               an engine that builds its frame from the UVs (GZDoom's does) is right on mirrored islands too.
    <name>_r.png    roughness  0 mirror .. 1 dull, from the material's sharpness; worn places polished, dirty ones dull. Linear.
    <name>_m.png    metal      1 bare metal and where a coat is worn through to it, 0 everything else. Linear.
    <name>_ao.png   ao         contact shadow only: how open a place is. Linear.
    <name>_s.png    specular   for GZDoom's specular program: how much a place reflects, tinted for metals.
    <name>_g.png    glow       what gives its own light. Only written when something does.

maps=True also makes <name>.png the base colour alone: no light, shadow or reflection painted in.
maps='keep' leaves <name>.png as it has always been painted, for an engine that draws it with no lamp.

Grain is a property of a material, in centimetres, so it is the same size on every object: smooth.GRAIN. A grain finer than two
texels cannot be drawn and fades out instead of turning to noise.

docs/MATERIALS.md has what QuestZDoom 17.3 does with these and what was measured in it.
"""
import math
import os
import shutil

import numpy as np

GRAINS = ('pebble', 'hammered', 'brushed', 'wood', 'weave')     # weave is worked out here; the rest are baked by the painter
CHIP = .55                                          # the step down where a coat has worn away, as a slope
SHINE = '''// Forge 2: how a made weapon shines, texel by texel. Written by forge2/materials.py: do not edit.
// One file for every weapon, so the engine builds it once. Floats are written with a dot: this is compiled as GLSL ES 3.10.
//
// 1. A lamp. The engine's specular program has one sharpness for a whole skin. This reads the skin's roughness map instead, so
//    bright steel gives a small hard glint and rubber a wide faint one, under the same lamp.
// 2. No lamp. Polished metal shows the room, not a lamp. Where the metal map says metal, the picture is brightened and darkened
//    by a small made-up room (a pale sky over a dark floor, a long soft light on each side overhead) seen in the surface, so the
//    brightness slides over a blade as it turns. It multiplies the picture, so it dims with the room's own light.
#ifndef F2_ROOM
#define F2_ROOM 0.85
#endif
float F2Room(vec3 r, float rough)
{
	float soft = rough * 0.9;
	float sky = smoothstep(-0.30 - soft, 0.50 + soft, r.y);
	float p = 3.0 + 70.0 * (1.0 - rough) * (1.0 - rough);
	float strips = pow(max(dot(r, vec3(0.62, 0.78, 0.0)), 0.0), p) + pow(max(dot(r, vec3(-0.62, 0.78, 0.0)), 0.0), p)
		+ 0.5 * pow(max(dot(r, vec3(0.0, 0.60, 0.80)), 0.0), p);
	return 0.30 + 0.62 * sky + (0.9 - 0.5 * rough) * strips;
}
void SetupMaterial(inout Material material)
{
	SetMaterialProps(material, vTexCoord.st);
	material.Specular = texture(speculartexture, vTexCoord.st).rgb;
	float rough = texture(f2rough, vTexCoord.st).r;
	float a = max(rough * rough, 0.03);
	float e = clamp(2.0 / (a * a) - 2.0, 2.0, 900.0);      // the Blinn-Phong power of that roughness
	material.Glossiness = e * 0.25;                        // the engine multiplies it by four
	material.SpecularLevel = uSpecularMaterial.y * (e + 8.0) * 0.04;
	float metal = texture(f2metal, vTexCoord.st).r;
	vec3 seen = reflect(-normalize(uCameraPos.xyz - pixelpos.xyz), material.Normal);
	material.Base.rgb *= mix(1.0, F2Room(seen, rough) / 0.66, metal * F2_ROOM);
}
'''
# GLOW THAT IS ALIVE: what gives its own light moves by itself. It goes into SHINE, at the place marked, for a skin with a glow map.
#     pulse   all of it swells and sinks, like something breathing        flow   light runs through it: plasma, runes, lightning
#     crawl   slow cells that brighten and cool: lava, embers, slime
NOISE = '''float F2Hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float F2Noise(vec2 p)
{
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(F2Hash(i), F2Hash(i + vec2(1.0, 0.0)), f.x), mix(F2Hash(i + vec2(0.0, 1.0)), F2Hash(i + vec2(1.0, 1.0)), f.x), f.y);
}
'''
ALIVE = dict(
    pulse='float life = 0.62 + 0.30 * sin(timer * 2.1) + 0.10 * sin(timer * 5.3 + 1.0);',
    flow='''vec2 q = vTexCoord.st * 46.0;
		vec2 bend = vec2(F2Noise(q * 0.6 + timer * 0.7), F2Noise(q * 0.6 - timer * 0.6 + 9.0)) * 3.0;
		float vein = 1.0 - abs(2.0 * F2Noise(q + bend + vec2(timer * 2.4, 0.0)) - 1.0);
		float life = 0.38 + 1.55 * vein * vein * vein;''',
    crawl='''vec2 q = vTexCoord.st * 34.0;
		float cell = F2Noise(q + 2.2 * vec2(F2Noise(q * 0.5 + timer * 0.16), F2Noise(q * 0.5 - timer * 0.13 + 5.0)));
		float life = 0.22 + 1.7 * smoothstep(0.38, 0.86, cell);''')


def alive(kind):
    """SHINE, for a skin whose light moves."""
    a = '\tfloat metal = texture(f2metal'
    assert a in SHINE and kind in ALIVE
    body = '\tfloat lit = clamp(material.Bright.r, 0.0, 1.0);\n\tif (lit > 0.01)\n\t{\n\t\t%s\n\t\tmaterial.Base.rgb *= mix(1.0, life, lit);\n\t\tmaterial.Base.rgb += vec3(max(life - 1.0, 0.0) * 0.55 * lit);      // the hottest of it goes toward white\n\t}\n' % ALIVE[kind]
    return SHINE.replace('void SetupMaterial(', NOISE + 'void SetupMaterial(', 1).replace(a, body + a, 1)


KINDS = (('n', 'normal'), ('m', 'metallic'), ('r', 'roughness'), ('ao', 'ao'), ('s', 'specular'), ('g', 'brightmap'))


def power(rough):
    """The Blinn-Phong power of a roughness: the same sum as SHINE."""
    return np.clip(2 / np.maximum(np.asarray(rough, float) ** 2, .03) ** 2 - 2, 2, 900)


def path(picture, k):
    return picture[:-4] + '_%s.png' % k


def shape(kind, p):
    """A baked pattern as a height, -1 .. 1, in units of the grain's depth."""
    if kind == 'pebble':                            # domes with creases between: the pattern is how far the nearest cell's middle is
        return 1 - np.clip(p / .62, 0, 1) ** 2 * 2
    if kind == 'hammered':                          # shallow dishes
        return np.clip(p / .70, 0, 1) ** 2 * 2 - 1
    return np.clip((p - .5) * 3.2, -1, 1)           # brushed, wood: streaks


def normal(h, texel):
    """The normal map of a height field (cm) whose texels are `texel` cm apart: (-dh/dx, +dh/dy_down, 1), green up."""
    from scipy import ndimage as nd
    gx, gy = nd.sobel(h, 1) / 8 / texel, nd.sobel(h, 0) / 8 / texel
    n = np.stack([-gx, gy, np.ones_like(gx)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def maps(keys, mats, metal, on_metal, grain, mid, covered, rub, dirt, open_, patterns, texel):
    """Every map as floats. keys: material names; mats: smooth.MATS; metal, on_metal, grain: smooth.METAL, ON_METAL, GRAIN;
    mid: material of each texel; covered: texels the thing uses; rub 0..1 worn; dirt 0..1; open_ 0..1 ambient occlusion;
    patterns: {(kind, grain size): baked pattern}; texel: cm of the thing under one texel."""
    from scipy import ndimage as nd
    T = lambda f: np.array([f(k) for k in keys], np.float32)[mid]
    is_metal, coat = T(lambda k: float(k in metal)), T(lambda k: float(k in on_metal))
    sharp, ref = T(lambda k: mats[k][2]), T(lambda k: mats[k][1])
    bare = np.array([mats[k][3] for k in keys], np.float32)[mid]
    cov = covered.astype(np.float32)

    # ---- normal: each material's grain as a true slope, then the lip of worn places
    gx, gy = np.zeros(mid.shape, np.float32), np.zeros(mid.shape, np.float32)
    rows, cols = np.mgrid[0:mid.shape[0], 0:mid.shape[1]]
    done = {}
    for i, k in enumerate(keys):
        if k not in grain or not ((mid == i) & covered).any():
            continue
        kind, size, deep = grain[k]
        fade = min(1.0, size / (2 * texel))                       # under two texels a grain it cannot be drawn
        if fade <= 0 or deep <= 0:
            continue
        if (kind, size) not in done:
            if kind == 'weave':
                h = np.sin(2 * math.pi * cols * texel / size) * np.sin(2 * math.pi * rows * texel / size)
            else:
                h = nd.gaussian_filter(shape(kind, patterns[(kind, size)]), .5)
            done[(kind, size)] = (nd.sobel(h, 1) / 8 / texel, nd.sobel(h, 0) / 8 / texel)
        sel = mid == i
        gx[sel], gy[sel] = (d[sel] * deep * fade for d in done[(kind, size)])
    polish = 1 - .6 * rub                                         # a worn place is smoother
    lip = nd.gaussian_filter(rub, .8)
    gx = (gx * polish + nd.sobel(lip, 1) / 8 * CHIP * (is_metal + coat > 0)) * cov
    gy = (gy * polish + nd.sobel(lip, 0) / 8 * CHIP * (is_metal + coat > 0)) * cov
    n = np.stack([-gx, gy, np.ones_like(gx)], -1)                 # green up: a row further down the picture is "down"
    n /= np.linalg.norm(n, axis=-1, keepdims=True)

    m = np.clip(is_metal + coat * np.clip((rub - .35) / .4, 0, 1), 0, 1)
    rough = 1 - sharp
    rough = np.clip(rough - .16 * rub * (rough > .2) + .28 * dirt, .08, 1.0)
    ao = np.clip(open_, 0, 1)
    tint = bare / np.maximum(bare.max(-1, keepdims=True), 1e-3)
    amount = np.clip(ref + (.65 - ref) * rub * (ref < .65), 0, 1) * (1 - .6 * dirt)
    spec = amount[..., None] * (tint * m[..., None] + (1 - m[..., None]))
    glow = np.isin(mid, [i for i, k in enumerate(keys) if k.startswith('glow')]) & covered
    m[~covered], rough[~covered], ao[~covered], spec[~covered] = 0, 1, 1, 0
    return dict(n=n, m=m, r=rough, ao=ao, s=spec, g=glow.astype(np.float32) if glow.any() else None)


def save(picture, got):
    """Writes the maps beside `picture`. Returns the names written."""
    from PIL import Image
    done = []
    for k, _ in KINDS:
        a = got.get(k)
        p = path(picture, k)
        if a is None:
            if os.path.exists(p):
                os.remove(p)
            continue
        if k == 'n':
            b = np.clip(np.round(a * 127 + 128), 0, 255).astype(np.uint8)      # the engine reads back v * 255/127 - 128/127
        else:
            b = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
        Image.fromarray(b).save(p)
        done.append(k)
    return done


def read(picture):
    """{name: floats} of the maps beside a picture; the normal as vectors."""
    from PIL import Image
    out = {}
    for k, _ in KINDS:
        p = path(picture, k)
        if os.path.exists(p):
            a = np.asarray(Image.open(p)).astype(np.float32)
            out[k] = (a - 128) / 127 if k == 'n' else a / 255
    return out


def place(src, folder, name, mode='shine', life=''):
    """Copies the maps beside the picture `src` to stand beside the skin `name` (a path inside the pk3, 'models/x/gun.png') under
    `folder`, and returns the GLDEFS block that ties them to it, or '' when there are none.
    mode   shine      the engine's specular program with Forge 2's own material function: roughness read texel by texel
           specular   the engine's specular program as it comes: one sharpness for the whole skin
           life       pulse, flow or crawl: its glow moves (ALIVE)
           pbr        the engine's PBR program. It dims metal when no lamp is near and a lamp adds little: docs/MATERIALS.md."""
    have = [k for k, _ in KINDS if os.path.exists(path(src, k))]
    if 'n' not in have:
        return ''
    use = [k for k in dict(pbr=('n', 'm', 'r', 'ao'), specular=('n', 's'), shine=('n', 's', 'r', 'm'))[mode] if k in have] + [k for k in have if k == 'g']
    word = dict(KINDS)
    out = ['material texture "%s"' % name, '{']
    if mode == 'shine' and 'm' not in have:                      # the shader reads a metal map: a skin without one gets a black one
        from PIL import Image
        Image.new('L', (4, 4), 0).save(os.path.join(folder, *path(name, 'm').split('/')))
        out.append('\ttexture f2metal "%s"' % path(name, 'm'))
    for k in use:
        to = os.path.join(folder, *path(name, k).split('/'))
        from PIL import Image
        im = Image.open(path(src, k))
        if im.width >= 4096 and k in 'mrs':                      # colour and carving are looked at close; these three are not, and at 4096 a set of nine guns took 4 GB of the card
            im.reduce(2).save(to)
        elif os.path.abspath(to) != os.path.abspath(path(src, k)):
            shutil.copy(path(src, k), to)
        out.append((dict(r='\ttexture f2rough "%s"', m='\ttexture f2metal "%s"')[k] if mode == 'shine' and k in 'rm' else '\t%s "%%s"' % word[k]) % path(name, k))
    if mode == 'shine':
        os.makedirs(os.path.join(folder, 'shaders', 'f2'), exist_ok=True)
        live = life if life and 'g' in have else ''
        f = 'shine%s.fp' % ('_' + live if live else '')
        open(os.path.join(folder, 'shaders', 'f2', f), 'w', newline='\n').write(alive(live) if live else SHINE)
        out += ['\tshader "shaders/f2/%s"' % f, '\tglossiness 28', '\tspecularlevel 1.0']
    elif mode == 'specular':
        out += ['\tglossiness 28', '\tspecularlevel 1.6']
    return '\n'.join(out + ['}', ''])
