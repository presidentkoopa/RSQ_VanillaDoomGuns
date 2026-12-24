"""HOW A GUN IS HELD, WITH NO BUTTON (2026-12-24, his words: "bd22 reloaded has a great two handed pistol grip which works by gesnture and controller location, look into
that"; and the list he said yes to). No gun is built: this patches a pack, or RS Forge's kit.

  guns/with_avatar.py                                                     does it to every pack it makes (hold(), below). A pack or a kit that has some of it gets the rest
  python3 avatar/hold.py --kit <RS_Forge2>                                the same edits in the kit, for every set made after this

WHAT IT PUTS IN
 1. THE PISTOL GRIP, from BD22 Reloaded (rsq_bd_vr_reloaded src/zscript/rsq/hands.zs 404-417, SteadyGap in rsvr/vrhand.zs). THE SAME: a short gun only; a free hand within 13 cm of
    the gun hand takes hold, and lets go past 18; no button; the gun goes on aiming from the gun hand alone (nothing here sets the engine's steadying); it gives way to
    anything else the hand is for. NOT THE SAME, on purpose: the hand has to come from below or the side (above the gun is the slide's), and the grip counts: the gun
    shoots as straight as one steadied with both hands and kicks less (his has neither).
 2. THE STOCK IN THE SHOULDER: a long gun drawn in, looking where you look: half the spread, and less kick, with either grip.
 3. MUZZLE UP BY THE HEAD: the finger comes off the trigger and lies along the gun.
 4. THE FREE HAND'S FINGERS: grip alone points, trigger alone pinches, both close. "Point" is a new pose of the same boned hand: the fist, with the flat hand's first finger.
 5. What RSQ Avatar asks of the free hand and of the fists (its gestures.zs): to be put away while the body lays that hand on a wall, and to spread over a full holster.
 6. RSQ MELEE, where it is baked in beside the avatar (RSQ_UBQSeries Avatar/tools/melee_in.py; his word, 12-24): a swing is Melee's, so the fists' own swing stands down (their
    trigger punch and the clang stay), its hits still bloody the knuckles, and an empty hand that is swung closes. Two buttons he has in RSQ Controls work here: `brutaltaunt`, `+zoom`.
Blowing the smoke off the barrel is not here: these guns have had it since their first set (tricks.zs, "a breath to send it off")."""
import os, re, struct, sys

GUN = [
 ("	bool racking, pulled, wasOff, wasRel, away, braced,",
  "	int cupStill; bool cupped, shouldered, upright;                        // how it is held, with no button (HowHeld)\n	bool racking, pulled, wasOff, wasRel, away, braced,"),
 ("	void Tend(PlayerPawn p)\n	{\n",
  """	// HOW IT IS HELD, WITH NO BUTTON (avatar/hold.py says where it is from). Never the engine's own steadying: it aims from the gun hand alone
	const CUP_TAKE = 13.0; const CUP_LEAVE = 18.0;           // cm between the two controllers: BD22 Reloaded's own two numbers
	bool Short() { return hasOff && !bareFist && muzzleAt.x < 30; }
	void HowHeld(PlayerPawn p, bool both, bool trig, Vector3 hand)
	{
		bool cup = cupped, stock = shouldered;
		cupped = false; shouldered = false; upright = false;
		cupStill = (freeGo - mainGo).Length() < 2.5 ? cupStill + 1 : 0;
		if (bareFist || !@P@_At.Good(p, side)) return;
		// a pistol: the free hand round the grip. From below or the side: above it is the slide. Not when there is something to load or to rack
		if (both && Short() && !braced && !trig && !racking && !opened && ghost == 0 && partIn == 'None' && phase == IDLE && cantLeft == 0 && twirl == 0
			&& (Direct() || works == BREAKS || (magIn && (chamber || rounds == 0))) && @P@_At.Opt(p, "cup", 1))
			cupped = (Rel(p, 1 - side) - Rel(p, side)).Length() < (cup ? CUP_LEAVE : CUP_TAKE) && (cup || (hand.z < 1.5 && cupStill > 4));      // (a hand passing by, or rubbing the arm, does not take it)
		if (cupped && !cup) { @P@_At.Buzz(p, 1 - side, 0.4, 3); @P@_At.Buzz(p, side, 0.2, 2); }
		// where the gun hand is from the eyes: forward, out to its own side, up. cm
		Vector3 h = Rel(p, side), at, fw, lf, up;
		h.z -= (Brow(p) - p.player.viewz) * @P@_At.PS() / max(0.01, @P@_At.CmToMap());      // (Rel is from the game's view height)
		[at, fw, lf, up] = @P@_At.Axes(p, side);
		Vector2 f = (cos(p.angle), sin(p.angle));
		double own = (side == 0) != @P@_At.LeftHanded() ? -1 : 1, ahead = h.xy dot f, aside = (h.xy dot (-f.y, f.x)) * own, more = stock ? 4 : 0;
		shouldered = !Short() && hasOff && low <= 0 && @P@_At.Opt(p, "shoulder", 1) && ahead > -2 - more && ahead < 34 + more && aside > -4 - more && aside < 28 + more
			&& h.z < -4 + more && h.z > -34 - more && (fw.xy dot f) > 0.75 && !Canted(p);
		if (shouldered && !stock) { @P@_At.Buzz(p, side, 0.5, 4); if (braced) @P@_At.Buzz(p, 1 - side, 0.3, 3); }
		upright = fw.z > 0.8 && h.Length() < 48 && @P@_At.Opt(p, "ready", 1);
	}
	// how high his eyes are, in the map: the headset's own height. The game's view height is 15 cm under a man of 1.7 m
	static double Brow(PlayerPawn p) { Vector3 e = EyeAt(p, 0); return p.player.PlayInVR && p.HmdPosition.y > 0.3 ? e.z : p.player.viewz; }
	// the free hand's own fingers, when no gun has it: the grip alone points, the trigger alone pinches, both close
	int Fingers(PlayerPawn p, int look)
	{
		bool t = (p.player.cmd.buttons & (BT_OFFHANDATTACK | BT_OFFHANDALTATTACK)) != 0, g = @P@_Game.Grip(p);
		return t && g ? 1 : g ? @P@_FreeHand.POINT : t ? @P@_FreeHand.PINCH : look;
	}
	void Tend(PlayerPawn p)
	{
"""),
 ("		int look = trig && !braced ? 1 : 0; ", "		HowHeld(p, both && !og, trig, hand);\n		int look = trig && !braced ? 1 : 0; "),
 (": braced ? 4 : look;", ": braced || cupped ? 4 : look;"),
 ("		if (fh) fh.Show(p, look, self, step);", "		if (fh) fh.Show(p, look < 2 && !braced && !racking && partIn == 'None' && with == 0 && @P@_At.Opt(p, \"fingers\", 1) ? Fingers(p, look) : look, self, step);"),
 ("					: quiet > 400 ?", "					: upright ? F_STRAIGHT : quiet > 400 ?"),
 ("(w.braced ? w.spreadTwo : w.spreadOne) * w.fSpread;", "(w.braced || w.cupped ? w.spreadTwo : w.spreadOne) * w.fSpread * (w.shouldered ? 0.5 : 1);"),
 ("OptF(p, \"recoil\", 1) * fKick;", "OptF(p, \"recoil\", 1) * fKick * (shouldered ? 0.6 : cupped ? 0.7 : 1);"),
 ("if (w.braced) @P@_At.Buzz", "if (w.braced || w.cupped) @P@_At.Buzz"),
]
GUN.append(('\tvoid Layers(PlayerPawn p, int look)\n\t{\n',
"""	int lentAt;                                              // level.maptime + 1 another mod last drew this fist's hand itself (RSQ Avatar's gestures)
	void Layers(PlayerPawn p, int look)
	{
		if (bareFist && lentAt > 0 && level.maptime + 1 - lentAt >= 0 && level.maptime + 1 - lentAt <= 1)
		{
			offLook = look; NoLayers(p);
			let ps = p.player.FindPSprite(Psp());
			if (ps) ps.Sprite = GetSpriteIndex("TNT1");
			return;
		}
"""))
GUN.append(('\taction void A_GunReady()\n\t{\n',
"""	action void A_GunReady()
	{
		// A SWITCH THAT WAS CALLED OFF HALF WAY: the engine puts the gun straight back to ready, and it hung out of sight for good (rig, 12-24: grabbing with both hands)
		if (invoker.low > 0) { invoker.going = false; invoker.lowWas = invoker.low; invoker.low = max(0, invoker.low - 0.19); }
"""))
TRICKS = [
 # the smoke: his lips are under his own eyes, not under the game's view height, 15 cm lower on a man of 1.7 m (rig, 12-24)
 ("(p.pos.xy, p.player.viewz - 4);", "(p.pos.xy, Brow(p) - 4);"),
]
HAND = [
 ("	const NEARBY = 7; const PALM = 8; const LETGO = 9;\n",
  "	const NEARBY = 7; const PALM = 8; const LETGO = 9; const POINT = 10; const PINCH = 11;      // 10 the first finger out, 11 thumb and first finger together\n"
  "	int clenchAt;                                                // and swung, with RSQ Melee there: a fist, and quickly\n"
  "	int lentAt, spreadAt;                                        // level.maptime + 1 another mod last drew this hand itself, or asked for its fingers spread (RSQ Avatar's gestures)\n"),
 ("		if (looks >= 3 && looks < NEARBY) return -1;\n",
  "		if (looks >= 3 && looks < NEARBY) return -1;\n"
  "		if (lentAt > 0 && level.maptime + 1 - lentAt >= 0 && level.maptime + 1 - lentAt <= 1 && looks != 2) return -1;\n"
  "		if (spreadAt > 0 && level.maptime + 1 - spreadAt >= 0 && level.maptime + 1 - spreadAt <= 1 && looks == 0) return 5;\n"
  "		if (Clenched() && (looks == 0 || looks >= PALM)) return 4;\n"),
 ("	void Wear(PlayerPawn p)\n", "	bool Clenched() { return clenchAt > 0 && level.maptime + 1 - clenchAt >= 0 && level.maptime + 1 - clenchAt <= 1; }\n	void Wear(PlayerPawn p)\n"),
 ("		int tics = want < RESTS && going < RESTS ? 26 :", "		int tics = want == 4 && Clenched() ? 3 : want < RESTS && going < RESTS ? 26 :"),
 ("looks == LETGO ? 7 : ", "looks == LETGO ? 7 : looks == POINT ? POSES - 1 : looks == PINCH ? 6 : "),
 # RSQ AVATAR'S OUTFITS (2026-12-24): the avatar's own hand in another picture (vdvr_avatar.zs Dress tells it)
 ("	Name held; int suitNow;\n", "	Name held; int suitNow;\n	String fit, fitPath, fitNow;                           // RSQ Avatar's outfit for this hand, \"\" none\n"),
 ("		if (suit != suitNow) { suitNow = suit; Skin(self, suit, self is \"@P@_HandLeft\"); grip = 'None';", "		if (suit != suitNow || !(fit == fitNow)) { suitNow = suit; fitNow = fit; Skin(self, suit, self is \"@P@_HandLeft\", fitPath, fit); grip = 'None';"),
 ("	static void Skin(Actor a, int suit, bool left)\n", "	static void Skin(Actor a, int suit, bool left, String fPath = \"\", String fPic = \"\")\n"),
 ("		Name mn = m, pn = pic;\n", "		bool fits = suit && fPic != \"\"; if (fits) pic = fPic;\n		Name mn = m, pn = pic;\n"),
 (", mn, 0, suit ? \"models/rsqav\" :", ", mn, 0, fits ? fPath : suit ? \"models/rsqav\" :"),
]
MELEE = [
 ("	Vector3 was[2]; int wait[2]; bool had[2]; double apart; int knock;\n",
  "	Vector3 was[2]; int wait[2]; bool had[2]; double apart; int knock;\n"
  "	// RSQ MELEE PUNCHES WITH THESE FISTS when it is in the pack with RSQ Avatar, who tells it what they are: a swing is one blow then, and it is Melee's (12-24)\n"
  "	transient bool asks; transient CVar mlOn; transient Service mlHand;\n"
  "	bool Theirs()\n"
  "	{\n"
  "		if (!asks) { asks = true; mlOn = CVar.FindCVar('rsqml_on'); mlHand = ServiceIterator.Find('RSQAV_RSQ_BareHands').Next(); }\n"
  "		return mlOn && mlOn.GetBool() && mlHand && mlHand.GetInt(\"hand\", \"\", 0, 0, self) > 0;\n"
  "	}\n"),
 ("			if (h == 1 && !side && iron) continue;\n", "			if ((h == 1 && !side && iron) || Theirs()) continue;\n"),
]
CVARS = [('cup', 'the free hand takes a pistol\'s grip when it comes to it: no button'), ('shoulder', 'a long gun drawn in to the shoulder is steadier'),
         ('ready', 'muzzle up by your head: the finger is off the trigger'), ('fingers', 'the free hand points, pinches and closes')]
ROWS = [('Two-Hand Pistol Grip', 'cup', 'Bring your empty hand to a pistol from below or the side and it wraps the grip. No button. Straighter shots, less kick.'),
        ('Stock To Shoulder', 'shoulder', 'Pull a long gun in to your shoulder and it steadies: half the spread, less kick.'),
        ('Ready Pose', 'ready', 'Muzzle up beside your head: your finger comes off the trigger.'),
        ('Finger Poses', 'fingers', 'Your empty hand: grip points, trigger pinches, both make a fist.')]

def apply(t, edits, P, name):
    for a, b in edits:
        a, b = a.replace('@P@', P), b.replace('@P@', P)
        if b in t: continue                                      # (it is there already: a kit or a pack from after 2026-12-24)
        assert t.count(a) == 1, (name, t.count(a), a[:80])
        t = t.replace(a, b)
    return t

def point(d):
    """the boned hand with one more pose, "point": the fist's bones, and the flat palm's first finger. Appended: nothing that is there moves."""
    h = list(struct.unpack('<27I', d[16:124])); T = d[h[4]:h[4] + h[3]]; nm = lambda a: T[a:T.index(b'\0', a)].decode()
    A = {nm(struct.unpack('<I', d[h[18] + i * 20:h[18] + i * 20 + 4])[0]): struct.unpack('<II', d[h[18] + i * 20 + 4:h[18] + i * 20 + 12]) for i in range(h[17])}
    if 'point' in A: return d
    nf, nc, of = h[19], h[20], h[21]; row = lambda f: list(struct.unpack('<%dH' % nc, d[of + f * nc * 2:of + (f + 1) * nc * 2])); new, flat = row(A['fist'][0]), row(A['palm'][0]); c = 0
    for i in range(h[15]):
        mask = struct.unpack('<I', d[h[16] + i * 88 + 4:h[16] + i * 88 + 8])[0]; k = bin(mask).count('1')
        if nm(struct.unpack('<I', d[h[14] + i * 48:h[14] + i * 48 + 4])[0]).startswith('index'): new[c:c + k] = flat[c:c + k]
        c += k
    assert c == nc, (c, nc)
    o = bytearray(d)
    def put(b):
        while len(o) % 4: o.append(0)
        at = len(o); o.extend(b); return at
    text = T + b'point\0'; h[4] = put(text); h[3] = len(text)
    r = A['fist'][0]
    h[18] = put(d[h[18]:h[18] + h[17] * 20] + struct.pack('<IIIfI', len(T), nf, 1, struct.unpack('<f', d[h[18] + 12:h[18] + 16])[0], 0)); h[17] += 1
    if h[22]: h[22] = put(d[h[22]:h[22] + nf * 32] + d[h[22] + r * 32:h[22] + (r + 1) * 32])
    h[21] = put(d[of:of + nf * nc * 2] + struct.pack('<%dH' % nc, *new)); h[19] = nf + 1
    h[1] = len(o); struct.pack_into('<27I', o, 16, *h)
    return bytes(o)

FREEHAND = ("[(g + '_carry', 0) for g in holds]\n    return",
            "[(g + '_carry', 0) for g in holds] + [('point' if 'point' in A else 'fist', 0)]      # the last one: POSES - 1 (extras.zs)\n    return")

def kit(root):
    at = lambda f: os.path.join(root, 'forge2', f)
    for f, ed in (('kit/gun.zs', GUN), ('kit/extras.zs', HAND), ('kit/tricks.zs', TRICKS), ('kit/melee.zs', MELEE)):
        t = apply(open(at(f)).read(), ed, '@P@', f); open(at(f), 'w').write(t)
    t = open(at('freehand.py')).read()
    if FREEHAND[1] in t: return
    assert t.count(FREEHAND[0]) == 1; open(at('freehand.py'), 'w').write(t.replace(*FREEHAND))

FIT_SLOT = 7          # (vdvr_avatar.zs Dress has the same number)
def slots(t, P):
    """RSQ AVATAR'S OUTFITS: a weapon's picture is swapped by its model slot, and every layer of it shares them. So the avatar's hand on a gun gets a slot of its own, and in
    the free hand, which is all hand, it is the few things that are no hand that move"""
    def one(m):
        free, own = m[1].endswith('_FreeHand'), re.search(r'Skin 0 (?:0 )?"rsqav', m[0]) is not None
        if re.search(r'(?m)^\s*Model [1-9]', m[0]) or 'Model 0 ' not in m[0] or (own if free else not own) or (free and '_hand.png' in m[0]): return m[0]
        b = m[0].replace('Model 0 ', 'Model %d ' % FIT_SLOT); b = re.sub(r'SurfaceSkin 0 0 ', 'SurfaceSkin %d 0 ' % FIT_SLOT, b)
        return re.sub(r'(FrameIndex \w+ \w) 0 ', r'\g<1> %d ' % FIT_SLOT, b)
    return re.sub(r'(?ms)^Model (%s_\w+)\s*\{.*?^\}' % P, one, t)

def hold(F, forge):
    """the whole of it on a pack that is dressed (dress.py) and has RSQ Avatar with Melee and ShieldSaw in it. F: {name: bytes}, changed in place. `forge`: RS Forge, for its freehand.py"""
    sys.path.insert(0, forge)
    from forge2 import freehand
    P, p, S = 'VDVR', 'vdvr', 'VDXG'[:-2]; T = lambda n: F[n].decode()
    for n in ('models/vdvr/hand_right.iqm', 'models/rsqav/vdvr_bones_right.iqm'): F[n] = point(F[n])
    for f, ed in (('gun', GUN), ('tricks', TRICKS), ('melee', MELEE), ('extras', HAND)): F['zscript/vdvr_%s.zs' % f] = apply(T('zscript/vdvr_%s.zs' % f), ed, P, f).encode()
    # the buttons RSQ Controls has for Brutal Doom's two: +zoom is the kick by itself (RSQ Avatar's kick.zs)
    F['KEYCONF.vdvr'] = b'alias brutaltaunt "netevent rsqav_taunt"\n'
    # the two hand signs in Doomguy's colours: frames Q R in green, S T in blue (RSQ Avatar tools/signs.py made the poses, 8 and 9 of the hand)
    m = T('MODELDEF.vdvrav')
    for a, (b, c) in (('H', 'QR'), ('P', 'ST')):
        l = '	FrameIndex VDXH %s 0 7\n' % a; assert m.count(l) == 2, (a, m.count(l))
        if 'FrameIndex VDXH %s 0 8' % b not in m: m = m.replace(l, l + '	FrameIndex VDXH %s 0 8\n	FrameIndex VDXH %s 0 9\n' % (b, c))
    F['MODELDEF.vdvrav'] = m.encode()
    for c in 'QRST': F['sprites/VDXH%s0.png' % c] = F['sprites/VDXHA0.png']
    marks, made = freehand.write(F.__getitem__, P, p, S, F.__contains__); F.update(made); e = T('zscript/vdvr_extras.zs')
    e, n = re.subn(r'const POSES = \d+;', 'const POSES = %s;' % marks['@POSES@'], e); assert n == 1
    e, n = re.subn(r'(	Poses:[^\n]*\n)(?:\t\t\w{4} \w \d+ A_HandReady\(\);[^\n]*\n)+', lambda m: m[1] + marks['@STATES@'] + '\n', e); assert n == 1
    assert 'const CARRY = %s;' % marks['@CARRY@'] in e
    F['zscript/vdvr_extras.zs'] = e.encode()
    if 'vdvr_cup' not in T('CVARINFO.txt'):
        F['CVARINFO.txt'] = (T('CVARINFO.txt').rstrip('\n') + '\n' + ''.join('user bool vdvr_%s = true;\n' % c for c, _ in CVARS)).encode()
        m = T('MENUDEF.txt'); a = [x for x in re.findall(r'(?m)^[ \t]*Option "[^"]*", "vdvr_switch", "[^"]*"\n', m)]; assert len(a) == 1, 'the set\'s menu has no Instant Switch to put the four rows after'
        F['MENUDEF.txt'] = m.replace(a[0], a[0] + ''.join('	Option "%s", "vdvr_%s", "OnOff"\n' % (l, c) for l, c, _ in ROWS)).encode()
        L = T('LANGUAGE.txt').rstrip('\n') + '\n'; key = lambda l: re.sub(r'\W', '', l); menu = re.search(r'RSTIP_(\w+?)_InstantSwitch ', L)[1]
        L += ''.join('RSTIP_%s_%s = "%s";\nRSTIP_%s_%s_D = "On";\nRSTIP_%s_%s_V = "1";\n' % (menu, key(l), t, menu, key(l), menu, key(l)) for l, _, t in ROWS); F['LANGUAGE.txt'] = L.encode()
    # the guns have a reload flick of their own that works with the other hand full: ShieldSaw's would load them twice (RSQ_UBQSeries Avatar/tools/shield_in.py)
    if b'DippedDown' in F['zscript/vdvr_gun.zs']: F['MAPINFO.ssq'] = F['MAPINFO.ssq'].replace(b'"SSQ_OffFlick", ', b'')
    moved = 0
    for n in [k for k in F if k.upper().startswith('MODELDEF')]:
        q = slots(T(n), P); moved += q.count('Model %d ' % FIT_SLOT); F[n] = q.encode()
    assert moved, 'no hand has a slot of its own'
    print('how a gun is held: put in;', moved, 'hands in a slot of their own; poses', marks['@POSES@'])

if __name__ == '__main__':
    assert sys.argv[1] == '--kit', __doc__
    kit(sys.argv[2])
