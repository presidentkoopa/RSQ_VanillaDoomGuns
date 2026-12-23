// THE FREE HAND while one of this set's guns is out: open, closed, or with a magazine or shells in it. Put into the off hand only when that
// hand is empty (or holds the RSQ sets' own empty hand), and the hand it found is given back when the gun goes away.
// THE ONE HAND (forge2/onehand.py). Every grip of every gun of the set is a named clip in one small model, and the engine moves the fingers
// from one to the next at the headset's own rate. A model's clip belongs to an actor, not to a layer, so the hand on the gun is an actor of
// its own that its layer is drawn for. Each grip has its own picture of the same hand: the gun's shadow is painted in it.
class @P@_Hand : Inventory
{
	const REGRIP = 7; const PULL = 2;                      // tics: from one grip to another, and for the trigger finger
	Name grip; int at; Name worn;
	Default { Inventory.MaxAmount 1; +DECOUPLEDANIMATIONS +INVENTORY.UNDROPPABLE +INVENTORY.UNTOSSABLE }
	static @P@_Hand Of(PlayerPawn p, class<@P@_Hand> c)
	{
		if (!p.FindInventory(c)) p.GiveInventory(c, 1);
		return @P@_Hand(p.FindInventory(c));
	}
	void Hold(Name g, int frame = 0, bool smooth = true) { [grip, at, worn] = Pose(self, g, frame, smooth, grip, at, worn); }
	// any actor made of the hand: a grip, how far through it, and what it was doing before
	static Name, int, Name Pose(Actor a, Name g, int frame, bool smooth, Name was, int wasAt, Name wore)
	{
		// each grip's picture has its own shadows painted in it. Put on as the fingers set off, a closing hand is black inside while it is still open:
		// so it changes half way, when nothing can be told apart; an opening hand changes at once
		if (was != g) a.special2 = level.maptime;
		bool due = !smooth || was == 'None' || wore == 'None' || wore == 'away' || g == 'open' || level.maptime < a.special2 || level.maptime - a.special2 >= REGRIP / 2 + 1;
		if (wore != g && g != 'away' && due)
		{
			String pic = g .. "_hand.png"; Name n = pic;
			a.A_ChangeModel("", 0, "", "", 0, "@PATH@", n, CMDL_USESURFACESKIN);
			wore = g;
		}
		if (was != g || wasAt != frame) a.SetAnimation(g, 0, frame, interpolateTics: was == g ? PULL : REGRIP, flags: smooth && was != 'None' ? 0 : SAF_INSTANT);
		return g, frame, wore;
	}
	States { Spawn: TNT1 A -1; Stop; Show: @S@XH A -1; Stop; }
}
class @P@_HandRight : @P@_Hand { }
class @P@_HandLeft : @P@_Hand { }

// the hand that is not on the gun: open, closed, or with a magazine or shells in it. Two ways to draw it: the one hand's clips, or, with the
// avatar's body on, that body's own gauntlet, which is a model a pose (forge2/suit.py)
class @P@_FreeHand : Weapon
{
	const L_HELD = 2321;
	Name grip, worn, held; int at; bool suited;
	int looks; @P@_Gun gun;                                     // as the gun last asked
	Default
	{
		Tag "Free Hand";
		Weapon.AmmoUse 0; Weapon.SelectionOrder 9999; Weapon.BobStyle "InverseSmooth";
		+DECOUPLEDANIMATIONS
		+WEAPON.OFFHANDWEAPON +WEAPON.NOALERT +WEAPON.NOAUTOFIRE +WEAPON.WIMPY_WEAPON +WEAPON.NOAUTOSWITCHTO +WEAPON.CHEATNOTWEAPON +INVENTORY.UNDROPPABLE
	}
	void Show(PlayerPawn p, int look, @P@_Gun g) { looks = look; gun = g; Wear(p); }
	// this hand's own state puts its first sprite back every tic, and it may tick after the gun: so it dresses itself again
	action void A_Dress() { let p = PlayerPawn(self); if (!(player.ReadyWeapon is "@P@_Gun")) { invoker.looks = 0; invoker.gun = null; } invoker.Wear(p); }
	void Wear(PlayerPawn p)
	{
		int look = looks, suit = @P@_At.Suit(p); let g = gun;
		bool with = g && look == 2;
		if ((suit != 0) != suited)                              // the other pair of hands: forget this one's clip, picture and magazine
		{
			suited = suit != 0; bDecoupledAnimations = !suited;
			A_ChangeModel("", 0, flags: CMDL_USESURFACESKIN);
			A_ChangeModel("", 1, flags: CMDL_HIDEMODEL);
			grip = 'None'; worn = 'None'; held = 'None';
		}
		let h = p.player.FindPSprite(L_HELD);
		if (!suited)
		{
			if (h) p.player.SetPsprite(L_HELD, null);
			Name n = look >= 3 ? "away" : with ? g.grip .. "_carry" : look == 1 ? "fist" : "open";      // away: the other left hand is drawn on the gun
			[grip, at, worn] = @P@_Hand.Pose(self, n, 0, n != 'away' && grip != 'away', grip, at, worn);
			Name m = with ? g.grip .. "_held.iqm" : "None";
			if (m != held)
			{
				if (m == 'None') A_ChangeModel("", 1, flags: CMDL_HIDEMODEL);
				else { String s = g.grip .. "@TEX@"; Name k = s; A_ChangeModel("", 1, "@PATH@", m, 0, "@PATH@", k, CMDL_USESURFACESKIN); }
				held = m;
			}
			return;
		}
		let ps = p.player.FindPSprite(PSP_OFFHANDWEAPON);
		if (ps && ps.Caller == self)
		{
			Name n = look >= 3 ? "TNT1" : with ? g.code .. "W" : "@S@XG";
			ps.Sprite = GetSpriteIndex(n);
			ps.Frame = (look == 1 ? 1 : 0) + (look < 3 ? @P@_At.SuitFrame(suit) : 0);
		}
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
		h.Sprite = GetSpriteIndex(m); h.Frame = g.stack > 0 ? g.Gone(g.clock) : 0;
		h.x = 0; h.y = WEAPONTOP; h.oldx = 0; h.oldy = WEAPONTOP;
	}
	// the engine asks the off hand's weapon where the layers of the hand on the gun are, because that hand is not the gun's own: they kick with it
	ui int asked; ui double askedAt;                             // the engine asks the second question wrongly: gun.zs, ModifyBobLayer3D
	ui @P@_LayerGuest guest; ui bool guestAsked;
	override Vector3, Vector3 ModifyBobLayer3D(Vector3 t, Vector3 r, int layer, double f)
	{
		asked = layer; askedAt = f;
		if (layer >= @P@_LayerGuest.FROM && layer != PSP_OFFHANDWEAPON)                        // a guest's layer (below): RSQ Avatar's arms
		{
			if (!guestAsked) { guestAsked = true; guest = @P@_LayerGuest.Find(); }
			if (guest && guest.Has(layer)) [t, r] = guest.Place(self, layer, f);
			return t, r;
		}
		let g = owner && owner.player ? @P@_Gun(owner.player.ReadyWeapon) : null;
		if (g && (layer == @P@_Gun.L_HAND || layer == @P@_Gun.L_OFF || (layer >= @P@_Gun.L_PARTS && layer <= @P@_Gun.L_PART))) { [t, r] = g.ModifyBobLayer3D(t, r, layer, f); }
		return t, r;
	}
	override Vector3 ModifyBobPivotLayer3D(int layer, double f)
	{
		layer = asked; f = askedAt;
		let g = owner && owner.player ? @P@_Gun(owner.player.ReadyWeapon) : null;
		return g && (layer == @P@_Gun.L_HAND || layer == @P@_Gun.L_OFF || (layer >= @P@_Gun.L_PARTS && layer <= @P@_Gun.L_PART)) ? g.ModifyBobPivotLayer3D(layer, f) : BobPivot3D;
	}
	States
	{
	Spawn: TNT1 A -1; Stop;
	Select: @S@XF A 1 { A_Raise(24); A_Dress(); } Loop;
	Deselect: @S@XF A 1 { invoker.looks = 0; invoker.gun = null; A_Dress(); A_Lower(24); } Loop;
	Ready: @S@XF A 1 { A_WeaponReady(WRF_NOFIRE); A_Dress(); } Loop;
	Fire: AltFire: Goto Ready;
	Held: TNT1 A -1; Stop;
	Names: @S@XF B 0; @S@XG ABCDEFGHIJKLMNOP 0; Stop;
	}
}

// A GUEST ON THESE HANDS. The engine asks the weapon in the OTHER hand, every frame, where a layer goes that is not the ready gun's
// (hw_weapon.cpp, GetWeaponPosition3D), and that weapon is always one of this set's: the free hand, or the second of a pair. So a pack that wants
// layers of its own drawn with these guns, moved every frame as they are, makes a class of this one, and the set finds it by itself. RSQ Avatar's
// arms are such layers: without this they stand in the world, move 35 times a second, and the guns are drawn over them.
// The set starts without any guest too. (From the RSQ Avatar session, avatar-armlayer-vanilla-not-tested, 2026-12-22.)
class @P@_LayerGuest ui
{
	const FROM = 3000;                                          // this set's own layers are all below it, but for the other hand's own (PSP_OFFHANDWEAPON)
	virtual bool Has(int layer) { return false; }
	virtual Vector3, Vector3 Place(Weapon w, int layer, double f) { return (0, 0, 0), (0, 0, 0); }
	static @P@_LayerGuest Find()
	{
		for (int i = 0; i < AllClasses.Size(); i++)
		{
			let c = (class<@P@_LayerGuest>)(AllClasses[i]);
			if (c && c != "@P@_LayerGuest") return @P@_LayerGuest(new(c));
		}
		return null;
	}
}

// WHAT FALLS OUT OF A GUN lies ON the floor: its middle is `thick` cm above it (half as thick as it is). It lay in it to the waist.
class @P@_Dropped : Actor
{
	double thick;
	Default { +MISSILE +NOBLOCKMAP +DROPOFF +THRUACTORS +NOTELEPORT BounceType "Doom"; }
	void Settle() { pitch = 0; roll = 0; vel = (0, 0, 0); bNoInteraction = true; OnTop(); A_StartSound(BounceSound); }
	void OnTop() { SetZ(floorz + thick * 0.36 * Scale.y + 0.2); }          // (nothing moves it from here: left to the engine, it is put back into the floor)
}
// A magazine. With "ammo stays in" (a setting) it keeps its rounds: it glows by how many, green when full to red for the last one, and nothing when
// it is empty. Take it by hand, or walk back over it.
class @P@_DroppedMag : @P@_Dropped
{
	int left, full, lying; class<Ammo> kind; bool been;
	Default { Radius 4; Height 4; Mass 10; BounceFactor 0.35; WallBounceFactor 0.4; Gravity 0.7; }
	static Color Tint(double f) { f = clamp(f, 0, 1); return Color(int(255 * min(1, 2 - 2 * f)), int(255 * min(1, 2 * f)), 20); }
	state Lie()
	{
		if (lying == 0) Settle(); else OnTop();
		lying += 4;
		if (left <= 0) return lying > 350 ? ResolveState("Gone") : ResolveState(null);
		let me = players[consoleplayer].mo;
		if (me && (me.pos - pos).Length() < 1400)
		{
			Color c = Tint(full > 1 ? (left - 1) / double(full - 1) : 1);
			let g = @P@_Game(EventHandler.Find("@P@_Game"));
			if (g && g.fx) { g.Puff(@P@_Game.GW, pos + (0, 0, 5), (0, 0, 0), 22, 0, 9, 0.6, @P@_Game.LIT | @P@_Game.ADD, c); g.Puff(@P@_Game.GW, pos + (0, 0, 2), (0, 0, 0), 9, 0, 9, 1.0, @P@_Game.LIT | @P@_Game.ADD, c); }
			else { A_SpawnParticle(c, SPF_FULLBRIGHT, 9, 14, 0, 0, 0, 1.5, 0, 0, 0, 0, 0, 0, 0.35, 0.02); A_SpawnParticle(c, SPF_FULLBRIGHT, 9, 5, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0.8, 0.05); }
		}
		for (int i = 0; i < MAXPLAYERS; i++)
		{
			let p = playeringame[i] ? players[i].mo : null;
			if (!p || p.Health <= 0) continue;
			double far = (p.pos.xy - pos.xy).Length();
			if (far > 48) { if (p == target) been = true; continue; }      // the one who dropped it has to have left it first
			if (far > 26 || abs(p.pos.z - pos.z) > 40 || (p == target && !been)) continue;
			Pocket(p);
			break;
		}
		return ResolveState(null);
	}
	void Pocket(PlayerPawn p)
	{
		let a = kind ? Ammo(p.FindInventory(kind)) : null;
		int n = a ? min(left, max(0, a.MaxAmount - a.Amount)) : 0;
		if (n <= 0) return;
		a.Amount += n; left -= n; lying = 4;
		p.A_StartSound("misc/i_pkup", CHAN_ITEM); if (p.player) p.player.bonuscount = 6;
	}
	States { Spawn: "####" "#" 1 { pitch += 19; } Loop; Death: "####" "#" 1; Rest: "####" "#" 4 { return Lie(); } Loop; Gone: "####" "#" 1 A_FadeOut(0.05); Wait; }
}
class @P@_Casing : @P@_Dropped
{
	Default { Radius 1; Height 1; Mass 1; BounceFactor 0.45; WallBounceFactor 0.5; Gravity 0.6; }
	States { Spawn: "####" A 1 { pitch += 47; angle += 31; } Loop; Death: "####" A 1; "####" A 0 { Settle(); } "####" A 210; "####" A 1 A_FadeOut(0.05); Wait; }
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
			let cv = CVar.GetCVar("@p@_begin_test", players[i]);
			int with = cv ? cv.GetInt() : 0;
			if (since[i] == 5 && with == 1)                         // the shotgun, whoever's it is by now, full, with what came with it in his pocket
			{
				class<Actor> c = Actor.GetReplacement("Shotgun"); class<Inventory> n = (class<Inventory>)(c);
				if (n && !p.FindInventory(n)) { p.GiveInventory(n, 1); let g = @P@_Gun(p.FindInventory(n)); if (g && g.AmmoType1) { g.TopUp(); let a = Ammo(p.FindInventory(g.AmmoType1)); if (a) a.Amount = max(a.Amount, 8); } WeaponSlots.SetupWeaponSlots(p); }
			}
			if (since[i] == 5 && with == 2)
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
			// the other hand: empty, or with the second of a pair (alt fire takes it out and puts it away: gun.zs, A_Selector)
			let mg = @P@_Gun(pl.ReadyWeapon); Name want = '@P@_FreeHand';
			if (mg && since[i] == 5 && with == 3) mg.two = true;
			if (mg && mg.two && mg.MayTwo(p)) want = mg.twinKind;
			if (up && !(o is want) && (!o || o is "@P@_FreeHand" || o is "@P@_Gun" || o.GetClassName() == 'RSQ_Hands'))
			{
				if (!(o is "@P@_FreeHand") && !(o is "@P@_Gun")) before[i] = o;
				class<Inventory> wc = want;
				if (!p.FindInventory(wc)) p.GiveInventory(wc, 1);
				let f = Weapon(p.FindInventory(wc));
				if (f) { f.bOffhandWeapon = true; pl.PendingWeapon = f; if (!o) p.BringUpWeapon(); }
			}
			else if (!up && (o is "@P@_FreeHand" || o is "@P@_Gun"))
			{
				if (before[i] && before[i].owner == p) pl.PendingWeapon = before[i];
				else { pl.SetPsprite(PSP_OFFHANDWEAPON, null); pl.OffhandWeapon = null; }
				before[i] = null;
			}
		}
	}
}
