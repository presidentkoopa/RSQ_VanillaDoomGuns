"""Six ways to have the ammo ON the gun (his four pictures, 2026-12-23 05:33). Pictures only, drawn over the real models. python3 ammo_mock6.py <whole> <out.jpg>"""
import math, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from forge2 import mesh, view
WH, OUT = sys.argv[1], sys.argv[2]
M, W, H = WH + '/pk3/models/vdvr/', 900, 720
D = dict(np.load(os.path.join(os.path.dirname(view.__file__), 'kit', 'ammo.npz')))
KEEP = dict(shotgun=(5.508, 0, 2.375), pistol=(3.142, 0, 3.042))
CAM = dict(shotgun=((-31, 11, 19), (4, 1.6, 2.2), 27), pistol=((-23, 7.5, 14.5), (1, .7, 1.6), 27),
           shotgun_side=((-20, 31, 17), (3.5, 1.6, .6), 27), pistol_side=((-13, 23, 12), (1, .7, .2), 27))
GREEN, ORANGE = (40, 255, 110), (255, 128, 24)
A = lambda *x: np.array(x, float)
unit = lambda v: v / np.linalg.norm(v)
BACK = unit(A(-.955, 0, .295))                                     # which way a screen looks: back at the eye
RT, UP = A(0, -1, 0), unit(np.cross(A(0, -1, 0), -BACK)) * 1.0
UP = UP if UP[2] > 0 else -UP

rng = np.random.default_rng(4)
def worn(base=(62, 64, 68)):
    n = sum(cv2.resize(rng.normal(0, 1, (k, k)).astype(np.float32), (256, 256), interpolation=cv2.INTER_CUBIC) * a for k, a in ((6, 9), (24, 6), (90, 5)))
    t = np.clip(np.array(base)[None, None] + n[..., None], 0, 255).astype(np.uint8)
    for _ in range(26):
        x, y, a, l = *rng.integers(0, 256, 2), rng.uniform(-.5, .5), rng.integers(8, 50)
        cv2.line(t, (int(x), int(y)), (int(x + l * math.cos(a)), int(y + l * math.sin(a))), (112, 114, 118), 1, cv2.LINE_AA)
    return t
STEEL, EDGE, GLASS = worn(), worn((118, 120, 124)), np.full((8, 8, 3), (7, 12, 12), np.uint8)

def solid(P, F, tex):
    V, T, U = [], [], []
    for f in F:
        q = np.array([P[i] for i in f]); o = len(V); V += list(q)
        e = unit(q[1] - q[0]); n = unit(np.cross(q[1] - q[0], q[2] - q[0])); g = np.cross(n, e)
        U += [((p @ e) * .13 % 1 * .9, (p @ g) * .13 % 1 * .9) for p in q]
        T += [(o, o + i, o + i + 1) for i in range(1, len(f) - 1)]
    T = np.array(T); return (np.array(V), np.r_[T, T[:, ::-1]], np.array(U), tex, None)
def octo(w, h, c): return [(-w/2 + c, -h/2), (w/2 - c, -h/2), (w/2, -h/2 + c), (w/2, h/2 - c), (w/2 - c, h/2), (-w/2 + c, h/2), (-w/2, h/2 - c), (-w/2, -h/2 + c)]
def screen(C, w, h, r=RT, u=UP, n=BACK, rim=.30, deep=.55, c=.42):
    """A framed screen: bevelled ring, body behind it, dark glass inside."""
    at = lambda p, z: C + r * p[0] + u * p[1] + n * z
    o, b, i = octo(w + 2*rim, h + 2*rim, c + rim*.5), octo(w + 1.1*rim, h + 1.1*rim, c + rim*.3), octo(w, h, c)
    R = lambda a, za, b_, zb: ([at(p, za) for p in a] + [at(p, zb) for p in b_], [(k, (k+1) % 8, 8 + (k+1) % 8, 8 + k) for k in range(8)])
    out = [solid(*R(o, -deep, o, .02), STEEL), solid(*R(o, .02, b, .16), EDGE), solid(*R(b, .16, i, .10), STEEL), solid(*R(i, .10, i, -.05), STEEL)]
    return out + [solid([at(p, -.05) for p in i], [tuple(range(8))], GLASS), solid([at(p, -deep) for p in o], [tuple(range(8))], STEEL)]
def bar(a, b, w, t, tex=STEEL, side=A(0, 0, 1)):
    d = unit(b - a); s = unit(np.cross(d, side)); q = np.cross(s, d)
    P = [e + s*x*w/2 + q*y*t/2 for e in (a, b) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return solid(P, [(0, 1, 2, 3), (4, 5, 6, 7)] + [(k, (k+1) % 4, 4 + (k+1) % 4, 4 + k) for k in range(4)], tex)
def tube(a, b, r, tex, n=14):
    d = unit(b - a); s = unit(np.cross(d, A(0, 0, 1))); q = np.cross(s, d); c = [(math.cos(k*2*math.pi/n)*r, math.sin(k*2*math.pi/n)*r) for k in range(n)]
    return solid([e + s*x + q*y for e in (a, b) for x, y in c], [(k, (k+1) % n, n + (k+1) % n, n + k) for k in range(n)] + [tuple(range(n)), tuple(range(n, 2*n))], tex)

# ---- light
def glyph(m, key, x, y, h, v=255):
    p = np.round((D[key + '_v'] * (h, -h) + (x, y + h)) * 16).astype(np.int32)
    for t in D[key + '_t']: cv2.fillConvexPoly(m, p[t], v, cv2.LINE_AA, 4)
    return x + float(D[key + '_w']) * h
wide = lambda s, h, f=0: sum(float(D['%d_%s_w' % (f, c)]) * h for c in s) + .16 * h * (len(s) - 1)
def num(m, s, x, y, h, v=255, f=0, mid=False):
    if mid: x -= wide(s, h, f) / 2
    for c in s: x = glyph(m, '%d_%s' % (f, c), x, y, h, v) + .16 * h
    return x
def pic(w, h): return np.zeros((int(h * 100), int(w * 100)), np.uint8)
def lines(m): m = m.astype(np.float32); m[::7] *= .70; m[1::7] *= .85; return m.astype(np.uint8)
class Shot:
    def __init__(s, g, side=False):
        s.g, s.cam = g, CAM[g + ('_side' if side else '')]; s.more, s.light = [], []
        e, l = A(*s.cam[0]), A(*s.cam[1]); s.e = e; f = unit(l - e); s.r = unit(np.cross(f, (0, 0, 1))); s.u = np.cross(s.r, f); s.f = f
    def at(s, P):
        k = (H / 2) / math.tan(math.radians(s.cam[2]) / 2); c = (np.atleast_2d(P) - s.e) @ np.array([s.r, s.u, s.f]).T
        return np.c_[W/2 + c[:, 0]*k/c[:, 2], H/2 - c[:, 1]*k/c[:, 2]].astype(np.float32)
    def glow(s, m, C, r, u, col, k=1.0):
        h, w = m.shape[0] / 100, m.shape[1] / 100; s.light.append((m, [C - r*w/2 + u*h/2, C + r*w/2 + u*h/2, C + r*w/2 - u*h/2, C - r*w/2 - u*h/2], col, k))
    def line(s, a, b, col, t=2): s.light.append(('line', (a, b), col, t))
    def draw(s):
        g, ms = s.g, []; t = np.asarray(Image.open(M + g + '.png').convert('RGB'))
        for p in ('body', 'charge', 'bolt', 'lever', 'mag', 'trigger', 'tube'):
            f = M + '%s_%s.md3' % (g, p)
            if os.path.exists(f) and not (g == 'shotgun' and p == 'mag'): ms += [(v.astype(float), tr, uv, t, None) for _, v, tr, uv in mesh.read_md3(f)]
        ht = np.asarray(Image.open(WH + '/work/%s/hand_main.png' % g).convert('RGB'))
        ms += [(v + np.array(KEEP[g]), tr, uv, ht, None) for _, v, tr, uv in mesh.read_md3(WH + '/work/%s/hand_main.md3' % g)]
        im = np.asarray(view.draw(ms + s.more, s.cam[0], s.cam[1], size=(W, H), fov=s.cam[2], over=2, bg=(26, 29, 35))).astype(np.float32)
        for m, q, col, k in s.light:
            if isinstance(m, str):
                l = np.zeros((H, W), np.uint8); a, b = [np.round(x * 16).astype(int) for x in s.at(np.array(q))]; cv2.line(l, tuple(map(int, a)), tuple(map(int, b)), 235, k, cv2.LINE_AA, 4); l = l.astype(np.float32) / 255; k = 1
            else:
                h, w = m.shape; l = cv2.warpPerspective(m, cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), s.at(np.array(q))), (W, H), flags=cv2.INTER_AREA).astype(np.float32) / 255
            z = cv2.resize(l, (W//4, H//4), interpolation=cv2.INTER_AREA); b = cv2.resize(cv2.GaussianBlur(z, (0, 0), 2.2)*.42 + cv2.GaussianBlur(z, (0, 0), 9)*.55, (W, H))
            im += (l[..., None] * (np.float32(col)*.86 + 36) + b[..., None] * np.float32(col) * .8) * k
        return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))

def idea(i, g):
    shot, big = Shot(g, i == 3), g == 'shotgun'
    n, spare, cap, col = (6, 42, 8, GREEN) if big else (4, 120, 14, ORANGE)
    n, spare = str(n), str(spare); k = 1.0 if big else .66
    if i == 1:                                                  # his 23.jpg: a real screen on a bracket, left of the sights
        w, h = 5.0*k, 2.5*k; C = A(1.5, 4.3, 4.9) if big else A(-3.2, 3.75, 4.3)
        shot.more += screen(C, w, h, rim=.34*k, deep=.6*k, c=.5*k)
        foot = A(4.0, 1.9, 2.6) if big else A(-.6, 1.6, 2.4)
        shot.more += [bar(foot, C - BACK*.45*k - UP*h*.25, .8*k, .34*k, EDGE), bar(foot + A(-1.2, .1, -.1)*k, foot + A(1.6, .1, .2)*k, .5*k, 1.3*k)]
        m = pic(w, h); z = 100*k
        cv2.polylines(m, [np.round((np.array(octo(w*100 - 26*k, h*100 - 26*k, 44*k)) + (w*50, h*50))).astype(np.int32)], True, 190, max(3, int(6*k)), cv2.LINE_AA)
        num(m, n, w*31 , .56*z, 1.38*z, mid=True); cv2.line(m, (int(w*55), int(.6*z)), (int(w*55), int(1.9*z)), 110, 3)
        num(m, spare, w*75, .92*z, .66*z if len(spare) < 3 else .56*z, 200, mid=True); shot.glow(lines(m), C + BACK*.02, RT, UP, col)
    if i == 2:                                                  # his 22.jpg: a small box of light right over the gun
        w, h = 3.3*k, 1.75*k; C = A(8.5, 0, 8.0) if big else A(-2.6, 0, 6.6)
        m = pic(w, h); m[:] = 38; q = int(9*k); cv2.rectangle(m, (q, q), (m.shape[1]-q, m.shape[0]-q), 150, max(2, int(4*k)))
        for x in (q, m.shape[1]-q):
            for y in (q, m.shape[0]-q): cv2.line(m, (x, y), (x + (1 if x == q else -1)*int(40*k), y), 255, int(11*k)); cv2.line(m, (x, y), (x, y + (1 if y == q else -1)*int(40*k)), 255, int(11*k))
        num(m, n, w*50, .40*100*k, .98*100*k, mid=True); shot.glow(lines(m), C, RT, UP, col)
        base = A(8.5, 0, 5.4) if big else A(-2.6, 0, 4.7)
        shot.line(base + A(0, .25, 0)*k, C + RT*(-w*.34) - UP*h*.5, tuple(c*.35 for c in col), 1), shot.line(base - A(0, .25, 0)*k, C + RT*w*.34 - UP*h*.5, tuple(c*.35 for c in col), 1)
    if i == 3:                                                  # the pulse rifle: a counter let into the side over the grip
        r, u, nn = A(-1, 0, 0), A(0, 0, 1), A(0, 1, 0)          # read from the left
        r = A(1, 0, 0) if np.dot(shot.r, A(1, 0, 0)) > 0 else r
        w, h = (3.5, 1.75) if big else (2.35, 1.15); C = A(4.6, 2.08, .9) if big else A(1.4, 1.62, 2.0); q = h / 1.75
        shot.more += screen(C, w, h, r, u, nn, rim=.24*q, deep=.3, c=.22*q)
        m = pic(w, h); num(m, n.zfill(2), w*50, .30*100*q, 1.15*100*q, mid=True); shot.glow(lines(m), C + nn*.02, r, u, col)
    if i == 4:                                                  # his third picture: a small number tied to the gun with a thin line
        C = A(6, 6.6, 7.0) if big else A(0, 4.7, 5.7); w, h = 4.4*k, 1.6*k; m = pic(w, h); z = 100*k
        e = num(m, n, .1*z, .1*z, 1.05*z); num(m, spare, e + .35*z, .55*z, .60*z, 175); cv2.line(m, (0, int(1.42*z)), (m.shape[1], int(1.42*z)), 235, max(3, int(6*k)))
        shot.glow(m, C, RT, UP, col); b = C + RT*w/2 - UP*(h/2 - .18*k); p = A(8.5, 1.95, 4.6) if big else A(1.0, 1.5, 3.3)
        shot.line(b, p, col, 2); d = pic(.5*k, .5*k); cv2.circle(d, (d.shape[1]//2, d.shape[0]//2), int(d.shape[0]*.36), 255, -1, cv2.LINE_AA); shot.glow(d, p + BACK*.1, RT, UP, col)
    if i == 5:                                                  # let into the metal of the gun's own back
        a, b, w = (A(1.2, 0, 2.55), A(5.8, 0, 4.02), 2.7) if big else (A(-1.75, 0, 3.92), A(.75, 0, 3.72), 1.7)
        u = unit(b - a); nn = unit(np.cross(RT, u)); nn = nn if nn[2] > 0 else -nn; L = np.linalg.norm(b - a) - .6*k; C = (a + b)/2 + nn*.12
        shot.more += screen(C, w, L, RT, u, nn, rim=.14*k, deep=.25, c=.25*k)
        m = pic(w, L); hh = min(L*100*.60, w*100*.86/max(.9, wide(n, 1))); num(m, n, w*50, L*100*.10, hh, mid=True); s = 8 if big else 7; on = math.ceil(int(n)*s/cap); p = (w*100 - 24*k)/s
        for j in range(s): cv2.rectangle(m, (int(12*k + j*p), int(L*100*.80)), (int(12*k + (j+1)*p - 7*k), int(L*100*.93)), 255 if j < on else 60, -1)
        shot.glow(m, C + nn*.02, RT, u, col)
    if i == 6:                                                  # a sealed glass tube along the top edge: one light a round
        a, b, r = (A(1.0, 2.55, 2.5), A(17.5, 2.55, 5.0), .46) if big else (A(-4.2, 2.35, 3.95), A(8.8, 2.35, 4.05), .28)
        d = unit(b - a); shot.more += [tube(a, b, r*.8, GLASS)] + [tube(x - d*r*.9, x + d*r*.9, r*1.25, EDGE if j % 2 == 0 else STEEL) for j, x in enumerate((a, b))]
        for t in (.08, .92): x = a + (b - a)*t; shot.more.append(bar(x, x + A(0, -.9*(1 if big else .8), -.35), .7*k, .3*k))
        L = np.linalg.norm(b - a) - 2.2*r; m = pic(r*1.5, L); p = m.shape[0]/cap; nn = unit(BACK - d*np.dot(BACK, d)); s = unit(np.cross(d, nn)); s = s if s[1] < 0 else -s
        for j in range(cap): cv2.rectangle(m, (2, int(m.shape[0] - (j+1)*p + p*.10)), (m.shape[1]-3, int(m.shape[0] - j*p - p*.10)), 255 if j < int(n) else 26, -1)
        shot.glow(m, (a + b)/2 + nn*r*.8, s, d, col)
    return shot.draw()

NAMES = ['1  Bolted-on screen', '2  Small box over the gun', '3  Side counter', '4  Number on a line', '5  Set into the metal', '6  Light tube, one per round']
SAY = ['Loaded big, spare small. Left of the sights.', 'Loaded only. Light, no metal.', 'Like the pulse rifle. Gun turned to read it.', 'Loaded and spare, tied to the gun.', 'Flush in the back of the gun, behind the barrel.', 'No number at all.']
if __name__ == '__main__':
    ft = lambda s, b=500: (lambda f: (f.set_variation_by_axes([b, 100]), f)[1])(ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf', s))
    G, T = 24, 92; cw = 2*W; S = Image.new('RGB', (2*cw + 3*G, 3*(H + T) + 4*G), (10, 11, 14)); d = ImageDraw.Draw(S)
    for i in range(6):
        x, y = G + (i % 2)*(cw + G), G + (i // 2)*(H + T + G)
        d.text((x + 6, y + 14), NAMES[i], font=ft(46, 700), fill=(240, 242, 245)); d.text((x + cw - 6, y + 28), SAY[i], font=ft(32), fill=(165, 172, 182), anchor='ra')
        for j, g in enumerate(('shotgun', 'pistol')): S.paste(idea(i + 1, g), (x + j*W, y + T))
    S.save(OUT, quality=91); print(S.size)
