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
