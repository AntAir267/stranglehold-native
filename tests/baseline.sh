#!/bin/bash
# Scripted real-time checks (no deterministic mode works for this game: --test deadlocks with
# UE3's threads), each from a pristine copy of a test user folder, so runs before and after a
# change can be compared shot by shot and log line by log line.
#   tests/baseline.sh <new out dir> [binary]
# The user folders (work/base_menu_user, work/base_play_user) hold patched game data, so they aren't
# in the repo: made with tools/upkpatch.py plus a saved profile (play: a save in the first level).
set -u
# Frames no faster than 20 a second (SHOLD_PACE): the inputs below are frame numbers timed for the
# 20 fps a compositor held the hidden window to; since AntiStatic v0.2.16 the bridge presents a
# hidden window without waiting, so the pace keeps the scripts where they were.
export SHOLD_PACE=20 SHOLD_TEST_PROGRESS=1
cd "$(dirname "$0")/.."
[ -e tests/farm.sh ] && . tests/farm.sh   # (the maintainer's own machines; not in the public copy)
out=$1; bin=${2:-build/stranglehold}
mkdir -p "$out"
mkdir -p "$out.users"
# (10 s more than the scripts need: an empty shader cache on a busy PC loads up to 6 s slower)
# each run has its own shader cache: these run side by side, and two copies writing one cache damage it
# (the next start then takes all the memory); the default place is also the player's own
fresh() { mkdir -p "$out.users/cache_$1"; export DXVK_SHADER_CACHE_PATH="$PWD/$out.users/cache_$1"; rsync -a "work/base_$2_user/" "$out.users/user_$1/"; }
# R1 menus with the pad: main menu, Settings footer, 360 Control Config, Video Options footer
( fresh menu menu
SHOLD_PAD="1300:START*6,1400:DOWN*4,1440:DOWN*4,1480:DOWN*4,1520:DOWN*4,1560:DOWN*4,1600:DOWN*4,1640:A*6,1760:A*6,1940:B*6,2060:DOWN*4,2100:DOWN*4,2140:A*6" \
SHOLD_SHOT=1390,1740,1890,2260 timeout 200 "$bin" --user "$out.users/user_menu" --hidden --seconds 145 --log input > "$out/r1_menu.log" 2>&1
echo "r1 exit $?" ) &
# R2 menus with the keyboard: the PC Control Config (key remapping) screen
( fresh keys menu
SHOLD_KEYS="1300:Enter,1400:Down,1440:Down,1480:Down,1520:Down,1560:Down,1600:Down,1640:Enter,1760:Enter" \
SHOLD_SHOT=1740,1890 timeout 180 "$bin" --user "$out.users/user_keys" --hidden --seconds 115 > "$out/r2_keys.log" 2>&1
echo "r2 exit $?" ) &
# R3 into the first level with the pad: tutorial prompt, play, fire (rumble), sound, frame times
( fresh play play
SHOLD_PAD="500:START*6,560:A*6,1100:A*6,1200:LY=-32767*150,1420:RX=24000*50,1500:RT=32767*80" \
SHOLD_SHOT=1000,1400,1560 SHOLD_FRAME_TIMES=1 SHOLD_SOUND_WAV="$PWD/$out/r3.wav" \
timeout 180 "$bin" --user "$out.users/user_play" --hidden --seconds 110 --log input > "$out/r3_play.log" 2>&1
echo "r3 exit $?" ) &
wait   # (the three routes are independent: side by side)
python3 - "$out" <<'PY'
import sys, glob, os, wave, struct, math
from PIL import Image
out = sys.argv[1]
for s in sorted(glob.glob(out + '.users/user_*/shot_*.png')):
    im = Image.open(s); W, H = im.size
    im.convert('RGB').resize((640, int(640 * H / W))).save(out + '/' + os.path.basename(os.path.dirname(s))[5:] + '_' + os.path.basename(s))
w = wave.open(out + '/r3.wav'); sr = w.getframerate(); n = w.getnframes(); rms = []
for t in range(0, n, sr * 10):
    w.setpos(t); d = w.readframes(min(sr * 10, n - t)); v = struct.unpack('<%dh' % (len(d) // 2), d)[::11]
    rms.append(round(math.sqrt(sum(x * x for x in v) / max(1, len(v)))))
print('r3 sound rms per 10 s:', rms)
PY
grep -hE "menus:|packages:|prompts:|rumble:|present param|frames [0-9]+:|time limit|exit requested|FATAL" "$out"/r*.log | sed -E 's/^ *[0-9.]+ \[[0-9]+\] //' | cut -c1-110 | sort | uniq -c | sort -k2 > "$out/summary.txt"
# a hang or no new frames fails the route (as the smoke test): enough frames, every shot, and the
# shots of a route not all the same picture
bad=0
check() { # name, log, user folder, fewest frames, shots
  n=$(grep -oE 'time limit reached after [0-9]+ frames$' "$2" | grep -oE '[0-9]+' | tail -1)
  "${RUN_CHECK:-tests/run_check.sh}" "$2" --dumps "$3" --min-dumps $5 --min-moving 2 --fail "not implemented|no live function" > "$2.check" 2>&1 \
    && [ "${n:-0}" -ge $4 ] && tests/moving.sh "$2" > "$2.moving" && { echo "$1 ok: $n frames, $5 shots"; return; }
  echo "$1 FAIL: ${n:-no} frames (at least $4 wanted); $(tail -1 "$2.check") $(cat "$2.moving" 2>/dev/null)"; bad=1; }
check r1 "$out/r1_menu.log" "$out.users/user_menu" 2350 4
check r2 "$out/r2_keys.log" "$out.users/user_keys" 1900 2
check r3 "$out/r3_play.log" "$out.users/user_play" 1650 3
exit $bad
