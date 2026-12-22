#!/bin/bash
# DXVK's shader cache can't be damaged by two copies, and a damaged one doesn't stop the game (the
# toolkit's DXVK patch `shader-cache`). Each case in caches of its own, never the player's.
#   tests/shader_cache.sh <new out dir> [binary] [folder with a damaged .dxvk.bin and .lut]
# Exit 0 when every case is as it should be. Run it under a memory limit: without the patch a damaged
# cache takes all the memory there is.
cd "$(dirname "$0")/.." || exit 1
O=$PWD/$1; bin=${2:-build/stranglehold}; damaged=${3:-work/damaged-cache-20261221}; fail=0
[ -e "$O" ] && { echo "$O is there already"; exit 1; }
mkdir -p "$O/one" "$O/two"
[ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ] || export SDL_VIDEODRIVER=offscreen
start() { # name, cache folder: one 25 s start
  mkdir -p "$O/user_$1"; rsync -a work/base_menu_user/ "$O/user_$1/"
  DXVK_SHADER_CACHE_PATH="$2" timeout 60 "$bin" --user "$O/user_$1" --hidden --seconds 25 > "$O/$1.log" 2>&1
  echo $? > "$O/$1.rc"; }
want() { # name, text the DXVK log must hold ('' none)
  local l="$O/user_$1/stranglehold_d3d9.log" rc; rc=$(cat "$O/$1.rc")
  if [ "$rc" = 0 ] && grep -q 'time limit reached' "$O/$1.log" && { [ -z "$2" ] || grep -qE "$2" "$l"; }; then echo "$1: ok"
  else echo "$1: FAIL (exit $rc, wanted \"$2\")"; fail=1; fi
  grep -hiE 'shader cache|cache file|Cache:|look-up' "$l" | sed 's/^/    /' | cut -c1-150; }
[ -e "$damaged" ] && cp "$damaged"/*.dxvk.* "$O/one/" && { start damaged "$O/one"; want damaged 'Damaged shader cache|look-up table|Created cache'
  start after "$O/one"; want after 'Found cache file'; }
start first "$O/two" & sleep 4; start second "$O/two"; wait
want first 'Created cache file'; want second 'in use by another process'
start third "$O/two"; want third 'Cache: [0-9]+ shaders'
exit $fail
