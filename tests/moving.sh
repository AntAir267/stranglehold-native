#!/bin/bash
# Was the engine still running at the end of a run? tests/moving.sh LOG (a run with SHOLD_TEST_PROGRESS=1)
# Frame counts can't say: during a movie the engine's render thread goes on presenting while the game
# itself is stuck. So the last "engine: N ticks, M frames" line must be from
# the run's last 150 frames (one is written every 50 ticks). Exit 0 yes, 1 no.
end=$(grep -oE 'frame limit [0-9]+ reached|time limit reached after [0-9]+ frames' "$1" | grep -oE '[0-9]+' | tail -1)
last=$(grep -oE 'engine: [0-9]+ ticks, [0-9]+ frames' "$1" | tail -1 | grep -oE '[0-9]+' | tail -1)
[ -n "$end" ] || { echo "FAIL: the run didn't reach its limit"; exit 1; }
[ "${last:-0}" -ge $((end - 150)) ] || { echo "FAIL: the engine's last tick line is at frame ${last:-none} of $end"; exit 1; }
echo "ok: engine ticking at frame $last of $end"
