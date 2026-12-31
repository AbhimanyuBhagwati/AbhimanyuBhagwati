#!/bin/sh
# Make every picture of the town. Needs Blender, Chrome, Node and the webp tools (brew install webp), on a Mac.
#
#   town/make.sh DIR              render into DIR, then cut the tiles into assets/town (about 25 minutes on an M3 Max)
#   town/make.sh --progress DIR   how far it has got
#
# Frames already in DIR are kept, so it can be stopped and started again. After changing one street's buildings,
# delete that street's frames from DIR (works-*, rust-*, quay-*, pier-*; line-* and town-* for the other two views).
cd "$(dirname "$0")/.." || exit 1
if [ "$1" = "--progress" ]; then
  echo "$(find "$2" -name '*.png' | wc -l | tr -d ' ') of 230 pictures"
  exit
fi
[ -n "$1" ] || { sed -n '2,8p' "$0"; exit 1; }
r() { blender -b -P town/scene.py -- "$@" 2>&1 | grep -E 'Error|Traceback'; }
(for d in works rust; do r $d 1780 48 "$1" day 20; r $d 1780 48 "$1" night 20; done) &
(for d in quay pier; do r $d 1780 48 "$1" day 20; r $d 1780 48 "$1" night 20; done
 r line 1780 96 "$1"; r town 1780 48 "$1" day 30; r town 1780 48 "$1" night 30) &
wait
python3 town/signs.py "$1/signs" && blender -b -P town/cut.py -- "$1" "$1/signs" && python3 scripts/build.py
