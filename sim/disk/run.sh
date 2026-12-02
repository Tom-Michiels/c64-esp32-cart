#!/bin/sh
# Disk archiving proof: make a test disk, let the C64 program copy it block by
# block from an emulated 1541 (full drive emulation), compare the copy.
#   sim/disk/run.sh        (needs VICE 3.9 and 64tass; opens a VICE window for about a minute)
VICE=${VICE:-/Applications/vice-arm64-gtk3-3.9/bin}
cd "$(dirname "$0")"
B=../build/disk
mkdir -p $B
64tass -a -q --cbm-prg -o $B/diskcopy.prg diskcopy.asm || exit 1
cc -O2 -Wall -Wextra -o $B/diskhost diskhost.c ../../doom/host/cart/cart_vice.c || exit 1

# a disk with three files of known content, most of it in use
python3 - "$B" <<'PY'
import random, sys
rnd = random.Random(64)
for name, size in (("one", 61000), ("two", 47000), ("three", 30500)):
    open("%s/%s.prg" % (sys.argv[1], name), "wb").write(bytes([1, 8]) + bytes(rnd.randrange(256) for _ in range(size)))
PY
rm -f $B/test.d64 $B/copy.d64
"$VICE/c1541" -format "archive test,a1" d64 $B/test.d64 -write $B/one.prg one -write $B/two.prg two -write $B/three.prg three > $B/c1541.log 2>&1 || exit 1
"$VICE/c1541" $B/test.d64 -list | tail -5

pkill -x x64sc 2>/dev/null; sleep 1
"$VICE/x64sc" -pal +sound -warp +autostart-warp -drive8type 1541 -drive8truedrive +virtualdev8 -8 $B/test.d64 \
    -binarymonitor -binarymonitoraddress ip4://127.0.0.1:6502 -autostartprgmode 1 +autostart-handle-tde \
    -autostart $B/diskcopy.prg > $B/vice.log 2>&1 &
VICE_PID=$!
trap 'kill $VICE_PID 2>/dev/null; pkill -x x64sc 2>/dev/null' EXIT INT TERM
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do nc -z 127.0.0.1 6502 2>/dev/null && break; sleep 1; done
$B/diskhost $B/test.d64 $B/copy.d64
