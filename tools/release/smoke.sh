#!/bin/bash
# The packager's smoke test: tests/smoke.sh's run (the menus reached with the pad's images, the engine still moving at
# the end) with the program and the controller data the setup made. SMOKE_BIN: the program; GAME; PAD_DATA: the
# StrangleholdGame folder in the player's user folder.
cd "$(dirname "$0")/../.." || exit 1
O=work/smoke; rm -rf "$O"; mkdir -p "$O/user" "$O/cache"
cp -r "$PAD_DATA" "$O/user/" || { echo "smoke: FAIL: no controller data in the user folder"; exit 1; }
echo "skip_intro = on" > "$O/user/options.txt"
export SDL_VIDEODRIVER=offscreen
DXVK_SHADER_CACHE_PATH="$PWD/$O/cache" SHOLD_TEST_PROGRESS=1 SHOLD_PACE=20 SHOLD_PAD="1300:START*6" SHOLD_SHOT=1290,1390 \
  timeout 600 "$SMOKE_BIN" --game "$GAME" --user "$PWD/$O/user" --hidden --log input --frames 1450 --seconds 500 > "$O/run.log" 2>&1
rc=$?; bad=
[ $rc = 0 ] || bad="exit $rc"
for want in "packages: WooEngineInfo.xxx checked" "menus: Xbox button images shown" "frame limit 1450 reached"; do
  grep -q "$want" "$O/run.log" || bad="$bad; no \"$want\""
done
moving=$(tests/moving.sh "$O/run.log") || bad="$bad; $moving"
tests/run_check.sh "$O/run.log" --dumps "$O/user" --min-dumps 2 --min-moving 2 --fail "not implemented|no live function" \
  > "$O/check.txt" 2>&1 || bad="$bad; run-check: $(tail -1 "$O/check.txt")"
[ -z "$bad" ] && { echo "smoke: ok (1450 frames, 2 different pictures, $moving)"; exit 0; }
tail -5 "$O/run.log"; echo "smoke: FAIL: $bad"; exit 1
