"""Plain stand-ins for things a hand holds that are not guns, to prove forge2.hold:  python -m forge2.hold <out> examples/standins.py

THESE SIZES ARE TEST VALUES, not the look or size of anything in a game. Centimetres; z is up.
The first five are the ones the VRealms handoff asks for. The candle is an extra, to prove the plain wrap on something a
hand can get round (the lamp's body is 12 cm across: no thumb goes round that).
"""
import numpy as np

from forge2.contract import Dial, Hinge, Hold, Slide, Weapon, Work
from forge2.grid import CELL, Grid

BRASS, BRASS_DARK, GLASS, WIRE = (196, 156, 70), (128, 98, 44), (214, 204, 150), (70, 72, 78)
LEATHER, LEATHER_DARK, PAGE = (112, 44, 38), (72, 26, 24), (226, 214, 184)
IRON, IRON_DARK = (120, 124, 132), (78, 82, 90)
CARD, CARD_DARK, STRIKE = (196, 60, 48), (120, 92, 60), (60, 44, 36)
STONE, STONE_LIGHT = (96, 132, 170), (150, 186, 214)
WAX, WAX_DARK, WICK = (232, 222, 190), (190, 178, 140), (40, 36, 32)


def lamp():
    """12 cm cylinder, 25 cm tall, a 3 mm wire handle arched 8 cm above it."""
    g = Grid('lamp', (-7.5, 7.5, -7.5, 7.5, -1, 35))
    X, Y, Z = np.ix_(*g.centres())
    r2 = X ** 2 + Y ** 2
    body = (r2 < 36) & (Z > 0) & (Z < 25)
    g.put('body', body, GLASS)
    g.put('body', body & ((Z < 5) | (Z > 21)), BRASS)
    g.put('body', body & ((np.abs(Z - 5) < 0.3) | (np.abs(Z - 21) < 0.3)), BRASS_DARK)
    wire = np.zeros(g.part.shape, bool)
    for t in np.linspace(0, np.pi, 4000):                      # the arch, in the x z plane: every cell the wire passes through
        c = np.array([5.8 * np.cos(t), 0.0, 25 + 8 * np.sin(t)])
        i = np.floor(c / CELL).astype(int) - g.lo
        wire[i[0], i[1], i[2]] = True
        wire |= (X - c[0]) ** 2 + (Y - c[1]) ** 2 + (Z - c[2]) ** 2 < 0.15 ** 2
    g.put('bail', wire & ~body, WIRE)
    return Weapon('lamp', 'prop', g, holds=dict(
        bail=Hold('bail', at=(0, 0, 33), axis=(1, 0, 0), out=(0, 0, -1), part='bail'),
        body=Hold('wrap', at=(0, 0, 12.5), axis=(0, 0, 1), out=(1, 0, 0), part='body', other='body_left'),
        body_left=Hold('wrap', at=(0, 0, 12.5), axis=(0, 0, 1), out=(1, 0, 0), part='body', hand='L', other='body')))


def book():
    """15 x 22 x 4 cm. The front cover faces -y: a reader there has the spine (x = 0) on the left."""
    g = Grid('book', (-1, 16, -3, 3, -1, 23))
    X, Y, Z = np.ix_(*g.centres())
    block = (X > 0) & (X < 15) & (np.abs(Y) < 2) & (Z > 0) & (Z < 22)
    g.put('book', block, PAGE)
    cover = block & ((np.abs(Y) > 1.7) | (X < 0.5))
    g.put('book', cover, LEATHER)
    g.put('book', cover & (X < 0.5) & ((np.abs(Z - 4) < 0.4) | (np.abs(Z - 18) < 0.4)), LEATHER_DARK)
    return Weapon('book', 'prop', g, holds=dict(
        edge=Hold('edge', at=(15, 0, 11), axis=(0, -1, 0), out=(-1, 0, 0), other='spine'),
        spine=Hold('edge', at=(0, 0, 11), axis=(0, -1, 0), out=(1, 0, 0), hand='L', other='edge', slip=(-6.0, 6.0))))


def key():
    """A 7 cm rod, 4 mm thick, with a 2.5 cm flat ring at the end."""
    g = Grid('key', (-2.5, 9.5, -1.5, 1.5, -2.5, 2.5))
    X, Y, Z = np.ix_(*g.centres())
    flat = np.abs(Y) < CELL                                     # two cells: 3.4 mm
    ring = flat & (X ** 2 + Z ** 2 < 1.25 ** 2) & (X ** 2 + Z ** 2 > 0.5 ** 2)
    g.put('key', (X > 1.0) & (X < 8.25) & (np.abs(Y) < CELL) & (np.abs(Z) < CELL), IRON)     # 2 x 2 cells: 3.4 mm
    g.put('key', ring, IRON)
    g.put('key', flat & (X > 6.6) & (X < 8.0) & (Z < 0) & (Z > -1.0) & ((X < 7.0) | (X > 7.5)), IRON_DARK)
    return Weapon('key', 'prop', g, holds=dict(
        pinch=Hold('pinch', at=(-0.875, 0, 0), axis=(0, 1, 0), out=(-1, 0, 0))))


def matchbox():
    """5 x 3.5 x 1.5 cm, lying flat. (Its tray comes with the moving parts.)"""
    g = Grid('matchbox', (-3.5, 3.5, -2.75, 2.75, -1, 2.5))
    X, Y, Z = np.ix_(*g.centres())
    box = (np.abs(X) < 2.5) & (np.abs(Y) < 1.75) & (Z > 0) & (Z < 1.5)
    g.put('box', box, CARD)
    g.put('box', box & (np.abs(Y) > 1.55), STRIKE)
    g.put('box', box & (np.abs(X) > 2.3), CARD_DARK)
    return Weapon('matchbox', 'prop', g, holds=dict(
        palm=Hold('palm', at=(0, 0, 0.75), axis=(0, 0, 1), out=(1, 0, 0))))


def orb():
    """A 7 cm ball."""
    g = Grid('orb', (-4.5, 4.5, -4.5, 4.5, -4.5, 4.5))
    X, Y, Z = np.ix_(*g.centres())
    ball = X ** 2 + Y ** 2 + Z ** 2 < 3.5 ** 2
    g.put('orb', ball, STONE)
    g.put('orb', ball & (np.abs(Z + 0.4 * X) < 0.35), STONE_LIGHT)
    return Weapon('orb', 'prop', g, holds=dict(
        palm=Hold('palm', at=(0, 0, 0), axis=(0, 0, 1), out=(1, 0, 0))))


def candle():
    """An extra: 2.6 cm across, 18 cm tall."""
    g = Grid('candle', (-2.5, 2.5, -2.5, 2.5, -1, 20))
    X, Y, Z = np.ix_(*g.centres())
    rod = (X ** 2 + Y ** 2 < 1.3 ** 2) & (Z > 0) & (Z < 18)
    g.put('candle', rod, WAX)
    g.put('candle', rod & (np.floor(Z / 1.5) % 6 == 0) & (X ** 2 + Y ** 2 > 1.0), WAX_DARK)
    g.put('candle', (X ** 2 + Y ** 2 < 0.2 ** 2) & (Z >= 18) & (Z < 19), WICK)
    return Weapon('candle', 'prop', g, holds=dict(
        wrap=Hold('wrap', at=(0, 0, 6), axis=(0, 0, 1), out=(1, 0, 0))))


# ---- the same three things with the parts a finger works. Kept apart from the plain ones above, which the live solver's
# ---- 1,000 test vectors are made on.
def lamp_wick():
    """The lamp with a wick wheel: an 18 mm wheel on a stem out of its side, turned between thumb and finger."""
    w = lamp()
    g = Grid('lamp_wick', (-7.5, 12.5, -7.5, 7.5, -1, 35))
    old = w.grid
    g.names = list(old.names)
    off = old.lo - g.lo
    g.part[off[0]:off[0] + old.part.shape[0], off[1]:off[1] + old.part.shape[1], off[2]:off[2] + old.part.shape[2]] = old.part
    g.rgb[off[0]:off[0] + old.part.shape[0], off[1]:off[1] + old.part.shape[1], off[2]:off[2] + old.part.shape[2]] = old.rgb
    X, Y, Z = np.ix_(*g.centres())
    r2 = Y ** 2 + (Z - 22.5) ** 2
    g.put('body', (X > 5.5) & (X < 9.0) & (r2 < 0.3 ** 2 + 1e-6), BRASS_DARK, keep=True)          # the stem
    wheel = (X > 9.0) & (X < 9.52) & (r2 < 0.9 ** 2)
    g.put('wheel', wheel, BRASS)
    g.put('wheel', wheel & (np.floor(np.degrees(np.arctan2(Z - 22.5, Y)) / 15) % 2 == 0) & (r2 > 0.6 ** 2), BRASS_DARK)
    return Weapon('lamp_wick', 'prop', g,
                  moves=dict(wheel=Dial(axis=(1, 0, 0), pivot=(9.26, 0, 22.5), stops=12, degrees=60)),
                  holds=dict(wheel=Hold('pinch', at=(9.26, 0, 22.5), axis=(0, 1, 0), out=(1, 0, 0), part='wheel')),
                  works=dict(wick=Work('wheel', 'wheel', fingers=('thumb', 'index'), ride=True)))


def book_open():
    """The book as two covers on one hinge line (along z at x = 0, where the pages meet), lying open flat: each half
    15 x 22 x 2 cm, its pages toward -y. Each cover closes 70 degrees toward the reader, which leaves the book open 40; a
    hand rides each fore-edge, thumb on the pages. (Shut, there is no room for thumbs between the pages: a shut book is
    held as the plain book above is.)"""
    g = Grid('book_open', (-17, 17, -17, 3, -1, 23))
    X, Y, Z = np.ix_(*g.centres())
    for name, half in (('left', (X > -15) & (X < 0)), ('right', (X > 0) & (X < 15))):
        m = half & (Y > -2) & (Y < 0) & (Z > 0) & (Z < 22)
        g.put(name, m, PAGE)
        g.put(name, m & (Y > -0.35), LEATHER)
    return Weapon('book_open', 'prop', g,
                  moves=dict(left=Hinge((0, 0, 1), 70.0, (0, -2, 0)), right=Hinge((0, 0, -1), 70.0, (0, -2, 0))),
                  holds=dict(right=Hold('edge', at=(15, -1, 11), axis=(0, -1, 0), out=(-1, 0, 0), part='right'),
                             left=Hold('edge', at=(-15, -1, 11), axis=(0, -1, 0), out=(1, 0, 0), part='left', hand='L')),
                  works=dict(right=Work('right', 'right', fingers=('thumb', 'index', 'middle', 'ring', 'pinky'), ride=True),
                             left=Work('left', 'left', fingers=('thumb', 'index', 'middle', 'ring', 'pinky'), ride=True)))


def matchbox_tray():
    """The matchbox with its tray: the tray slides 3 cm out of the sleeve toward -x. The thumb of the hand that holds the sleeve
    pushes its +x end for the first 12 mm, which is as far as a thumb goes into a matchbox; the other hand takes the end that
    has come out and draws it the rest of the way."""
    g = Grid('matchbox_tray', (-6.5, 3.5, -2.75, 2.75, -1, 2.5))
    X, Y, Z = np.ix_(*g.centres())
    box = (np.abs(X) < 2.5) & (np.abs(Y) < 1.75) & (Z > 0) & (Z < 1.5)
    tray = (np.abs(X) < 2.5) & (np.abs(Y) < 1.75 - CELL) & (Z > CELL) & (Z < 1.5 - CELL)
    g.put('sleeve', box & ~tray, CARD)
    g.put('sleeve', box & ~tray & (np.abs(Y) > 1.55), STRIKE)
    g.put('tray', tray, CARD_DARK)
    return Weapon('matchbox_tray', 'prop', g,
                  moves=dict(tray=Slide((-1, 0, 0), 3.0)),
                  holds=dict(fist=Hold('wrap', at=(0, 0, 0.75), axis=(1, 0, 0), out=(0, 1, 0), slip=(2.5, 4.5)),
                             # the other hand takes the end of the tray once the thumb has pushed it 12 mm out (where it is then)
                             pull=Hold('pinch', at=(-3.3, 0, 0.75), axis=(0, 0, 1), out=(-1, 0, 0), hand='L', part='tray', other='fist')),
                  works=dict(push=Work('tray', 'fist', fingers=('thumb',), ride=False, share=(0.0, 0.4)),
                             pull=Work('tray', 'pull', fingers=('thumb', 'index'), ride=True, share=(0.4, 1.0))))


def build():
    return [lamp(), book(), key(), matchbox(), orb(), candle(), lamp_wick(), book_open(), matchbox_tray()]
