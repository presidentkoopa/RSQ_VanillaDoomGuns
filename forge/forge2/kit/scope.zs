// A SCOPE YOU LOOK THROUGH. The way of it is RSQ_BrutalDoom_Reloaded's (rsq/scope_real.zs), which found it all out: an unseen eye sits in the glass and
// looks where the shot goes, the engine draws what it sees into a picture (a camera texture), and the glass wears that picture. One more drawing of
// the level a frame, for one eye, only while a scope is on the gun in the hand. Not in a netgame: it follows the headset, which only this machine knows.
extend class @P@_Gun
{
	bool fScope, sighting; int zoom, zoomTop; double scopeHalf, scopeFov; Vector3 scopeAt; String scopePic; Actor scopeCam;
	const LONGEST = 40.0; const NOMINAL = 8.0;

	// where an eye is: the headset's own height, and half the distance between the eyes to one side
	static Vector3 EyeAt(PlayerPawn p, int eye)
	{
		double vu = @P@_At.F('vr_vunits_per_meter', 34);
		Vector3 e = (p.pos.xy, p.player.viewz);
		if (@P@_At.F('vr_crouch_use_button', 1) != 0) e.z += (p.HmdPosition.y + @P@_At.F('vr_height_adjust', 0)) * vu / @P@_At.PS() - p.ViewHeight;
		return e + (sin(p.angle), -cos(p.angle), 0) * (@P@_At.F('vr_ipd', 0.064) * 0.5 * vu * eye);
	}
	void Scoped(PlayerPawn p)
	{
		sighting = false; scopeFov = 0;
		if (!fScope || multiplayer || !p.player || p.player != players[consoleplayer] || !@P@_At.Good(p, side)) { if (scopeCam) scopeCam.Destroy(); return; }
		zoom = clamp(zoom, 1, max(1, zoomTop));
		double ps = @P@_At.PS(), rise = Rise();
		Vector3 lens = @P@_At.At(p, side, scopeAt), w = @P@_At.Way(p, side, (cos(rise), 0, sin(rise)));
		// at the place where the shot and the sight meet, so what is under the cross is what is hit
		Vector3 to = Hand0(p) + (w.x, w.y, w.z / ps) * ((zeroCm > 0 ? zeroCm : 2000) * @P@_At.CmToMap()), d = to - lens;
		d /= d.Length();
		if (!scopeCam) scopeCam = Actor.Spawn("@P@_ScopeEye", lens, NO_REPLACE);
		if (!scopeCam) return;
		scopeCam.SetOrigin(lens, true);
		scopeCam.angle = VectorAngle(d.x, d.y); scopeCam.pitch = -asin(clamp(d.z, -1, 1));
		// it leans as the glass does, or the world stands crooked in it (measured as the engine draws: heights stretched)
		Vector3 up = @P@_At.Way(p, side, (0, 0, 1)), dr = (d.x, d.y, d.z * ps);
		dr /= dr.Length(); up -= dr * (up dot dr);
		Vector3 r0 = (sin(scopeCam.angle), -cos(scopeCam.angle), 0), u0 = r0 cross dr;
		scopeCam.roll = up.Length() > 0 ? atan2(up dot r0, up dot u0) : 0;
		// how much of the world is in it: the eye that is better behind it, and how far back that is
		double along = NOMINAL, best = 1e9;
		for (int s = -1; s <= 1; s += 2)
		{
			Vector3 v = lens - EyeAt(p, s); v.z *= ps; v /= @P@_At.CmToMap();
			double a = v dot dr, off = (v - dr * a).Length();
			if (a <= 0 || off / a >= best) continue;
			best = off / a; along = a;
			if (a < 30 && off < scopeHalf * 3 + 1) sighting = true;
		}
		scopeFov = 2 * atan((scopeHalf / clamp(along, 3.0, LONGEST)) / zoom);
		TexMan.SetCameraToTexture(scopeCam, scopePic, scopeFov);
	}
	// alt fire with the eye at the glass: 1x, 2x, 3x and round again. Away from it alt fire is what it always is
	action bool A_Zoom()
	{
		let w = invoker; let p = PlayerPawn(self);
		if (!w.fScope || !w.sighting || w.zoomTop < 2) return false;
		w.zoom = w.zoom >= w.zoomTop ? 1 : w.zoom + 1;
		w.PartSay(p, w.With('scope'), "on", 0.6);
		@P@_At.Buzz(p, invoker.side, 0.3, 1);
		return true;
	}
}
class @P@_ScopeEye : Actor
{
	Default { +NOINTERACTION +NOBLOCKMAP +NOGRAVITY +NOCLIP +DONTSPLASH RenderStyle "None"; Radius 1; Height 1; }
	States { Spawn: TNT1 A -1; Stop; }
}
