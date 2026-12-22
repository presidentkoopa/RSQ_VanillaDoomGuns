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
	int looks; @P@_Gun gun;                                     // as the gun last asked
	void Show(PlayerPawn p, int look, @P@_Gun g) { looks = look; gun = g; Wear(p); }
	// this hand's own state puts its first sprite back every tic, and it may tick after the gun: so it dresses itself again
	action void A_Dress() { let p = PlayerPawn(self); if (!(player.ReadyWeapon is "@P@_Gun")) { invoker.looks = 0; invoker.gun = null; } invoker.Wear(p); }
	void Wear(PlayerPawn p)
	{
		int look = looks; let g = gun;
		let ps = p.player.FindPSprite(PSP_OFFHANDWEAPON);
		bool with = g && look == 2;
		if (ps && ps.Caller == self)
		{
			int suit = @P@_At.Suit(p);
			Name n = look >= 3 ? "TNT1" : with ? g.code .. (suit ? "W" : "K") : suit ? "@S@XG" : "@S@XF";
			ps.Sprite = GetSpriteIndex(n);
			ps.Frame = (look == 1 ? 1 : 0) + (suit && look < 3 ? (suit == 2 ? 2 : 0) + (@P@_At.LeftHanded() ? 4 : 0) : 0);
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
	Select: @S@XF A 1 { A_Raise(24); A_Dress(); } Loop;
	Deselect: @S@XF A 1 { invoker.looks = 0; invoker.gun = null; A_Dress(); A_Lower(24); } Loop;
	Ready: @S@XF A 1 { A_WeaponReady(WRF_NOFIRE); A_Dress(); } Loop;
	Fire: AltFire: Goto Ready;
	Held: TNT1 A -1; Stop;
	Names: @S@XF B 0; @S@XG ABCDEFGH 0; Stop;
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
	PlayerPawn body[MAXPLAYERS]; int since[MAXPLAYERS];         // who has just come into the game, or back from the dead
	// what a player starts with is not replaced by the game, only what lies on the floor: so it is changed here, bullet for bullet
	void Swap(PlayerPawn p)
	{
		Array<Weapon> old;
		for (let i = p.Inv; i; i = i.Inv) { let w = Weapon(i); if (w && !(w is "@P@_Gun") && Actor.GetReplacement(w.GetClass()) is "@P@_Gun") old.Push(w); }
		let pl = p.player;
		for (int k = 0; k < old.Size(); k++)
		{
			class<Actor> r = Actor.GetReplacement(old[k].GetClass());
			class<Weapon> c = r.GetClassName();
			if (!c) continue;
			let kind = GetDefaultByType(c).AmmoType1;
			let a = kind ? Ammo(p.FindInventory(kind)) : null;
			int had = a ? a.Amount : 0;
			bool held = pl.ReadyWeapon == old[k] || pl.PendingWeapon == old[k];
			if (!p.FindInventory(c)) p.GiveInventory(c, 1);
			let g = @P@_Gun(p.FindInventory(c));
			if (!g) continue;
			a = kind ? Ammo(p.FindInventory(kind)) : null;
			if (a) a.Amount = max(0, had - g.rounds - (g.chamber ? 1 : 0));
			if (held) { pl.ReadyWeapon = null; pl.SetPsprite(PSP_WEAPON, null); pl.PendingWeapon = g; }
			old[k].Destroy();
			if (held) p.BringUpWeapon();
		}
		WeaponSlots.SetupWeaponSlots(p);
	}
	// WHERE THE HANDS ARE FROM THE BODY, measured in the frame that drew them. The engine writes a hand's place while it draws, against where the eye
	// was then; read a tic later, against where the body has walked to, a still hand jumps by a whole step (40 cm at a run). That threw punches and
	// magazines. As RSVR_HandSync in PresidentKoopa's BD22 VR has it: a PC hangs the hands on the frame's own eye, a Quest on the body.
	Vector3 hands[MAXPLAYERS * 2]; int handsAt[MAXPLAYERS];
	ui int sentA, sentB, sentTic;
	override void RenderOverlay(RenderEvent e)
	{
		let mo = players[consoleplayer].mo;
		if (!mo || !mo.OverrideAttackPosDir || mo.AttackPos == mo.OffhandPos || !(mo.player.ReadyWeapon is "@P@_Gun")) return;
		bool pc = @P@_At.F('vr_mode', 0) == 10;
		Vector3 from = (pc ? e.ViewPos.xy : mo.pos.xy, e.ViewPos.z);
		int a = Pack(@P@_At.Round(mo.AttackPos - from, -mo.angle)), b = Pack(@P@_At.Round(mo.OffhandPos - from, -mo.angle));
		if (a == sentA && b == sentB && level.maptime < sentTic + 3 && level.maptime >= sentTic) return;
		sentA = a; sentB = b; sentTic = level.maptime;
		SendNetworkEvent("@p@_hands", a, b);
	}
	static clearscope int Pack(Vector3 v) { return (clamp(int(round(v.x * 8)), -511, 511) & 0x3FF) | ((clamp(int(round(v.y * 8)), -511, 511) & 0x3FF) << 10) | ((clamp(int(round(v.z * 8)), -511, 511) & 0x3FF) << 20); }
	static clearscope double Third(int a, int n) { int x = (a >> n) & 0x3FF; return (x > 511 ? x - 1024 : x) / 8.0; }
	// a hand's place from the body: x and y from its middle, z from its eyes. In the room's directions, map units
	static Vector3 HandFrom(PlayerPawn p, int hand)
	{
		let g = @P@_Game(EventHandler.Find("@P@_Game"));
		int i = p.PlayerNumber();
		if (g && g.handsAt[i] > 0 && level.maptime + 1 - g.handsAt[i] <= 6) return @P@_At.Round(g.hands[i * 2 + hand], p.angle);
		Vector3 at = hand ? p.OffhandPos : p.AttackPos;
		return (at.xy - p.pos.xy, at.z - p.player.viewz);
	}
	static bool Grip(PlayerPawn p) { let g = @P@_Game(EventHandler.Find("@P@_Game")); return g && p.player && g.grips[p.PlayerNumber()]; }
	// the off hand's grip, by its key codes in QuestZDoom (443; 436 while the main grip is held)
	override bool InputProcess(InputEvent e)
	{
		if ((e.Type == InputEvent.Type_KeyDown || e.Type == InputEvent.Type_KeyUp) && (e.KeyScan == 443 || e.KeyScan == 436)) SendNetworkEvent("@p@_grip", e.Type == InputEvent.Type_KeyDown);
		return false;
	}
	override void NetworkProcess(ConsoleEvent e)
	{
		if (e.Name ~== "@p@_hands" && e.Player >= 0 && e.Player < MAXPLAYERS)
		{
			for (int h = 0; h < 2; h++) hands[e.Player * 2 + h] = (Third(e.Args[h], 0), Third(e.Args[h], 10), Third(e.Args[h], 20));
			handsAt[e.Player] = level.maptime + 1;
		}
		else if (e.Name ~== "@p@_grip" && e.Player >= 0 && e.Player < MAXPLAYERS) grips[e.Player] = e.Args[0];
	}
	override void WorldTick()
	{
		FxTick();
		Fly();
		for (int i = 0; i < MAXPLAYERS; i++)
		{
			let p = playeringame[i] ? players[i].mo : null;
			if (!p || p.Health <= 0 || players[i].playerstate != PST_LIVE) continue;
			if (body[i] != p) { body[i] = p; since[i] = 0; }
			if (++since[i] == 1) Swap(p);
			if (since[i] < 5) continue;
			let cv = CVar.GetCVar("@p@_start", players[i]);
			if (since[i] == 5 && (!cv || cv.GetBool()))
			{
				static const String GUNS[] = { @GUNS@ };
				for (int k = 0; k < @COUNT@; k++) { Name n = GUNS[k]; class<Inventory> c = n; if (c && !p.FindInventory(c) && !(@P@_Gun.Doom1() && Actor.GetReplacement("SuperShotgun") == c)) p.GiveInventory(c, 1); }
				// every gun and nothing to put in them is no fun: as much as he can carry of all four, and every gun loaded besides
				static const String KINDS[] = { "Clip", "Shell", "RocketAmmo", "Cell" };
				for (int k = 0; k < 4; k++) { Name n = KINDS[k]; class<Ammo> c = n; if (!c) continue; if (!p.FindInventory(c)) p.GiveInventory(c, 1); let a = Ammo(p.FindInventory(c)); if (a) a.Amount = max(a.Amount, a.MaxAmount); }
				for (let q = p.Inv; q; q = q.Inv) { let g = @P@_Gun(q); if (g && !g.Direct() && g.AmmoType1) g.TopUp(); }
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
