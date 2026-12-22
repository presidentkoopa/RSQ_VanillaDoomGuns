// THE SECOND ONE, for the other hand: the same gun with its own rounds, its own trigger and its own reload. Alt fire on the first takes it out.
class @P@_@N@Twin : @P@_@N@
{
	Default
	{
		Weapon.SlotNumber -1;
		Weapon.SelectionOrder 9998;
		+WEAPON.OFFHANDWEAPON +WEAPON.NOAUTOSWITCHTO +WEAPON.CHEATNOTWEAPON +INVENTORY.UNDROPPABLE
	}
	override void Fit() { Super.Fit(); side = 1; twinKind = 'None'; }
}
