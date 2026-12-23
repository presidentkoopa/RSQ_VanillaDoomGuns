# Starting a lane: one weapon set, forged, as the Vanilla set was

For a session that takes one set (Brutal Wolf, Venturous, ...). The owner starts lanes himself, once he has confirmed the Vanilla set in the game (his word, 2026-12-23 04:43). Read `CLAUDE.md` first: it is
the law here, the testing rule most of all. Then this page, and **the Castlevania skill, whole: `forge2/forged/SKILL_castlevania.md`** (his word, 04:44: "they can read that and the castlevania skill"). `docs/WEAPON_RULES.md` and `docs/LEARNED_IN_HIS_HANDS.md` are read whole; nothing below replaces a line of them.

## Before anything
`python -m forge2.ready`: the bridge, `doom2.wad`, the mod the set stands on. One missing: say so in one line and stop. One lane, one set: work in your set's own folder, tell the kit's changes in the commit, pull before you push.

## The order that worked
1. **The brief.** `docs/BRIEF_VANILLA_FORGE.md` is the example: change the set, the drawings, his answers. One gun, one maker (he allowed up to 8 helpers).
2. **A real weapon is that weapon.** If he or the mod names a real one, get its proportions from photographs before the first cut, and do not bend it to an old hand: move the hand. The Vanilla pistol was made as
   an invented gun, then again as a 92FS on the old hand points, and he saw at once that it is not a true one.
3. **Each gun:** `weapon.py` (shape), `look.py` (materials), `draw.py` (stamps), `<gun>_new.py` (what wears what, points, mounts). Heavy steps go through `python -m forge2.heavy`. A quick look: `python -m forge2.peek`.
4. **Bake on his PC:** `python -m forge2.forged.bridge.order <folder> <name> <out> size=4096`, put the files, the `.req` last; about a minute and a half a gun.
5. **The hero render** in the same go (`shot=hero res=1800 spp=400 low=1 hand=0 out=pic_hero.png`), and it goes to him at once.
6. **Build the whole set** (`python -m forge2.gun <set.py> -o out`), pack the avatar in, **one launch**, tell him what works and what does not. He checks.

## What the kit does now, so that nobody builds it again
Rounds seen in a magazine (`stack`), in a tube or a belt (`tube`), an empty that rides the bolt (`hull`); hammer, slide stop, magazine button, safety (`levers`, `safety`); blood that stays and dries, and a glow
(`marks`, `hot`); parts that keep their light in the dark (`lit`, `alive`); seven attachment places (`mounts`); a second gun (`twin`); a hand's place kept from an older version (`keep`).
Not there yet: attachments on a saw or a fist; a break-open gun's own empties; an attachment that turns with the barrels.

## Traps met on the way
- `python -m forge2.patch <pack>` for a script change. A function in ZScript must not be called like something the engine has (`Level` stopped the whole pack).
- The avatar goes in with `guns/with_avatar.py` of RSQ_VanillaDoomGuns; it wants an RSQ Avatar from 2026-12-23 on, and `pk3/RSQ_Avatar.pk3` on UBQSeries main was older than its source that night.
- The avatar's own hand file (`F2_SUIT`) is not on the cloud machine. Vanilla used the hands of its older pack again (`Set(gauntlets=)`); **a set that never had them needs that file first**: ask for it before the build, not after.
- A look that opens a file (`stamp.json`, `boards.json`, `paint.json`) needs that file on his PC too: `order` lists it.
