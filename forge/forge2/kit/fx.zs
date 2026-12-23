// WHAT A SHOT DOES TO THE AIR AND THE WALL. One setting, "Ballistics": 0 none (Doom's own), 1 low, 2 max.
// Everything drawn here is an engine particle with a picture on it (some of them flipbooks, by SPF_LOCAL_ANIM): nothing is spawned into the game, so a
// player who turns it up sees more and changes nothing for anyone else. The pictures and most of the sounds are the owner's: RS_CombatFX, RS_Ballistics.
extend class @P@_Game
{
	enum EPic { SG, SK, D1, D2, F1, F2, MU, F4, EC, LX, P6, P9, GB, GL, RD, SP, WI, STAR, STAR2 = STAR + 4, KB = STAR2 + 4, KT, KE, CH, CL = CH + 4, SL = CL + 4, GS = SL + 4, GW = GS + 4, DT, RG, PICS }
	enum EStuff { STONE, METAL, WOOD, GLASS, LIQUID, SLIME, LAVA, DIRT, BRICK, MARBLE, TILE, PIPE, TECH, SCREEN, LAMP, FLESH, SKY }
	const GOLD = 0xFFB050; const HOT = 0xFFE0A0; const BLUE = 0x60B0FF; const GREEN = 0x60FF50;
	int fx;                                                     // what this machine's player wants to see
	transient bool ready; transient TextureID pic[PICS];
	transient Array<int> known;                                 // what each texture is made of, once asked
	Array<@P@_Missile> flights; Array<@P@_Haze> hazes;
	transient Vector3 eye; transient double paint, ends[128]; transient int beat;        // how many times over the view is painted by what is in the air now, and what of it goes when
	int hitTic, hits, noise, spent;                             // this tic: how many rounds landed, how many of them were heard, how many particles

	void FxTick()
	{
		let me = players[consoleplayer].mo;
		fx = @FX@ && me ? clamp(@P@_At.Opt(me, "ballistics", 2), 0, 2) : 0;
		hits = 0; noise = 0; spent = 0;
		beat = (beat + 1) & 127; paint = max(0, paint - ends[beat]); ends[beat] = 0;
		if (me) eye = me.pos + (0, 0, 41);
		if (fx && !ready) Load();
		for (int i = hazes.Size() - 1; i >= 0; i--) if (--hazes[i].wait <= 0) { Smoke(hazes[i]); hazes.Delete(i); }
		for (int i = flights.Size() - 1; i >= 0; i--) if (!Follow(flights[i])) flights.Delete(i);
	}
	void Load()
	{
		static const String N[] = { "SG", "SK", "D1", "D2", "F1", "F2", "MU", "F4", "EC", "LX", "P6", "P9", "GB", "GL", "RD", "SP", "WI", "ST", "ST", "ST", "ST", "SU", "SU", "SU", "SU", "KB", "KT", "KE",
			"CH", "CH", "CH", "CH", "CL", "CL", "CL", "CL", "SL", "SL", "SL", "SL", "GS", "GS", "GS", "GS", "GW", "DT", "RG" };
		for (int i = 0, k = 0; i < PICS; i++)
		{
			k = i > 0 && N[i] == N[i - 1] ? k + 1 : 0;
			pic[i] = TexMan.CheckForTexture(String.Format("@S@X%s%02d", N[i], k), TexMan.Type_Any);
		}
		ready = true;
	}

	// ---- one particle. `wide` is how wide it is drawn, in map units
	const LIT = 1; const ADD = 2; const MOVIE = 4; const ROLLS = 8; const SURE = 16;                 // SURE: shown however full the air is
	void Puff(int what, Vector3 at, Vector3 vel, double wide, double grow, int life, double alpha, int how, Color c = 0xFFFFFF, Vector3 acc = (0, 0, 0), double fade = -1, double roll = -999, double spin = 0)
	{
		// Every see-through layer is painted again for each eye: that is what a headset pays for, not how many there are. So each is priced by how much of
		// the view it covers, and when the air is full the big slow ones are left out. A flash always shows. Under two dots wide, nothing does.
		double s = wide / (2 * max(8.0, (at - eye).Length()));
		if (s < 0.0007 || spent >= (fx > 1 ? 400 : 120)) return;
		s = min(1.0, s * s);
		if (s > 0.004 && life > 6 && !(how & SURE) && paint > (fx > 1 ? 2.5 : 0.7)) return;
		spent++; paint += s; ends[(beat + clamp(life, 1, 127)) & 127] += s;
		FSpawnParticleParams q;
		q.color1 = c; q.texture = pic[what];
		q.style = (how & ADD) ? STYLE_Add : STYLE_Translucent;
		q.flags = ((how & LIT) ? SPF_FULLBRIGHT : 0) | ((how & MOVIE) ? SPF_LOCAL_ANIM : 0) | SPF_ROLL;
		q.lifetime = max(1, (how & MOVIE) ? life - 2 : life); q.pos = at; q.vel = vel; q.accel = acc;
		q.size = wide * 1.54; q.sizestep = grow * 1.54;             // (hw_sprites.cpp draws one 0.65 of its size wide)
		q.startalpha = alpha; q.fadestep = fade;
		q.startroll = roll == -999 ? frandom[FX](0, 360) : roll; q.rollvel = spin;
		level.SpawnParticle(q);
	}
	static double Rnd(double a, double b) { return frandom[FX](a, b); }
	static Vector3 Any() { double a = frandom[FX](0, 360), z = frandom[FX](-1, 1), k = sqrt(1 - z * z); return (cos(a) * k, sin(a) * k, z); }
	// a direction within `wide` of another, thicker in the middle
	static Vector3 Near(Vector3 d, double wide) { Vector3 v = d + Any() * (wide * frandom[FX](0, 1)); double l = v.Length(); return l > 0.001 ? v / l : d; }

	void Sparks(Vector3 at, Vector3 d, int n, double wide, double fast, Color c = GOLD, double big = 1)
	{
		if (fx < 2) n = (n + 2) / 4;
		for (int i = 0; i < n; i++)
		{
			double v = fast * Rnd(0.15, 1) * Rnd(0.5, 1.2);
			Vector3 go = Near(d, wide) * v;
			Puff(random[FX](0, 3) ? KE : DT, at, go, Rnd(0.5, 1.5) * big, -0.02, random[FX](7, 24), 1, LIT | ADD, random[FX](0, 4) ? c : Color(255, 255, 255), (-go.x * 0.03, -go.y * 0.03, -0.32 - go.z * 0.02), 0.03);
		}
	}
	void Chips(int what, Vector3 at, Vector3 n, int many, double fast, double wide, Color c)
	{
		if (fx < 2) many = (many + 1) / 4;
		for (int i = 0; i < many; i++) Puff(what + random[FX](0, 3), at + Any(), Near(n, 0.9) * (fast * Rnd(0.3, 1.1)) + (0, 0, Rnd(0, 1.2)), wide * Rnd(0.5, 1.5), 0, random[FX](16, 34), 1, 0, c, (0, 0, -0.42), 0.0, -999, Rnd(-28, 28));
	}
	void Dust(Vector3 at, Vector3 n, int many, double wide, Color c, double alpha = 0.55)
	{
		if (fx < 2) many = (many + 2) / 3;
		for (int i = 0; i < many; i++)
		{
			Vector3 go = Near(n, 0.7) * Rnd(0.4, 1.9);
			Puff(random[FX](0, 1) ? D1 : D2, at + n * Rnd(1, 4), go, wide * Rnd(0.7, 1.3), wide * 0.045, 36, alpha * Rnd(0.7, 1), MOVIE, c, go * -0.03 + (0, 0, 0.01), 0, -999, Rnd(-1.5, 1.5));
		}
	}
	void Arcs(Vector3 at, int many, double wide, Color c, double far = 0, Vector3 vel = (0, 0, 0))
	{
		if (fx < 2) many = (many + 1) / 2;
		for (int i = 0; i < many; i++) Puff(EC, at + Any() * far, vel, wide * Rnd(0.6, 1.4), 0, 8, 1, LIT | ADD | MOVIE, c, (0, 0, 0), 0);
	}

	// ---- smoke is laid two tics after the flash, so the flash never lights it up into a white wall in front of the gun
	void Later(Vector3 at, Vector3 fw, Vector3 vel, int n, double wide, double alpha, Color c = 0xB8B4AE)
	{
		if (hazes.Size() > 60) return;
		let h = new("@P@_Haze");
		h.wait = 3; h.at = at; h.fw = fw; h.vel = vel; h.n = n; h.wide = wide; h.alpha = alpha; h.c = c;
		hazes.Push(h);
	}
	void Smoke(@P@_Haze h)
	{
		if (h.black) { Puff(SK, h.at, h.vel * 0.9 + (0, 0, Rnd(0.7, 1.7)), h.wide * Rnd(0.6, 1.2), h.wide * 0.012, 60, h.alpha * Rnd(0.7, 1), MOVIE, h.c, h.vel * -0.02, 0, -999, Rnd(-1.5, 1.5)); return; }
		for (int i = 0; i < h.n; i++)
		{
			double on = Rnd(0, 1);
			Vector3 go = h.vel * 0.5 + h.fw * (Rnd(0.2, 2.4) * (0.4 + on)) + (Rnd(-0.25, 0.25), Rnd(-0.25, 0.25), Rnd(0.05, 0.4));
			bool wisp = random[FX](0, 2) == 0;
			Puff(wisp ? SG : random[FX](0, 1) ? D1 : D2, h.at + h.fw * (on * 10) + Any() * 1.5, go, h.wide * Rnd(0.7, 1.2), h.wide * Rnd(0.03, 0.06), wisp ? 48 : 36, h.alpha * Rnd(0.6, 1), MOVIE, h.c, (-go.x * 0.045, -go.y * 0.045, 0.012), 0, -999, Rnd(-2, 2));
		}
	}

	// ---- A SHOT. `kind`: 0 pistol 1 shotgun 2 super shotgun 3 chaingun 4 rocket 5 plasma 6 bfg
	void Shot(PlayerPawn p, @P@_Gun g)
	{
		if (g.fQuiet > 0.4) return;                          // a silencer eats it
		if (!fx || p.player != players[consoleplayer] && (p.pos - players[consoleplayer].mo.pos).Length() > 1600) return;
		static const double POWER[] = { 0.7, 2.0, 3.2, 1.15, 2.6, 1.2, 4.0 };
		int k = g.boom;
		double w = POWER[k] * (random[FX](0, 9) == 0 ? 1.45 : Rnd(0.85, 1.15)), s = sqrt(w);       // no two the same, and now and then a big one
		Vector3 fw = @P@_At.Way(p, g.side, (1, 0, 0)), lf = @P@_At.Way(p, g.side, (0, 1, 0)), up = @P@_At.Way(p, g.side, (0, 0, 1));
		fw.z /= @P@_At.PS(); lf.z /= @P@_At.PS(); up.z /= @P@_At.PS();
		Vector3 m = @P@_At.At(p, g.side, g.Nose()), v = p.vel;
		bool lots = fx > 1;
		if (k == 5)
		{
			Puff(GW, m + fw * 3, v, 30 * s, 2, 4, 0.5, LIT | ADD, BLUE);
			Puff(P9, m + fw * 3, v + fw, 10 * s, 0.4, 8, 0.9, LIT | ADD | MOVIE);
			if (lots) { Puff(LX, m + fw * 4, v + fw * 2, 13 * s, 0.6, 6, 0.8, LIT | ADD | MOVIE); Arcs(m + fw * 2, 1, 9, 0xFFFFFF, 2); }
			Sparks(m, fw, 9, 0.9, 5, BLUE, 0.8);
			Later(m, fw, v, lots ? 1 : 0, 5, 0.16, 0xA8C0E0);
			return;
		}
		if (k == 6)
		{
			Puff(GW, m, v, 52, 4, 4, 0.55, LIT | ADD, GREEN);
			Puff(GB, m + fw * 14, v + fw * 5, 30, 1, 14, 1, LIT | ADD | MOVIE | SURE, 0xFFFFFF, (0, 0, 0), 0, 0);
			Puff(GL, m + fw * 8, v + fw * 3, 24, 1.5, 12, 0.9, LIT | ADD | MOVIE);
			Puff(RG, m + fw * 6, v + fw * 2, 8, 10, 7, 0.6, LIT | ADD, GREEN);
			Arcs(m + fw * 4, 8, 26, GREEN, 12);
			Sparks(m, fw, 60, 1.2, 11, GREEN, 1.5);
			Later(m, fw, v, lots ? 9 : 2, 16, 0.3, 0x9FC49A);
			return;
		}
		// powder
		Puff(GW, m + fw * 5, v, 34 * s, 3, 3, lots ? 0.55 : 0.35, LIT | ADD, GOLD);
		Puff(STAR + random[FX](0, 7), m + fw * 3, v + fw, 9 * s, 0.6, 2, 1, LIT | ADD);
		if (lots)
		{
			Puff(KB, m + fw * 5, v + fw * 2, 17 * s, 2.5, 3, 0.9, LIT | ADD);
			Puff(KT, m + fw * 2, v, 22 * s, 1, 2, 0.8, LIT | ADD);
			if (w > 1.7)
			{
				for (int i = 0; i < int(w * 1.6); i++) Puff(F4, m + fw * (3 + i * 5), v + fw * Rnd(2, 5), (9 + i * 2.2) * Rnd(0.8, 1.2), 0.7, 8, 0.95, LIT | ADD | MOVIE);     // the ball of fire
				for (int i = -1; i < 2; i += 2) Puff(STAR + random[FX](0, 7), m + lf * (i * 3), v + lf * (i * 2), 8 * s, 0.5, 2, 0.8, LIT | ADD);
				Puff(RG, m + fw * 4, v + fw * 3, 5, 9, 5, 0.25, LIT | ADD, HOT);
			}
			Puff(SP, m + fw * 6, v + fw * 3, 20 * s, 2, 7, 0.9, LIT | ADD | MOVIE);
		}
		Sparks(m, fw, int(Rnd(9, 17) * w), k == 3 ? 0.55 : 0.8, 7 + 2.5 * w, GOLD, 0.9 + 0.15 * w);
		Later(m, fw, v, lots ? k == 3 ? 1 : int(1.5 + w * 1.7) : 1, 5 + 2.4 * w, k == 3 ? 0.17 : 0.27);
		if (k == 4) { Later(m - fw * 90, -fw, v, lots ? 8 : 2, 14, 0.35); if (lots) Puff(F2, m - fw * 88, v - fw * 4, 26, 1, 14, 0.8, LIT | ADD | MOVIE); }    // and out of the back of the tube
		if (lots && level.maptime - g.echoed > (k == 3 ? 12 : 3))
		{
			static const String TAIL[] = { "pistol", "shotgun", "super", "chaingun", "rocket" };
			g.echoed = level.maptime;
			bool open = p.CurSector.GetTexture(Sector.ceiling) == skyflatnum;
			p.A_StartSound(String.Format("@p@/fx/tail/%s_%s", TAIL[k], open ? "ext" : "int"), CHAN_AUTO, CHANF_OVERLAP, 0.8);
		}
	}
	// the BFG filling: light and lightning pulled in to its mouth
	void Fill(PlayerPawn p, @P@_Gun g, double full)
	{
		if (!fx) return;
		Vector3 m = @P@_At.At(p, g.side, g.muzzleAt), v = p.vel;
		Puff(GW, m, v, 12 + 46 * full * full, 0, 2, 0.25 + 0.4 * full, LIT | ADD, GREEN);
		if (fx < 2) return;
		for (int i = 0; i < 2 + int(full * 7); i++) { Vector3 a = Any() * Rnd(14, 34); Puff(DT, m + a, v - a * 0.11, Rnd(0.7, 1.9), -0.05, 9, 0.9, LIT | ADD, GREEN, (0, 0, 0), -0.02); }
		if (random[FX](0, 100) < 18 + 70 * full) Arcs(m, 1 + int(full * 2), 9 + 18 * full, GREEN, 3 + 6 * full);
		if (full > 0.5 && level.maptime % 4 == 0) Puff(P9, m, v, 14 + 20 * full, 0, 8, 0.7, LIT | ADD | MOVIE, GREEN);
	}

	// what a warm barrel breathes out
	void Wisp(Vector3 m, int left)
	{
		if (left % (fx > 1 ? 3 : 7)) return;
		Puff(random[FX](0, 2) ? SG : D2, m, (Rnd(-0.08, 0.08), Rnd(-0.08, 0.08), Rnd(0.3, 0.55)), 2.2, 0.12, 40, 0.3 * min(1.0, left / 70.0), MOVIE, 0xC8C4BE, (0, 0, 0.004), 0, -999, Rnd(-2, 2));
	}
	// a saw on something: a rooster tail off a wall, and out of a body what comes out of a body
	void Grind(Vector3 at, Vector3 way) { if (!fx) return; Sparks(at, way, random[FX](16, 34), 0.7, 9, HOT, 1.2); if (fx > 1) Puff(KB, at, (0, 0, 0), 13 * Rnd(0.7, 1.3), 1, 3, 0.9, LIT | ADD); Puff(GW, at, (0, 0, 0), 20, 0, 3, 0.4, LIT | ADD, GOLD); }

	// ---- WHERE IT LANDS
	override void WorldHitscanFired(WorldEvent e)
	{
		if (!fx || !ready || !e.Thing) return;
		Vector3 d = e.DamagePosition - e.AttackPos;
		double far = d.Length();
		let me = players[consoleplayer].mo;
		if (far < 1 || !me || (e.DamagePosition - me.pos).Length() > 3000) return;
		d /= far;
		FLineTraceData t;
		e.Thing.LineTrace(VectorAngle(d.x, d.y), far + 24, -asin(clamp(d.z, -1, 1)), TRF_ABSPOSITION | TRF_THRUHITSCAN, e.AttackPos.z, e.AttackPos.x, e.AttackPos.y, t);
		if (t.HitType == TRACE_HitNone || t.HitType == TRACE_HasHitSky) return;
		hits++;
		double k = hits <= 3 ? 1 : hits <= 8 ? 0.55 : 0.3;            // a blast of twenty pellets is one big hit, not twenty
		if (t.HitType == TRACE_HitActor)
		{
			if (t.HitActor && !t.HitActor.bNoBlood && !t.HitActor.bDormant) Bleed(t.HitActor, t.HitLocation, d, k);
			else if (t.HitActor) { Sparks(t.HitLocation, -d, int(14 * k), 0.9, 6); Dust(t.HitLocation, -d, 1, 7, 0x908880); Hear(e, "hit/metal"); }
			return;
		}
		Vector3 n = (0, 0, t.HitType == TRACE_HitCeiling ? -1 : 1);
		if (t.HitType == TRACE_HitWall && t.HitLine)
		{
			double l = max(0.001, t.HitLine.delta.Length());
			n = (t.HitLine.delta.y / l, -t.HitLine.delta.x / l, 0);
			if ((n dot d) > 0) n = -n;
		}
		Struck(e, t.HitLocation + n * 0.5, n, d, StuffOf(t.HitTexture, t.HitType == TRACE_HitWall), k);
	}
	void Hear(WorldEvent e, String what, double vol = 1)
	{
		if (noise >= (fx > 1 ? 3 : 1)) return;
		noise++;
		Actor by = e.Inflictor ? e.Inflictor : e.Thing;
		if (by) by.A_StartSound("@p@/fx/" .. what, CHAN_AUTO, CHANF_OVERLAP, vol, ATTN_NORM);
	}
	void Struck(WorldEvent e, Vector3 at, Vector3 n, Vector3 d, int stuff, double k)
	{
		bool lots = fx > 1;
		Vector3 off = d - n * (2 * (d dot n));                       // the way it would bounce
		Vector3 away = n * 0.7 + off * 0.5;
		away = away.Unit();
		if (stuff != LIQUID && stuff != SLIME && stuff != FLESH)
		{
			Puff(GW, at + n * 2, (0, 0, 0), 15 * Rnd(0.7, 1.3), 1, 3, 0.55 * k + 0.1, LIT | ADD, HOT);
			if (lots) Puff(SP, at + n * 2, n, 14 * Rnd(0.6, 1.4), 1.5, 7, 0.9, LIT | ADD | MOVIE);
		}
		switch (stuff)
		{
		case METAL: case PIPE:
			Sparks(at, away, int(Rnd(16, 32) * k), 0.9, 9, HOT, 1.1);
			if (lots) Puff(KB, at + n * 2, n, 12 * Rnd(0.7, 1.4), 1.5, 3, 0.9, LIT | ADD);
			Dust(at, n, 1, 6, 0x807C78, 0.3);
			if (stuff == PIPE && lots) for (int i = 0; i < 5; i++) Puff(D1, at, n * Rnd(1.5, 3.5) + Any() * 0.3, 4, 0.5, 36, 0.4, MOVIE, 0xE8EEF2, (0, 0, 0.05), 0);     // it was holding steam
			Hear(e, "hit/metal");
			break;
		case TECH: case SCREEN: case LAMP:
			Sparks(at, away, int(Rnd(14, 26) * k), 1.1, 7, random[FX](0, 1) ? BLUE : GOLD);
			Arcs(at + n * 3, lots ? 3 : 1, 11, 0xFFFFFF, 3);
			if (stuff != TECH) Chips(GS, at, n, int(9 * k), 4, 1.6, 0xD0E4F0);
			if (lots && random[FX](0, 2) == 0) Puff(LX, at + n * 3, n * 0.3, 22, 0.5, 20, 0.8, LIT | ADD | MOVIE);
			Dust(at, n, 2, 7, 0x605C58, 0.45);
			Hear(e, stuff == TECH || random[FX](0, 1) ? "hit/electric" : "hit/glass");
			break;
		case GLASS:
			Chips(GS, at, n, int(14 * k), 5, 1.8, 0xDDEEF8); Sparks(at, away, 4, 1, 5, 0xFFFFFF); Hear(e, "hit/glass");
			break;
		case WOOD:
			Chips(SL, at, n, int(Rnd(8, 15) * k), 4.5, 2.4, 0xB08050); Dust(at, n, int(4 * k + 1), 11, 0xB09468); Sparks(at, away, int(4 * k), 1, 5);
			Hear(e, "hit/wood");
			break;
		case LIQUID: case SLIME:
		{
			Color c = stuff == SLIME ? 0x70A830 : 0xC0D4E4;
			for (int i = 0; i < int((lots ? 18 : 5) * k); i++) Puff(DT, at, Near((0, 0, 1), 0.6) * Rnd(1.5, 5.5), Rnd(0.6, 1.6), 0, random[FX](12, 26), 0.7, 0, c, (0, 0, -0.35), 0);
			Dust(at, (0, 0, 1), 2, 9, c, 0.35);
			break;
		}
		case LAVA:
			Sparks(at, (0, 0, 1), int(26 * k), 0.8, 7, 0xFF7020, 1.8); if (lots) Puff(F2, at + (0, 0, 5), (0, 0, 0.5), 20, 0.4, 32, 0.8, LIT | ADD | MOVIE);
			break;
		case FLESH:
			Dust(at, n, int(3 * k + 1), 9, 0x902018, 0.7); Drops(at, n, int(14 * k), 0x981010);
			break;
		case DIRT:
			Chips(CL, at, n, int(Rnd(7, 13) * k), 4, 1.7, 0x7A5C40); Dust(at, n, int(5 * k + 1), 13, 0x9A7C5C, 0.6); Sparks(at, away, int(3 * k), 1, 4); Hear(e, "hit/stone", 0.8);
			break;
		default:
		{
			Color c = stuff == BRICK ? 0xA06A50 : stuff == MARBLE ? 0xB4B8A8 : stuff == TILE ? 0xC0BCB4 : 0xA8A296;
			Chips(CH, at, n, int(Rnd(8, 17) * k), 5.5, 1.8, c); Dust(at, n, int(5 * k + 1), 13, c, 0.6); Sparks(at, away, int(Rnd(5, 12) * k), 1, 7);
			Hear(e, "hit/stone");
		}
		}
		if (stuff < LIQUID && noise < 4 && random[FX](0, 100) < (stuff == METAL ? 34 : 16) && lots && (d dot n) > -0.75)     // a glancing round goes on, whining
		{
			noise++;
			Puff(DT, at, off * 26, 1.6, 0, 7, 1, LIT | ADD, HOT);
			if (e.Inflictor) e.Inflictor.A_StartSound("@p@/fx/whine", CHAN_AUTO, CHANF_OVERLAP, 0.8, ATTN_NORM);
		}
	}
	void Drops(Vector3 at, Vector3 d, int n, Color c)
	{
		if (fx < 2) n /= 4;
		for (int i = 0; i < n; i++) Puff(DT, at, Near(d, 0.8) * Rnd(1, 5.5), Rnd(0.6, 1.9), 0, random[FX](12, 28), 0.95, 0, c, (0, 0, -0.38), 0);
	}
	void Bleed(Actor a, Vector3 at, Vector3 d, double k)
	{
		Color c = a.BloodColor;
		int r = c.r, g = c.g, b = c.b;
		if (r + g + b == 0) { r = 150; g = 12; b = 8; }
		Color wet = Color(r, g, b), mist = Color(min(255, r + 20), min(255, g + 12), min(255, b + 12));
		Dust(at, -d * 0.6 + (0, 0, 0.3), int(2 * k + 1), 8, mist, 0.65);
		if (fx > 1) Dust(at + d * min(a.radius, 20), d, int(3 * k), 11, mist, 0.6);             // out of the far side
		Drops(at, -d + (0, 0, 0.4), int(16 * k), wet);
	}

	// ---- WHAT FLIES: rockets, plasma, the ball. Followed by their place, so another mod's own rocket gets it too
	override void WorldThingSpawned(WorldEvent e)
	{
		let a = e.Thing;
		if (!@FX@ || !a) return;
		int kind = a is "Rocket" ? 4 : a is "PlasmaBall" && !(a is "BFGBall") ? 5 : a is "BFGBall" ? 6 : a is "BFGExtra" ? 7 : -1;
		if (kind < 0) return;
		if (kind < 7) for (int i = 0; i < (kind == 6 ? 3 : 1); i++) @P@_Glow.Under(a, kind, i);     // the same on every machine in a game, seen or not
		if (!fx) return;
		if (kind == 7) { Puff(GL, a.pos + (0, 0, 8), (0, 0, 0.5), 50, 2, 12, 1, LIT | ADD | MOVIE); Puff(GW, a.pos, (0, 0, 0), 80, 4, 6, 0.6, LIT | ADD, GREEN); Arcs(a.pos, 3, 30, GREEN, 14); Sparks(a.pos, (0, 0, 1), 20, 1.6, 8, GREEN, 1.4); return; }
		if (flights.Size() > 80) return;
		let f = new("@P@_Missile");
		f.a = a; f.was = a.pos; f.kind = kind; f.go = a.vel;
		flights.Push(f);
	}
	bool Follow(@P@_Missile f)
	{
		let a = f.a;
		if (!a) return false;                                       // gone into the sky
		if (!a.bMissile) { if (fx) Blast(f.kind, a, f.go); return false; }
		Vector3 d = a.pos - f.was, mid = (0, 0, a.height * 0.5);
		double l = d.Length();
		if (l > 0.1 && fx)
		{
			bool lots = fx > 1;
			int n = clamp(int(l / (f.kind == 4 ? lots ? 4 : 10 : lots ? f.kind == 6 ? 18 : 14 : 28)), 1, 6);
			for (int i = 0; i < n; i++)
			{
				Vector3 q = f.was + mid + d * ((i + Rnd(0, 1)) / n);
				if (f.kind == 4)
				{
					bool wisp = random[FX](0, 1);
					Puff(wisp ? SG : D1, q, Any() * 0.25 + (0, 0, 0.12), 7, 0.34, wisp ? 48 : 36, 0.42, MOVIE, 0xA8A29A, (0, 0, 0.004), 0, -999, Rnd(-3, 3));
					if (lots) { Puff(KE, q, d * 0.1 + Any() * 0.4, 6, -0.5, 7, 0.9, LIT | ADD); if (random[FX](0, 2) == 0) Puff(DT, q, Any() * 1.2, 0.9, 0, 18, 1, LIT | ADD, GOLD, (0, 0, -0.12), 0.05); }
				}
				else if (f.kind == 5) { Puff(GW, q, (0, 0, 0), 12, -1.0, 8, 0.5, LIT | ADD, BLUE); if (lots && random[FX](0, 3) == 0) Puff(DT, q, Any(), 0.9, 0, 12, 1, LIT | ADD, BLUE); }
				else { Puff(GW, q, (0, 0, 0), 34 * clamp((q - eye).Length() / 200, 0.3, 1), -1, 12, 0.4, LIT | ADD, GREEN); if (lots) { Puff(DT, q + Any() * 9, Any() * 1.4, Rnd(1, 2.4), -0.05, 22, 1, LIT | ADD, GREEN, (0, 0, -0.03), 0.04); if (random[FX](0, 1)) Puff(EC, q + Any() * 8, d * 0.2, Rnd(18, 34), 0, 8, 1, LIT | ADD | MOVIE, GREEN); } }
			}
		}
		if (fx && f.kind > 4)
		{
			Vector3 q = a.pos + mid;
			double pulse = (1 + 0.14 * sin(level.maptime * 47)) * clamp((q - eye).Length() / 260, 0.2, 1);     // it does not blind you on its way out of the gun
			if (f.kind == 5) Puff(GW, q, a.vel, 30 * pulse, 0, 2, 0.45, LIT | ADD, BLUE);
			else
			{
				Puff(GW, q, a.vel, 120 * pulse, 0, 2, 0.5, LIT | ADD, GREEN); Puff(KB, q, a.vel, 40 * pulse, 0, 2, 0.75, LIT | ADD, 0xD0FFC0);
				if (fx > 1)
				{
					Puff(LX, q + Any() * 5, a.vel, 52 * Rnd(0.8, 1.2), 0, 4, 0.8, LIT | ADD | MOVIE, GREEN); Arcs(q, 1, 46, GREEN, 9, a.vel);
					if (level.maptime % 3 == 0) Lick(a, q);
				}
			}
		}
		f.was = a.pos; if (a.vel.Length() > 1) f.go = a.vel;
		return true;
	}
	// lightning from the ball to whatever is near it
	void Lick(Actor a, Vector3 q)
	{
		FLineTraceData t;
		if (!a.LineTrace(Rnd(0, 360), 170, Rnd(-35, 60), TRF_THRUACTORS, a.height * 0.5, 0, 0, t) || t.HitType == TRACE_HasHitSky) return;
		Vector3 to = t.HitLocation - q, was = q;
		int n = clamp(int(to.Length() / 7), 3, 24);
		Vector3 off = Any() * 9;
		for (int i = 1; i <= n; i++)
		{
			double k = double(i) / n;
			if (i % 4 == 0) off = Any() * 9;
			Puff(DT, q + to * k + off * (sin(k * 180) * Rnd(0.7, 1)), (0, 0, 0), Rnd(1.6, 2.6), -0.2, 5, 1, LIT | ADD, i % 3 ? GREEN : 0xE0FFD0);
		}
		Puff(GW, t.HitLocation, (0, 0, 0), 26, 0, 5, 0.7, LIT | ADD, GREEN); Sparks(t.HitLocation, -to / max(1, to.Length()), 7, 1, 5, GREEN, 1.1);
	}
	// the black smoke comes out of the fire as it dies, a few at a time, and rolls up
	void After(Vector3 at, Vector3 see, int n, double wide, Color c, int from)
	{
		for (int i = 0; i < n; i++)
		{
			let h = new("@P@_Haze");
			h.wait = from + i; h.at = at + see * 0.7 + Any() * (wide * 0.5) + (0, 0, i * 2.5); h.fw = (0, 0, 1); h.vel = Any(); h.n = 1; h.wide = wide; h.alpha = 0.55; h.c = c; h.black = true;
			hazes.Push(h);
		}
	}
	void Feel(Vector3 at, double hard)
	{
		let me = players[consoleplayer].mo;
		double far = (at - me.pos).Length();
		if (far > 900) return;
		double a = clamp(hard * (1 - far / 900), 0, 1);
		@P@_At.Buzz(me, 0, a, 10); @P@_At.Buzz(me, 1, a, 10);
	}
	void Blast(int kind, Actor a, Vector3 go)
	{
		bool lots = fx > 1;
		Vector3 d = go.Length() > 0 ? -go.Unit() : (0, 0, 1), at = a.pos + (0, 0, a.height * 0.5) + d * 6;
		double ground = a.floorz;
		if (kind == 5)
		{
			Puff(GW, at, (0, 0, 0), 52, 3, 5, 0.6, LIT | ADD, BLUE);
			Puff(P6, at, d * 0.4, 24, 0.5, 24, 0.85, LIT | ADD | MOVIE); Puff(LX, at, d * 0.3, 30, 0.8, 20, 0.9, LIT | ADD | MOVIE);
			Arcs(at, lots ? 3 : 1, 18, 0xFFFFFF, 8); Sparks(at, d, 26, 1.3, 8, BLUE, 1.1); Dust(at, d, lots ? 2 : 0, 9, 0x8898B0, 0.35);
			a.A_StartSound("@p@/fx/plasma/hit", CHAN_AUTO, CHANF_OVERLAP, 0.75);
			return;
		}
		// the big pictures stand a little nearer to you than the blast, so a wall does not cut them in half
		Vector3 see = players[consoleplayer].mo.pos + (0, 0, 40) - at;
		double off = see.Length();
		see = off > 1 ? see * (min(46, off * 0.35) / off) : (0, 0, 0);
		Vector3 f = at + see;
		if (kind == 6)
		{
			Puff(GW, f, (0, 0, 0), 330, 14, 6, 0.7, LIT | ADD, GREEN); Puff(GB, f, (0, 0, 0), 290, 6, 14, 1, LIT | ADD | MOVIE | SURE, 0xFFFFFF, (0, 0, 0), 0, 0);
			for (int i = 0; i < (lots ? 5 : 2); i++) Puff(GL, f + Any() * 60, Any() * 2, Rnd(60, 120), 3, 12, 1, LIT | ADD | MOVIE);
			Puff(RG, f, (0, 0, 0), 30, 32, 11, 0.7, LIT | ADD, GREEN);
			Arcs(f, 14, 84, GREEN, 90); Sparks(at, d, 90, 2, 18, GREEN, 2.2);
			After(at, see, lots ? 6 : 1, 64, 0x88B088, 10);
			a.A_StartSound("@p@/fx/bfg/boom", CHAN_AUTO, CHANF_OVERLAP, 1, 0.5);
			if (lots) a.A_StartSound("@p@/fx/roll", CHAN_AUTO, CHANF_OVERLAP, 0.8, 0.4);
			Feel(at, 1.2);
			return;
		}
		// A ROCKET. A hard white crack, a ball of fire no bigger than the room it kills in, a little black smoke. Gone in a second
		Puff(GW, f, (0, 0, 0), 150, 9, 4, 0.75, LIT | ADD, HOT); Puff(KT, f, (0, 0, 0), 90, 7, 3, 1, LIT | ADD); Puff(KB, f, (0, 0, 0), 54, 10, 4, 1, LIT | ADD);
		for (int i = 0; i < (lots ? 6 : 2); i++) { Vector3 o = Any(); Puff(random[FX](0, 2) ? F2 : F1, f + o * Rnd(5, 23), o * Rnd(0.4, 1.8) + d * 0.6, Rnd(42, 70), 0.7, random[FX](15, 22), 0.9, LIT | ADD | MOVIE, 0xFFFFFF, o * -0.05, 0); }
		if (lots) Puff(F4, f, (0, 0, 0), 76, 3, 8, 1, LIT | ADD | MOVIE);
		Sparks(at, d, 44, 1.5, 14, GOLD, 2.1);
		Chips(CH, at, d, 12, 8, 2.8, 0x8C857A);
		After(at, see, lots ? 5 : 1, 40, 0xA8A098, 6);
		if (lots)
		{
			for (int i = 0; i < 5; i++) Puff(KE, at, Any() * Rnd(3, 7) + (0, 0, 2), Rnd(2, 4), -0.05, random[FX](18, 32), 1, LIT | ADD, 0xFFFFFF, (0, 0, -0.24), 0.02);         // a few burning lumps
			if (at.z - ground < 72) for (int i = 0; i < 7; i++) { double o = i * 51.4 + Rnd(-14, 14); Puff(D1, (at.xy, ground + 6), (cos(o), sin(o), 0.08) * Rnd(3, 5.5), 15, 0.8, 26, 0.35, MOVIE, 0xA89C8C, (cos(o), sin(o), 0) * -0.14, 0); }      // it blows the dust off the floor
		}
		a.A_StartSound("@p@/fx/boom", CHAN_AUTO, CHANF_OVERLAP, 1, 0.6);
		if (lots) a.A_StartSound("@p@/fx/roll", CHAN_AUTO, CHANF_OVERLAP, 0.55, 0.45);
		Feel(at, 0.8);
	}

	// ---- WHAT IT IS MADE OF, by the texture's name (RS_Ballistics' own list, SURFACES.txt; a later line wins)
	int StuffOf(TextureID t, bool wall)
	{
		int i = int(t);
		if (i <= 0) return STONE;
		while (known.Size() <= i) known.Push(-1);
		if (known[i] < 0) known[i] = Ask(TexMan.GetName(t));
		return known[i];
	}
	static int Ask(String n)
	{
		static const String LIKE[] = {
			"METAL*,SUPPORT*,SW1MET*,SW2MET*,DOOR*,BIGDOOR?,EXITDOOR,PLAT1,SILVER*,SHAWN*,TEK*,COMP*,SPACEW*,PIPE*,*GRATE*,FLAT23,STEP1,STEP2,STARG*,STARTAN*",
			"WOOD*,BIGDOOR5,BIGDOOR6,BIGDOOR7,PANEL*,CRATE*,CRATINY,CRATELIT,CRATWIDE,FLAT5_1,FLAT5_2,CRATOP*", "*GLASS*,LITE*", "SFALL*,BFALL*,FWATER*,BLOOD*", "NUKAGE*,SLIME0*", "FIRELAV*,FIREMAG*,LAVA*", "ASHWALL*,ROCK*,SP_ROCK*,GRASS*,RROCK*,FLAT10,MFLR8*",
			"BRICK*,BIGBRIK*,BRNBIG*,BRNSMAL*,BRNPOIS*,ZZWOLF*,SW?BRIK,FLAT8,RROCK14", "MARBLE*,MARB*,GST*,SW?MARB,SW?GSTON,SW?GARG,SW?LION,SW?SATYR,DEM1_*,FLOOR7_2,GATE1,GATE2,GATE3", "FLAT20,FLAT5,FLOOR5_*,FLAT9,FLAT18",
			"PIPE1,PIPE2,PIPE4,PIPE6,PIPES,PIPEWAL*,BROWNPIP,SW?PIPE", "COMP2,COMPBLUE,COMPOHSO,COMPSPAN,COMPTILE,TEKWALL*,TEKGREN*,TEKBRON*,SPACEW*,MIDSPACE,SW?BRCOM,SW?COMM,SW?COMP,SW?TEK,SW?BLUE,COMP01",
			"COMPSTA1,COMPSTA2,COMPTALL,COMPUTE*,COMPWERD,PLANET1,EXITSIGN,SW?EXIT,CONS1_1,CONS1_5,CONS1_7", "LITE2,LITE3,LITE4,LITE5,LITE96,LITEBLU*,LITEMET,LITERED,LITESTON,TEKLITE,TEKLITE2,BRICKLIT,TLITE6_?,FLOOR1_7,FLAT2,FLAT17,FLAT22,CEIL1_2,CEIL1_3,CEIL3_4,CEIL3_6,GRNLITE1", "SKIN*,SK_*,SP_FACE*,SKSNAK*,SKSPINE*,SFLR6_*" };
		for (int k = 14; k >= 0; k--)
		{
			Array<String> w;
			LIKE[k].Split(w, ",");
			for (int j = 0; j < w.Size(); j++) if (Like(n, w[j])) return k + 1;
		}
		return STONE;
	}
	static bool Like(String n, String w)
	{
		int a = w.Length(), l = n.Length();
		if (w.Left(1) == "*") { String s = w.Mid(1, a - (w.Mid(a - 1) == "*" ? 2 : 1)); return n.IndexOf(s) >= 0; }
		bool more = w.Mid(a - 1) == "*";
		if (more) a--;
		if (more ? l < a : l != a) return false;
		for (int i = 0; i < a; i++) { int c = w.ByteAt(i); if (c != 63 && c != n.ByteAt(i)) return false; }
		return true;
	}
}
class @P@_Haze { bool black; int wait, n; Vector3 at, fw, vel; double wide, alpha; Color c; }
class @P@_Missile { Actor a; Vector3 was, go; int kind; }

// THE LIGHT IT THROWS on the floor under it, and from the ball on the walls it passes: a soft picture lying on them, so it is there with the engine's own
// lights off. With those on, it carries a real one as well. When the thing lands this is the flash of it.
class @P@_Glow : Actor
{
	Actor of; int kind, way, left;
	Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY +BRIGHT +DONTSPLASH +NOTONAUTOMAP RenderStyle "AddShaded"; Alpha 0; }
	static void Under(Actor a, int kind, int way)
	{
		let g = @P@_Glow(Spawn("@P@_Glow", a.pos, NO_REPLACE));
		if (!g) return;
		g.of = a; g.kind = kind; g.way = way; g.left = kind == 6 ? 12 : kind == 5 ? 4 : 7;
		Color c = kind == 4 ? 0xFF9030 : kind == 5 ? 0x4090FF : 0x40FF40;
		g.SetShade(c);
		if (way) g.bWallSprite = true; else { g.bFlatSprite = true; a.A_AttachLight('@p@glow', DynamicLight.PointLight, c, kind == 6 ? 200 : kind == 5 ? 72 : 110, 0, DYNAMICLIGHT.LF_ATTENUATE, (0, 0, a.height * 0.5)); }
	}
	// a shot: for three tics the floor under the muzzle is lit, and the walls it is near to, ahead and to both sides
	static void OfShot(PlayerPawn p, Vector3 m, Vector3 fw, Color c, int boom)
	{
		static const double BIGNESS[] = { 0.8, 1.25, 1.5, 0.9, 1.4, 0.8, 1.7 };
		double b = BIGNESS[clamp(boom, 0, 6)], h = m.z - p.floorz;
		if (h > 0 && h < 150) Patch((m.xy + fw.xy * 24, p.CurSector.floorplane.ZAtPoint(m.xy) + 0.7), 0, true, c, (200 + h) * b, 0.62 * (1 - h / 190));
		for (int i = -1; i < 2; i++)
		{
			FLineTraceData t;
			double a = VectorAngle(fw.x, fw.y) + i * 75;
			if (!p.LineTrace(a, 230, 0, TRF_THRUACTORS | TRF_ABSPOSITION, m.z, m.x, m.y, t) || t.HitType != TRACE_HitWall || !t.HitLine) continue;
			double n = VectorAngle(t.HitLine.delta.x, t.HitLine.delta.y) + 90;
			if (AngleToVector(n) dot AngleToVector(a) > 0) n += 180;
			Patch(t.HitLocation + (AngleToVector(n), 0), n, false, c, (110 + t.Distance * 0.8) * b, 0.6 * (1 - t.Distance / 250));
		}
	}
	static void Patch(Vector3 at, double way, bool flat, Color c, double wide, double hard)
	{
		let g = @P@_Glow(Spawn("@P@_Glow", at, NO_REPLACE));
		if (!g) return;
		g.kind = 7; g.left = 3; g.SetShade(c); g.angle = way;
		if (flat) g.bFlatSprite = true; else g.bWallSprite = true;
		g.Show(wide, hard);
	}
	void Show(double wide, double hard) { double s = wide / 128; scale = (s, s); alpha = hard; }
	override void Tick()
	{
		if (level.isFrozen()) return;
		let me = players[consoleplayer].mo;
		double on = me ? min(1, @P@_At.Opt(me, "ballistics", 2)) : 1;
		double wide = kind == 6 ? 230 : kind == 5 ? 70 : 150, hard = kind == 6 ? 0.75 : kind == 4 ? 0.7 : 0.5;
		if (of && of.bMissile)
		{
			if (way)
			{
				FLineTraceData t;
				alpha = 0;
				if (!of.LineTrace(of.angle + (way == 1 ? 90 : -90), 190, 0, TRF_THRUACTORS, of.height * 0.5, 0, 0, t) || t.HitType != TRACE_HitWall || !t.HitLine) return;
				Vector3 n = (Actor.AngleToVector(of.angle + (way == 1 ? -90 : 90)), 0);
				double a = VectorAngle(t.HitLine.delta.x, t.HitLine.delta.y) + 90;
				if (AngleToVector(a) dot n.xy < 0) a += 180;
				SetOrigin(t.HitLocation + (AngleToVector(a), 0), false); angle = a;
				Show(wide * (0.6 + t.Distance / 260), hard * on * (1 - t.Distance / 190));
			}
			else
			{
				double h = max(0, of.pos.z - of.floorz);
				SetOrigin((of.pos.xy, of.floorz + 0.6), true);
				Show(wide * (0.7 + h / 130), hard * on * max(0, 1 - h / 170));
			}
			return;
		}
		if (left-- <= 0) { Destroy(); return; }
		if (of && !way) { Show(wide * (kind == 6 ? 2.0 : kind == 4 ? 2.6 : 1.9), 0.9 * on * left / (kind == 6 ? 11.0 : kind == 5 ? 3.0 : 6.0) * max(0, 1 - max(0, pos.z < of.pos.z ? of.pos.z - pos.z : 0) / 170)); return; }
		alpha *= 0.6;
	}
	States { Spawn: @GLOW@ A -1; Stop; }
}
