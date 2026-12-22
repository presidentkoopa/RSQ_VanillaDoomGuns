"""Whether a hand really holds a gun's grip. gun.py asks this of every hand it seats, and a build with a grip that fails stops there.

Counting fingers is not enough: a fist closed beside a grip touches it with all five, and its index finger can still be on the trigger.
So a grip is refused when any of these is wrong, and the line says which and by how much:

    the palm        lies on the grip: the nearest of its own face within 3 mm
    the fingers     go round it: the one that gets furthest touches no more than 5 mm short of the grip's middle, seen from the palm
    the thumb       goes round the other way: its end bone at least 3 mm past the middle; and it has somewhere to go at all, not every
                    way of it starting inside the gun
    the trigger     the index finger's pad within 8.5 mm of it
    sinking         no bone more than 12 % inside
    the forearm     within 40 degrees of the way the design says it comes from, for a hand that has one
                    (a wrist that bends is bent first)
    the whole seat  scored above zero by the solver

Where the two "round" numbers come from (2026-12-22, tests/run_grips.py): over five good grips the best finger was -1.6 mm or better
and the thumb 9 mm or more; the bad ones had a finger 19 mm short or a thumb between 0.4 mm past and 20 mm short.
"""
import math

import numpy as np

PALM, SINK, PAD, ARM, FINGER, THUMB = .30, .12, .85, 40, -.50, .30


def judge(hand, solids, grip, seat, closed, dist):
    """[(ok, what)] and the numbers. `solids`, `grip` as the right hand sees them (mirrored for a left hand); dist(points) -> cm to the gun."""
    from .hand import FINGERS, _unit
    R, t = seat
    out, num = [], {}
    P = hand.place(closed)
    skin = {k: hand.all_skin[k] @ (R @ a).T + R @ b + t for k, (a, b) in P.items()}
    palm = hand.all_skin[None]
    face = palm[palm[:, 1] > np.percentile(palm[:, 1], 70)] @ R.T + t
    num['palm'] = float(dist(face[::3]).min())
    out.append((num['palm'] < PALM, 'the palm is %.1f mm off it (3 allowed)' % (num['palm'] * 10)))
    K = _unit(np.asarray(grip.up, float))
    N = R[:, 1] - K * (R[:, 1] @ K)                               # out of the palm, square to the handle
    N = _unit(N)
    at = np.asarray(grip.at, float)
    four = [f for f, _ in FINGERS if f != 'thumb' and not (f == 'index' and grip.trigger is not None)]
    num['past'] = {}
    for f in four:
        end = np.concatenate([skin[(f, 1)], skin[(f, 2)]])
        d = dist(end[::2]) < .20
        num['past'][f] = round(float(((end[::2] - at) @ N)[d].max()), 2) if d.any() else -9.0
    b = max(num['past'], key=num['past'].get)
    out.append((num['past'][b] > FINGER, 'the %s finger gets furthest round it: %.1f mm %s the middle (up to 5 short allowed)' % (b, abs(num['past'][b]) * 10, 'past' if num['past'][b] > 0 else 'short of')))
    seen = getattr(hand, 'seen', {})
    num['score'], num['thumb'] = seen.get('score', 0.0), bool(seen.get('thumb', True))
    out.append((num['thumb'], 'the thumb %s' % ('has room' if num['thumb'] else 'has nowhere to go: every way it can lie starts inside the gun. Give the web of the hand about 3 cm of open space above the back '
                                                'of the grip, and keep the body just above the grip no wider than the grip')))
    num['over'] = float(hand.thumb_across(closed['thumb'], seat, grip.at))
    if num['thumb']:
        out.append((num['over'] > THUMB, 'the thumb is %.1f mm %s the middle (at least 3 past): %s' % (abs(num['over']) * 10, 'past' if num['over'] > 0 else 'short of', 'the hand is round it' if num['over'] > THUMB else 'a fist beside the grip, not a hold')))
    if grip.trigger is not None:
        num['pad'] = float(np.linalg.norm(hand.pad('index', closed, seat) - np.asarray(grip.trigger, float)))
        out.append((num['pad'] < PAD, 'the index finger is %.1f mm from the trigger (8.5 allowed)' % (num['pad'] * 10)))
    keep, hand.skin = hand.skin, hand.all_skin
    deep = hand.deepest(solids.solid_at, seat, closed)
    hand.skin = keep
    w = max(deep, key=deep.get)
    num['sink'] = deep[w]
    out.append((deep[w] < SINK, 'deepest %.0f%% of %s inside (12 allowed)' % (100 * deep[w], 'the palm' if w is None else '%s joint %d' % (w[0], w[1] + 1))))
    if grip.arm is not None:
        if grip.bends:                                            # its wrist bends: what is left when it has done what it can
            from .hand import wrist_to
            num['arm'] = math.degrees(math.acos(np.clip(wrist_to(R, grip.arm)[2], -1, 1)))
        else:
            num['arm'] = math.degrees(math.acos(np.clip(-R[:, 0] @ _unit(np.asarray(grip.arm, float)), -1, 1)))
        out.append((num['arm'] < ARM, 'the forearm is %.0f degrees from where it should come from (40 allowed)' % num['arm']))
    out.append((num['score'] > 0, 'the seat scored %.1f (over 0)' % num['score']))
    return out, num
