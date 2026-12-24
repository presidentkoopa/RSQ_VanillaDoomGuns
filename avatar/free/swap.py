"""A GUN PUT AWAY LETS GO OF EVERYTHING, AND SO DOES THE OTHER ONE (2026-12-24; his words: "something is happening where my weapons point down 45 and i'm also
holding ammo in the hand, some kind of dual wield reload bug"). patch(gun.zs text, prefix) -> text: for a stamped set (VDVR) or the kit itself (@P@).
What it was, all of it in who holds what between two guns:
 1. The Reload button with the hands together LATCHES one gun to the other hand until it is full (Helped, BringOne). Change the main gun before that, and the gun in
    the other hand still has the latch: the new main gun hangs down from that hand's finger (lend, hang) with shells or a magazine in it, for good.
 2. A gun just raised had wasOff = false: a trigger still held from the gun before was a fresh press, and at the belt it took hold of ammunition at once.
 3. While the old gun went down it had not let go yet, so the other one tipped down for those tics.
Now: going down, or finding another gun in the other hand, a gun lets go (LetAllGo): what was in the hand goes back into the pocket. And a trigger or a Reload
button that is down while a gun comes up has to be let go before it means anything to that gun; the other hand's gun does not take it for a shot either."""
EDITS = [
 ("bool racking, pulled, wasOff, wasRel,", "Weapon mate; bool going, spentPull;                      // the gun that was in the other hand, whether this one is on its way down, and a trigger that is no shot\n\tbool racking, pulled, wasOff, wasRel,"),
 # the pull that is still held
 ("	action void A_Up()\n	{\n		let p = PlayerPawn(self); let w = invoker;\n		if (!w.begun) { w.begun = true; w.low = 1; w.safeOff = 6; }\n",
  "	// what the other hand has of this gun goes back into the pocket, and the hand is free (avatar/free/swap.py says why)\n"
  "	void LetAllGo(PlayerPawn p)\n	{\n"
  "		if (phase == CARRY) { GiveBack(clock); clock = 0; phase = magIn || loading == SHELLS || works == BREAKS ? IDLE : EMPTY; }\n"
  "		else if (phase == OUTHAND || phase == INSERT) { magOut = 0; phase = magIn ? IDLE : EMPTY; clock = 0; }\n"
  "		has = false; latched = false; racking = false; lend = 0; ghost = 0; ghosting = false;\n"
  "		let fh = @P@_FreeHand(p.player.OffhandWeapon);\n"
  "		if (fh && fh.gun == self) fh.Show(p, 0, null);\n	}\n"
  "	action void A_Up()\n	{\n		let p = PlayerPawn(self); let w = invoker;\n		w.going = false;\n"
  "		if (!w.begun) { w.begun = true; w.low = 1; w.safeOff = 6; w.wasOff = true; w.wasRel = true; w.has = false; w.latched = false; }\n"),
 ("		w.lowWas = w.low;\n		w.low = min(1, w.low + 0.19);\n",
  "		if (!w.going)                                           // the first tic of it: nobody has anything of it any more, nor it of the other one\n		{\n"
  "			w.going = true; let o = p ? w.Other(p) : null; bool held = w.Lent() > 0;\n			w.LetAllGo(p); w.hang = 0; w.hangWas = 0;\n"
  "			if (o) { o.LetAllGo(p); if (held && (p.player.cmd.buttons & o.Fires())) o.spentPull = true; }\n		}\n"
  "		w.lowWas = w.low;\n		w.low = min(1, w.low + 0.19);\n"),
 ("		let og = fh ? null : Other(p);\n",
  "		let og = fh ? null : Other(p);\n"
  "		Weapon mt = side ? p.player.ReadyWeapon : p.player.OffhandWeapon;\n"
  "		if (mt != mate) { if (mate && (has || latched || phase == CARRY)) LetAllGo(p); mate = mt; wasOff = true; }      // another gun there than the tic before\n"),
 ("		if (!(b & Fires())) heldOver = false;\n", "		if (!(b & Fires())) { heldOver = false; spentPull = false; }\n"),
 ("		A_WeaponReady(s && s.Takes(p) ? WRF_NOFIRE : WRF_ALLOWRELOAD);\n", "		A_WeaponReady(invoker.spentPull || (s && s.Takes(p)) ? WRF_NOFIRE : WRF_ALLOWRELOAD);\n"),
 ("parted = 0; palmLeft = 0; letLeft = 0;\n", "parted = 0; palmLeft = 0; letLeft = 0; going = false; mate = null; spentPull = false;\n"),
]
def patch(t, prefix='VDVR'):
    for a, b in EDITS:
        assert t.count(a) == 1, (t.count(a), a[:70])
        t = t.replace(a, b.replace('@P@', prefix))
    return t
