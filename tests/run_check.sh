#!/bin/bash
# Did a run crash, or keep drawing one picture? Exit 0 = no.
#   tests/run_check.sh LOG --dumps DIR --min-dumps N --min-moving N --fail RE
# DIR's shot_*.png: at least --min-dumps of them, and --min-moving different ones. (RUN_CHECK names
# another program that takes the same options.) A game that hangs is tests/moving.sh's to find.
log=$1; shift; dir=; dumps=1; moving=2; also='$^'
while [ $# -ge 2 ]; do
  case $1 in
    --dumps) dir=$2 ;; --min-dumps) dumps=$2 ;; --min-moving) moving=$2 ;; --fail) also=$2 ;;
    *) echo "run_check: FAIL: unknown option $1"; exit 1 ;;
  esac; shift 2
done
[ -s "$log" ] || { echo "run_check: FAIL: no log $log"; exit 1; }
l=$(grep -m1 -aE "FATAL: |Segmentation fault|AddressSanitizer:|$also" "$log") && { echo "run_check: FAIL: $l"; exit 1; }
n=$(ls "$dir"/shot_*.png 2>/dev/null | wc -l)
d=$(sha256sum "$dir"/shot_*.png 2>/dev/null | cut -d' ' -f1 | sort -u | wc -l)
[ "$n" -ge "$dumps" ] && [ "$d" -ge "$moving" ] || { echo "run_check: FAIL: $n pictures ($dumps wanted), $d different ($moving wanted)"; exit 1; }
echo "run_check: ok ($n pictures, $d different)"
