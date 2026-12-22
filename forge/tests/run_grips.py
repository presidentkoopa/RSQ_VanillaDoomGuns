"""Gun grips: the good ones pass, the bad ones are refused and say why, the C loops answer as the Python does, and two sets do not share
sprites.   $F2PY tests/run_grips.py [-v]"""
import dataclasses
import importlib.util
import os
import sys
import time

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, ROOT)
from forge2 import contract, fast, grid, grips, gun, hand as H, hold, make, smooth  # noqa: E402

HAND = H.Hand(H.SKELETON)
ok = True


def mark(good, what):
    global ok
    ok &= bool(good)
    print('  %s  %s' % ('ok  ' if good else 'FAIL', what), flush=True)


def seat(G0, gr):
    left = gr.hand == 'L'
    G, q = (make.MirrorGrid(G0), make.mirror_grip(gr)) if left else (G0, gr)
    t = time.time()
    try:
        s, closed = HAND.seat_on(G, q)
    except ValueError as e:
        return None, None, [(False, str(e))], 0, time.time() - t
    took = time.time() - t
    rep, _ = grips.judge(HAND, G, q, s, closed, hold.Shape(G0, left).dist)
    return s, closed, rep, sum(bool(HAND.close(k, G.solid_at, s, *closed[k][3:])[1]) for k, _ in H.FINGERS), took


def case(name, G0, gr, good):
    s, closed, rep, touch, took = seat(G0, gr)
    held = all(a for a, _ in rep)
    why = '; '.join(w.split(':')[0] if len(w) > 90 else w for a, w in rep if not a)
    mark(held == good, '%-42s %s in %.1f s (fingers that touch, all the old check asked: %d)%s' % (name, 'holds' if held else 'refused', took, touch, '' if held else ': ' + why))
    if '-v' in sys.argv:
        for a, w in rep:
            print('            %s %s' % ('  ' if a else '!!', w))
    return s, closed


def cubes(solids):
    return grid.from_md3('x', [('p%d' % i, v, t, None) for i, (p, v, t) in enumerate(solids)])


def boxes(L):
    s = smooth.Shop()
    for b in L:
        s.box('body', 'steel', *b)
    return cubes(s.solids())


def main():
    g = gun.load_design(os.path.join(ROOT, 'examples', 'uac_rifle.py')).guns[0]
    shop = smooth.Shop()
    g.build(shop)
    sol = shop.solids()
    near = lambda c, part: [q for q in sol if ((q[0] == 'mag') if part == 'mag' else q[0] != 'shell') and np.all(q[1].min(0) < np.array(c) + 14) and np.all(q[1].max(0) > np.array(c) - 14)]
    for k, gr in g.grips.items():
        case('rifle, %s' % k, cubes(near(gr.at, k)), gr, True)
    m = g.grips['main']
    G = cubes(near(m.at, 'main'))
    spec = importlib.util.spec_from_file_location('tp', os.path.join(ROOT, 'examples', 'test_pistol.py'))
    tp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tp)
    w = tp.build()
    for k, gr in w.grips.items():
        case('test pistol, %s' % k, w.grid, gr, True)
    A = dict(at=(0, 0, -5), up=(.25, 0, .97), ahead=(1, 0, 0))
    good = [(-2.4, 2.4, -1.3, 1.3, -10, -.5), (-3, 16, -1.2, 1.2, 0, 3), (3.0, 3.4, -.3, .3, -3, 0)]
    case('a plain box pistol', boxes(good), contract.Grip(trigger=(3.4, 0, -1.4), **A), True)
    case('BAD: trigger 10.6 cm ahead', G, dataclasses.replace(m, trigger=tuple(np.array(m.trigger) + (4.6, 0, 0))), False)
    case('BAD: solid tail over the web of the hand', boxes(good + [(-9, -2, -1.6, 1.6, -3.2, 3)]), contract.Grip(trigger=(3.4, 0, -1.4), **A), False)
    case('BAD: body 6 cm wide just over the grip', boxes([good[0], (-6, 16, -3, 3, -2.2, 3), good[2]]), contract.Grip(trigger=(3.4, 0, -3.4), **A), False)
    case('BAD: grip 9 cm thick', boxes([(-2.4, 2.4, -4.5, 4.5, -10, 0)]), contract.Grip(**A), False)
    # ---- the C loops and the Python ones
    if fast.lib() is None:
        print('        no C compiler here: the plain solver was used throughout, and nothing to compare')
    else:
        a = HAND.seat_on(G, m)
        t = time.time()
        keep, fast._lib = fast._lib, None
        b = HAND.seat_on(G, m)
        slow = time.time() - t
        fast._lib = keep
        mark(a[1] == b[1] and np.array_equal(a[0][0], b[0][0]) and np.array_equal(a[0][1], b[0][1]), 'the C loops give the very same seat and fingers as the Python (which took %.0f s)' % slow)
    # ---- sprite letters
    S = lambda p, l='': gun.letters(gun.Set('x', p, [], letters=l))
    mark(S('RSBR') == S('RSVP') == 'RS', 'a set that says nothing keeps the letters it always had: RS')
    a = gun.other_letters('RSVP')
    mark(S('RSVP', a) == a != 'RS', 'Set(letters=%r) gives RSVP its own, so it can be loaded beside RSBR' % a)
    print('GRIPS ok' if ok else 'GRIPS FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
