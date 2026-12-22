"""The scout reads a mod as it is written: DECORATE and ZScript, a parent's states, a number given in MAPINFO, a level in text, a wad inside a pk3, a texture made of patches.
    $F2PY tests/run_scout.py"""
import io
import os
import struct
import sys
import tempfile
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from PIL import Image  # noqa: E402
from forge2 import scout  # noqa: E402


def png(c, s=(20, 12)):
    b = io.BytesIO()
    Image.new('RGBA', s, c).save(b, 'PNG')
    return b.getvalue()


def wad(lumps):
    d, t = b'', b''
    for n, x in lumps:
        t += struct.pack('<ii8s', 12 + len(d), len(x), n.encode())
        d += x
    return b'PWAD' + struct.pack('<ii', len(lumps), 12 + len(d)) + d + t


DEC = '''// actor NotThis : Weapon { }
ACTOR BaseGun : Weapon { Weapon.SlotNumber 3
  States { Ready: GUNA A 1 A_WeaponReady Loop
  Fire: GUNA BC 2 Bright A_FireBullets(1, 1, 1, 5) Goto Ready
  Spawn: GUNP A -1 Stop } }
actor "Tomb Gun" : BaseGun 9123 { Tag "Gun of the Tomb" /* Weapon.SlotNumber 9 */ Weapon.AmmoType "Clip" States { Spawn: TNT1 A 0 NoDelay
  TOMB A -1 Stop } }
actor TombGun : BaseGun 9123 { Tag "Gun of the Tomb" Weapon.AmmoType "Clip" States { Spawn: TNT1 A 0 NoDelay
  TOMB A -1 Stop } }
'''
ZS = '''version "4.5"
class Wand : DoomWeapon { Default { Tag "Wand"; Weapon.SlotNumber 1; Inventory.Icon "WANDI"; }
  States { Ready: WNDA A 1 A_WeaponReady(); Loop; Fire: WNDA B 4 { if (x) { A_Fire(); } } WNDA C 3; Goto Ready; Spawn: WNDP A -1; Stop; } }
extend class Wand { int x; States { AltFire: WNDA C 2; Stop; } }
class Lamp : Actor { States { Spawn: LAMP A 1; Loop; } }
'''
MAP = 'namespace="zdoom"; thing { x = 1; y = 2; type = 9123; } thing { x=1; y=1; type = 777; } ' + 'sidedef { sector = 0; texturemiddle = "SANDWALL"; } ' * 9 + 'sector { texturefloor = "GRAVEL"; textureceiling = "F_SKY1"; heightceiling = 8; }'
d = tempfile.mkdtemp()
p = os.path.join(d, 'mod.pk3')
with zipfile.ZipFile(p, 'w') as z:
    z.writestr('DECORATE.txt', DEC), z.writestr('zscript/wand.zs', ZS), z.writestr('MAPINFO', 'DoomEdNums { 777 = Wand }')
    for n, c in dict(GUNAA0='red', GUNAB0='green', GUNAC0='blue', GUNPA0='gray', TOMBA0='gold', WNDAA0='brown', WNDAB0='brown', WNDAC0='brown', WNDPA0='brown').items():
        z.writestr('sprites/guns/%s.png' % n, png(c))
    z.writestr('graphics/WANDI.png', png('white')), z.writestr('patches/HALF.png', png((200, 150, 80), (32, 64))), z.writestr('flats/GRAVEL', bytes(4096))
    z.writestr('TEXTURES', 'WallTexture "SANDWALL", 64, 64\n{\n  Patch "HALF", 0, 0\n  Patch "HALF", 32, 0 { FlipX }\n}\n')
    z.writestr('maps/tomb1.wad', wad([('TOMB1', b''), ('TEXTMAP', MAP.encode()), ('ENDMAP', b'')]))
W = {w['name']: w for w in scout.main([p], os.path.join(d, 'out'))}
bad = []


def want(ok, what):
    print('  %s  %s' % ('ok  ' if ok else 'FAIL', what))
    if not ok:
        bad.append(what)


want(set(W) >= {'BaseGun', 'TombGun', 'Wand'} and 'NotThis' not in W and 'Lamp' not in W, 'finds the weapons, and only them: ' + ', '.join(W))
want(W['TombGun']['held'] == ['GUNAA', 'GUNAB', 'GUNAC'] and W['TombGun']['pickup'] == ['TOMBA'], "takes its parent's held frames and its own pickup: %s %s" % (W['TombGun']['held'], W['TombGun']['pickup']))
want(W['TombGun']['slot'] == '3' and W['TombGun']['title'] == 'Gun of the Tomb', "its parent's slot, its own tag, and nothing out of a comment")
want(W['Wand']['held'] == ['WNDAA', 'WNDAB', 'WNDAC'], 'ZScript with code between the frames: %s' % W['Wand']['held'])
want(W['TombGun']['maps'] == ['TOMB1'] and W['Wand']['maps'] == ['TOMB1'], 'the level that has it, by number in the script or in MAPINFO')
want(all(os.path.exists(os.path.join(d, 'out', n)) for n in ('weapons.png', 'places.png', 'walls.png', 'colours.png', 'scout.md')), 'every sheet is there')
want('SANDWALL' in open(os.path.join(d, 'out', 'scout.md')).read().split('Most used textures')[1].split('not found')[0], 'a wall made of patches is put together')
print('SCOUT FAILED' if bad else 'SCOUT ok')
sys.exit(bool(bad))
