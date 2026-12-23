// THE ATTACHMENTS THEMSELVES, and how a gun of any pack made by Forge 2 finds out about them: it asks every ForgePartsService that is loaded for
// a class by name, and gets one line back. This file needs no gun, so a pack of nothing but attachments is made of it alone.
//     place=1;size=1;look=XXY0;tag=Red Dot;sight=0 0 2.6;...            (what may be in it: forge2/mounts.py)
class @P@_Part : Inventory abstract
{
	Default { Inventory.MaxAmount 10; Inventory.PickupSound "@p@/parts/on"; +INVENTORY.KEEPDEPLETED +INVENTORY.UNTOSSABLE Radius 12; Height 12; }
	States { Nothing: TNT1 A 1; Stop; }
}
class @P@_ForgePartsService : Service
{
	override String GetString(String request, String stringArg, int intArg, double doubleArg, Object objectArg, Name nameArg)
	{
		if (request != "about") return "";
@ABOUT@
		return "";
	}
}
class @P@_Parts play
{
	static String About(Name n)
	{
		if (n == 'None') return "";
		let it = ServiceIterator.Find("ForgePartsService"); Service s;
		while (s = it.Next()) { String a = s.GetString("about", nameArg: n); if (a != "") return a; }
		return "";
	}
	static clearscope String Get(String about, String key)
	{
		Array<String> all;
		about.Split(all, ";");
		key = key .. "=";
		for (int i = 0; i < all.Size(); i++) if (all[i].IndexOf(key) == 0) return all[i].Mid(key.Length());
		return "";
	}
	static clearscope double Num(String about, String key, double d) { String s = Get(about, key); return s == "" ? d : s.ToDouble(); }
	static clearscope Vector3 Vec(String s)
	{
		Array<String> n;
		s.Split(n, " ");
		return n.Size() < 3 ? (0, 0, 0) : (n[0].ToDouble(), n[1].ToDouble(), n[2].ToDouble());
	}
}
class @P@_LaserDot : Actor
{
	Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY +FORCEXYBILLBOARD RenderStyle "Add"; Scale 0.05; }
	States { Spawn: @S@XD A -1 Bright; Stop; }
}
// where they come from
class @P@_PartsGame : EventHandler
{
	static const String PARTS[] = { @PARTS@ };
	int live[MAXPLAYERS];
	static int From(PlayerInfo pl) { let c = CVar.GetCVar("@p@_parts_from", pl); return c ? c.GetInt() : 0; }
	override void WorldTick()
	{
		for (int i = 0; i < MAXPLAYERS; i++)
		{
			let p = playeringame[i] ? players[i].mo : null;
			if (!p || p.Health <= 0) { live[i] = 0; continue; }
			if (++live[i] != 6 || From(players[i]) != 0) continue;
			for (int k = PARTS.Size() - 1; k >= 0; k--)              // the last one given is the first one found
			{
				Name n = PARTS[k]; class<Inventory> c = n;
				if (c && !p.FindInventory(c)) p.GiveInventory(c, @EACH@);
			}
		}
	}
	// big monsters drop what you have not got: always from 1000 health up, one time in three from 500
	override void WorldThingDied(WorldEvent e)
	{
		let m = e.Thing;
		if (!m || !m.bISMONSTER || m.SpawnHealth() < 500 || (m.SpawnHealth() < 1000 && random[Parts](0, 2))) return;
		let p = m.target ? PlayerPawn(m.target) : null;
		if (!p) p = players[0].mo;
		if (!p || !p.player || From(p.player) != 1) return;
		Array<String> none;
		for (int k = 0; k < PARTS.Size(); k++) { Name n = PARTS[k]; class<Inventory> c = n; if (c && !p.FindInventory(c)) none.Push(PARTS[k]); }
		if (none.Size() == 0) return;
		Name n = none[random[Parts](0, none.Size() - 1)]; class<Actor> c = n;
		let d = Actor.Spawn(c, m.pos + (0, 0, m.height / 2), ALLOW_REPLACE);
		if (d) { d.vel = (frandom[Parts](-3, 3), frandom[Parts](-3, 3), 6); d.bDropped = true; }
	}
}
