// WHAT HITS WITHOUT SHOOTING. Built on the gun: the same hands, layers and menu. The blow lands where the thing itself is, not where you look.
class @P@_Blow play
{
	// the first living thing whose body the segment a..b comes within `reach` of (map units); and how high on it
	static Actor Touch(PlayerPawn p, Vector3 a, Vector3 b, double reach, Array<Actor> done = null)
	{
		Actor best = null; double near = 1e9;
		double wide = max((b - a).Length(), 32) + reach + 64;
		let it = BlockThingsIterator.Create(p, wide + 64);
		while (it.Next())
		{
			let v = it.thing;
			if (!v || v == p || !v.bSHOOTABLE || v.bNONSHOOTABLE || v.Health <= 0) continue;
			if (done && done.Find(v) != done.Size()) continue;
			Vector2 ab = b.xy - a.xy, av = v.pos.xy - a.xy;
			double l = ab dot ab, k = l > 0.01 ? clamp((ab dot av) / l, 0, 1) : 0;
			Vector3 q = a + (b - a) * k;
			double d = (v.pos.xy - q.xy).Length() - v.radius;
			if (d > reach || q.z < v.pos.z - reach || q.z > v.pos.z + v.height + reach || d >= near || !p.CheckSight(v, SF_IGNOREVISIBILITY)) continue;
			best = v; near = d;
		}
		return best;
	}
	static void Land(PlayerPawn p, Actor v, Vector3 at, int dmg, Name kind, Vector2 way, double push)
	{
		double a = VectorAngle(v.pos.x - at.x, v.pos.y - at.y);
		if (!v.bNOBLOOD && !v.bDORMANT && !v.bINVULNERABLE) v.SpawnBlood(at, a + 180, dmg);
		else Actor.Spawn("BulletPuff", at, ALLOW_REPLACE);
		if (push > 0 && !v.bDONTTHRUST && way.Length() > 0.01) v.vel.xy += way.Unit() * push * clamp(200.0 / max(50, v.Mass), 0.1, 2.0);
		v.DamageMobj(p, p, dmg, kind, DMG_THRUSTLESS);
	}
}

// THE CHAINSAW: muzzleAt is the bar's nose, wellAt where the bar leaves the engine. It idles, it screams while the trigger is held, and
// anything the bar touches is cut, Doom's damage at Doom's speed.
class @P@_SawKind : @P@_Gun abstract
{
	bool biting, running, yanked; int since; double labour;
	Default { +WEAPON.MELEEWEAPON }
	override bool Swing(PlayerPawn p)
	{
		Vector3 a = @P@_At.At(p, 0, wellAt), b = @P@_At.At(p, 0, muzzleAt);
		let v = @P@_Blow.Touch(p, a, b, 12);
		let air = @P@_Game(EventHandler.Find("@P@_Game"));
		if (v)
		{
			Vector3 at = a + (b - a) * clamp(((v.pos.xy - a.xy) dot (b.xy - a.xy)) / max(0.01, (b.xy - a.xy) dot (b.xy - a.xy)), 0.2, 1);
			at.z = clamp(at.z, v.pos.z + 2, v.pos.z + max(4, v.height - 2));
			@P@_Blow.Land(p, v, at, 2 * random[Saw](1, 10), 'Melee', (0, 0), 0);
			if (air && air.fx) { if (v.bNoBlood) air.Grind(at, @P@_At.Way(p, 0, (-0.75, 0, 0.65))); else air.Bleed(v, at, @P@_At.Way(p, 0, (0.6, 0, -0.5)), 0.8); }
			biting = true; since = 0; kick = 0.5; kickWas = 0.2;
			@P@_At.Buzz(p, 0, 1.0, 4);
			if (braced) @P@_At.Buzz(p, 1, 0.9, 4);
		}
		else
		{
			// a wall: sparks off the bar
			FLineTraceData d;
			Vector3 w = b - a;
			if (p.LineTrace(VectorAngle(w.x, w.y), w.Length(), -VectorAngle(w.xy.Length(), w.z), TRF_THRUACTORS | TRF_ABSPOSITION, a.z, a.x, a.y, d) && d.HitType == TRACE_HitWall)
			{
				Actor.Spawn("BulletPuff", d.HitLocation - d.HitDir * 2, ALLOW_REPLACE);
				if (air) air.Grind(d.HitLocation - d.HitDir * 2, @P@_At.Way(p, 0, (-0.75, 0, 0.65)));
				biting = true; since = 0;
				@P@_At.Buzz(p, 0, 0.8, 3);
			}
		}
		p.A_AlertMonsters();
		return true;
	}
	override void Extra(PlayerPawn p)
	{
		bool on = (p.player.cmd.buttons & BT_ATTACK) && p.player.ReadyWeapon == self;
		// it comes up cold: a yank on the cord starts it, or the trigger does
		bool cord = hasRack && Fun(p);
		if (!cord) running = true;
		if (!running && (on || (pulled && !yanked)))
		{
			running = true;
			if (!on) tricks++;
			Say(p, "up"); @P@_At.Buzz(p, 0, 1.0, 12);
		}
		yanked = pulled;
		if (!running) { shake = 0; turnWas = turn; p.A_StopSound(CHAN_5); return; }
		if (++since > 6) biting = false;
		// One engine, one sound: biting drags it down and letting go brings it back. (Doom's bite, looped, barked its first beat over and over.)
		Sound s = snd .. (on ? "full" : "idle");
		if (!p.IsActorPlayingSound(CHAN_5, s)) p.A_StartSound(s, CHAN_5, CHANF_LOOPING, on ? 1 : 0.7);
		if (labour < 0.5) labour = 1;
		labour += ((on && biting ? 0.80 : 1.0) - labour) * 0.3; p.A_SoundPitch(CHAN_5, labour);
		shake = on ? biting ? 0.55 : 0.22 : 0.09;
		turnWas = turn; turn += on ? 1.75 : 0.0;                 // the chain, in frames
		if (turn >= 400) { turn -= 400; turnWas -= 400; }
		if (level.maptime % 3 == 0) @P@_At.Buzz(p, 0, on ? 0.35 : 0.07, 4);
	}
	override void PutAway(PlayerPawn p) { Super.PutAway(p); p.A_StopSound(CHAN_5); running = false; }
	override void AttachToOwner(Actor o) { Super.AttachToOwner(o); if (hasRack && PlayerPawn(o) && Fun(PlayerPawn(o))) UpSound = ""; }
	override int SpinFrame() { return int(turn) % 4; }
}

// THE FISTS. Punch: the hand itself has to be moving, and it hits what it meets, either hand, each with its own time to come back.
// The trigger throws Doom's own punch, for those who would rather not swing. Berserk is ten times as hard, as ever.
class @P@_FistKind : @P@_Gun abstract
{
	Vector3 was[2]; int wait[2]; bool had[2]; double apart; int knock;
	const FAST = 4.2;                                           // cm a tic (1.5 metres a second)
	Default { +WEAPON.MELEEWEAPON +WEAPON.WIMPY_WEAPON +WEAPON.NOALERT }
	int Hurt(PlayerPawn p, double hard)
	{
		int d = 2 * random[Punch](1, 10);
		if (p.FindInventory("PowerStrength")) d *= 10;
		return max(1, int(d * hard));
	}
	override bool Swing(PlayerPawn p)
	{
		FTranslatedLineTarget t;
		double a = p.angle, s = p.AimLineAttack(a, 64.0, null, 0, ALF_CHECK3D);
		p.LineAttack(a, 64.0, s, Hurt(p, 1), 'Melee', "BulletPuff", LAF_ISMELEEATTACK, t);
		if (t.linetarget) { Bloody(t.linetarget); Say(p, "hit"); @P@_At.Buzz(p, 0, 1.0, 5); }
		kick = -1; kickWas = -0.5;                              // the arm goes forward
		return true;
	}
	// WHAT STAYS ON THE SPIKES (his choice, 2026-12-22): each blow that draws blood leaves more of it, it dries dark, and only water takes it off
	void Bloody(Actor v) { if (marks < 2 || !v || v.bNOBLOOD || v.bINVULNERABLE) return; gore = min(marks / 2, gore + 1); goreAge = 0; ember = 1; }
	double ember;
	override void Extra(PlayerPawn p)
	{
		if (gore > 0) { goreAge++; if (p.WaterLevel > 1) { gore = 0; goreAge = 0; } }
		// Berserk: the thorns glow, and breathe, and flare when they land
		ember *= 0.94;
		if (hasHeat)
		{
			double on = p.FindInventory("PowerStrength") ? min(1.0, 0.55 + 0.2 * sin(level.maptime * 6) + 0.45 * ember) : 0;
			heat = heatWas + (on - heatWas) * 0.12;
		}
		for (int h = 0; h < 2; h++)
		{
			if (wait[h] > 0) wait[h]--;
			if (!@P@_At.Good(p, h) || (h == 1 && !(p.player.OffhandWeapon is "@P@_FreeHand"))) { had[h] = false; continue; }
			Vector3 c = @P@_At.At(p, h, h == 0 ? muzzleAt : (3.4, 0, 0.5)), now = @P@_Game.HandFrom(p, h) + c - (h ? p.OffhandPos : p.AttackPos);
			double cm = max(0.01, @P@_At.CmToMap());
			Vector3 go = now - was[h];
			bool ok = had[h];
			was[h] = now; had[h] = true;
			if (!ok || wait[h] > 0 || turned > 0) continue;
			double v = go.Length() / cm;
			if (v < FAST || v > 60 || (go dot (now.xy.Unit(), 0)) <= 0) continue;    // fast, and away from you
			let hit = @P@_Blow.Touch(p, c - go, c + go * 0.5, 7);
			if (!hit) continue;
			Vector3 at = (c.x, c.y, clamp(c.z, hit.pos.z + 2, hit.pos.z + max(4, hit.height - 2)));
			@P@_Blow.Land(p, hit, at, Hurt(p, clamp(v / 9.0, 0.7, 1.6)), 'Melee', go.xy, 3.0 * clamp(v / 9.0, 0.5, 2));
			if (h == 0) Bloody(hit);
			Say(p, "hit");
			@P@_At.Buzz(p, h, 1.0, 5);
			wait[h] = 11;
		}
		// knuckles on knuckles
		if (knock > 0) knock--;
		if (!had[0] || !had[1]) { apart = 0; return; }
		Vector3 a = @P@_At.At(p, 0, muzzleAt), b = @P@_At.At(p, 1, (3.4, 0, 0.5)), d = b - a;
		d.z *= @P@_At.PS();
		double gap = d.Length() / max(0.01, @P@_At.CmToMap());
		if (gap < 13 && apart - gap > 2.0 && knock == 0 && Fun(p))
		{
			knock = 12; wait[0] = max(wait[0], 6); wait[1] = max(wait[1], 6); tricks++;
			Say(p, "clang"); Sparks(p, (a + b) / 2, 14);
			@P@_At.Buzz(p, 0, 1.0, 4); @P@_At.Buzz(p, 1, 1.0, 4);
		}
		apart = gap;
	}
}
