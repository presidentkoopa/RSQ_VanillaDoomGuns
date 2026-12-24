"""Where the wrist of the OTHER hand is when the set has it on the gun (the pump, the slide, the magazine), for each gun: read out of the pack itself.

The set's build knows it (forge2/gun.py on_gun) and writes only the gun hand's (RSQAVHND `main`). So the arm ended at the real hand, in the air, with
the gauntlet on the pump (the owner's "parts of the wrist are invisible", and every picture of a shotgun in both hands). Building the set again takes his
doom2.wad and his PC; this takes the pack: a gauntlet is the same mesh in every pose, vertex for vertex, and its back and palm do not bend. The stiff
part of the gun hand's model is laid on the stiff part of the other pose's, mirrored (it is a left hand), and the gun hand's wrist goes along.

    wrists(zip) -> {(class, pose): (x, y, z)}   cm in the gun's frame, x along the aim, y left, z up, as for a right-handed player
                   poses: support (look 4), mag (3), slide (5)
"""
import io, os, sys, tempfile, zipfile, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import md3lite
M = np.array([1.0, -1.0, 1.0])
POSES = ('support', 'mag', 'slide')
def _md3(z, n):
    with tempfile.NamedTemporaryFile(suffix='.md3', delete=False) as f: f.write(z.read(n)); p = f.name
    try: return md3lite.read_md3(p)['pos'][0].astype(float)
    finally: os.unlink(p)
def _fit(a, b):
    """the turn and move that lay a on b"""
    ca, cb = a.mean(0), b.mean(0); u, s, vt = np.linalg.svd((a - ca).T @ (b - cb)); d = np.sign(np.linalg.det(vt.T @ u.T))
    R = vt.T @ np.diag([1, 1, d]) @ u.T; return R, cb - R @ ca
def stiff(pairs, part=0.16):
    """the points of the mesh that keep their places among themselves in EVERY pose: the back of the hand and the palm"""
    k = np.ones(len(pairs[0][0]), bool)
    for keep in (0.7, 0.5, 0.38, 0.3, 0.24, 0.2, part):
        worst = np.zeros(len(k))
        for a, b in pairs:
            R, t = _fit(a[k], b[k]); worst = np.maximum(worst, np.linalg.norm(a @ R.T + t - b, axis=1))
        k = worst <= np.quantile(worst, keep)
    return k
def wrists(z, say=None):
    out = {}; lines = {}; job = []
    for l in z.read('RSQAVHND.txt').decode().splitlines():
        w = l.split()
        if len(w) == 5 and w[1] == 'main': lines[w[0]] = np.array([float(x) for x in w[2:]])
    names = {i.filename for i in z.infolist()}
    md = z.read('MODELDEF.txt').decode()
    for m in re.finditer(r'Model (\S+)\s*\{[^}]*?Model 0 "vdvr_(\w+)_main\.md3"', md):
        cls, g = m.group(1), m.group(2)
        if cls not in lines or any(j[0] == cls for j in job): continue
        a = _md3(z, 'models/rsqav/vdvr_%s_main.md3' % g)
        for p in POSES:
            n = 'models/rsqav/vdvr_%s_%s.md3' % (g, p)
            if n in names: job.append((cls, p, a, _md3(z, n) * M))
    few = min(len(x) for j in job for x in j[2:]); job = [(c, p, a[:few], b[:few]) for c, p, a, b in job]      # (a lid that was put on already is behind the mesh's own points)
    k = stiff([(a, b) for _, _, a, b in job])
    for cls, p, a, b in job:
        R, t = _fit(a[k], b[k]); e = np.linalg.norm(a[k] @ R.T + t - b[k], axis=1); off = float(np.sqrt((e ** 2).mean()))
        assert off < 0.06, (cls, p, off)                     # cm: the stiff part fits to half a millimetre or it is not the same mesh
        out[(cls, p)] = (R @ lines[cls] + t) * M
        if say: say('%-14s %-8s %7.2f %7.2f %7.2f   the stiff part (%d points) fits to %.2f mm' % (cls, p, *out[(cls, p)], k.sum(), off * 10))
    return out
LOOK = {'mag': 3, 'support': 4, 'slide': 5}             # VDVR_Gun's offLook
def zscript(w):
    """the bridge's table (avatar/bridge/zscript/vdvr_avatar.zs asks it)"""
    o = ["// WRITTEN by avatar/off_wrists.py out of the pack's own models: the wrist of the other hand where the set has it on the gun.",
         "// cm in the gun's frame, x along the aim, y left, z up, as for a right-handed player. look: VDVR_Gun's offLook (3 the magazine, 4 the pump or the fore end, 5 the slide)",
         "class VDVR_AvatarWrists", "{", "\tstatic bool, Vector3 Of(Actor g, int look)", "\t{"]
    for (c, p), v in sorted(w.items()): o.append('\t\tif (look == %d && g is "%s") return true, (%.2f, %.2f, %.2f);' % (LOOK[p], c, *v))
    return '\n'.join(o + ["\t\treturn false, (0, 0, 0);", "\t}", "}", ""])
if __name__ == '__main__':
    wrists(zipfile.ZipFile(sys.argv[1]), print)
