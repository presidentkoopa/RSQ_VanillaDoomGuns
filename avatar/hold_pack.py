# hold_pack.py <a pack that is dressed already> <out.pk3>
# Puts what a hand that holds something needs into a pack made before 2026-12-23 09:40 (0.99.6 and before), without building any gun:
# the bridge as it is here (HeldHand), and Doomguy's hand that holds (dress.held: two pictures, the blocks, the sprite frames).
# The pack's RSQ Avatar must have Hold and HeldHand: put it in first with RSQ_UBQSeries Avatar/tools/into_pack.py.
import os, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dress
src, out = sys.argv[1:3]
z = zipfile.ZipFile(src)
assert b'HeldHand' in z.read('zscript/rsqav/handler.zs'), 'this pack\'s RSQ Avatar has no HeldHand: Avatar/tools/into_pack.py <pack> <out> zscript/rsqav/handler.zs first'
new = dress.held(z, z.read('MODELDEF.vdvrav').decode())
B = os.path.join(HERE, 'bridge')
for r, _, fs in sorted(os.walk(B)):
    for f in sorted(fs):
        n = os.path.relpath(os.path.join(r, f), B).replace(os.sep, '/'); assert n in z.namelist(), n
        new[n] = open(os.path.join(r, f), 'rb').read()
dress.rewrite(src, out, new); print(out, 'has the hand that holds:', len(new), 'files in or over')
