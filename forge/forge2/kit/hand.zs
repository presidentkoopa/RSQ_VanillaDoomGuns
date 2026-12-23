// FORGE 2'S GUN KIT (forge2/kit), stamped with a set's own prefix by forge2/gun.py. Stock QuestZDoom 17.3; changes nothing else.
// Where the hands are on the map, and a gun's own frame: cm from the controller, x along the aim, y left, z up.
class @P@_At
{
	static clearscope double F(String n, double d) { let c = CVar.FindCVar(n); return c ? c.GetFloat() : d; }
	// one player's own setting (a user cvar, so every machine in a netgame agrees on it)
	static clearscope int Opt(PlayerPawn p, String n, int d) { let c = p && p.player ? CVar.GetCVar("@p@_" .. n, p.player) : null; return c ? c.GetInt() : d; }
	static clearscope double OptF(PlayerPawn p, String n, double d) { let c = p && p.player ? CVar.GetCVar("@p@_" .. n, p.player) : null; return c ? c.GetFloat() : d; }
	// whose hands: 0 the set's gloves; the body's own (RSQ Avatar, worn, with its hands on) 1, and 2 those in its blue armour; its second body's own
	// (Doomguy: the same gauntlets in his colours, avatar/dg_hands.py) 3 and 4. A body the set has no hands for wears the gloves.
	static clearscope int Suit(PlayerPawn p)
	{
		if (!@SUIT@ || !p || !p.player || Opt(p, "hands", 0) != 0) return 0;
		String pack = "RSQAV_Handler";                       // looked up while it runs: the set has to start without that pack too
		class<Object> there = pack;
		if (!there || !On(p, "rsqav_enable") || !On(p, "rsqav_hands") || (multiplayer && !On(p, "rsqav_netplay"))) return 0;
		let bc = CVar.GetCVar("rsqav_body", p.player);
		int body = bc ? bc.GetInt() : 0;
		if (body < 0 || body > 1) return 0;
		let a = BasicArmor(p.FindInventory("BasicArmor"));
		if (!On(p, "rsqav_armor") || !a || a.Amount <= 0) return 1 + body * 2;
		String t = a.ArmorType; t = t.MakeLower();
		return (a.Amount >= 150 || t.IndexOf("blue") >= 0 || a.SavePercent >= 0.5 ? 2 : 1) + body * 2;      // the avatar's own rule
	}
	// which of a pose's pictures that is: two for the trigger, then blue (+2), a left-handed player's (+4), the second body's (+8)
	static clearscope int SuitFrame(int suit) { return !suit ? 0 : ((suit & 1) ? 0 : 2) + (suit >= 3 ? 8 : 0) + (LeftHanded() ? 4 : 0); }
	static clearscope bool On(PlayerPawn p, String n) { let c = CVar.GetCVar(n, p.player); return c && c.GetBool(); }
	static clearscope double PS() { return level.pixelstretch > 0 ? level.pixelstretch : 1.2; }
	static clearscope bool LeftHanded() { return F('vr_control_scheme', 0) >= 10; }

	static clearscope bool Good(PlayerPawn p, int hand)
	{
		if (!p || !p.OverrideAttackPosDir || p.AttackPos == p.OffhandPos) return false;
		Vector3 d = (hand ? p.OffhandPos : p.AttackPos) - p.pos;
		return d.xy.Length() < 96 && d.z > -96 && d.z < p.height + 96;
	}
	// the controller's place on the map and its axes in room space (fw, left as the model has it, up)
	// Asked of AttackDir / OffhandDir, which go through the very matrix the gun is drawn with. Not AttackAngle and AttackPitch: on a PC
	// (gl_openvr.cpp 2531, 2536) those are the bare controller's, while a gun held in both hands is drawn along the line from hand to hand.
	static play Vector3 Dir(PlayerPawn p, int hand, double yaw, double pitch)
	{
		Vector3 a = hand ? p.OffhandDir(p, p.angle + yaw, p.pitch + pitch) : p.AttackDir(p, p.angle + yaw, p.pitch + pitch);
		double c = cos(a.y);
		Vector3 v = (c * cos(a.x), c * sin(a.x), -sin(a.y) * PS());
		double l = v.Length();
		return l > 0 ? v / l : (1, 0, 0);
	}
	static play Vector3, Vector3, Vector3, Vector3 Axes(PlayerPawn p, int hand)
	{
		if (!Good(p, hand))
		{
			Vector3 f = (cos(p.pitch) * cos(p.angle), cos(p.pitch) * sin(p.angle), -sin(p.pitch)), l = (-sin(p.angle), cos(p.angle), 0);
			return p.pos + (0, 0, p.height * 0.7), f, l, f cross l;
		}
		return hand ? p.OffhandPos : p.AttackPos, Dir(p, hand, 0, 0), Dir(p, hand, 90, 0), Dir(p, hand, 0, 90);
	}
	// how far the gun points up, in degrees, as it is drawn
	static play double Pitch(PlayerPawn p, int hand = 0) { if (!Good(p, hand)) return -p.pitch; Vector3 d = Dir(p, hand, 0, 0); return asin(clamp(d.z, -1, 1)); }
	static clearscope Vector3 Round(Vector3 v, double deg) { double c = cos(deg), n = sin(deg); return (v.x * c - v.y * n, v.x * n + v.y * c, v.z); }
	static clearscope double CmToMap() { return F('vr_vunits_per_meter', 34) * 0.01 * F('vr_weaponScale', 1); }
	// a model point (cm, controller frame) on the map
	static play Vector3 At(PlayerPawn p, int hand, Vector3 cm)
	{
		Vector3 at, fw, lf, up;
		[at, fw, lf, up] = Axes(p, hand);
		Vector3 r = (fw * cm.x + lf * cm.y + up * cm.z) * CmToMap();
		return at + (r.x, r.y, r.z / PS());
	}
	static play Vector3 Way(PlayerPawn p, int hand, Vector3 d)
	{
		Vector3 at, fw, lf, up;
		[at, fw, lf, up] = Axes(p, hand);
		return fw * d.x + lf * d.y + up * d.z;
	}
	// a place on the map, in the gun's own frame (cm)
	static play Vector3 InGun(PlayerPawn p, Vector3 m, int hand = 0)
	{
		Vector3 at, fw, lf, up;
		[at, fw, lf, up] = Axes(p, hand);
		Vector3 d = m - at;
		d.z *= PS();
		d /= CmToMap();
		return (d dot fw, d dot lf, d dot up);
	}
	static play void Buzz(PlayerPawn p, int hand, double amp, int tics)
	{
		if (!p.player || p.player != players[consoleplayer]) return;
		let q = @P@_Buzz(Actor.Spawn("@P@_Buzz", p.pos, NO_REPLACE));
		if (q) { q.feels = p; q.left = ((hand == 0) == LeftHanded()); q.amp = amp; q.total = tics; q.tleft = tics; }
	}
}

// a pulse in one controller (the RSQ series' way: a QF_WAVE quake, felt with vr_quake_haptic_level over 0)
class @P@_Buzz : Actor
{
	Actor feels; bool left; double amp; int total, tleft;
	Default { +NOINTERACTION +NOBLOCKMAP +DONTSPLASH +NOTIMEFREEZE }
	override void Tick()
	{
		Super.Tick();
		if (bDestroyed) return;
		if (!feels || tleft <= 0) { Destroy(); return; }
		SetOrigin(feels.pos, true);
		double a = amp * tleft / double(max(1, total)) / 3.2;
		tleft--;
		A_QuakeEx(left ? a : 0.0, left ? 0.0 : a, 0, 2, 0, 8, "", QF_WAVE, 17.5, 17.5, 1);
	}
	States { Spawn: TNT1 A 40; Stop; }
}
