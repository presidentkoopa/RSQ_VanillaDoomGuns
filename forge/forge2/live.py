"""Close a hand on an object from wherever the hand is, fast enough to run live:
       python -m forge2.live <out folder> <props.py> [--grabs 200] [--seed 1] [--only name ...]

The solver is forge2/live/vrgrab.c: one file of plain C, no library but libm, which VRealms compiles as it stands (it is
valid C++ too). This file is everything round it:
  hand.vrhand            the hand as the solver takes it: joints, how each turns, spheres that stand for the skin
  <name>.vrgrid          one object: the distance from its surface at every point near it
  <name>.grabs.txt       test vectors: hand places round the object and what the solver answers for each
  <name>_grabs.jpg       a sample of those answers to look at
and the proof: every answer is posed on Forge 2's own cube hand (hold.HoldHand, nothing shared with the solver but the
skeleton) and its cubes counted inside the object.

Metres and VRealms' hand frame in every file. A C compiler is needed to run this (cc), not to read what it wrote.
"""
import argparse
import ctypes
import hashlib
import importlib.util
import os
import subprocess
import sys
import tempfile
import time

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from . import hand as handmod, hold, make, mesh, view
from .grid import CELL
from .hand import FINGERS, STEPS, _unit

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, 'live', 'vrgrab.c')
A = np.diag([1.0, -1.0, -1.0])                  # this hand's (along, out of the palm, to the thumb) -> VRealms' (X, Y, Z)
PAD = 10                                        # cells of room round an object in its grid
WHY = ('', 'the hand is inside it', 'nothing touches', 'it touches, but is neither squeezed nor cradled')
KIND = ('', 'squeezed', 'cradled')


# ------------------------------------------------------------------------------------------------------- the hand file
def spheres(mask, lo, skin, most):
    """Spheres that stand inside a shape of cubes and reach its skin: each is as big as fits at its middle, and they are
    picked one at a time, whichever reaches the most skin not reached yet. [(x, y, z, r)] in cm."""
    edt = ndimage.distance_transform_edt(np.pad(mask, 1))[1:-1, 1:-1, 1:-1]
    cand = np.argwhere(edt >= 1.5)
    if len(cand) > 4000:
        cand = cand[::len(cand) // 4000 + 1]
    c = (cand + lo + 0.5) * CELL
    r = (edt[tuple(cand.T)] - 0.5) * CELL
    sk = skin[::max(1, len(skin) // 1500)]
    reach = np.linalg.norm(sk[None] - c[:, None], axis=2) <= r[:, None] + 0.5 * CELL
    left, out = np.ones(len(sk), bool), []
    while len(out) < most and left.mean() > 0.015:
        gain = (reach & left).sum(1)
        i = int(gain.argmax())
        if gain[i] == 0:
            break
        out.append((c[i][0], c[i][1], c[i][2], r[i]))
        left &= ~reach[i]
    return out


def hand_text(hand):
    P = lambda p: A @ (np.asarray(p, float) - hand.socket) / 100
    L = ['vrhand 1', '// Made by Forge 2 (forge2.live) from hand/hand_fbx_A.iqm. Metres, VRealms\' hand frame, a RIGHT hand.',
         'steps %d' % STEPS]
    face = hand.palm_face[(hand.palm_face[:, 0] > -8) & (hand.palm_face[:, 0] < -1)]
    L.append('palm %.6f %.6f %.6f' % tuple(P(np.median(face, 0))))
    L.append('thumbbase ' + ' '.join('%.9f' % v for a in ((1, 0, 0), (0, 0, 1), hand.thumb_axis) for v in A @ np.asarray(a, float)))
    for f, (fn, _) in enumerate(FINGERS):
        for j in range(3):
            ax, deg = hand.turns[(fn, j)]
            L.append('joint %d %d  %s  %s  %.12f  %s' % (
                f, j, ' '.join('%.9f' % v for v in P(hand.joint[(fn, j)])), ' '.join('%.9f' % v for v in A @ ax),
                np.radians(deg) / STEPS, ' '.join('%.9f' % v for v in (A @ hand.frame[(fn, j)]).ravel())))
        L.append('tip %d %s' % (f, ' '.join('%.9f' % v for v in P(hand.open[fn]))))
        L.append('flat %d %s' % (f, ' '.join('%.4f' % v for v in hand.flat.get(fn, (0, 0, 0)))))
    n = 0
    for seg, key in enumerate([None] + [(fn, j) for fn, _ in FINGERS for j in range(3)]):
        g = hand.grids[key]
        mask, skin = g.part > 0, hand.all_skin[key]
        if key is None:                                         # the palm without the forearm and cuff
            x = (np.arange(mask.shape[0]) + g.lo[0] + 0.5) * CELL
            mask = mask & (x > -9.0)[:, None, None]
            skin = skin[skin[:, 0] > -9.0]
        for x, y, z, r in spheres(mask, g.lo, skin, 48 if key is None else 22 if key == ('thumb', 0) else 20):
            L.append('sphere %d %s %.6f' % (seg, ' '.join('%.6f' % v for v in P((x, y, z))), r / 100))
            n += 1
    return '\n'.join(L) + '\n', n


# ------------------------------------------------------------------------------------------------------- the grid file
def grid_bytes(g):
    """An object's distance grid: a few lines of text, then one byte for each sample, x fastest, then y, then z."""
    used = np.argwhere(g.part > 0)
    lo, hi = used.min(0) - PAD, used.max(0) + 1 + PAD
    m = np.zeros(hi - lo, bool)
    i = used - lo
    m[tuple(i.T)] = True
    sd = np.where(m, -(ndimage.distance_transform_edt(m) - 0.5), ndimage.distance_transform_edt(~m) - 0.5) * CELL / 100
    scale, bias = 0.0005, -0.010
    b = np.clip(np.round((sd - bias) / scale), 0, 255).astype(np.uint8)
    org = (lo + g.lo + 0.5) * CELL / 100
    head = 'vrgrid 1\ncell %.9f\norigin %.9f %.9f %.9f\nsize %d %d %d\nvalue %.6f %.6f\npad %.6f\ndata\n' % (
        (CELL / 100,) + tuple(org) + tuple(m.shape) + (scale, bias, (PAD - 1) * CELL / 100))
    return head.encode() + b.transpose(2, 1, 0).tobytes()


# ------------------------------------------------------------------------------------------------------- the solver
class VRGrab(ctypes.Structure):
    _fields_ = [('hold', ctypes.c_int), ('kind', ctypes.c_int), ('why', ctypes.c_int), ('tries', ctypes.c_int), ('palm', ctypes.c_int),
                ('touch', ctypes.c_int * 5), ('seat', ctypes.c_double * 16), ('moved', ctypes.c_double),
                ('turned', ctypes.c_double), ('q', ctypes.c_double * 60), ('steps', ctypes.c_double * 15),
                ('thumb', ctypes.c_double * 3)]


def library():
    """vrgrab.c, built once for this copy of the source."""
    src = open(SOURCE, 'rb').read() + open(SOURCE[:-1] + 'h', 'rb').read()
    flags = os.environ.get('F2_VRGRAB_FLAGS', '').split()       # e.g. -DVRG_TRIES=3, to measure what fewer seats cost
    so = os.path.join(tempfile.gettempdir(), 'forge2_vrgrab_%s.so' % hashlib.sha1(src + ' '.join(flags).encode()).hexdigest()[:12])
    if not os.path.exists(so):
        subprocess.run([os.environ.get('CC', 'cc'), '-O2', '-std=c99', '-fPIC', '-shared'] + flags + ['-o', so, SOURCE, '-lm'], check=True)
    lib = ctypes.CDLL(so)
    lib.vrgrab_hand_load.restype = lib.vrgrab_grid_load.restype = ctypes.c_void_p
    lib.vrgrab_hand_load.argtypes = lib.vrgrab_grid_load.argtypes = [ctypes.c_char_p]
    lib.vrgrab_solve.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_double), ctypes.c_int, ctypes.POINTER(VRGrab)]
    lib.vrgrab_solve_tries.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_double), ctypes.c_int, ctypes.c_int, ctypes.POINTER(VRGrab)]
    lib.vrgrab_distance.restype = ctypes.c_double
    lib.vrgrab_distance.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_double)]
    return lib


def solve(lib, grid, hand, seat, left, tries=0):
    """One grab. tries: how many seats it may try (0: the solver's own number, VRG_TRIES)."""
    out = VRGrab()
    s = (ctypes.c_double * 16)(*np.asarray(seat, float).T.ravel())
    t = time.perf_counter()
    if tries:
        lib.vrgrab_solve_tries(grid, hand, s, int(left), tries, ctypes.byref(out))
    else:
        lib.vrgrab_solve(grid, hand, s, int(left), ctypes.byref(out))
    return out, time.perf_counter() - t


# ------------------------------------------------------------------------------------------------------- seats
def seat_vr(hand, R, t, left):
    """This hand's seat (cm; a left hand's is on the object in a mirror) -> object to VRealms' hand frame, metres."""
    r = hold.Held(None, (R, t))
    r.extra['left'] = left
    return hold.vr_seat(hand, r)


def seat_cm(hand, S, left):
    M = np.linalg.inv(S)
    if left:
        R = np.diag(hold.MIRROR) @ M[:3, :3] @ np.diag([1.0, -1.0, 1.0])
        return R, hold.MIRROR * M[:3, 3] * 100 - R @ hand.socket
    R = M[:3, :3] @ A
    return R, M[:3, 3] * 100 - R @ hand.socket


def places(hand, g, n, seed):
    """n hand places round an object, the same every time for the same seed: [(R, t, left)], cm, as seat_cm gives them.
    Four in five face the palm at the surface (within 50 degrees) from 3 to 35 mm off, the hand turned any way round and
    up to 15 mm aside; one in five point any way at all. Half bring the middle of the palm to the surface and half the
    place between the thumb's tip and the index finger's pad. Left and right hands by turns."""
    rng = np.random.RandomState(seed)
    out = []
    pinch = (hand.tip_of('index', (12, 12, 4), 0.5)[0] + hand.tip_of('thumb', (4, 4, 4, (30, 40, -25)), 1.0)[0]) / 2
    palm = np.median(hand.palm_face[(hand.palm_face[:, 0] > -8) & (hand.palm_face[:, 0] < -1)], 0)
    shapes = {False: hold.Shape(g), True: hold.Shape(g, True)}
    for i in range(n):
        left = bool(i % 2)
        sh = shapes[left]
        c = sh.cells[rng.randint(len(sh.cells))]
        near = sh.cells[sh.tree.query(c, k=min(40, len(sh.cells)))[1]]
        mid = (sh.lo + sh.hi) / 2 * sh.m
        nrm = _unit(c - near.mean(0)) if np.linalg.norm(c - near.mean(0)) > 0.02 else _unit(c - mid)    # out of the surface, roughly
        v = rng.normal(size=3)
        if rng.rand() < 0.8:
            side = _unit(v - nrm * (v @ nrm))
            a = np.radians(rng.uniform(0, 50))
            N = -(nrm * np.cos(a) + side * np.sin(a))
        else:
            N = _unit(v)
        F = rng.normal(size=3)
        R = hold.frame(F - N * (F @ N), N)
        w = rng.normal(size=3)
        aside = _unit(w - nrm * (w @ nrm)) * rng.uniform(0, 1.5)
        anchor = palm if rng.rand() < 0.5 else pinch
        out.append((R, c + nrm * rng.uniform(0.3, 3.5) + aside - R @ anchor, left))
    return out


# ------------------------------------------------------------------------------------------------------- the proof
def closed_of(out):
    s = np.array(out.steps).reshape(5, 3)
    d = {fn: tuple(float(v) for v in s[f]) for f, (fn, _) in enumerate(FINGERS)}
    d['thumb'] += (tuple(float(v) for v in out.thumb),)
    return d


def judge(hand, shape, seat_in, out, left):
    """One answer, on the cube hand: (cubes of skin inside, the worst bone's share inside, [what is wrong])."""
    bad = []
    if out.moved > 0.02 + 1e-9:
        bad.append('moved %.1f mm' % (out.moved * 1000))
    if out.turned > 15 + 1e-6:
        bad.append('turned %.1f degrees' % out.turned)
    if not out.hold:
        return 0, 0.0, bad
    R, t = seat_cm(hand, np.array(out.seat).reshape(4, 4).T, left)
    closed = closed_of(out)
    P = hand.at(closed, (R, t), hand.all_skin)
    inside = {k: shape.solid_at(p) for k, p in P.items()}
    share = max(float(v.mean()) for v in inside.values())
    n = int(sum(v.sum() for v in inside.values()))
    if share > handmod.SOFT:
        bad.append('%.0f%% of a bone inside' % (share * 100))
    for f, (fn, _) in enumerate(FINGERS):
        if out.touch[f] and min(shape.dist(P[(fn, j)]).min() for j in range(3)) > 0.3:
            bad.append('%s is said to touch and is not within 3 mm' % fn)
    if sum(out.touch) + bool(out.palm) < 2:
        bad.append('a hold with fewer than two things touching')
    return n, share, bad


def vectors_text(name, rows):
    L = ['vrgrab-vectors 1', '// %s: %d hand places and what forge2/live/vrgrab.c answers. A port passes when hold agrees and every' % (name, len(rows)),
         '// joint is within 0.5 degrees (two unit quaternions a, b are 2 * acos(|a . b|) apart).',
         '// seat, out: object -> hand frame, 16 numbers column-major, metres. q: 3 joints x (x y z w).']
    for i, (S, left, out) in enumerate(rows):
        q = np.array(out.q).reshape(5, 12)
        L += ['grab %d hand %s' % (i, 'L' if left else 'R'), 'seat ' + ' '.join('%.9f' % v for v in S.T.ravel()),
              'hold %d kind %d why %d tries %d palm %d touch %s moved %.6f turned %.4f' % (out.hold, out.kind, out.why, out.tries, out.palm, ' '.join(str(v) for v in out.touch), out.moved, out.turned),
              'out  ' + ' '.join('%.9f' % v for v in out.seat)]
        L += ['q %-6s %s' % (fn, ' '.join('%+.7f' % v for v in q[f])) for f, (fn, _) in enumerate(FINGERS)]
    return '\n'.join(L) + '\n'


def sheet(w, out_dir, hand, hm, rows, pick, title):
    """A few of the answers, drawn on the cube hand."""
    parts, tex = mesh.build(w.grid)
    with tempfile.TemporaryDirectory() as d:
        mesh.write_md3(os.path.join(d, 'o.md3'), make.flat(parts), 'o.png')
        mesh.save_texture(os.path.join(d, 'o.png'), tex)
        obj = [(V, T, UV, x, None) for _, V, T, UV, x in make.load(os.path.join(d, 'o.md3'), os.path.join(d, 'o.png'))]
        tiles = []
        for i in pick:
            S, left, out = rows[i]
            R, t = seat_cm(hand, np.array(out.seat).reshape(4, 4).T, left)
            closed = closed_of(out) if out.hold else dict({fn: (0, 0, 0) for fn, _ in FINGERS})
            n, V, N, UV = hm.surface('hand', hand, (R, t), [closed], left)
            mesh.write_md3(os.path.join(d, 'h.md3'), [(n, V, N, UV)], 'hands.png')
            hs = [(V2, T2, UV2, hm.tex, None) for _, V2, T2, UV2 in mesh.read_md3(os.path.join(d, 'h.md3'))]
            Rw = np.diag(hold.MIRROR) @ R if left else R
            c = (hs[0][0].min(0) + hs[0][0].max(0)) / 2
            for way in (Rw[:, 1] * 0.8 + Rw[:, 2] * (-0.5 if left else 0.5) + Rw[:, 0] * 0.3, -Rw[:, 1] * 0.5 + Rw[:, 0] * 0.8 + Rw[:, 2] * (-0.4 if left else 0.4)):
                im = view.draw(obj + hs, c + _unit(way) * 44, c, (280, 280), up=tuple(Rw[:, 2] * (-1 if left else 1)), over=1)
                dr = ImageDraw.Draw(im)
                dr.text((6, 4), '%d %s' % (i, 'L' if left else 'R'), fill=(255, 235, 150))
                dr.text((6, 262), KIND[out.kind] if out.hold else 'no: ' + WHY[out.why], fill=(150, 220, 150) if out.hold else (255, 160, 120))
                tiles.append(im)
    im = Image.new('RGB', (280 * 6, 280 * ((len(tiles) + 5) // 6) + 24), (28, 31, 38))
    ImageDraw.Draw(im).text((8, 6), title, fill=(255, 255, 255))
    for k, tl in enumerate(tiles):
        im.paste(tl, (280 * (k % 6), 24 + 280 * (k // 6)))
    im.save(os.path.join(out_dir, w.name + '_grabs.jpg'))


def run(w, out_dir, hand, hm, lib, vrhand, n, seed, say=print, pictures=True):
    with open(os.path.join(out_dir, w.name + '.vrgrid'), 'wb') as f:
        f.write(grid_bytes(w.grid))
    grid = lib.vrgrab_grid_load(os.path.join(out_dir, w.name + '.vrgrid').encode())
    shapes = {False: hold.Shape(w.grid), True: hold.Shape(w.grid, True)}
    rows, times, wrong, worst, held, why = [], [], [], 0.0, 0, [0, 0, 0, 0]
    for R, t, left in places(hand, w.grid, n, seed):
        S = seat_vr(hand, R, t, left)
        out, dt = solve(lib, grid, vrhand, S, left)
        dt = min([dt] + [solve(lib, grid, vrhand, S, left)[1] for _ in range(2)])       # the best of three: the solver's time, not the machine's mood
        cubes, share, bad = judge(hand, shapes[left], S, out, left)
        rows.append((S, left, out))
        times.append(dt)
        held += out.hold
        why[out.why] += 1
        worst = max(worst, share)
        if bad:
            wrong.append((len(rows) - 1, bad))
    make.write_text(os.path.join(out_dir, w.name + '.grabs.txt'), vectors_text(w.name, rows))
    ms = np.array(times) * 1000
    say('%-9s %d places: %d held, %d not (%d inside, %d nothing touches, %d no grip). Wrong: %d. Worst bone %.1f%% inside. '
        '%.2f ms middle, %.2f ms worst' % (w.name, n, held, n - held, why[1], why[2], why[3], len(wrong), worst * 100, np.median(ms), ms.max()))
    for i, bad in wrong[:8]:
        say('    WRONG %d: %s' % (i, '; '.join(bad)))
    if pictures:
        rng = np.random.RandomState(seed + 7)
        yes = [i for i, r in enumerate(rows) if r[2].hold]
        no = [i for i, r in enumerate(rows) if not r[2].hold]
        pick = sorted(list(rng.choice(yes, min(9, len(yes)), replace=False)) + list(rng.choice(no, min(3, len(no)), replace=False)))
        sheet(w, out_dir, hand, hm, rows, pick, '%s: %d of the %d answers (seed %d), two views each' % (w.name, len(pick), n, seed))
    return dict(name=w.name, n=n, held=held, why=why, wrong=wrong, worst=worst, ms=ms)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('props')
    ap.add_argument('--grabs', type=int, default=200)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--only', nargs='*')
    ap.add_argument('--no-pictures', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    hand = hold.HoldHand()
    hm = make.HandMesh(hand)
    text, ns = hand_text(hand)
    make.write_text(os.path.join(a.out, 'hand.vrhand'), text)
    lib = library()
    vrhand = lib.vrgrab_hand_load(os.path.join(a.out, 'hand.vrhand').encode())
    print('hand.vrhand: %d spheres' % ns)
    spec = importlib.util.spec_from_file_location('props', a.props)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    got = mod.build()
    res = [run(w, a.out, hand, hm, lib, vrhand, a.grabs, a.seed, pictures=not a.no_pictures)
           for w in (got if isinstance(got, list) else [got]) if not a.only or w.name in a.only]
    ms = np.concatenate([r['ms'] for r in res])
    print('ALL       %d places: %d held, wrong %d, worst bone %.1f%% inside, %.2f ms middle, %.2f ms worst (%s)' % (
        len(ms), sum(r['held'] for r in res), sum(len(r['wrong']) for r in res), max(r['worst'] for r in res) * 100,
        np.median(ms), ms.max(), 'one core'))
    raise SystemExit(1 if any(r['wrong'] for r in res) else 0)


if __name__ == '__main__':
    main()
