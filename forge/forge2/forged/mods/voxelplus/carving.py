"""VoxelPlus' marks: pixels. Every one is a drawing on squared paper, filled in with the end of a match. Drawn new; docs/mods/voxelplus/KIT.md says which picture each came from."""
import math

import cv2
import numpy as np

from .parts import SMALL, words

W = 3.52
BRASS, WHITE, RED, GREEN, BLACK, ORANGE = (.62, .39, .10), (.70, .70, .69), (.55, .016, .012), (.030, .55, .030), (.014, .014, .016), (.80, .27, .012)


def pixels(b, rows, c=(0, 0), size=None, into='raised', ink='#', gap=.07, uneven=0.0, seed=1):
    """rows: a drawing, one letter a square. ink: which letters go into this layer. size: a square's side, or it fills the board. gap: the groove between squares, in squares."""
    h, w = len(rows), max(len(r) for r in rows)
    s = size or W / max(h, w)
    rng = np.random.default_rng(seed)
    a = np.zeros((b.h, b.w), np.float32)
    k = lambda q: int(round(q * b.k))
    for r, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in ink:
                x, z = c[0] + (i - w / 2) * s + s * gap / 2, c[1] + (h / 2 - r - 1) * s + s * gap / 2
                x0, z0, n = k(x - b.x0), k(z - b.z0), k(s * (1 - gap))
                a[max(0, z0):max(0, z0 + n), max(0, x0):max(0, x0 + n)] = 1 - uneven * rng.random()
    b.put(into, a)
    if into == 'raised':
        b.put('ground', np.clip(cv2.dilate((a > 0).astype(np.float32), np.ones((k(s * .55),) * 2)) - (a > 0), 0, 1) * .85)
    return s


SKULL = ['...#######...', '..#########..', '.###########.', '.###########.', '.#...###...#.', '.#.X.###.X.#.', '.#...#.#...#.', '.####...####.', '..#########..', '...#.#.#.#...', '...#######...', '...#.#.#.#...']
TREFOIL = ['...#......#...', '..###....###..', '.#####..#####.', '.#####..#####.', '######..######', '#####....#####', '......##......', '......##......', '.....#..#.....', '.....####.....', '....######....', '...########...', '...########...', '.....####.....']
BOOT = ['...#####...', '..#######..', '.#..###..#.', '.#########.', '.##.###.##.', '.#########.', '.#..###..#.', '..#######..', '..#.###.#..', '...#####...', '...........', '...#####...', '..#######..', '..#..#..#..', '..#######..', '...#####...']
SHELL = ['.###.', '#####', '#####', '#####', '#####', '#####', '#####', 'XXXXX', 'XXXXX', 'XXXXX']
FLAME = ['.....#......', '.....##.....', '..#..###....', '..##.####...', '.###.#####..', '.####XX####.', '####XXXX###.', '###XXX.XX###', '###XX...X###', '.##XX...XX#.', '.###XX.XX##.', '..#########.']
CROSS = ['...####...', '...####...', '...####...', '##########', '##########', '##########', '##########', '...####...', '...####...', '...####...']
CARD = ['.#########..', '.#X#X#X#X#..', '.#X#X#X#X#..', '.#########..', '.##########.', '.#......###.', '.#.XXXX.###.', '.#.X..X.##..', '.#.XXXX.##..', '.#......##..', '.#########..', '.#.##.##.#..', '.#########..']


def aim(b, c=(0, 0), into='inlay'):
    """A cross to shoot through, on a grid with an even number of squares so the middle is a place and not a square."""
    n = 16
    R = [['.'] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            x, z = i - 7.5, j - 7.5
            q = math.hypot(x, z)
            if 6.4 < q < 7.7 and min(abs(x), abs(z)) > 1.6 or (min(abs(x), abs(z)) < 1 and 2 < max(abs(x), abs(z)) < 5.6):
                R[j][i] = '#'
    pixels(b, [''.join(r) for r in R], c, into=into)


def steps(b, z=0.0, into='raised', turns=5, h=5):
    """A border of stairs, up and down, a square in each hollow."""
    n = turns * (h * 2 - 2) + 1
    R = [['.'] * n for _ in range(h)]
    for i in range(n):
        q = abs((i % (2 * h - 2)) - (h - 1))
        for r in range(q, min(h, q + 2)):
            R[r][i] = '#'
        if q == h - 1 and i:
            R[0][i] = '#'
    pixels(b, [''.join(r) for r in R], (0, z), into=into)


def spat(b, seed=4, into='inlay', n=22):
    """Blood on squared paper: one big blot, others that went further."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n]
    f = np.zeros((n, n))
    for k in range(17):
        q, a, r = (0, 0, 4.4) if k == 0 else (rng.uniform(3, 11), rng.uniform(0, 6.3), rng.uniform(.8, 2.6))
        f = np.maximum(f, r - np.hypot(x - 10.5 - q * math.cos(a), y - 11 - q * math.sin(a) * .8) + rng.normal(0, .35, (n, n)))
    pixels(b, [''.join('#' if v > 0 else '.' for v in r) for r in f], into=into, gap=.05)


def sawn(b, into='cut', n=20, seed=2):
    """Where the saw went along it: a trench, wandering, cubes gone from both sides."""
    rng = np.random.default_rng(seed)
    R, q = [['.'] * n for _ in range(n)], 4.0
    for r in range(n):
        q += rng.normal(.55, .5)
        for i in range(int(q) - rng.integers(0, 2), int(q) + 2 + rng.integers(0, 2)):
            if 0 <= i < n and 1 < r < n - 1:
                R[n - 1 - r][i] = '#'
    a = [''.join(r) for r in R]
    pixels(b, a, into='cut', gap=.0), pixels(b, a, into='ground', gap=.0)


def label(b, rows, into='inlay'):
    """Words for a box, a line under each."""
    n = max(len(words(t)[0]) for t in rows)
    out = []
    for t in rows:
        out += [r.center(n, '.') for r in words(t)] + ['.' * n, '#' * n, '.' * n]
    pixels(b, out[:-1], into=into)


def _two(b, rows, **k):
    pixels(b, rows, into='raised', ink='#', **k), pixels(b, rows, into='inlay', ink='X', **k)


def _shells(b):
    n = 4
    R = ['.'.join([r] * n) for r in SHELL]
    s = W / len(R[0])
    for z in (.85, -.85):
        pixels(b, R, (0, z), s, 'raised', '#'), pixels(b, R, (0, z), s, 'inlay', 'X')


def slots(b):
    """The BFG's side as it is on the cube gun: two rows of slots and a bar between, lit."""
    R = ['#.#.#.#.#.#'] * 4 + ['...........', '###########', '...........'] + ['#.#.#.#.#.#'] * 4
    pixels(b, R, into='inlay', gap=.04)


def bricks(b):
    """Its first wall, by the look of it: long bricks, one short one, every fourth course a lamp."""
    R = ['#####.#####.###', '###.#####.#####', '#####.##XX.####', '##.#####.######', '#####.#####.###', '###.##XX.######', '#####.#####.###', '##.#####.######']
    pixels(b, [r for q in R for r in (q, q)][:15], into='raised', ink='#', gap=.10), pixels(b, [r for q in R for r in (q, q)][:15], into='inlay', ink='X', gap=.10)


def slant(b):
    """Yellow and black, in squares."""
    pixels(b, [''.join('#' if (i + j) % 8 < 4 else '.' for i in range(18)) for j in range(18)], into='inlay', gap=.04)


# name: (how it is drawn, what on, blood thrown at it 0..1 (none here), how it is cut)
SHEET = dict(skull=(lambda b: _two(b, SKULL), 'block_black', 0, dict(paint=True, gold=RED, proud=(.56, .46, .30), polish=1.0, stand=.12)), trefoil=(lambda b: pixels(b, TREFOIL, into='inlay'), 'saw_yellow', 0, dict(paint=True, gold=BLACK)), boot=(lambda b: pixels(b, BOOT, into='cut', gap=.0) and pixels(b, BOOT, into='ground', gap=.0), 'block_white', 0, dict(stand=.10, ground=(.10, .085, .070))),
             shells=(_shells, 'block_grey', 0, dict(gold=BRASS, proud=RED, polish=1.0, stand=.12)), flame=(lambda b: _two(b, FLAME), 'block_black', 0, dict(paint=True, gold=(1.0, .72, .20), proud=ORANGE, polish=1.0, stand=.10)), cross=(lambda b: pixels(b, CROSS, into='inlay'), 'block_white', 0, dict(paint=True, gold=RED)), card=(lambda b: _two(b, CARD), 'block_grey', 0, dict(gold=BRASS, proud=(.010, .055, .52), polish=1.0, stand=.12)),
             aim=(aim, 'block_black', 0, dict(paint=True, gold=GREEN)), steps=(lambda b: (steps(b, .80, turns=3), steps(b, -.80, turns=3)), 'stock_brown', 0, dict(proud=(.42, .20, .06), polish=.8, stand=.14)), spat=(spat, 'block_white', 0, dict(paint=True, gold=(.33, .006, .005))), sawn=(sawn, 'stock_orange', 0, dict(stand=.16, ground=(.07, .025, .008))),
             label=(lambda b: label(b, ['SHELLS', 'X50']), 'block_grey', 0, dict(paint=True, gold=(.78, .74, .62))), slots=(slots, 'block_black', 0, dict(paint=True, gold=(.03, .85, .03), wake=(.03, 1.0, .03), power=1.5)), bricks=(bricks, 'stock_brown', 0, dict(paint=True, gold=ORANGE, proud=(.30, .13, .06), polish=.7, stand=.13)), slant=(slant, 'saw_yellow', 0, dict(paint=True, gold=BLACK)))
