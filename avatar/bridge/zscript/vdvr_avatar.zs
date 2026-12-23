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
// gun (VDVR_Gun, offLook 3 and up). The Avatar must not put the body's own hand at the controller beside it when the gun is steadied. Where that
// hand's wrist is on each gun is not in the pack yet, so the arm stays on your real hand (the Avatar's handler.zs, a wrist source's 4).
class VDVR_AvatarHands : RSQAV_WristSource
{
	override int, Vector3 Wrist(PlayerInfo p, int role)
	{
		let g = role == 1 ? VDVR_Gun(p.ReadyWeapon) : null;
		return g && g.offLook >= 3 ? 4 : 0, (0, 0, 0);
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
}
