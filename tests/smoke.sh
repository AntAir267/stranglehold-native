#!/bin/bash
# The short check for the farm and the toolkit's release check (.t7-needs smoke): build, make a user
# folder from the game files, start off-screen, press Start with a scripted pad and look at the log.
# Exit 0 only when the menus were reached with the pad's images, with frames still being drawn to the
# end. SHOLD_TEST_FREEZE=1000 forces a freeze, which must FAIL.
cd "$(dirname "$0")/.." || exit 1
# a scratch copy (t7 cross-check) lacks the git-ignored libraries: link them from the main checkout
M=$HOME/DevWork/stranglehold-native
for l in third_party/sdl3 third_party/dxvk-native; do
  [ -e "$l" ] || [ ! -e "$M/$l" ] || ln -s "$M/$l" "$l"
done
GAME=${GAME:-$HOME/.local/share/stranglehold-native/game}
PY=${PY:-$(for p in .venv/bin/python "$HOME/DevWork/etm-native/.venv/bin/python" python3; do
  "$p" -c 'import capstone' 2>/dev/null && echo "$p" && break; done)}
O=${SMOKE_OUT:-work/smoke}; mkdir -p work; rm -rf "$O"; mkdir -p "$O"
make GAME="$GAME" PY="$PY" JOBS="${T7_JOBS:-4}" build/stranglehold build/lib/libSDL3.so.0 \
  build/lib/libdxvk_d3d9.so.0 > "$O/make.log" 2>&1 || { echo "smoke: build failed ($O/make.log)"; exit 1; }
"$PY" tools/upkpatch.py "$GAME" "$O/user" > "$O/patch.log" 2>&1 || { echo "smoke: pad data failed ($O/patch.log)"; exit 1; }
echo "skip_intro = on" > "$O/user/options.txt"   # (a new folder plays about 75 s of logo movies first)
# (frame numbers timed for 20 frames a second, as tests/baseline.sh) The run must get to frame
# 1450 itself, about 75 s (longer on a busy PC: the shader cache starts empty), with the engine still ticking then (tests/moving.sh)
[ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ] || export SDL_VIDEODRIVER=offscreen
mkdir -p "$O/cache"   # (its own shader cache: two copies writing one damage it, and the default is the player's)
DXVK_SHADER_CACHE_PATH="$PWD/$O/cache" SHOLD_TEST_PROGRESS=1 SHOLD_PACE=20 SHOLD_PAD="1300:START*6" SHOLD_SHOT=1290,1390 \
  timeout 260 build/stranglehold --user "$O/user" --hidden --log input --frames 1450 --seconds "${SMOKE_SECONDS:-240}" > "$O/run.log" 2>&1
rc=$?; bad=
[ $rc = 0 ] || bad="exit $rc"
for want in "packages: WooEngineInfo.xxx checked" "menus: Xbox button images shown" "frame limit 1450 reached"; do
  grep -q "$want" "$O/run.log" || bad="$bad; no \"$want\""
done
moving=$(tests/moving.sh "$O/run.log") || bad="$bad; $moving"
# the farm's shared check: crash lines, and two different pictures (the title, then the main menu)
"$HOME"/DevWork/Games/tools/run-check "$O/run.log" --dumps "$O/user" --min-dumps 2 --min-moving 2 \
  --fail "not implemented|no live function" > "$O/check.txt" 2>&1 || bad="$bad; run-check: $(tail -1 "$O/check.txt")"
[ -z "$bad" ] && { echo "smoke: ok (1450 frames, 2 different pictures, $moving)"; exit 0; }
echo "smoke: FAIL: $bad ($O/run.log)"; exit 1
