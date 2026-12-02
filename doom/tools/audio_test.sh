#!/bin/sh
# Record the audio test on one SID model. Usage: audio_test.sh <256|257> out.wav
cd "$(dirname "$0")/.."
pkill -x x64sc; sleep 1; rm -f "$2"
(tools/start_vice.sh -sound -sounddev coreaudio -soundvolume 8 -sidenginemodel "$1" -soundrecdev wav -soundrecarg "$2" > build/vice.log 2>&1 &)
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do nc -z 127.0.0.1 6502 2>/dev/null && break; sleep 1; done
sleep 5
./build/test_audio wads/freedoom-0.13.0/freedoom1.wad D_E1M1
pkill -x x64sc; sleep 1
