// WHAT CAN BE PUT ON A GUN (forge2/mounts.py). A gun has up to seven places. What is on one is a layer of the gun's own, set at that place and
// moving with whatever the place is on: the frame, the slide or the barrels (on = the charge part), the magazine.
//
// A set's own attachments are drawn as the gun's, so nothing in the other hand can move them. Another pack's (any pk3 made by Forge 2) are found
// by name through its ForgePartsService and drawn as their own item's; the engine asks the off hand's weapon where those are, so they are only
// shown while that is this set's free hand.
extend class @P@_Gun
{
	const L_PARTS = 2330; const L_LENS = 2337; const L_PART = 2338; const PLACES = 7; const TOUCH_CM = 5.0;
	const ON_BODY = 0; const ON_RACK = 1; const ON_MAG = 2;
	Vector3 mountAt[PLACES]; int mountSize[PLACES], mountOn[PLACES];            // from the design. size 0: no such place
	Name fitted[PLACES], after[PLACES]; String fitLook[PLACES];                 // what is on each, and what was last taken off it
	Name partIn; String heldLook; Vector3 partAt, partWas; bool partHome;       // one in the free hand (By Hand)
	int baseClip, fMore, fBlade, fWait, fUse, launchWait, stabWait, lensAt; bool fLight, fLaser, fSight, fLens;
	double fQuiet, fSpread, fKick, fHurt, fLong; Vector3 sightOn; Name fLaunch, fAmmo; Color fTint;
	Actor lamplight, spot;

	clearscope Vector3 Off(Vector3 v) { double w = @P@_At.F('vr_weaponScale', 1); return (v.y * w, v.z * w, -v.x * w); }      // a place on the gun, as the engine moves layers
	Vector3 Hand0(PlayerPawn p) { return side ? p.OffhandPos : p.AttackPos; }
	clearscope Vector3 Eye() { return fSight ? sightOn : sightAt; }
	clearscope Vector3 Nose() { return muzzleAt + (fLong, 0, 0); }
	clearscope int PlaceOf(int layer) { return layer >= L_PARTS && layer < L_PARTS + PLACES ? layer - L_PARTS : layer == L_LENS ? lensAt : -1; }
	clearscope int Host(int i) { return mountOn[i] == ON_RACK ? L_RACK : mountOn[i] == ON_MAG ? L_MAG : PSP_WEAPON; }

	void Bare() { for (int i = 0; i < PLACES; i++) { if (side) mountSize[i] = 0; fitted[i] = 'None'; after[i] = 'None'; } partIn = 'None'; baseClip = clipSize; Refit(); }
	int On() { int n = 0; for (int i = 0; i < PLACES; i++) if (fitted[i] != 'None') n |= 1 << i; return n; }

	// what all of them together do to it
	void Refit()
	{
		fMore = 0; fBlade = 0; fWait = 0; fUse = 0; fLight = false; fLaser = false; fSight = false; fLens = false; fScope = false;
		fQuiet = 0; fSpread = 1; fKick = 1; fHurt = 1; fLong = 0; fLaunch = 'None'; fAmmo = 'None'; fTint = Color(255, 240, 210);
		for (int i = 0; i < PLACES; i++)
		{
			if (fitted[i] == 'None') continue;
			String a = @P@_Parts.About(fitted[i]);
			if (a == "") { fitted[i] = 'None'; continue; }                      // the pack it came from is not loaded any more
			fitLook[i] = @P@_Parts.Get(a, "look");
			fQuiet = max(fQuiet, @P@_Parts.Num(a, "quiet", 0));
			fSpread *= @P@_Parts.Num(a, "spread", 1); fKick *= @P@_Parts.Num(a, "kick", 1); fHurt *= @P@_Parts.Num(a, "hurt", 1);
			fMore += int(@P@_Parts.Num(a, "more", 0));
			if (i == 0) fLong = @P@_Parts.Num(a, "long", 0);
			fBlade = max(fBlade, int(@P@_Parts.Num(a, "blade", 0)));
			if (@P@_Parts.Num(a, "light", 0) > 0) fLight = true;
			if (@P@_Parts.Num(a, "laser", 0) > 0) fLaser = true;
			String s = @P@_Parts.Get(a, "sight");
			if (s != "") { fSight = true; lensAt = i; fLens = @P@_Parts.Num(a, "lens", 0) > 0; sightOn = mountAt[i] + @P@_Parts.Vec(s); }
			s = @P@_Parts.Get(a, "scope");
			if (s != "") { fScope = true; scopeAt = mountAt[i] + @P@_Parts.Vec(s); scopeHalf = @P@_Parts.Num(a, "glass", 1); zoomTop = int(@P@_Parts.Num(a, "power", 3)); zoom = zoomTop; scopePic = @P@_Parts.Get(a, "cam"); lensAt = i; fLens = true; fSight = true; sightOn = scopeAt; }
			s = @P@_Parts.Get(a, "fires");
			if (s != "") { fLaunch = s; s = @P@_Parts.Get(a, "ammo"); fAmmo = s; fWait = int(@P@_Parts.Num(a, "wait", 35)); fUse = int(@P@_Parts.Num(a, "use", 1)); }
		}
		int now = baseClip + (loading == BELT ? 0 : fMore), room = works == BREAKS ? now : now - 1;
		if (loading != BELT && rounds > room) { GiveBack(rounds - room); rounds = room; }
		clipSize = now;
	}

	// an attachment's own sound, or the kit's
	void PartSay(PlayerPawn p, Name n, String ev, double vol = 1)
	{
		String a = @P@_Parts.About(n), own = @P@_Parts.Get(a, "s_" .. ev);
		if (own == "" && @P@_Parts.Num(a, "place", -1) == 0 && (ev == "on" || ev == "off")) ev = "screw_" .. ev;
		Sound s = own != "" ? own : "@p@/parts/" .. ev;
		p.A_StartSound(s, CHAN_AUTO, 0, vol);
	}
	Name With(Name what) { for (int i = 0; i < PLACES; i++) if (fitted[i] != 'None' && @P@_Parts.Get(@P@_Parts.About(fitted[i]), what) != "") return fitted[i]; return 'None'; }

	// one more or one fewer in the bag
	static bool Bag(PlayerPawn p, Name n, int by)
	{
		class<Inventory> c = n;
		if (!c) return false;
		let i = p.FindInventory(c);
		if (by > 0)
		{
			if (!i) { p.GiveInventory(c, 1); return true; }
			i.Amount = min(i.MaxAmount, i.Amount + by);
			return true;
		}
		if (!i || i.Amount < -by) return false;
		i.Amount += by;
		return true;
	}
	bool Fits(Name n, int i)
	{
		if (mountSize[i] < 1) return false;
		String a = @P@_Parts.About(n);
		return a != "" && int(@P@_Parts.Num(a, "place", -1)) == i && @P@_Parts.Num(a, "size", 1) <= mountSize[i] && @P@_Parts.Num(a, "most", 3) >= mountSize[i];
	}
	// the next one he has that goes there, after `was`; None after the last
	Name Next(PlayerPawn p, int i, Name was)
	{
		bool past = was == 'None';
		for (let v = p.Inv; v; v = v.Inv)
		{
			Name n = v.GetClassName();
			if (n == was) { past = true; continue; }
			if (past && v.Amount > 0 && Fits(n, i)) return n;
		}
		return 'None';
	}
	// put one on (None: only take off what is there). True: something changed
	bool Mounted(PlayerPawn p, int i, Name n, bool inHand = false)
	{
		if (i < 0 || i >= PLACES || mountSize[i] < 1 || n == fitted[i]) return false;
		if (n != 'None' && (!Fits(n, i) || (!inHand && !Bag(p, n, -1)))) return false;
		Name was = fitted[i];
		if (was != 'None') Bag(p, was, 1);
		fitted[i] = n;
		Refit();
		PartSay(p, n == 'None' ? was : n, n == 'None' ? "off" : "on");
		@P@_At.Buzz(p, 1 - side, 0.7, 3); @P@_At.Buzz(p, side, 0.4, 2);
		return true;
	}
	Vector3 MountNow(int i) { return mountAt[i] - (mountOn[i] == ON_RACK && works != BREAKS ? rack : 0, 0, 0); }
	int Near(Vector3 hand, Name fit = 'None')
	{
		int best = -1; double near = TOUCH_CM * assist;
		for (int i = 0; i < PLACES; i++)
		{
			if (mountSize[i] < 1 || (fit != 'None' && !Fits(fit, i))) continue;
			double d = (hand - MountNow(i)).Length();
			if (d < near) { near = d; best = i; }
		}
		return best;
	}

	// the free hand at a place. Simple: squeeze there, and the next one you have goes on. By hand: take it off, carry it, push it on
	bool Swaps(PlayerPawn p, bool both, bool press, bool held, Vector3 hand)
	{
		partWas = partAt;
		if (partIn != 'None')
		{
			if (!both) { Bag(p, partIn, 1); partIn = 'None'; return false; }
			partAt = hand;
			int m = Near(hand, partIn);
			if (m >= 0 && fitted[m] != 'None') m = -1;
			if ((m >= 0) != partHome) { partHome = m >= 0; if (partHome) @P@_At.Buzz(p, 1 - side, 0.35, 2); }
			if (held) return true;
			if (m < 0 || !Mounted(p, m, partIn, true)) { Bag(p, partIn, 1); @P@_At.Buzz(p, 1 - side, 0.2, 2); }
			partIn = 'None';
			return true;
		}
		if (!both || !press || racking || tossing || opened || (phase != IDLE && phase != EMPTY)) return false;
		int m = Near(hand);
		if (m < 0) return false;
		double d = (hand - MountNow(m)).Length();
		if (hasRack && (hand - (knobAt - (rack, 0, 0))).Length() < d) return false;                  // nearer to what loads the gun: that comes first
		if (loading == MAGAZINE && magIn && !Direct() && (hand - magGrabAt).Length() < d) return false;
		if (@P@_At.Opt(p, "depth", 0) == 0) return Mounted(p, m, Next(p, m, fitted[m]));
		Name n = fitted[m];
		if (n != 'None') { after[m] = n; fitted[m] = 'None'; Refit(); PartSay(p, n, "off"); }
		else
		{
			n = Next(p, m, after[m]);
			if (n == 'None') n = Next(p, m, 'None');
			if (n == 'None' || !Bag(p, n, -1)) return false;
		}
		partIn = n; heldLook = @P@_Parts.Get(@P@_Parts.About(n), "look"); partAt = hand; partWas = hand; partHome = true;
		@P@_At.Buzz(p, 1 - side, 0.5, 2);
		return true;
	}

	// ---- drawn
	void Part(PlayerPawn p, int id, Name n, String look, bool on, int frame = 0)
	{
		class<Inventory> c = n;
		bool own = c is "@P@_Part";
		let by = own ? null : p.FindInventory(c);
		if (!c || (!own && (!by || !(p.player.OffhandWeapon is "@P@_FreeHand")))) on = false;
		if (!on) { Layer(p, id, "PartShow", false); return; }
		if (own) Layer(p, id, "PartShow", true); else Layer(p, id, "Show", true, -1, by);
		let ps = p.player.FindPSprite(id + side * 30);
		if (!ps) return;
		Name s = look;
		ps.Sprite = GetSpriteIndex(s); ps.Frame = frame;
	}
	void PartLayers(PlayerPawn p)
	{
		for (int i = 0; i < PLACES; i++) Part(p, L_PARTS + i, fitted[i], fitLook[i], fitted[i] != 'None' && (mountOn[i] != ON_MAG || magIn));
		Part(p, L_LENS, fSight ? fitted[lensAt] : 'None', fSight ? fitLook[lensAt] : "", fSight && fLens, 1);
		Part(p, L_PART, partIn, heldLook, partIn != 'None');
	}
	void NoParts(PlayerPawn p)
	{
		for (int i = L_PARTS; i <= L_PART; i++) p.player.SetPsprite(i + side * 30, null);
		if (partIn != 'None') { Bag(p, partIn, 1); partIn = 'None'; }
		if (spot) spot.Destroy();
		if (lamplight) lamplight.Destroy();
		if (scopeCam) scopeCam.Destroy();
	}

	// ---- what they do while the gun is up
	void PartWork(PlayerPawn p)
	{
		if (launchWait > 0) launchWait--;
		if (stabWait > 0) stabWait--;
		Scoped(p);
		bool ok = @P@_At.Good(p, side) || !p.OverrideAttackPosDir;
		// where the bullets go, marked
		if (fLaser && ok)
		{
			double up = Rise();
			Vector3 at = Hand0(p), w = @P@_At.Way(p, side, (cos(up), 0, sin(up)));
			if (!@P@_At.Good(p, side)) at = p.pos + (0, 0, p.height * 0.7);
			FLineTraceData d;
			p.LineTrace(VectorAngle(w.x, w.y), 8192, -VectorAngle(w.xy.Length(), w.z), TRF_ABSPOSITION, at.z, at.x, at.y, d);
			if (d.HitType != TRACE_HitNone && d.HitType != TRACE_HasHitSky)
			{
				Vector3 to = d.HitLocation - d.HitDir * 1.5;
				if (!spot) spot = Actor.Spawn("@P@_LaserDot", to, NO_REPLACE); else spot.SetOrigin(to, true);
				if (spot) { double s = clamp(d.Distance / 9000.0, 0.02, 0.20); spot.Scale = (s, s); }
			}
			else if (spot) spot.Destroy();
		}
		else if (spot) spot.Destroy();
		if (fLight && ok)
		{
			Vector3 at = @P@_At.At(p, side, Nose() + (4, 0, 0)), w = @P@_At.Way(p, side, (1, 0, 0));
			if (!lamplight)
			{
				let l = DynamicLight(Actor.Spawn("SpotLight", at, NO_REPLACE));
				if (l) { l.args[0] = fTint.r; l.args[1] = fTint.g; l.args[2] = fTint.b; l.args[3] = 640; l.SpotInnerAngle = 9; l.SpotOuterAngle = 24; l.bAttenuate = false; }
				lamplight = l;
			}
			else lamplight.SetOrigin(at, true);
			if (lamplight) { lamplight.angle = VectorAngle(w.x, w.y); lamplight.pitch = -VectorAngle(w.xy.Length(), w.z); }
		}
		else if (lamplight) lamplight.Destroy();
		// a blade goes in as fast as the hand does
		if (fBlade > 0 && stabWait == 0)
		{
			Vector3 fw = @P@_At.Way(p, side, (1, 0, 0));
			if (mainGo dot fw > 5)
			{
				Vector3 a = @P@_At.At(p, side, muzzleAt), b = @P@_At.At(p, side, muzzleAt + (max(fLong, 12), 0, 0));
				let v = @P@_Blow.Touch(p, a, b, 10);
				if (v)
				{
					b.z = clamp(b.z, v.pos.z + 4, v.pos.z + max(6, v.height - 4));
					@P@_Blow.Land(p, v, b, fBlade, 'Melee', fw.xy, 3);
					PartSay(p, With('blade'), "stab");
					@P@_At.Buzz(p, side, 1.0, 4);
					stabWait = 14;
				}
			}
		}
	}
	clearscope double Rise() { Vector3 e = Eye(); return zeroCm > 0 || fSight ? atan(e.z * @P@_At.F('vr_weaponScale', 1) / (zeroCm > 0 ? zeroCm : 2000)) : 0; }
	// the second barrel
	action bool A_Launch()
	{
		let w = invoker; let p = PlayerPawn(self);
		if (w.fLaunch == 'None') return false;
		class<Actor> what = w.fLaunch; class<Inventory> kind = w.fAmmo;
		if (!what) return false;
		if (w.launchWait > 0) return true;
		if (kind && !w.Endless() && p.CountInv(kind) < w.fUse) { w.PartSay(p, w.With('fires'), "dry"); @P@_At.Buzz(p, invoker.side, 0.2, 1); w.launchWait = 8; return true; }
		if (kind && !w.Endless()) p.TakeInventory(kind, w.fUse);
		A_FireProjectile(what, 0, false, 0, 0, FPF_AIMATANGLE | FPF_NOAUTOAIM, w.Rise());
		p.A_AlertMonsters();
		w.launchWait = w.fWait; w.kick = 1; w.kickWas = 0.4;
		w.PartSay(p, w.With('fires'), "launch");
		@P@_At.Buzz(p, invoker.side, 1.0, 5);
		return true;
	}
}
