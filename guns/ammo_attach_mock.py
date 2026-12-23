"""Pictures only: the attachment sheet, and the seven guns with a sight and the three ammo ways. python3 ammo_attach_mock.py <whole> <attach.jpg> <guns.jpg>
Shapes after real sights, lasers, grips and brakes looked up first (EOTech EXPS3, Kobra EKP-8, RMR, PEQ-15, A2 birdcage); names and marks are ours."""
import sys, os, math
OUTS = sys.argv[2:4]; sys.argv = [sys.argv[0], sys.argv[1], '']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ammo_mock6 as Q
from ammo_mock6 import *
from concurrent.futures import ProcessPoolExecutor
RED = (255, 48, 30); calm = lambda c: np.clip(cv2.GaussianBlur(worn(c).astype(np.float32), (0, 0), 1.6)*.6 + np.array(c)*.4, 0, 255).astype(np.uint8)
DARK, TAN, RUB, LENS = calm((92, 96, 104)), calm((158, 134, 98)), calm((60, 62, 66)), np.full((8, 8, 3), (22, 34, 46), np.uint8)
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
def block(c, s, tex, b=.12):
    """A box with its edges broken."""
    c, h = A(*c), A(*s)/2; b = min(b, *(h*.8)); P, F = [], []
    ring = lambda x, d: [(x, y*(h[1]-d-(b if k else 0)), z*(h[2]-d-(0 if k else b))) for y, z, k in ((-1,-1,1),(1,-1,1),(1,-1,0),(1,1,0),(1,1,1),(-1,1,1),(-1,1,0),(-1,-1,0))]
    for x, d in ((-h[0], b), (-h[0]+b, 0), (h[0]-b, 0), (h[0], b)): P += ring(x, d)
    for r in range(3): F += [(r*8+k, r*8+(k+1)%8, r*8+8+(k+1)%8, r*8+8+k) for k in range(8)]
    return solid([c + A(*p) for p in P], F + [tuple(range(8)), tuple(range(24, 32))], tex)
def turn(prof, c, d, tex, n=40):
    """A turned part: prof [(along, radius)]."""
    d = unit(A(*d)); s = unit(np.cross(d, Z if abs(d[2]) < .9 else X)); q = np.cross(s, d); P = [A(*c) + d*a + (s*math.cos(k*2*math.pi/n) + q*math.sin(k*2*math.pi/n))*r for a, r in prof for k in range(n)]
    v, t, u, x, z = solid(P, [(r*n+k, r*n+(k+1)%n, r*n+n+(k+1)%n, r*n+n+k) for r in range(len(prof)-1) for k in range(n)], tex)
    return v, t, u*0 + .5, x, z                                 # one tone: a scratch would repeat on every side
def plateout(poly, axis, c, t, tex, hole=None):
    """A flat outline (u along the first free axis, v up), t thick, with a hole through it."""
    f = (lambda p, w: A(*c) + (A(w, p[0], p[1]) if axis == 'x' else A(p[0], w, p[1]))); n = len(poly); F = [(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)]; out = [solid([f(p, w) for w in (-t/2, t/2) for p in poly], F, tex)]
    if hole: out += [solid([f(p, w) for w in (-t/2, t/2) for p in hole], F, tex)] + [solid([f(p, w) for q in (poly, hole) for p in q], F, tex) for w in (-t/2, t/2)]
    else: out += [solid([f(p, w) for p in poly], [tuple(range(n))], tex) for w in (-t/2, t/2)]
    return out
def rnd(w, h, r, top=None, n=5):                                 # a rounded outline, its foot at 0; the top corners may be rounder
    t = top or r; return [(sx*(w/2-q) + q*math.cos(a), (q if sy < 0 else h-q) + q*math.sin(a)) for sx, sy, a0, q in ((1,-1,-90,r),(1,1,0,t),(-1,1,90,t),(-1,-1,180,r)) for a in [math.radians(a0 + 90*k/n) for k in range(n+1)]]
def clamp_(L, w=2.5, x=0, z=0, tex=DARK):
    m = [block((x, 0, z+.35), (L, w, .7), tex, .1), block((x, w/2+.12, z+.2), (L*.8, .4, .7), RUB)]
    return m + [turn([(0, .34), (.35, .34), (.4, .26), (.4, 0)], (x+s*L*.25, w/2+.3, z+.25), Y, STEEL, 6) for s in (-1, 1)]
def holo():
    m = clamp_(8.6, 3.0) + [block((0, 0, 1.75), (9.0, 3.6, 2.2), DARK, .25), block((-2.6, 0, 3.0), (3.6, 3.1, .5), DARK, .2)]
    m += plateout(rnd(4.6, 4.7, .35, .55), 'x', (2.3, 0, 2.4), 3.6, DARK, rnd(3.6, 3.5, .3, .4) and [(y, z+.75) for y, z in rnd(3.6, 3.3, .3, .4)])
    m += [block((2.3, s*2.45, 4.0), (2.8, .3, 3.0), DARK, .1) for s in (-1, 1)] + [block((-4.62, s*.75, 2.0), (.3, .9, .7), RUB, .12) for s in (-1, 1)] + [turn([(-.5, .85), (.35, .85), (.5, .7), (.5, 0)], (-2.6, -2.0, 1.9), -Y, STEEL, 24)]
    m += [block((-3.0+k*.45, 1.86, 1.75), (.18, .12, 1.3), RUB, .03) for k in range(7)]
    return m, A(1.2, 0, 4.75), 1.25, True
def kobra():
    m = clamp_(7.6, 2.3) + [block((.2, 0, .95), (8.4, 2.5, .7), DARK, .15), block((-3.0, 0, 1.75), (2.4, 2.3, 1.3), DARK, .3), block((-1.5, 0, 1.5), (.9, .9, .7), RUB, .1)]
    m += plateout(rnd(3.5, 3.9, .25, 1.5), 'x', (2.9, 0, 1.2), 1.5, DARK, [(y, z+.4) for y, z in rnd(2.7, 3.1, .25, 1.15)]) + [turn([(-.2, .75), (.5, .75), (.6, .65), (.6, 0)], (-3.0, 1.1, 1.75), Y, STEEL, 20)]
    m += [block((2.9, s*1.9, 2.2), (2.2, .25, 2.2), DARK, .1) for s in (-1, 1)] + [block((1.0, s*1.05, 1.6), (2.4, .22, .9), DARK, .08) for s in (-1, 1)]
    return m, A(2.6, 0, 3.15), .95, False
def mini():
    m = [block((0, 0, .45), (4.6, 2.7, .9), DARK, .15), block((-1.5, 0, .95), (1.4, 2.0, .35), DARK, .12), turn([(0, .3), (.12, .3), (.12, 0)], (-1.5, 0, 1.12), Z, STEEL, 18)]
    m += plateout([(-1.35, 0), (1.35, 0), (1.42, 1.5), (1.25, 2.45), (.85, 2.65), (.5, 2.4), (-.5, 2.4), (-.85, 2.65), (-1.25, 2.45), (-1.42, 1.5)], 'x', (1.5, 0, .45), .9, DARK, [(-.95, .4), (.95, .4), (1.02, 1.4), (.95, 1.9), (.6, 2.05), (.3, 2.05), (-.3, 2.05), (-.6, 2.05), (-.95, 1.9), (-1.02, 1.4)])
    return m + [block((0, s*1.38, .5), (.9, .2, .5), RUB, .08) for s in (-1, 1)], A(1.4, 0, 1.75), .55, False
def laser():
    m = clamp_(7.0, 2.4, tex=TAN) + [block((0, 0, 1.75), (8.4, 5.0, 2.1), TAN, .3), block((-1.4, 0, 2.95), (3.4, 2.2, .5), TAN, .15), turn([(0, .55), (.2, .55), (.3, .4), (.3, 0)], (-1.4, 0, 3.15), Z, RUB, 24)]
    for y, r in ((-1.55, .72), (0, .5), (1.55, .62)): m += [turn([(-.2, r), (.55, r), (.55, r*.78), (.1, r*.74)], (4.2, y, 1.8), X, DARK, 28), turn([(0, r*.74), (0, 0)], (4.45, y, 1.8), X, LENS, 28)]
    m += [turn([(-.2, .62), (.45, .62), (.55, .5), (.55, 0)], (2.0, s*1.45, 2.7), Z, DARK, 20) for s in (-1, 1)] + [turn([(-.2, .7), (.5, .7), (.6, .55), (.6, 0)], (-4.2, 1.4, 1.8), -X, DARK, 24)]
    return m, None, 0, 0
def grip():
    p = [(0, 1.55), (-.9, 1.6), (-1.2, 1.45)] + sum([[(-1.7-k*.85, 1.5-.03*k), (-1.95-k*.85, 1.36-.03*k), (-2.3-k*.85, 1.36-.03*k)] for k in range(8)], []) + [(-9.0, 1.4), (-9.8, 1.5), (-10.3, 1.35), (-10.3, 0)]
    return [block((0, 0, .35), (4.6, 3.1, 1.1), DARK, .15), block((0, 1.65, .35), (2.2, .35, .8), RUB)] + [turn([(a, r) for a, r in p], (0, 0, 0), (-.0, 0, 1), RUB, 40)], None, 0, 0
def can(L=16, r=1.95):
    p = [(0, .8), (0, r*.86), (.5, r*.92)] + sum([[(.7+k*.32, r*.92), (.82+k*.32, r*.98), (.9+k*.32, r*.98)] for k in range(5)], []) + [(2.6, r*.9), (2.8, r), (L-2.2, r), (L-2.1, r*.95), (L-1.9, r*.95), (L-1.8, r), (L-.35, r), (L, r*.86), (L, .62), (L-1.2, .55)]
    return [turn(p, (0, 0, 0), X, DARK, 48), turn([(L-1.0, .55), (L-1.0, 0)], (0, 0, 0), X, GLASS, 24)] + [block((L*.5, r*math.cos(a)*.99, r*math.sin(a)*.99), (.01, .01, .01), DARK) for a in ()], None, 0, 0
def birdcage():
    r = 1.15; m = [turn([(0, .55), (0, 1.0), (1.0, 1.0), (1.1, r), (1.5, r), (4.6, r), (4.85, r*.92), (4.85, .52), (3.9, .5)], (0, 0, 0), X, STEEL, 40), turn([(4.0, .5), (4.0, 0)], (0, 0, 0), X, GLASS, 20)]
    m += [block((.5, 0, s*.98), (.9, 1.0, .1), EDGE, .03) for s in (-1, 1)]
    for k in range(6):
        a = math.radians(30 + 60*k); d, t = A(0, math.cos(a), math.sin(a)), A(0, -math.sin(a), math.cos(a)); P = [A(x, 0, 0) + d*r*1.004 + t*w for x, w in ((1.9, 0), (2.05, .19), (4.0, .19), (4.15, 0), (4.0, -.19), (2.05, -.19))]
        m.append(solid(P, [tuple(range(6))], GLASS))
    return m, None, 0, 0
def stock():
    o = [(0, 1.3), (-1.8, 1.4), (-17.0, 1.9), (-17.6, 1.4), (-17.6, -8.6), (-17.0, -9.2), (-15.6, -9.0), (-1.8, -1.5), (0, -1.3)]; h = [(-2.2, .3), (-3.6, .45), (-15.6, .8), (-16.0, .4), (-16.0, -6.6), (-15.7, -7.0), (-15.0, -6.9), (-3.0, -.8), (-2.2, -.4)]
    m = plateout(o, 'y', (0, 0, 0), 1.8, DARK, h) + [block((-17.9, 0, -3.6), (.9, 2.7, 11.2), RUB, .25)] + [block((-18.4, 0, .9-k*1.0), (.2, 2.3, .4), RUB, .05) for k in range(10)]
    return m + [turn([(-1.6, 1.0), (1.6, 1.0), (1.6, 0)], (.7, 0, 0), Z, STEEL, 28), block((2.0, 0, 0), (1.6, 2.6, 2.4), DARK, .2)], None, 0, 0

def move(ms, to, k): return [(v*k + to, t, u, x, n) for v, t, u, x, n in ms]
def reticle(shot, c, r, ring, k, to):
    m = pic(r*2*k, r*2*k); o = m.shape[0]//2, m.shape[1]//2; cv2.circle(m, (o[1], o[0]), max(2, int(o[0]*(.09 if ring else .13))), 255, -1, cv2.LINE_AA)
    if ring:
        R = int(o[0]*.62); cv2.circle(m, (o[1], o[0]), R, 255, max(2, int(o[0]*.07)), cv2.LINE_AA)
        for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0)): cv2.line(m, (int(o[1]+a*R), int(o[0]+b*R)), (int(o[1]+a*R*1.28), int(o[0]+b*R*1.28)), 255, max(2, int(o[0]*.07)), cv2.LINE_AA)
    shot.glow(m, to + c*k, RT, Z, RED, 1.1)
ITEMS = [('Holographic Sight', 'Top. Big window, ring and dot.', holo, (-1, .75, .42), 1), ('Open Red Dot', 'Top. Light, low, wide open.', kobra, (-1, .75, .42), 1), ('Pistol Dot', 'Top of the slide.', mini, (-1, .75, .45), 1),
         ('Laser Box', 'Side. Laser and lamp in one.', laser, (1, .62, .55), 1), ('Foregrip', 'Under. Steadier in two hands.', grip, (-.7, 1, .25), 1), ('Rifle Suppressor', 'Muzzle. Quiet, tighter.', can, (.75, 1, .35), 1),
         ('Pistol Suppressor', 'Muzzle. Pistol size.', lambda: can(12, 1.45), (.75, 1, .35), 1), ('Flash Hider', 'Muzzle. Hides the flash.', birdcage, (.65, 1, .4), 1), ('Folding Skeleton Stock', 'Back. Less kick.', stock, (-.6, 1, .25), 1)]
def item(i):
    n, say, f, way, _ = ITEMS[i]; ms, c, r, ring = f(); V = np.concatenate([m[0] for m in ms]); mid = (V.min(0) + V.max(0))/2; R = np.linalg.norm(V - mid, axis=1).max()
    s = Shot('pistol'); e = mid + unit(A(*way))*R*4.6; s.cam = (tuple(e), tuple(mid), 29); f_ = unit(mid - e); s.e, s.f = e, f_; s.r = unit(np.cross(f_, Z)); s.u = np.cross(s.r, f_)
    s.bare = True; s.more = ms
    if c is not None: reticle(s, c, r, ring, 1, A(0, 0, 0))
    return s.draw()
Q.KEEP.update(super=(6.176, 0, 3.867), chaingun=(3.003, 0, 6.02), rocket=(3.933, 0, 7.597), plasma=(2.994, 0, 5.597), bfg=(1.925, 0, 7.186))
Q.CAM.update(shotgun=((-31, 11, 21), (7, 1.0, 3), 29), pistol=((-23, 8.5, 15.5), (1, 1.4, 2.3), 29), super=((-31, 11, 23), (7, 1, 3), 29), chaingun=((-38, 12, 35), (7, 1, 10), 31), rocket=((-48, 15, 38), (0, 2, 12.5), 31), plasma=((-37, 12, 35), (7, 1, 11.5), 31), bfg=((-56, 17, 47), (-2, 1, 16), 31))
TOP = dict(pistol=(-.26, 4.22, mini, .92), shotgun=(17.4, 4.03, kobra, 1.05), super=(16.9, 5.9, kobra, 1.05), chaingun=(8.3, 14.85, holo, 1.1), rocket=(1.25, 15.55, holo, 1.15), plasma=(10.3, 15.4, holo, 1.1), bfg=(6.96, 21.35, holo, 1.3))
def metal(s, a, b, w, n, col):
    u = unit(b - a); nn = unit(np.cross(RT, u)); nn = nn if nn[2] > 0 else -nn; L = np.linalg.norm(b - a) - .5; C = (a + b)/2 + nn*.12
    s.more += screen(C, w, L, RT, u, nn, rim=.14, deep=.3, c=.25); m = pic(w, L); hh = min(L*78, w*84/max(.9, wide(n, 1))); num(m, n, w*50, (L*100-hh)/2, hh, mid=True); s.glow(lines(m), C + nn*.02, RT, u, col)
def plate(s, C, k, n, spare, col, gauge=None, foot=None):
    w, h = 4.3*k, (2.9 if gauge is not None else 2.3)*k; s.more += screen(C, w, h, rim=.3*k, deep=.55*k, c=.45*k); z = 100*k
    if foot is not None: s.more += [bar(foot, C - BACK*.4*k - UP*h*.3, .9*k, .4*k, EDGE)]
    m = pic(w, h); cv2.polylines(m, [np.round(np.array(octo(w*100 - 24*k, h*100 - 24*k, 38*k)) + (w*50, h*50)).astype(np.int32)], True, 170, max(3, int(5*k)), cv2.LINE_AA)
    y = .36*z if gauge is not None else .5*z
    if spare is None: num(m, n, w*50, y, 1.35*z, mid=True)
    else:
        hh = min(1.3*z, 1.75*z/wide(n, 1)); num(m, n, w*30, y + (1.3*z-hh)/2, hh, mid=True); cv2.line(m, (int(w*57), int(y+.1*z)), (int(w*57), int(y+1.2*z)), 110, 3); num(m, spare, w*77, y+.42*z, min(.5*z, 1.1*z/wide(spare, 1)), 190, mid=True)
    if gauge is not None:                                       # the tube of light, inside the plate: it drains
        x0, x1, y0, y1 = int(.32*z), int(w*100-.32*z), int(h*100-.92*z), int(h*100-.42*z); cv2.rectangle(m, (x0, y0), (x1, y1), 120, 3); q = int(x0 + (x1-x0)*gauge); t = np.linspace(.55, 1, max(1, y1-y0-12))
        m[y0+6:y1-6, x0+6:q] = (np.sin(np.linspace(.35, 2.8, y1-y0-12))[:, None]*255).astype(np.uint8); cv2.line(m, (q, y0+4), (q, y1-4), 255, max(3, int(7*k)))
    s.glow(lines(m), C + BACK*.02, RT, UP, col)
def gun(a):
    g, fit = a; s = Shot(g); YEL, BLU = (255, 214, 40), GREEN
    if fit:
        x, z, f, k = TOP[g]; ms, c, r, ring = f(); s.more += move(ms, A(x, 0, z), k); reticle(s, c, r, ring, k, A(x, 0, z))
    if g == 'shotgun': metal(s, A(1.2, 0, 2.55), A(5.8, 0, 4.02), 2.7, '6', GREEN)
    if g == 'super': metal(s, A(1.6, 0, 4.15), A(5.4, 0, 5.4), 2.2, '1', YEL)
    if g == 'pistol':
        k = .7; w, h = 3.3*k, 1.75*k; C = A(-1.6, 4.6, 5.6) if fit else A(-2.6, 0, 6.7); m = pic(w, h); m[:] = 38; q = int(9*k); col = GREEN if fit else ORANGE; cv2.rectangle(m, (q, q), (m.shape[1]-q, m.shape[0]-q), 150, 3)
        for x in (q, m.shape[1]-q):
            for y in (q, m.shape[0]-q): cv2.line(m, (x, y), (x + (1 if x == q else -1)*28, y), 255, 8); cv2.line(m, (x, y), (x, y + (1 if y == q else -1)*28), 255, 8)
        num(m, '11' if fit else '4', w*50, 40*k, 98*k, mid=True); s.glow(lines(m), C, RT, UP, col)
        if fit: b = C + RT*w*.5 - UP*h*.5; p = A(-.4, 1.45, 3.6); s.line(b, p, col, 2); d = pic(.35, .35); cv2.circle(d, (17, 17), 12, 255, -1, cv2.LINE_AA); s.glow(d, p + BACK*.1, RT, UP, col)
        else: base = A(-2.6, 0, 4.7); [s.line(base + A(0, y*.2, 0), C - RT*w*.34*y - UP*h*.5, tuple(c*.35 for c in col), 1) for y in (1, -1)]
    if g == 'chaingun': plate(s, A(-4.6, 0, 12.2), 1.2, '64', '136', GREEN, foot=A(-1.5, 0, 11.2))
    if g == 'rocket': plate(s, A(-9.5, 4.2, 15.5), 1.25, '2', '36', ORANGE, foot=A(-7, 3.4, 13.4))
    if g == 'plasma': plate(s, A(-4.2, 0, 13.1), 1.0, '28', None, GREEN, .7, foot=A(-1, 0, 12.6))
    if g == 'bfg': plate(s, A(-19, 0, 18.6), 1.15, '2', None, RED, .16, foot=A(-17, 0, 16))
    return s.draw()
_draw = Shot.draw
def draw(s):                                                    # an attachment by itself has no gun behind it
    if not getattr(s, 'bare', 0): return _draw(s)
    keep = os.path.exists; mr = mesh.read_md3; os.path.exists = lambda f: False if str(f).endswith('.md3') else keep(f); mesh.read_md3 = lambda *a: []
    try: return _draw(s)
    finally: os.path.exists, mesh.read_md3 = keep, mr
Shot.draw = draw
def sheet(ims, names, says, cols, out):
    ft = lambda s, b=500: (lambda f: (f.set_variation_by_axes([b, 100]), f)[1])(ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf', s)); G, T = 20, 104; R = -(-len(ims)//cols)
    S = Image.new('RGB', (cols*W + (cols+1)*G, R*(H+T) + (R+1)*G), (10, 11, 14)); d = ImageDraw.Draw(S)
    for i, m in enumerate(ims): x, y = G + i % cols*(W+G), G + i//cols*(H+T+G); d.text((x+6, y+4), names[i], font=ft(44, 700), fill=(240, 242, 245)); d.text((x+6, y+58), says[i], font=ft(30), fill=(165, 172, 182)); S.paste(m, (x, y+T))
    S.save(out, quality=90); print(out, S.size)
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex:
        if OUTS[0] != '-': sheet(list(ex.map(item, range(9))), [i[0] for i in ITEMS], [i[1] for i in ITEMS], 3, OUTS[0])
        L = [('pistol', 0), ('pistol', 1), ('shotgun', 1), ('super', 1), ('chaingun', 1), ('rocket', 1), ('plasma', 1), ('bfg', 1)]
        sheet(list(ex.map(gun, L)), ['Pistol, no sight', 'Pistol, with a dot', 'Shotgun', 'Super Shotgun', 'Chaingun', 'Rocket Launcher', 'Plasma Rifle', 'BFG 9000'],
              ['Box over the gun', 'Box slides left, line flashes', 'Number in the metal', 'Number in the metal', 'Plate, low at the back', 'Plate, left of the sight', 'Plate with the draining tube', 'Plate with the draining tube'], 4, OUTS[1])
