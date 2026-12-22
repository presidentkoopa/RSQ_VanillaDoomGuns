# What his hands found that the robot passed

2026-12-22, Vanilla Doom Tests 2, 4 and 5. Every fault below was in a build that had passed `forge2.check`. A pass means it does not crash and the numbers
are right. It does not mean the gun is good. Read this before handing him any gun.

## Look

1. **Look into every hole, from behind and open.** `lathe` closes both its ends, so a tube drawn as a tube is a solid bar. His super shotgun's barrels and
   rocket launcher were sealed. A bore is a `cut`. Take a picture of every gun broken open, magazine out, and from behind.
2. **What is loaded is seen, and counted.** A gun that holds five shows where the five are. `Gun(chambers=5, spin=...)` does a drum, a double barrel does itself.
3. **What goes in is seen going in.** A shell that vanishes near the gun reads as "shells do not go in". Any part of it counts as touching, not its tip alone.
4. **The hand stays on the gun until it is gone**, putting it away too.
5. **Look with RSQ Avatar on as well as off.** Its gauntlets were missing from every gun, and nothing said so.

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
12. **Try it as he plays it:** a new game, nothing given, his own settings, walking, turning, both hands.

## His PC (QuestZDoom 17.3, OpenVR). The kit does all four; do not undo them

13. `AttackAngle` and `AttackPitch` are the bare controller's while two hands hold a gun. Ask `AttackDir` and `OffhandDir`.
14. `ModifyBobPivotLayer3D` is always told layer 0. The gun keeps the layer from `ModifyBobLayer3D`.
15. Hands are measured from the body in the frame that drew them, or walking throws punches.
16. A state the kit asks for and a gun lacks draws nothing and says nothing. `whole` in the check looks for them.

## Working with him

17. **Nothing long while he waits.** He stopped a run of kit tests. When he names a fault, fix it and try that one thing. The long check runs before a hand-over.
18. **Build into the folder that holds the painted guns** (`-o` the same as last time, or copy its `work/`). A new folder repaints every gun: 40 minutes for nine.
19. **Say what was not tried.** "Passes the check" and "good" are different sentences.
