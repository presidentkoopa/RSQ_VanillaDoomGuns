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
	const WET = 1050;                                           // tics before what is on the knuckles has dried
	const L_OFF = 2316; const L_GLASS = 2317; const L_FLASH = 2318; const L_HEAT = 2319; const L_SPIN = 2320; const L_TUBE = 2322; const L_HULL = 2323; const L_LEVER = 2324;
	const IDLE = 0; const DROP = 1; const EMPTY = 2; const CARRY = 3; const INSERT = 4; const OUTHAND = 5; const BYSELF = 6;
	const POUCH_MIN = 20.0; const LEAVE_BELOW = 9.0;
	// how forgiving a reload is: BD22 VR's own numbers (rsr_assist.zs), which he plays with. Reload Assist scales them all, as there
	const CAPTURE = 8.0; const TILT = 180.0; const SEATFRAC = 0.60; const PULLFRAC = 0.70; const LEAVE_MUL = 1.5; const MOUTH = 6.0; const REACH = 11.0;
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
	bool racking, pulled, wasOff, wasRel, away, braced, exact, classic, wantLoad, heldOver, opened, wasAlt, wasOn;
	int snap;          // a pump worked with one hand
	int tossing, tossClock; double toss, tossWas;   // thrown up and caught by the pump: 0 in the grip, 1 hanging by it
	double shake, turn, turnWas, turnBy, heat, heatWas, recoil, assist;
	double low, lowWas; bool begun;      // 1 away, 0 up: how far down it is as it comes up or goes
	int marks, gore, goreAge;            // what stays on it after a blow (melee.zs): how many pictures of it there are, how much, how old
	bool hasSuited;                      // knuckles: there is a second picture of them, on the avatar's gauntlet
	bool hasLever, hasSafe; int safeOff, letGo; // a pistol's small parts, and tics until the thumb takes its safety off
	int stack;                           // rounds seen in its magazine
	int tubeBy;                          // 1: what is seen in its window is a share of what is in it, not one for one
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
			loaded = true; Bare(); magIn = true; full = modes != SINGLE; recoil = 1; assist = 1;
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
	int side; Name twinKind; bool two, wasDual, pair, hasHull; int tubes;      // pair: small enough that alt fire takes the second one out too. tubes: shells seen in it
	clearscope int Fires() { return side ? BT_OFFHANDATTACK : BT_ATTACK; }
	clearscope int Alts() { return side ? BT_OFFHANDALTATTACK : BT_ALTATTACK; }
	clearscope int Psp() { return side ? PSP_OFFHANDWEAPON : PSP_WEAPON; }
	Vector3 InMe(PlayerPawn p, Vector3 m) { return @P@_At.InGun(p, m, side); }

	void Tend(PlayerPawn p)
	{
		if (!p || !p.player) return;
		lowWas = low;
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
		if (!(b & Fires())) heldOver = false;
		wasOff = off; wasRel = rel;
		if (modes == SINGLE) full = classic;                 // with no reloading a held trigger goes on shooting, as in Doom
		int how = @P@_At.Opt(p, "rl_" .. grip, 1) ? @P@_At.Opt(p, "reload", 0) : 2;      // 0 by hand, 1 the button does it, 2 none; each gun has its own switch
		slideWas = slideIn; slideIn = max(0, slideIn - 0.2);
		SetDirect(how == 2);
		recoil = @P@_At.OptF(p, "recoil", 1) * fKick; assist = clamp(@P@_At.OptF(p, "assist", 1.5), 0.5, 3.0);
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
		heat = building > 0 ? min(1.0, double(building) / max(1, Charge())) : max(0, heat - 0.12);
		Vector3 hand = both ? InMe(p, @P@_At.At(p, 1 - side, (-1.5, 0, -4.2))) : (0, 0, 0);
		int look = trig && !braced ? 1 : 0;                  // the free hand: 0 open, 1 closed, 2 with a magazine or shells, 3 on the magazine, 4 on the gun

		Moves(p);
		Fool(p, both, trig, hand);
		bool swaps = Swaps(p, both, press, trig, hand);
		if (swaps) press = false;
		PartWork(p);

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

		// a gun in each hand: nobody has a hand for the pump, so it is flicked, and does not work itself
		bool flicked = works == PUMP && !Direct() && how == 0 && (side || @P@_Gun(p.player.OffhandWeapon)) && @P@_At.Good(p, side) && @P@_At.Opt(p, "flick", 2) > 0;
		bool dualNow = b & BT_USER3;
		if (dualNow && !wasDual && !side) Second(p);
		wasDual = dualNow;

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
		if (!classic && works == PUMP && phase != BYSELF && ((!byHand && !flicked) || @P@_At.Opt(p, "pump", 0) == 1) && !racking && (spent || !chamber) && rounds > 0 && kick == 0 && rack == 0 && !pulled) { phase = BYSELF; clock = 32; }
		// nothing to pump, and a hand on the pump all the same: it holds the wood, and the pump stays shut
		if (works == PUMP && look == 0 && !classic && byHand && !tossing && !racking && phase == IDLE && @P@_At.Opt(p, "pump", 0) == 0 && (hand - knobAt).Length() < GRAB_PUMP * assist) look = 4;
		look = phase == OUTHAND || phase == INSERT ? 3 : phase == CARRY ? 2 : braced ? 4 : look;
		if (look == 4 && !hasOff) look = trig ? 1 : 0;
		if (partIn != 'None') look = 1;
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
			Vector3 beside = d + magWay * deep;
			double cap = REACH * assist, mouth = (wellAt - magTopAt) dot magWay;
			if (beside.Length() > cap || deep < -cap) away = true;                 // one just pulled out has to leave the gun before it can go back in
			if (away && beside.Length() < cap && deep < mouth + cap * 0.5 && deep > -cap)      // caught, however he holds it (his answer, 2026-12-22): it goes on the well's own line, and he only has to push along it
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
				if ((p.player.cmd.buttons & Fires()) && !heldOver && rounds > 0) clock = 31;      // (not the very pull that asked for it)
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
		if (dm) { dm.left = Keeps(p) ? n : 0; dm.full = clipSize; dm.kind = feed; dm.target = p; if (stack > 0) dm.frame = Gone(n); }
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
		if (hasHull)                                             // it was seen riding out on the bolt: it leaves from there, lying as it lay, and only then turns over
		{
			c.angle = p.angle; c.pitch = p.pitch;
			if (@P@_At.Good(p, side)) { Vector3 d = @P@_At.Dir(p, side, 0, 0); c.angle = atan2(d.y, d.x); c.pitch = -@P@_At.Pitch(p, side); }
			c.vel = p.vel + @P@_At.Way(p, side, (frandom(-1.0, -0.5), (side ? 1 : -1) * frandom(2.6, 3.4), frandom(1.6, 2.2)));
			c.prev = c.pos;
		}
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
			w.wantLoad = true; w.heldOver = true; w.building = 0;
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
		if (w.chargeTics == 0) A_StartSound(s, CHAN_WEAPON, CHANF_OVERLAP, 1 - w.fQuiet * 0.7, ATTN_NORM, 1 + w.fQuiet * 0.2);
		if (w.fQuiet > 0.4) w.PartSay(p, w.With('quiet'), "quiet");      // its own shot, small, and the silencer's thump on top: two guns with one still sound like two
		// a shot leaves the hand, not the sight above it, so the sight is zeroed: the two meet zeroCm ahead
		// (the engine turns these angles with the hand, roll and all)
		double up = w.Rise();
		double wide = w.exact ? 0 : (w.braced ? w.spreadTwo : w.spreadOne) * w.fSpread;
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
			else A_FireBullets(sx, up + sy, -1, max(1, int(w.shotDamage * w.fHurt + 0.5)), puff, (w.dice ? 0 : FBF_NORANDOM) | FBF_EXPLICITANGLE | FBF_NORANDOMPUFFZ);   // -1: one bullet, and the first of a burst is aimed too
		}
		if (air) { air.taking = null; if (!w.exact) air.Shot(p, w); }
		if (w.exact)
		{
			Vector3 m = @P@_At.At(p, invoker.side, w.muzzleAt), q = @P@_At.At(p, invoker.side, w.muzzleAt + (1000, 0, 0)) - m, e = @P@_At.At(p, invoker.side, w.Eye()) - p.AttackPos;
			Console.Printf("BARREL slope %.4f sight up %.2f zero %.1f", q.z / q.xy.Length(), e.z, w.zeroCm * @P@_At.F('vr_vunits_per_meter', 34) * 0.01);
		}
		A_GunFlash("Nothing", GFF_NOEXTCHANGE);
		if (w.fQuiet > 0) p.A_AlertMonsters(1024 * (1 - w.fQuiet)); else p.A_AlertMonsters();
		if (w.chambers > 0) w.turnGoal += 360.0 / w.chambers;
		w.kick = 1; w.kickWas = 0.4; w.flash = 3; w.flashTurn = (w.flashTurn + random(1, 2)) % 3;
		if (w.works != PUMP && w.works != BREAKS) { w.bolt = w.boltCm; w.Brass(p); }
		@P@_At.Buzz(p, invoker.side, 0.9, 3);
		if (w.braced) @P@_At.Buzz(p, 1 - invoker.side, 0.45, 2);
		if (!@P@_At.Opt(p, "light", 1) || w.fQuiet > 0.4) return;
		let l = @P@_FlashLight(Actor.Spawn("@P@_FlashLight", @P@_At.At(p, invoker.side, w.Nose() + (6, 0, 0)), NO_REPLACE));
		if (l) l.tint = w.flashColor;
		if (air && air.fx) @P@_Glow.OfShot(p, @P@_At.At(p, invoker.side, w.Nose()), @P@_At.Way(p, invoker.side, (1, 0, 0)), w.flashColor, w.boom);
	}
	// a gun that builds up: it hums, its lamps come on, and nothing stops it once it has begun
	// how long it builds up: a third of it with the fire rates unlocked
	clearscope int Charge() { return owner && @P@_At.Opt(PlayerPawn(owner), "rate", 1) ? (chargeTics + 2) / 3 : chargeTics; }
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
		if (air) air.Fill(PlayerPawn(self), w, min(1.0, double(w.building) / max(1, w.Charge())));
		if (w.building % 5 == 0) @P@_At.Buzz(PlayerPawn(self), invoker.side, 0.15 + 0.5 * w.building / max(1, w.Charge()), 5);
		if (w.building > w.Charge()) player.SetPsprite(invoker.Psp(), w.FindState("Shoot"));
	}
	// After a shot. Fire rate unlocked: let go of the trigger and the gun is ready at once, so it shoots as fast as he pulls, and a pump gun as soon
	// as it is pumped. Held down, or with the rate left to Doom, it waits its tics out.
	action void A_Rest()
	{
		let w = invoker; let p = PlayerPawn(self);
		A_Tend();
		bool slow = w.chargeTics > 0 || (w.chambers > 0 && w.works != BREAKS);       // a launcher or a gun that builds up: Doom holds these back too, and he wants them let go
		if (++w.sinceShot < 2 || (w.modes != SINGLE && !slow) || !@P@_At.Opt(p, "rate", 1) || (w.Direct() && (w.works == PUMP || w.works == BREAKS))) return;
		if (player.cmd.buttons & invoker.Fires()) return;
		player.refire = 0;
		player.SetPsprite(invoker.Psp(), w.FindState("Ready"));
	}
	// UP AND DOWN ARE THE GUN'S OWN. The engine tips a gun that is on its way about a place of its own, and a part that is turned (barrels, a drum) is tipped
	// the wrong way with it: it stood off the gun. So the engine is told it is up, and the gun tips itself (Placed), all of it about one place.
	void StayUp(PlayerPawn p) { let g = p && p.player ? p.player.FindPSprite(Psp()) : null; if (g) { g.y = WEAPONTOP; g.oldy = WEAPONTOP; } }
	action void A_Up()
	{
		let p = PlayerPawn(self); let w = invoker;
		if (!w.begun) { w.begun = true; w.low = 1; w.safeOff = 6; }
		w.StayUp(p);
		A_Tend();
		w.low = @P@_At.Opt(p, "switch", 0) ? 0 : max(0, w.low - 0.19);
		if (w.low <= 0) A_Raise(200);
	}
	// Put away whole, with the hand that holds it and all that is on it (it sank bare, its hand and magazine gone from the first tic). All of it goes
	// in the tic that ends it: A_Lower brings the next gun up from inside that call, so this is the last chance.
	action void A_Down()
	{
		let p = PlayerPawn(self); let w = invoker;
		w.lowWas = w.low;
		w.low = min(1, w.low + 0.19);
		bool last = w.low >= 1 || @P@_At.Opt(p, "switch", 0) || !p || !p.player || (p.player.cheats & CF_INSTANTWEAPSWITCH);
		if (!last) { w.StayUp(p); return; }
		w.PutAway(p);
		A_Lower(200);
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
		if (invoker.pair && invoker.Second(p)) return;       // a pistol's second one, out or away: alt fire does it too
		if (A_Zoom()) return;                               // the eye at a scope: alt fire is its zoom
		if (A_Launch()) return;                             // the barrel that was put under it
		if (invoker.modes != SELECTOR) return;             // (alt fire opens a gun that breaks: Hinge)
		invoker.full = !invoker.full;
		invoker.Say(p, "select", 0.8);
		@P@_At.Buzz(p, invoker.side, 0.25, 1);
	}
	// THE SECOND GUN, out or away: the Dual button (+user3: Brutal Doom's, and RSQ Controls has it bound). dual: 0 none, 1 the pistol only, 2 every gun
	bool MayTwo(PlayerPawn p) { return twinKind != 'None' && !side && @P@_At.Opt(p, "dual", 1) >= (pair ? 1 : 2); }
	bool Second(PlayerPawn p)
	{
		if (!MayTwo(p)) return false;
		two = !two; @P@_At.Buzz(p, 1, 0.5, 4);
		return true;
	}
	action void A_Tend()
	{
		invoker.Tend(PlayerPawn(self));
		for (int i = L_GLASS + invoker.side * 30; i <= L_HEAT + invoker.side * 30; i++)                 // the lit layers add their light to what is behind them
		{
			A_OverlayFlags(i, PSPF_RENDERSTYLE | PSPF_FORCESTYLE, true);
			A_OverlayRenderStyle(i, STYLE_Add);
		}
		if (invoker.signOn) for (int c = 0; c < 3; c++) for (int k = 0; k < invoker.SIGNPARTS; k++) { int i = invoker.L_SIGN + c * 10 + k + invoker.side * 30; A_OverlayFlags(i, PSPF_RENDERSTYLE | PSPF_FORCESTYLE | PSPF_FORCEALPHA, true); A_OverlayRenderStyle(i, STYLE_Add); A_OverlayAlpha(i, min(1.0, invoker.signTone[c] * (k == 8 && invoker.signLook % 10 != 6 ? invoker.signDim : 1))); }
		if (invoker.fLens && !invoker.fScope) { A_OverlayFlags(L_LENS + invoker.side * 30, PSPF_RENDERSTYLE | PSPF_FORCESTYLE, true); A_OverlayRenderStyle(L_LENS + invoker.side * 30, STYLE_Add); }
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
		int suit = @P@_At.Suit(p), blue = @P@_At.SuitFrame(suit);
		// the gloves are the one hand and move from grip to grip (@P@_Hand); the avatar's own gauntlets are models of this gun's
		let right = suit || side || bareFist ? null : @P@_Hand.Of(p, "@P@_HandRight"), left = suit || side ? null : @P@_Hand.Of(p, "@P@_HandLeft");
		if (right) { right.Hold(grip, sq && hasPull ? 1 : 0); Layer(p, L_HAND, "Show", true, -1, right); }
		else { Layer(p, L_HAND, "PartHand", true, sq ? 1 : 0); Wear(p, L_HAND, suit ? "U" : "Y", (sq ? 1 : 0) + blue); }     // (Y: a second gun's glove is a model of that gun's, because the engine draws it in the off hand only for the weapon itself)
		bool slides = works == PUMP && loading == SHELLS;       // a pump gun's is the shell on its way in
		int see = counts > 0 ? Shown() : 0;
		Layer(p, L_MAG, "PartMag", hasMag && (counts > 0 ? see > 0 : slides ? slideIn > 0 : works == BREAKS ? rounds > 0 || spent : magIn), counts > 0 ? clamp(counts - see, 0, counts - 1) : stack > 0 ? Gone(Direct() ? min(clipSize, Endless() ? clipSize : Spare()) : rounds) : -1);
		Layer(p, L_BOLT, "PartBolt", hasBolt);
		Layer(p, L_RACK, "PartRack", hasRack, hasSafe ? (low > 0 || safeOff > 0 ? 1 : 0) : -1);
		if (safeOff > 0 && low <= 0) safeOff--;
		// the hammer: back once the slide has been, down on an empty chamber. The stop: up when the slide stays back. The button: in while the magazine is being let go
		if (hasLever) Layer(p, L_LEVER, "PartLever", true, (chamber || locked || rack > 1 || bolt > 0.5 || (Direct() && Any()) ? 0 : 1) + (locked ? 2 : 0) + (!Direct() && !magIn && letGo > 0 ? 4 : 0));
		letGo = magIn ? 7 : max(0, letGo - 1);
		Layer(p, L_TRIG, "PartTrigger", hasTrig, sq ? 1 : 0);
		Layer(p, L_SEL, "PartSelector", hasSel, full ? 1 : 0);
		if (left)
		{
			bool was = p.player.FindPSprite(L_OFF) != null;
			if (look >= 3) left.Hold(grip .. (look == 3 ? "_mag" : look == 5 ? "_slide" : "_off"), 0, was);
			Layer(p, L_OFF, "Show", look >= 3, -1, left);
		}
		else { Layer(p, L_OFF, "PartOff", look >= 3, look == 3 ? 1 : 0); if (look >= 3) Wear(p, L_OFF, look == 5 ? "N" : "V", (look == 3 ? 1 : 0) + blue); }
		if (suit && bareFist) { let ps = p.player.FindPSprite(Psp()); if (ps) { if (hasSuited) ps.Frame = 1; else ps.Sprite = GetSpriteIndex("TNT1"); } }      // the knuckles are a glove's size
		Layer(p, L_GLASS, "PartGlass", hasGlass);
		let air = @P@_Game(EventHandler.Find("@P@_Game"));
		Layer(p, L_FLASH, "PartFlash", flash > 0 && fQuiet < 0.4 && boom != 6 && !(air && air.fx), flashTurn);      // (fx.zs has its own, and this one would cut a square out of it)
		Layer(p, L_HEAT, "PartHeat", hasHeat && heat > 0.01 && (!(suit && bareFist) || hasSuited), hasSuited ? (suit ? 1 : 0) : -1);
		Layer(p, L_SPIN, "PartSpin", hasSpin, SpinFrame());
		if (marks > 0) Layer(p, L_TUBE, "PartTube", gore > 0 && (!suit || hasSuited), clamp(gore - 1 + (goreAge > WET ? marks / 2 : 0), 0, marks - 1) + (suit ? 8 : 0));      // what stays on the knuckles
		else if (tubes > 0 && tubeBy) Layer(p, L_TUBE, "PartTube", Direct() || magIn, tubes - Share());
		else if (tubes > 0) Layer(p, L_TUBE, "PartTube", true, clamp(tubes - (Direct() ? min(tubes, Endless() ? tubes : Spare()) : loading == MAGAZINE ? (tubes > 1 ? rounds : 0) + chamber : rounds), 0, tubes));       // what is in the tube, seen through its windows
		if (hasHull) Layer(p, L_HULL, "PartHull", spent && !tossing);                                                                            // the empty in the chamber: the bolt has it by the rim, and it goes with the bolt
		PartLayers(p);
		Signs(p);
	}
	int Gone(int n) { return stack - clamp((n * stack + clipSize - 1) / max(1, clipSize), 0, stack); }      // the picture of a magazine with n in it
	int Share() { int n = Direct() ? min(clipSize, Endless() ? clipSize : Spare()) : rounds; return clamp((n * tubes + clipSize - 1) / max(1, clipSize), 0, tubes); }
	void NoLayers(PlayerPawn p) { for (int i = L_HAND; i <= L_LEVER; i++) if (i != 2321) p.player.SetPsprite(i + side * 30, null); if (signOn) for (int k = 0; k < 30; k++) p.player.SetPsprite(L_SIGN + k + side * 30, null); p.player.SetPsprite(L_SIGNBOX + side * 30, null); signOn = false; }
	virtual void PutAway(PlayerPawn p)
	{
		NoLayers(p); NoParts(p);
		if (phase == CARRY) GiveBack(clock);
		tossing = 0; toss = 0; tossWas = 0; snap = 0; wasOn = false; twirl = 0; twirlWas = 0; fumes = 0; lamp = 0; byPalm = false; tracked = false;
		racking = false; rack = 0; magOut = 0; building = 0; heat = 0; turnBy = 0; cycle = 0; opened = false; spent = spent && !classic;
		phase = magIn ? IDLE : EMPTY; clock = 0; begun = false;
	}

	// ---- AMMO, SHOWN ON THE GUN (forge2/ammo.py puts the figures into a pack, and says by a service where each gun has them; without it there is nothing here).
	// The big arc: beside the gun, on the free hand's side: a mark a round in an arc, the number loaded, what is left over and what it is. It breathes: green, down through
	// yellow and orange to a red that pants (his words, 05:18), or from whatever colour he picks in the menu. Every figure is there in pure red, green and blue light, laid over each other: how strong
	// each is makes the shade. A reload counts up, an empty one says RELOAD in turns with 0, and when it is low it stutters.
	const L_SIGN = 2370; const SIGNPARTS = 9;                       // the arc, three figures, three small ones, the word, RELOAD
	bool signAsked, signOn; Vector3 signAt; double signBig; int signMarks, signWord, signShown, signFrom; double signX[9], signY[9], signTone[3], signShare, signBreath;
	// WHICH LOOK (forge2/ammo_looks.py): 0 a box over the gun, 1 let into its metal, 2 a screen, 3 a counter in its side, 4 a bar of light, 5 the end of a line, 6 the big arc.
	// 10 more: the same with something on top of the gun. Only the figures are moved about; the rest is made where it stands.
	const L_SIGNBOX = 2339;                                          // the metal of it: below the lights, so that it is drawn before them
	int signKey, signLook, signMine, signSpr[37], signDig, signAge, signPhase; bool signRide, signSmall, signPad, signFrame; Vector3 signA, signB; double signBX, signBY, signSX, signSY, signDim, signSize[3];
	bool SignLoad(PlayerPawn p, Service sv, int key)
	{
		String s = key % 10 == 6 ? "" : sv.GetString("look", "", key, 0, self);
		if (s == "" && key >= 10) { key -= 10; s = key == 6 ? "" : sv.GetString("look", "", key, 0, self); }
		if (s.Left(1) == "@") { key = s.Mid(1).ToInt(); s = sv.GetString("look", "", key, 0, self); }
		signLook = key;
		Array<String> w;
		if (key % 10 == 6)
		{
			s = sv.GetString("spot", "", 0, 0, self); s.Split(w, " ");
			if (w.Size() < 6) return false;
			signAt = (w[0].ToDouble(), w[1].ToDouble(), w[2].ToDouble()); for (int i = 0; i < 3; i++) signSize[i] = w[3].ToDouble();
			signA = (0.042, -0.999, 0); signB = (0.295, 0.012, 0.955); signBX = -1.6; signBY = 0; signSX = 1.75; signSY = 0.95; signDig = 3; signRide = false; signSmall = true; signPad = false;
		}
		else
		{
			s.Split(w, " ");
			if (w.Size() < 20) return false;
			signAt = (w[0].ToDouble(), w[1].ToDouble(), w[2].ToDouble()); signA = (w[3].ToDouble(), w[4].ToDouble(), w[5].ToDouble()); signB = (w[6].ToDouble(), w[7].ToDouble(), w[8].ToDouble());
			for (int i = 0; i < 3; i++) signSize[i] = w[9 + i].ToDouble();
			signBX = w[12].ToDouble(); signBY = w[13].ToDouble(); signSX = w[14].ToDouble(); signSY = w[15].ToDouble();
			signDig = w[16].ToInt(); signRide = w[17].ToInt() > 0; signSmall = w[18].ToInt() > 0; signPad = w[19].ToInt() > 0;
		}
		Array<String> n; s = sv.GetString("names", "", key % 10); s.Split(n, " ");
		for (int i = 0; i < 37; i++) { Name nm = i < n.Size() ? n[i] : "TNT1"; signSpr[i] = GetSpriteIndex(nm); }
		signFrame = n.Size() > 36 && n[36] != "TNT1";
		return true;
	}
	void SignSet(PlayerPawn p, int k, bool on, int kind, int skin, int frame, double x, double y)
	{
		signX[k] = x; signY[k] = y;
		for (int c = 0; c < 3; c++)
		{
			bool lit = on && signTone[c] > 0.03;
			Layer(p, L_SIGN + c * 10 + k, "PartSign", lit);
			if (!lit) continue;
			let ps = p.player.FindPSprite(L_SIGN + c * 10 + k + side * 30);
			if (!ps || ps.Caller != self) continue;
			ps.Sprite = signSpr[kind + skin + c]; ps.Frame = frame;
		}
	}
	// red, green and blue for how much of it is left, 0 to 1. From: the player's own color, by the picker (as RSQ Laser Sight's)
	static Vector3 SignColour(double s, int rgb, bool warns)
	{
		static const double AT[] = { 0.72, 0.46, 0.26, 0.10 };
		static const double DOWN[] = { 0, 0, 0,  1.00, 0.86, 0.08,  1.00, 0.42, 0.04,  1.00, 0.07, 0.05 };       // yellow, orange, red
		Vector3 c = (((rgb >> 16) & 255) / 255.0, ((rgb >> 8) & 255) / 255.0, (rgb & 255) / 255.0);
		if (!warns || s >= AT[0]) return c;
		for (int i = 1; i < 4; i++)
		{
			Vector3 to = (DOWN[i * 3], DOWN[i * 3 + 1], DOWN[i * 3 + 2]);
			if (s >= AT[i]) { double k = (s - AT[i]) / (AT[i - 1] - AT[i]); return c * k + to * (1 - k); }
			c = to;
		}
		return c;
	}
	void SignsOff(PlayerPawn p) { for (int k = 0; k < 30; k++) if (k % 10 < SIGNPARTS) Layer(p, L_SIGN + k, "PartSign", false); signOn = false; }
	void Signs(PlayerPawn p)
	{
		let sv = Service.Find("@P@_SignSpots");
		if (!sv) return;
		if (!signAsked)
		{
			signAsked = true; signKey = -2; signMine = sv.GetString("mine", "", 0, 0, self).ToInt();
			Array<String> w; String s = sv.GetString("spot", "", 0, 0, self); s.Split(w, " ");
			if (w.Size() >= 6) { signMarks = w[4].ToInt(); signWord = w[5].ToInt(); } else signMarks = 0;
		}
		if (signMarks <= 0) return;
		int want = @P@_At.Opt(p, "ammo_show", 1), key = want <= 0 ? -1 : want == 1 ? signMine : clamp(want - 2, 0, 6);
		if (key >= 0 && fitted[1] != 'None') key += 10;
		if (key != signKey) { SignsOff(p); Layer(p, L_SIGNBOX, "PartSignBox", false); signKey = key; if (key < 0 || !SignLoad(p, sv, key)) { signKey = key; signLook = -1; } }
		if (signLook < 0) return;
		int look = signLook % 10, late = signLook >= 10 ? 10 : 0;
		bool air = look == 0 || look >= 5;                       // it hangs in the air: it goes when the eye is behind the sights, and it has no metal
		Layer(p, L_SIGNBOX, "PartSignBox", signFrame);
		if (signFrame) { let ps = p.player.FindPSprite(L_SIGNBOX + side * 30); if (ps && ps.Caller == self) { ps.Sprite = signSpr[36]; ps.Frame = 0; } }
		bool on = feed && !sighting && (!air || (low <= 0.01 && twirl == 0 && !tossing));
		if (on && air && (sightAt.x != 0 || sightAt.z != 0) && @P@_At.Good(p, side))             // an eye behind the sights sees the sights
		{
			Vector3 eye = InMe(p, (p.pos.xy, p.player.viewz)), se = Eye();
			if (eye.x < se.x && abs(eye.y - se.y) < 5 && abs(eye.z - se.z) < 6) on = false;
		}
		if (!on) { if (signOn) SignsOff(p); return; }
		int cost = max(1, perShot), n, top, spare = -1;
		if (Direct()) { let a = Ammo(p.FindInventory(feed)); n = Spare() / (cost > 2 ? cost : 1); top = max(1, (a ? a.MaxAmount : 1) / (cost > 2 ? cost : 1)); }
		else { n = rounds + (works != BREAKS && chamber ? 1 : 0); top = max(1, clipSize + (works == PUMP ? 1 : 0)); spare = Spare(); }
		if (Endless()) { n = max(n, 1); if (Direct()) n = top; }
		// a reload counts up, and the line comes out again
		if (!signOn || (phase != signPhase && phase == DROP)) signAge = 0; else signAge++;
		signPhase = phase;
		if (!signOn || n <= signShown) { signShown = n; signFrom = n; }
		else { if (signFrom > signShown) signFrom = signShown; signShown = min(n, signShown + max(1, (n - signFrom) / 18)); }
		int show = min(signDig > 2 ? 999 : 99, signShown);
		double share = clamp(double(signShown) / top, 0, 1);
		bool low4 = signShown * 4 <= top || (signShown <= 3 && top > 6);       // a quarter (RSQ Gun Cards), or three shots left (RSQ Laser Sight, his word 12-15)
		int bars = clamp(int(share * 20 + 0.95), 0, 20);
		if (low4) share = min(share, 0.10);
		signShare = signOn ? signShare + (share - signShare) * 0.06 : share;      // from one shade to the next slowly
		signOn = true;
		bool alive = @P@_At.Opt(p, "ammo_breathe", 1), warns = @P@_At.Opt(p, "ammo_warn", 1);
		double hurry = warns ? signShare : 1;
		signBreath += 360.0 / (20 + 50 * hurry); if (signBreath >= 360) signBreath -= 360;      // a breath every two seconds, as Gun Cards' (Cards Alive); a little over half a second when it is dry
		double wave = alive ? sin(signBreath) : 0;
		Vector3 tint = SignColour(signShare + 0.05 * wave, @P@_At.Opt(p, "ammo_color", 0x1AFF48), warns);
		double air2 = alive ? 0.84 + (0.16 + 0.10 * (1 - hurry)) * wave : 1;
		signTone[0] = tint.x * air2; signTone[1] = tint.y * air2; signTone[2] = tint.z * air2;
		signDim = signAge < 30 ? 1 : max(0, 1 - (signAge - 30) / 15.0);
		if (low4 && warns && (level.maptime * 7 + side * 11) % 41 < 6) signDim = frandom[Sign](0.4, 1);                  // it crackles back when there is little left
		int font = clamp(@P@_At.Opt(p, "ammo_font", 0), 0, 2), skin = font * 3; signBig = signSize[font];
		static const double BIG[] = { 2.10, 2.25, 3.10 }; static const double SMALL[] = { 0.95, 1.00, 1.25 }; static const double STEP[] = { 1.07, 1.16, 0.64 };
		static const double WIDE[] = { 3.30, 3.30, 3.30, 3.30, 3.30, 3.30, 3.30, 3.30, 3.30, 3.30, 3.30, 3.30, 2.77, 3.21, 3.30, 2.23, 2.83, 2.45 };       // how wide each word is (forge2/ammo.py, wide)
		bool turned = (side == 1) != @P@_At.LeftHanded();       // drawn as a mirror image: the figures are the ones made the other way round, in the other order
		int flip = turned ? 10 : 0; double way = turned ? -1 : 1;
		bool empty = n == 0 && spare > 0 && (level.maptime / (look == 6 ? 52 : 12)) % 2 == 0;      // the arc says RELOAD in turns with 0; the others blink it
		double jig = low4 && warns && (level.maptime * 7 + side * 11) % 41 < 9 ? frandom[Sign](-0.45, 0.45) : 0;
		if (look == 4) { SignSet(p, 7, true, 30, 0, bars, 0, 0); return; }
		bool begun2 = !(look == 5 || late) || signAge > 6;        // the figures come on when the line has got there
		if (look == 6) SignSet(p, 0, true, 0, 0, clamp((signShown * signMarks + top - 1) / top, 0, signMarks), -2.45, 0);
		else if (look != 1 && look != 3) SignSet(p, 0, begun2, 0, 0, late, 0, 0);
		int d = show > 99 ? 3 : show > 9 || signPad ? 2 : 1, q = show; double w = BIG[font] * STEP[font], bx = signBX;
		for (int i = 0; i < 3; i++) { bool there = i < d && !empty && begun2; SignSet(p, 1 + i, there, 3, skin, q % 10 + flip, bx + way * ((d - 1) * 0.5 - i) * w + (i == 1 ? -jig : jig), signBY); q /= 10; }
		double by = look == 6 && d == 3 ? 2.95 : signSX;       // three figures want more room
		q = clamp(spare, 0, 999); int e = q > 99 ? 3 : q > 9 ? 2 : 1; w = SMALL[font] * STEP[font];
		for (int i = 0; i < 3; i++) { SignSet(p, 4 + i, signSmall && begun2 && i < e && spare >= 0, 12, skin, q % 10 + flip, by + e * w * 0.5 + way * ((e - 1) * 0.5 - i) * w, signSY); q /= 10; }
		if (look == 6)
		{
			SignSet(p, 7, true, 21, skin, signWord + flip, by + WIDE[font * 6 + signWord] * 0.5, spare >= 0 ? -0.45 : 0.1);
			SignSet(p, 8, empty, 21, skin, 4 + flip, -1.6 + jig, 0);
			return;
		}
		SignSet(p, 7, look == 2 && signSpr[30] != signSpr[21], 30, 0, bars, 0, 0);
		SignSet(p, 8, (look == 5 || late) && signDim > 0.02, 33, 0, late + min(7, signAge), 0, 0);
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
		if (layer >= L_SIGN && layer < L_SIGN + 60)
		{
			int k = (layer - L_SIGN) % 30, c = k / 10;
			k %= 10;
			[t, r] = Placed(t, r, signRide ? L_RACK : PSP_WEAPON, f);
			Vector3 near = (signA.y * signB.z - signA.z * signB.y, signA.z * signB.x - signA.x * signB.z, signA.x * signB.y - signA.y * signB.x) * (0.012 * (c + 1));       // (one a hair in front of the other, or the second would not be drawn)
			if (signLook % 10 == 6 || (k > 0 && k < 7)) near += signAt + (signA * signX[k] + signB * signY[k]) * signBig;
			t += Off(near);
			return t, r;
		}
		if (layer == L_SIGNBOX + side * 30) { [t, r] = Placed(t, r, signRide ? L_RACK : PSP_WEAPON, f); return t, r; }
		if (layer >= L_HAND) layer -= side * 30;
		if (layer == L_PART) { asked = PSP_WEAPON; askedAt = f; return Off(partWas + (partAt - partWas) * f), (0, 0, 0); }
		int i = PlaceOf(layer);
		if (i < 0) { [t, r] = Placed(t, r, layer, f); if (layer == L_FLASH) t += Off((fLong, 0, 0)); return t, r; }
		[t, r] = Placed(t, r, Host(i), f);                     // where what it is on is, and what that turns about (asked): the engine turns after it moves
		return t + Off(mountAt[i]), r;
	}
	ui Vector3, Vector3 Placed(Vector3 t, Vector3 r, int layer, double f)
	{
		asked = layer; askedAt = f;
		double k = kickWas + (kick - kickWas) * f, bo = boltWas + (bolt - boltWas) * f, ra = rackWas + (rack - rackWas) * f;
		k *= recoil;
		double lo = lowWas + (low - lowWas) * f; lo *= lo;
		t = (0, -9 * lo, k * kickCm); r = (0, k * kickDeg - 34 * lo, 0);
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
		if (layer == L_BOLT || layer == L_HULL) t.z += bo;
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
	PartShow:
		TNT1 A -1;
		Stop;
	PartSign:
		TNT1 A -1 Bright;
		Stop;
	PartSignBox: TNT1 A -1; Stop;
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
		if (request.IndexOf("mount ") == 0)                  // put one on, whatever it takes: for tests, and for a loadout screen
		{
			let p = PlayerPawn(w.owner); Name n = request.Mid(6);
			for (int i = 0; p && i < w.PLACES; i++) if (w.Fits(n, i)) return w.Mounted(p, i, n) ? "on" : "no";
			return "it does not fit";
		}
		if (request == "exact") { w.exact = true; return "exact shots"; }
		if (request != "state") return "";
		Vector3 eye = w.Eye();
		return String.Format("rounds %d chamber %d mag %d phase %d magOut %.1f rack %.1f bolt %.1f full %d spare %d braced %d kick %.2f locked %d direct %d turn %.0f heat %.2f toss %.2f tricks %d clip %d fitted %d carry %d fires %d eye %.2f long %.1f spread %.2f zoom %d fov %.2f sighting %d", w.rounds, w.chamber, w.magIn, w.phase, w.magOut, w.rack, w.bolt, w.full, w.Spare(), w.braced, w.kick, w.locked, w.classic, w.turnBy, w.heat, w.toss, w.tricks, w.clipSize, w.On(), w.partIn != 'None', w.fLaunch != 'None', eye.z, w.fLong, w.fSpread, w.zoom, w.scopeFov, w.sighting);
	}
}
class @P@_StillPuff : BulletPuff { Default { VSpeed 0; } }
