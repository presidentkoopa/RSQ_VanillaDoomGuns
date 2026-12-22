"""What each gun's effects cost: how many particles a shot makes, how many are alive at once, and how much of the picture they cover, all layers added up.

    $F2PY tests/fx_cost.py <pk3> [1|2] [Gun ...]          1 low, 2 max

On a headset the last number is the one that hurts: every see-through layer is painted again, for each eye. 1.0 = the whole view painted over once.
It does not depend on this machine: each particle is written down as it is made, and its place in a 90 degree view is worked out here."""
import os
import re
import shutil
import sys
import tempfile
import zipfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from forge2.robot import IWAD, Robot  # noqa: E402

GUNS = dict(Pistol=(3, 40), Shotgun=(3, 60), Super=(3, 60), Chaingun=(70, 60), Rocket=(3, 110), Plasma=(70, 60), Bfg=(3, 130), Rockets=(150, 60))        # Rockets: the trigger held, one blast on top of another
NAMES = 'SG SK D1 D2 F1 F2 MU F4 EC LX P6 P9 GB GL RD SP WI ST ST ST ST SU SU SU SU KB KT KE CH CH CH CH CL CL CL CL SL SL SL SL GS GS GS GS GW DT RG'.split()   # as in kit/fx.zs
WALL = 300                                                   # how far the wall is: a rocket's blast at a fair distance


SCENE = """version "4.6"
class FxScene : StaticEventHandler
{
	override void WorldTick()
	{
		if (level.maptime != 6) return;
		let p = players[consoleplayer].mo; FLineTraceData d;
		p.LineTrace(p.angle, 4000, 0, TRF_THRUACTORS, 40, 0, 0, d);
		if (d.HitType == TRACE_HitWall) p.SetOrigin((d.HitLocation.xy - (cos(p.angle), sin(p.angle)) * %d, p.pos.z), false);
		Console.Printf("WALL %%d %%.0f", d.HitType, d.Distance);
	}
}
""" % WALL


def logging(pk, to):
    """A copy of the set that writes every particle down."""
    with zipfile.ZipFile(pk) as a, zipfile.ZipFile(to, 'w') as b:
        for i in a.infolist():
            t = a.read(i)
            if i.filename.endswith('_fx.zs'):
                s = t.decode()
                k = '		level.SpawnParticle(q);'
                assert s.count(k) == 1
                t = s.replace(k, k + ' let me = players[consoleplayer].mo; Vector3 o = at - me.pos - (0, 0, 41); Vector2 a = Actor.RotateVector(o.xy, -me.angle), b = Actor.RotateVector(vel.xy, -me.angle); Console.Printf("PF %d %d %.1f %.1f %.1f %.2f %.3f %d %.2f %.2f %.2f", level.maptime, what, a.x, a.y, o.z, wide, grow, q.lifetime, b.x, b.y, vel.z);').encode()
            b.writestr(i.filename, t)


def cost(pk, gun, level):
    hold, after = GUNS[gun]
    d = tempfile.mkdtemp()
    f = os.path.join(d, 'x.pk3')
    logging(pk, f)
    w = os.path.join(d, 'w.pk3')
    with zipfile.ZipFile(w, 'w') as b:
        b.writestr('zscript.txt', SCENE), b.writestr('MAPINFO.txt', 'gameinfo { AddEventHandlers = "FxScene" }')
    z = zipfile.ZipFile(pk)
    P = re.search(r'class (\w+)_Game : EventHandler', ' '.join(z.read(n).decode(errors='replace') for n in z.namelist() if n.endswith('_extras.zs')))[1]
    r = Robot(IWAD, [f, w])
    r.hand('R', 0, r.gun()), r.hand('L', 0, (-.5, .9, .2, 30, 0, 0))
    r.do(10, 'right %s_%s' % (P, gun.replace('Rockets', 'Rocket')))
    r.press(60, 'attack', hold)
    log = r.run('c', 60 + hold + after, console='%s_ballistics %d; ' % (P.lower(), level), start='god; notarget')
    shutil.rmtree(d, ignore_errors=True)
    A = np.array([[float(x) for x in m] for m in re.findall(r'^PF (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) (\S+)', log, re.M)])
    if not len(A):
        return 0, 0, 0, 0
    t0, alive, cover, made, by = int(A[0, 0]), [], [], len(A), {}
    for t in range(t0, t0 + hold + after):
        a = t - A[:, 0]
        q = A[(a >= 0) & (a < A[:, 7])]
        a = (t - q[:, 0])[:, None]
        at = q[:, 2:5] + q[:, 8:11] * a
        size = np.maximum(0, q[:, 5] + q[:, 6] * a[:, 0])
        front = at[:, 0]
        ok = (front > 4) & (abs(at[:, 1]) < front + size) & (abs(at[:, 2]) < front + size)
        w = np.minimum(size[ok] / (2 * front[ok]), 1)
        for i, c in zip(q[ok, 1], w ** 2):
            by[NAMES[int(i)]] = by.get(NAMES[int(i)], 0) + c
        alive.append(len(q)), cover.append(float((w ** 2).sum()))
    if os.environ.get('SHOW'):
        print('   painted by:', ', '.join('%s %.1f' % (k, v) for k, v in sorted(by.items(), key=lambda x: -x[1])[:8]))
    return made, max(alive), max(cover), sum(cover)


if __name__ == '__main__':
    pk, level = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2
    print('%-9s %9s %9s %14s %14s' % ('', 'made', 'at once', 'painted over', 'in all'))
    for g in sys.argv[3:] or GUNS:
        print('%-9s %9d %9d %13.2fx %14.1f' % (g, *cost(pk, g, level)), flush=True)
