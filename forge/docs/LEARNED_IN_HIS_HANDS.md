# What the Vanilla Doom set taught us

2026-12-22. Tests 2 to 10 of one weapon set, and what each cost to learn. At Test 9 he said "this is good to go". Nearly every fault below was in a build
that had **passed** `forge2.check`: a pass means it does not crash and the numbers are right, not that the gun is good. Read this before handing him any gun.

**If you read five lines:** new game, his settings, look into every hole. BD22 VR is the measure for menus and for how forgiving a reload is. What he asks for
is on when he starts the game. Fix the thing he named and hand it over; test in batches, at milestones. Never tell him it is there if you have not seen it with his settings.

## Look

1. **Look into every hole, from behind and open.** `lathe` closes both its ends, so a tube drawn as a tube is a solid bar. His super shotgun's barrels and
   rocket launcher were sealed. A bore is a `cut`. Take a picture of every gun broken open, magazine out, and from behind.
2. **What is loaded is seen, and counted.** A gun that holds five shows where the five are. `Gun(chambers=5, spin=...)` does a drum, a double barrel does itself.
3. **What goes in is seen going in.** A shell that vanishes near the gun reads as "shells do not go in". Any part of it counts as touching, not its tip alone.
4. **The hand stays on the gun until it is gone**, putting it away too.
5. **Look with RSQ Avatar on as well as off.** Its gauntlets were missing from every gun, and nothing said so. The avatar goes **inside** the test pk3, and the
   message says so: he asked for it twice while it was already in there. (`examples/vanilla/with_avatar.py`)
20. **A fist with a weapon on it is one solid model.** Knuckles posed onto the game's hand never fitted, because the hand's fingers move and were later made
    longer. Build the hand closed with the metal already on it (`FIST`), measured from the hand he has now, not from last week's.
21. **Things on the floor lie on it.** A dropped magazine with collision gets pushed back down into the floor by the engine. Once it rests: `bNoInteraction`.
22. **Dropped ammunition glows for what is left in it:** green full, yellow, red for one round, nothing when empty. It keeps its rounds and can be picked up.
23. **An explosion is the size of what it kills.** Ours was a 340-unit flash, a mushroom of fire and fifteen black clouds, for a rocket that hurts within 128. Look
    at every blast from where he stands, at a few tenths of a second apart, before he does.
24. **What flies lights the room.** The engine's lights are off on his PC, so the glow is a picture lying on the floor and wall (`_Glow` in `kit/fx.zs`), with a
    real light as well for those who have them on. It costs next to nothing and does more than any amount of smoke.

## Listen

6. **No stand-in sounds.** Every gun came up with the same pickup sound, and an empty gun played the super shotgun opening. If two guns share a sound for being
   drawn, fired, opened or shut, it is a fault. Missing ones come from RS_CombatFX: `sounds/<kind>/draw`, `cycle`, `magin`, `magout`.
7. **The empty click is `sounds/shared/dry/AKEMPT.wav`**, on every gun. The pistol is drawn with `sounds/pistol/cycle/9mmslide.wav`. His words. The old empty sound never again.
8. **Never loop a sound made to be played once.** The saw's bite was looped and barked over and over. One engine sound, its pitch dropping under load.

## Handle

9. **He pulls 5 or 6 times a second.** A gun that fires once a pull is ready when the trigger is let go. A pump gun fires the moment it has fed. Doom's rate is
   an option, not the default.
10. **Reloading is a switch for each gun.** On: pistol, shotgun, super shotgun, chaingun, plasma rifle. Off until he turns it on: everything else.
11. **No button does something he was not told about.** Alt fire opened the super shotgun. Say what every button does when a build is handed over.
    **The options page is BD22 VR's**: its names, its order, its length. He said so twice, was given 31 lines of our own words, and then a page to edit them on. He hated
    both. Do not invent a menu, and do not hand him a tool to fix one.
    **What he asks for is ON.** The glow he asked for was put behind a switch that started off; he never saw it and had to ask again. A new default also needs a
    new setting name, or his saved one wins.
25. **A magazine goes in before it reaches the gun:** about 8 to 9 cm short, at any tilt. Two controllers meet there and knock, and real plastic cannot go further.
    BD22's own reach was not enough. One that was just pulled out must leave first, or it jumps straight back in.
26. **A hand closes on a slide as it does on a pump:** over the top, locked on while it is held, and it never turns inside out.
27. **Grab is the button he set, and only that one.** Trigger, Grip or Use, never a second one that works "as well".
28. **Two guns in two hands** is engine work already done: QuestZDoom mirrors the off hand and fires it on the off trigger (`Gun(twin=True)`).
12. **Try it as he plays it:** a new game, nothing given, his own settings, walking, turning, both hands.

## His PC (QuestZDoom 17.3, OpenVR). The kit does all four; do not undo them

13. `AttackAngle` and `AttackPitch` are the bare controller's while two hands hold a gun. Ask `AttackDir` and `OffhandDir`.
14. `ModifyBobPivotLayer3D` is always told layer 0. The gun keeps the layer from `ModifyBobLayer3D`.
15. Hands are measured from the body in the frame that drew them, or walking throws punches.
16. A state the kit asks for and a gun lacks draws nothing and says nothing. `whole` in the check looks for them.

29. A setting he has saved wins over any new default. A changed default needs a new setting name (`vdvr_keepammo`).
30. QuestZDoom's own two-handed hold hides the off-hand gun when the left grip is squeezed with the hands under 50 cm apart.
31. ZScript does not tell capitals apart: `SEAT` and `seat` are one name, and the build only fails when the game loads it.

## What it costs to draw ([EFFECTS_COST.md](EFFECTS_COST.md))

32. **Count what is painted, not how many there are.** Fifteen black clouds cost more than a hundred and ninety sparks. A headset paints every see-through layer again
    for each eye. `python tests/fx_cost.py <pk3>` gives it for every gun in five minutes.
33. **Measure, then cut.** More than half of the rocket's cost was black smoke and floor dust, the part nobody fires a rocket to see. The hundred-odd sparks
    were next to nothing.
34. **Put a ceiling on the air, not on each effect.** One rocket was fine, five on top of each other were not. `Puff()` prices each particle and drops big slow ones when the
    air is full; a flash always shows.

## Working with him

17. **Nothing long while he waits, and few launches at all.** When he names faults, fix them all, then look once. The long check is for milestones, not for every
    hand-over. He has said it twice. The rule is in `CLAUDE.md`.
18. **Build into the folder that holds the painted guns** (`-o` the same as last time, or copy its `work/`). A new folder repaints every gun: 40 minutes for nine.
19. **Say what was not tried.** "Passes the check" and "good" are different sentences.
35. **A new number on every build, and the number on the options page's title.** He had an old one loaded and nobody could tell.
36. **Say in the message what is new and which button does it.** What he cannot find is not there.
37. **When he shouts, it is a list of faults.** Take each line, fix each one, say each one back. He is usually right about what is wrong and need not know why.
38. **Read what he already told you.** Menus, reload slack, glow and avatar each had to be asked for twice. That cost more than any bug here.
