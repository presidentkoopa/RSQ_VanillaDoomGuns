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
		if (!f || !suit || f.looks < 0 || f.looks > 1) return 'None', 0;
		return 'VDXG', f.looks + VDVR_At.SuitFrame(suit);
	}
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
