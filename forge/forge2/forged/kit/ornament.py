"""Forge 2's engraver: ornament for any panel of any weapon.

A Board is a drawing in the weapon's own cm, seen from the side (x along, z up), or unrolled round an axis (x along, s round it). Outlines
are lists of points. Everything drawn lands in four pictures of 0..1, which shelf.py's `engraved()` turns into metal:

    raised   work that stands up out of its ground: scrolls, leaves, letters, rims
    ground   what lies sunk between it, and goes dark
    cut      fine lines cut into plain metal
    inlay    where another metal or a light is let in

    b = Board((0, 28), (-9, 2), 200)               200 dots a cm
    b.scrolls(outline, rim=.10)                    a panel filled with acanthus scroll, a rim round it
    b.words('FIAT LVX', (3, 8), cap=.6, into='inlay')
    b.save('job/side')                             side_1.png (raised, ground, cut)  side_2.png (inlay, depth from the panel's edge, -)

Lifted from the Castlevania dagger's design.py (letters, cross, thorned vine) and grown from there."""
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

from .solids import spline

FONTS = dict(roman=('LiberationSerif-Bold.ttf', 'DejaVuSerif-Bold.ttf', 'timesbd.ttf'), plain=('LiberationSans-Bold.ttf', 'DejaVuSans-Bold.ttf', 'arialbd.ttf'), mono=('LiberationMono-Bold.ttf', 'DejaVuSansMono-Bold.ttf', 'courbd.ttf'))


def font(kind, size):
    names = FONTS.get(kind, (kind,))
    for n in names:
        if os.path.exists(n):
            return ImageFont.truetype(n, size)
        for top in (os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts'), '/usr/share/fonts', os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts')):      # our own first, so the letters are the same on every machine
            for r, _, fs in os.walk(top):
                if n in fs:
                    return ImageFont.truetype(os.path.join(r, n), size)
    raise SystemExit('no font ' + ' or '.join(names))


class Board:
    def __init__(self, xr, zr, dots=200):
        self.x0, self.x1, self.z0, self.z1, self.k = float(xr[0]), float(xr[1]), float(zr[0]), float(zr[1]), dots
        self.w, self.h = int(round((self.x1 - self.x0) * dots)), int(round((self.z1 - self.z0) * dots))
        self.raised, self.ground, self.cut, self.inlay, self.depth = (np.zeros((self.h, self.w), np.float32) for _ in range(5))
        self.rng = np.random.default_rng(11)

    # ---- the pens. Rows run up: row 0 is z0
    def px(self, P):
        return (np.asarray(P, float).reshape(-1, 2) - (self.x0, self.z0)) * self.k

    def fill(self, *outlines):
        m = np.zeros((self.h, self.w), np.uint8)
        for P in outlines:
            cv2.fillPoly(m, [np.round(self.px(P) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        return m.astype(np.float32) / 255

    def stroke(self, P, w0, w1=None, m=None):
        """A line that swells and thins: w0 at its start to w1 at its end, or a width a point."""
        m = np.zeros((self.h, self.w), np.uint8) if m is None else m
        q = self.px(P)
        w = np.asarray(w0, float) if np.ndim(w0) else np.linspace(w0, w0 if w1 is None else w1, len(q))
        n = np.gradient(q, axis=0)
        n = np.c_[-n[:, 1], n[:, 0]] / np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]
        e = n * (w * self.k / 2)[:, None]
        cv2.fillPoly(m, [np.round(np.vstack([q + e, (q - e)[::-1]]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        for c, r in ((q[0], w[0]), (q[-1], w[-1])):
            cv2.circle(m, tuple(int(v * 16) for v in c), max(1, int(r * self.k / 2 * 16)), 255, -1, cv2.LINE_AA, 4)
        return m

    def inside(self, outline):
        """cm inside an outline (or a mask), 0 outside."""
        m = outline if isinstance(outline, np.ndarray) and outline.shape == (self.h, self.w) else self.fill(outline)
        return cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5) / self.k

    def put(self, layer, a):
        setattr(self, layer, np.maximum(getattr(self, layer), a))

    # ---- panels
    def panel(self, outline, rim=.10, back=.0):
        """A sunk field with a raised rim. Returns how far inside its field each dot is."""
        d = self.inside(outline)
        soft = 1.2 / self.k
        up = lambda a: np.clip((d - a) / soft + .5, 0, 1)
        if rim:
            self.put('raised', up(back) * (1 - up(back + rim)))
        self.put('ground', up(back + rim))
        self.depth = np.maximum(self.depth, np.maximum(0, d - back))
        return np.maximum(0, d - back - rim)

    def scrolls(self, outline, rim=.10, back=.0, size=(.22, 1.3), band=.12, leaf=1.0):
        """The panel filled with acanthus scroll: as many curls as it holds, big ones first, each growing out of the last, leaves reaching
        into what is left, and the ground matted between. band: how wide the stem of a curl of 1 cm is."""
        d = self.inside(outline)
        ys, xs = np.nonzero(d > 0)
        if not len(ys):
            return 0
        a, b, c, e = max(0, ys.min() - 4), min(self.h, ys.max() + 5), max(0, xs.min() - 4), min(self.w, xs.max() + 5)
        if (b - a) * (e - c) < .8 * self.w * self.h:         # only the piece of the board it is on
            sub = Board.__new__(Board)
            sub.k, sub.rng, sub.w, sub.h = self.k, self.rng, e - c, b - a
            sub.x0, sub.z0 = self.x0 + c / self.k, self.z0 + a / self.k
            sub.x1, sub.z1 = sub.x0 + sub.w / self.k, sub.z0 + sub.h / self.k
            layers = ('raised', 'ground', 'cut', 'inlay', 'depth')
            for l in layers:
                setattr(sub, l, getattr(self, l)[a:b, c:e].copy())
            n = sub.scrolls((d[a:b, c:e] > 0).astype(np.float32), rim, back, size, band, leaf)
            for l in layers:
                getattr(self, l)[a:b, c:e] = getattr(sub, l)
            return n
        field = self.panel(outline, rim, back)
        m, veins, C = np.zeros((self.h, self.w), np.uint8), np.zeros((self.h, self.w), np.uint8), []
        free = field.copy()
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        while len(C) < 400:
            j, i = np.unravel_index(np.argmax(free), free.shape)
            r = min(float(free[j, i]), size[1])
            if r < size[0]:
                break
            r0 = int((r + size[1]) * self.k) + 4
            a, b, c, d = max(0, j - r0), min(self.h, j + r0), max(0, i - r0), min(self.w, i + r0)
            free[a:b, c:d] = np.minimum(free[a:b, c:d], np.maximum(0, np.hypot(yy[a:b, c:d] - j, xx[a:b, c:d] - i) / self.k - r))
            C.append((np.array([i, j], float) / self.k + (self.x0, self.z0), r))
        turn = {}
        for n, (c, r) in enumerate(C):
            near = sorted((np.linalg.norm(c - q) - r - s, k) for k, (q, s) in enumerate(C[:n]))
            k = near[0][1] if near else None
            joined = k is not None and near[0][0] < .30
            hand = -turn[k] if joined else (1 if self.rng.random() < .5 else -1)      # a curl turns against the one it grows from
            turn[n] = hand
            w = band * min(1.25, r) ** .55
            at = math.atan2(*(C[k][0] - c)[::-1]) if k is not None else self.rng.uniform(0, 2 * math.pi)
            if joined:                                        # its stem leaves the other curl along that curl's own edge
                q, s = C[k]
                u = (c - q) / np.linalg.norm(c - q)
                v = np.array([-u[1], u[0]]) * hand
                self.stroke(spline([q + u * s * .62 + v * s * .74, q + u * s * .93 + v * s * .30, q + u * (s + near[0][0] / 2), c - u * r * .93 - v * r * .30], 14), np.interp(np.linspace(0, 1, 43), [0, .3, 1], [w * .15, w * .55, w * .8]), m=m)
            self.curl(m, veins, c, r * .96, at, hand, w, leaf)
        take = np.clip(field * self.k / 2, 0, 1)
        self.sprigs(m, veins, field, band)
        a = m.astype(np.float32) / 255 * take
        self.put('raised', a)
        self.put('cut', veins.astype(np.float32) / 255 * a * .8)
        self.ground = self.ground * (1 - a)
        self.matting(field, a)
        return len(C)

    def leaf(self, m, veins, a, way, side, ln, w):
        """One acanthus leaf: a comma that bends to `side`, with a vein up it."""
        way = way / max(np.linalg.norm(way), 1e-6)
        o = np.array([-way[1], way[0]]) * side
        P = spline([a, a + way * ln * .42 + o * ln * .05, a + way * ln * .80 + o * ln * .24, a + way * ln * .94 + o * ln * .52], 7)
        n = len(P)
        self.stroke(P, w * np.interp(np.linspace(0, 1, n), [0, .35, .8, 1], [.55, 1, .62, .12]), m=m)
        self.stroke(P[1:int(n * .8)], max(w * .16, 1.3 / self.k), max(w * .08, 1 / self.k), veins)

    def curl(self, m, veins, c, r, start, hand, w, leaf=1.0):
        """One scroll: a stem that winds in to a bud, leaves on its inside that lie along it, short ones on its back."""
        t = np.linspace(0, 1, 120)
        turns = 1.15 + .55 * min(1, r / .9)
        R = r * (1 - .84 * t ** .80)
        th = start + hand * 2 * math.pi * turns * t
        P = c + np.c_[np.cos(th), np.sin(th)] * (R - w * .5)[:, None]
        self.stroke(P, w * np.interp(t, [0, .12, .7, 1], [.7, .85, .62, .40]), m=m)
        b = tuple(int(v * 16) for v in self.px(P[-1])[0])
        cv2.circle(m, b, int(max(w * .60, .025) * self.k * 16), 255, -1, cv2.LINE_AA, 4)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        q, pitch = w * .8, r * .84 / turns
        while q < L[-1] * .78:
            i = int(np.searchsorted(L, q))
            inward = c - P[i]
            gap = np.linalg.norm(inward)
            inward = inward / max(gap, 1e-6)
            ln = min(pitch * .80, gap * .72) * leaf
            wl = min(w * .95, ln * .42)
            if ln > w * .6:
                self.leaf(m, veins, P[i] + inward * w * .25, inward * .72 + T[i] * .70, -hand if np.cross(inward, T[i]) * hand > 0 else hand, ln, wl)
            q += max(wl * 1.55, w * .8)

    def sprigs(self, m, veins, field, band):
        """Leaves that reach out from the scrolls into the corners they leave."""
        for _ in range(900):
            far = cv2.distanceTransform((m < 60).astype(np.uint8), cv2.DIST_L2, 5) / self.k
            room = np.minimum(far, field)
            j, i = np.unravel_index(np.argmax(room), room.shape)
            r = float(room[j, i])
            if r < band * .62:
                break
            g = int(float(far[j, i]) * self.k) + 8
            a, b, c, d = max(0, j - g), min(self.h, j + g), max(0, i - g), min(self.w, i + g)
            yy, xx = np.nonzero(m[a:b, c:d] > 60)
            if not len(yy):
                return
            k = np.argmin((yy + a - j) ** 2 + (xx + c - i) ** 2)
            root, tip = np.array([xx[k] + c, yy[k] + a], float) / self.k + (self.x0, self.z0), np.array([i, j], float) / self.k + (self.x0, self.z0)
            way = tip - root
            ln = min(np.linalg.norm(way) + r * .8, 1.6 * r + band * 4)
            side = 1 if self.rng.random() < .5 else -1
            wl = min(ln * .42, band * 1.1)
            self.leaf(m, veins, root - way / max(np.linalg.norm(way), 1e-6) * band * .2, way, side, ln, wl)
            if ln > band * 2.2:                              # a big gap takes a fan of three
                for t in (-.75, .75):
                    q = np.array([way[0] * math.cos(t) - way[1] * math.sin(t), way[0] * math.sin(t) + way[1] * math.cos(t)])
                    self.leaf(m, veins, root, q, 1 if t > 0 else -1, ln * .72, wl * .8)

    def matting(self, field, taken, step=.075):
        """The ground between, struck all over with a small round punch, so it stays dark and the scroll stands off it."""
        y, x = np.mgrid[0:self.h, 0:self.w] / self.k
        row = np.floor(y / (step * .866))
        d = np.hypot((x + (row % 2) * step / 2) % step - step / 2, y - (row + .5) * step * .866)
        dot = np.clip((step * .30 - d) * self.k + .5, 0, 1).astype(np.float32)
        self.ground *= 1 - .45 * dot * np.clip(field * self.k / 2, 0, 1) * (1 - taken)

    # ---- lines, letters, signs
    def lines(self, P, w=.03, into='cut', closed=False):
        P = np.asarray(P, float)
        self.put(into, self.stroke(np.vstack([P, P[:1]]) if closed else P, w).astype(np.float32) / 255)

    def border(self, outline, back=.08, w=.03, into='cut', beads=0.0):
        """A line that keeps its distance from an outline all the way round. beads: a row of them, that far apart, in its place."""
        d = self.inside(outline)
        s = 1.2 / self.k
        line = np.clip((w / 2 - np.abs(d - back)) / s + .5, 0, 1)
        if beads:
            cs, _ = cv2.findContours((d > back).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            line = np.zeros((self.h, self.w), np.uint8)
            for c in cs:
                c = nd.gaussian_filter1d(c[:, 0].astype(float), 2, axis=0, mode='wrap')
                L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
                for q in np.linspace(0, L[-1], max(4, int(L[-1] / (beads * self.k))), endpoint=False):
                    p = [np.interp(q, L, c[:, a]) for a in (0, 1)]
                    cv2.circle(line, (int(p[0] * 16), int(p[1] * 16)), int(w / 2 * self.k * 16), 255, -1, cv2.LINE_AA, 4)
            line = line.astype(np.float32) / 255
        self.put(into, line)

    def words(self, text, at, cap=.4, into='inlay', turn=0.0, track=.05, kind='roman', middle=True):
        """Letters `cap` cm tall, their middle at `at`, turned `turn` degrees. A dot between words is a diamond."""
        FS = 260
        f = font(kind, FS)
        tall = f.getbbox('H')
        ch = tall[3] - tall[1]
        s = cap * self.k / ch
        adv = [(ch * .46 if c == '\u00b7' else f.getlength(c)) + track * self.k / s for c in text]
        W = int(sum(adv)) + 40
        im = Image.new('L', (W, int(ch * 2.2)))
        d, p, base = ImageDraw.Draw(im), 20.0, int(ch * 1.6)
        for c, a in zip(text, adv):
            if c == '\u00b7':
                x, y, r = p + ch * .20, base - ch / 2, ch * .13
                d.polygon([(x, y - r * 1.4), (x + r, y), (x, y + r * 1.4), (x - r, y)], 255)
            else:
                d.text((p, base), c, 255, font=f, anchor='ls')
            p += a
        a = np.asarray(im)
        A = cv2.getRotationMatrix2D((W / 2 if middle else 20, base - ch / 2), turn, s)
        c = self.px(at)[0]
        A[:, 2] += (c[0] - (W / 2 if middle else 20), (self.h - c[1]) - (base - ch / 2))
        big = cv2.warpAffine(cv2.GaussianBlur(a, (0, 0), max(.01, .45 / s)), A, (self.w, self.h), flags=cv2.INTER_LINEAR)
        g = big[::-1].astype(np.float32) / 255
        self.put(into, np.clip((g - .5) * 1.6 + .5, 0, 1))
        return (sum(adv) - track * self.k / s) * s / self.k

    def cross(self, c, r, into='inlay', arms=(.16, .62)):
        """A cross with flared arms."""
        c = np.asarray(c, float)
        out = []
        for k in range(4):
            u = np.array([math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)])
            v = np.array([-u[1], u[0]])
            out.append(np.array([c + v * r * arms[0] / 2, c + u * r + v * r * arms[1] / 2, c + u * r * .86, c + u * r - v * r * arms[1] / 2, c - v * r * arms[0] / 2]))
        self.put(into, self.fill(*out))

    def rose(self, c, r, petals=8, into='raised'):
        """A rosette: petals round a boss, in a ring."""
        m = np.zeros((self.h, self.w), np.uint8)
        for k in range(petals):
            a = 2 * math.pi * k / petals
            u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
            w = r * 1.7 / petals
            P = spline([np.asarray(c) + u * r * .26, np.asarray(c) + u * r * .60 + v * w * .95, np.asarray(c) + u * r * .84, np.asarray(c) + u * r * .60 - v * w * .95], 10, closed=True)
            cv2.fillPoly(m, [np.round(self.px(P) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        q = tuple(int(v * 16) for v in self.px(c)[0])
        cv2.circle(m, q, int(r * .19 * self.k * 16), 255, -1, cv2.LINE_AA, 4)
        cv2.circle(m, q, int(r * .95 * self.k * 16), 255, max(1, int(r * .09 * self.k)), cv2.LINE_AA, 4)
        a = m.astype(np.float32) / 255
        self.put(into, a)
        if into == 'raised':
            disc = np.zeros((self.h, self.w), np.uint8)
            cv2.circle(disc, q, int(r * self.k * 16), 255, -1, cv2.LINE_AA, 4)
            self.ground = np.maximum(self.ground, disc.astype(np.float32) / 255) * (1 - a)

    def checkers(self, outline, step=.16, turn=30, back=.06):
        """Cut chequering for a grip: two sets of lines, a diamond standing between each four."""
        d = np.clip((self.inside(outline) - back) * self.k, 0, 1)
        y, x = np.mgrid[0:self.h, 0:self.w] / self.k
        a = 0
        for t in (turn, -turn):
            u = x * math.sin(math.radians(t)) + y * math.cos(math.radians(t))
            a = np.maximum(a, np.clip(1 - np.abs((u / step) % 1 - .5) * 2 / .55, 0, 1))
        self.put('cut', a.astype(np.float32) * d)

    def save(self, path):
        up = lambda *a: (np.clip(np.dstack(a), 0, 1) * 255 + .5).astype(np.uint8)[::-1]
        zero = np.zeros_like(self.cut)
        Image.fromarray(up(self.raised, self.ground, self.cut)).save(path + '_1.png')
        Image.fromarray(up(self.inlay, self.depth, zero)).save(path + '_2.png')

    def look(self):
        """What it will look like, roughly: for working on it without a render."""
        h = nd.gaussian_filter(self.raised * 1.0 - self.ground * .5 - self.cut * .7, 1.0)
        gx, gy = np.gradient(h)[::-1]
        l = np.clip(.62 + (-gx * .8 + gy * .9) * 2.2, 0, 1.6)[..., None]
        c = np.array([.30, .33, .40]) * (1 - self.ground[..., None]) + np.array([.05, .05, .07]) * self.ground[..., None]
        c = c * (1 - self.raised[..., None]) + np.array([.72, .70, .66]) * self.raised[..., None]
        c = c * (1 - self.inlay[..., None]) + np.array([.95, .70, .28]) * self.inlay[..., None]
        return (np.clip(c * l * (1 - .7 * self.cut[..., None]), 0, 1) * 255).astype(np.uint8)[::-1]
