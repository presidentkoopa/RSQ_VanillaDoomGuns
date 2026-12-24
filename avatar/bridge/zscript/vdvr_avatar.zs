// VANILLA DOOM VR AND RSQ AVATAR, JOINED. Only in the pack that carries both (guns/with_avatar.py puts it in): it names classes of each.
//
// THE ARMS DRAWN WITH THE GUNS. RSQ Avatar's forearm and upper arm are layers of the body's own pieces (its armlayer.zs, ByPieces). The engine asks
// the weapon in the OTHER hand where such a layer goes, every frame: this set's free hand, or the second pistol. They ask their guest
// (VDVR_LayerGuest, vdvr_extras.zs), and this is the guest: it hands the question to the Avatar. RSQ Avatar's own.zs (ArmPieces) looks for this class by name.
class VDVR_AvatarArms : VDVR_LayerGuest
{
	override bool Has(int layer) { return layer >= RSQAV_ArmNow.FIRST && layer <= RSQAV_ArmNow.LAST; }
	override Vector3, Vector3 Place(Weapon w, int layer, double f)
	{
		Vector3 t, r;
		[t, r] = RSQAV_ArmNow.Place3D(w, layer, f);
		return t, r;
	}
}

// THE OTHER HAND, WHEN THE GUN HAS IT. With the grip held near a gun, or working its pump, slide or magazine, this set draws the other hand ON the
// gun (VDVR_Gun, offLook 3 and up). The arm goes there: where that hand's wrist is on each gun is VDVR_AvatarWrists' table, read out of the pack's
// own models (avatar/off_wrists.py), and it moves as VDVR_Gun.ModifyBobLayer3D moves that hand: back with the pump or the slide, out with the
// magazine, down with barrels that break open. Not followed: the kick, a spin, a toss (a few tics each).
// The gloves' wrists on the guns are not in the table: with those the arm stays on your real hand, and no second hand is put beside the set's (4).
class VDVR_AvatarHands : RSQAV_WristSource
{
	Vector3 was; int wasLook, since;                            // from one place on the gun to the next the hand takes a few tics (VDVR_Hand.REGRIP): so does the arm
	override int, Vector3 Wrist(PlayerInfo p, int role)
	{
		// a hand that is loading the OTHER gun with its own still on its finger: where the hand that carries is
		let mine = VDVR_Gun(role ? p.OffhandWeapon : p.ReadyWeapon);
		if (mine && mine.lend > 0 && VDVR_At.Suit(p.mo)) { let to = mine.Other(PlayerPawn(p.mo)); if (to) return 1, to.fistAt; }
		int how; Vector3 w;
		[how, w] = OnGun(p, role);
		if (role == 1 && how == 0 && VDVR_At.Suit(p.mo)) { [how, w] = Holding(VDVR_FreeHand(p.OffhandWeapon)); if (how) return how, w; }
		if (role == 1)
		{
			let g = VDVR_Gun(p.ReadyWeapon);
			int look = how == 2 && g ? g.offLook : 0;
			if (look != wasLook) { since = look && wasLook ? VDVR_Hand.REGRIP : 0; wasLook = look; }
			if (since > 0) { since--; w = was + (w - was) * (1.0 / (since + 1)); }
			was = w;
		}
		return how, w;
	}
	// THE FREE HAND WITH SOMETHING IN IT (2026-12-24, the owner: "the hand closes around the shell, ok, but the wrist of the hand detaches and moves outward, as if
	// the pivot point is in the palm"). It turns about the palm as it closes, 60 degrees on the super shotgun, and its wrist goes 2 to 12 cm; the arm stayed
	// at the open hand's. Each gun has where that wrist is (fistAt). The arm goes there as the fingers do (VDVR_FreeHand.Wear: 7 tics), round the palm.
	const HAND_X = -8.21; const HAND_Y = -5.86; const HAND_Z = -2.77;      // the open hand's wrist (RSQAVHND, FreeHand off): the one gauntlet, in every set
	Vector3 restAt, goAt; int going; VDVR_Gun heldFor;
	int, Vector3 Holding(VDVR_FreeHand h)
	{
		Vector3 open = (HAND_X, HAND_Y, HAND_Z), palm = (-1.5, 0, -4.2);
		let g = h && h.looks == 2 ? h.gun : null;
		if (!h || (!g && !heldFor && going <= 0)) { goAt = open; return 0, (0, 0, 0); }
		if (g != heldFor) { restAt = goAt; heldFor = g; going = VDVR_Hand.REGRIP - 1; }      // (a tic on: the fingers have begun)
		Vector3 to = g ? g.fistAt : open;
		if (going > 0) going--;
		double k = 1.0 - double(going) / VDVR_Hand.REGRIP;
		Vector3 a = restAt - palm, b = to - palm, c = a + (b - a) * k;
		double l = c.Length();
		goAt = l > 0.5 && going > 0 ? palm + c / l * (a.Length() + (b.Length() - a.Length()) * k) : to;
		return 1, goAt;
	}
	int, Vector3 OnGun(PlayerInfo p, int role)
	{
		let g = role == 1 ? VDVR_Gun(p.ReadyWeapon) : null;
		if (!g || g.offLook < 3 || g.offLook > 6) return 0, (0, 0, 0);
		bool ok; Vector3 w;
		if (g.offLook == 6)                                     // the reload that runs by itself: the hand is somewhere else every tic
		{
			if (!VDVR_At.Suit(p.mo)) return 4, (0, 0, 0);
			w = g.AutoWrist(g.ghost - 1) + g.ghostOff * g.GhostNear();
			if (g.works == VDVR_Gun.BREAKS) w = g.Swung(w); else if (g.works == VDVR_Gun.PUMP) w.x -= g.rack;
			return 2, w;
		}
		if (VDVR_At.Suit(p.mo)) [ok, w] = VDVR_AvatarWrists.Of(g, g.offLook);
		if (!ok) return 4, (0, 0, 0);
		if (g.offLook == 3) { if (g.phase == VDVR_Gun.OUTHAND || g.phase == VDVR_Gun.INSERT) w += g.magWay * g.magOut; }
		else if (g.works == VDVR_Gun.BREAKS) w = g.Swung(w);
		else if (g.works == VDVR_Gun.PUMP || g.offLook == 5) w.x -= g.rack;
		return 2, w;
	}
	// This set has the body's own gauntlets on every gun, the first body's and Doomguy's (VDVR_At.Suit): the arm goes to their wrists.
	override bool OwnHands(PlayerInfo p) { return VDVR_At.Suit(p.mo) != 0; }
	// A gun steadied with both hands that has no place for the other one (the pistol): the free hand's gauntlet stays where it was, open or closed.
	// Its pictures are the free hand's own (MODELDEF.vdvrav, written by avatar/dg_hands.py). The gloves have bones and are an actor's: not them.
	override Name, int KeptHand(PlayerInfo p)
	{
		let f = VDVR_FreeHand(p.OffhandWeapon);
		int suit = VDVR_At.Suit(p.mo);
		int look = f && (f.looks == VDVR_FreeHand.POINT || f.looks == VDVR_FreeHand.PINCH) ? 1 : f ? f.looks : -1;      // (its two pictures: open, closed)
		if (!suit || look < 0 || look > 1) return 'None', 0;
		return 'VDXG', look + VDVR_At.SuitFrame(suit);
	}
	// THE FREE HAND FOR RSQ AVATAR'S GESTURES (its gestures.zs, 2026-12-24): empty, up, on no gun and with nothing of one. Not the gloves: those are not the body's hands.
	VDVR_FreeHand Free(PlayerInfo p, int role)
	{
		let f = role == 1 ? VDVR_FreeHand(p.OffhandWeapon) : null;
		if (!f || !f.up || !VDVR_At.Suit(p.mo) || (p.WeaponState & WF_TWOHANDSTABILIZED)) return null;
		return f.looks == 0 || f.looks == 1 || f.looks >= VDVR_FreeHand.NEARBY ? f : null;      // (7 and up: fingers opening, closing, pointing; the hand is empty)
	}
	// what a holstered gun leaves in the hands: this set's fists, a weapon each. Up, and not hitting anything: as good as an empty hand
	VDVR_Gun Fist(PlayerInfo p, int role)
	{
		let g = VDVR_Gun(role ? p.OffhandWeapon : p.ReadyWeapon);
		return g && g.bareFist && VDVR_At.Suit(p.mo) && g.low <= 0 && g.kick < 0.05 && !(p.cmd.buttons & g.Fires()) ? g : null;
	}
	override bool Bare(PlayerInfo p, int role) { return Free(p, role) != null || Fist(p, role) != null; }
	override bool Shut(PlayerInfo p, int role) { return Fist(p, role) != null; }
	override void Borrow(PlayerInfo p, int role)
	{
		let f = Free(p, role); if (f) f.lentAt = level.maptime + 1;
		let g = Fist(p, role); if (g) g.lentAt = level.maptime + 1;
	}
	override void Spread(PlayerInfo p, int role) { let f = Free(p, role); if (f) f.spreadAt = level.maptime + 1; }
	// RSQ MELEE (12-24, his word: baked in with the avatar). What it may punch with: the fists, and the free hand while no gun has anything for it to do
	override void Clench(PlayerInfo p, int role) { let f = Free(p, role); if (f) f.clenchAt = level.maptime + 1; }
	override int Punches(PlayerInfo p, int role)
	{
		let g = VDVR_Gun(role ? p.OffhandWeapon : p.ReadyWeapon);
		if (g) return g.bareFist && g.low <= 0 ? 1 : 0;
		let f = role ? VDVR_FreeHand(p.OffhandWeapon) : null;
		if (!f) return 0;
		// near the gun it is the gun's: loading, racking, steadying (2026-12-24: with a monster close, Melee's headlock took the grip a reload needed)
		let m = VDVR_Gun(p.ReadyWeapon);
		if (m && !m.bareFist && (p.mo.AttackPos - p.mo.OffhandPos).Length() < 45.0 * VDVR_At.CmToMap()) return -1;
		return f.up && !(p.WeaponState & WF_TWOHANDSTABILIZED) && (f.looks < 2 || f.looks >= VDVR_FreeHand.PALM) ? 2 : -1;
	}
	override void Landed(PlayerInfo p, int role, Actor who) { let k = VDVR_FistKind(role ? p.OffhandWeapon : p.ReadyWeapon); if (k) k.Bloody(who); }
	// the finger and the thumb, in his colours (MODELDEF.vdvrav, written by avatar/hold.py)
	// the hand on the ShieldSaw, his too
	override String HandSkin(PlayerInfo p) { int s = VDVR_At.Suit(p.mo); return s == 4 ? "rsqav_dgh_blue" : s == 3 ? "rsqav_dgh" : s == 2 ? "rsqav_blue" : s == 1 ? "rsqav" : ""; }
	// HIS OUTFIT ON THIS SET'S HANDS (RSQ Avatar's skins.zs HandNow; 2026-12-24). The boned hands on a gun put it on themselves (VDVR_Hand.Hold); a gun's own hand pictures
	// have a model slot to themselves (avatar/hold.py slots), and the free hand is nothing but a hand
	const FIT_SLOT = 7;
	Weapon fitOn[2]; String fitWore[2];
	override void Dress(PlayerInfo p, String path, String pic)
	{
		if (VDVR_At.Suit(p.mo) == 0) { path = ""; pic = ""; }
		for (int h = 0; h < 2; h++)
		{
			class<Inventory> c = h ? "VDVR_HandLeft" : "VDVR_HandRight";
			let hd = VDVR_Hand(p.mo.FindInventory(c));
			if (hd) { hd.fitPath = path; hd.fit = pic; }
			Weapon w = h ? p.OffhandWeapon : p.ReadyWeapon;
			if (!w || (fitOn[h] == w && fitWore[h] == pic)) continue;
			bool free = w is "VDVR_FreeHand";
			if (!free && !(w is "VDVR_Gun")) { fitOn[h] = null; continue; }
			fitOn[h] = w; fitWore[h] = pic;
			Name n = 'None'; if (pic != "") n = pic;
			w.A_ChangeModel('None', 0, "", 'None', free ? 0 : FIT_SLOT, path, n);
		}
	}
	override int SignHand(PlayerInfo p) { return VDVR_At.Suit(p.mo) == 4 ? 18 : 16; }
	// A hand that holds something for another mod (a paddle, a cue: RSQ Avatar's Hold). Doomguy's own hand has no fingers and is a third the
	// width of his sleeve; on the guns he wears the first body's gauntlets in his colours, so he wears that body's hand here too, in the same
	// colours: VDXH, its eight poses in green and then in blue (MODELDEF.vdvrav, written by avatar/dg_hands.py held). The first body shows its own.
	override Name, int HeldHand(PlayerInfo p)
	{
		int suit = VDVR_At.Suit(p.mo);
		if (suit < 3) return 'None', 0;
		return 'VDXH', suit == 4 ? 8 : 0;
	}
}

// (the picture of the hand that holds, named here so the engine knows it before it reads MODELDEF: a set with other letters than the Vanilla one's has no VDXH of its own)
class VDVR_AvatarHeld : Actor { States { Spawn: TNT1 A -1; Stop; Names: VDXH ABCDEFGHIJKLMNOPQRST 0; Stop; } }
