// ONE GUN, WHATEVER IT IS. Every gun of a set is a class of its own made by forge2/gun.py; all it says is its numbers (Fit) and its
// sprites. Everything a hand can do with it is here.
//
// THE PARTS MOVE THEMSELVES. Each part is its own layer, and the engine asks where every layer is each FRAME (ModifyBobLayer3D), so the
// bolt, the slide, the magazine and the kick are smooth at any frame rate.
//
// THE RELOAD is the RSQ sets' (distances: rsr/vreload.zs). Magazine: pull it (or press reload), take a new one from your belt with the
// free hand's trigger, push it up the well, rack if the gun ran dry. Shells: take a few from your belt and touch each to the port.
class @P@_Gun : Weapon abstract
{
	const L_HAND = 2310; const L_MAG = 2311; const L_BOLT = 2312; const L_RACK = 2313; const L_TRIG = 2314; const L_SEL = 2315;
	const L_OFF = 2316; const L_GLASS = 2317; const L_FLASH = 2318; const L_HEAT = 2319; const L_SPIN = 2320;
	const IDLE = 0; const DROP = 1; const EMPTY = 2; const CARRY = 3; const INSERT = 4; const OUTHAND = 5; const BYSELF = 6;
	const POUCH_MIN = 20.0; const LEAVE_BELOW = 9.0;
	// how forgiving a reload is: BD22 VR's own numbers (rsr_assist.zs), which he plays with. Reload Assist scales them all, as there
	const CAPTURE = 8.0; const TILT = 60.0; const SEATFRAC = 0.60; const PULLFRAC = 0.70; const LEAVE_MUL = 1.5; const MOUTH = 6.0; const REACH = 11.0;
	const SEAT = 0.6; const GRAB = 10.0; const GRAB_PUMP = 11.0; const LEAVE_HANDLE = 12.0; const RACKED = 0.85; const SPRING = 4.0; const DROP_CM = 24.0; const PULL_CM = 5.5; const SNAP_CM = 3.2; const TOSS_CM = 4.0; const TOSS_DEG = 52.0; const AIR = 9.0;
	const TOSS_UP = 1; const TOSS_HELD = 2; const TOSS_BACK = 3;
	const PORT_NEAR = CAPTURE; const PORT_AWAY = CAPTURE * 1.2;
	const MAGAZINE = 0; const SHELLS = 1; const BELT = 2;    // loading
	const HANDLE = 0; const SLIDE = 1; const PUMP = 2; const BREAKS = 3; // works
	const SINGLE = 1; const FULLAUTO = 2; const SELECTOR = 3;// modes

	// ---- what the design says (Fit)
	int boom, echoed; String loud;            // what its shot looks like (fx.zs), and which of its sounds has a bigger one for Ballistics
	String code, snd, feeds, doom2s, grip;   // its sprites' first three letters; its sounds' path; the ammo it may use, first found wins; its name in the hands' grips
	int loading, works, modes, clipSize, shotDamage, pellets, grabs;
	double spreadOne, spreadTwo, zeroCm, kickCm, kickDeg, rackCm, boltCm;
	Vector3 muzzleAt, portAt, wellAt, magTopAt, magGrabAt, magWay, knobAt, sightAt, heldTopAt, heldAxis;
	bool hasMag, hasBolt, hasRack, hasTrig, hasSel, hasGlass, hasOff, hasHeat, hasSpin, hasPull, dice;
	int perShot, chargeTics;         // what a shot costs, and how long it builds up first
	double wideDeg, highDeg;         // Doom's own scatter: degrees either way, sideways and up
	Vector3 hingeAt;                 // where a gun breaks open; rackCm is then degrees
	double spinRate; Vector3 spinAt; // barrels: degrees a tic, and a point on their axle
	int chambers; double turnGoal;   // a revolver: the part that spins is its cylinder, and goes round by one with each shot
	Name casingKind, magKind, puffKind, missileKind;
	Color flashColor;

	// ---- how it is now
	int rounds, empties; bool chamber, magIn, full, loaded, spent, locked;
	int phase, clock;                // clock: the rounds in the magazine (or the shells) in the hand, or tics
	double magOut, magWas, rack, rackWas, bolt, boltWas, kick, kickWas, grabAt;
	int sinceShot, counts; double slideIn, slideWas;               // counts: how many rounds its model can show, one by one
	bool racking, pulled, wasOff, wasRel, away, braced, exact, classic, wantLoad, opened, wasAlt, wasOn;
	int snap;          // a pump worked with one hand
	int tossing, tossClock; double toss, tossWas;   // thrown up and caught by the pump: 0 in the grip, 1 hanging by it
	double shake, turn, turnWas, turnBy, heat, heatWas, recoil, assist;
	int cycle, building; bool bareFist;
	int flash, flashTurn;
	class<Ammo> feed;

	Default
	{
		Weapon.AmmoUse 0;
		Weapon.Kickback 60;
		Weapon.BobStyle "InverseSmooth";
		+WEAPON.AMMO_OPTIONAL
		+WEAPON.NOAUTOFIRE
	}

	virtual void Fit() { }
	virtual bool Swing(PlayerPawn p) { return false; }          // true: it does not shoot, and has done what it does
	virtual void Extra(PlayerPawn p) { }
	virtual clearscope int SpinFrame() { return -1; }
	override void BeginPlay() { Super.BeginPlay(); Fit(); }
	int hadOf;                                                  // rounds of its kind he carried before he picked it up
	override void AttachToOwner(Actor o)
	{
		hadOf = !loaded && o && AmmoType1 ? o.CountInv(AmmoType1) : 0;
		Super.AttachToOwner(o);
		if (!loaded)
		{
			loaded = true; magIn = true; full = modes != SINGLE; recoil = 1; assist = 1;
			Array<String> kinds;
			feeds.Split(kinds, ",");
			for (int i = 0; i < kinds.Size() && !feed; i++) { Name n = kinds[i]; class<Ammo> c = n; feed = c; }
			if (loading != BELT)
			{
				if (AmmoType1) Fill(max(Spare() - hadOf, Spare() / 2));                       // a set for Doom: what it holds comes out of what the pickup gave
				else { chamber = true; rounds = clipSize; }
			}
		}
	}
	void Fill(int most = 99999) { int n = Take(min(clipSize, most)); magIn = true; chamber = works != BREAKS && n > 0; rounds = works == BREAKS ? n : max(0, n - 1); }
	void TopUp() { if (phase == IDLE && magIn) { rounds = works == BREAKS ? clipSize : clipSize - 1; chamber = works != BREAKS; } }
	bool WantsAmmo() { return works == BREAKS ? rounds < clipSize : rounds < clipSize - 1 || !chamber; }
	bool CanShoot() { return tossing ? false : Direct() ? Any() && !spent && cycle == 0 && rack == 0 : works == BREAKS ? rounds >= max(1, perShot) && rack == 0 : chamber && rack < (works == PUMP ? rackCm * 0.3 : 0.5); }      // (a pump may fire the moment it has fed, not only when the hand has it pushed fully home)
	// no loading at all: it shoots from what you carry, as Doom does
	bool Direct() { return loading == BELT || classic; }
	void SetDirect(bool on)
	{
		if (on == classic || loading == BELT) return;
		if (on)
		{
			GiveBack(rounds + (chamber ? 1 : 0) + (phase == CARRY ? clock : 0));
			rounds = 0; empties = 0; chamber = false; spent = false; locked = false; racking = false; pulled = false;
			magIn = true; magOut = 0; rack = 0; phase = IDLE; clock = 0; cycle = 0; opened = false;
		}
		else { spent = false; empties = 0; cycle = 0; rack = 0; Fill(); }
		classic = on;
	}
	bool Endless() { return sv_infiniteammo || (owner && owner.FindInventory("PowerInfiniteAmmo", true)); }
	int Spare() { return feed && owner ? owner.CountInv(feed) : 0; }
	bool Any() { return Endless() || Spare() >= max(1, perShot); }
	int Take(int n)
	{
		if (!owner || !feed) return 0;
		if (Endless()) return n;
		n = min(n, Spare());
		owner.TakeInventory(feed, n);
		return n;
	}
	// the rounds were his already, so they go back one for one: GiveInventory would double them on the easiest skill and on Nightmare
	void GiveBack(int n)
	{
		if (n <= 0 || !owner || !feed || Endless()) return;
		let have = Ammo(owner.FindInventory(feed));
		if (have) { have.Amount += n; return; }                 // (over the most he can pick up, too: a round out of the gun is never lost)
		let a = Ammo(Actor.Spawn(feed, owner.pos, NO_REPLACE));
		if (!a) return;
		a.ClearCounters(); a.bIgnoreSkill = true; a.Amount = n;
		if (!a.CallTryPickup(owner)) a.Destroy();
	}
	void Say(PlayerPawn p, String what, double vol = 1) { Sound s = Heard(what); p.A_StartSound(s, CHAN_AUTO, 0, vol); }
	// the first Doom has no super shotgun and none of its sounds: there the set's own are heard
	static clearscope bool Doom1() { return Wads.CheckNumForName("DSDBOPN", Wads.ns_sounds) < 0; }
	clearscope bool Louder(String what) { return loud.IndexOf("," .. what .. ",") >= 0 && owner && (what != "fire" || @P@_At.Opt(PlayerPawn(owner), "ballistics", 2) > 0); }
	clearscope String Heard(String what) { return Louder(what) ? snd .. "x/" .. what : snd .. what .. (doom2s.IndexOf("," .. what .. ",") >= 0 && Doom1() ? "_1" : ""); }

	// ---- every tic in the hand
	// WHICH HAND. 0 the main hand's, 1 the other's (a second pistol: twin.zs). The engine draws what the off hand holds as a mirror image.
	bool hasOver; int offLook;                                  // a grip for the hand that works the slide; what the hand on the gun is doing
	int side; Name twinKind; bool two;
	clearscope int Fires() { return side ? BT_OFFHANDATTACK : BT_ATTACK; }
	clearscope int Alts() { return side ? BT_OFFHANDALTATTACK : BT_ALTATTACK; }
	clearscope int Psp() { return side ? PSP_OFFHANDWEAPON : PSP_WEAPON; }
	Vector3 InMe(PlayerPawn p, Vector3 m) { return @P@_At.InGun(p, m, side); }

	void Tend(PlayerPawn p)
	{
		if (!p || !p.player) return;
		magWas = magOut; rackWas = rack; boltWas = bolt; kickWas = kick; tossWas = toss;
		kick *= 0.55; if (kick < 0.01) kick = 0;
		if (flash > 0) flash--;
		let fh = @P@_FreeHand(p.player.OffhandWeapon);
		braced = fh && (p.player.WeaponState & WF_TWOHANDSTABILIZED);
		int b = p.player.cmd.buttons;
		int with = @P@_At.Opt(p, "grab", 0);                 // what takes hold of things: the trigger, the grip or Use
		bool trig = with == 1 ? @P@_Game.Grip(p) : with == 2 ? (b & BT_USE) != 0 : (b & (BT_OFFHANDATTACK | BT_OFFHANDALTATTACK)) != 0;      // that one alone, as in BD22 VR
		bool off = trig, press = off && !wasOff;
		bool rel = b & BT_RELOAD, relPress = (rel && !wasRel) || wantLoad;
		wantLoad = false;
		wasOff = off; wasRel = rel;
		if (modes == SINGLE) full = classic;                 // with no reloading a held trigger goes on shooting, as in Doom
		int how = @P@_At.Opt(p, "rl_" .. grip, 1) ? @P@_At.Opt(p, "reload", 0) : 2;      // 0 by hand, 1 the button does it, 2 none; each gun has its own switch
		slideWas = slideIn; slideIn = max(0, slideIn - 0.2);
		SetDirect(how == 2);
		recoil = @P@_At.OptF(p, "recoil", 1); assist = clamp(@P@_At.OptF(p, "assist", 1.5), 0.5, 3.0);
		bool both = fh && @P@_At.Good(p, side) && @P@_At.Good(p, 1 - side), byHand = both && (how == 0 || loading == BELT);
		if (hasSpin && SpinFrame() < 0)
		{
			turnWas = turn;
			if (chambers > 0)
			{
				double step = 360.0 / chambers;
				if (turnBy > 0)                                  // open, and a palm has sent it round (Fool): it runs down, and stops on a chamber
				{
					turn += turnBy;
					turnBy = opened ? turnBy * 0.97 : 0;
					if (turnBy < 4) { turnBy = 0; turnGoal = step * ceil(turn / step); }
				}
				else
				{
					if (turnGoal < turn) turnGoal = step * ceil(turn / step);
					turn = min(turnGoal, turn + step / 4);
				}
				if (turn >= 360) { turn -= 360; turnWas -= 360; turnGoal -= 360; }
			}
			else
			{
			bool go = (b & Fires()) && (Direct() ? Any() : chamber);
			if (go && turnBy == 0 && Louder("spinup")) Say(p, "spinup", 0.7);
			if (!go && turnBy > spinRate * 0.8 && turnBy >= spinRate - 0.01 && Louder("spindown")) Say(p, "spindown", 0.7);
			turnBy = go ? min(spinRate, turnBy + spinRate / 4) : max(0, turnBy - spinRate / 26);
			turn += turnBy;
			if (turn > 3600) { turn -= 3600; turnWas -= 3600; }
			}
		}
		heatWas = heat;
		heat = building > 0 ? min(1.0, double(building) / max(1, chargeTics)) : max(0, heat - 0.12);
		Vector3 hand = both ? InMe(p, @P@_At.At(p, 1 - side, (-1.5, 0, -4.2))) : (0, 0, 0);
		int look = trig && !braced ? 1 : 0;                  // the free hand: 0 open, 1 closed, 2 with a magazine or shells, 3 on the magazine, 4 on the gun

		Moves(p);
		Fool(p, both, trig, hand);

		// a pump that is due needs no button: a hand on it, back and forward. Or one hand: snap the gun down and up
		if (works == PUMP && !Direct())
		{
			bool due = pulled || spent || (!chamber && rounds > 0);
			bool on = byHand && !tossing && @P@_At.Opt(p, "pump", 0) == 0 && due && kick < 0.3 && (phase == IDLE || phase == EMPTY) && (braced || (hand - (knobAt - (rack, 0, 0))).Length() < GRAB_PUMP * assist);      // (held with the grip: the hand is drawn on the pump, so it has the pump)
			if (on && !racking && !wasOn) @P@_At.Buzz(p, 1 - side, 0.3, 2);
			if (on && !racking) press = true;
			off = off || (racking && due) || on;
			wasOn = on;
			double v = mainGo.z;
			if (snap > 0) snap--;
			int one = @P@_At.Opt(p, "flick", 2);
			bool free = due && !tossing && !racking && !on && one > 0 && rounds > 0 && rack == 0 && kick < 0.3 && (phase == IDLE || phase == EMPTY) && how == 0 && @P@_At.Good(p, side);
			if (tossing == TOSS_HELD && abs(v) > SNAP_CM && tossClock > 2 && tossClock < 100) tossClock = 100;     // the jerk that works it
			if (v < -SNAP_CM) snap = 9;
			else if (free && snap > 0 && v > SNAP_CM * 0.7)
			{
				snap = 0; phase = BYSELF; clock = 32;
				@P@_At.Buzz(p, side, 0.8, 3);
			}
			else if (free && snap == 0 && v > TOSS_CM && one > 1)
			{
				tossing = TOSS_UP; tossClock = 0;
				@P@_At.Buzz(p, side, 0.4, 2);
			}
		}

		// THE HANDLE, SLIDE OR PUMP: worked at any time
		bool nearMag = loading == MAGAZINE && magIn && (hand - magGrabAt).Length() < (hand - (knobAt - (rack, 0, 0))).Length();      // a pistol's slide is a hand's width from its magazine
		if (byHand && press && !racking && !nearMag && hasRack && works != BREAKS && (phase == IDLE || phase == EMPTY) && (!Direct() || loading == BELT) && ((works == PUMP && braced) || (hand - (knobAt - (rack, 0, 0))).Length() < (works == PUMP ? GRAB_PUMP : GRAB) * assist))
		{
			racking = true; pulled = false; grabAt = hand.x + rack; press = false;
			@P@_At.Buzz(p, 1 - side, 0.3, 2);
		}
		if (racking)
		{
			look = works == PUMP ? 4 : 1;
			if (!off || !byHand || (!(works == PUMP && braced) && (hand.y - knobAt.y, hand.z - knobAt.z).Length() > LEAVE_HANDLE + (works == PUMP ? 6 : 0))) racking = false;
			else
			{
				double far = works == PUMP ? min(rackCm, PULL_CM) : rackCm;                // a short pull works a long pump
				if (rack == 0 || works == PUMP) grabAt = max(grabAt, hand.x);              // a hand slid forward takes its hold from there
				if (works == PUMP) grabAt = clamp(grabAt, hand.x, hand.x + far);           // and one pulled too far does not owe the way back
				rack = clamp((grabAt - hand.x) * rackCm / far, 0, rackCm);
			}
			if (rack > rackCm * (works == PUMP ? RACKED : Most(PULLFRAC)) && !pulled) { pulled = true; Say(p, "rack"); @P@_At.Buzz(p, 1 - side, 0.8, 3); Eject(p); }
			if (works == PUMP && rack < rackCm * 0.25 && pulled) { pulled = false; Feed1(); Say(p, "close", 0.9); @P@_At.Buzz(p, 1 - side, 0.8, 3); }
		}
		else if (works == BREAKS) Hinge(p, byHand, press, relPress || (chambers > 0 && (b & Alts()) && !wasAlt), hand)      /* alt fire opens a revolver, and no other gun */;
		else if (tossing) InTheAir(p);
		else if (classic && works == PUMP)
		{
			if (spent && cycle == 0 && kick == 0) cycle = 1;
			if (cycle > 0)
			{
				cycle++;
				rack = rackCm * (cycle <= 6 ? cycle / 6.0 : max(0, (12 - cycle) / 6.0));
				if (cycle == 6) { Say(p, "rack"); Brass(p); }
				if (cycle >= 12) { cycle = 0; rack = 0; spent = false; Say(p, "close", 0.9); }
			}
		}
		else if (rack > 0 && !(phase == BYSELF && clock > 32))
		{
			rack = max(0, rack - SPRING);
			if (rack == 0 && pulled) { pulled = false; locked = false; Feed1(); Say(p, "close", 0.9); @P@_At.Buzz(p, side, 0.5, 2); }
		}
		bolt = locked ? boltCm : max(rackCm > 0 ? rack / rackCm * boltCm : 0, bolt - 4.0, 0.0);

		wasAlt = b & Alts();
		if (classic) phase = IDLE;
		else if (works == BREAKS) LoadBreech(p, byHand, press && trig, relPress, trig, hand);
		else if (loading == MAGAZINE) LoadMagazine(p, byHand, press, relPress, off, hand);
		else if (loading == SHELLS) LoadShells(p, byHand, press && trig, relPress, trig, hand);
		if (!classic && works == PUMP && phase != BYSELF && (!byHand || @P@_At.Opt(p, "pump", 0) == 1) && !racking && (spent || !chamber) && rounds > 0 && kick == 0 && rack == 0 && !pulled) { phase = BYSELF; clock = 32; }
		look = phase == OUTHAND || phase == INSERT ? 3 : phase == CARRY ? 2 : braced ? 4 : look;
		if (look == 4 && !hasOff) look = trig ? 1 : 0;
		if (racking && hasOver) look = 5;                       // his hand is ON the slide, and rides it until he lets go
		if (fh) fh.Show(p, look, self);
		Extra(p);
		Layers(p, look);
		if (@P@_At.Opt(p, "steps", 0)) Steps();
		if (both && @P@_At.Opt(p, "zones", 0)) Zones(p);
	}
	// for finding problems (Test and Debug)
	String stepWas;
	void Steps()
	{
		static const String NAMES[] = { "in the gun", "dropping", "out", "in the hand", "going in", "pulled by the hand", "by itself" };
		String now = String.Format("%s: %s, rounds %d, chamber %d%s%s", GetTag(), NAMES[clamp(phase, 0, 6)], rounds, chamber, racking ? ", hand on the slide" : "", spent ? ", spent" : "");
		if (now != stepWas) Console.Printf("%s", now);
		stepWas = now;
	}
	void Zones(PlayerPawn p)
	{
		if (hasRack) Ring(p, knobAt - (rack, 0, 0), works == PUMP || works == BREAKS ? GRAB_PUMP : GRAB, 0x40FF60);
		if (loading == MAGAZINE && magIn) Ring(p, magGrabAt, GRAB, 0x50A0FF);
		if (loading != BELT) Ring(p, works == BREAKS ? Swung(wellAt) : wellAt, loading == SHELLS ? PORT_NEAR : CAPTURE, 0xFFC446);
	}
	void Ring(PlayerPawn p, Vector3 at, double cm, Color c)
	{
		for (int i = 0; i < 24; i++)
		{
			Vector3 q = @P@_At.At(p, side, at + (0, cos(i * 15), sin(i * 15)) * (cm * assist)) - p.pos;
			p.A_SpawnParticle(c, SPF_FULLBRIGHT, 1, 0.5, 0, q.x, q.y, q.z);
		}
	}

	// A GUN THAT BREAKS OPEN. The reload button, alt fire or a trigger pulled at the floor drops the barrels; the empties fly out; shells go in
	// from the belt, both at once; a hand on the forend, or the same button, shuts it.
	void Hinge(PlayerPawn p, bool byHand, bool press, bool want, Vector3 hand)
	{
		if (classic)
		{
			if (spent && cycle == 0 && kick == 0) cycle = 1;
			if (cycle > 0)
			{
				cycle++;
				if (cycle == 8) opened = true;
				if (cycle == 24) Say(p, "magin");
				if (cycle == 32) opened = false;
				if (cycle >= 40) cycle = 0;
			}
		}
		else if (byHand && phase == IDLE)
		{
			bool snaps = @P@_At.Opt(p, "flick", 2) > 0;
			opens = opened ? opens + 1 : 0;
			if (want) opened = !opened;
			else if (snaps && !opened && spent && (chambers == 0 || rounds == 0) && kick < 0.3 && mainGo.z < -SNAP_CM) { opened = true; tricks++; }          // snapped down: open. Snapped up: shut
			else if (snaps && opened && rack >= rackCm && opens > 12 && rounds > 0 && mainGo.z > SNAP_CM) { opened = false; tricks++; }
			else if (opened && rack >= rackCm && (press || braced) && rounds > 0 && (hand - Swung(knobAt)).Length() < GRAB_PUMP * assist) opened = false;
		}
		double was = rack;
		rack = opened ? min(rackCm, rack + rackCm / 4) : max(0, rack - rackCm / 3);
		if (opened && was == 0) { Say(p, "rack"); @P@_At.Buzz(p, side, 0.6, 3); }
		if (opened && rack >= rackCm && was < rackCm)
		{
			@P@_At.Buzz(p, side, 0.8, 2);
			if (spent) { spent = false; for (int i = chambers > 0 ? empties : 2; i > 0; i--) Brass(p); empties = 0; }
		}
		if (!opened && was > 0 && rack == 0) { Say(p, "close"); @P@_At.Buzz(p, side, 1.0, 4); @P@_At.Buzz(p, 1 - side, 0.6, 3); }
	}
	// a place on the barrels, in the gun's frame, as far as they have swung
	Vector3 Swung(Vector3 v)
	{
		Vector3 d = v - hingeAt;
		double s = sin(rack), c = cos(rack);
		return hingeAt + (d.x * c + d.z * s, d.y, d.z * c - d.x * s);
	}
	void LoadBreech(PlayerPawn p, bool byHand, bool press, bool relPress, bool off, Vector3 hand)
	{
		switch (phase)
		{
		case IDLE:
			if (!byHand && relPress && rounds < clipSize && Any()) { phase = BYSELF; clock = 0; opened = true; }
			else if (byHand && press && opened && rack >= rackCm && rounds < clipSize && AtPouch(p, hand))
			{
				clock = Take(clipSize - rounds);
				if (clock > 0) { phase = CARRY; Say(p, "magup", 0.8); @P@_At.Buzz(p, 1 - side, 0.4, 2); }
			}
			break;
		case CARRY:
			if (!byHand || !off || !opened) { GiveBack(clock); clock = 0; phase = IDLE; break; }
			if (HeldNear(p, Swung(wellAt)) < PORT_NEAR * assist)
			{
				slideIn = slideWas = 1; rounds += clock; clock = 0; phase = IDLE;
				Say(p, "magin"); @P@_At.Buzz(p, 1 - side, 0.9, 3); @P@_At.Buzz(p, side, 0.4, 2);
			}
			break;
		case BYSELF:
			clock++;
			if (clock == 16) { rounds += Take(clipSize - rounds); Say(p, "magin"); }
			if (clock == 26) opened = false;
			if (clock > 26 && rack == 0) phase = IDLE;
			break;
		}
	}
	bool AtPouch(PlayerPawn p, Vector3 hand)
	{
		if ((hand - wellAt).Length() < POUCH_MIN) return false;
		return @P@_At.Opt(p, "pouch", 0) == 0 || p.OffhandPos.z < p.player.viewz - 0.4 * @P@_At.F('vr_vunits_per_meter', 34) / @P@_At.PS();
	}
	double Up(Vector3 v) { return -(v dot magWay); }          // how far up the well

	double Most(double part) { return clamp(1 - (1 - part) * assist, 0.15, 1); }       // how much of a push or a pull has to be done
	void LoadMagazine(PlayerPawn p, bool byHand, bool press, bool relPress, bool off, Vector3 hand)
	{
		if (byHand && press && (phase == IDLE || phase == EMPTY) && Keeps(p))       // picked up off the floor: into the hand, or the pocket if the gun has one in it
		{
			let m = Found(p);
			if (m)
			{
				Say(p, "magup", 0.8); @P@_At.Buzz(p, 1 - side, 0.6, 3);
				if (phase == EMPTY) { clock = m.left; m.Destroy(); phase = CARRY; away = true; }
				else m.Pocket(p);
				return;
			}
		}
		switch (phase)
		{
		case IDLE:
			if (relPress && (byHand || ((rounds < clipSize || !magIn) && Any()))) { phase = byHand ? DROP : BYSELF; clock = 0; if (magIn) Say(p, "magout"); }
			else if (byHand && press && magIn && (hand - magGrabAt).Length() < GRAB * assist) { phase = OUTHAND; grabAt = Up(hand); Say(p, "magout", 0.7); @P@_At.Buzz(p, 1 - side, 0.4, 2); }
			break;
		case DROP:                                           // the button: it slides out by itself
			magOut += DROP_CM / 4;
			if (magOut >= DROP_CM || !magIn) { Spill(p, 0, rounds); MagGone(p); }
			break;
		case OUTHAND:                                        // pulled out by the hand on it
			magOut = clamp(grabAt - Up(hand), 0, 40);
			if (!off) { phase = IDLE; if (magOut > 3) { Spill(p, 0, rounds); MagGone(p); } else magOut = 0; }
			else if (magOut > LEAVE_BELOW) { magIn = false; magOut = 0; phase = CARRY; clock = rounds; rounds = 0; away = false; }
			break;
		case EMPTY:
			if (byHand && press && AtPouch(p, hand))
			{
				clock = Take(clipSize);
				if (clock > 0) { phase = CARRY; away = true; Say(p, "magup", 0.8); @P@_At.Buzz(p, 1 - side, 0.5, 3); }
			}
			else if (relPress && Any()) { phase = BYSELF; clock = 6; }
			break;
		case CARRY:
		{
			if (!byHand) { GiveBack(clock); phase = BYSELF; clock = 6; break; }
			if (!off) { if (!Keeps(p)) GiveBack(clock); Spill(p, 1, clock); phase = EMPTY; break; }
			Vector3 top = InMe(p, @P@_At.At(p, 1 - side, heldTopAt)), d = top - wellAt;
			double deep = Up(d);
			Vector3 beside = d + magWay * deep, ax = @P@_At.Way(p, 1 - side, heldAxis), gu = @P@_At.Way(p, side, -magWay);
			double cap = REACH * assist, mouth = (wellAt - magTopAt) dot magWay;
			if (beside.Length() > cap || deep < -cap) away = true;                 // one just pulled out has to leave the gun before it can go back in
			if (away && beside.Length() < cap && deep < mouth + cap * 0.5 && deep > -cap && acos(clamp(ax dot gu, -1, 1)) < min(85, TILT * assist))      // caught: it goes on the well's own line, and he only has to push along it
			{
				phase = INSERT; magIn = true; rounds = clock;
				magOut = magWas = (top - magTopAt) dot magWay;
				grabAt = Up(hand) + magOut;
				@P@_At.Buzz(p, 1 - side, 0.4, 2);
			}
			break;
		}
		case INSERT:
			magOut = grabAt - Up(hand);
			if (!off) { if (magOut < 3) { Home(p); break; } Spill(p, 0, rounds); MagGone(p); break; }
			// HOME AS SOON AS IT IS AT THE MOUTH: its top within 6 cm (times the assist) of the well, and the gun takes it the rest of the way. BD22's 60%
			// of the way in still had his controllers hitting each other (2026-12-22, asked twice)
			if (magOut < (wellAt - magTopAt) dot magWay + MOUTH * assist) { slideIn = slideWas = min(1.6, magOut / 7); Home(p); break; }
			if (magOut > (wellAt - magTopAt) dot magWay + REACH * assist * LEAVE_MUL) { clock = rounds; rounds = 0; magIn = false; magOut = 0; phase = CARRY; }
			break;
		case BYSELF:                                         // something in the other hand, or the setting: it reloads itself
			clock++;
			if (clock <= 4 && magIn) { magOut += DROP_CM / 4; if (clock == 4) { Spill(p, 0, rounds); MagGone(p); phase = BYSELF; } }
			else if (clock == 24) { rounds = Take(clipSize); magIn = rounds > 0; magOut = magWas = DROP_CM; if (!magIn) phase = EMPTY; }
			else if (clock > 24 && clock <= 30) magOut = max(0, magOut - DROP_CM / 6);
			if (clock == 30) Say(p, "magin");
			RackItself(p);
			break;
		}
	}
	void LoadShells(PlayerPawn p, bool byHand, bool press, bool relPress, bool off, Vector3 hand)
	{
		if (justIn > 0)
		{
			justIn--;
			if (trick == 'ram' && Fun(p) && shove > RAM_CM && (hand - wellAt).Length() < 36 && rounds < Cap() && (phase == IDLE || phase == CARRY))      // rammed, straight in: the rest go in behind it
			{
				int more = phase == CARRY ? min(clock, Cap() - rounds) : 0;
				rounds += more;
				if (phase == CARRY) { GiveBack(clock - more); clock = 0; phase = IDLE; }
				rounds += Take(Cap() - rounds);
				justIn = 0; tricks++;
				Say(p, "clang", 0.9); @P@_At.Buzz(p, side, 1.0, 4); kick = max(kick, 0.25);
			}
		}
		switch (phase)
		{
		case IDLE:
			if (relPress && (rounds < Cap() || !chamber) && Any()) { phase = BYSELF; clock = 0; }
			else if (byHand && press && !racking && rounds < Cap() && AtPouch(p, hand))
			{
				clock = Take(min(grabs * clamp(@P@_At.Opt(p, "shells", 1), 1, 4), Cap() - rounds));
				if (clock > 0) { phase = CARRY; away = true; Say(p, "magup", 0.8); @P@_At.Buzz(p, 1 - side, 0.4, 2); }
			}
			break;
		case CARRY:
		{
			if (!byHand || !off || rounds >= Cap()) { GiveBack(clock); clock = 0; phase = IDLE; break; }
			double near = HeldNear(p, wellAt);
			if (near > PORT_AWAY * assist) away = true;
			else if (near < PORT_NEAR * assist && away)
			{
				int put = min(clock, Cap() - rounds, clamp(@P@_At.Opt(p, "shells", 1), 1, 4));
				away = false; rounds += put; clock -= put; slideIn = slideWas = 1;
				justIn = 5;
				if (!hasRack) Feed1();
				Say(p, "magin"); @P@_At.Buzz(p, 1 - side, 0.8, 3); @P@_At.Buzz(p, side, 0.3, 2);
				if (clock <= 0) { clock = 0; phase = IDLE; }
			}
			break;
		}
		case BYSELF:                                         // the button: one after another; the trigger stops it
			clock++;
			if (clock < 32)
			{
				if ((p.player.cmd.buttons & Fires()) && rounds > 0) clock = 31;
				else if (clock >= 12)
				{
					if (rounds < Cap() && Any()) { rounds += Take(1); if (!hasRack) Feed1(); Say(p, "magin"); clock = 0; }
					else clock = 31;
				}
			}
			RackItself(p);
			break;
		}
	}
	// THE TOSS: the gun hops out of the hand, the hand catches it by the pump, a jerk works it by its own weight, and it goes back into the grip
	void InTheAir(PlayerPawn p)
	{
		tossClock++;
		if (tossing == TOSS_UP)
		{
			toss = min(1.0, tossClock / AIR);
			if (toss >= 1) { tossing = TOSS_HELD; tossClock = 0; Say(p, "magin", 0.6); @P@_At.Buzz(p, side, 0.7, 3); }
		}
		else if (tossing == TOSS_HELD)
		{
			if (tossClock > 100)
			{
				int n = tossClock - 100;
				rack = rackCm * (n <= 3 ? n / 3.0 : max(0, (7 - n) / 3.0));
				if (n == 3) { pulled = true; Say(p, "rack"); @P@_At.Buzz(p, side, 1.0, 3); Eject(p); }
				if (n >= 7) { rack = 0; pulled = false; Feed1(); Say(p, "close", 0.9); @P@_At.Buzz(p, side, 0.9, 3); tossing = TOSS_BACK; tossClock = 0; }
			}
			else if (tossClock > 70) { tossing = TOSS_BACK; tossClock = 0; }           // no jerk: it goes back as it was
		}
		else
		{
			toss = max(0, 1 - tossClock / AIR);
			if (toss <= 0) { tossing = 0; @P@_At.Buzz(p, side, 0.5, 2); }
		}
	}
	void RackItself(PlayerPawn p)
	{
		if (clock <= 32) return;
		if (chamber || rounds <= 0 || !hasRack) { if (!chamber && rounds > 0) { locked = false; Feed1(); } phase = IDLE; return; }
		if (clock <= 37) { rack = min(rackCm, rack + rackCm / 4); if (clock == 37) { pulled = true; Say(p, "rack"); Eject(p); } }
		else phase = IDLE;                                   // let go: it springs back and feeds
	}
	void MagGone(PlayerPawn p) { if (!Keeps(p)) GiveBack(rounds); rounds = 0; magIn = false; magOut = 0; phase = EMPTY; }
	void Home(PlayerPawn p)
	{
		magOut = 0; phase = IDLE;
		if (!hasRack) Feed1();
		Say(p, "magin"); Say(p, "magslap", 0.7);
		@P@_At.Buzz(p, 1 - side, 1.0, 4); @P@_At.Buzz(p, side, 0.6, 3);
	}
	// how near what the free hand holds is to a place on the gun: any of it, not only its tip (cm)
	double HeldNear(PlayerPawn p, Vector3 to)
	{
		Vector3 a = InMe(p, @P@_At.At(p, 1 - side, heldTopAt)), d = InMe(p, @P@_At.At(p, 1 - side, heldTopAt - heldAxis * 6)) - a;
		return (a + d * clamp(((to - a) dot d) / max(0.01, d dot d), 0, 1) - to).Length();
	}
	int Cap() { return chambers > 0 && works != BREAKS && chamber ? clipSize - 1 : clipSize; }      // a drum's round to be fired is one of its own
	int Shown()                                             // how many of its rounds can be seen in it
	{
		if (works == BREAKS) return spent ? clipSize : Direct() ? min(clipSize, Endless() ? clipSize : Spare()) : rounds;
		return min(clipSize, Direct() ? (Endless() ? clipSize : Spare()) : rounds + chamber);
	}
	void Feed1() { if (!chamber && magIn && rounds > 0) { chamber = true; rounds--; } }
	// racked: the empty case, or the live round that was in it, flies out
	void Eject(PlayerPawn p)
	{
		if (spent) { spent = false; Brass(p); }
		else if (chamber) { chamber = false; GiveBack(1); Brass(p); }
	}
	// a magazine keeps what is in it, if he wants it so
	bool Keeps(PlayerPawn p) { return loading == MAGAZINE && @P@_At.Opt(p, "keepammo", 1) != 0 && !Endless(); }
	// one of ours with rounds in it, on the floor under the free hand
	@P@_DroppedMag Found(PlayerPawn p)
	{
		Vector3 h = @P@_At.At(p, 1 - side, (-1.5, 0, -4.2)); class<Actor> c = magKind;
		@P@_DroppedMag best = null; double near = 24 * assist * @P@_At.CmToMap();
		let it = ThinkerIterator.Create("@P@_DroppedMag");
		for (let m = @P@_DroppedMag(it.Next()); m; m = @P@_DroppedMag(it.Next()))
			if (m.left > 0 && m.GetClass() == c && (m.pos - h).Length() < near) { near = (m.pos - h).Length(); best = m; }
		return best;
	}
	void Spill(PlayerPawn p, int hand, int n)
	{
		if ((hand == 0 && !magIn) || !hasMag) return;
		class<Actor> c = magKind;
		if (!c) return;
		let m = Actor.Spawn(c, hand ? @P@_At.At(p, 1 - side, heldTopAt - heldAxis * 9) : @P@_At.At(p, side, magGrabAt + magWay * magOut), NO_REPLACE);
		let dm = @P@_DroppedMag(m);
		if (dm) { dm.left = Keeps(p) ? n : 0; dm.full = clipSize; dm.kind = feed; dm.target = p; }
		if (m) { m.angle = p.angle; m.vel = p.vel + (frandom(-0.4, 0.4), frandom(-0.4, 0.4), -1.0) + fling; }
		fling = (0, 0, 0);
	}
	void Brass(PlayerPawn p)
	{
		class<Actor> k = casingKind;
		if (!k || !@P@_At.Opt(p, "casings", 1)) return;
		let c = Actor.Spawn(k, @P@_At.At(p, side, portAt), NO_REPLACE);
		if (!c) return;
		c.vel = p.vel + @P@_At.Way(p, side, (frandom(-1.6, -0.6), (side ? 1 : -1) * frandom(3.0, 4.4), frandom(1.8, 2.8)));
		c.angle = p.angle + frandom(-20, 20); c.pitch = frandom(-30, 30);
		double big = @P@_At.OptF(p, "casing_size", 1);
		c.Scale *= big;
	}

	// ---- one shot
	action void A_Shoot()
	{
		let p = PlayerPawn(self);
		let w = invoker;
		if (w.Swing(p)) return;
		// pointed at the floor, the trigger asks for a reload
		if (@P@_At.Opt(p, "gesture", 1) == 1 && !w.Direct() && w.phase == IDLE && !w.racking && w.WantsAmmo() && !w.opened && w.Any() && @P@_At.Good(p, invoker.side) && @P@_At.Pitch(p, invoker.side) < -@P@_At.OptF(p, "down", 60))
		{
			w.wantLoad = true; w.building = 0;
			player.SetPsprite(invoker.Psp(), w.FindState("DryHold"));
			return;
		}
		bool ready = w.CanShoot();
		if (!ready) { w.Say(p, "dry"); @P@_At.Buzz(p, invoker.side, 0.2, 1); player.SetPsprite(invoker.Psp(), w.FindState("Dry")); return; }
		bool first = !player.refire;
		w.sinceShot = 0; w.building = 0; w.fumes = 150; w.twirl = 0; w.twirlWas = 0;
		if (w.Direct()) { w.Take(max(1, w.perShot)); if (w.works == PUMP || (w.works == BREAKS && w.chambers == 0)) w.spent = true; }
		else if (w.works == BREAKS) { w.rounds -= max(1, w.perShot); w.empties += max(1, w.perShot); w.spent = true; }
		else
		{
			w.chamber = false;
			if (w.works == PUMP) w.spent = true;
			else if (w.magIn && w.rounds > 0 && (w.loading == SHELLS || w.phase != CARRY)) { w.chamber = true; w.rounds--; }
			else if (w.hasRack) w.locked = true;                // the last one: it stays open
		}
		Sound s = w.Heard("fire");
		if (w.chargeTics == 0) A_StartSound(s, CHAN_WEAPON, CHANF_OVERLAP);
		// a shot leaves the hand, not the sight above it, so the sight is zeroed: the two meet zeroCm ahead
		// (the engine turns these angles with the hand, roll and all)
		double up = w.zeroCm > 0 ? atan(w.sightAt.z * @P@_At.F('vr_weaponScale', 1) / w.zeroCm) : 0;
		double wide = w.exact ? 0 : w.braced ? w.spreadTwo : w.spreadOne;
		Name still = '@P@_StillPuff';
		class<Actor> puff = w.exact ? still : w.puffKind, shot = w.missileKind;
		// Doom's own scatter: always for a shotgun's pellets, for the rest only if asked (and never on the first shot, as in Doom)
		bool doom = w.wideDeg > 0 && !w.exact && (w.pellets > 1 || (@P@_At.Opt(p, "spread", 0) == 1 && !first));
		if (w.wideDeg > 0 && w.pellets == 1 && first) wide = 0;
		let air = @P@_Game(EventHandler.Find("@P@_Game"));
		if (air) { air.taking = !w.exact && @P@_At.Opt(p, "bullets", 0) ? p : null; air.pellets = w.pellets; air.from = w; }
		for (int i = 0; i < w.pellets; i++)
		{
			double turn = frandom(0, 360), far = wide * sqrt(frandom(0, 1));
			double sx = doom ? (frandom(-0.5, 0.5) + frandom(-0.5, 0.5)) * w.wideDeg : far * cos(turn);
			double sy = doom ? (frandom(-0.5, 0.5) + frandom(-0.5, 0.5)) * w.highDeg : far * sin(turn);
			if (shot)
			{
				Actor a, b;
				[a, b] = A_FireProjectile(shot, sx, false, 0, 0, FPF_AIMATANGLE | FPF_NOAUTOAIM, up + sy);
				if (w.exact && b)
				{
					Vector3 line = @P@_At.At(p, invoker.side, w.muzzleAt + (1000, 0, 0)) - @P@_At.At(p, invoker.side, w.muzzleAt), go = b.vel;
					Console.Printf("BALL slope %.4f turn %.2f", go.z / go.xy.Length(), Actor.DeltaAngle(VectorAngle(go.x, go.y), VectorAngle(line.x, line.y)));
				}
			}
			else A_FireBullets(sx, up + sy, -1, w.shotDamage, puff, (w.dice ? 0 : FBF_NORANDOM) | FBF_EXPLICITANGLE | FBF_NORANDOMPUFFZ);   // -1: one bullet, and the first of a burst is aimed too
		}
		if (air) { air.taking = null; if (!w.exact) air.Shot(p, w); }
		if (w.exact)
		{
			Vector3 m = @P@_At.At(p, invoker.side, w.muzzleAt), q = @P@_At.At(p, invoker.side, w.muzzleAt + (1000, 0, 0)) - m, e = @P@_At.At(p, invoker.side, w.sightAt) - p.AttackPos;
			Console.Printf("BARREL slope %.4f sight up %.2f zero %.1f", q.z / q.xy.Length(), e.z, w.zeroCm * @P@_At.F('vr_vunits_per_meter', 34) * 0.01);
		}
		A_GunFlash("Nothing", GFF_NOEXTCHANGE);
		p.A_AlertMonsters();
		if (w.chambers > 0) w.turnGoal += 360.0 / w.chambers;
		w.kick = 1; w.kickWas = 0.4; w.flash = 3; w.flashTurn = (w.flashTurn + random(1, 2)) % 3;
		if (w.works != PUMP && w.works != BREAKS) { w.bolt = w.boltCm; w.Brass(p); }
		@P@_At.Buzz(p, invoker.side, 0.9, 3);
		if (w.braced) @P@_At.Buzz(p, 1 - invoker.side, 0.45, 2);
		if (!@P@_At.Opt(p, "light", 1)) return;
		let l = @P@_FlashLight(Actor.Spawn("@P@_FlashLight", @P@_At.At(p, invoker.side, w.muzzleAt + (6, 0, 0)), NO_REPLACE));
		if (l) l.tint = w.flashColor;
	}
	// a gun that builds up: it hums, its lamps come on, and nothing stops it once it has begun
	action void A_Build()
	{
		let w = invoker;
		if (w.building == 0)
		{
			if (!w.CanShoot()) { player.SetPsprite(invoker.Psp(), w.FindState("Shoot")); return; }
			Sound s = w.Heard("fire");
			A_StartSound(s, CHAN_WEAPON, CHANF_OVERLAP);
		}
		w.building++;
		let air = @P@_Game(EventHandler.Find("@P@_Game"));
		if (air) air.Fill(PlayerPawn(self), w, min(1.0, double(w.building) / max(1, w.chargeTics)));
		if (w.building % 5 == 0) @P@_At.Buzz(PlayerPawn(self), invoker.side, 0.15 + 0.5 * w.building / max(1, w.chargeTics), 5);
		if (w.building > w.chargeTics) player.SetPsprite(invoker.Psp(), w.FindState("Shoot"));
	}
	// After a shot. Fire rate unlocked: let go of the trigger and the gun is ready at once, so it shoots as fast as he pulls, and a pump gun as soon
	// as it is pumped. Held down, or with the rate left to Doom, it waits its tics out.
	action void A_Rest()
	{
		let w = invoker; let p = PlayerPawn(self);
		A_Tend();
		if (++w.sinceShot < 2 || w.modes != SINGLE || !@P@_At.Opt(p, "rate", 1) || (w.Direct() && (w.works == PUMP || w.works == BREAKS))) return;
		if (player.cmd.buttons & invoker.Fires()) return;
		player.refire = 0;
		player.SetPsprite(invoker.Psp(), w.FindState("Ready"));
	}
	action void A_Up() { A_Raise(@P@_At.Opt(PlayerPawn(self), "switch", 0) ? 200 : 18); A_Tend(); }
	// Put away whole, with the hand that holds it and all that is on it (it sank bare, its hand and magazine gone from the first tic). All of it goes
	// in the tic that ends it: A_Lower brings the next gun up from inside that call, so this is the last chance.
	action void A_Down()
	{
		let p = PlayerPawn(self); int by = @P@_At.Opt(p, "switch", 0) ? 200 : 18;
		let g = p && p.player ? p.player.FindPSprite(invoker.Psp()) : null;
		bool last = !g || g.y + by >= WEAPONBOTTOM || (p.player.cheats & CF_INSTANTWEAPSWITCH);
		if (last) invoker.PutAway(p);
		A_Lower(by);
		if (last) return;
		for (let ps = p.player.psprites; ps; ps = ps.Next) if (ps.Caller == invoker && ps != g) { ps.oldy = g.oldy; ps.y = g.y; }
	}
	// alt fire: lets a bolt or slide that stayed open run home on a new magazine, or else turns the selector
	action void A_Selector()
	{
		let p = PlayerPawn(self);
		if (invoker.locked && invoker.magIn && invoker.rounds > 0 && invoker.phase == IDLE)
		{
			invoker.locked = false; invoker.Feed1();
			invoker.Say(p, "close"); @P@_At.Buzz(p, invoker.side, 0.6, 2);
			return;
		}
		if (invoker.twinKind != 'None' && !invoker.side && @P@_At.Opt(p, "twin", 1))      // the second pistol, out or away
		{
			invoker.two = !invoker.two; @P@_At.Buzz(p, 1, 0.5, 4);
			return;
		}
		if (invoker.modes != SELECTOR) return;             // (alt fire opens a gun that breaks: Hinge)
		invoker.full = !invoker.full;
		invoker.Say(p, "select", 0.8);
		@P@_At.Buzz(p, invoker.side, 0.25, 1);
	}
	action void A_Tend()
	{
		invoker.Tend(PlayerPawn(self));
		for (int i = L_GLASS + invoker.side * 30; i <= L_HEAT + invoker.side * 30; i++)                 // the lit layers add their light to what is behind them
		{
			A_OverlayFlags(i, PSPF_RENDERSTYLE | PSPF_FORCESTYLE, true);
			A_OverlayRenderStyle(i, STYLE_Add);
		}
		if (invoker.hasHeat) { A_OverlayFlags(L_HEAT + invoker.side * 30, PSPF_FORCEALPHA, true); A_OverlayAlpha(L_HEAT + invoker.side * 30, invoker.heat); }
	}
	action void A_GunReady() { A_WeaponReady(WRF_ALLOWRELOAD); A_Tend(); }

	// ---- what is drawn: one layer a part. On from the first tic it is raised, gone with the gun
	void Layer(PlayerPawn p, int id, StateLabel st, bool on, int frame = -1, Actor by = null)
	{
		if (!by) by = self;
		id += side * 30;                                        // the off hand's gun has layers of its own
		let ps = p.player.FindPSprite(id);
		if (!on) { if (ps) p.player.SetPsprite(id, null); return; }
		if (!ps || ps.Caller != by || !ps.CurState)
		{
			ps = p.player.GetPSprite(id);
			if (!ps) return;
			ps.Caller = by;
			ps.SetState(by.FindState(st));
			ps = p.player.FindPSprite(id);
			if (!ps) return;
			ps.bAddWeapon = false; ps.bAddBob = true;
		}
		let g = p.player.FindPSprite(Psp());              // raised and lowered with the gun
		ps.x = g ? g.x : 0; ps.y = g ? g.y : WEAPONTOP;
		ps.oldx = g ? g.oldx : 0; ps.oldy = g ? g.oldy : WEAPONTOP;
		if (frame >= 0) ps.Frame = frame;
	}
	void Wear(PlayerPawn p, int id, String hand, int frame)
	{
		id += side * 30;
		let ps = p.player.FindPSprite(id);
		if (!ps || ps.Caller != self) return;
		Name n = code .. hand;
		ps.Sprite = GetSpriteIndex(n); ps.Frame = frame;
	}
	void Layers(PlayerPawn p, int look)
	{
		bool sq = p.player.cmd.buttons & Fires();
		offLook = look;
		int suit = @P@_At.Suit(p), blue = !suit ? 0 : (suit == 2 ? 2 : 0) + (@P@_At.LeftHanded() ? 4 : 0);
		// the gloves are the one hand and move from grip to grip (@P@_Hand); the avatar's own gauntlets are models of this gun's
		let right = suit || side || bareFist ? null : @P@_Hand.Of(p, "@P@_HandRight"), left = suit || side ? null : @P@_Hand.Of(p, "@P@_HandLeft");
		if (right) { right.Hold(grip, sq && hasPull ? 1 : 0); Layer(p, L_HAND, "Show", true, -1, right); }
		else { Layer(p, L_HAND, "PartHand", true, sq ? 1 : 0); Wear(p, L_HAND, suit ? "U" : "Y", (sq ? 1 : 0) + blue); }     // (Y: a second gun's glove is a model of that gun's, because the engine draws it in the off hand only for the weapon itself)
		bool slides = works == PUMP && loading == SHELLS;       // a pump gun's is the shell on its way in
		int see = counts > 0 ? Shown() : 0;
		Layer(p, L_MAG, "PartMag", hasMag && (counts > 0 ? see > 0 : slides ? slideIn > 0 : works == BREAKS ? rounds > 0 || spent : magIn), counts > 0 ? clamp(counts - see, 0, counts - 1) : -1);
		Layer(p, L_BOLT, "PartBolt", hasBolt);
		Layer(p, L_RACK, "PartRack", hasRack);
		Layer(p, L_TRIG, "PartTrigger", hasTrig, sq ? 1 : 0);
		Layer(p, L_SEL, "PartSelector", hasSel, full ? 1 : 0);
		if (left)
		{
			bool was = p.player.FindPSprite(L_OFF) != null;
			if (look >= 3) left.Hold(grip .. (look == 3 ? "_mag" : look == 5 ? "_slide" : "_off"), 0, was);
			Layer(p, L_OFF, "Show", look >= 3, -1, left);
		}
		else { Layer(p, L_OFF, "PartOff", look >= 3, look == 3 ? 1 : 0); if (look >= 3) Wear(p, L_OFF, look == 5 ? "N" : "V", (look == 3 ? 1 : 0) + blue); }
		if (suit && bareFist) { let ps = p.player.FindPSprite(Psp()); if (ps) ps.Sprite = GetSpriteIndex("TNT1"); }      // the knuckles are a glove's size
		Layer(p, L_GLASS, "PartGlass", hasGlass);
		let air = @P@_Game(EventHandler.Find("@P@_Game"));
		Layer(p, L_FLASH, "PartFlash", flash > 0 && boom != 6 && !(air && air.fx), flashTurn);      // (fx.zs has its own, and this one would cut a square out of it)
		Layer(p, L_HEAT, "PartHeat", hasHeat && heat > 0.01);
		Layer(p, L_SPIN, "PartSpin", hasSpin, SpinFrame());
	}
	void NoLayers(PlayerPawn p) { for (int i = L_HAND; i <= L_SPIN; i++) p.player.SetPsprite(i + side * 30, null); }
	virtual void PutAway(PlayerPawn p)
	{
		NoLayers(p);
		if (phase == CARRY) GiveBack(clock);
		tossing = 0; toss = 0; tossWas = 0; snap = 0; wasOn = false; twirl = 0; twirlWas = 0; fumes = 0; lamp = 0; byPalm = false; tracked = false;
		racking = false; rack = 0; magOut = 0; building = 0; heat = 0; turnBy = 0; cycle = 0; opened = false; spent = spent && !classic;
		phase = magIn ? IDLE : EMPTY; clock = 0;
	}

	// THE ENGINE ASKS EACH FRAME. Its space: x to the left as this model is drawn (Scale -1), y up, z back; cm.
	// QUESTZDOOM 17.3 GETS THE SECOND QUESTION WRONG (hw_weapon.cpp, PreparePlayerSprites3D): it hands ModifyBobPivotLayer3D the pivot's x and y
	// where the layer and the fraction should be, so `layer` is always 0 there. It asks where a layer is and then, at once, what it turns about: so
	// the first answer keeps the layer for the second. Right on an engine that does it right, too.
	ui int asked; ui double askedAt;
	ui @P@_LayerGuest guest; ui bool guestAsked;              // another pack's layers on these hands (extras.zs: RSQ Avatar's arms)
	ui @P@_LayerGuest AskGuest() { if (!guestAsked) { guestAsked = true; guest = @P@_LayerGuest.Find(); } return guest; }
	override Vector3, Vector3 ModifyBobLayer3D(Vector3 t, Vector3 r, int layer, double f)
	{
		if (layer >= @P@_LayerGuest.FROM && layer != PSP_OFFHANDWEAPON)                        // not one of this set's: the engine asks the gun in the OTHER hand about every layer that is not the ready gun's
		{
			asked = layer; askedAt = f;
			let gs = AskGuest();
			if (gs && gs.Has(layer)) [t, r] = gs.Place(self, layer, f);
			return t, r;
		}
		if (layer >= L_HAND) layer -= side * 30;
		asked = layer; askedAt = f;
		double k = kickWas + (kick - kickWas) * f, bo = boltWas + (bolt - boltWas) * f, ra = rackWas + (rack - rackWas) * f;
		k *= recoil;
		t = (0, 0, k * kickCm); r = (0, k * kickDeg, 0);
		if (shake > 0)
		{
			double n = (level.time + f) * 360;                   // an engine running
			t += (sin(n * 0.43), sin(n * 0.31 + 40), sin(n * 0.37 + 90)) * (shake * 0.32);
			r.x += sin(n * 0.29) * shake * 0.5;
		}
		if (layer == L_MAG || (layer == L_OFF && (phase == OUTHAND || phase == INSERT)))
		{
			double o = magWas + (magOut - magWas) * f;
			if (layer == L_MAG && chambers == 0) o += 7 * (slideWas + (slideIn - slideWas) * f);      // shells slide in
			t += (magWay.y * o, magWay.z * o, -magWay.x * o);
		}
		if (works == BREAKS)
		{
			Vector3 about = Pivot();
			if (twirl != 0 && layer != L_HAND) { r.y += twirlWas + (twirl - twirlWas) * f; about = Pin(trigAt); }
			else if (ra > 0 && (layer == L_RACK || layer == L_MAG || layer == L_OFF || layer == L_SPIN))
			{
				double s = sin(r.y), c = cos(r.y), so = sin(-ra), co = cos(ra);
				Vector3 d = Pivot() - Seen(hingeAt), q = (0, d.y * c + d.z * s, d.z * c - d.y * s) - d + t;
				t = (q.x, q.y * co + q.z * so, q.z * co - q.y * so);
				r.y -= ra; about = Seen(hingeAt);
			}
			if (Rolls(layer)) [t, r] = Round(t, r, f, about);
			return t, r;
		}
		if (layer == L_RACK) t.z += works == SLIDE && boltCm > 0 ? max(ra, bo / boltCm * rackCm) : ra;
		if (layer == L_OFF && (works == PUMP || offLook == 5)) t.z += ra;
		if (layer == L_BOLT) t.z += bo;
		if (twirl != 0 && layer != L_HAND) r.y += twirlWas + (twirl - twirlWas) * f;
		double air = tossWas + (toss - tossWas) * f;
		if (air > 0 && layer != L_HAND)
		{
			double e = air * air * (3 - 2 * air), a = TOSS_DEG * e + 30 * sin(180 * air), s = sin(a), c = cos(a);
			Vector3 q = (Seen((-1.5, 0, -4.2)) - Seen(knobAt)) * e + (0, 15 * sin(180 * air), 0);
			t += (0, q.y * c + q.z * s, q.z * c - q.y * s);
			t.z -= ra * e;                                       // the hand has the pump, so it is the gun that moves
			r.y += a;
		}
		if (Rolls(layer) || (layer == L_SPIN && SpinFrame() < 0)) { [t, r] = Round(t, r, f, twirl != 0 ? Pin(trigAt) : Pivot()); }
		return t, r;
	}
	// a revolver's cylinder and the rounds in it
	clearscope bool Rolls(int layer) { return chambers > 0 && (layer == L_SPIN || layer == L_MAG); }
	// two turns about two different places, and the engine has room for one: turn about the axle, and make up the rest of the other (`about`) by moving
	clearscope Vector3, Vector3 Round(Vector3 t, Vector3 r, double f, Vector3 about)
	{
		double a = turnWas + (turn - turnWas) * f, s = sin(r.y), c = cos(r.y);
		Vector3 d = about - Axle(), q = (0, d.y * c + d.z * s, d.z * c - d.y * s) - d + t;           // the kick undone, seen from the axle
		return (q.x * cos(a) + q.y * sin(a), q.y * cos(a) - q.x * sin(a), q.z), (r.x, r.y, a);
	}
	clearscope Vector3 Pin(Vector3 v) { return Seen(v); }
	clearscope Vector3 Pivot() { return (0, -6, 8); }
	clearscope Vector3 Seen(Vector3 v) { double w = @P@_At.F('vr_weaponScale', 1); return (0, v.z * w, -v.x * w); }    // a place on the gun's middle, in this space
	clearscope Vector3 Axle() { return Seen(spinAt); }
	override Vector3 ModifyBobPivotLayer3D(int layer, double f)
	{
		layer = asked; f = askedAt;                              // (above)
		if (layer >= @P@_LayerGuest.FROM && layer != PSP_OFFHANDWEAPON) return BobPivot3D;     // a guest's layer turns about the plain place, whatever the gun is doing
		double ra = rackWas + (rack - rackWas) * f;
		if (Rolls(layer) || (layer == L_SPIN && SpinFrame() < 0)) return Axle();
		if (twirl != 0 && layer != L_HAND) return Pin(trigAt);
		if (layer != L_HAND && tossWas + (toss - tossWas) * f > 0) return Seen(knobAt);
		if (works == BREAKS && rackWas + (rack - rackWas) * f > 0 && (layer == L_RACK || layer == L_MAG || layer == L_OFF || layer == L_SPIN)) return Seen(hingeAt);
		return Pivot();
	}

	States
	{
	Nothing:
		TNT1 A 1;
		Stop;
	}
}

// what a gun is doing, for the test robot (forge2/robot) and anything else that asks
class @P@_F2State : Service
{
	override String GetString(String request, String stringArg, int intArg, double doubleArg, Object objectArg, Name nameArg)
	{
		let w = @P@_Gun(objectArg);
		if (!w) return "";
		if (request == "exact") { w.exact = true; return "exact shots"; }
		if (request != "state") return "";
		return String.Format("rounds %d chamber %d mag %d phase %d magOut %.1f rack %.1f bolt %.1f full %d spare %d braced %d kick %.2f locked %d direct %d turn %.0f heat %.2f toss %.2f tricks %d", w.rounds, w.chamber, w.magIn, w.phase, w.magOut, w.rack, w.bolt, w.full, w.Spare(), w.braced, w.kick, w.locked, w.classic, w.turnBy, w.heat, w.toss, w.tricks);
	}
}
class @P@_StillPuff : BulletPuff { Default { VSpeed 0; } }
