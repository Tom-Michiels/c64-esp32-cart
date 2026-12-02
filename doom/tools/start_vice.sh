#!/bin/sh
# Start the PAL C64 emulator with the stub program and the binary monitor
# (the "virtual cartridge port") on 127.0.0.1:6502. Extra args go to x64sc.
#
# Sound is off by default: with an audio device active, every monitor stop
# costs VICE about 50 ms and the C64 runs at under half speed. Use
# tools/record_audio.sh to hear what the SID plays.
VICE=${VICE:-/Applications/vice-arm64-gtk3-3.9/bin/x64sc}
cd "$(dirname "$0")/.."
# Fixed palette and no CRT filter, so the picture matches what the converter
# was tuned against (pass "-VICIIpalette colodore" to compare).
exec "$VICE" -pal +sound -VICIIextpal -VICIIpalette pepto-pal -VICIIfilter 0 -binarymonitor -binarymonitoraddress ip4://127.0.0.1:6502 \
     -autostartprgmode 1 "$@" -autostart build/c64doom.prg
