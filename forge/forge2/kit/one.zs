// Written by forge2/gun.py from the design: do not edit. Controller frame, cm: x along the aim, y left, z up.
class @P@_@N@ : @P@_@BASE@@REPLACES@
{
	Default
	{
		Tag "@TAG@";
		Inventory.PickupMessage "@PICKUP@";
		Inventory.PickupSound "@p@/@n@/up";
		Weapon.UpSound "@UP@";
		Weapon.SlotNumber @SLOT@;
		Weapon.SelectionOrder @ORDER@;
@AMMO@		Obituary "@OBIT@";
	}
	override void Fit()
	{
@FIT@
	}
	States
	{
	Spawn:
		@G@P A -1;
		Stop;
	Select:
		@G@G A 1 A_Up();
		Loop;
	Deselect:
		@G@G A 0;
	Lower:
		@G@G A 1 A_Down();
		Loop;
	Ready:
		@G@G A 1 A_GunReady();
		Loop;
	Fire:
		TNT1 A 0 A_JumpIf(invoker.chargeTics == 0, "Shoot");
	Build:
		@G@G A 1 { A_Build(); A_Tend(); }
		Loop;
	Shoot:
		@G@G A 1 { A_Shoot(); A_Tend(); }
		@G@G @REST@ 1 A_Rest();
		TNT1 A 0 { if (invoker.full) A_ReFire(); }           // still held: on to Hold, which fires again
		TNT1 A 0 A_JumpIf(invoker.full, "Ready");             // let go
		Goto Wait1;
	Hold:
		TNT1 A 0 A_JumpIf(invoker.full, "Fire");
	Wait1:                                                // one shot a pull
		@G@G A 1 A_Tend();
		TNT1 A 0 A_ReFire();
		Goto Ready;
	Dry:
		@G@G AAAA 1 A_Tend();
	DryHold:
		@G@G A 1 A_Tend();
		TNT1 A 0 A_JumpIf(player.cmd.buttons & invoker.Fires(), "DryHold");
		Goto Ready;
	AltFire:
		@G@G A 1 { A_Selector(); A_Tend(); }
	AltWait:
		@G@G A 1 A_Tend();
		TNT1 A 0 A_JumpIf(player.cmd.buttons & invoker.Alts(), "AltWait");
		Goto Ready;
	Reload:                                               // the button is read in Tend
		@G@G A 1 A_Tend();
		Goto Ready;
	PartHand:     @G@H A -1; Stop;                        // with the avatar's body on, its gauntlets: gun.zs, Layers
	Names:        @G@Y ABCD 0; @G@N ABCDEFGH 0; Stop;
	PartMag:      @G@M A -1; Stop;
	PartBolt:     @G@B A -1; Stop;
	PartRack:     @G@C A -1; Stop;
	PartTrigger:  @G@T A -1; Stop;
	PartSelector: @G@S A -1; Stop;
	PartOff:      @G@O A -1; Stop;
	PartGlass:    @G@L A -1 Bright; Stop;
	PartFlash:    @G@F A -1 Bright; Stop;
	PartHeat:     @G@Q A -1 Bright; Stop;
	PartSpin:     @G@R A -1; Stop;
	PartTube:     @G@A A -1; Stop;                        // what is in its tube, a frame a shell gone
	PartLever:    @G@Z A -1; Stop;                        // hammer, slide stop, magazine button
	PartHull:     @G@I A -1; Stop;                        // the empty in its chamber
	Names:
		@G@K A 0; @G@J A 0; @G@A BCDEFGH 0; @G@Z BCDEFGH 0; @G@C B 0; @G@G B 0; @G@Q B 0; @G@H B 0; @G@T B 0; @G@S B 0; @G@O B 0; @G@F BC 0; @G@R BCD 0; @G@U ABCDEFGHIJKLMNOP 0; @G@V ABCDEFGHIJKLMNOP 0; @G@W ABCDEFGHIJKLMNOP 0;
		Stop;
	}
}
class @P@_@N@Mag : @P@_DroppedMag { Default { BounceSound "@p@/@n@/magdrop"; } override void BeginPlay() { Super.BeginPlay(); thick = @MAGLIE@; } States { Spawn: @G@D A 0; Goto Super::Spawn; } }
class @P@_@N@Casing : @P@_Casing { Default { BounceSound "@p@/@n@/case"; } override void BeginPlay() { Super.BeginPlay(); thick = @CASELIE@; } States { Spawn: @G@E A 0; Goto Super::Spawn; } }
