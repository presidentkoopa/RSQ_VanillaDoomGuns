#!/bin/bash
# bake every part in its own run; a run that dies is tried again after a minute.  usage: bakeall.sh <glow 0|1> <calm|wake> [parts...]
cd "$(dirname "$0")"; g=$1; out=$2; shift 2; parts=${@:-blade guard pommel grip wire band0 band1 nut}
for p in $parts; do
  for try in 1 2 3 4 5; do
    r=$(nice -n 15 python3 render.py shot=bake glow=$g size=2048 spp=6 out=$out hand=0 only=$p 2>&1 | grep -E "^$p .* s$")
    if [ -n "$r" ]; then echo "$r"; break; else echo "$p died, try $try"; sleep 60; fi
  done
done
echo ALL_DONE
