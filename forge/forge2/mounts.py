"""Things that go on guns: scopes, lights, quieter barrels, bigger magazines, blades, second barrels, charms.

A gun says where it can take something and how big a thing:

    Gun(..., mounts=dict(muzzle=Mount(at=(41, 0, 0), size=2), top=Mount(at=(6, 0, 3.1)), magazine=Mount(at=(9, 0, -14), on='mag')))

An attachment is a small piece of its own, made the way a gun is (build=, or forged=), standing on (0, 0, 0): x ahead, y left, z up. Where it
is on the gun is the gun's business; what it does is one line of numbers:

    Attachment('RedDot', 'Red Dot', place='top', build=red_dot, does=dict(sight=(0, 0, 2.6)))

Set(attachments=[...]) puts them in the set. A Set with attachments and no guns is a PACK OF ATTACHMENTS, a pk3 of its own, and fits every gun
any set of Forge 2's has, from any mod. The rules (docs/WEAPON_RULES.md, 4): the places and what they do are the same everywhere; what an
attachment LOOKS like belongs to its own mod and is never used for another.
"""
from dataclasses import dataclass, field

import numpy as np

# where, and which way the thing stands on its own (0, 0, 0)
PLACES = dict(muzzle='on the end of the barrel: (0, 0, 0) is the middle of the bore, and it goes on ahead (+x)',
              top='on a rail on top: it stands on z = 0',
              under='under the barrel: its top is z = 0 and it hangs down',
              side='on the left side, where the free hand is: its foot is y = 0 and it stands out to +y',
              stock='behind: its front is x = 0 and it goes back',
              magazine='under the magazine, or round it: (0, 0, 0) is the middle of the magazine\'s floor',
              charm='hung from a ring: its top is (0, 0, 0)')
ORDER = tuple(PLACES)
ON = dict(body=0, charge=1, mag=2)
SOUNDS = dict(on=1, off=1, screw_on=1, screw_off=1, quiet=5, launch=1, stab=2, dry=1)      # how many of each there are (kit/sounds/parts, from RS_CombatFX); no stand-ins from the game
DOES = dict(sight='(x, y, z) from its foot: what the eye lines up; the shot is zeroed to it', quiet='0 to 1: how much of the sound and the flash it eats',
            spread='times the gun\'s spread', kick='times its recoil', hurt='times its damage', more='rounds more in the magazine', long='cm it puts on the barrel (muzzle)',
            light='1: a lamp', laser='1: a dot where the shot will land', blade='damage of a stab', fires='an actor class: alt fire shoots it',
            ammo='and this is what it takes', use='how many', wait='tics between')


@dataclass
class Mount:
    at: tuple                       # in the gun's own space, cm
    size: int = 2                   # the biggest thing that goes there: 1 for a pistol's, 2 for a long gun's, 3 for what only a big gun carries
    on: str = 'body'                # what it moves with: body | charge (the slide, or barrels that break) | mag


@dataclass
class Attachment:
    name: str                       # one word, letters: RedDot
    tag: str                        # what the player reads
    place: str
    build: object = None            # build(shop): fills a smooth.Shop, as a gun's does. Its one part is called body
    does: dict = field(default_factory=dict)        # DOES, above
    size: int = 1
    sounds: dict = field(default_factory=dict)      # its own: {on, off, quiet, launch, stab, dry: a file or [files]}. What it has not got comes from kit/sounds/parts
    alive: str = ''                 # its glow moves: pulse | flow | crawl, as a gun's
    glass: dict = None              # a lit pane, as a gun's sight has: dict(at=(x, y, z), half=, tall=, colour=)
    scope: dict = None              # a glass to look through: dict(at=its middle, half=how wide, power=3, colour=of the cross): kit/scope.zs. Leave the tube open behind it
    forged: str = ''                # or a folder of forge2/forged's
    wears: dict = field(default_factory=dict)
    develop: tuple = (1.0, 1.2, 1.2)
    art: str = ''
    likeness: float = 1.0
    picture: int = 1024
    works: str = 'part'             # (gun.model's: what kind of history it has had)
    life: dict = field(default_factory=dict)
    tube: dict = None               # (and what a forged gun may have and an attachment has not)
    marks: list = field(default_factory=list)
    hot: list = field(default_factory=list)
    lit: list = field(default_factory=list)
    safety: tuple = None
    levers: dict = None
    loading: str = ''
    most: int = 3                   # and the biggest gun it goes on: 1, a pistol's own


def problems(s):
    out = []
    names = [a.name for a in s.attachments]
    for a in s.attachments:
        bad = lambda t: out.append('attachment %s: %s' % (a.name, t))
        if not a.name.isalpha():
            bad('its name must be one word of letters')
        if names.count(a.name) > 1 or a.name in [g.name for g in s.guns]:
            bad('something else has that name')
        if a.place not in PLACES:
            bad('place must be one of ' + ', '.join(PLACES))
        if not a.build and not a.forged:
            bad('it has neither build= nor forged=')
        for k in a.does:
            if k not in DOES:
                bad('does %r: what it may do is %s' % (k, ', '.join(DOES)))
        for ev in a.sounds:
            if ev not in SOUNDS:
                bad('sound %r: it may have %s' % (ev, ', '.join(SOUNDS)))
        if a.size not in (1, 2, 3):
            bad('size is 1, 2 or 3')
    if len(s.attachments) > 72:
        out.append('72 attachments a set at most')
    for g in s.guns:
        bad = lambda t: out.append('%s: %s' % (g.name, t))
        for k, m in g.mounts.items():
            if k not in PLACES:
                bad('mount %r: the places are %s' % (k, ', '.join(PLACES)))
            if m.on not in ON:
                bad('mount %s: on is one of %s' % (k, ', '.join(ON)))
            elif m.on == 'charge' and not g.rack:
                bad('mount %s is on the charge part, and this gun has none' % k)
        if g.works == 'break' and any(a.does.get('fires') and fits(g, a) for a in s.attachments):
            bad('alt fire opens a gun that breaks, so it cannot also shoot a second barrel')
        if g.mounts and g.works in ('saw', 'fist'):
            bad('mounts on a %s are not built yet' % g.works)
    return out


def fits(g, a):
    m = g.mounts.get(a.place)
    return bool(m) and a.size <= m.size <= a.most


def about(a, look, prefix, cam=''):
    """The one line a gun is told about it (kit/items.zs)."""
    out = ['place=%d' % ORDER.index(a.place), 'size=%d' % a.size, 'most=%d' % a.most, 'look=%s' % look, 'tag=%s' % a.tag.replace(';', ',').replace('"', "'")]
    for k, v in a.does.items():
        out.append('%s=%s' % (k, ' '.join('%.3f' % x for x in v) if isinstance(v, (tuple, list)) else v if isinstance(v, str) else '%g' % float(v)))
    if a.scope:
        out += ['scope=%s' % ' '.join('%.3f' % x for x in a.scope['at']), 'glass=%.3f' % a.scope.get('half', 1.0), 'power=%d' % a.scope.get('power', 3), 'cam=%s' % cam]
    out += ['s_%s=%s' % (ev, heard(prefix, a, ev)) for ev in a.sounds]
    return ';'.join(out + ['lens=1'] * bool(a.glass or a.scope))


def heard(prefix, a, ev):
    return '%s/parts/%s/%s' % (prefix, a.name.lower(), ev)


# ---------------------------------------------------------------------------------------------------- does it really go there?
def skin(v, n, t, count, seed=1):
    """Points spread evenly over a surface, which way each faces, and how much surface it stands for."""
    a, b, c = (v[t[:, i]] for i in range(3))
    q = np.cross(b - a, c - a) / 2
    s = np.linalg.norm(q, axis=1)
    q[np.einsum('ij,ij->i', q, n[t].sum(1)) < 0] *= -1
    r = np.random.default_rng(seed)
    k = r.choice(len(t), count, p=s / s.sum())
    u, w = r.random((2, count))
    f = u + w > 1
    u[f], w[f] = 1 - u[f], 1 - w[f]
    return a[k] + (b[k] - a[k]) * u[:, None] + (c[k] - a[k]) * w[:, None], q[k] / np.maximum(s[k], 1e-12)[:, None], s.sum() / count


def inside(p, S):
    """How many times round each point the surface goes: 1 and more is inside, whatever solids it is made of."""
    q, n, a = S
    out = np.empty(len(p))
    for i in range(0, len(p), 400):
        d = q[None] - p[i:i + 400, None]
        r = np.linalg.norm(d, axis=2)
        out[i:i + 400] = (np.einsum('ijk,jk->ij', d, n) / np.maximum(r, .12) ** 3).sum(1) * a / (4 * np.pi)
    return out


def judge(g, a, surf, mine, hands=()):
    """Is this attachment, on this gun, a thing somebody could have put there? [(ok, what it is about)]"""
    from scipy.spatial import cKDTree
    m, out = g.mounts[a.place], []
    at = np.array(m.at, float)
    host = {k: v for k, v in surf.items() if k not in ('shell', 'stand', 'held')}
    base = {'body': 'body', 'charge': 'charge', 'mag': 'mag'}[m.on]
    v, n, _, t = host[base]
    P = skin(v, n, t, 24000)
    d = cKDTree(P[0]).query(at)[0]
    if a.place != 'muzzle':
        out.append((d < .5, '%s stands on the gun (%.1f mm from it)' % (a.place, d * 10)))
    else:
        nose = max(q[0][:, 0].max() for q in host.values())
        out.append((abs(at[0] - nose) < 1.0 and np.hypot(*(at - np.array(g.muzzle, float))[1:]) < .1, 'muzzle is the end of the barrel, on the bore (%.1f cm from the end)' % abs(at[0] - nose)))
    mv, mn, mt = np.vstack([x[0] for x in mine.values()]), np.vstack([x[1] for x in mine.values()]), []
    k = 0
    for x in mine.values():
        mt.append(x[3] + k)
        k += len(x[0])
    M = skin(mv, mn, np.vstack(mt), 1500, 2)[0] + at
    far = M[np.linalg.norm(M - at, axis=1) > 1.2]
    far = far if len(far) else M
    if a.place != 'magazine':                                 # (a bigger magazine goes round the old one)
        sunk = max((inside(far, skin(*(q[i] for i in (0, 1, 3)), 12000)) > .5).mean() for q in host.values())
        out.append((sunk < (.35 if a.place == 'stock' else .20), 'it is on the gun and not in it (%d%% of it sunk)' % round(sunk * 100)))
    for name, h in hands:
        if name == 'mag' and a.place != 'magazine':
            continue
        hit = (inside(M, h) > .5).mean()
        out.append((hit < .02, 'the %s hand has room (%d%% of it in the hand)' % (name, round(hit * 100))))
    if a.does.get('sight'):
        e = at + np.array(a.does['sight'], float)
        A = np.vstack([skin(*(q[i] for i in (0, 1, 3)), 24000)[0] for q in host.values()])
        off = np.hypot(A[:, 1] - e[1], A[:, 2] - e[2])
        out.append(((off < .25).sum() == 0, 'nothing of the gun stands in the line of sight'))
    return out
