#!/bin/bash
# Field of view and wide screens: the Video Options row steps the choice and keeps it; the first
# level at the game's own view and wider, zooming in proportion; a screen wider than 16:9 (menus and
# play). Five runs side by side, each with its own user folder and shader cache.
#   tests/fov_check.sh <out dir> [binary]
set -u
cd "$(dirname "$0")/.."
[ -e tests/farm.sh ] && . tests/farm.sh
out=$1; bin=${2:-build/stranglehold}; py=${PY:-python3}
mkdir -p "$out" "$out.users"
ui="$out.users/ui"
mkdir -p "$ui"
"$py" tools/screenset.py patch "${GAME:-$HOME/.local/share/stranglehold-native/game}/StrangleholdGame/CookedPC/ui_shell.xxx" "$ui/ui_shell.xxx" \
  controlconfig-pad footers-visible video-apply-icon main-exit-y video-aniso video-fov || exit 1
export SHOLD_PACE=20 SHOLD_FOV_LOG=1
fresh() { mkdir -p "$out.users/cache_$1"; export DXVK_SHADER_CACHE_PATH="$PWD/$out.users/cache_$1"
  rsync -a "work/base_$2_user/" "$out.users/$1/"; cp "$ui/ui_shell.xxx" "$out.users/$1/StrangleholdGame/CookedPC/"; }
D=DOWN*4 R=RIGHT*4
menu="1300:START*6,1400:$D,1440:$D,1480:$D,1520:$D,1560:$D,1600:$D,1640:A*6,1760:$D,1800:$D,1840:A*6,2000:$D,2040:$D,2080:$D,2120:$D,2200:$R,2240:$R,2280:$R,2320:$R"
play="500:START*6,560:A*6,1100:A*6,1250:RS*6,1400:LT=32767*60,1520:RX=24000*30"
shots=1080,1240,1330,1440,1600
( fresh menu menu; SHOLD_PAD="$menu" SHOLD_SHOT=2170,2380 timeout 220 "$bin" --user "$out.users/menu" --hidden --seconds 140 > "$out/menu.log" 2>&1 ) &
( fresh menuwide menu; SHOLD_TEST_RES=2560x1080 SHOLD_PAD="$menu" SHOLD_SHOT=1390,2380 timeout 220 "$bin" --user "$out.users/menuwide" --hidden --seconds 140 > "$out/menuwide.log" 2>&1 ) &
( fresh play0 play; SHOLD_PAD="$play" SHOLD_SHOT=$shots timeout 200 "$bin" --user "$out.users/play0" --hidden --seconds 105 > "$out/play0.log" 2>&1 ) &
( fresh play20 play; echo "field_of_view = 20" >> "$out.users/play20/options.txt"; SHOLD_PAD="$play" SHOLD_SHOT=$shots timeout 200 "$bin" --user "$out.users/play20" --hidden --seconds 105 > "$out/play20.log" 2>&1 ) &
( fresh playwide play; SHOLD_TEST_RES=2560x1080 SHOLD_PAD="$play" SHOLD_SHOT=$shots timeout 200 "$bin" --user "$out.users/playwide" --hidden --seconds 105 > "$out/playwide.log" 2>&1 ) &
wait
python3 - "$out" <<'PY'
import sys, glob, os
from PIL import Image
out = sys.argv[1]
for s in sorted(glob.glob(out + '.users/*/shot_*.png')):
    im = Image.open(s); W, H = im.size
    im.convert('RGB').resize((960, int(960 * H / W))).save(out + '/' + os.path.basename(os.path.dirname(s)) + '_' + os.path.basename(s))
PY
bad=0
for r in menu menuwide play0 play20 playwide; do
  grep -qE 'time limit reached after [0-9]+ frames$' "$out/$r.log" && ! grep -qE 'FATAL|not implemented' "$out/$r.log" && echo "$r ok: $(grep -oE 'after [0-9]+ frames' "$out/$r.log")" || { echo "$r FAIL: $(tail -1 "$out/$r.log" | cut -c1-150)"; bad=1; }
done
grep -q '^field_of_view = 20' "$out.users/menu/options.txt" && echo "row ok: four steps, kept as 20" || { echo "row FAIL: $(grep field_of_view "$out.users/menu/options.txt")"; bad=1; }
for r in menuwide playwide; do grep -q 'the 16:9 layout' "$out/$r.log" && echo "$r ok: 16:9 layout" || { echo "$r FAIL: no 16:9 layout"; bad=1; }; done
for v in "play0 1.000" "play20 1.502" "playwide 1.333"; do set -- $v
  grep -q "fov: 50.00.*tangent x$2" "$out/$1.log" && echo "$1 ok: view x$2" || { echo "$1 FAIL: view not x$2"; bad=1; }; done
for r in play0 play20 playwide; do echo "== $r"; grep -E 'fov:|present param' "$out/$r.log" | sed -E 's/^ *([0-9.]+) \[[0-9]+\] /\1 /' | head -14; done
exit $bad
