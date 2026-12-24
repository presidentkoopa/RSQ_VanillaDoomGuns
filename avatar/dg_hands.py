"""Doomguy's own hands on the guns: the first body's gauntlets, which the set has on every gun in every pose (forge2/suit.py), in Doomguy's colours.

lillwasa's Doomguy has no fingers (15 bones, the fist is part of the forearm), so the set's gloves stood in for his hands: a bare hand a third the width
of the sleeve it came out of. The owner, 2026-12-22: "super tiny compared to the marine, and obviously not the right hands".

    recolour(slayer.png, doomguy.png, box) -> the gauntlet's part of the first body's picture, its plates in the green (or blue) of Doomguy's armour,
                                             its trim and cloth the same colour, dark. Everything outside the box is black: no model uses it.
    blocks(modeldef)                       -> the same MODELDEF blocks again, with that picture, eight frames on (I to P for A to H)
"""
import re, colorsys
import numpy as np
from PIL import Image

BOX = (340, 236, 640, 432)             # where the gauntlet's models take their colour from in models/rsqav/rsqav.png (their UVs, and a margin)
SKINS = {'rsqav.png': 'rsqav_dg.png', 'rsqav_blue.png': 'rsqav_dg_blue.png'}
ON = 8                                 # frames on: A to H are the first body's

def _hsv(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx = a.max(-1); mn = a.min(-1); d = mx - mn
    h = np.zeros_like(mx); k = d > 1e-6
    i = k & (mx == r); h[i] = ((g - b)[i] / d[i]) % 6
    i = k & (mx == g) & (mx != r); h[i] = (b - r)[i] / d[i] + 2
    i = k & (mx == b) & (mx != r) & (mx != g); h[i] = (r - g)[i] / d[i] + 4
    return h / 6.0, np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0), mx
def _rgb(h, s, v):
    i = np.floor(h * 6).astype(int) % 6; f = h * 6 - np.floor(h * 6); p = v * (1 - s); q = v * (1 - f * s); t = v * (1 - (1 - f) * s)
    r = np.choose(i, [v, q, p, p, t, v]); g = np.choose(i, [t, v, v, q, p, p]); b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], -1)

def armour(doomguy):
    """the colour of Doomguy's plates: the middle hue, saturation and brightness of what is coloured on his body's part of the picture"""
    a = np.asarray(Image.open(doomguy).convert('RGB').crop((0, 0, 1024, 1024)), float) / 255
    h, s, v = _hsv(a); k = (s > 0.25) & (v > 0.15)
    return float(np.median(h[k])), float(np.median(s[k])), float(np.percentile(v[k], 80))      # (the lit side: his sleeve is seen from above, in the light)

def recolour(slayer, doomguy, out, BOX=BOX):
    A = Image.open(slayer).convert('RGB'); a = np.asarray(A.crop(BOX), float) / 255
    H, S, V = armour(doomguy); h, s, v = _hsv(a)
    plate = (h > 0.17) & (h < 0.50) & (s > 0.10)                   # the green plates
    pv = np.median(v[plate & (v > 0.1)])
    # the plates as his armour; trim and cloth the same hue, dark: the glove his own picture has (a dark green one, on the body's sheet)
    nh = np.full(h.shape, H); ns = np.where(plate, np.clip(s / max(np.median(s[plate]), 1e-3) * S, 0, 1), S * 0.8)
    nv = np.where(plate, np.clip(v / pv * V, 0, 1), np.clip(v * 0.50 + 0.03, 0, 1))
    o = Image.new('RGB', A.size, (0, 0, 0)); o.paste(Image.fromarray((_rgb(nh, ns, nv) * 255 + 0.5).astype(np.uint8)), BOX[:2]); o.save(out, optimize=False)
    return (H, S, V)

def blocks(text):
    """every block that wears the first body's picture, again for Doomguy"""
    out = []
    for m in re.finditer(r'Model (\S+)\s*\{(.*?)\n\}', text, re.S):
        b = m.group(2)
        if 'Path "models/rsqav"' not in b: continue
        sk = re.search(r'SurfaceSkin 0 0 "([^"]+)"', b)
        if not sk or sk.group(1) not in SKINS: continue
        nb = b.replace(sk.group(0), 'SurfaceSkin 0 0 "%s"' % SKINS[sk.group(1)])
        def on(f):
            l = f.group(2); assert l in 'ABCDEFGH', f.group(0)
            return 'FrameIndex %s %s' % (f.group(1), 'ABCDEFGHIJKLMNOP'[ord(l) - 65 + ON])
        nb2 = re.sub(r'FrameIndex (\S+) (\S)(?= )', on, nb); assert nb2 != nb
        out.append('Model %s\n{%s\n}\n' % (m.group(1), nb2))
    return out

def sprites(text):
    """the sprite frames those blocks stand on: (the frame there is, the one to add)"""
    s = set()
    for b in blocks(text):
        for f in re.finditer(r'FrameIndex (\S+) (\S) ', b): s.add((f.group(1) + 'ABCDEFGH'[ord(f.group(2)) - 65 - ON] + '0', f.group(1) + f.group(2) + '0'))
    return sorted(s)

def kept(text, sprite):
    """the free hand's own pictures again, on the body's hand pieces: what is drawn for the other hand on a steadied gun that has no place for it
    (RSQ Avatar's handler.zs, KeptHand). `text` already has Doomguy's blocks in it."""
    out = []
    for m in re.finditer(r'Model (\S+_FreeHand)\s*\{(.*?)\n\}', text, re.S):
        if ('FrameIndex %s ' % sprite) not in m.group(2): continue
        b = m.group(2); assert b.count('Scale -1.0 1.0 1.0') == 1
        b = b.replace('Scale -1.0 1.0 1.0', 'Scale 1.0 1.0 1.0')       # it rides the main controller there: RSQ Avatar's armlayer.zs says why
        for c in ('RSQAV_HandL', 'RSQAV_HandR'): out.append('Model %s\n{%s\n}\n' % (c, b))
    return out

# ---- the hand that holds something for another mod (RSQ Avatar's handler.zs Hold, HeldHand): a paddle, a joystick, a cue
HELD = 'VDXH'                          # the picture's name: frames A to H the first body's eight poses in Doomguy's green, I to P in his blue
HELD_BOX = (340, 216, 840, 432)        # where the first body's own two hand pieces take their colour from (hand_l reaches further right than the gauntlets)
HELD_SKINS = ('rsqav_dgh.png', 'rsqav_dgh_blue.png')
def held(avatar_text):
    """the first body's hand pieces again in Doomguy's colours, on the body's hand pieces: what Doomguy shows while his hand holds something. His own
    hand has no fingers and is a third the width of his sleeve; on the guns he wears these gauntlets, so he wears them here."""
    out = []
    for c in ('RSQAV_HandL', 'RSQAV_HandR'):
        m = [m for m in re.finditer(r'Model %s\s*\{(.*?)\n\}' % c, avatar_text, re.S) if 'FrameIndex RQAV A ' in m.group(1)]; assert len(m) == 1, c
        for k, skin in enumerate(HELD_SKINS):
            b = m[0].group(1); assert b.count('Skin 0 "rsqav.png"') == 1
            b = b.replace('Skin 0 "rsqav.png"', 'Skin 0 "%s"' % skin)
            b = re.sub(r'\n[^\n]*FrameIndex RQAV [^A-H] [^\n]*', '', b)                # (the hand signs, I and J since 2026-12-24: hold.py puts them on, Q to T)
            b = re.sub(r'FrameIndex RQAV (\S)(?= )', lambda f: 'FrameIndex %s %s' % (HELD, 'ABCDEFGHIJKLMNOP'[ord(f.group(1)) - 65 + k * ON]), b); assert b.count(HELD) == 8
            out.append('Model %s\n{%s\n}\n' % (c, b))
    return out
