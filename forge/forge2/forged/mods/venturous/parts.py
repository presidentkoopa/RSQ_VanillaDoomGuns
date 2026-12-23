"""Venturous's own fittings, sculpted, by the place each comes from. Only Venturous's. In cm, facing -y, up +z, middle at 0.

    from forge2.forged.mods.venturous import parts as P
    P.serpent()  P.pharaoh()  ...          each gives (v, f, bends) for solids.save; put it on a gun with bin.at(part, to, turn, scale)

ATTACH is what each place would hang on a gun: x ahead, y left, z up, standing on (0, 0, 0) as forge2/mounts.py says."""
import math

import numpy as np

from ...kit.bin import at, chain, tube
from ...kit.solids import join, spline
from ..mud import TAU, Mud, ball

C3 = lambda *P: spline(np.asarray(P, float), 7)


# ================================================================ Mesoamerica
def serpent(bore=0.0, vox=.030):
    """The plumed snake off the temple stairs: a square snout, goggle eyes, a mouth wide open in a flower of feathers. bore: a hole right through it, on (0, 0)."""
    v = Mud((-2.25, 2.25), (-2.25, 1.35), (-1.95, 2.35), vox)
    e, w = v.eggs, v.worms
    for k in range(13):                                                                               # feathers behind, long at the top
        a = math.radians(-138 + 23 * k)
        L = .80 + .16 * math.cos(a)
        R = 1.02 + L * .62
        d = np.array([math.sin(a), 0, math.cos(a)])
        v.add(v.egg(d * R + (0, .42, .10), (L, .13, .27), turn=90 - math.degrees(a)), .04)
        v.cut(v.worm([d * (R - L * .3) + (0, .25, .10), d * (R + L * .82) + (0, .33, .10)], .035), .015)
        for s in (-1, 1):
            n = np.array([math.cos(a), 0, -math.sin(a)]) * s
            for q in (.35, .60):
                v.cut(v.worm([d * (R + L * (q - .15)) + (0, .28, .10), d * (R + L * q) + n * .22 + (0, .36, .10)], .020), .012)
    v.add(v.rody(0, 0, 1.10, .10, 1.25, .12))
    v.add(v.box((-.92, .92), (-.70, .8), (-.30, 1.18), .30), .12)                                     # skull, square
    v.add(v.box((-.68, .68), (-1.80, .2), (.34, .92), .22), .22)                                      # upper jaw
    v.add(e((.30, -1.86, .78), (.26, .24, .22)), .12)                                                 # nostrils, rolled
    v.cut(e((.30, -2.10, .78), (.10, .22, .09)), .03)
    v.add(v.box((-.60, .60), (-1.55, .5), (-1.06, -.66), .16), .18)                                   # lower jaw
    v.add(w(C3((.56, -1.48, -.86), (.80, -.5, -.72), (.92, .2, -.20)), .16), .14)
    for q in (.0, .17):                                                                               # lips: two bands that turn up in a curl at the corner
        v.add(w(C3((.0, -1.80 + q * .2, .38 + q), (.60, -1.70, .38 + q), (.80, -.90, .34 + q), (.98, -.40, .30 + q), (1.10, -.30, .02 + q), (.94, -.34, -.10 + q)), .062), .03)
    v.cut(e((.58, -.82, .92), (.33, .42, .33)), .05)                                                   # eyes: a ball in two rings
    v.add(e((.62, -.66, .92), (.23, .24, .23)), .0)
    for s in (1, -1):
        v.add(v.worm(np.c_[s * (.60 + .34 * np.cos(np.linspace(0, TAU, 40))), -.80 + .16 * np.cos(np.linspace(0, TAU, 40)) * 1, .92 + .34 * np.sin(np.linspace(0, TAU, 40))], .085), .03)
        v.cut(v.egg((s * .66, -.93, .92), (.085, .12, .085)), .02)
        v.add(v.worm(C3((s * .30, -1.02, 1.12), (s * .52, -.98, 1.40), (s * .90, -.74, 1.42), (s * 1.10, -.5, 1.18), (s * 1.02, -.55, .98)), np.linspace(.13, .07, 29)), .05)      # brow scroll
    if bore:
        v.cut(v.rody(0, 0, bore, -5, 5), .04)
    v.cut(v.egg((0, -1.55, -.10), (.56, 1.25, .42)), .06)
    if bore:
        v.add(v.meet(v.rody(0, 0, bore + .20, -.75, .6, .05), np.hypot(v.X, v.Z) + 0 * v.Y - np.float32(bore), .03), .05)
    return v.mesh()


def serpent_teeth(bore=0.0, vox=.024):
    v = Mud((-.9, .9), (-2.0, -.2), (-.80, .55), vox)
    for x, y, h in ((.56, -1.60, .62), (.58, -1.22, .30), (.60, -.90, .26), (.36, -1.72, .20), (.14, -1.74, .20)):
        v.add(v.worms(C3((x, y, .46), (x, y - .05, .46 - h * .6), (x * .97, y + .10 * (h > .5), .44 - h)), np.linspace(.115 if h > .5 else .10, .02, 15)))
    for x, y, h in ((.48, -1.40, .40), (.50, -1.05, .22), (.28, -1.46, .18)):
        v.add(v.worms([(x, y, -.74), (x, y - .02, -.74 + h)], [.10, .02]))
    if bore:                                                  # nothing of them in the way of a shot
        v.cut(v.rody(0, 0, bore, -5, 5), .01)
    return v.mesh()


def idol(vox=.030):
    """The green man in the wall who sits with his arms on his knees and waits."""
    v = Mud((-1.55, 1.55), (-1.25, 1.0), (-2.25, 2.35), vox)
    e, w = v.eggs, v.worms
    v.add(v.box((-.78, .78), (-.42, .55), (1.05, 2.22), .14))                                          # the tall hat, wider at its top
    v.add(v.box((-.90, .90), (-.48, .6), (1.95, 2.25), .08), .05)
    v.add(v.box((-.26, .26), (-.62, 0), (1.12, 2.12), .06))
    for z in (1.32, 1.55, 1.78):
        v.cut(v.box((-.17, .17), (-.80, -.54), (z - .075, z + .075), .02), .015)
    v.add(v.worm(C3((-1.0, -.12, .42), (-.86, -.34, 1.0), (0, -.60, 1.28), (.86, -.34, 1.0), (1.0, -.12, .42)), .17), .05)      # band over his brow
    v.cut(v.worm(C3((-1.0, -.26, .42), (-.86, -.50, 1.0), (0, -.77, 1.28), (.86, -.50, 1.0), (1.0, -.26, .42)), .035), .02)
    v.add(v.egg((0, -.02, .55), (.76, .62, .74)), .06)                                                 # face
    v.cut(e((.33, -.62, .66), (.235, .20, .105), turn=6), .04)
    v.add(e((.33, -.47, .66), (.17, .10, .07)))
    v.add(w(C3((.10, -.60, .80), (.32, -.60, .88), (.58, -.44, .78)), .065), .05)
    v.add(v.worm([(0, -.56, .86), (0, -.76, .50)], [.085, .15]), .07)
    v.add(e((.13, -.66, .47), (.11, .10, .085)), .05)
    v.add(v.worm(C3((-.27, -.52, .20), (0, -.63, .245), (.27, -.52, .20)), .070), .03)
    v.add(v.worm(C3((-.22, -.52, .08), (0, -.61, .055), (.22, -.52, .08)), .075), .03)
    v.add(v.egg((0, -.45, -.12), (.26, .16, .13)), .08)
    v.add(e((.98, -.05, .48), (.17, .30, .30)), .03)                                                   # ear flares
    v.cut(e((1.00, -.36, .48), (.09, .14, .15)), .03)
    v.add(w([(1.0, -.12, .20), (1.02, -.16, -.18)], [.13, .16]), .04)
    v.add(v.egg((0, .15, -.95), (.98, .70, .95)), .10)                                                 # body
    for k in range(6):                                                                                # a collar of shells
        v.add(v.eggs((.12 + .185 * k, -.52 + .030 * k * k * .45, -.42 + .035 * k), (.10, .10, .24)), .02)
    v.add(w(C3((1.0, -.02, -.52), (1.28, -.30, -.86), (1.10, -.74, -.98), (.52, -.86, -.86)), np.linspace(.27, .20, 22)), .08)    # arms laid over
    v.add(e((.40, -.90, -.84), (.24, .13, .15)), .06)
    for k in range(3):
        v.cut(w([(.30 + .08 * k, -1.08, -.92), (.34 + .08 * k, -1.06, -.76)], .018), .01)
    v.add(w(C3((.55, -.1, -1.75), (.98, -.55, -1.42), (.95, -.72, -1.10)), [.34] * 15), .08)             # knees
    v.add(w(C3((.92, -.60, -1.20), (.88, -.62, -1.70), (.80, -.55, -1.95)), [.25] * 15), .08)
    v.add(e((.80, -.72, -2.05), (.30, .42, .17)), .06)
    for k in range(3):
        v.cut(w([(.68 + .12 * k, -1.20, -2.06), (.68 + .11 * k, -.92, -2.0)], .025), .015)
    v.add(v.hull([(-.30, -.62, -1.10), (.30, -.62, -1.10), (0, -.72, -2.05), (-.30, .1, -1.10), (.30, .1, -1.10), (0, .1, -2.05)]), .04)
    v.cut(v.box((-9, 9), (-9, 9), (-9, -2.20)))
    return v.mesh()


def _blade_edge(v, P, thick, bevel=.42):
    d = v.side(P)
    return v.meet(np.broadcast_to(np.minimum(thick, .008 + np.maximum(d, -.05) * bevel)[:, None, :] - np.abs(v.Y), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .008)


def club(long=6.0, vox=.026):
    """A length of the obsidian club's edge: the wood, stepped and cut (club_glass: the stones let into it). Along x, its edge up."""
    v = Mud((-long / 2 - .1, long / 2 + .1), (-.45, .45), (-1.35, .55), vox)
    v.add(v.box((-long / 2, long / 2), (-.30, .30), (-1.2, .30), .10))
    n = 7
    s = long / n
    for y in (1, -1):
        for k in range(n):                                                                            # arrowheads, one in the next
            x = -long / 2 + s * (k + .5)
            for q in (0, .16):
                v.cut(v.worm([(x - s * .40 + q, y * .30, -.02), (x + s * .12 + q, y * .30, -.45), (x - s * .40 + q, y * .30, -.90)], .040), .015)
        for z in (.12, -1.05):
            v.cut(v.worm([(-9, y * .31, z), (9, y * .31, z)], .035), .015)
    v.cut(v.box((-9, 9), (-.10, .10), (.10, 9)), .02)
    return v.mesh()


def club_glass(long=6.0, vox=.020):
    rng = np.random.default_rng(5)
    v = Mud((-long / 2 - .1, long / 2 + .1), (-.16, .16), (-.05, 1.25), vox)
    n, s = 7, long / 7
    for k in range(n):
        x0, x1 = -long / 2 + s * k + .035, -long / 2 + s * (k + 1) - .035
        E = [(x0 + (x1 - x0) * t, .98 + .05 * math.sin(t * math.pi) + rng.uniform(-.10, .035)) for t in np.linspace(.04, .96, 9)]
        v.add(_blade_edge(v, [(x0, 0)] + E + [(x1, 0)], .095, .36))
        for _ in range(8):                                                                            # shells struck off its faces
            y = rng.choice([-1, 1])
            v.cut(v.egg((rng.uniform(x0, x1), y * .16, rng.uniform(.55, 1.0)), (.20, .085, .17)), .008)
    return v.mesh()


# ================================================================ Egypt
def _cloth(v, d=0.0):
    """The headcloth: a dome, wings that widen to the shoulders, lappets down the chest."""
    a = v.egg((0, .25, .75), (1.22 + d, 1.0 + d, 1.15 + d))
    b = np.maximum(v.hull([(-1.0 - d, -.10 - d, 1.1), (1.0 + d, -.10 - d, 1.1), (-1.72 - d, .10 - d, -1.05), (1.72 + d, .10 - d, -1.05), (-1.0, .85 + d, 1.1), (1.0, .85 + d, 1.1), (-1.72 - d, .75 + d, -1.05), (1.72 + d, .75 + d, -1.05)]), v.hulls([(.52, -.42 - d, -.75), (1.30 + d, -.10 - d, -.75), (.52, -.52 - d, -2.15), (1.16 + d, -.34 - d, -2.15), (.52, .5, -.75), (1.3 + d, .5, -.75), (.52, 0, -2.15), (1.16, 0, -2.15)]))
    h = np.clip(.5 + .5 * (a - b) / .18, 0, 1)
    return a * h + b * (1 - h) + .18 * h * (1 - h)


def pharaoh(vox=.030):
    """The gold face (pharaoh_blue: the stripes of his headcloth, his brows and beard)."""
    v = Mud((-1.95, 1.95), (-1.45, 1.3), (-2.35, 2.25), vox)
    e, w = v.eggs, v.worms
    v.add(_cloth(v))
    v.cut(v.egg((0, -.55, .12), (.80, .72, 1.02)), .05)
    v.add(v.egg((0, -.12, .16), (.76, .72, .98)), .03)                                                 # face
    v.add(v.egg((0, -.30, -.55), (.46, .46, .38)), .16)
    v.add(v.worm([(0, -.66, .44), (0, -.98, .0)], [.09, .135]), .08)
    v.add(e((.12, -.86, -.03), (.10, .10, .08)), .04)
    v.cut(e((.33, -.86, .30), (.23, .17, .10), turn=-6), .03)
    v.add(e((.33, -.69, .30), (.18, .10, .075)))
    v.add(v.worm(C3((-.24, -.74, -.30), (-.09, -.85, -.265), (0, -.85, -.285), (.09, -.85, -.265), (.24, -.74, -.30)), .060), .03)
    v.add(v.worm(C3((-.20, -.74, -.40), (0, -.85, -.44), (.20, -.74, -.40)), .070), .03)
    v.add(e((.84, -.28, .22), (.10, .22, .30), tip=-10), .04)
    v.cut(e((.90, -.42, .22), (.05, .14, .18)), .02)
    v.add(v.worm(C3((-.92, -.20, .80), (-.55, -.66, 1.06), (0, -.86, 1.12), (.55, -.66, 1.06), (.92, -.20, .80)), .105), .03)        # brow band
    v.add(v.worm(C3((0, -.86, 1.10), (0, -1.12, 1.35), (0, -.94, 1.66), (0, -1.12, 1.90)), [.10, .11, .12, .13, .15, .17, .19, .20, .20, .19, .17, .15, .13, .12, .12, .12, .12, .11, .10, .10, .09, .08][:22]), .03)      # the snake on his brow
    v.add(v.egg((0, -1.20, 1.92), (.10, .17, .085)), .03)
    for k in range(4):                                                                                # his collar
        R = 1.0 + .26 * k
        v.add(v.worm(C3((-R * .62, -.62 + .02 * k, -1.02 - .16 * k), (0, -.70 + .02 * k, -1.18 - .24 * k), (R * .62, -.62 + .02 * k, -1.02 - .16 * k)), .075), .03)
    v.cut(v.box((-9, 9), (.62, 9), (-9, 9)), .05)
    return v.mesh()


def pharaoh_blue(vox=.030):
    v = Mud((-1.95, 1.95), (-1.45, 1.0), (-2.35, 2.05), vox)
    H = np.hypot(v.X, (v.Z - .1) * 1.0)
    band = .078 - np.abs(((v.Z * .92 + np.abs(v.X) * .32 + 40) % .30) - .15)
    s = v.meet(_cloth(v, .030).astype(np.float32), np.broadcast_to(band, v.F.shape).astype(np.float32), .02)
    s = np.minimum(s, -v.egg((0, -.55, .12), (.90, .92, 1.13)))
    s = np.minimum(s, np.broadcast_to(np.where(np.abs(v.X) < .55, .02 + v.Z * 1.0 - .75, 9), s.shape))
    v.add(np.minimum(s, .55 - v.Y))
    w = v.worms
    v.add(w(C3((.12, -.72, .52), (.34, -.74, .58), (.62, -.52, .50)), .042), .0)
    v.add(w(C3((.50, -.66, .30), (.66, -.50, .27), (.80, -.36, .26)), .034), .0)
    v.add(v.lathe([(-1.75, .15), (-1.60, .19), (-.62, .13)], (0, -.80)))
    for z in np.arange(-1.62, -.66, .12):
        v.cut(v.hoop((0, -.80, z), .185, .026, 'z'), .012)
    v.add(v.worm(C3((0, -.80, -1.66), (0, -.90, -1.86), (0, -1.06, -1.88)), [.15] * 8 + [.10] * 7), .05)
    return v.mesh()


def cobra(vox=.028):
    """Reared up, hood out, on its own coils."""
    v = Mud((-1.55, 1.55), (-1.5, 1.25), (-2.1, 2.2), vox)
    e, w = v.eggs, v.worms
    for R, z, r in ((1.02, -1.78, .30), (.78, -1.34, .28), (.52, -.96, .26)):
        v.add(v.hoop((0, .15, z), R, r, 'z', .86), .02)
    v.add(v.worm(C3((.45, .10, -.95), (.20, .52, -.55), (0, .52, .0), (0, .22, .60), (0, .02, 1.20)), np.linspace(.30, .26, 29)), .08)
    v.add(v.egg((0, .10, .55), (.92, .26, 1.06), tip=-6), .14)                                         # the hood
    v.cut(v.egg((0, -.42, .46), (.72, .34, .92), tip=-6), .08)
    v.add(v.worm(C3((0, .16, -.45), (0, -.08, .35), (0, -.12, 1.25)), .25), .10)
    for k in range(11):                                                                               # belly plates
        z = -.30 + .135 * k
        v.cut(v.worm(C3((-.22, -.26, z + .05), (0, -.40, z - .01), (.22, -.26, z + .05)), .022), .012)
    for s in (1, -1):
        for k in range(5):
            v.cut(v.worm(C3((s * .30, -.12, .95 - .26 * k), (s * .52, -.13, 1.02 - .27 * k), (s * .78, -.05, .86 - .22 * k)), .020), .012)
    v.add(v.egg((0, -.22, 1.52), (.36, .52, .25), tip=8), .12)                                         # head
    v.add(v.egg((0, -.58, 1.44), (.24, .30, .15)), .08)
    v.cut(v.worm(C3((-.27, -.40, 1.36), (-.18, -.78, 1.38), (0, -.89, 1.39), (.18, -.78, 1.38), (.27, -.40, 1.36)), .022), .01)
    v.add(e((.235, -.50, 1.60), (.075, .09, .07)), .02)
    v.add(w([(.05, -.86, 1.36), (.05, -.90, 1.16)], [.035, .012]))
    v.add(v.egg((0, .02, 1.96), (.30, .085, .30)), .03)    # a sun on its head
    v.add(v.hoop((0, .02, 1.96), .27, .045), .02)
    return v.mesh()


def beetle(vox=.026):
    """The scarab, to be let into something: its back out."""
    v = Mud((-1.6, 1.6), (-1.05, .15), (-1.75, 1.7), vox)
    e, w = v.eggs, v.worms
    b = np.minimum(v.egg((0, .05, -.35), (.98, .92, 1.22)), -v.Y * 1.0)
    v.add(b)
    on = lambda x, z: (x, .05 - .92 * math.sqrt(max(.02, 1 - (x / .98) ** 2 - ((z + .35) / 1.22) ** 2)), z)      # a point on its back
    v.cut(v.worm([on(0, z) for z in np.linspace(.42, -1.52, 16)], .045), .025)
    v.cut(v.worm([on(x, .44 - .10 * x * x) for x in np.linspace(-.76, .76, 16)], .055), .03)
    for k in range(4):                                                                                # ribs down its wing cases
        v.cut(w([on((.17 + .185 * k) * (1 - .55 * t ** 2.5), .28 - .10 * k - (1.62 - .10 * k) * t) for t in np.linspace(0, 1, 16)], .026), .015)
    v.add(np.minimum(v.egg((0, .05, .72), (.80, .68, .48)), -v.Y), .03)                                 # its shield and shovel of a head
    v.add(np.minimum(v.egg((0, .02, 1.18), (.46, .40, .34)), -v.Y), .03)
    for k in range(5):
        a = (k - 2) * .42
        v.add(v.worm([(.38 * math.sin(a), -.16, 1.18 + .26 * math.cos(a)), (.52 * math.sin(a), -.10, 1.18 + .42 * math.cos(a))], [.085, .04]), .02)
    v.cut(e((.20, -.38, 1.14), (.06, .07, .05)), .015)
    for P in (((.55, -.14, .82), (1.10, -.20, 1.00), (1.12, -.12, 1.50)), ((.82, -.12, .10), (1.34, -.24, .20), (1.46, -.10, -.42)), ((.80, -.12, -.52), (1.28, -.24, -.70), (1.16, -.10, -1.48))):
        v.add(w(C3(*P), np.linspace(.15, .075, 15)), .03)
        q = C3(*P)
        for k in range(8, 15, 2):
            v.add(w([q[k], q[k] + (.12, -.02, .02)], [.05, .015]), .01)
    return v.mesh()


# ================================================================ Cyclades
def helm(vox=.030):
    """A bronze helmet with nobody in it: two eyes and a nose-piece, open down the front (helm_crest: its horsehair)."""
    v = Mud((-1.35, 1.35), (-1.65, 1.55), (-2.1, 1.65), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .05, .35), (1.10, 1.38, 1.22)))
    v.add(v.lathe([(-1.95, .98), (-1.6, .90), (-.9, .98), (.4, 1.08)], (0, .06), squash=1.22), .10)
    v.cut(np.maximum(v.egg((0, .05, .32), (.96, 1.24, 1.08)), v.lathe([(-9, .80), (-1.6, .77), (-.9, .84), (.4, .95)], (0, .06), squash=1.22)), .05)
    v.cut(e((.47, -1.25, .10), (.33, .62, .17), turn=8), .04)
    v.cut(v.hull([(-.085, -2, -.30), (.085, -2, -.30), (-.16, -2, -2.3), (.16, -2, -2.3), (-.085, -.6, -.30), (.085, -.6, -.30), (-.16, -.6, -2.3), (.16, -.6, -2.3)]), .03)
    v.cut(e((.19, -1.4, -.22), (.075, .5, .34)), .03)
    v.add(w([(.13, -1.17, -.42), (.165, -1.09, -.95), (.19, -1.06, -1.6), (.20, -1.12, -1.93)], .052), .03)           # a rim down the slit
    v.add(v.hull([(-.10, -1.42, .45), (.10, -1.42, .45), (-.13, -1.44, -.60), (.13, -1.44, -.60), (0, -1.54, .40), (0, -1.58, -.58), (-.09, -1.20, .45), (.09, -1.20, .45), (-.10, -1.22, -.60), (.10, -1.22, -.60)]), .02)
    v.add(w(C3((.10, -1.42, .42), (.50, -1.30, .36), (.86, -.88, .24), (1.05, -.30, .10)), .055), .02)       # a raised brow line
    v.add(v.worm(C3((0, -1.36, .55), (0, -1.10, 1.18), (0, .0, 1.60), (0, 1.10, 1.22), (0, 1.46, .35)), .12), .06)       # what the crest sits on
    for k in range(11):
        a = -2.0 + .40 * k
        for s in (1, -1):
            x, y = .985 * math.sin(a) * s, .06 - 1.20 * math.cos(a)
            if y > -.95:
                v.add(v.egg((x * 1.0, y, -1.78), (.055, .055, .055)), .01)
    v.cut(v.box((-9, 9), (-9, 9), (-9, -1.97)), .02)
    return v.mesh()


def helm_crest():
    rng, out = np.random.default_rng(3), []
    for a in np.linspace(-1.02, 1.62, 74):                                                             # tufts, front to back
        for x in (-.075, 0, .075):
            d = np.array([0, math.sin(a), math.cos(a)])
            r = np.array([0, 1.42, 1.22])
            p = np.array([x, 0, .35]) + d * r * 1.03
            t = np.array([0, math.cos(a), -math.sin(a)])
            L = .85 + .16 * math.sin(a * 2 + .6) + rng.uniform(-.05, .05)
            q = C3(p, p + d * L * .55 + (x * .7, 0, 0) + t * .03, p + d * L + (x * 1.8 + rng.uniform(-.03, .03), 0, 0) + t * (.16 + .20 * max(a, 0)))
            out.append(tube(q, np.linspace(.055, .022, len(q)), 6))
    return join(out)


def amphora(vox=.028):
    """An oil jar, two handles, bands let round it. Hollow."""
    v = Mud((-1.45, 1.45), (-1.35, 1.35), (-2.15, 2.0), vox)
    v.add(v.lathe([(-2.05, .30), (-1.98, .42), (-1.86, .42), (-1.74, .26), (-1.45, .42), (-.7, .98), (0, 1.18), (.5, 1.10), (.82, .72), (1.0, .44), (1.55, .38), (1.66, .56), (1.88, .58), (1.92, .50)]), .02)
    v.cut(v.lathe([(-1.35, .20), (-.65, .82), (0, 1.02), (.5, .94), (.80, .56), (1.0, .30), (1.6, .26), (2.2, .46)]), .03)
    for s in (1, -1):
        for y in (-.075, .075):
            v.add(v.worm(C3((s * .36, y, 1.44), (s * .86, y, 1.62), (s * 1.18, y, 1.20), (s * 1.14, y, .62), (s * .98, y, .42)), .095), .04)
    for z, r in ((.60, 1.02), (-.10, 1.185), (-.36, 1.13), (-1.05, .73)):
        v.add(v.hoop((0, 0, z), r, .040, 'z'), .02)
    for k in range(20):                                                                               # rays up from its foot, waves round its belly
        a = TAU * k / 20
        c, s = math.sin(a), math.cos(a)
        v.add(v.worm([(c * .40, s * .40, -1.44), (c * .70, s * .70, -1.10)], [.060, .012]), .01)
        t = np.linspace(0, 1.25, 9)
        R = 1.165
        b = a + t * TAU / 20
        v.add(v.worm(np.c_[R * np.sin(b), R * np.cos(b), .16 + .12 * np.sin(t * math.pi * 1.3)], np.linspace(.040, .018, 9)), .01)
    return v.mesh()


# ================================================================ Atlantis
def bull(vox=.030):
    """The beast off their coffins, all flat faces (bull_light: what shows through it)."""
    v = Mud((-2.35, 2.35), (-1.25, .7), (-2.1, 2.1), vox)
    H = v.hulls
    for s in (1, -1):
        m = lambda *P: [(s * x, y, z) for x, y, z in P]
        v.add(v.hull(m((0, -.42, 1.28), (.42, -.30, 1.42), (.62, -.05, .55), (.70, 0, .10), (.40, -.30, -.62), (.24, -.30, -1.95), (0, -.40, -1.95), (0, -.72, -.55), (0, -.80, .28), (.30, -.55, .20), (0, .45, 1.2), (.50, .35, 1.0), (.55, .35, .1), (.20, .25, -1.8), (0, .25, -1.8))))
        v.add(v.hull(m((.12, -.52, 1.05), (.60, -.38, .86), (.80, -.36, .40), (.70, -.62, .32), (.10, -.90, .02), (.08, -.86, .32), (.30, -.10, .90), (.7, 0, .4))), .01)             # brow
        v.add(v.hull(m((.02, -.86, -.05), (.20, -.62, -.10), (.14, -.42, -1.98), (.02, -.55, -2.02), (.02, -.2, 0), (.15, -.1, -1.9))), .01)      # the long nose
        v.add(v.hull(m((.55, -.34, .92), (.55, -.30, .46), (1.55, -.46, .62), (1.45, -.44, 1.05), (.55, .16, .92), (.55, .16, .46), (1.50, -.05, .66), (1.42, -.05, 1.0))), .01)       # horns: out, then up
        v.add(v.hull(m((1.36, -.46, 1.05), (1.58, -.46, .60), (2.05, -.72, 1.10), (1.95, -.80, 1.95), (1.42, -.05, 1.0), (1.55, -.05, .66), (1.95, -.42, 1.15), (1.96, -.70, 1.80))), .01)
        v.cut(v.hull(m((.24, -1.2, .16), (.62, -1.2, .32), (.52, -1.2, -.02), (.28, -.42, .13), (.56, -.36, .24), (.48, -.36, .02))), .015)
        v.cut(v.worm(m((.32, -.50, -.10), (.23, -.52, -1.70)), .040), .015), v.cut(v.worm(m((.16, -.66, 1.02), (.62, -.44, .62), (1.40, -.52, .82), (1.80, -.78, 1.30)), .045), .015)
        v.cut(v.hull(m((.05, -.9, -1.62), (.16, -.9, -1.55), (.14, -.9, -1.80), (.05, -.3, -1.65), (.14, -.3, -1.6), (.12, -.3, -1.78))), .01)
    return v.mesh()


def bull_light(vox=.030):
    v = Mud((-2.35, 2.35), (-1.1, .3), (-2.1, 2.1), vox)
    for s in (1, -1):
        v.add(v.egg((s * .43, -.36, .15), (.22, .15, .16)))
        v.add(v.worm([(s * .32, -.45, -.10), (s * .23, -.47, -1.70)], .030)), v.add(v.worm([(s * .16, -.60, 1.02), (s * .62, -.38, .62), (s * 1.40, -.47, .82), (s * 1.80, -.73, 1.30)], .032))
    return v.mesh()


def _shard(a, b, r, n=6, turn=0.0):
    """Points of a crystal from a to b: six sides and a struck point."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 1, .2))
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    P = []
    for t, q in ((0, .80), (.70, 1.0)):
        for k in range(n):
            g = TAU * k / n + turn
            P.append(a + (b - a) * t + r * q * (1 + .22 * math.sin(k * 2.1 + turn * 5)) * (u * math.cos(g) + w * math.sin(g)))
    return P + [b + u * r * .18, b]


SHARDS = [((0, .1, -1.3), (.15, -.75, 1.75), .42, .3), ((.35, .1, -1.0), (1.15, -.85, .80), .30, .9), ((-.35, .1, -.9), (-1.05, -.80, 1.05), .32, .1), ((.15, 0, -1.2), (.70, -1.25, -.55), .22, .5), ((-.25, 0, -1.2), (-.85, -1.20, -.50), .21, 1.2), ((.55, .1, -.6), (1.55, -.35, .05), .19, .2), ((-.55, .1, -.7), (-1.50, -.40, .30), .18, .7), ((-.15, .1, -.8), (-.40, -1.10, .55), .20, .4)]


def tide(vox=.028):
    """What the sea grew in a broken wall: blue stones that light themselves (tide_wall: the slabs they came through)."""
    v = Mud((-1.7, 1.7), (-1.4, .5), (-1.5, 1.9), vox)
    for a, b, r, t in SHARDS:
        v.add(v.hull(_shard(a, b, r, 6, t)))
    return v.mesh()


def tide_wall(vox=.030):
    rng = np.random.default_rng(8)
    v = Mud((-2.2, 2.2), (-.65, .75), (-2.0, 1.6), vox)
    for k in range(11):
        a = TAU * k / 11
        o = np.array([1.32 * math.sin(a), .22, -.25 + 1.12 * math.cos(a)])
        P = o + rng.uniform(-1, 1, (11, 3)) * (.52, .52, .50)
        v.add(v.hull(P), .01)
    v.cut(v.box((-9, 9), (.55, 9), (-9, 9)), .03)
    return v.mesh()


# ================================================================ Tibet
def claw(vox=.028):
    """The hand that was in the ice, and what was done to keep it: bones, long nails (claw_wrap: the bandage round its wrist)."""
    v = Mud((-2.15, 2.15), (-1.75, .85), (-2.5, 2.5), vox)
    F = [((.60, .05, -.55), (.92, -.12, .42), (1.30, -.42, 1.10), (1.52, -.85, 1.55), (1.50, -1.45, 1.82)), ((.24, .0, -.45), (.32, -.16, .62), (.48, -.42, 1.42), (.58, -.92, 1.95), (.52, -1.58, 2.22)),
         ((-.12, .0, -.45), (-.20, -.16, .60), (-.28, -.42, 1.40), (-.32, -.92, 1.92), (-.26, -1.56, 2.16)), ((-.48, .05, -.55), (-.72, -.12, .40), (-1.02, -.40, 1.05), (-1.18, -.82, 1.50), (-1.12, -1.38, 1.74)), ((-.62, .0, -.95), (-1.18, -.30, -.50), (-1.62, -.62, .02), (-1.78, -1.12, .35), (-1.68, -1.62, .52))]
    for P in F:
        P = np.array(P)
        for j, (a, b) in enumerate(zip(P[:4], P[1:4])):
            r = .165 - .022 * j
            v.add(v.worm(np.array([a + (b - a) * t for t in np.linspace(.03, .97, 7)]), r * np.array([1.25, .92, .72, .66, .72, .95, 1.28])), .02)
        q = C3(P[3] - (P[3] - P[2]) * .10, P[3] + (P[4] - P[3]) * .45 + (0, -.05, .14), P[4])
        v.add(v.worm(q, np.linspace(.165, .012, len(q))), .02)                                         # nails like hooks
    rng = np.random.default_rng(2)
    for k in range(9):                                                                                # the small bones of the wrist
        v.add(v.egg((-.42 + .30 * (k % 4) + .1 * (k // 4), .08 + .10 * (k % 2), -.80 - .26 * (k // 4)), (.21, .20, .18), turn=rng.uniform(-40, 40)), .025)
    for x, r in ((.22, .24), (-.26, .20)):
        v.add(v.worm(C3((x, .12, -1.18), (x * .9, .16, -1.80), (x * 1.05, .14, -2.40)), [r * 1.2, r * 1.05] + [r * .85] * 13), .03)
    return v.mesh()


def claw_wrap(vox=.028):
    v = Mud((-.85, .85), (-.7, .9), (-2.35, -1.1), vox)
    for k in range(6):
        z = -1.36 - .155 * k
        t = np.linspace(0, TAU, 40)
        v.add(v.worm(np.c_[.44 * np.sin(t) * (1 + .03 * (k % 2)), .14 - .34 * np.cos(t), z + .10 * np.sin(t + k * 1.3)], .115), .015)
    v.add(v.worm(C3((.36, -.18, -1.62), (.62, -.36, -1.95), (.58, -.34, -2.28)), [.09, .10] + [.075] * 13), .02)
    return v.mesh()


def prayer_wheel(vox=.026):
    """A drum on a stick, to be sent round with the wrist (prayer_stick; prayer_bob: the weight on its chain)."""
    v = Mud((-1.25, 1.25), (-1.25, 1.25), (-.75, 2.35), vox)
    v.add(v.lathe([(-.55, .82), (-.42, 1.10), (-.28, 1.10), (-.26, .98), (1.10, .98), (1.12, 1.10), (1.26, 1.10), (1.34, .92), (1.62, .50), (1.78, .26), (1.86, .20), (1.92, .28), (2.02, .28), (2.16, .10), (2.28, .03)]))
    n = 12
    for k in range(n):                                                                                # lotus petals on top and round its foot
        a = TAU * k / n
        c, s = math.sin(a), math.cos(a)
        v.add(v.egg((c * .82, s * .82, 1.44), (.17, .17, .20), yaw=0), .02), v.add(v.egg((c * .92, s * .92, -.52), (.18, .18, .17)), .02)
    for z in (-.10, .94):
        v.add(v.hoop((0, 0, z), .985, .036, 'z'), .01)
    rng = np.random.default_rng(9)
    m = 14
    for k in range(m):                                                                                # a hand nobody reads, standing up all round it
        a = TAU * k / m
        f = lambda da, z: (.985 * math.sin(a + da), .985 * math.cos(a + da), z)
        v.add(v.worm([f(-.17, .72), f(.17, .72)], .045), .01)
        for j in range(3):
            d = -.11 + .11 * j + rng.uniform(-.02, .02)
            z = rng.uniform(.10, .36)
            v.add(v.worm([f(d, .70), f(d + rng.uniform(-.06, .06), (z + .7) / 2), f(d + rng.uniform(-.10, .10), z)], [.045, .040, .020]), .01)
        if rng.random() < .6:
            v.add(v.worm([f(-.12, .40), f(.10, .34)], .036), .01)
    return v.mesh()


def prayer_stick(vox=.026):
    v = Mud((-.45, .45), (-.45, .45), (-3.1, -.4), vox)
    v.add(v.lathe([(-3.0, .20), (-2.92, .30), (-2.70, .32), (-2.55, .20), (-1.6, .235), (-.95, .20), (-.80, .34), (-.68, .34), (-.58, .16), (-.45, .16)]), .02)
    for z in (-2.35, -2.25, -1.10):
        v.cut(v.hoop((0, 0, z), .24, .028, 'z'), .012)
    return v.mesh()


def prayer_bob():
    q = C3((.98, -.25, .45), (1.45, -.45, .42), (1.80, -.55, .05), (1.92, -.58, -.40))
    v = Mud((1.6, 2.25), (-.92, -.25), (-1.05, -.35), .024)
    v.add(v.egg((1.92, -.58, -.66), (.23, .23, .24))), v.add(v.lathe([(-1.0, .05), (-.90, .10), (-.80, .16)], (1.92, -.58)), .02), v.add(v.hoop((1.92, -.58, -.64), .235, .035, 'z'), .01)
    return join([chain(q, .26, .034), v.mesh()])


# ================================================================ Shenzhou
def dragon_head(vox=.030):
    """Off the prow of a junk: jaws open, horns laid back, a mane like fire (dragon_pearl: in its teeth)."""
    v = Mud((-1.85, 1.85), (-2.45, 1.75), (-1.95, 2.35), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .15, .45), (.86, 1.0, .80)))
    v.add(v.worm(C3((0, 1.6, -.60), (0, .9, -.25), (0, .25, .15)), np.linspace(.95, .70, 15)), .20)
    v.add(v.egg((0, -1.0, .42), (.60, 1.15, .34), tip=-6), .20)                                        # snout
    v.add(v.egg((0, -1.86, .52), (.52, .36, .30)), .14)
    v.add(e((.27, -2.02, .72), (.21, .20, .17)), .08), v.cut(e((.28, -2.24, .72), (.09, .16, .08)), .03)
    v.add(v.worm(C3((0, -1.65, .78), (0, -1.1, .74), (0, -.6, .95), (0, -.2, 1.16)), .10), .10)
    for k in range(5):
        v.cut(v.worm(C3((-.30, -1.66 + .22 * k, .72), (0, -1.70 + .22 * k, .90), (.30, -1.66 + .22 * k, .72)), .025), .015)       # the snarl, in folds
    v.add(v.egg((0, -.85, -.72), (.50, 1.05, .22), tip=14), .16)                                       # under jaw
    v.add(w(C3((.44, -1.50, -.80), (.60, -.7, -.66), (.78, .0, -.20)), .17), .12)
    v.cut(v.egg((0, -1.35, -.14), (.48, 1.05, .36), tip=5), .06)
    v.add(v.worm(C3((0, -.45, -.42), (0, -1.20, -.52), (0, -1.75, -.46), (0, -2.05, -.18)), [.24] * 8 + list(np.linspace(.23, .05, 14))), .04)      # tongue
    v.cut(e((.50, -.62, .78), (.25, .30, .20), turn=-14), .04)
    v.add(e((.50, -.48, .78), (.19, .19, .16)))
    v.cut(e((.55, -.68, .78), (.06, .07, .06)), .015)
    v.add(w(C3((.14, -.86, .92), (.48, -.80, 1.12), (.86, -.42, 1.05), (1.18, -.05, 1.25)), np.linspace(.16, .06, 22)), .06)
    v.add(w(C3((.26, .10, 1.10), (.48, .55, 1.62), (.78, 1.05, 1.82), (.98, 1.55, 2.22)), np.linspace(.21, .05, 22)), .06)          # horns, with a branch
    v.add(w(C3((.58, .72, 1.70), (.90, .72, 1.98), (1.02, .92, 2.26)), np.linspace(.13, .04, 15)), .04)
    v.add(w(C3((.72, .05, .50), (1.18, .22, .62), (1.50, .58, .92)), np.linspace(.22, .06, 15)), .06)       # ears
    for z, x, y, L in ((.20, .80, .10, 1.0), (-.15, .84, .05, 1.05), (-.50, .74, -.05, 1.0), (-.82, .52, -.12, .85)):
        v.add(w(C3((x, y, z), (x + .34 * L, y + .42, z - .10), (x + .52 * L, y + .95, z + .16), (x + .86 * L, y + 1.35, z + .02)), np.linspace(.21, .03, 22)), .05)     # mane
    v.add(w(C3((.42, -1.90, .40), (.92, -2.05, .30), (1.15, -1.70, -.10), (1.55, -1.75, -.30)), np.linspace(.075, .025, 22)), .03)   # whiskers
    v.add(v.worm(C3((0, -1.72, -.92), (.02, -1.80, -1.35), (-.04, -1.55, -1.75)), np.linspace(.15, .03, 15)), .05)
    v.add(w(C3((.16, -1.55, -.92), (.22, -1.55, -1.30), (.16, -1.32, -1.60)), np.linspace(.13, .03, 15)), .05)
    for i in range(3):                                                                                # scales down its neck
        for k in range(7):
            a = -1.3 + 2.6 * k / 6 + (.2 if i % 2 else 0)
            v.cut(v.worm(C3(*[((.86 + .03 * i) * math.sin(a + d), .62 + .34 * i + q, -.15 - .17 * i + (.86 + .03 * i) * math.cos(a + d)) for d, q in ((-.19, -.10), (0, .14), (.19, -.10))]), .030), .015)
    return v.mesh()


def dragon_teeth(vox=.024):
    v = Mud((-.65, .65), (-2.3, -.8), (-.85, .45), vox)
    for x, y, h, z in ((.42, -1.92, .44, .28), (.47, -1.55, .24, .22), (.48, -1.20, .22, .18), (.17, -2.08, .22, .30)):
        v.add(v.worms([(x, y, z), (x * .98, y - .02, z - h)], [.095, .018]), .015)
    for x, y, h in ((.40, -1.66, .36), (.43, -1.30, .22), (.44, -.98, .20)):
        v.add(v.worms([(x, y, -.66), (x, y - .02, -.66 + h)], [.09, .018]), .015)
    return v.mesh()


def dragon_pearl():
    return ball((0, -1.62, -.02), .27, 26)


def soldier(vox=.028):
    """One of the ten thousand: his hair tied up to one side, his moustache, his scarf and the plates of his coat."""
    v = Mud((-1.75, 1.75), (-1.2, 1.15), (-2.15, 2.15), vox)
    e, w = v.eggs, v.worms
    v.add(v.egg((0, .08, .55), (.70, .80, .92)))
    v.add(v.egg((0, -.18, .12), (.56, .56, .52)), .14)
    v.add(v.worm([(0, -.62, .74), (0, -.88, .36)], [.085, .13]), .08), v.add(e((.11, -.77, .33), (.095, .09, .075)), .04)
    v.cut(e((.29, -.78, .62), (.20, .16, .10), turn=-5), .05)
    v.add(e((.29, -.61, .62), (.15, .10, .075)))
    v.cut(w(C3((.16, -.71, .60), (.29, -.72, .61), (.42, -.65, .60)), .016), .008)
    v.add(w(C3((.10, -.72, .77), (.30, -.71, .83), (.52, -.55, .76)), .050), .03)
    v.add(e((.36, -.46, .33), (.20, .17, .17)), .10)
    v.add(w(C3((.03, -.76, .185), (.18, -.73, .15), (.36, -.60, .10), (.43, -.55, .16)), np.linspace(.065, .025, 22)), .02)          # moustache
    v.add(v.worm(C3((-.16, -.70, .06), (0, -.76, .075), (.16, -.70, .06)), .050), .02), v.add(v.worm(C3((-.13, -.69, -.03), (0, -.76, -.045), (.13, -.69, -.03)), .055), .02)
    v.add(v.egg((0, -.62, -.24), (.17, .14, .13)), .06), v.add(v.worm([(0, -.72, -.10), (0, -.76, -.24)], [.045, .03]), .02)
    v.add(e((.72, .02, .48), (.095, .20, .26)), .04), v.cut(e((.77, -.10, .48), (.05, .10, .15)), .02)
    v.add(v.egg((0, .16, .98), (.76, .84, .62)), .03)                                                  # hair, combed, a plait round it, a knot on top to the right
    for k in range(15):
        x = -.92 + 1.84 * k / 14
        a, b = np.array([x, -math.sqrt(1 - x * x) * .97, .24]), np.array([.36, .02, .93])
        q = np.array([(a * (1 - t) + b * t) / np.linalg.norm(a * (1 - t) + b * t) for t in np.linspace(0, 1, 12)])
        v.cut(v.worm(np.array([0, .16, .98]) + q * (.76, .84, .62), .024), .012)
    v.add(v.worm(C3((-.72, -.10, .84), (-.38, -.62, .98), (0, -.72, 1.02), (.38, -.62, .98), (.72, -.10, .84)), .060), .03)
    v.add(v.egg((.30, .18, 1.72), (.34, .36, .34)), .05), v.add(v.hoop((.28, .18, 1.50), .30, .075, 'z'), .02)
    for k in range(6):
        v.cut(v.worm(C3((.30 + .33 * math.sin(k), .18 - .33 * math.cos(k), 1.62), (.30 + .24 * math.sin(k + .5), .18 - .24 * math.cos(k + .5), 1.92), (.30, .18, 2.06)), .018), .01)
    v.add(v.egg((0, .10, -.42), (.42, .42, .42)), .08)
    for k in range(4):                                                                                # scarf
        v.add(v.hoop((0, .10, -.52 - .17 * k), .52 + .10 * k, .13, 'z', .92), .03)
    v.add(v.worm(C3((-.45, -.45, -.95), (0, -.72, -1.10), (.45, -.45, -.95)), .13), .04)
    v.add(np.minimum(v.egg((0, .15, -2.05), (1.55, .92, 1.20)), v.Z + 2.10), .06)                       # shoulders in plates
    for r in range(3):
        for k in range(-4, 5):
            a = k * .34 + (.17 if r % 2 else 0)
            z = -1.32 - .29 * r
            q = (1 - ((z + 2.05) / 1.20) ** 2) ** .5
            p = np.array([1.55 * q * math.sin(a), .15 - .92 * q * math.cos(a), z])
            if abs(a) < 1.45:
                t = np.array([math.cos(a) * 1.55, .92 * math.sin(a), 0]) * q                          # along his shoulder, down it, and out from it
                t /= np.linalg.norm(t)
                n = np.array([math.sin(a) / 1.55, -math.cos(a) / .92, .30])
                n /= np.linalg.norm(n)
                d = np.cross(n, t)
                d *= -np.sign(d[2])
                c = p + n * (.035 + .012 * r)
                v.add(v.hull([c + t * x + d * y + n * z for x in (-.225, .225) for y in (-.16, .19) for z in (-.10, .035 + .03 * (y > 0))]), .006)
                for x in (-.12, .12):
                    v.add(v.egg(c + t * x - d * .08 + n * .045, (.034, .034, .034)), .004)
    return v.mesh()


def ridge(vox=.030):
    """A length of a temple's roof: the ridge curling up at both ends, tiles running down from it (ridge_beam: the red wood it lies on)."""
    v = Mud((-2.9, 2.9), (-.95, .95), (-1.15, 1.5), vox)
    x = np.linspace(-2.6, 2.6, 33)
    up = .34 * (np.abs(x) / 2.6) ** 3.2 + .02
    P = np.c_[x, 0 * x, .55 + up * 1.0]
    v.add(v.worm(P, .21)), v.add(v.worm(P + (0, 0, -.26), .17), .03)
    for s in (1, -1):                                                                                 # its ends stand up and curl
        v.add(v.worm(C3((s * 2.35, 0, .80), (s * 2.68, 0, 1.02), (s * 2.66, 0, 1.34), (s * 2.40, 0, 1.38), (s * 2.38, 0, 1.18)), np.linspace(.21, .07, 29)), .05)
        v.add(v.worm(C3((s * 2.40, 0, .60), (s * 2.70, 0, .66), (s * 2.80, 0, .90)), np.linspace(.15, .04, 15)), .04)
    v.add(v.egg((0, 0, .98), (.26, .26, .30)), .05), v.add(v.egg((0, 0, 1.30), (.13, .13, .16)), .03)
    for k in range(13):
        q = -2.28 + .38 * k
        z = .45 + .34 * (abs(q) / 2.6) ** 3.2
        for s in (1, -1):
            R = C3((q, s * .12, z), (q, s * .46, z - .32), (q, s * .78, z - .52))
            v.add(v.worm(R, .135), .02)
            for t in (4, 9):
                v.add(v.egg(R[t], (.155, .10, .150), tip=-40 * s), .01)
            v.add(v.egg((q, s * .82, z - .55), (.155, .055, .155)), .01), v.cut(v.egg((q, s * .92, z - .55), (.075, .06, .075)), .01)
    y = np.abs(v.Y)
    for k in range(12):                                                                              # the hollow tiles between
        q = -2.09 + .38 * k
        z = .36 + .34 * (abs(q) / 2.6) ** 3.2
        v.add(v.worm(C3((q, 0, z), (q, -.44, z - .34), (q, -.74, z - .53)), .10), .01), v.add(v.worm(C3((q, 0, z), (q, .44, z - .34), (q, .74, z - .53)), .10), .01)
    return v.mesh()


def ridge_beam(vox=.030):
    v = Mud((-2.5, 2.5), (-.85, .85), (-1.10, .5), vox)
    v.add(v.box((-2.35, 2.35), (-.22, .22), (-.98, -.62), .04))
    for k in range(7):
        q = -2.0 + .667 * k
        z = .02 + .34 * (abs(q) / 2.6) ** 3.2
        v.add(v.box((q - .09, q + .09), (-.70, .70), (z - .36, z - .18), .03))
        v.add(v.hull([(q - .13, -.42, z - .3), (q + .13, -.42, z - .3), (q - .13, .42, z - .3), (q + .13, .42, z - .3), (q - .13, -.18, -.66), (q + .13, -.18, -.66), (q - .13, .18, -.66), (q + .13, .18, -.66)]), .02)
    return v.mesh()


# ================================================================ Borneo
def elephant(vox=.030):
    """The one in the temple doors (elephant_tusks go with it)."""
    v = Mud((-2.35, 2.35), (-1.7, .9), (-2.35, 1.85), vox)
    e, w = v.eggs, v.worms
    for s in (1, -1):                                                                                 # ears: leaves, curling forward at the edge
        P = spline([(s * .55, 1.0), (s * 1.10, 1.45), (s * 1.80, 1.35), (s * 2.18, .75), (s * 2.02, .05), (s * 1.62, -.42), (s * 1.15, -.72), (s * .80, -.35), (s * .55, .1)], 8, closed=True)
        d = v.side(P)
        x = np.abs(v.x[:, None])
        y0 = np.broadcast_to(np.float32(.18 - .30 * np.clip((x - .6) / 1.5, 0, 1) ** 2 + .05 * np.sin(x * 7 + v.z[None] * 3)), d.shape)
        v.add(v.meet(np.broadcast_to(.09 - np.abs(v.Y - y0[:, None, :]), v.F.shape), np.broadcast_to(d[:, None, :], v.F.shape), .05))
        for k in range(4):
            q = C3((.75, 0, .55 - .16 * k), (1.25 + .05 * k, 0, .62 - .30 * k), (1.80 - .10 * k, 0, .55 - .34 * k))
            q[:, 1] = .18 - .30 * np.clip((q[:, 0] - .6) / 1.5, 0, 1) ** 2 + .05 * np.sin(q[:, 0] * 7 + q[:, 2] * 3) - .085
            v.add(v.worm(q * (s, 1, 1), np.linspace(.060, .02, 15)), .05)
    v.add(v.egg((0, .15, .72), (.92, .82, .95)))
    v.add(e((.36, -.10, 1.18), (.52, .58, .46)), .12)
    v.add(v.egg((0, -.38, .10), (.62, .62, .85)), .18)
    v.add(e((.50, -.30, -.15), (.28, .34, .55)), .16)
    T_ = C3((0, -.55, .30), (0, -.98, -.25), (.02, -1.12, -.90), (.02, -1.02, -1.50), (.10, -1.12, -1.95), (.52, -1.22, -2.08), (.86, -1.26, -1.80), (.78, -1.28, -1.45), (.48, -1.30, -1.42))
    R = np.interp(np.linspace(0, 1, len(T_)), [0, .35, .7, 1], [.50, .36, .24, .13])
    v.add(v.worm(T_, R), .10)
    for k in range(9, len(T_) - 5, 2):                                                                 # rings round it
        t = T_[k + 1] - T_[k - 1]
        t /= np.linalg.norm(t)
        u = np.cross(t, (1, 0, 0)) if abs(t[0]) < .8 else np.cross(t, (0, 1, 0))
        u /= np.linalg.norm(u)
        n = np.cross(t, u)
        a = np.linspace(0, TAU, 22)
        v.cut(v.worm(T_[k] + R[k] * 1.03 * (np.outer(np.cos(a), u) + np.outer(np.sin(a), n)), .026), .015)
    v.cut(e((.60, -.52, .52), (.17, .16, .10), turn=-10), .04), v.add(e((.60, -.40, .52), (.115, .09, .075)))
    v.add(w(C3((.40, -.62, .66), (.60, -.58, .74), (.80, -.36, .66)), .06), .04), v.cut(w(C3((.44, -.62, .32), (.62, -.58, .28), (.78, -.40, .34)), .022), .012)
    v.add(v.egg((0, -.55, .95), (.20, .12, .20)), .04)                                                 # a flower on its brow, a net of cords
    for k in range(8):
        a = TAU * k / 8
        v.add(v.egg((.25 * math.sin(a), -.50, .95 + .25 * math.cos(a)), (.095, .08, .095)), .015)
    for s in (1, -1):
        v.add(v.worm(C3((s * .28, -.50, 1.10), (s * .62, -.42, 1.40), (s * .80, .05, 1.52)), .055), .02), v.add(v.worm(C3((s * .26, -.55, .82), (s * .62, -.62, .92), (s * .95, -.05, .95)), .05), .02)
    v.cut(v.box((-9, 9), (.72, 9), (-9, 9)), .06)
    return v.mesh()


def elephant_tusks(vox=.028):
    v = Mud((-1.35, 1.35), (-1.75, .1), (-1.75, .05), vox)
    q = C3((.46, -.42, -.30), (.62, -.80, -.80), (.88, -1.10, -1.30), (1.02, -1.52, -1.50))
    v.add(v.worms(q, np.linspace(.20, .035, len(q))))
    for k in (4, 6):
        v.add(v.worms([q[k] - (q[k + 1] - q[k]) * .2, q[k] + (q[k + 1] - q[k]) * .4], .215 - .006 * k), .01)
    return v.mesh()


# ================================================================ his own
def _brim(v):
    X, Y = v.X * np.float32(1 / 2.15), (v.Y - .05) * np.float32(1 / 2.45)
    r = np.sqrt(X * X + Y * Y)
    z = -.10 + .62 * np.clip(np.abs(X), 0, 1.1) ** 2.6 * 1.0 - .42 * np.clip(-Y, 0, 1.1) ** 2.2 - .15 * np.clip(Y, 0, 1.1) ** 2 + .035 * np.sin(5 * np.arctan2(X, Y))
    return v.meet(np.broadcast_to(np.float32(.065) - np.abs(v.Z - z) * np.float32(.86), v.F.shape).astype(np.float32), np.broadcast_to((1 - r) * np.float32(1.9), v.F.shape).astype(np.float32), .05)


def hat(vox=.032):
    """His. Pinched in front, creased on top, the brim down over the eyes (hat_band)."""
    v = Mud((-2.35, 2.35), (-2.65, 2.75), (-.75, 1.75), vox)
    v.add(v.lathe([(-.34, 1.30), (.10, 1.28), (.60, 1.20), (1.15, 1.10), (1.42, .86), (1.56, .30)], (0, .05), squash=1.24))
    v.add(_brim(v), .06)
    v.cut(v.egg((0, -.05, 1.86), (.30, 1.25, .52)), .14)                                                # the crease
    v.add(v.egg((0, .60, 1.05), (.50, .75, .36)), .12)
    v.cut(v.eggs((.78, -1.52, 1.10), (.34, .62, .46), yaw=26), .14)                                      # the pinch
    v.cut(v.lathe([(-.6, 1.18), (.55, 1.08), (1.0, .85)], (0, .05), squash=1.26), .04)
    return v.mesh()


def hat_band(vox=.030):
    v = Mud((-1.45, 1.6), (-1.8, 1.9), (-.05, .55), vox)
    a = v.lathe([(.06, 1.345), (.40, 1.30)], (0, .05), squash=1.235)
    v.add(v.meet(a, -v.lathe([(-.2, 1.25), (.7, 1.19)], (0, .05), squash=1.24), .02))
    for y, q in ((-.32, .30), (.28, -.30)):                                                             # the bow, on its left
        v.add(v.egg((1.35, y, .23), (.10, .36, .22)), .03)
    v.add(v.egg((1.40, 0, .23), (.10, .10, .17)), .03)
    return v.mesh()


def diver(vox=.030):
    """The copper head from the ship's locker: three windows with bars, bolts all round its collar (diver_glass)."""
    v = Mud((-1.95, 1.95), (-1.85, 1.75), (-2.05, 1.9), vox)
    v.add(v.egg((0, 0, .30), (1.36, 1.36, 1.36)))
    v.add(v.lathe([(-1.95, 1.62), (-1.86, 1.70), (-1.72, 1.70), (-1.62, 1.42), (-1.36, 1.28), (-1.22, 1.30), (-1.12, 1.46), (-.94, 1.46), (-.84, 1.18), (-.6, 1.10)]), .05)
    for k in range(12):
        a = TAU * (k + .5) / 12
        v.add(v.lathe([(-1.62, .13), (-1.50, .13), (-1.44, .07), (-1.36, .07)], (1.52 * math.sin(a), 1.52 * math.cos(a))), .01)
        v.add(v.lathe([(-1.0, .09), (-.86, .09)], (1.37 * math.sin(a), 1.37 * math.cos(a))), .01)
    v.add(v.rody(0, .30, .74, -1.55, -.6, .06), .05), v.cut(v.rody(0, .30, .56, -3, -1.05), .04)        # the front window
    for x in (-.28, 0, .28):
        v.add(v.worm([(x, -1.46, .30 - .55), (x, -1.52, .30), (x, -1.46, .30 + .55)], .050), .02)
    v.add(v.worm([(-.56, -1.46, .30), (0, -1.54, .30), (.56, -1.46, .30)], .050), .02)
    for k in range(8):
        a = TAU * (k + .5) / 8
        v.add(v.egg((.655 * math.sin(a), -1.55, .30 + .655 * math.cos(a)), (.060, .05, .060)), .01)
    for s in (1, -1):                                                                                 # and one each side
        q = v.lathe([(1.02, .60), (1.40, .60), (1.46, .56)], (-.18, .34), 'x') if s > 0 else v.lathe([(-1.46, .56), (-1.40, .60), (-1.02, .60)], (-.18, .34), 'x')
        v.add(q, .05)
        v.cut(v.lathe([(1.10, .44), (3, .44)], (-.18, .34), 'x') if s > 0 else v.lathe([(-3, .44), (-1.10, .44)], (-.18, .34), 'x'), .03)
        for z in (-.16, .16):
            v.add(v.worm([(s * 1.40, -.18 - .44, .34 + z), (s * 1.44, -.18, .34 + z), (s * 1.40, -.18 + .44, .34 + z)], .042), .015)
        v.add(v.worm([(s * 1.40, -.18, .34 - .44), (s * 1.45, -.18, .34), (s * 1.40, -.18, .34 + .44)], .042), .015)
    v.add(v.lathe([(1.5, .34), (1.66, .34), (1.72, .26), (1.82, .26)]), .05)
    v.add(v.worm(C3((.55, 1.0, 1.05), (.80, 1.30, 1.25), (.95, 1.55, 1.15)), .19), .06)                 # where its air comes in
    v.cut(v.egg((0, 0, .30), (1.22, 1.22, 1.22)), .0), v.cut(v.lathe([(-3, 1.02), (-.3, 1.02)]), .04)
    return v.mesh()


def diver_glass(vox=.030):
    v = Mud((-1.4, 1.4), (-1.4, .5), (-.5, 1.1), vox)
    v.add(np.minimum(v.egg((0, .30, .30), (.95, 1.62, .95)), v.rody(0, .30, .60, -1.36, -1.0)))
    for s in (1, -1):
        v.add(np.minimum(v.egg((s * -.10, -.18, .34), (1.40, .80, .80)), v.lathe([(1.12, .47), (1.35, .47)] if s > 0 else [(-1.35, .47), (-1.12, .47)], (-.18, .34), 'x')))
    return v.mesh()


# ================================================================ what each place hangs on a gun: x ahead, y left, z up
AHEAD = (0, 0, 90)                                            # what faced -y now faces +x
BORE = .62


def _snake_muzzle():
    return at(serpent(BORE, .030), (1.35 + .55, 0, 0), AHEAD)


def _snake_teeth():
    return at(serpent_teeth(BORE - .06), (1.35 + .55, 0, 0), AHEAD)


def _snake_sleeve(vox=.026):
    v = Mud((-.1, 1.15), (-1.35, 1.35), (-1.35, 1.35), vox)
    v.add(v.lathe([(0, .98), (.10, 1.08), (.36, 1.08), (.42, .96), (.66, .96), (.72, 1.18), (.98, 1.18), (1.04, 1.10)], axis='x'))
    for k in range(14):
        a = TAU * k / 14
        v.add(v.egg((.85, 1.17 * math.sin(a), 1.17 * math.cos(a)), (.10, .10, .10)), .01)
    v.cut(v.rodx(0, 0, BORE, -1, 3), .04)
    return v.mesh()


def _ankh(vox=.022):
    """Look through its loop: a bead hangs in the middle of it."""
    v = Mud((-1.35, 1.35), (-.30, .30), (.25, 3.75), vox)
    v.add(v.hull([(-.20, -.16, .3), (.20, -.16, .3), (-.13, -.13, 1.62), (.13, -.13, 1.62), (-.20, .16, .3), (.20, .16, .3), (-.13, .13, 1.62), (.13, .13, 1.62)]))
    for s in (1, -1):
        v.add(v.hull([(0, -.12, 1.42), (0, -.12, 1.62), (s * 1.02, -.17, 1.30), (s * 1.02, -.17, 1.74), (0, .12, 1.42), (0, .12, 1.62), (s * 1.02, .17, 1.30), (s * 1.02, .17, 1.74)]), .03)
        v.cut(v.worm([(s * .30, -.17, 1.52), (s * .85, -.20, 1.52)], .035), .015), v.cut(v.worm([(s * .30, .17, 1.52), (s * .85, .20, 1.52)], .035), .015)
    t = np.linspace(0, TAU, 60)
    P = np.c_[(.66 + .10 * np.cos(t)) * np.sin(t), 0 * t, 2.62 + .92 * np.cos(t)]
    v.add(v.worm(P, .155), .05)
    for s in (1, -1):
        v.cut(v.worm(P + (0, s * .16, 0), .035), .015)
    v.cut(v.worm([(0, -.18, .5), (0, -.16, 1.35)], .03), .015)
    v.add(v.box((-.30, .30), (-.22, .22), (.26, .52), .05), .03)
    return at(v.mesh(), turn=AHEAD)


ANKH = 2.62                                                   # its eye above its foot


def _ankh_wire():
    return join([tube(np.array([(0, y, ANKH) for y in (-.62, 0, .62)]), .016, 8), tube(np.array([(0, 0, z) for z in (ANKH - .80, ANKH - .4, ANKH)]), .016, 8), ball((0, 0, ANKH), .060, 14)])


def _ankh_foot(vox=.024):
    v = Mud((-1.6, 1.3), (-1.0, 1.0), (-.12, .85), vox)
    v.add(v.hull([(-1.4, -.72, 0), (1.05, -.72, 0), (-1.4, .72, 0), (1.05, .72, 0), (-1.2, -.50, .30), (.85, -.50, .30), (-1.2, .50, .30), (.85, .50, .30)]))
    v.add(v.box((-.42, .42), (-.44, .44), (.1, .58), .06), .06)
    for s in (1, -1):                                                                                 # beads down each side
        for k in range(8):
            v.add(v.egg((-1.05 + .25 * k, s * .60, .17), (.075, .06, .075)), .01)
    v.add(np.minimum(v.egg((-.86, 0, .28), (.30, .24, .20)), v.Z), .02), v.cut(v.worm([(-1.15, 0, .48), (-.6, 0, .48)], .025), .01), v.cut(v.worm([(-.82, -.22, .40), (-.78, 0, .50), (-.82, .22, .40)], .025), .01)
    return v.mesh()


def _lance(vox=.028):
    """The ranseur's head under a barrel: a fluted blade and two wings of sea bronze."""
    v = Mud((-3.3, 4.2), (-1.75, 1.75), (-1.95, .1), vox)
    c = -.95
    v.add(v.hull([(-2.6, -.34, 0), (.8, -.34, 0), (-2.6, .34, 0), (.8, .34, 0), (-2.2, -.42, c), (.6, -.42, c), (-2.2, .42, c), (.6, .42, c)]))
    v.add(v.lathe([(-3.15, .20), (-3.0, .36), (-2.8, .36), (-2.7, .26), (-1.2, .30), (.2, .50), (.8, .56), (1.1, .42)], (0, c), 'x'), .05)
    for s in (1, -1):
        v.add(v.hull([(.2, s * .30, c + .22), (.2, s * .30, c - .22), (1.05, s * .34, c + .16), (1.05, s * .34, c - .16), (1.65, s * 1.55, c), (.95, s * 1.30, c + .10), (.95, s * 1.30, c - .10)]), .02)       # wings, swept ahead
        v.add(v.hull([(-1.3, s * .2, c + .14), (-1.3, s * .2, c - .14), (-.3, s * .3, c + .14), (-.3, s * .3, c - .14), (-1.9, s * .95, c), (-1.35, s * .85, c + .07), (-1.35, s * .85, c - .07)]), .02)
        v.cut(v.worm([(.45, s * .52, c + .20), (1.35, s * 1.30, c + .07)], .035), .015), v.cut(v.worm([(.45, s * .52, c - .20), (1.35, s * 1.30, c - .07)], .035), .015)
        v.add(v.hull([(1.0, s * .20, c + .20), (1.0, s * .20, c - .20), (1.0, s * .42, c), (3.0, s * .20, c), (2.6, s * .12, c + .07), (2.6, s * .12, c - .07)]), .02)       # rails either side of the light
    for s in (1, -1):
        for z in (-.22, -.42, -.62):
            v.cut(v.worm([(-2.3, s * (.35 - .085 * z), z), (.5, s * (.35 - .085 * z), z)], .045), .015)
        for x in (-2.35, .60):
            v.add(v.egg((x, s * .37, -.18), (.09, .06, .09)), .01)
    v.add(v.egg((.45, 0, c - .42), (.30, .30, .20)), .05)
    return v.mesh()


def _lance_light(vox=.026):
    v = Mud((.6, 5.4), (-.5, .5), (-1.55, -.35), vox)
    c = -.95
    v.add(v.hull([(.8, -.10, c + .16), (.8, .10, c + .16), (.8, -.10, c - .16), (.8, .10, c - .16), (3.6, 0, c + .30), (3.6, 0, c - .30), (3.3, .09, c), (3.3, -.09, c), (5.2, 0, c)]))
    for k in range(7):
        v.cut(v.egg((1.3 + .5 * k, .14 * (-1) ** k, c + .20 * (-1) ** (k // 2)), (.22, .07, .14)), .01)
    v.add(v.egg((.45, 0, c - .58), (.20, .20, .10)))
    return v.mesh()


FLARE = ((0, -1.52), (.58, -.62), (-.58, -.62))               # where its three barrels are (y, z)


def _flare_tubes(vox=.028):
    """Three signal barrels under one. Bored; a flare in each (flare_ red, green, gold)."""
    v = Mud((-2.6, 3.2), (-1.35, 1.35), (-2.35, .08), vox)
    for y, z in FLARE:
        v.add(v.lathe([(-2.3, .50), (2.6, .50), (2.65, .60), (3.0, .60), (3.05, .56)], (y, z), 'x'), .02)
        v.add(v.lathe([(-2.45, .40), (-2.35, .57), (-1.7, .57), (-1.65, .50)], (y, z), 'x'), .01)
        v.cut(v.rodx(y, z, .40, -2.0, 9), .03)
        v.cut(v.rodx(y, z, .13, -9, -2.36), .02)
    v.add(v.box((-1.9, 1.5), (-.30, .30), (-.55, 0), .06), .06)
    for x in (-1.2, 1.0):                                                                              # two bands hold them
        P = spline([(0, -.02), (.98, -.10), (1.18, -.62), (.80, -1.35), (0, -2.14), (-.80, -1.35), (-1.18, -.62), (-.98, -.10)], 8, closed=True)
        q = np.c_[np.full(len(P), x), P]
        for d in (-.10, .0, .10):
            v.add(v.worm(np.vstack([q, q[:1]]) + (d, 0, 0), .075), .02)
        v.add(v.egg((x, 1.20, -.62), (.12, .10, .12)), .02), v.add(v.egg((x, -1.20, -.62), (.12, .10, .12)), .02)
    for y, z in FLARE:
        v.cut(v.rodx(y, z, .40, -2.0, 9), .0)
    v.add(v.hull([(-.6, -.07, -1.9), (.5, -.07, -1.9), (-.35, -.07, -2.3), (.0, -.07, -2.3), (-.6, .07, -1.9), (.5, .07, -1.9), (-.35, .07, -2.3), (.0, .07, -2.3)]), .03)
    return v.mesh()


def _flare(k):
    def make(vox=.026):
        y, z = FLARE[k]
        v = Mud((-2.2, 2.35), (y - .5, y + .5), (z - .5, z + .5), vox)
        v.add(v.lathe([(-2.05, .385), (1.85, .385), (1.95, .34), (2.15, .18), (2.2, .05)], (y, z), 'x'))
        return v.mesh()
    return make


def _lamp(vox=.026):
    """His storm lantern, small, on an arm: tank, cage, chimney, handle (its glass and its flame are pieces of their own)."""
    v = Mud((-1.35, 1.35), (-.1, 3.35), (-2.15, 2.75), vox)
    c = (0, 1.95)
    v.add(v.lathe([(-1.85, .92), (-1.76, 1.02), (-1.35, 1.02), (-1.16, .82), (-1.02, .52), (-.86, .50)], c))
    v.add(v.lathe([(1.0, .54), (1.10, .62), (1.22, .62), (1.40, .40), (1.62, .36), (1.68, .58), (1.80, .56), (1.98, .22)], c), .02)
    for a in (0, math.pi / 2, math.pi, -math.pi / 2):                                                    # bars of the cage
        x, y = math.sin(a), math.cos(a)
        P = C3((.80 * x, 1.95 + .80 * y, -1.20), (.98 * x, 1.95 + .98 * y, -.55), (.94 * x, 1.95 + .94 * y, .35), (.52 * x, 1.95 + .52 * y, 1.14))
        v.add(v.worm(P, .050), .03)
    for z, r in ((-.30, .955), (.42, .90)):
        v.add(v.hoop((0, 1.95, z), r, .038, 'z'), .02)
    v.cut(v.lathe([(1.45, .06), (1.6, .06)], c)), v.add(v.hoop((0, 1.95, -1.55), 1.02, .045, 'z'), .02)
    v.add(v.worm(C3((-.62, 1.95, 1.18), (-.72, 1.95, 1.85), (0, 1.95, 2.48), (.72, 1.95, 1.85), (.62, 1.95, 1.18)), .055), .02)
    v.add(v.lathe([(-1.42, .19), (-1.30, .19), (-1.28, .13), (-1.15, .13)], (.62, 1.45)), .02)
    v.add(v.box((-.55, .55), (0, .24), (-.85, .85), .06))                                                # its foot, and the arm it hangs by
    v.add(v.worm(C3((0, .15, .30), (0, .60, .42), (0, 1.05, .42)), .16), .08), v.add(v.worm(C3((0, .15, -.40), (0, .55, -.90), (0, .95, -1.40)), .14), .08)
    for x in (-.36, .36):
        for z in (-.62, .62):
            v.add(v.egg((x, .25, z), (.10, .06, .10)), .01)
    return v.mesh()


def _lamp_glass(vox=.028):
    v = Mud((-.95, .95), (.95, 2.95), (-1.05, 1.2), vox)
    v.add(v.lathe([(-.95, .44), (-.6, .72), (-.15, .80), (.35, .66), (.8, .44), (1.05, .42)], (0, 1.95)))
    return v.mesh()


def _roll(vox=.034):
    """His blanket, rolled and strapped behind the stock (straps; buckles)."""
    v = Mud((-3.65, .1), (-1.9, 1.9), (-4.4, 4.4), vox)
    c = -1.80
    a = np.arctan2(v.Y, v.X - np.float32(c))
    r = np.hypot(v.X - np.float32(c), v.Y) * np.float32(1.0)
    R = 1.62 + .10 * (a / TAU)
    lump = .05 * np.sin(v.Z * 2.3 + 1) + .035 * np.sin(v.Z * 5.1) + .03 * np.sin(a * 3 + v.Z)
    wall = np.broadcast_to(R + lump - r, v.F.shape).astype(np.float32)
    s = .30                                                                                           # the turns show at its ends, stepped like a snail
    turn = ((r - .10 * 0 - s * a / TAU) / s)
    end = 4.05 + .16 * np.cos(turn * TAU) * np.clip((R - r) * 6, 0, 1) - .10 * (r / 1.6) ** 2
    v.add(v.meet(wall, np.broadcast_to((end - np.abs(v.Z)) * .55, v.F.shape).astype(np.float32), .10))
    for z in (-2.0, 2.0):
        v.F = np.minimum(v.F, np.broadcast_to(1.50 + .30 * np.clip(np.abs(v.Z - z) / .55, 0, 1.4) - r, v.F.shape)).astype(np.float32)      # pulled in where it is strapped
    return v.mesh()


def _roll_straps(vox=.030):
    v = Mud((-3.7, .3), (-1.85, 1.85), (-2.6, 2.6), vox)
    r = np.hypot(v.X + np.float32(1.80), v.Y)
    for z in (-2.0, 2.0):
        v.add(v.meet(np.broadcast_to(.085 - np.abs(r - 1.56), v.F.shape).astype(np.float32), np.broadcast_to(.34 - np.abs(v.Z - z), v.F.shape).astype(np.float32), .03))
        for k in range(16):
            a = TAU * k / 16
            v.cut(v.egg((-1.80 + 1.66 * math.cos(a), 1.66 * math.sin(a), z), (.05, .05, .05)), .01)
    v.add(v.box((-.36, .0), (-.70, .70), (-2.45, 2.45), .07), .04)                                      # the pad that meets the stock
    return v.mesh()


def _roll_buckles():
    out = []
    for z in (-2.0, 2.0):
        P = np.array([(-2.35, 1.66, z - .42), (-1.35, 1.66, z - .42), (-1.35, 1.66, z + .42), (-2.35, 1.66, z + .42)])
        q = np.vstack([P[k] + (P[(k + 1) % 4] - P[k]) * t for k in range(4) for t in np.linspace(0, 1, 6, endpoint=False)])
        out += [tube(q, .075, 10, close=True), tube(np.array([(-1.35, 1.68, z), (-1.85, 1.76, z), (-2.42, 1.74, z)]), .045, 8)]
    return join(out)


def _flag(k):
    """One prayer flag, hanging off the cord, blown a little."""
    def make(vox=.024):
        z1 = -.75 - .02
        x0 = -1.80 + .78 * k
        v = Mud((x0 - .15, x0 + .95), (-.75, .75), (-2.35, -.35), vox)
        x, z = v.x[:, None], v.z[None, :]
        top = _cord_z(x + 0 * z)
        t = np.clip((top - z) / 1.15, 0, 1.2)
        rng = np.random.default_rng(k)
        d = np.minimum(np.minimum(x - x0 - .03, x0 + .72 - x), np.minimum(top - z, z - top + 1.12 + .05 * np.sin(x * 40 + k * 3) * (np.sin(x * 13 + k) > 0)))
        y0 = (.26 * t ** 1.4 * math.cos(k * 1.7) + .09 * t * np.sin(x * 8.5 + k * 2 + z * 1.5)).astype(np.float32)
        v.add(v.meet(np.broadcast_to(.030 - np.abs(v.Y - y0[:, None, :]) * .9, v.F.shape).astype(np.float32), np.broadcast_to(d.astype(np.float32)[:, None, :], v.F.shape), .012))
        return v.mesh()
    return make


def _cord_z(x):
    return -.55 - .10 * x - .50 * (1 - ((x) / 2.15) ** 2)


def _flag_cord():
    x = np.linspace(-2.05, 2.35, 60)
    P = np.c_[x, 0 * x, _cord_z(x)]
    out = []
    for k in range(2):
        a = x * 16 + math.pi * k
        out.append(tube(P + np.c_[0 * x, .032 * np.cos(a), .032 * np.sin(a)], .040, 7))
    t = np.linspace(0, 1, 20)
    for e in (P[0], P[-1]):                                                                             # both ends go up to one ring
        out.append(tube(np.array([e + (np.array([0, 0, -.12]) - e) * q + (0, 0, -.12 * math.sin(math.pi * q)) for q in t]), .036, 7))
    return join(out)


def _flag_brass():
    t = np.linspace(0, TAU, 40, endpoint=False)
    v = Mud((1.95, 2.95), (-.5, .5), (-2.05, -.75), .022)                                                # a bell on the end of it
    o = (2.42, 0)
    v.add(v.lathe([(-1.80, .36), (-1.74, .36), (-1.60, .27), (-1.30, .22), (-1.14, .12), (-1.08, .06)], o)), v.cut(v.lathe([(-3, .30), (-1.74, .30), (-1.60, .21), (-1.30, .15)], o), .015)
    v.add(v.hoop((2.42, 0, -.98), .09, .032), .02), v.add(v.egg((2.42, 0, -1.78), (.085, .085, .10))), v.add(v.worm([(2.42, 0, -1.3), (2.42, 0, -1.75)], .025))
    return join([tube(np.c_[.14 * np.sin(t), 0 * t, -.14 + .14 * np.cos(t)], .035, 9, close=True), v.mesh()])


def _coin():
    t = np.linspace(0, 1, 8)
    return tube(np.array([(2.36, 0, _cord_z(2.35) + .02), (2.42, 0, -.90)]), .03, 7)


# name: (its solid, its material on the sheet, blood on it)
SHEET = dict(serpent=(serpent, 'ruin_teal', 0), idol=(idol, 'jade', 0), club=(club, 'redwood', 0), pharaoh=(pharaoh, 'gilt', 0), cobra=(cobra, 'old_gold', 0), beetle=(beetle, 'lapis', 0),
             helm=(helm, 'green_bronze', 0), amphora=(amphora, 'cyclades_red', 0), bull=(bull, 'drowned_bronze', 0), tide=(tide, 'tide_light', 0), claw=(claw, 'bone', 0), prayer_wheel=(prayer_wheel, 'copper', 0),
             dragon_head=(dragon_head, 'junk_lacquer', 0), soldier=(soldier, 'terracotta', 0), ridge=(ridge, 'jade', 0), elephant=(elephant, 'monsoon_stone', 0), hat=(hat, 'saddle', 0), diver=(diver, 'diver_brass', 0))
WITH = dict(serpent=[('serpent_teeth', serpent_teeth, 'bone')], club=[('club_glass', club_glass, 'obsidian')], pharaoh=[('pharaoh_blue', pharaoh_blue, 'lapis')], helm=[('helm_crest', helm_crest, 'silk')], bull=[('bull_light', bull_light, 'tide_light')],
            tide=[('tide_wall', tide_wall, 'monsoon_stone')], claw=[('claw_wrap', claw_wrap, 'rag')], prayer_wheel=[('prayer_stick', prayer_stick, 'monastery_red'), ('prayer_bob', prayer_bob, 'gilt')], dragon_head=[('dragon_teeth', dragon_teeth, 'bone'), ('dragon_pearl', dragon_pearl, 'lamp_flame')],
            ridge=[('ridge_beam', ridge_beam, 'monastery_red')], elephant=[('elephant_tusks', elephant_tusks, 'bone')], hat=[('hat_band', hat_band, 'dark_leather')], diver=[('diver_glass', diver_glass, 'jet')])

ATTACH = dict(SerpentMouth=dict(tag='Temple Serpent', place='muzzle', size=2, does=dict(quiet=.35, kick=.85, long=4.2), parts=[('head', _snake_muzzle, 'ruin_teal', 0.0), ('teeth', _snake_teeth, 'bone', 0.0), ('sleeve', _snake_sleeve, 'obsidian', 0.0)]),
              AnkhSight=dict(tag='Ankh Sight', place='top', size=1, does=dict(sight=(0, 0, ANKH), spread=.8), parts=[('ankh', _ankh, 'gilt', 0.0), ('wire', _ankh_wire, 'ruby', 0.0), ('foot', _ankh_foot, 'lapis', 0.0)]),
              SeaLance=dict(tag='Drowned Lance', place='under', size=2, does=dict(blade=70), parts=[('head', _lance, 'drowned_bronze', 0.0), ('light', _lance_light, 'tide_light', 0.0)]),
              FlareTubes=dict(tag='Signal Tubes', place='under', size=2, does=dict(fires='Flarewhite', ammo='Flares4', use=1, wait=20), parts=[('tubes', _flare_tubes, 'black_iron', 0.0), ('red', _flare(0), 'red_paint', 0.0), ('green', _flare(1), 'green_paint', 0.0), ('gold', _flare(2), 'yellow_paint', 0.0)]),
              StormLamp=dict(tag='Storm Lantern', place='side', size=1, does=dict(light=1), parts=[('lamp', _lamp, 'diver_brass', 0.0), ('flame', _lamp_glass, 'lamp_flame', 0.0)]),
              Bedroll=dict(tag='Berber Bedroll', place='stock', size=2, does=dict(kick=.65), parts=[('roll', _roll, 'berber_up', 0.0), ('straps', _roll_straps, 'saddle', 0.0), ('buckles', _roll_buckles, 'old_brass', 0.0)]),
              PrayerFlags=dict(tag='Prayer Flags', place='charm', size=1, does={}, parts=[('cord', _flag_cord, 'cord', 0.0), ('blue', _flag(0), 'flag_blue', 0.0), ('white', _flag(1), 'flag_white', 0.0), ('red', _flag(2), 'flag_red', 0.0), ('green', _flag(3), 'flag_green', 0.0), ('gold', _flag(4), 'flag_gold', 0.0), ('bell', _flag_brass, 'old_brass', 0.0), ('string', _coin, 'cord', 0.0)]))
