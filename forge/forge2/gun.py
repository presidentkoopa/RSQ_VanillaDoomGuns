"""One command from a finished gun design to a tested pk3 for stock QuestZDoom.

    python -m forge2.gun design.py -o out          (Blender's Python: docs/RECIPE.md says how to get one)

The design is a Python file with SET = Set(...). It says how each gun is built (forge2/smooth.py), where hands close on it, where its
places are, how it loads and what it does. docs/RECIPE.md goes through one from the picture to the pk3; examples/ has whole ones.

Out come  <Title>.pk3, look_<gun>.png (what it looks like, hands on) and check/ (what the test robot saw). Nothing is finished until
the check says PASS and somebody has LOOKED at the pictures.

    --draft     quick, small pictures, no robot         --no-check   build only         --materials shine   with material maps
    --only GUN  one gun of the set
"""
import argparse
import hashlib
import importlib.util
import json
import math
import os
import pickle
import shutil
import struct
import subprocess
import sys
import time
import zlib
from dataclasses import dataclass, field, replace
from types import SimpleNamespace

import numpy as np

from . import grips, pack
from .contract import Grip                                   # noqa: F401  (designs import it from here)

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, 'kit')
MIR = np.array([1, -1, 1.0])
# where a handle runs in the hand, and where the fist is from the controller: the RSQ saber's seat, the same for every weapon
GRIP = np.array([-1.5, 0.0, -4.2])
HOLD = np.array([1.05, 3.1, 0.0])
# the hand with no gun in it: held as the gun hand is, a handle nearly upright in it and the forearm level behind it (it was the saber's: 40 degrees down, the wrist in the air)
_u, FREE_BEND = math.radians(78), 12
_k, _f = np.array([math.cos(_u), 0, math.sin(_u)]), np.array([math.sin(_u), 0, -math.cos(_u)])
HAND = np.array([_f, np.cross(_k, _f), _k]).T
UNDER = dict(hand='L', up=(1, 0, 0), ahead=(0, -.80, .60), arm=(-.72, .36, -.59), bends=True)      # a support hand: it comes up into the forend from the elbow below, palm under it, the wrist nearly straight

FIST = dict(thumb=(18, 20, 16, 0), index=(32, 34, 30), middle=(34, 36, 32), ring=(35, 37, 33), pinky=(35, 37, 33))      # a closed hand, the thumb across it (its last number is set below)
OVER = dict(hand='L', up=(-1, 0, 0), ahead=(0, -.80, -.60), arm=(-.50, .84, -.10), bends=True, wrap=False)      # UNDER turned over: the hand comes down on a slide from above, knuckles over the top, thumb back toward you



def _across():
    from .hand import THUMB
    return THUMB.index((30, 0))


FIST['thumb'] = (18, 20, 16, _across())

@dataclass
class Gun:
    """Places are in the gun's own space, cm: x along the barrel, y left, z up. The bore runs along x."""
    name: str                       # one word, letters: Rifle
    tag: str                        # what the player reads: UAC DMR
    build: object                   # (None for a forged one) build(shop): fills a smooth.Shop. Parts by name: body, and any of mag shell bolt charge trigger selector
    grips: dict                     # main; support if a second hand holds it; mag: on the magazine (or the shell); name: contract.Grip
    muzzle: tuple
    port: tuple = None              # where the empty cases come out
    # ---- loading
    loading: str = 'magazine'       # magazine | shells (one at a time through a port) | belt (no loading at all)
    clip: int = 30
    well: tuple = None              # the mouth of the magazine well, or the loading port
    mag_top: tuple = None           # the top of the magazine when it is home (shells: the shell's front end, as it is modelled)
    mag_bottom: tuple = None        # and its bottom: the two say which way it comes out
    mag_grab: tuple = None          # where a hand takes it (none: the mag grip)
    shells_at_once: int = 2         # what a hand takes from the belt
    # ---- how it cycles
    works: str = 'handle'           # handle (by itself, and a separate handle) | slide (the charge part moves with every shot) | pump (by hand)
    rack: float = 0.0               # how far the charge part goes back, cm
    bolt: float = 0.0
    knob: tuple = None              # where a hand takes the charge part
    trigger: tuple = None           # (where it hinges, degrees)
    selector: tuple = None          # (its pivot, degrees to full auto)
    modes: str = 'single'           # single | auto | selector
    # ---- the shot
    damage: int = 15
    pellets: int = 1
    missile: str = ''               # an actor class: a projectile instead of a bullet
    puff: str = 'BulletPuff'
    tics: int = 4                   # from one shot to the next, 35 a second
    spread: tuple = (1.1, .35)      # degrees, one hand and two
    zero: float = 20.0              # metres to where the sight and the shot meet (0: none)
    kick: tuple = (1.5, 1.7)        # cm back, degrees up
    ammo: tuple = ('Clip',)         # classes, first one the game has
    use: int = 1                    # ammo a shot takes
    give: int = 0                   # what picking it up gives (then the first class in `ammo` is what the HUD shows)
    replaces: str = ''              # the game's own weapon it stands in for
    dice: bool = False              # damage is rolled as Doom does: times 1, 2 or 3
    scatter: tuple = (0, 0)         # Doom's own scatter, degrees either way: sideways, up
    charge: int = 0                 # tics it builds up before the shot
    charge_glow: list = field(default_factory=list)  # quads that light up as it does
    charge_colour: tuple = (255, 40, 20)
    hinge: tuple = None             # works='break': where it breaks open; rack is then degrees, the charge part is what swings, and mag is the loaded shells
    chain: dict = None              # works='saw': dict(path=[(x, z)...] closed, pitch=cm): the part called spin runs round it
    spin: tuple = None              # (a point on the axle, degrees a tic): the part called spin turns about the bore
    twin: bool = False              # alt fire takes a second one in the other hand (a pistol)
    reloads: bool = True            # loaded by hand unless the player says no; False: shoots straight from what he carries unless he says yes
    slot: int = 4
    order: int = 650
    pickup: str = ''
    # ---- what is added to the model
    sight: tuple = None             # the point the eye lines up; with glass: dict(half=1.7, low=, high=, colour=(r, g, b)) a lit pane is put there
    glass: dict = None
    flash: float = 1.0              # size; 0 for none
    flash_colour: tuple = (255, 157, 46)
    casing: dict = field(default_factory=lambda: dict(radius=.48, length=4.5, neck=.6))    # neck: 1 straight; hull='red' for a shotgun shell
    sounds: dict = field(default_factory=dict)      # {event: a file, [files], or 'doom:weapons/shotgr' for one of the game's own}
    extra_glow: list = field(default_factory=list)  # quads (4 points each) that light up with the flash: vents, slots
    flash_kind: str = 'fire'        # fire | plasma: arcs and a ball of light
    trick: str = ''                 # twirl (round the trigger finger) | ram (one rocket shoves in the rest) | thump (the lamps flicker). The others know their own
    likeness: float = 1.0           # how hard its darks and lights are pulled to the drawing's
    art: str = ''                   # the drawing it was made from: its darks and lights are matched to it
    picture: int = 2048
    wrist: dict = field(default_factory=dict)       # {grip: degrees the wrist bends}
    life: dict = field(default_factory=dict)        # what it has been through, on top of what every gun has (patina.plan_for)
    # ---- a forged body (forge2/forged): the folder it was made in, and which of its parts are the kit's: dict(body=['frame', 'grip'], spin=['cylinder'], ...)
    forged: str = ''
    wears: dict = field(default_factory=dict)
    develop: tuple = (1.0, 1.2, 1.2)  # how its baked light is made a picture: how light, how much colour, how deep (forged/kit/surface.py)
    chambers: int = 0               # a revolver: `spin` is the cylinder, spin=(a point on its axle, 0), and it goes round by one of these a shot
    strict: bool = False            # stop the build at a bad grip, instead of building it and failing the check


@dataclass
class Set:
    title: str                      # Brutality Rifle
    prefix: str                     # four capitals nobody else uses: every class, sprite and sound carries them
    guns: list
    hands: str = 'glove'            # glove | bare | bracer (Castlevania's, and only that set's)
    credits: str = ''
    letters: str = ''               # two capitals or digits its sprites start with; the first two of the prefix when not given
    materials: str = ''             # '' none | worn: a finish with a life behind it, and a shader of its own (forge2/patina.py) | shine | specular | pbr: material maps
                                    # in the pk3 and the engine program that reads them (docs/MATERIALS.md)
    fingers: float = 1.0            # how long the gloves' finger bones are drawn (Hand.lengthen)
    avatar: bool = False            # the avatar's hands were made for it too (set while building)
    icon: str = ''                  # the gun that stands beside its menu
    effects: str = ''               # a folder of pictures and sounds for kit/fx.zs (examples/vanilla/fx, made by fx_make.py): flashes, smoke, hits, and the Ballistics setting
    menu: str = ''                  # a file with the options page's own words and order (examples/vanilla/menu.json)
    start: bool = True              # the guns are given when a game starts, unless the player says no


def letters(s):
    """The two characters a set's sprite names start with: the first two of its prefix, as always, unless the set gives its own. Two sets
    loaded together whose prefixes start alike (RSBR, RSVP) draw each other's guns: give one of them Set(letters=)."""
    return (s.letters or s.prefix[:2]).upper()


def other_letters(prefix):
    """Two characters worked out from the whole prefix, to offer a set that needs its own."""
    n = int(hashlib.sha1(prefix.encode()).hexdigest(), 16) % (26 * 36)
    return chr(65 + n // 36) + '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'[n % 36]


# the sound events, and Doom's own sound where a design gives none
SOUNDS = dict(fire='weapons/shotgf', dry='', up='misc/w_pkup', magout='weapons/sshoto', magin='weapons/sshotc', magup='weapons/sshotl',
              magslap='', magdrop='', rack='weapons/sshoto', close='weapons/sshotc', idle='weapons/sawidle', full='weapons/sawfull', hit='weapons/sawhit', select='weapons/sshoto', case='',
              tick='kit:tick', clang='kit:clang', blow='kit:blow', cord='kit:cord')     # kit: made by forge2/kit/sounds/make.py
DOOM2 = {'weapons/sshoto': 'open', 'weapons/sshotc': 'shut', 'weapons/sshotl': 'load', 'weapons/sshotf': 'weapons/shotgf'}      # Doom 1 has not got these: what is heard there
BIG = 60000                         # triangles a gun may have


def needs(g):
    """The sounds this gun can make."""
    if isinstance(g, dict):
        g = SimpleNamespace(**g)
    if g.works in ('saw', 'fist'):
        return dict(saw=['up', 'idle', 'full'] + ['rack'] * bool(g.rack), fist=['hit', 'clang'])[g.works]
    out = ['dry', 'up'] if g.missile and not g.sounds.get('fire') else ['fire', 'dry', 'up']      # a missile brings its own
    if g.loading != 'belt':
        out += ['magin', 'magup']
    if g.loading == 'magazine':
        out += ['magout', 'magslap', 'magdrop']
    if g.rack:
        out += ['rack', 'close']
    if g.modes == 'selector':
        out += ['select']
    if g.port is not None:
        out += ['case']
    if g.spin and (g.spin[1] or g.works == 'break'):
        out += ['tick']
    if g.trick in ('ram', 'thump'):
        out += ['clang']
    if smokes(g):
        out += ['blow']
    return out


def smokes(g):
    return bool(g.flash) and g.flash_kind == 'fire' and not g.missile


def _sha(*a):
    h = hashlib.sha1()
    for x in a:
        h.update(x if isinstance(x, bytes) else pickle.dumps(x, 4))
    return h.hexdigest()


def _shape(solids):
    """What a list of solids looks like, whatever order Blender put their corners in."""
    return _sha([(p, np.unique(np.round(v, 2) + 0.0, axis=0).astype(np.float32).tobytes()) for p, v in solids])


class Stage:
    """Work that is kept until what it is made from changes."""
    def __init__(self, path):
        self.path = path
        self.done = pickle.load(open(path, 'rb')) if os.path.exists(path) else {}

    def __call__(self, name, key, make, files=()):
        old = self.done.get(name)
        if old and old[0] == key and all(os.path.exists(f) for f in files):
            return old[1]
        got = make()
        self.done[name] = (key, got)
        pickle.dump(self.done, open(self.path, 'wb'))
        return got


def turned(v, c, deg, axis='y'):
    from .contract import turn
    return (v - c) @ turn(dict(x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1))[axis], deg).T + c


def _weld(v):
    return np.unique(np.round(v, 2), axis=0, return_inverse=True)[1].ravel()


# ---------------------------------------------------------------------------------------------------- the gun, its hands
def model(g, work, draft, maps=False):
    from . import materials, patina, smooth
    if g.forged:
        from .forged.kit import surface
        t = time.time()
        surf = surface.parts(g.forged, g.wears)
        surface.pictures(g.forged, os.path.join(work, 'gun.png'), 1024 if draft else g.picture, g.develop[0], colour=g.develop[1], depth=g.develop[2])
        print('   forged, %d triangles, %.0f s' % (sum(len(v[3]) for v in surf.values()), time.time() - t), flush=True)
        return [(p, v, tr) for p, (v, _, _, tr) in surf.items()], surf
    shop = smooth.Shop()
    g.build(shop)
    solids = shop.solids()
    size = 512 if draft else g.picture
    pic = os.path.join(work, 'gun.png')
    stage = Stage(os.path.join(work, 'model.pkl'))
    shape = _shape([(p, v) for p, v, _ in solids]), ' '.join(i[1] for i in shop.items), size, open(smooth.__file__, 'rb').read()
    if maps == 'worn':                                      # measured once, then painted as often as its history changes
        raw, plan = os.path.join(work, 'raw.npz'), patina.plan_for(g, shop)
        paint = open(patina.__file__).read()
        cut = paint.index('# ---', paint.index('def raw('))      # the measuring half of the file, and the painting half
        key = _sha(*shape, paint[:cut])

        def measure():
            t = time.time()
            r = shop.finish(pic, size=size, samples=24, maps='worn', keep=raw)
            print('   measured, %d triangles, %.0f s' % (sum(len(v[3]) for v in r.values()), time.time() - t), flush=True)
            return r

        def coat():
            t = time.time()
            with np.load(raw) as R:
                patina.paint(dict(R), plan, pic)
            print('   painted, %.0f s' % (time.time() - t), flush=True)
        surf = stage('model', key, measure, [raw])
        stage('paint', _sha(key, repr(plan), paint[cut:]), coat, [pic, pic[:-4] + '_fx.png', pic[:-4] + '_n.png'])
        return solids, surf
    key = _sha(*shape, *((maps, open(materials.__file__, 'rb').read()) if maps else ()), g.likeness, open(g.art, 'rb').read() if g.art and os.path.exists(g.art) else '')

    def make():
        t = time.time()
        r = shop.finish(pic, size=size, maps=maps)
        if g.art and os.path.exists(g.art):
            smooth.like(pic, g.art, strength=g.likeness)
        print('   painted, %d triangles, %.0f s' % (sum(len(v[3]) for v in r.values()), time.time() - t), flush=True)
        return r
    return solids, stage('model', key, make, [pic] + ([materials.path(pic, 'n')] if maps else []))


def _long(hand):
    return [] if hand.long == 1 else [str(hand.long), str(getattr(hand, 'scale', 1))]


def seats(g, solids, work, gh):
    """Each hand closed on the gun, found from the gun's own shape. {grip: (seat, closed, left, report)}"""
    from . import grid, hand as handmod, make
    hand, stage, out = gh.hand, Stage(os.path.join(work, 'seats.pkl')), {}
    if g.works == 'fist':                                      # nothing to close on: it is a fist, held as the free hand is
        return dict(main=((HAND, np.zeros(3)), dict(FIST), False, dict(touch=5, pad=None, say=[], seen={}, judged=[])))
    load = 'shell' if g.loading == 'shells' else 'mag'
    for name, gr in g.grips.items():
        own = [(p, v, t) for p, v, t in solids if (p == load if name == 'mag' else p not in ('shell', 'stand', 'held'))]
        c = np.array(gr.at, float)
        use = [('p%d' % i, v, t, None) for i, (p, v, t) in enumerate(own) if np.all(v.min(0) < c + 14) and np.all(v.max(0) > c - 14)]
        if not use:
            raise SystemExit('%s: grip %s: there is nothing at %s to hold' % (g.name, name, gr.at))

        def solve():
            G0 = grid.from_md3(name, use)
            left, say = gr.hand == 'L', []
            hold = replace(gr, rest=tuple(gr.thumb or (1, 0, .1))) if gr.trigger else gr
            G, q = (make.MirrorGrid(G0), make.mirror_grip(hold)) if left else (G0, hold)
            seat, closed = hand.seat_on(G, q, say.append)
            touch = sum(bool(hand.close(k, G.solid_at, seat, *closed[k][3:])[1]) for k, _ in handmod.FINGERS)
            pad = float(np.linalg.norm(hand.pad('index', closed, seat) - np.array(q.trigger))) if gr.trigger else None
            return seat, closed, left, dict(touch=touch, pad=pad, say=say, seen=dict(getattr(hand, 'seen', {})))

        def thumb():
            G0 = grid.from_md3(name, use)
            seat, closed, left, r = out[name]
            G, q = (make.MirrorGrid(G0), make.mirror_grip(gr)) if left else (G0, gr)
            hand._quick(G.solid_at)
            s, score = hand.rest_thumb(G.solid_at, seat, {k: v for k, v in closed.items() if k != 'thumb'}, np.asarray(q.at, float), gr.thumb or ((1, 0, .1) if gr.trigger else (.8, 0, .6)))
            hand.fast = None
            if s is None:
                return out[name]
            return seat, dict(closed, thumb=s), left, dict(r, say=r['say'] + ['thumb at rest %s, swung %d and opened %d degrees, score %.1f' % ((s[:3],) + handmod.THUMB[s[3]] + (score,))])
        out[name] = stage(name, _sha(_shape([('', u[1]) for u in use]), repr(gr), *_long(hand), 'seen 2', *([repr(gr.thumb), 'with the thumb 3'] if gr.trigger else [])), solve)
        if gr.trigger or gr.bends:                             # a hand that holds: its thumb lies along the gun
            out[name] = stage(name + '_thumb', _sha(_shape([('', u[1]) for u in use]), repr(gr), *_long(hand), repr(gr.thumb), np.round(out[name][0][0], 4).tobytes(), 'rest 4', 'seen'), thumb)

        def judged():                                          # the hand as it ends up, thumb at rest and all
            from .hold import Shape
            G0 = grid.from_md3(name, use)
            seat, closed, left, r = out[name]
            G, q = (make.MirrorGrid(G0), make.mirror_grip(gr)) if left else (G0, gr)
            hand.seen = r.get('seen', {})
            return seat, closed, left, dict(r, judged=grips.judge(hand, G, q, seat, closed, Shape(G0, left).dist)[0])
        out[name] = stage(name + '_judged', _sha(_shape([('', u[1]) for u in use]), repr(gr), *_long(hand), np.round(out[name][0][0], 4).tobytes(), np.round(out[name][0][1], 4).tobytes(), repr(sorted(out[name][1].items())),
                                                 open(grips.__file__, 'rb').read()), judged)
        r = out[name][3]
        print('   %s hand: %d of 5 fingers on it%s' % (name, r['touch'], '' if r['pad'] is None else ', index pad %.1f mm from the trigger' % (r['pad'] * 10)), flush=True)
    bad = ['%s hand: %s' % (n, w) for n, v in out.items() for ok, w in v[3]['judged'] if not ok]
    for b in bad:
        print('   BAD GRIP  ' + b, flush=True)
    if bad and g.strict:
        raise SystemExit('%s: that is not a hold (forge2/grips.py). Move the grip or change the gun under the hand.' % g.name)
    return out


def pulled(closed):
    """The same grip with the trigger back."""
    from .hand import STEPS
    i = closed['index']
    return dict(closed, index=tuple(min(STEPS, a + b) for a, b in zip(i, (2, 5, 4))) + tuple(i[3:]))


def arm_bend(g, name, R, left):
    """How the wrist bends between a seated hand and its forearm: (toward the little finger, toward the back of the hand) or the first alone."""
    from . import hand as handmod
    if g.works == 'fist':
        return FREE_BEND
    bend = g.wrist.get(name, dict(main=14, mag=10).get(name, 0))
    if g.grips[name].trigger:                                  # a hand that comes from behind the grip: the wrist brings the arm back in line
        bend = (float(bend), float(np.clip(-np.degrees(np.arcsin(np.clip(R[1, 0], -1, 1))) * .9, -10, 45)))
    if g.grips[name].bends:
        bend = handmod.wrist_to(R, np.array(g.grips[name].arm, float) * (MIR if left else 1))[:2]
    return bend


def hands(g, solids, st, work, gh, draft):
    """The hands as models round the gun, and their pictures with the gun's own shadow in them. In gun space."""
    from . import bake, hand as handmod, mesh
    load, jobs, keys = 'shell' if g.loading == 'shells' else 'mag', [], {}
    stage = Stage(os.path.join(work, 'paint.pkl'))
    for name, ((R, t), closed, left, _) in st.items():
        poses = [closed]
        if name == 'main' and g.trigger:
            poses.append(pulled(closed))
        bend = arm_bend(g, name, R, left)
        P = [gh.pose(c, bend) for c in poses]
        out = []
        for k, (n, _, _, uv, tr) in enumerate(P[0]):
            vs = np.array([(p[k][1] @ R.T + t) * (MIR if left else 1) for p in P])
            ns = np.array([(p[k][2] @ R.T) * (MIR if left else 1) for p in P])
            out.append((n, vs, ns, uv, tr[:, ::-1] if left else tr))
        mesh.write_md3_tris(os.path.join(work, 'hand_%s.md3' % name), out, 'hand_%s.png' % name)
        pic = os.path.join(work, 'hand_%s.png' % name)
        key = _sha(bake.PAINT, repr(sorted((k, tuple(int(x) for x in v)) for k, v in closed.items())), np.round(R, 3).tobytes(), np.round(t, 2).tobytes(), gh.style, *_long(gh.hand), _shape([(p, v) for p, v, _ in solids if name != 'mag' or p == load]), str(draft))
        if g.grips[name].bends or g.grips[name].trigger:
            key = _sha(key, repr(np.round(bend, 1).tolist()))
        if stage.done.get(name, (0,))[0] != key or not os.path.exists(pic) or (name == 'main' and gh.cuff and not os.path.exists(os.path.join(work, 'cuff.png'))):
            sol = [((v * (MIR if left else 1) - t) @ R, tt) for p, v, tt in solids if (p == load if name == 'mag' else p not in ('shell', 'stand'))]
            jobs.append(bake.Job(P[0], sol, tuple(R.T @ np.array([0, 0, 1.0])), pic, os.path.join(work, 'cuff.png') if name == 'main' and gh.cuff else ''))
            keys[name] = key
    if jobs:
        bake.run(jobs, gh, **(dict(size=512, light_size=192, samples=16) if draft else {}))
        for name, key in keys.items():
            stage(name, key, lambda: True)


# ---------------------------------------------------------------------------------------------------- what is added: light, flash, brass
def glass_picture(path, colour):
    from PIL import Image
    y, x = np.mgrid[0:256, 0:256] / 127.5 - 1
    col = np.array(colour, float) / 255
    a = (col * .17)[None, None] * (1 - .5 * np.maximum(np.abs(x), np.abs(y)) ** 2)[..., None]
    line = lambda d, w: np.clip(1.6 - np.abs(d) / w, 0, 1)
    r = np.hypot(x, y)
    arm = (r > .13) & (r < .52)
    cr = np.maximum.reduce([line(x, .018) * arm, line(y, .018) * arm, np.clip(1.6 - r / .026, 0, 1), line(r - .66, .012) * (np.abs(np.abs(x) - np.abs(y)) < .42)])
    Image.fromarray((np.clip(a + cr[..., None] * (.5 + .5 * col), 0, 1) * 255).astype(np.uint8)).save(path)


def tracer_picture(path):
    """A round in flight, seen from behind: a hot point in a small amber glow."""
    from PIL import Image
    y, x = np.mgrid[0:32, 0:32] / 15.5 - 1
    r = np.hypot(x, y)
    c = np.clip(1 - r, 0, 1)[..., None] ** 2.2 * np.array([1.0, .52, .14]) + np.clip(1 - r / .42, 0, 1)[..., None] ** .8 * np.array([1.0, .92, .70])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(path)


def heat_picture(path, colour):
    from PIL import Image
    y, x = np.mgrid[0:64, 0:64] / 31.5 - 1
    t = np.clip(1.15 - np.maximum(np.abs(x), np.abs(y)) ** 4, 0, 1)
    hot = np.clip(1 - np.hypot(x, y) / .9, 0, 1) ** 1.5
    c = np.array(colour, float) / 255
    Image.fromarray((np.clip(t[..., None] * c * .9 + hot[..., None] * .55, 0, 1) * 255).astype(np.uint8)).save(path)


def plasma_picture(path, colour):
    """PLSF: a ball of white blue light with thin arcs crawling out of it. Left bottom: the same seen end on. Right bottom: the glow of a slot."""
    from PIL import Image
    from scipy import ndimage as nd
    r = np.random.RandomState(9)
    T = np.zeros((512, 512), np.float32)
    A = np.zeros_like(T)

    def arc(p, q, bow, w, box):
        t = np.linspace(0, 1, 700)
        a, b = np.array(p, float), np.array(q, float)
        n = np.array([-(b - a)[1], (b - a)[0]])
        walk = nd.gaussian_filter1d(np.cumsum(r.randn(700)), 6)
        walk = (walk - np.linspace(walk[0], walk[-1], 700)) * 1.1
        c = a + (b - a) * t[:, None] + n * (bow * np.sin(np.pi * t))[:, None] + n / np.linalg.norm(n) * walk[:, None]
        for x, y in c:
            if box[0] < x < box[2] and box[1] < y < box[3]:
                A[int(y), int(x)] = max(A[int(y), int(x)], w)
    for _ in range(9):
        y0, y1 = r.uniform(90, 166, 2)
        arc((8, y0), (r.uniform(90, 230), np.clip(y1 + r.uniform(-60, 60), 24, 232)), r.uniform(-.5, .5), r.uniform(.6, 1), (3, 12, 508, 244))
    for _ in range(12):
        a0, a1, ln = r.uniform(0, 2 * np.pi), r.uniform(-1.2, 1.2), r.uniform(60, 116)
        arc((128 + 12 * np.cos(a0), 384 + 12 * np.sin(a0)), (128 + ln * np.cos(a0 + a1), 384 + ln * np.sin(a0 + a1)), r.uniform(-.5, .5), r.uniform(.6, 1), (8, 264, 248, 504))
    yy, xx = np.mgrid[0:256, 0:512]
    d = np.hypot(np.maximum(xx - 20, (20 - xx) * 3) / 170, (yy - 128) / 92)
    T[:256] = np.clip(1 - d, 0, 1) ** 1.6 * 1.25
    yy, xx = np.mgrid[0:256, 0:256] / 127.5 - 1
    T[256:, :256] = np.clip(1 - np.hypot(xx, yy) / .8, 0, 1) ** 1.7 * 1.2
    T += nd.gaussian_filter(A, .8) * 2.6 + nd.gaussian_filter(A, 3) * 5
    T[256:, 256:] = .30 + .5 * np.exp(-(yy / .6) ** 2)
    T[250:262, :256] = 0
    c = np.array(colour, float) / 255
    out = np.stack([T ** (1 + 1.6 * (1 - v)) * (v + (1 - v) * np.clip(T - .35, 0, 1)) for v in c], -1)
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(path)


def flash_picture(path, colour):
    from PIL import Image
    T = np.zeros((256, 256), np.float32)
    yy, xx = np.mgrid[0:128, 0:256]
    u, w = xx / 256, (yy - 64) / 64
    wid = .30 * np.sin(np.pi * np.clip(u, 0, 1) ** .55) * (1 - .55 * u) * (1 + .25 * np.sin(u * 19 + w * 3))
    T[:128] = np.clip((1 - np.abs(w) / np.maximum(wid, 1e-3)) * 1.7, 0, 1) ** 1.1
    yy, xx = np.mgrid[0:128, 0:128] / 63.5 - 1
    r, th = np.hypot(xx, yy), np.arctan2(yy, xx)
    ray = .34 + .5 * np.abs(np.cos(th * 2.5 + .6)) ** 5 + .10 * np.cos(th * 11)
    T[128:, :128] = np.clip((1 - r / ray) * 1.8, 0, 1) ** 1.1
    c = np.array(colour, float) / 255                         # its colour at the edge, white hot in the middle
    k = 1 + 3.2 * (1 - c) ** .8 * .62
    Image.fromarray((np.clip(np.stack([T ** q * (.62 + .38 * (T > 0) * max(.6, v)) if v < .99 else T for q, v in zip(k, c)], -1), 0, 1) * 255).astype(np.uint8)).save(path)


def flash_model(mz, s, glow=(), long=34):
    """Three blades along the bore and a star across it, turned three ways: one is picked a shot."""
    vs, us, ts = [], [], []

    def quad(v, u):
        k = len(vs)
        vs.extend(v), us.extend(u)
        ts.extend([(k, k + 1, k + 2), (k, k + 2, k + 3), (k + 2, k + 1, k), (k + 3, k + 2, k)])
    for i in range(3):
        d = np.array([0, math.cos(math.pi * i / 3), math.sin(math.pi * i / 3)]) * 11 * s
        quad([mz - d - (2 * s, 0, 0), mz + d - (2 * s, 0, 0), mz + d + (long * s, 0, 0), mz - d + (long * s, 0, 0)], [(0, .5), (0, 0), (1, 0), (1, .5)])
    quad([mz + (1.5 * s, y * 17 * s, z * 17 * s) for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1), (.5, 1), (.5, .5), (0, .5)])
    v = np.array(vs, float)
    fr = [turned(v, mz, a, 'x') for a in (0, 41, 83)]
    for q in glow:                                            # these stay where they are
        k = len(vs)
        vs.extend(q)
        us.extend([(.52, .52), (.98, .52), (.98, .98), (.52, .98)])
        ts.extend([(k, k + 1, k + 2), (k, k + 2, k + 3), (k + 2, k + 1, k), (k + 3, k + 2, k)])
        fr = [np.vstack([f, np.array(q, float)]) for f in fr]
    v = fr[0]
    return fr, np.tile([-1.0, 0, 0], (len(v), 1)), np.array(us), np.array(ts)


def chain_frames(v, n, c, count=4):
    """A saw's chain, `count` times moved on by a part of one link. Every link goes round as one solid piece."""
    p = np.array(c['path'], float)
    d = np.roll(p, -1, 0) - p
    l = np.linalg.norm(d, axis=1)
    s0 = np.r_[0, np.cumsum(l)]
    total = s0[-1]
    q = v[:, [0, 2]]
    k = np.clip(((q[:, None] - p) * d).sum(-1) / l ** 2, 0, 1)
    o = np.linalg.norm(q[:, None] - (p + d * k[..., None]), axis=-1)
    i = o.argmin(1)
    s = s0[i] + k[np.arange(len(q)), i] * l[i]
    links = round(total / c['pitch'])
    pitch = total / links
    link = np.floor(s / pitch + .5).astype(int) % links

    def at(x):
        x = np.asarray(x) % total
        j = np.clip(np.searchsorted(s0, x, 'right') - 1, 0, len(p) - 1)
        a = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
        mid = (s0[:-1] + s0[1:]) / 2
        ang = np.interp(x, np.r_[mid[-1] - total, mid, mid[0] + total], np.r_[a[-1] - 2 * np.pi * np.sign(a[-1] - a[0]), a, a[0] + 2 * np.pi * np.sign(a[-1] - a[0])])
        return p[j] + d[j] * ((x - s0[j]) / l[j])[..., None], ang
    c0, a0 = at(link * pitch)
    out, nout = [], []
    for f in range(count):
        c1, a1 = at(link * pitch + pitch * f / count)
        co, si = np.cos(a1 - a0), np.sin(a1 - a0)
        r = q - c0
        w = v.copy()
        w[:, 0], w[:, 2] = c1[:, 0] + r[:, 0] * co - r[:, 1] * si, c1[:, 1] + r[:, 0] * si + r[:, 1] * co
        m = n.copy()
        m[:, 0], m[:, 2] = n[:, 0] * co - n[:, 2] * si, n[:, 0] * si + n[:, 2] * co
        out.append(w), nout.append(m)
    return out, nout


def casing_model(spec, pic, maps=False):
    from .smooth import Shop
    s, r, h = Shop(), spec.get('radius', .48), spec.get('length', 4.5) / 2
    n = spec.get('neck', .6) * r
    rim = [(-h, 0), (-h, r * .97), (-h + .2, r), (-h + .35, r * .84), (-h + .5, r)]
    if spec.get('hull'):
        s.lathe('casing', 'brass', rim + [(-h + 1.6, r), (-h + 1.6, 0)], n=14, edge=0)
        s.lathe('casing', spec['hull'], [(-h + 1.5, r * .97), (h, r * .97), (h, r * .8), (h - 1.5, r * .75), (h - 1.5, 0)], n=14, edge=0)
    else:
        mouth = [(h - 1.2, r * .95), (h - .6, n), (h, n)] if n < r * .9 else [(h, r * .97)]
        s.lathe('casing', 'brass', rim + mouth + [(h, n * .8), (h - 1.5, n * .7), (h - 1.5, 0)], n=12, edge=0)
    return s.finish(pic, size=128, samples=16, maps=maps)['casing']


# ---------------------------------------------------------------------------------------------------- the settings
def settings(s):
    """CVARINFO, MENUDEF and the tips (LANGUAGE) of a set, laid out as BD22 VR Weapons lays out its own: short labels, a tip and the default for
    every row, the choices a player makes on the page and the fine tuning on Test and Debug."""
    P, p = s.prefix, s.prefix.lower()
    loads = [g for g in s.guns if g.loading != 'belt']
    by = lambda *w: [g for g in loads if g.works in w]
    MAIN = [
        ('Hands On Guns', 'hands', 'int', 0, 'Hands', 'With RSQ Avatar loaded and its body on, your guns are held by its own armoured hands. Gloves: always the black gloves.', s.avatar),
        ('Reloading',),
        ('VR Reloading', 'reload', 'int', 0, 'Rel', 'By Hand: take a fresh magazine or shells and load the gun yourself. Automatic: the reload button does it all. Off: no reloading, as in classic Doom.', loads),
        ('Reload Assist', 'assist', 'float', 1.5, (.5, 3, .1, 1), 'How close your hand must get for each reload step, and how far a magazine must be pushed. Higher is easier: turn it up if your controllers touch.', loads),
        ('Reload Gesture', 'gesture', 'int', 1, 'Ges', 'The move that reloads a gun: point it down and pull its trigger.', loads),
        ('Grab Ammo With', 'grab', 'int', 0, 'Grab', 'Which button your free hand uses to take hold of ammo, a magazine or the pump. The trigger always works.', loads),
        ('Magazine From', 'pouch', 'int', 0, 'Pouch', 'Where your free hand can take fresh ammo: Anywhere away from the gun, or Low, down by your belt.', loads),
        ('Dropped Magazines', 'keepammo', 'int', 1, 'Keep', 'Ammo Comes Back: what was left in a dropped magazine goes back in your pocket. Ammo Stays In: pick it up again.', [g for g in loads if g.loading == 'magazine']),
        ('Shells Per Insert', 'shells', 'int', 1, 'Num', 'How many shells or rockets one push loads, so a gun fills in fewer pushes. Every one still comes from your ammo.', [g for g in loads if g.loading == 'shells']),
        ('Shotgun Pump', 'pump', 'int', 0, 'Pump', 'By Hand: after a shot, put your free hand on the pump and move it back and forward, no button needed. Automatic: the gun pumps itself.', by('pump')),
        ('One-Hand Action', 'flick', 'int', 2, 'One', 'Snap: jerk a pump gun down and up to pump it, or snap a gun that breaks open down to open it and up to shut it. Toss: jerk a pump gun up, catch it by the pump, and jerk again.', by('pump', 'break')),
        ('Guns That Reload',),
        *[(g.tag, 'rl_' + g.name.lower(), 'bool', int(g.reloads), 'OnOff', 'On: you load it. Off: it shoots straight from the ammo you carry, as in Doom.', True) for g in loads if len(loads) > 1],
        ('Combat',),
        ('Fire Rate', 'rate', 'int', 1, 'Rate', 'Unlocked: a gun that fires once a pull fires as fast as you can pull, and the shotgun as soon as it is pumped. Doom: never faster than in 1993.', [g for g in s.guns if g.modes == 'single']),
        ('Ballistics', 'ballistics', 'int', 2, 'Fx', 'How big a shot is. Max: big gun sounds, fire, smoke, sparks and echoes, and walls that break up like what they are made of. Low: a little of each. None: as Doom had it.', s.effects),
        ('Bullet Spread', 'spread', 'int', 0, 'Spr', 'Steady: single bullets go where you point, and a second hand on the gun steadies them more. Doom: they scatter as they did in 1993. Shotguns always spread as in Doom.', [g for g in s.guns if g.scatter[0] and g.pellets == 1]),
        ('True Bullets', 'bullets', 'bool', 0, 'OnOff', 'Your shots fly as real bullets with glowing tails, and hit what they meet. Damage and spread stay the same. Off: they land the instant you fire, as in Doom.', [g for g in s.guns if g.flash and not g.missile]),
        ('Recoil', 'recoil', 'float', 1.0, (0, 2, .1, 1), 'How hard a gun kicks up in your hand when it fires. 0 is not at all.', True),
        ('Instant Switch', 'switch', 'bool', 0, 'OnOff', 'Guns change at once, with no raising or lowering.', True),
        ('Weapons',),
        ('Second Pistol', 'twin', 'bool', 1, 'OnOff', 'Alt fire with the pistol up takes a second one in your other hand, or puts it away. With both hands full, point one down and pull its trigger to reload it.', [g for g in s.guns if g.twin]),
        ('Weapon Tricks', 'tricks', 'bool', 1, 'OnOff', 'Something for your hands with every gun: twirl the pistol, yank the saw to start it, spin the barrels, blow the smoke away. None of it changes how hard a gun hits.', True),
        ('Muzzle Light', 'light', 'bool', 1, 'OnOff', 'A shot lights up the room.', True),
        ('Casing Models', 'casings', 'bool', 1, 'OnOff', 'Empty cases fly out and lie on the floor.', [g for g in s.guns if g.port]),
    ]
    DEBUG = [
        ('Reloading',),
        ('Point Down Angle', 'down', 'float', 60, (40, 85, 1, 0), 'How far down a gun must point for its trigger to reload it instead of fire, in degrees.', loads),
        ('Bullets',),
        ('True Bullet Speed', 'bullet_speed', 'server float', 80, (20, 900, 10, 0), 'How fast your bullets fly. 80 is the standard; higher reaches far targets sooner.', [g for g in s.guns if g.flash and not g.missile]),
        ('Casings',),
        ('Casing Size', 'casing_size', 'float', 1.0, (.5, 2.5, .1, 1), 'The size of the empty cases. 1 is their real size.', [g for g in s.guns if g.port]),
        ('Debug',),
        ('Show Capture Zones', 'zones', 'bool', 0, 'OnOff', 'Draws rings where your free hand has to go: green on the pump or slide, blue on the magazine, gold where ammo goes in.', loads),
        ('Print Reload Steps', 'steps', 'bool', 0, 'OnOff', 'Prints each reload step to the console.', loads),
    ]
    VALUES = dict(Hands=((0, 'Match the Avatar'), (1, 'Gloves')), One=((0, 'Off'), (1, 'Snap'), (2, 'Snap and Toss')), Pump=((0, 'By Hand'), (1, 'Automatic')), Rel=((0, 'By Hand'), (1, 'Automatic'), (2, 'Off')), Ges=((0, 'Off'), (1, 'Point Down, Shoot')), Grab=((0, 'Trigger'), (1, 'Trigger or Grip'), (2, 'Trigger or Use Key')), Keep=((0, 'Ammo Comes Back'), (1, 'Ammo Stays In')), Rate=((0, 'Doom'), (1, 'Unlocked')), Fx=((0, 'None'), (1, 'Low'), (2, 'Max')),
                  Pouch=((0, 'Anywhere'), (1, 'Low')), Num=tuple((i, str(i)) for i in (1, 2, 3, 4)), Spr=((0, 'Steady'), (1, 'Doom')), OnOff=((0, 'Off'), (1, 'On')))
    cv, used, tips = [], set(), []
    tuning, GUNS, listed = 'Test and Debug', [], 'Guns That Reload'
    if s.menu:                                                 # the owner's own words and order (examples/vanilla/menu.json; he edits it on a page): his rows, our settings under them
        mine = json.load(open(s.menu, encoding='utf-8'))
        known = {r[1]: r for r in MAIN + DEBUG if len(r) > 1}
        MAIN, DEBUG = [], []
        del GUNS[:]
        for sec in mine['sections']:
            to = {'tune': DEBUG, 'guns': GUNS}.get(sec.get('page'), MAIN)      # 'guns': a page of its own, the list of guns, as BD22 VR has Dual Wield
            if to is GUNS:
                listed = sec['title']
            elif sec['title']:
                to.append((sec['title'],))
            for r in sec['rows']:
                if r['id'] not in known:
                    raise SystemExit('%s: there is no setting called %s' % (s.menu, r['id']))
                _, var, kind, _, how, _, on = known.pop(r['id'])
                if r.get('choices'):
                    how = 'M' + ''.join(w.capitalize() for w in var.split('_'))
                    VALUES[how] = tuple((c['v'], c['label']) for c in r['choices'])
                first = r['default']
                to.append((r['label'].replace('"', "'"), var, kind, int(first) if kind in ('bool', 'int') else float(first), how, r['tip'].replace('"', "'"), on, bool(r.get('hide'))))
        MAIN = [(*r, True) for r in known.values()] + MAIN           # one he left out is still a setting, only not on the page

    def page(name, rows):
        out, head = [], None
        for r in rows:
            if len(r) == 1:
                head = r[0]
                continue
            label, var, kind, first, how, tip, on, *hide = r
            if not on:
                continue
            if hide and hide[0]:
                cv.append('%s %s_%s = %s;' % (kind if ' ' in kind else 'user ' + kind, p, var, ('true' if first else 'false') if kind == 'bool' else first))
                continue
            if head:
                out += ['\tStaticText " "'] * bool(out) + ['\tStaticText "%s", 1' % head]
                head = None
            cv.append('%s %s_%s = %s;' % (kind if ' ' in kind else 'user ' + kind, p, var, ('true' if first else 'false') if kind == 'bool' else first))
            if isinstance(how, tuple):
                out.append('\tSlider "%s", "%s_%s", %g, %g, %g, %d' % (label, p, var, *how))
                shown = '%.*f' % (how[3], first)
            else:
                used.add(how)
                out.append('\tOption "%s", "%s_%s", "%s"' % (label, p, var, how if how == 'OnOff' else P + '_' + how))
                shown = dict(VALUES[how])[first]
            k = 'RSTIP_%s_%s' % (name, ''.join(c for c in label if c.isalnum()))
            tips.extend(['%s = "%s";' % (k, tip), '%s_D = "%s";' % (k, shown), '%s_V = "%g";' % (k, first)])
        return out
    main, more, own = page(P + '_Menu', MAIN), page(P + '_Debug', DEBUG), page(P + '_Guns', GUNS)
    if own:
        main += ['\tStaticText " "', '\tSubmenu "%s", "%s_Guns"' % (listed, P)]
        tips.append('RSTIP_%s_Menu_%s = "Which guns you reload with your hands.";' % (P, ''.join(c for c in listed if c.isalnum())))
    main += ['\tStaticText " "', '\tSubmenu "%s", "%s_Debug"' % (tuning, P)]
    tips.append('RSTIP_%s_Menu_%s = "Fine-tuning sliders and debug switches.";' % (P, ''.join(c for c in tuning if c.isalnum())))
    vals = ''.join('OptionValue "%s_%s"\n{\n%s}\n' % (P, k, ''.join('\t%d, "%s"\n' % v for v in VALUES[k])) for k in VALUES if k in used and k != 'OnOff')
    menu = 'AddOptionMenu "OptionsMenu"\n{\n\t%s_Link "%s", "%s_Menu"\n}\n%s' % (P, s.title, P, vals)
    for name, title, rows in ((P + '_Menu', s.title.upper(), main), (P + '_Debug', tuning.upper(), more), *([(P + '_Guns', listed.upper(), own)] if own else [])):
        menu += 'OptionMenu "%s"\n{\n\tClass "%s_TipMenu"\n\tTitle "%s"\n%s\n}\n' % (name, P, title, '\n'.join(rows))
        tips[:0] = ['RSTIP_%s__ACCENT = "FFC446";' % name, 'RSTIP_%s__ICON = "graphics/rstip/%s.png";' % (name, p)]
    cv.append('nosave noarchive user int %s_begin_test = 0;      // the test robot\'s: 1 the shotgun too, 2 every gun, 3 two pistols' % p)
    return '\n'.join(cv) + '\n', menu, '[enu default]\n\n%s\n' % '\n'.join(tips)


def menu_icon(surf, tex, path):
    """The set's picture for its menu page: one of its own guns, seen from a little above, on nothing."""
    from PIL import Image
    from . import view
    ms = [(v, t[:, ::-1], uv, tex, None) for k, (v, n, uv, t) in surf.items() if k not in ('shell', 'stand', 'held')]
    a = np.vstack([m[0] for m in ms])
    c, L = (a.min(0) + a.max(0)) / 2, float(np.ptp(a[:, 0]))
    way = np.array([.50, .80, .34])
    e = c + way / np.linalg.norm(way) * L * 3.2
    up = (.42, 0, .91)
    on, off = (np.asarray(view.draw(ms, e, c, (420, 420), 20, up=up, bg=(k, k, k), over=3), np.float32) for k in (0, 200))
    al = np.clip(1 - (off - on).mean(-1) / np.maximum((np.asarray(view.draw([], e, c, (420, 420), 20, up=up, bg=(200, 200, 200), over=1), np.float32)).mean(-1), 1), 0, 1)
    rgb = np.clip(on / np.maximum(al, .02)[..., None] * 1.9, 0, 255)
    im = Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8))
    im = im.crop(im.getchannel('A').point(lambda v: 255 * (v > 20)).getbbox())
    im.thumbnail((160, 160), Image.LANCZOS)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)


# ---------------------------------------------------------------------------------------------------- the pk3
class Pk3:
    def __init__(self, s, folder, work, gh, draft, sg=None):
        self.sg, self.wrists, self.suit_hold = sg, [], None
        self.s, self.dir, self.work, self.gh, self.draft = s, folder, work, gh, draft
        self.p, self.path = s.prefix.lower(), 'models/' + s.prefix.lower()
        shutil.rmtree(folder, ignore_errors=True)
        self.M = os.path.join(folder, *self.path.split('/'))
        for d in (self.M, os.path.join(folder, 'sprites'), os.path.join(folder, 'zscript'), os.path.join(folder, 'sounds')):
            os.makedirs(d)
        self.md, self.zs, self.snd, self.used, self.fell_back, self.fits, self.gl = ['// Written by forge2/gun.py: do not edit.'], [], [], set(), [], {}, []
        self.counts, self.lie = {}, {}
        self.right, self.left = {}, {}                         # the one hand's grips: name -> (poses, seat, how the wrist bends)

    def put(self, name, frames, n, uv, tr, tex):
        from . import mesh
        fr = np.array(frames)
        nn = np.array(n) if np.ndim(n) == 3 else np.array([n] * len(fr))
        mesh.write_md3_tris(os.path.join(self.M, name + '.md3'), [(name, fr, nn, uv, tr)], tex)

    def skin(self, src, tex):
        """The material maps of a picture, put beside its skin in the pk3."""
        from . import materials
        if self.s.materials not in ('', 'worn'):
            self.gl.append(materials.place(src, self.dir, self.path + '/' + tex, self.s.materials))

    def show(self, cls, spr, letters, models, place=pack.HELD):
        """models: [(md3 name, skins)], frame i for letter i (or its last)"""
        from . import mesh  # noqa: F401
        self.used.add(spr)
        for i, l in enumerate(letters):
            self.md.append(pack.block(self.path, cls, [(m + '.md3', k) for m, k in models], [(spr, l, [i if len(letters) > 1 else 0] * len(models))], place))

    # ---- the same hands as the body of RSQ Avatar has them (forge2/suit.py), in that pack's own skin: its picture is not in here
    def suit_model(self, cls, name, frames, spr, first=0):
        from . import mesh
        d = os.path.join(self.dir, 'models', 'rsqav')
        os.makedirs(d, exist_ok=True)
        _, _, _, uv, tr = frames[0]
        off = cls.endswith(('_FreeHand', 'Twin'))
        self.used.add(spr)
        for lefty in (0, 1):                                  # its back faces are hidden, and the engine turns a mirrored hand's faces round: the off
            f = '%s_%s%s.md3' % (self.p, name, '_l' if lefty else '')      # hand's, or for a left handed player the main one's. So there is one each way
            mesh.write_md3_tris(os.path.join(d, f), [('hand', np.array([q[1] for q in frames]), np.array([q[2] for q in frames]), uv, tr[:, ::-1] if off != bool(lefty) else tr)], 'x')
            for blue in (0, 1):                               # green plates, and blue ones with blue armour, as the avatar's own
                for k in range(len(frames)):
                    self.md.append(pack.block('models/rsqav', cls, [(f, ['rsqav_blue.png' if blue else 'rsqav.png'])], [(spr, 'ABCDEFGH'[first + k + 2 * blue + 4 * lefty], [k])],
                                              pack.HELD.rstrip('\n') + '\n\tForceCullBackfaces\n'))

    def suit_free(self, closed, by=(0, 0, 0)):
        P = self.sg.pose(closed, 12)[0]
        off = GRIP - HAND @ self.suit_hold + np.array(by)
        return (P[0], P[1] @ HAND.T + off, P[2] @ HAND.T, P[3], P[4]), HAND @ self.sg.hand.arm + off

    def suit(self, g, n, code, cls, st, glove, shift, fit):
        from . import hand as handmod
        TH = handmod.THUMB.index((30, 0))
        if g.works == 'fist':
            F, w = self.suit_free(dict(thumb=(30, 34, 30, handmod.THUMB.index((45, 0))), index=(41,) * 3, middle=(41,) * 3, ring=(41,) * 3, pinky=(41,) * 3))
            self.suit_model(cls, n + '_main', [F, F], code + 'U')
            self.wrists.append((cls, 'main', w))
            return
        def on_gun(h, more=()):
            (R, t), closed, left, _ = st[h]
            M = MIR if left else np.ones(3)
            out = []
            for c in [closed, *more]:
                nm, v, nr, uv, tr = self.sg.pose(c, arm_bend(g, h, R, left))[0]
                out.append((nm, (v @ R.T + t) * M + shift, (nr @ R.T) * M, uv, tr[:, ::-1] if left else tr))
            return out, (R @ self.sg.hand.arm + t) * M + shift
        i = st['main'][1]['index']
        fr, w = on_gun('main', [dict(st['main'][1], index=tuple(min(handmod.STEPS, a + b) for a, b in zip(i, (2, 5, 4))) + tuple(i[3:]))])
        self.suit_model(cls, n + '_main', fr, code + 'U')
        if g.twin:
            self.suit_model(cls + 'Twin', n + '_twin', fr, code + 'U')
        self.wrists.append((cls, 'main', w))
        if 'support' in st:
            self.suit_model(cls, n + '_support', on_gun('support')[0], code + 'V')
        if 'slide' in st:
            self.suit_model(cls, n + '_slide', on_gun('slide')[0], code + 'N')
        if 'mag' in st:
            if g.loading == 'magazine':
                self.suit_model(cls, n + '_mag', on_gun('mag')[0], code + 'V', 1)
            (R, t), closed, left, _ = st['mag']               # in the free hand: round the thing as the glove carries it
            A, b = glove
            nm, v, nr, uv, tr = self.sg.pose(closed)[0]
            self.suit_model(self.s.prefix + '_FreeHand', n + '_carry', [(nm, (v @ R.T + t) @ A.T + b, (nr @ R.T) @ A.T, uv, tr)], code + 'W')

    def free_hands(self):
        """The hand that is not on a gun: open, and a loose fist."""
        from . import bake, hand as handmod
        g, off = self.gh, GRIP - HAND @ HOLD
        TH = lambda c, o: handmod.THUMB.index((c, o))
        poses = dict(open=dict(thumb=(5, 5, 5, TH(15, 10)), index=(7, 9, 7), middle=(9, 12, 8), ring=(11, 13, 9), pinky=(11, 12, 9)),
                     fist=FIST)
        keep = os.path.join(self.work, 'free_%s_%s%s%s' % (bake.PAINT.replace(' ', ''), g.style, ''.join(_long(g.hand)[:1]), '_draft' if self.draft else ''))
        os.makedirs(keep, exist_ok=True)
        jobs = []
        for nm, c in poses.items():
            self.right[nm] = ([c], (HAND, off), FREE_BEND)
            f = os.path.join(keep, 'free_%s.png' % nm)
            if not os.path.exists(f):
                jobs.append(bake.Job(g.pose(c, FREE_BEND), [], tuple(HAND.T @ np.array([-.25, 0, 1.0])), f))
        if jobs:
            bake.run(jobs, g, **(dict(size=512, light_size=192, samples=16) if self.draft else {}))
        for nm in poses:
            shutil.copy(os.path.join(keep, 'free_%s.png' % nm), os.path.join(self.M, nm + '_hand.png'))
        self.right['away'] = ([poses['open']], (HAND, off - (0, 0, 5000)), FREE_BEND)      # out of sight, while the left hand is on the gun
        self.used.add(letters(self.s) + 'XG')
        if self.sg:
            F = [self.suit_free(c) for c in poses.values()]
            self.suit_model(self.s.prefix + '_FreeHand', 'free', [f[0] for f in F], letters(self.s) + 'XG')
            self.wrists.append((self.s.prefix + '_FreeHand', 'off', F[0][1]))

    def one_hand(self):
        """The hand itself: one model with every grip in it, and its mirror image for the left hand on a gun (forge2/onehand.py)."""
        from . import hand as handmod, onehand
        for f, clips, mirror in (('hand_right', self.right, False), ('hand_left', self.left, True)):
            if not clips:
                clips = {'rest': ([dict((k, (0, 0, 0)) for k, _ in handmod.FINGERS)], (np.eye(3), np.zeros(3)), 0)}
            got = onehand.write(os.path.join(self.M, f + '.iqm'), self.gh, {k: v[0] for k, v in clips.items()}, {k: v[1] for k, v in clips.items()}, {k: v[2] for k, v in clips.items()}, mirror=mirror)
            print('   %s: %d grips, %d KB' % (f, got['clips'], got['bytes'] // 1024))
        # shadows are dark, not black: a finger that has just left what it was pressed to is still wearing its shadow for a moment
        import glob
        from PIL import Image, ImageChops
        light = Image.open(os.path.join(self.M, 'open_hand.png')).convert('RGB').point(lambda v: int(v * .42))
        for f in glob.glob(os.path.join(self.M, '*_hand.png')):
            im = Image.open(f).convert('RGB')
            if im.size == light.size:
                ImageChops.lighter(im, light).save(f)
        place = pack.HELD.replace('\tNoInterpolation\n', '')
        for cls, f, clips in (('HandRight', 'hand_right', self.right), ('HandLeft', 'hand_left', self.left), ('FreeHand', 'hand_right', self.right)):
            first = next(iter(clips), 'open') + '_hand.png'
            skins = ['\tSurfaceSkin 0 %d "%s"' % (i, x) for i, x in enumerate([first] + self.gh.cuff)]
            self.md.append('\n'.join(['Model %s_%s' % (self.s.prefix, cls), '{', '\tPath "%s"' % self.path, '\tModel 0 "%s.iqm"' % f] + skins + [place.rstrip('\n'), '\tBaseFrame', '}', '']))
        for x in ('XF', 'XH'):
            self.used.add(letters(self.s) + x)

    def rounds(self, g, n, v, nr, uv, tr):
        """What is loaded, seen round by round: frame 0 is all of it, and each frame after has one less. A drum's design draws one round, and it is
        put in every chamber; a double barrel's draws both. One that is gone is shrunk to a point inside the gun."""
        if g.chambers and g.works != 'break':
            k, c = g.chambers, np.array(g.spin[0], float) + self.shift
            V, N = [], []
            for i in range(k):
                a = 2 * math.pi * i / k
                T = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
                V.append((v - c) @ T.T + c), N.append(nr @ T.T)
            uv, tr = np.vstack([uv] * k), np.vstack([tr + i * len(v) for i in range(k)])
        elif g.works == 'break' and not g.chambers and g.clip == 2:
            k, left = 2, v[:, 1] > 0
            order = np.argsort(~left, kind='stable')
            back = np.empty(len(v), int)
            back[order] = np.arange(len(v))
            v, nr, uv, tr = v[order], nr[order], uv[order], back[tr]
            V, N = [v[:left.sum()], v[left.sum():]], [nr[:left.sum()], nr[left.sum():]]
        else:
            return [v], [nr], uv, tr
        self.counts[n] = k
        gone = [np.repeat(q.mean(0)[None], len(q), 0) for q in V]
        return [np.vstack([V[i] if i < k - f else gone[i] for i in range(k)]) for f in range(k)], [np.vstack(N)] * k, uv, tr

    def gun(self, i, g, surf, st, work, ss=None):
        P, n, code = self.s.prefix, g.name.lower(), letters(self.s) + '0123456789'[i]
        cls = '%s_%s' % (P, g.name)
        (R, t), _, _, _ = st['main']
        shift = GRIP - (R @ HOLD + t)                         # gun space -> controller: the fist stays, the gun comes to it
        shift[1] = 0
        self.shift = shift
        sh = lambda p: np.array(p, float) + shift
        if g.forged:
            from . import materials
            tex = n + '.png'
            shutil.copy(os.path.join(work, 'gun.png'), os.path.join(self.M, tex))
            self.gl.append(materials.place(os.path.join(work, 'gun.png'), self.dir, self.path + '/' + tex, 'shine'))
        elif self.s.materials == 'worn':
            from PIL import Image
            tex = n + '.jpg'                                  # a quarter of the size of a PNG, and quicker to load
            for k in ('', '_fx', '_n'):
                Image.open(os.path.join(work, 'gun%s.png' % k)).convert('RGB').save(os.path.join(self.M, n + k + '.jpg'), quality=93, subsampling=0)
            m = self.path + '/' + n
            self.gl.append('material texture "%s.jpg"\n{\n\tshader "shaders/%s_finish.fp"\n\ttexture FXMAP "%s_fx.jpg"\n\ttexture RELIEF "%s_n.jpg"\n\ttexture MICRO "%s/micro.jpg"\n}\n' % (m, self.p, m, m, self.path))
        else:
            tex = n + '.png'
            shutil.copy(os.path.join(work, 'gun.png'), os.path.join(self.M, tex))
            self.skin(os.path.join(work, 'gun.png'), tex)
        self.ext = os.path.splitext(tex)[1]
        if self.gh.cuff:
            shutil.copy(os.path.join(work, 'cuff.png'), self.M)
        load = 'shell' if g.loading == 'shells' else 'mag'
        fit = dict(muzzleAt=sh(g.muzzle), portAt=sh(g.port) if g.port else np.zeros(3), sightAt=sh(g.sight) if g.sight else np.zeros(3), knobAt=sh(g.knob) if g.knob else np.zeros(3), wellAt=sh(g.well) if g.well else np.zeros(3), hingeAt=sh(g.hinge) if g.hinge else np.zeros(3))
        if 'support' in g.grips:
            fit['supportAt'] = sh(g.grips['support'].at)
        # ---- the parts
        for part, spr in (('body', 'G'), ('mag', 'M'), ('bolt', 'B'), ('charge', 'C'), ('trigger', 'T'), ('selector', 'S'), ('spin', 'R')):
            if part not in surf:
                continue
            v, nr, uv, tr = surf[part]
            v = v + shift
            fr, nn = [v], [nr]
            if part == 'spin' and g.chain:
                fr, nn = chain_frames(surf[part][0], nr, g.chain)
                fr = [q + shift for q in fr]
            if part == 'mag' and g.loading == 'shells':
                fr, nn, uv, tr = self.rounds(g, n, fr[0], nr, uv, tr)
            hinge = dict(trigger=g.trigger, selector=g.selector).get(part)
            if hinge:
                fr.append(turned(v, sh(hinge[0]), hinge[1])), nn.append(turned(nr, np.zeros(3), hinge[1]))
            self.put('%s_%s' % (n, part), fr, nn, uv, tr, tex)
            also = [('%s_held' % n + 'body', [tex])] if part == 'body' and 'held' in surf else []
            if also:
                v2, n2, uv2, tr2 = surf['held']
                self.put(also[0][0], [v2 + shift], n2, uv2, tr2, tex)
            self.show(cls, code + spr, 'ABCDEFGH'[:len(fr)], [('%s_%s' % (n, part), [tex])] + also)
        if 'stand' in surf:                               # what is only so on the floor (held: what is only so in the hand)
            v2, n2, uv2, tr2 = surf['stand']
            self.put(n + '_stand', [v2 + shift], n2, uv2, tr2, tex)
        lying = [('%s_%s' % (n, k), [tex]) for k in ('body', 'mag', 'bolt', 'charge', 'trigger', 'selector', 'spin', 'stand') if k in surf and not (k == 'mag' and g.works == 'pump')]
        self.show(cls, code + 'P', 'A', lying, pack.FLOOR)
        # ---- the hands on it: grips of the one hand. Main is the right hand's; support and mag are the left hand's, on the gun
        for h, (table, end) in dict(main=(self.right, ''), support=(self.left, '_off'), mag=(self.left, '_mag'), slide=(self.left, '_slide')).items():
            if h not in st or (h == 'mag' and load == 'shell'):
                continue
            (Rh, th), closed, left, _ = st[h]
            if left == (h == 'main'):
                raise SystemExit('%s: the %s grip is a %s hand; main is the right one and the others the left (contract.Grip hand=)' % (g.name, h, 'left' if left else 'right'))
            poses = [closed]
            if h == 'main' and g.trigger:
                poses.append(pulled(closed))
            table[n + end] = (poses, (Rh, th + shift), arm_bend(g, h, Rh, left))      # shift has no y: a mirrored seat moves the same way
            shutil.copy(os.path.join(work, 'hand_%s.png' % h), os.path.join(self.M, n + end + '_hand.png'))
        # ---- the magazine, or shells, in the free hand: the hand in its own seat, the thing brought to it
        if 'mag' in st:
            from . import onehand
            (Rm, tm), cm, left, _ = st['mag']
            off = GRIP - HAND @ HOLD
            self.right[n + '_carry'] = ([cm], (HAND, off), FREE_BEND)
            shutil.copy(os.path.join(work, 'hand_mag.png'), os.path.join(self.M, n + '_carry_hand.png'))
            A = HAND @ Rm.T
            b = off - A @ tm
            q = MIR if left else np.ones(3)
            v, nr, uv, tr = surf[load]
            if self.sg:                                       # the gauntlets are models a pose, and so is what they carry
                self.put(n + '_held', [(v * q) @ A.T + b], (nr * q) @ A.T, uv, tr[:, ::-1] if left else tr, tex)
                self.show(P + '_FreeHand', code + 'J', 'A', [(n + '_held', [tex])])
            onehand.rider(os.path.join(self.M, n + '_held.iqm'), self.gh, n + '_held', (v * q) @ A.T + b, (nr * q) @ A.T, uv, tr[:, ::-1] if left else tr, (HAND, off))
            top, bottom = np.array(g.mag_top, float), np.array(g.mag_bottom, float)
            ax = (top - bottom) / np.linalg.norm(top - bottom)
            fit.update(heldTopAt=A @ (top * q) + b, heldAxis=A @ (ax * q), magTopAt=sh(top), wellAt=sh(g.well), magWay=-ax, magGrabAt=sh(g.mag_grab or g.grips['mag'].at))
            if load == 'mag':
                flat = np.array([ax, np.cross((0, 1, 0), ax), (0, 1, 0)])      # as it lies: long way along, on its side
                fly = (v - (top + bottom) / 2) @ flat.T
                self.lie[n] = float(-fly[:, 2].min())
                self.put(n + '_mag_fly', [fly], nr @ flat.T, uv, tr, tex)
                self.show(cls + 'Mag', code + 'D', 'A', [(n + '_mag_fly', [tex])], pack.FLYING)
        if self.sg:
            self.suit(g, n, code, cls, ss, (A, b) if 'mag' in st else None, shift, fit)
        # ---- light and brass
        if g.glass:
            c, h, lo, hi = np.array(g.sight, float), g.glass.get('half', 1.7), g.glass['low'], g.glass['high']
            v = np.array([(c[0], -h, lo), (c[0], h, lo), (c[0], h, hi), (c[0], -h, hi)], float) + shift
            self.put(n + '_glass', [v], np.tile([-1.0, 0, 0], (4, 1)), np.array([(1, 1), (0, 1), (0, 0), (1, 0)], float), np.array([(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)]), n + '_glass.png')
            glass_picture(os.path.join(self.M, n + '_glass.png'), g.glass.get('colour', (60, 255, 90)))
            self.show(cls, code + 'L', 'A', [(n + '_glass', [n + '_glass.png'])])
        if g.flash:
            fr, nr, uv, tr = flash_model(sh(g.muzzle), g.flash, [[sh(q) for q in quad] for quad in g.extra_glow], 20 if g.flash_kind == 'plasma' else 34)
            self.put(n + '_flash', fr, nr, uv, tr, n + '_flash.png')
            dict(fire=flash_picture, plasma=plasma_picture)[g.flash_kind](os.path.join(self.M, n + '_flash.png'), g.flash_colour)
            self.show(cls, code + 'F', 'ABC', [(n + '_flash', [n + '_flash.png'])])
        if g.charge_glow:
            v, uv, tr = [], [], []
            for q in g.charge_glow:
                k = len(v)
                v += [sh(p) for p in q]
                uv += [(0, 0), (1, 0), (1, 1), (0, 1)]
                tr += [(k, k + 1, k + 2), (k, k + 2, k + 3), (k + 2, k + 1, k), (k + 3, k + 2, k)]
            self.put(n + '_heat', [np.array(v)], np.tile([-1.0, 0, 0], (len(v), 1)), np.array(uv, float), np.array(tr), n + '_heat.png')
            heat_picture(os.path.join(self.M, n + '_heat.png'), g.charge_colour)
            self.show(cls, code + 'Q', 'A', [(n + '_heat', [n + '_heat.png'])])
        if g.port:
            keep = 'keep' if self.s.materials not in ('', 'worn') else False
            self.put(n + '_case', *(lambda r: ([r[0]], r[1], r[2], r[3]))(casing_model(g.casing, os.path.join(work, 'case.png'), keep)), n + '_case.png')
            shutil.copy(os.path.join(work, 'case.png'), os.path.join(self.M, n + '_case.png'))
            self.skin(os.path.join(work, 'case.png'), n + '_case.png')
            self.show(cls + 'Casing', code + 'E', 'A', [(n + '_case', [n + '_case.png'])], pack.FLYING)
        if g.twin or g.works == 'fist':                   # the second one: the same models, and the main hand's glove as a model of its own. A fist is one solid thing
            (Rh, th), closed, _, _ = st['main']
            P2 = [self.gh.pose(c, arm_bend(g, 'main', Rh, False)) for c in (closed, pulled(closed) if g.twin else closed)]
            made = []
            for k, (nm, _, _, uv, tr) in enumerate(P2[0]):
                self.put('%s_twin_%s' % (n, nm), [q[k][1] @ Rh.T + th + shift for q in P2], [q[k][2] @ Rh.T for q in P2], uv, tr, n + '_hand.png')
                made.append(('%s_twin_%s' % (n, nm), [n + '_hand.png' if k == 0 else self.gh.cuff[0]]))
            own = [m for m in self.md if g.twin and m.startswith('Model %s\n' % cls)]
            self.md += [m.replace('Model %s\n' % cls, 'Model %sTwin\n' % cls, 1) for m in own if 'rsqav' not in m]
            self.show(cls + 'Twin' * g.twin, code + 'Y', 'AB', made)
        self.fits[g.name] = {k: v.tolist() for k, v in fit.items()}
        self.sounds(g, n, code)
        self.script(g, code, cls, n, fit, surf, st)

    def script(self, g, code, cls, n, fit, surf, st):
        vec = lambda a: '(%s)' % ', '.join('%.3f' % (x + 0.0) for x in a)
        L = ['code = "%s"; snd = "%s/%s/"; feeds = "%s"; grip = "%s";' % (code, self.p, n, ','.join(g.ammo), n),
             'loading = %s; works = %s; modes = %s;' % (dict(magazine='MAGAZINE', shells='SHELLS', belt='BELT')[g.loading], dict(handle='HANDLE', slide='SLIDE', pump='PUMP', saw='HANDLE', fist='HANDLE', **{'break': 'BREAKS'})[g.works],
                                                        dict(single='SINGLE', auto='FULLAUTO', selector='SELECTOR')[g.modes]),
             'clipSize = %d; shotDamage = %d; pellets = %d; grabs = %d;' % (g.clip, g.damage, g.pellets, g.shells_at_once),
             'spreadOne = %.3f; spreadTwo = %.3f; zeroCm = %.1f; kickCm = %.2f; kickDeg = %.2f;' % (*g.spread, g.zero * 100 if g.sight else 0, *g.kick),
             'rackCm = %.2f; boltCm = %.2f;' % (g.rack, g.bolt or (g.rack if g.works == 'slide' else 0))]
        L += ['%s = %s;' % (k, vec(v)) for k, v in fit.items() if k != 'supportAt']
        L += ['perShot = %d; chargeTics = %d; wideDeg = %.3f; highDeg = %.3f; dice = %s;' % (g.use, g.charge, *g.scatter, 'true' if g.dice else 'false')]
        L += ['bareFist = %s;' % ('true' if g.works == 'fist' else 'false')]
        L += ["trick = '%s'; smokes = %s; trigAt = %s;" % (g.trick or 'None', 'true' if smokes(g) else 'false', vec(np.array(g.grips['main'].trigger or (0, 0, 0), float) + self.shift))]
        BOOM = dict(rocket=4, plasma=5, bfg=6)
        L += ['boom = %d;' % (next((v for k, v in BOOM.items() if k in g.missile.lower()), 4) if g.missile else 2 if g.works == 'break' else 1 if g.pellets > 1 else 3 if g.spin else 0),
              'loud = ",%s,";' % ','.join(k.split('/')[1] for k in self.fx()['sounds'] if k.split('/')[0] == n and k not in ('plasma/hit', 'bfg/boom'))]
        L += ['doom2s = ",%s,";' % ','.join(ev for ev in needs(g) if any(('/%s_1 ' % ev) in x and ('/%s/' % n) in x for x in self.snd))]
        if g.spin:
            L += ['spinRate = %.2f; spinAt = %s; chambers = %d;' % (g.spin[1], vec(np.array(g.spin[0], float) + self.shift), g.chambers)]
        L += ["twinKind = '%s';" % (cls + 'Twin' if g.twin else 'None')]
        L += ['counts = %d;' % self.counts.get(n, 0)]
        has = dict(hasSpin='spin' in surf, hasHeat=bool(g.charge_glow), hasMag='mag' in surf, hasBolt='bolt' in surf, hasRack='charge' in surf, hasTrig='trigger' in surf, hasSel='selector' in surf, hasGlass=bool(g.glass), hasOff='support' in st, hasOver='slide' in st, hasPull=bool(g.trigger))
        L += [' '.join('%s = %s;' % (k, 'true' if v else 'false') for k, v in has.items()),
              "casingKind = '%s'; magKind = '%s'; puffKind = '%s'; missileKind = '%s';" % (cls + 'Casing' if g.port else 'None', cls + 'Mag' if 'mag' in surf else 'None', g.puff, g.missile or 'None'),
              'flashColor = Color(%d, %d, %d);' % tuple(g.flash_colour)]
        t = open(os.path.join(KIT, 'one.zs')).read()
        for a, b in (('@FIT@', '\n'.join('\t\t' + x for x in L)), ('@N@', g.name), ('@n@', n), ('@TAG@', g.tag), ('@PICKUP@', g.pickup or 'You got the %s!' % g.tag), ('@SLOT@', str(g.slot)),
                     ('@ORDER@', str(g.order)), ('@OBIT@', "%%o was cut down by %%k's %s." % g.tag), ('@G@', code), ('@MAGLIE@', '%.2f' % self.lie.get(n, 1)), ('@CASELIE@', '%.2f' % (g.casing or {}).get('radius', .48)), ('@UP@', '' if g.works == 'fist' else '%s/%s/%sup' % (self.p, n, 'x/' if '%s/up' % n in self.fx()['sounds'] else '')), ('@REST@', 'A' * max(1, g.tics - 1)), ('@BASE@', dict(saw='SawKind', fist='FistKind').get(g.works, 'Gun')), ('@REPLACES@', ' replaces ' + g.replaces if g.replaces else ''),
                     ('@AMMO@', '\t\tWeapon.AmmoType "%s";\n\t\tWeapon.AmmoGive %d;\n' % (g.ammo[0], g.give) if g.give else '')):
            t = t.replace(a, b)
        self.zs.append((n + '.zs', t))
        if g.twin:
            self.zs.append((n + 'twin.zs', open(os.path.join(KIT, 'twin.zs')).read().replace('@N@', g.name)))
        self.used.update(code + c for c in 'GHMBCTSOLFPKJDEQRUVWYN')

    def sounds(self, g, n, code):
        for ev in needs(g):
            to = g.sounds.get(ev) or ('' if (SOUNDS[ev] or '').startswith('kit:') or (ev == 'rack' and g.works == 'saw') else SOUNDS[ev])
            to = DOOM2.get(to[5:] if isinstance(to, str) and to.startswith('doom:') else to) if isinstance(to, str) else None
            if to and '/' in to:
                self.snd.append('$alias %s/%s/%s_1 %s' % (self.p, n, ev, to))
            elif to:
                dst = os.path.join(self.dir, 'sounds', 'doom1_%s.wav' % to)
                if not os.path.exists(dst) or '%s/doom1/%s ' % (self.p, to) not in ' '.join(self.snd):
                    shutil.copy(os.path.join(KIT, 'sounds', to + '.wav'), dst)
                    self.snd.append('%s/doom1/%s "sounds/doom1_%s.wav"' % (self.p, to, to))
                self.snd.append('$alias %s/%s/%s_1 %s/doom1/%s' % (self.p, n, ev, self.p, to))
            name, files = '%s/%s/%s' % (self.p, n, ev), g.sounds.get(ev)
            if ev == 'case' and not files and self.s.effects:
                self.snd.append('$alias %s %s/fx/case_%s' % (name, self.p, 'shell' if g.works in ('pump', 'break') else 'medium' if g.spin else 'small'))
                continue
            if isinstance(files, str) and files.startswith('doom:'):              # one of the game's own, by its SNDINFO name
                self.snd.append('$alias %s %s' % (name, files[5:]))
                continue
            own = 'cord' if ev == 'rack' and g.works == 'saw' else ev
            if not files and SOUNDS[own].startswith('kit:'):
                files = os.path.join(KIT, 'sounds', SOUNDS[own][4:] + '.wav')
            files = [files] if isinstance(files, str) else list(files or [])
            if not files:
                if SOUNDS[ev]:
                    self.snd.append('$alias %s %s' % (name, SOUNDS[ev]))
                self.fell_back.append((g.name, ev, SOUNDS[ev]))
                continue
            lumps = []
            for k, f in enumerate(files):
                if not os.path.exists(f):
                    raise SystemExit('%s: sound %s: no file %s' % (g.name, ev, f))
                lump = '%s%s%d' % (code, ev.upper(), k)
                dst = os.path.join(self.dir, 'sounds', '%s_%s%d%s' % (n, ev, k, os.path.splitext(f)[1].lower()))
                shutil.copy(f, dst)
                own = name + str(k) if len(files) > 1 else name
                lumps.append(own)
                self.snd.append('%s "%s"' % (own, os.path.relpath(dst, self.dir).replace(os.sep, '/')))
            if len(files) > 1:
                self.snd.append('$random %s { %s }' % (name, ' '.join(lumps)))
            if ev == 'fire':
                self.snd += ['$limit %s 0' % name, '$pitchset %s 0.96 1.04' % name]
            if ev in ('case', 'tick'):
                self.snd.append('$limit %s 5' % name)

    def fx(self):
        import json
        return json.load(open(os.path.join(self.s.effects, 'fx.json'))) if self.s.effects else dict(pictures={}, sounds={})

    def effects(self, w):
        """The pictures of kit/fx.zs as textures, its flipbooks, and its sounds: <gun>/<event> is that gun's bigger sound, the rest are fx/<name>."""
        F, SP, anim, guns = self.fx(), letters(self.s), [], {g.name.lower() for g in self.s.guns}
        self.early = dict(PrecacheTextures=[], PrecacheSounds=[])
        if not self.s.effects:
            return
        os.makedirs(os.path.join(self.dir, 'textures'), exist_ok=True)
        os.makedirs(os.path.join(self.dir, 'sounds', 'fx'), exist_ok=True)
        for code, (n, tics) in F['pictures'].items():
            nm = [SP + 'X%s%02d' % (code, i) for i in range(n)]
            self.early['PrecacheTextures'] += nm
            for i, x in enumerate(nm):
                shutil.copy(os.path.join(self.s.effects, '%s%02d.png' % (code, i)), os.path.join(self.dir, 'textures', x + '.png'))
            if tics:
                anim.append('texture %s\n' % nm[0] + ''.join('\tpic %s tics %d\n' % (x, tics) for x in nm))
        w('ANIMDEFS.txt', '\n'.join(anim))
        # the soft light once more as a sprite that sits on its middle: kit/fx.zs lays it on floors and walls
        g = open(os.path.join(self.s.effects, 'GW00.png'), 'rb').read()
        g = g[:33] + struct.pack('>I', 8) + (c := b'grAb' + struct.pack('>ii', 64, 64)) + struct.pack('>I', zlib.crc32(c)) + g[33:]
        open(os.path.join(self.dir, 'sprites', SP + 'GLA0.png'), 'wb').write(g)
        for name, files in F['sounds'].items():
            g, _, ev = name.partition('/')
            to = '%s/%s/x/%s' % (self.p, g, ev) if g in guns and name != 'plasma/hit' and name != 'bfg/boom' else '%s/fx/%s' % (self.p, name)
            for i, f in enumerate(files):
                shutil.copy(os.path.join(self.s.effects, f), os.path.join(self.dir, 'sounds', 'fx', f))
                self.snd.append('%s%s "sounds/fx/%s"' % (to, i if len(files) > 1 else '', f))
                self.early['PrecacheSounds'].append('%s%s' % (to, i if len(files) > 1 else ''))
            if len(files) > 1:
                self.snd.append('$random %s { %s }' % (to, ' '.join(to + str(i) for i in range(len(files)))))
            if ev == 'fire':
                self.snd += ['$limit %s 0' % to, '$pitchset %s 0.97 1.03' % to]
            elif name.startswith(('hit', 'whine', 'case')):
                self.snd += ['$limit %s 6' % to, '$pitchset %s 0.92 1.08' % to]

    def finish(self, out):
        P, p, SP = self.s.prefix, self.p, letters(self.s)
        w = lambda f, t: open(os.path.join(self.dir, f), 'w', newline='\n').write(t)
        names = [x.name for x in self.s.guns]
        stamp = lambda t: t.replace('@P@', P).replace('@p@', p).replace('@S@', SP).replace('@GUNS@', ', '.join('"%s_%s"' % (P, x) for x in names)).replace('@COUNT@', str(len(names))).replace('@PATH@', self.path).replace('@TEX@', self.ext).replace('@SUIT@', 'true' if self.sg else 'false').replace('@FX@', 'true' if self.s.effects else 'false').replace('@GLOW@', SP + 'GL' if self.s.effects else 'TNT1')
        files = [(f, open(os.path.join(KIT, f)).read()) for f in ('menu.zs', 'hand.zs', 'gun.zs', 'tricks.zs', 'melee.zs', 'extras.zs', 'bullets.zs', 'fx.zs')] + self.zs
        for f, t in files:
            w('zscript/%s_%s' % (p, f), stamp(t))
        w('zscript.txt', 'version "4.14"\n' + ''.join('#include "zscript/%s_%s"\n' % (p, f) for f, _ in files))
        w('MODELDEF.txt', '\n'.join(self.md))
        if self.s.materials == 'worn':
            from . import patina
            os.makedirs(os.path.join(self.dir, 'shaders'), exist_ok=True)
            shutil.copy(os.path.join(KIT, 'finish.fp'), os.path.join(self.dir, 'shaders', p + '_finish.fp'))
            patina.micro(os.path.join(self.M, 'micro.jpg'))
        tracer_picture(os.path.join(self.dir, 'graphics', self.p, 'tracer.png'))
        if any(self.gl):
            w('GLDEFS.txt', '// Written by forge2/gun.py: do not edit.\n' + '\n'.join(x for x in self.gl if x))
        self.effects(w)
        w('SNDINFO.txt', '\n'.join(self.snd) + '\n')
        # the guns' pictures are loaded with the map, not the first time one is drawn (that would be a hitch in the headset)
        load = ['%s_%s' % (P, x.name) for x in self.s.guns] + ['%s_%sMag' % (P, x.name) for x in self.s.guns if x.loading == 'magazine'] + ['%s_%sCasing' % (P, x.name) for x in self.s.guns if x.port] + [P + '_FreeHand']
        w('MAPINFO.txt', 'GameInfo\n{\n\tAddEventHandlers = "%s_Game"\n\tPrecacheClasses = %s\n%s}\n' % (P, ', '.join('"%s"' % x for x in load),
                                                ''.join('\t%s = %s\n' % (k, ', '.join('"%s"' % x for x in v)) for k, v in self.early.items() if v)))      # and what a shot looks and sounds like: loaded with the map, not at the first shot
        cv, mn, tips = settings(self.s)
        w('CVARINFO.txt', cv)
        w('MENUDEF.txt', mn)
        w('LANGUAGE.txt', tips)
        if self.sg:                                           # what RSQ Avatar asks of a set (its docs/FOR_WEAPON_SETS.md): the wrists of the hands drawn here
            w('RSQAVHND.txt', '// where the wrist of the hand on each gun is, for RSQ Avatar: cm, x along the aim, y left, z up, a right hand\n' +
              ''.join('%s %s %.2f %.2f %.2f\n' % (c, h, *v) for c, h, v in self.wrists))
        suit = ('The armoured hands (models/rsqav/%s_*.md3) are the body\'s in RSQ Avatar: id Software\'s Doom Slayer in Praetor armour, a Source player model whose\n'
                'folder names its porter as pechenko_121. They are posed here, and drawn only with RSQ Avatar loaded, in that pack\'s own skin.\n' % self.p) if self.sg else ''
        w('CREDITS.txt', '%s\n\n%s\n\nMade with Forge 2. The gloved hands are RS Avatar\'s FBX hand, posed and painted by it. The reload is the RSQ sets\'.\n%s' % (self.s.title, self.s.credits.strip(), suit))
        for spr in sorted(self.used):
            for l in 'ABCDEFGH' if spr[-1] in 'UVWMN' or spr[2:] == 'XG' else 'ABCD':
                open(os.path.join(self.dir, 'sprites', spr + l + '0.png'), 'wb').write(pack.blank())
        pack.zip_up(self.dir, out)


def look(g, surf, work, path):
    """Four views with the hands on: the eye, both sides, and close on the grip."""
    from PIL import Image
    from . import mesh, view
    T = lambda f: np.asarray(Image.open(os.path.join(work, f)).convert('RGB'))
    tex = T('gun.png')
    ms = [(v, t[:, ::-1], uv, tex, None) for k, (v, n, uv, t) in surf.items() if k not in ('shell', 'stand')]
    for h in ('main', 'support', 'slide'):
        if h in g.grips:
            ms += [(V, F, U, T('hand_%s.png' % h if n == 'hand' else 'cuff.png'), None) for n, V, F, U in mesh.read_md3(os.path.join(work, 'hand_%s.md3' % h))]
    a = np.vstack([m[0] for m in ms])
    lo, hi = a.min(0), a.max(0)
    c, L = (lo + hi) / 2, max(hi[0] - lo[0], 1.5 * (hi[2] - lo[2]))
    m = np.array(g.grips['main'].at, float)
    d = L * .56 / math.tan(math.radians(16)) / 1.25
    S = [(m + (-46, 18, 38), c + (L * .1, 0, 0), 44), (c + (0, d, L * .08), c, 32), (c + (0, -d, L * .08), c, 32), (m + (2, 40, 2), m + (3, 0, 3), 34)]
    W = Image.new('RGB', (2000, 1600))
    for i, (e, l, f) in enumerate(S):
        W.paste(view.draw(ms, np.array(e, float), np.array(l, float), (1000, 800), f), (i % 2 * 1000, i // 2 * 800))
    W.save(path)
    from .keep import keep
    keep(path)


def load_design(path):
    path = os.path.abspath(path)
    sys.path.insert(0, os.path.dirname(path))
    spec = importlib.util.spec_from_file_location(os.path.splitext(os.path.basename(path))[0], path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    if hasattr(m, 'SET'):
        return m.SET
    return Set(title=m.GUN.tag + ' Test', prefix='VDT' + m.GUN.name[0].upper(), guns=[m.GUN])      # one gun of a set, by itself


def problems(s):
    """What is wrong with a design, in words, before any work is done."""
    out = []
    if s.letters and not (len(s.letters) == 2 and s.letters.isalnum()):
        out.append('letters must be two capitals or digits, yours are %r' % s.letters)
    if not (len(s.prefix) == 4 and s.prefix.isalnum() and s.prefix.isupper()):
        out.append('prefix must be four capitals or digits, yours is %r' % s.prefix)
    if len(s.guns) > 10:
        out.append('ten guns a set at most')
    for g in s.guns:
        bad = lambda t: out.append('%s: %s' % (g.name, t))
        if not g.name.isalpha():
            bad('its name must be one word of letters')
        if 'main' not in g.grips:
            bad('no main grip')
        if g.loading == 'belt' and g.works == 'pump':
            bad('a pump needs something to feed: loading shells or magazine')
        if g.loading != 'belt':
            for k in ('well', 'mag_top', 'mag_bottom'):
                if getattr(g, k) is None:
                    bad('loading %s needs %s' % (g.loading, k))
            if 'mag' not in g.grips:
                bad('no mag grip: the hand has nothing to load it with')
        if g.rack and g.knob is None:
            bad('the charge part moves (rack) but knob does not say where a hand takes it')
        if g.works == 'break' and not g.hinge:
            bad('works break needs hinge')
        if g.works in ('slide', 'pump', 'break') and not g.rack:
            bad('works %s needs rack, how far it goes' % g.works)
        if g.modes == 'selector' and not g.selector:
            bad('modes selector needs selector, its pivot and degrees')
        if g.glass and not g.sight:
            bad('glass needs sight, its middle')
    return out


def make(design, out, draft=False, only=None, test=True, materials=None):
    from . import gamehand, hand as handmod
    s = load_design(design)
    if materials is not None:
        s.materials = materials
    if only:
        s.guns = [g for g in s.guns if g.name.lower() == only.lower()] or sys.exit('no gun called ' + only)
    bad = problems(s)
    if bad:
        raise SystemExit('The design is not whole:\n  ' + '\n  '.join(bad))
    os.makedirs(out, exist_ok=True)
    work = os.path.join(out, 'work')
    os.makedirs(work, exist_ok=True)
    gh = gamehand.GameHand(handmod.Hand(handmod.SKELETON).lengthen(s.fingers), style=s.hands)
    from . import suit
    sg = suit.SuitGame(suit.SuitHand(suit.FILE)) if suit.FILE and os.path.exists(suit.FILE) else None
    pk = Pk3(s, os.path.join(out, 'pk3'), work, gh, draft, sg)
    s.avatar = sg is not None
    pk.suit_hold = None if sg is None else sg.hand.hold()
    report = {}
    for i, g in enumerate(s.guns):
        print(g.tag, flush=True)
        d = os.path.join(work, g.name.lower())
        os.makedirs(d, exist_ok=True)
        solids, surf = model(g, d, draft, 'worn' if s.materials == 'worn' else 'keep' if s.materials else False)
        for p in ('body',) + (('mag',) if g.loading == 'magazine' else ('shell',) if g.loading == 'shells' else ()) + (('charge',) if g.rack else ()):
            if p not in surf:
                raise SystemExit('%s: build() made no part called %s (it made %s)' % (g.name, p, ', '.join(surf)))
        st = seats(g, solids, d, gh)
        hands(g, solids, st, d, gh, draft)
        ss = None
        if sg and g.works != 'fist':
            os.makedirs(os.path.join(d, 'suit'), exist_ok=True)
            print('   and the avatar\'s own hands:', flush=True)
            ss = seats(g, solids, os.path.join(d, 'suit'), sg)
        pk.gun(i, g, surf, st, d, ss)
        if g.name == s.icon or (i == 0 and not s.icon):
            from PIL import Image
            menu_icon(surf, np.asarray(Image.open(os.path.join(d, 'gun.png')).convert('RGB')), os.path.join(out, 'pk3', 'graphics', 'rstip', s.prefix.lower() + '.png'))
        look(g, surf, d, os.path.join(out, 'look_%s.png' % g.name.lower()))
        report[g.name] = dict(triangles=sum(len(v[3]) for v in surf.values()), hands={k: v[3] for k, v in st.items()})
    pk.free_hands()
    pk.one_hand()
    pk3 = os.path.join(out, s.title.replace(' ', '_') + '.pk3')
    pk.finish(pk3)
    pickle.dump(dict(set=[(g.name, {k: v for k, v in vars(g).items() if k not in ('build', 'grips')}) for g in s.guns], prefix=s.prefix, title=s.title, pk3=pk3, fits=pk.fits,
                     report=report, fell_back=pk.fell_back, loud={g.name: [k.split('/')[1] for k in pk.fx()['sounds'] if k.split('/')[0] == g.name.lower() and k not in ('plasma/hit', 'bfg/boom')] for g in s.guns} if s.effects else {}), open(os.path.join(work, 'made.pkl'), 'wb'))
    print('%s  %d KB' % (pk3, os.path.getsize(pk3) // 1024))
    for n, ev, to in pk.fell_back:
        print('   %s has no %s sound of its own: %s' % (n, ev, 'Doom\'s ' + to if to else 'silent'))
    if draft or not test:
        print('NOT CHECKED. python -m forge2.check %s' % out)
        return 0
    return subprocess.call([sys.executable, '-m', 'forge2.check', out], cwd=os.path.dirname(HERE))


if __name__ == '__main__':
    a = argparse.ArgumentParser(prog='python -m forge2.gun')
    a.add_argument('design')
    a.add_argument('-o', '--out', required=True)
    a.add_argument('--draft', action='store_true')
    a.add_argument('--no-check', action='store_true')
    a.add_argument('--only')
    a.add_argument('--materials', choices=('worn', 'shine', 'specular', 'pbr'), help='the finish, whatever the design says: docs/MATERIALS.md')
    a = a.parse_args()
    sys.exit(make(a.design, os.path.abspath(a.out), a.draft, a.only, not a.no_check, a.materials))
