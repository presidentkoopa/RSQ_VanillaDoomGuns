// TRUE BULLETS: a shot that flies, instead of one that lands the instant you fire. From BD22 VR's True Bullets (its playerrounds.zs), made to
// cost next to nothing:
//   * the gun rolls its shot as ever (every pellet, its spread, its damage), and the engine is stopped just before it traces it
//   * a round is a few numbers in a list, not an actor. One loop flies them all, a trace each a tic, and what lands is used again
//   * its glow is a handful of particles made once, when it is fired: the engine flies them and takes them away by itself
//   * where it lands the very same shot is fired, from a hand's width off. So its damage, puff, blood, bullet hole, switches and kills are Doom's
// ENEMY TRUE BULLETS (@p@_foe_bullets): a monster's hitscan flies the same way, in the same list. As RSQ Optimization's Hitscans Become Rounds, after
// NoMoreHitscans by Agent_Ash and jekyllgrim (MIT):
// the engine is stopped before it traces, and where the round lands the monster itself fires the very same shot. Step off its line and it misses.
class @P@_Round
{
	Vector3 at, dir;
	double ang, pit, left, gone, lit;  // which way; how far it may still go, and has been; how far its glow has been made for
	int dmg, tail; Name kind; class<Actor> puff; int flags;
	Actor from; bool foe;              // whose it is; a monster's
}
// what a landing shot is fired by
class @P@_Slug : Actor
{
	Default { Radius 1; Height 1; +NOINTERACTION +NOBLOCKMAP +NOGRAVITY +DONTSPLASH +NOTELEPORT +MISSILE }
	States { Spawn: TNT1 A -1; Stop; }
}

extend class @P@_Game
{
	const CLOSE = 16.0; const DOTS = 6.0;
	Array<@P@_Round> air, idle;      // in flight, and used up
	PlayerPawn taking;               // whose shot is being fired this moment (@P@_Gun.A_Shoot)
	int pellets;
	@P@_Gun from, gunWas;             // and out of which gun
	Actor slug;
	Vector3 gunAt; int gunTic; PlayerPawn gunOf; bool gunOk;
	transient TextureID tracer;
	const FOE_MOST = 128; int foeAir; // monsters' rounds in the air. Past this many a shot lands at once, as Doom's does

	override bool WorldHitscanPreFired(WorldEvent e)
	{
		if (e.Thing && !e.Thing.player) return FoeShot(e);
		if (!taking || e.Thing != taking || !e.AttackPuffType) return false;
		let p = taking; bool left = from && from.side;
		Vector3 eye = p.OverrideAttackPosDir ? (left ? p.OffhandPos : p.AttackPos) : p.pos + (0, 0, p.height * 0.5 - p.floorclip + p.AttackZOffset * p.player.crouchFactor);
		double ang = e.AttackAngle, pit = e.AttackPitch;
		if (p.OverrideAttackPosDir) { Vector3 w = left ? p.OffhandDir(p, ang, pit) : p.AttackDir(p, ang, pit); ang = w.x; pit = w.y; }
		// where the shot goes, and where the barrel is: the round leaves the barrel for that very place
		FLineTraceData t;
		p.LineTrace(ang, e.AttackDistance, pit, TRF_ABSPOSITION, eye.z, eye.x, eye.y, t);
		Vector3 d = Line(ang, pit), end = eye + d * t.Distance;
		if (gunTic != level.maptime || gunOf != p || gunWas != from)
		{
			let g = from ? from : @P@_Gun(p.player.ReadyWeapon); gunWas = from;
			gunTic = level.maptime; gunOf = p; gunOk = false;
			if (g)
			{
				gunAt = @P@_At.At(p, g.side, g.muzzleAt);
				Vector3 q = gunAt - eye;
				FLineTraceData m;                            // not through a wall
				gunOk = q.Length() < 1 || !p.LineTrace(VectorAngle(q.x, q.y), q.Length(), -asin(clamp(q.z / q.Length(), -1, 1)), TRF_ABSPOSITION | TRF_THRUACTORS, eye.z, eye.x, eye.y, m) || m.HitType == TRACE_HitNone;
			}
		}
		Vector3 go = end - gunAt;
		bool barrel = gunOk && go.Length() > CLOSE && (go dot d) > 0;
		let r = Fresh();
		r.at = barrel ? gunAt : eye;
		if (barrel) { d = go.Unit(); ang = VectorAngle(d.x, d.y); pit = -asin(clamp(d.z, -1, 1)); }
		r.dir = d; r.ang = ang; r.pit = pit; r.left = e.AttackDistance; r.gone = 0; r.lit = 0;
		r.dmg = e.Damage; r.kind = e.DamageType; r.puff = e.AttackPuffType; r.from = p;
		r.flags = e.AttackLineFlags & ~(LAF_ABSOFFSET | LAF_OVERRIDEZ | LAF_ISOFFHAND);
		r.tail = pellets > 1 ? 1 : 3;     // each is one more thing to draw, for each eye (the RSQ engine survey, 25_QUEST_COST)
		air.Push(r);
		return true;
	}
	@P@_Round Fresh()
	{
		@P@_Round r;
		if (idle.Size()) { r = idle[idle.Size() - 1]; idle.Pop(); } else r = new("@P@_Round");
		r.foe = false;
		return r;
	}
	// a monster is about to shoot: true, and it is a round that flies
	bool FoeShot(WorldEvent e)
	{
		let m = e.Thing;
		if (@P@_At.F("@p@_foe_bullets", 0) == 0 || !m.bIsMonster || foeAir >= FOE_MOST) return false;
		if (!e.AttackPuffType || e.Damage <= 0 || e.AttackDistance <= 128) return false;       // a bite, or only a look along the barrel
		// a shot from a set place is one of these landing, ours or another mod's: let it through
		if (e.AttackLineFlags & (LAF_ISMELEEATTACK | LAF_NOINTERACT | LAF_ABSPOSITION | LAF_ABSOFFSET)) return false;
		if (OthersFly()) return false;
		double ang = e.AttackAngle, pit = e.AttackPitch;         // the monster's own scatter is in these already
		// where the engine would have started it (P_LineAttack)
		Vector3 at = m.pos;
		at.z += (e.AttackLineFlags & LAF_OVERRIDEZ) ? e.AttackZ : m.height * 0.5 - m.floorclip + 8 + e.AttackZ;
		at.xy += (cos(ang), sin(ang)) * e.AttackOffsetForward + (sin(ang), -cos(ang)) * e.AttackOffsetSide;
		let r = Fresh();
		r.at = at; r.dir = Line(ang, pit); r.ang = ang; r.pit = pit; r.left = e.AttackDistance; r.gone = 0; r.lit = 0;
		r.dmg = e.Damage; r.kind = e.DamageType; r.puff = e.AttackPuffType; r.from = m; r.foe = true;
		r.flags = e.AttackLineFlags & ~LAF_OVERRIDEZ;
		r.tail = foeAir < 24 ? 3 : 1;
		foeAir++;
		air.Push(r);
		return true;
	}
	// one home for it: a mod of the RSQ series that already flies monsters' shots goes on doing it, and ours stands down
	bool OthersFly()
	{
		Name a = 'RSQGO_Manager', b = 'RSQBL_Handler', c = 'RSQSM_Shots';
		class<Object> opt = a, bal = b, slow = c;
		if (opt && @P@_At.F('rsqgo_rounds_hitscans', 0) != 0) return true;
		bool slows = slow && @P@_At.F('rsqsm_rounds', 0) != 0;
		if (slows)                                               // RSQ SlowMo does it only while the world is slowed
		{
			let s = ServiceIterator.Find("RSQSM_Service").Next();
			return s && s.GetInt("scale") < 1000;
		}
		return bal && @P@_At.F('rsqbl_on', 0) != 0 && @P@_At.F('rsqbl_rounds', 0) != 0;      // (RSQ Ballistics leaves it to SlowMo when that is there)
	}
	static Vector3 Line(double ang, double pit) { double c = cos(pit); return (c * cos(ang), c * sin(ang), -sin(pit)); }

	// every round, a tic on
	void Fly()
	{
		if (!air.Size()) return;
		double mine = clamp(@P@_At.F("@p@_bullet_speed", 80), 20, 900), theirs = clamp(@P@_At.F("@p@_foe_speed", 80), 20, 900);
		int keep = 0, n = air.Size();
		for (int i = 0; i < n; i++)
		{
			let r = air[i];
			if (r.foe && level.isFrozen()) { air[keep++] = r; continue; }
			double go = r.foe ? theirs : mine;
			bool done = !r.from || r.left <= 0;
			if (!done)
			{
				double step = min(go, r.left);
				FLineTraceData t;
				r.from.LineTrace(r.ang, step, r.pit, TRF_ABSPOSITION, r.at.z, r.at.x, r.at.y, t);
				if (t.HitType != TRACE_HitNone) { Land(r, t.Distance); done = true; }
				else
				{
					if (r.lit <= 0) Glow(r, go);
					r.at += r.dir * step; r.left -= step; r.gone += step; r.lit -= step;
				}
			}
			if (done) { if (r.foe) foeAir--; r.from = null; idle.Push(r); }
			else air[keep++] = r;
		}
		for (int i = n; i < air.Size(); i++) air[keep++] = air[i];      // shot while these were landing
		air.Resize(keep);
	}
	void Land(@P@_Round r, double far)
	{
		if (r.foe)
		{
			// the monster's own shot, from a little way back along the line: far enough that a shield or a fist sees it come, not so far
			// that it hits who crossed behind it. A monster cannot hit itself, and one that died since still gets its shot in
			double b = min(r.gone, 64);
			Vector3 s = r.at - r.dir * b;
			r.from.LineAttack(r.ang, r.left + b, r.pit, r.dmg, r.kind, r.puff, r.flags | LAF_ABSPOSITION, null, s.z, s.x, s.y);
			return;
		}
		if (!slug)
		{
			class<Actor> c = "@P@_Slug";
			slug = Actor.Spawn(c, r.at);
			if (!slug) return;
		}
		double back = max(-r.gone, far - CLOSE);             // the way behind it was clear
		Vector3 a = r.at + r.dir * back;
		// RSQ Ballistics knows a shot by who fires it: its own kind of shooter leaves holes, dust and rubble
		Actor by = slug;
		Name other = 'RSQBL_Shooter';
		class<Actor> k = other;
		if (k) { let s = Actor.Spawn(k, a); if (s) by = s; }
		by.SetOrigin(a, false);
		by.target = r.from; by.angle = r.ang; by.pitch = r.pit;
		bool was = r.from.bShootable, flies = by.bMissile;
		by.bMissile = true;                                  // or it could not set off a switch that is shot at
		r.from.bShootable = false;                           // nobody shoots himself in the foot
		by.LineAttack(r.ang, max(CLOSE, r.left - back), r.pit, r.dmg, r.kind, r.puff, r.flags | LAF_ABSPOSITION | LAF_TARGETISSOURCE, null, a.z, a.x, a.y);
		r.from.bShootable = was; by.bMissile = flies;
	}
	// the glow for as far as the way is clear now, made once. If what it was going to hit has moved, it is made again from there
	void Glow(@P@_Round r, double go)
	{
		FLineTraceData t;
		r.from.LineTrace(r.ang, r.left, r.pit, TRF_ABSPOSITION, r.at.z, r.at.x, r.at.y, t);
		r.lit = max(1, t.HitType == TRACE_HitNone ? r.left : t.Distance);
		if (!tracer.IsValid()) tracer = TexMan.CheckForTexture("graphics/@p@/tracer.png", TexMan.Type_Any);
		FSpawnParticleParams q;
		q.color1 = 0xFFFFFFFF; q.texture = tracer; q.style = STYLE_Add; q.flags = SPF_FULLBRIGHT;
		q.sizestep = 0; q.vel = r.dir * go; q.accel = (0, 0, 0); q.fadestep = 0;
		for (int i = 0; i < r.tail; i++)                     // the last one is its head
		{
			double on = i * DOTS;
			if (on >= r.lit) break;
			double k = double(i + 1) / r.tail;
			q.pos = r.at + r.dir * on;
			q.lifetime = int(ceil((r.lit - on) / go)) + 1;
			q.size = r.tail > 1 ? 2.4 + 3.6 * k : 5.5; q.startalpha = 0.25 + 0.65 * k;
			level.SpawnParticle(q);
		}
	}
}
