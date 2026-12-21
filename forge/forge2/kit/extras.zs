// THE FREE HAND while one of this set's guns is out: open, closed, or with a magazine or shells in it. Put into the off hand only when that
// hand is empty (or holds the RSQ sets' own empty hand), and the hand it found is given back when the gun goes away.
class @P@_FreeHand : Weapon
{
	const L_HELD = 2321;
	Default
	{
		Tag "Free Hand";
		Weapon.AmmoUse 0; Weapon.SelectionOrder 9999; Weapon.BobStyle "InverseSmooth";
		+WEAPON.OFFHANDWEAPON +WEAPON.NOALERT +WEAPON.NOAUTOFIRE +WEAPON.WIMPY_WEAPON +WEAPON.NOAUTOSWITCHTO +WEAPON.CHEATNOTWEAPON +INVENTORY.UNDROPPABLE
	}
	void Show(PlayerPawn p, int look, @P@_Gun g)
	{
		let ps = p.player.FindPSprite(PSP_OFFHANDWEAPON);
		bool with = g && look == 2;
		if (ps && ps.Caller == self)
		{
			Name n = look >= 3 ? "TNT1" : with ? g.code .. "K" : "@S@XF";
			ps.Sprite = GetSpriteIndex(n);
			ps.Frame = look == 1 ? 1 : 0;
		}
		let h = p.player.FindPSprite(L_HELD);
		if (!with) { if (h) p.player.SetPsprite(L_HELD, null); return; }
		if (!h)
		{
			h = p.player.GetPSprite(L_HELD);
			h.Caller = self;
			h.SetState(FindState("Held"));
			h = p.player.FindPSprite(L_HELD);
			if (!h) return;
			h.bAddWeapon = false; h.bAddBob = false;
		}
		Name m = g.code .. "J";
		h.Sprite = GetSpriteIndex(m); h.Frame = 0;
		h.x = 0; h.y = WEAPONTOP; h.oldx = 0; h.oldy = WEAPONTOP;
	}
	States
	{
	Spawn: TNT1 A -1; Stop;
	Select: @S@XF A 1 A_Raise(24); Loop;
	Deselect: @S@XF A 1 { player.SetPsprite(L_HELD, null); A_Lower(24); } Loop;
	Ready: @S@XF A 1 { A_WeaponReady(WRF_NOFIRE); if (!(player.ReadyWeapon is "@P@_Gun")) invoker.Show(PlayerPawn(self), 0, null); } Loop;
	Fire: AltFire: Goto Ready;
	Held: TNT1 A -1; Stop;
	Names: @S@XF B 0; Stop;
	}
}

class @P@_DroppedMag : Actor
{
	Default { Radius 4; Height 4; Mass 10; +MISSILE +NOBLOCKMAP +DROPOFF +THRUACTORS +NOTELEPORT BounceType "Doom"; BounceFactor 0.35; WallBounceFactor 0.4; Gravity 0.7; }
	States { Spawn: "####" A 1 { pitch += 19; } Loop; Death: "####" A 0 { pitch = 90; A_StartSound(BounceSound); } "####" A 350; "####" A 1 A_FadeOut(0.05); Wait; }
}
class @P@_Casing : Actor
{
	Default { Radius 1; Height 1; Mass 1; +MISSILE +NOBLOCKMAP +DROPOFF +THRUACTORS +NOTELEPORT BounceType "Doom"; BounceFactor 0.45; WallBounceFactor 0.5; Gravity 0.6; }
	States { Spawn: "####" A 1 { pitch += 47; angle += 31; } Loop; Death: "####" A 0 { pitch = 0; } "####" A 210; "####" A 1 A_FadeOut(0.05); Wait; }
}
class @P@_FlashLight : Actor
{
	Color tint; int age;
	Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY }
	override void Tick() { if (age == 0) A_AttachLight('f', DynamicLight.PointLight, tint, 120, 0, DYNAMICLIGHT.LF_ATTENUATE); if (++age > 3) Destroy(); }
	States { Spawn: TNT1 A -1; Stop; }
}

// gives the guns at the start of a game (a setting) and looks after the free hand
class @P@_Game : EventHandler
{
	Weapon before[MAXPLAYERS];
	bool grips[MAXPLAYERS];
	static bool Grip(PlayerPawn p) { let g = @P@_Game(EventHandler.Find("@P@_Game")); return g && p.player && g.grips[p.PlayerNumber()]; }
	// the off hand's grip, by its key codes in QuestZDoom (443; 436 while the main grip is held)
	override bool InputProcess(InputEvent e)
	{
		if ((e.Type == InputEvent.Type_KeyDown || e.Type == InputEvent.Type_KeyUp) && (e.KeyScan == 443 || e.KeyScan == 436)) SendNetworkEvent("@p@_grip", e.Type == InputEvent.Type_KeyDown);
		return false;
	}
	override void NetworkProcess(ConsoleEvent e) { if (e.Name ~== "@p@_grip" && e.Player >= 0 && e.Player < MAXPLAYERS) grips[e.Player] = e.Args[0]; }
	override void WorldTick()
	{
		for (int i = 0; i < MAXPLAYERS; i++)
		{
			let p = playeringame[i] ? players[i].mo : null;
			if (!p || p.Health <= 0 || players[i].playerstate != PST_LIVE || level.maptime < 5) continue;
			let cv = CVar.GetCVar("@p@_start", players[i]);
			if (level.maptime == 5 && (!cv || cv.GetBool()))
			{
				static const String GUNS[] = { @GUNS@ };
				for (int k = 0; k < @COUNT@; k++) { Name n = GUNS[k]; class<Inventory> c = n; if (c && !p.FindInventory(c)) p.GiveInventory(c, 1); }
				WeaponSlots.SetupWeaponSlots(p);
			}
			let pl = players[i];
			bool up = pl.ReadyWeapon is "@P@_Gun";
			let o = pl.OffhandWeapon;
			if (pl.PendingWeapon != WP_NOCHANGE) continue;
			if (up && !(o is "@P@_FreeHand") && (!o || o.GetClassName() == 'RSQ_Hands'))
			{
				before[i] = o;
				if (!p.FindInventory("@P@_FreeHand")) p.GiveInventory("@P@_FreeHand", 1);
				let f = Weapon(p.FindInventory("@P@_FreeHand"));
				if (f) { f.bOffhandWeapon = true; pl.PendingWeapon = f; if (!o) p.BringUpWeapon(); }
			}
			else if (!up && o is "@P@_FreeHand")
			{
				if (before[i] && before[i].owner == p) pl.PendingWeapon = before[i];
				else { pl.SetPsprite(PSP_OFFHANDWEAPON, null); pl.SetPsprite(@P@_FreeHand.L_HELD, null); pl.OffhandWeapon = null; }
				before[i] = null;
			}
		}
	}
}
