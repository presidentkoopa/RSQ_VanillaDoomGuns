"""The set, built, as he gets it.    F2_GAUNTLETS=<Vanilla_Doom_VR_0.99.3.pk3> python -m forge2.gun examples/vanilla/set.py -o out
    python examples/vanilla/pack.py out/Vanilla_Doom_VR.pk3 <the newest RSQ_Avatar.pk3> <new.pk3> <build number> [RSQ_VanillaDoomGuns at main]

guns/with_avatar.py of RSQ_VanillaDoomGuns puts the avatar in and dresses the pack (Avatar session, 2026-12-23: that script is the way, and it refuses a set without the guest in its kit)."""
import os
import subprocess
import sys
import zipfile


def main(src, avatar, out, number, tools='/tmp/vdg'):
    tmp = out + '.plain_set'
    with zipfile.ZipFile(src) as z, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as o:
        for i in z.infolist():
            d = z.read(i)
            if i.filename == 'MENUDEF.txt':
                a = b'Title "VANILLA DOOM VR"'
                assert d.count(a) == 1, 'the menu has another title'
                d = d.replace(a, b'Title "VANILLA DOOM VR  %s"' % number.encode())
            o.writestr(i, d)
    subprocess.check_call([sys.executable, 'guns/with_avatar.py', os.path.abspath(tmp), os.path.abspath(avatar), os.path.abspath(out), '--doomguy'], cwd=tools)
    os.remove(tmp)
    print(out, '%.0f MB' % (os.path.getsize(out) / 1e6))


if __name__ == '__main__':
    main(*sys.argv[1:])
