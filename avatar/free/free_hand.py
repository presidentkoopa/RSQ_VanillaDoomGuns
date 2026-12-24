# free_hand.py <pack.pk3> <out.pk3>
# THE FREE HAND, SO THAT OTHER MODS' LAYERS ON IT ARE THEIRS AGAIN (2026-12-24; his words: "i have a second offhand avatar hand, just above MY offhand, and my
# offhand changes color when i turn the wrist"). No gun is built: this patches a pack.
# WHY. VDVR_FreeHand was +DECOUPLEDANIMATIONS. The engine then takes the class's one BaseFrame model for EVERY layer that weapon calls, whatever its
# sprite (r_data/models.cpp FindModelFrame), and only the off-hand weapon can call a layer for the off hand. So every piece of Gun Cards' watch card (it
# comes up as you turn your wrist), a laser rod, any mod's layer there was drawn as ANOTHER WHOLE HAND in that layer's colour, a little above.
# NOW the same fingers come from the same model, but each pose is a sprite frame (MODELDEF.vdvrfree) and the engine blends from the pose it shows to the
# next STATE's pose: two states a pose, one to get there and one to stay. No A_ChangeModel on this weapon at all: that, too, reaches every layer.
import io, os, re, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import dress
from iqmlid import close
import swap
GUNS = ['pistol', 'shotgun', 'super', 'chaingun', 'rocket', 'plasma']                       # what a hand can hold something of (gun.zs InHand)
SKINS = ['', 'rsqav.png', 'rsqav_blue.png', 'rsqav_dg.png', 'rsqav_dg_blue.png']           # by suit
STEPS = 8
def poses(d):
    """[(clip, frame of the clip, frame of the model)]: the order the script counts in (Pose_)"""
    import struct
    h = struct.unpack('<27I', d[16:124]); T = d[h[4]:h[4] + h[3]]; A = {}
    for i in range(h[17]):
        a, f, n, r, l = struct.unpack('<IIIfI', d[h[18] + i * 20:h[18] + i * 20 + 20]); A[T[a:T.index(b'\0', a)].decode()] = (f, n)
    L = [('rest', k) for k in range(4)] + [('fist', 0), ('palm', 0), ('pinch', 0), ('pinch', 1)] + [(g + '_near', k) for g in GUNS for k in range(STEPS)] + [(g + '_carry', 0) for g in GUNS]
    for c, k in L: assert k < A[c][1], (c, k, A[c])
    return [(c, k, A[c][0] + k) for c, k in L]
def pic(suit, i): return 'VF%d%s' % (suit, 'ABCDEFGH'[i // 26]), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'[i % 26]
def shaded(c):                                                                          # the gloves have a picture a grip, with its own shadows (VDVR_Hand.Shaded)
    return c + '_hand.png' if c == 'fist' or c.endswith('_carry') else 'open_hand.png'
def modeldef(L):
    out = ['// Written by avatar/free/free_hand.py: do not edit. The free hand, a frame a pose, for the gloves (VF0) and each marine\'s gauntlets (VF1 to VF4).']
    for s in range(5):
        path, model = ('models/rsqav', 'vdvr_bones_right.iqm') if s else ('models/vdvr', 'hand_right.iqm'); groups = {}
        for i, (c, k, f) in enumerate(L): groups.setdefault((SKINS[s] if s else shaded(c), c if c.endswith('_carry') else ''), []).append((i, f))
        for (skin, carry), fr in groups.items():
            out += ['', 'Model VDVR_FreeHand', '{', '\tPath "%s"' % path, '\tModel 0 "%s"' % model, '\tSurfaceSkin 0 0 "%s"' % skin]
            if carry: g = carry[:-6]; out += ['\tPath "models/vdvr"', '\tModel 1 "%s_held%s.iqm"' % (g, 's' if s else ''), '\tSurfaceSkin 1 0 "%s.png"' % g, '\tModelsAreAttachments']
            out += ['\tScale -1.0 1.0 1.0', '\tOffset 0.0 -30.0 -5.0']
            for i, f in fr:
                n, c = pic(s, i)
                if carry: out.append('\tFrameIndex %s %s 1 %d' % (n, c, f))
                out.append('\tFrameIndex %s %s 0 %d' % (n, c, f))
            out.append('}')
    return '\n'.join(out) + '\n'
def states(L):
    N = len(L); out = []
    for s in range(5):
        for tics, some in ((7, range(N)), (3, range(N)), (26, range(4))):
            for i in some: n, c = pic(s, i); out.append('\t\t%s %s %d A_HandReady(); %s %s 1 A_HandReady(); Wait;' % (n, c, tics, n, c))
    return '\n'.join(out)
NEW = r'''class VDVR_FreeHand : Weapon
{
	int looks, step; VDVR_Gun gun;                               // as the gun last asked
	// what it does: 0 at rest, 1 closed, 2 with a magazine or shells, 3 to 6 not here (it is drawn on the gun), 7 on its way to a thing (step: how near), 8 a flat palm, 9 just let go
	const NEARBY = 7; const PALM = 8; const LETGO = 9;
	// EVERY POSE IS A FRAME OF A SPRITE, NOT A CLIP (avatar/free/free_hand.py; MODELDEF.vdvrfree). With DECOUPLEDANIMATIONS, or a model or a skin put on by
	// A_ChangeModel, the engine drew this hand once more for every layer another mod hangs on the off hand (a watch card, a laser), in that layer's colour.
	const POSES = @N@; const RESTS = 4;
	bool up, placed; int going, was, suitNow;                            // the pose it is in or on its way to, the one it came from, and whose hand
	Default
	{
		Tag "Free Hand";
		Weapon.AmmoUse 0; Weapon.SelectionOrder 9999; Weapon.BobStyle "InverseSmooth";
		+WEAPON.OFFHANDWEAPON +WEAPON.NOALERT +WEAPON.NOAUTOFIRE +WEAPON.WIMPY_WEAPON +WEAPON.NOAUTOSWITCHTO +WEAPON.CHEATNOTWEAPON +INVENTORY.UNDROPPABLE
	}
	void Show(PlayerPawn p, int look, VDVR_Gun g, int s = 0) { looks = look; gun = g; step = s; Wear(p); }
	action void A_Dress(bool ready = false) { let p = PlayerPawn(self); if (!(player.ReadyWeapon is "VDVR_Gun")) { invoker.looks = 0; invoker.gun = null; } invoker.up = ready; invoker.Wear(p); }
	action void A_HandReady() { A_WeaponReady(WRF_NOFIRE); A_Dress(true); }
	static int Kind(String g)
	{
		static const String GUNS[] = { "pistol", "shotgun", "super", "chaingun", "rocket", "plasma" };
		for (int i = 0; i < 6; i++) if (GUNS[i] == g) return i;
		return -1;
	}
	// which pose, or -1 for none: this hand is drawn on the gun
	int Pose_()
	{
		if (looks >= 3 && looks < NEARBY) return -1;
		int k = gun ? Kind(gun.InHand()) : -1;
		if (looks == 2 && k >= 0) return 8 + 6 * 8 + k;
		if (looks == NEARBY && k >= 0) return 8 + k * 8 + clamp(step, 0, 7);
		// at rest it is never quite still: every few seconds the fingers settle another way
		return looks == 1 ? 4 : looks == PALM ? 5 : looks == LETGO ? 7 : (level.maptime / 85) % 4;
	}
	static int, int Pic(int suit, int pose)
	{
		static const String BANK[] = { "A", "B", "C", "D" };
		String s = String.Format("VF%d", suit) .. BANK[pose / 26]; Name n = s;
		return Actor.GetSpriteIndex(n), pose % 26;
	}
	// two states a pose (going there, and there), in runs: every pose in 7 tics, every pose in 3, the rests in 26
	State To(int suit, int pose, int tics)
	{
		int n = suit * (POSES * 2 + RESTS) + (tics > 7 ? POSES * 2 : tics < 7 ? POSES : 0) + pose;
		return FindState("Poses") + n * 2;
	}
	void Wear(PlayerPawn p)
	{
		let ps = p && p.player ? p.player.FindPSprite(PSP_OFFHANDWEAPON) : null;
		if (!ps || ps.Caller != self) return;
		int suit = VDVR_At.Suit(p), want = Pose_(), sp, fr;
		if (want < 0)                                           // not here
		{
			if (up && !(placed && going == -1)) { going = -1; placed = true; suitNow = suit; ps.SetState(To(suit, 0, 7) + 1); }
			else { ps.Sprite = GetSpriteIndex('TNT1'); ps.Frame = 0; going = -1; }
			return;
		}
		if (!up) { placed = false; [sp, fr] = Pic(suit, want); ps.Sprite = sp; ps.Frame = fr; going = want; was = want; suitNow = suit; return; }      // on its way up or down
		bool here = placed && going >= 0 && suit == suitNow;
		if (here && going == want) return;
		if (!here) { going = want; was = want; suitNow = suit; placed = true; ps.SetState(To(suit, want, 7) + 1); return; }            // at once
		// from the nearer of the two it is between, if it is on its way still
		int from = ps.CurState.Tics > 1 && ps.Tics * 2 > ps.CurState.Tics ? was : going;
		int tics = want < RESTS && going < RESTS ? 26 : want >= 8 && want < 56 && going >= 8 && going < 56 ? 3 : 7;
		was = from; going = want;
		ps.SetState(To(suit, want, tics));
		[sp, fr] = Pic(suit, from); ps.Sprite = sp; ps.Frame = fr;
	}
'''
def script(t, L):
    """extras.zs with the new hand in it: the class's head and its states; its answers to the engine (the guests' layers) stay as they are"""
    a = t.index('class VDVR_FreeHand : Weapon'); b = t.index('\t// the engine asks the off hand\'s weapon where the layers', a)
    t = t[:a] + NEW.replace('@N@', str(len(L))) + t[b:]
    s = t.index('\tSelect: VDXF A 1', a); e = t.index('\tNames: VDXF B 0;', s); e2 = t.index('\n', e)
    n, c = 'VDXF', 'A'                                          # (a weapon whose Ready has no picture at all behind it cannot be picked up: weapons.zs TryPickup)
    return t[:s] + '\tSelect: %s %s 1 { A_Raise(24); A_Dress(); } Loop;\n\tDeselect: %s %s 1 { invoker.looks = 0; invoker.gun = null; A_Dress(); A_Lower(24); } Loop;\n\tReady: %s %s 1 A_HandReady(); Loop;\n\tFire: AltFire: Goto Ready;\n\tHeld: TNT1 A -1; Stop;\n\tNames: VDXF B 0; VDXG ABCDEFGHIJKLMNOP 0; Stop;\n\tPoses:\n' % (n, c, n, c, n, c) + states(L) + t[e2:]
def fist_twin(md):
    """THE OTHER HAND'S FIST had no gauntlet: its blades hung in the air beside the sleeve. The first one's blocks, under its name."""
    out = []
    for m in re.finditer(r'Model VDVR_Fist\s*\{(.*?)\n\}', md, re.S):
        if 'FrameIndex VD0U ' in m.group(1): out.append('Model VDVR_FistTwin\n{%s\n}\n' % m.group(1).replace('_main_l.md3', '_MAIN.md3').replace('_main.md3', '_main_l.md3').replace('_MAIN.md3', '_main.md3'))      # (faces turned: the engine mirrors the off hand)
    return out
def new_files(z):
    md = z.read('MODELDEF.txt').decode(); av = z.read('MODELDEF.vdvrav').decode(); hand = z.read('models/rsqav/vdvr_bones_right.iqm'); L = poses(hand); assert poses(z.read('models/vdvr/hand_right.iqm')) == L
    out = {}
    for n in ('right', 'left'):
        f = 'models/rsqav/vdvr_bones_%s.iqm' % n; out[f], k = close(z.read(f), io.BytesIO(z.read('models/rsqav/rsqav_dg.png'))); print(f, 'ends closed:', k)
    # the old BaseFrame block goes: nothing may answer for a layer that is not this hand's own
    md2, k = re.subn(r'Model VDVR_FreeHand\s*\{(?:(?!\n\}).)*?\n\tBaseFrame\s*\n\}\n?', '', md, flags=re.S); assert k == 1, k
    out['MODELDEF.txt'] = md2.encode()
    if not re.search(r'Model VDVR_FistTwin\s*\{(?:(?!\n\}).)*?FrameIndex VD0U ', md + av, re.S): f = fist_twin(md + '\n' + av); print('the other fist: %d blocks' % len(f)); out['MODELDEF.vdvrav'] = (av.rstrip('\n') + '\n' + '\n'.join(f)).encode()
    out['MODELDEF.vdvrfree'] = modeldef(L).encode()
    out['zscript/vdvr_extras.zs'] = script(z.read('zscript/vdvr_extras.zs').decode(), L).encode()
    out['zscript/vdvr_gun.zs'] = swap.patch(z.read('zscript/vdvr_gun.zs').decode()).encode()
    return out
if __name__ == '__main__':
    src, dst = sys.argv[1:3]; z = zipfile.ZipFile(src); new = new_files(z); dress.rewrite(src, dst, new); print(dst, len(new), 'files in or over')
