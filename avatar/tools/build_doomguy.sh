#!/bin/sh
# lillwasa's Doomguy as RSQ Avatar's body:  build_doomguy.sh <RS_Avatar checkout> <an unpacked RSQ_Avatar.pk3, with these tools in its tools folder>
set -e; cd "$2/tools"
python3 bake.py "$1" "$2"; python3 cuff.py "$2"; python3 wrist.py slayer; python3 black.py "$2"; python3 armlayer.py slayer; python3 wounds.py slayer; python3 shine.py slayer
