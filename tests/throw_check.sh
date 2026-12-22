#!/bin/bash
# The forced C++ throw inside 0x718e90's try (game.c try_throw), on the menu route.
#   tests/throw_check.sh <out dir>
set -u
cd "$(dirname "$0")/.."
out=$1; mkdir -p "$out" "$out.users"; rsync -a work/base_menu_user/ "$out.users/user/"
mkdir -p "$out.users/cache"; export DXVK_SHADER_CACHE_PATH="$PWD/$out.users/cache"   # (never the player's)
export SHOLD_PACE=20 SHOLD_TEST_THROW=1 SHOLD_TEST_THROW_TYPE=wstr
SHOLD_PAD="1300:START*6,1400:DOWN*4,1440:DOWN*4,1480:DOWN*4,1520:DOWN*4,1560:DOWN*4,1600:DOWN*4,1640:A*6,1760:A*6" \
SHOLD_SHOT=1390,1890 timeout 200 ${2:-build/stranglehold} --user "$out.users/user" --hidden --seconds 110 > "$out/run.log" 2>&1
echo "exit $?"
grep -hE "test throw|exception|handled|FATAL|time limit|present param" "$out/run.log" | sed -E 's/^ *([0-9.]+) \[[0-9-]+\] /\1 /' | head -12 | cut -c1-160
