"""Material maps for a forged weapon from its four bakes (README.md):   python -m forge2.forged.maps <folder with n r m c .npy> <name> <looks> <out folder>
Writes models/rscv/<name>_f2_{n,r,s,m}.png, shaders/f2/shine.fp and GLDEFS.f2<name> under <out folder>."""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from forge2 import materials, pack
from PIL import Image
src, name, looks, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
L = lambda k: np.load(os.path.join(src, k + '.npy')).astype(np.float32)
n, r, m, c = L('n'), L('r')[..., 0], L('m')[..., 0], L('c')
empty = (r <= 0) & (m <= 0) & (c.max(-1) <= 0)                # nothing was baked there
v = n * 2 - 1
v[empty] = (0, 0, 1)
v /= np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6)
r = np.clip(r, .06, 1); r[empty] = 1
m = np.clip(m, 0, 1); m[empty] = 0
tint = np.clip(c, 0, 1) ** (1 / 2.2)
tint = tint / np.maximum(tint.max(-1, keepdims=True), 1e-3) * np.clip(.55 + .6 * tint.max(-1, keepdims=True), 0, 1)
spec = (m[..., None] * tint + (1 - m[..., None]) * .22) * (1 - .45 * r[..., None])
spec[empty] = 0
M = os.path.join(out, 'models', 'rscv')
os.makedirs(M, exist_ok=True)
base = os.path.join(M, name + '_f2.png')                         # the maps are one set for every look of the weapon
open(base, 'wb').write(pack.blank())
materials.save(base, dict(n=v, r=r, s=spec, m=m))
os.remove(base)
os.makedirs(os.path.join(out, 'shaders', 'f2'), exist_ok=True)
open(os.path.join(out, 'shaders', 'f2', 'shine.fp'), 'w', newline='\n').write(materials.SHINE)
gl = ['// Written by Forge 2 (forge2/materials.py): what %s is made of, for every look it wears. The brightmaps are the forge\'s own.' % name]
for i in range(looks):
    gl += ['material texture "models/rscv/%s%d.png"' % (name, i), '{', '\tnormal "models/rscv/%s_f2_n.png"' % name, '\tspecular "models/rscv/%s_f2_s.png"' % name,
           '\ttexture f2rough "models/rscv/%s_f2_r.png"' % name, '\ttexture f2metal "models/rscv/%s_f2_m.png"' % name, '\tbrightmap "models/rscv/%s%d_b.png"' % (name, i), '\tshader "shaders/f2/shine.fp"', '\tglossiness 28', '\tspecularlevel 1.0', '}', '']
open(os.path.join(out, 'GLDEFS.f2' + name), 'w', newline='\n').write('\n'.join(gl))
print(name, 'maps', v.shape, 'metal share %.2f' % m[~empty].mean(), 'rough %.2f..%.2f mean %.2f' % (r[~empty].min(), r[~empty].max(), r[~empty].mean()),
      'normal lean rms %.1f deg' % np.degrees(np.sqrt((np.arccos(np.clip(v[~empty][:, 2], -1, 1)) ** 2).mean())), 'covered %.2f' % (1 - empty.mean()))
