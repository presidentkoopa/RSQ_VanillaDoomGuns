# The mods, and what each one wants from the forge

The owner, 2026-12-22: "i recommend i send you each file and you go crazy lookin around and designing parts and decals and textures", and then: **"existing 3d weapons are
nice but we want Forged for all of these, eventually"**. So a model a mod already has is a reference for shape and size, never the finished thing.

Each was laid out by `python -m forge2.scout`. Its sheets are in [`docs/mods/<name>/`](mods): `weapons.jpg`, `places.jpg` (each weapon beside the walls of the first level that has
it), `walls.jpg`, `models.jpg`, `colours.jpg` and `scout.md` (names, slots, ammo, levels, sprites). What is written below was read off those sheets. The designs are proposals: no
level has been walked yet.

## Weapon sets to forge

| Mod | Sheets | Weapons worth forging | What it looks like | Pack | Design ideas |
|---|---|---|---|---|---|
| Venturous | `venturous` | 40 ([its own page](VENTUROUS.md)) | sand, tomb stone, old walnut, war steel | by place | Each gun cut with the stone of the level that has it |
| Bloody Hell (Blood) | `bloodyhell` | pitchfork, flare gun, sawn-off, tommy gun, napalm launcher, TNT, spray can and lighter, tesla rifle, voodoo doll, life leech | dark planks, flaking plaster, wet stone | `grave` | Life leech: a real skull on a bound staff, jaw that opens. Voodoo doll: sacking, stitches, pins you push in. Tesla: brown bakelite and coils |
| Bloom | `bloom` | the Blood guns, Doom's own, and UAC frost gun, flamethrower, tesla cannon | Blood's walls grown over with rust, vine and circuits | `grave`, `uac` | Blood's guns again, but grown over: their own designs |
| Shadow Warrior | `shadow` | fists, katana, shuriken, riot gun, micro uzi, rocket launcher, grenade launcher, sticky bomb, ripper heart | red lacquer, stone with a gold key pattern, studded black iron | `shadow` | Clouds and waves cut in the katana's guard. Sticky bomb: spikes that spring. The studded wrist belongs here too, if he wants it: Lo Wang wears one |
| Pirate Doom | `pirate` | cutlass, flintlock, repeater, cannon, bomb, blunderbuss, grog spitter, mortar, musket, nock volley gun, super pistol | brass, dark iron, red-brown wood | `pirate` | Map cut into the blunderbuss, a compass in the stock, skull on the bomb, grog sloshing in green glass. All have small models already |
| Hocus Doom | `hocus` | wand, lightning hands, Jazz gun, Electroman's rifle, "Rocket Lawnchair" | purple, gold, crystal | `toon` | **Gestures** (below). Wand: turned wood, gold cap, a crystal that wakes |
| HacX | `hacx` | stick, Reznator, pistol, tazer, cryogun, uzi, photon zooka, antigun, nuker | orange and grey plastic, hazard stripes, black | `cyber` | Circuits, stencils, warning labels, glowing cells |
| Golden Souls 1 | `souls1` | revolver, over-and-under, AK47, cannon, spike gun, rail bow, auto shotgun | film guns and toys together | `toon`, `war` | The cannon's silver scroll is there in the sprite: the engraver was made for it |
| Golden Souls 2 | `souls2` | pistol, hunting shotgun, assault rifle, trumpet-buss, star shooter, lever shotgun, Cupid, star whip, energy blaster; **and a gold one of nearly each** | bright toy colours, gold, stars | `toon`, `royal` | The gold ones are the same gun in another pack: nearly free. Star whip uses the chain in the parts bin |
| Duke Nukem | `dn3doom`, `duke6` | boot, pistol, shotgun, ripper, RPG, pipe bomb, shrinker, expander, freezer, laser trip bomb | gunmetal, hazard yellow, glowing cells | `duke` | Shrinker: a glass cell with crystals that light. The freezer is a yellow boat of a gun with its name on it |
| Star Wars, two of them | `wardust`, `starwars` | E-11, DL-44, DLT-19, bowcaster, rotary blaster, disruptor, concussion rifle, detonators, lightsabers | black on black, brown grips, worn edges | `rebel` | Everything is a real old gun with pipes on it: straight out of the parts bin |
| Doom 64 family | `d64ret`, `unseen`, `bd64` | Doom's nine and the Unmaker; Brutal 64 adds MP40, gauss, SMG, rifle, mines | blue-black steel, brown gloves | `sixtyfour` | Unmaker: bone, sinew and pentagrams cut deep. Three mods, three of them |
| Wolfenstein | `wolf` | knife, Luger, MP40, Kar98k, stick grenade, chaingun, flamethrower, Panzerschreck | grey steel; the old ones are pure turquoise and green | `war` | The same names as in Venturous, and none of the same guns |
| Project Brutality | `brutality` | about 30: Deagle, revolver, quad shotgun, SSG, carbine, LMG, DMR, nailgun, minigun, plasma, cryo, railgun, Unmaker | military and demon tech; the quad shotgun has a gold demon face | `uac`, `marines` | The quad shotgun's mask is a carving job. Demon-tech wants its own pack: horn, flesh, brass |
| Heretic, VR (Voidwalker) | `voidwalker` | staff, wand, gauntlets, crossbow, dragon claw, skull rod, phoenix rod, mace, and a powered one of each | gold wings, horn, bone, green gems | `grave`, `ruins` | Phoenix rod: gold feathers. It is already a VR mod, so its handling is worth reading first |
| Trailblazer | `trailblazer` | 16: machete, Colts, Chrome Justice, Fleshrend, lever-action Eliminator, big revolver, two-bore, Conqueror | black leather and worn steel, film-poster guns | `grave`, `war` | Bone grips, leather, chrome. Good first use of the bin's lever and cylinder |
| Combined Arms | `combinedarms` | 30: a rifle that changes its front end, blue and red ray guns, hero sword, bow, magic rod | clean toy sci-fi in strong colours | `cyber`, `toon` | One body with parts that swap in your hands |
| TTech | `ttech` | 11: harpoon gun, heavy shotgun, HMG, hornet gun, buster | bright anime machines, labels everywhere | `cyber` | Labels and decals are half the look |
| MetaDoom | `metadoom` | 25: Doom's own across every game, axe, fire extinguisher, holy water pistol, gauss, soul cube, and **a dog** | every Doom at once | mixed | The dog is held like a weapon. Leave it a dog |
| Meatgrinder | `meatgrinder` | saw, machine gun, auto shotgun, SSG, chaingun cannon, rocket, plasma thrower, BFG | black guns, brass shells | `uac` | |
| Final Doomer | `finaldoomer` | **nine full sets of nine**, a set for each big map pack | each set its own | several | The "Aliens" in it is *Ancient Aliens*: neon glyphs, horned staffs, a laser bow. Not the film |
| UJJD (Jazz Jackrabbit) | `ujjd` | one blue gun in ten kinds, and green fists | blue and yellow | `toon` | One model, ten muzzles and colours |
| GMOTA | `gmota` | Zarach's guns and gauntlet | armour, magic | `grave` | |
| Paranoidiac | `paranoidiac` | Half-Life's: crowbar, pistol, magnum, shotgun, rifle, RPG, crossbow, gluon, hornet gun | flat old models | `marines` | Uses models only, very low detail |

## Things, not guns

`mario`, `zhaork` bring no weapons. `d64hd` and `bd64maps` draw Doom's own again.

## Still needed from him

- **Blade of Wolf II** (`ZMC-BWIIv0_2`): only the first piece (`.001`) came. It needs `.002`.
- **An Aliens mod**, **Blade of Agony**, **Hexen**, **IceSpiders**, **Brutal Doom**, **Brutal Wolfenstein**: named, not sent yet.

## Every mod gets its own

The owner, 2026-12-22, 08:04: "the variety is what we're doing. this thing can put out stuff like castlevania so we want that variety all the time. not a shared dagger, you
know?" So no gun is shared between mods, and no gun is another mod's gun in other clothes, even where two mods name the same one. Each is designed from its own mod's pictures.
What is shared is the forge: materials, parts to choose from, carving, the hand, the reloads.

## Gestures, for Hocus Doom

Proposals, nothing built: a flick throws a bolt; two open palms pushed out is lightning; drawing a circle raises a shield; a fist pulled back and thrown is fire; the wand held up
charges its crystal. The kit already reads wrist speed (snap, toss, twirl), so this is more of the same, not a new system.
