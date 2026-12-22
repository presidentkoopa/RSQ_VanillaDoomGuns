#!/bin/bash
# Everything Forge² needs on a fresh Linux machine, in one folder:   bash setup.sh [folder]      then:   source <folder>/env.sh
# Blender's Python, the test rig (QuestZDoom 17.3), and Freedoom to play in until a doom2.wad is put there.
set -e
H="$(realpath -m "${1:-$HOME/forge2}")"; HERE="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$H"
SUDO=""; [ "$(id -u)" = 0 ] || SUDO=sudo
$SUDO apt-get install -y -qq libopenal1 libsndfile1 libmpg123-0 libegl1 libgles2 libegl-mesa0 libgl1-mesa-dri ffmpeg unzip curl >/dev/null 2>&1 || echo "apt: some packages did not install; the rig says which library it misses"
if [ ! -x "$H/blender/bin/python" ]; then
  if command -v uv >/dev/null; then uv venv -q --python 3.11 "$H/blender" && uv pip install -q --python "$H/blender/bin/python" bpy==5.0.1 numpy scipy pillow shapely scikit-image opencv-python-headless py7zr
  else python3.11 -m venv "$H/blender" && "$H/blender/bin/pip" install -q bpy==5.0.1 numpy scipy pillow shapely scikit-image opencv-python-headless py7zr; fi
fi
if [ ! -x "$H/rig/qz" ]; then
  rm -rf "$H/ubq"; git clone -q --depth 1 --filter=blob:none --sparse "${UBQ:-https://github.com/presidentkoopa/RSQ_UBQSeries}" "$H/ubq"
  git -C "$H/ubq" sparse-checkout set tools/rig/bin tools/rig/engine/config
  cp -r "$H/ubq/tools/rig/bin" "$H/rig"; cp "$H/ubq/tools/rig/PINS" "$H/rig/"; cp "$H/ubq/tools/rig/engine/config/qzdoom.ini" "$H/rig/config/clean.ini"; rm -rf "$H/ubq"
fi
if [ ! -f "$H/doom2.wad" ] && [ ! -f "$H/freedoom2.wad" ]; then
  curl -sSL -o "$H/fd.zip" https://github.com/freedoom/freedoom/releases/download/v0.13.0/freedoom-0.13.0.zip && unzip -qjo "$H/fd.zip" '*/freedoom2.wad' -d "$H"; rm -f "$H/fd.zip"
fi
cat > "$H/env.sh" <<X
export F2_HOME="$H" F2_RIG="$H/rig" F2_IWAD="\$([ -f "$H/doom2.wad" ] && echo "$H/doom2.wad" || echo "$H/freedoom2.wad")"
alias f2py="$H/blender/bin/python"; export F2PY="$H/blender/bin/python"
cd "$HERE"
X
"$H/blender/bin/python" "$HERE/tests/run_forge2.py" | tail -1
echo "ready:  source $H/env.sh"
