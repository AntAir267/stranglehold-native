#!/bin/bash
# tools/release/build.sh TARGET STAGE: Stranglehold's hook for the AntTools packager (AntTools release/hooks/antistatic.sh)
set -euo pipefail
TK=third_party/antistatic
PROGRAM=stranglehold
DXVK=stranglehold
RT_OBJS=("build/obj/rt_*.o" "build/obj/tk_*.o")     # (and "build/obj/dc_*.o" once runtime/decomp has files)
HEADERS=($TK/runtime/cpu/*.h $TK/runtime/win32/runtime.h runtime/port.h)
BUILDS=(builds/gog.py)
INCLUDES=(runtime $TK/runtime/win32 $TK/runtime/cpu)
GEN_FLAGS="-frounding-math -O2 -w -DCPU_FAST_MEM"
MAKE_ARGS=()
LINK_LIBS=(-lz)
. "$ANT_REL_HOOKS/antistatic.sh"
# the controller data, made on the player's computer (tools/pad_data.py), with our own LZO instead of the system's
"$Z" cc -target "$T" $ANT_REL_PREFIX_MAP -O2 -shared -fPIC -s -o "$B/lib/liblzo1x.so" tools/lzo1x.c
cp tools/{pad_data,upkpatch,upkparse,upkdecomp,screenset,coalesced}.py "$B/tools/"
