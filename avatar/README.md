# Doomguy, the body this set ships with

lillwasa's classic Doomguy (`lillwasa_doomguy` in RS_Avatar), made into a body for RSQ Avatar. The avatar's own code is untouched: only its body, skins and measurements are his.
He wears the set's black gloves, because his own hands are about eighty triangles each.

To make him again: unpack the newest `RSQ_Avatar.pk3`, put `Avatar/tools` from RSQ_UBQSeries in its `tools` folder with the files here over them, then

    sh build_doomguy.sh <RS_Avatar checkout> <the unpacked avatar>

- `doomguy.py` gives his bones the names the avatar's baker knows, adds the neck and eye he lacks, and joins his three pictures into one.
- `cuff.py` draws in the flared fins of his gauntlets, which stood in front of the gun. `black.py` colours the wrist like the glove.
- `RSQAVHND.txt` says where each gun's glove ends (`examples/vanilla/glove_wrists.py` in Forge2). It replaces the set's own.
- `VDVR_At.Suit()` answers 0 in this pack, so the gloves are drawn and not the Slayer's gauntlets, and the VR Hands row is out of the menu.
