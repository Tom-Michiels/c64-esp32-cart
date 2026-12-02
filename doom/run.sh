#!/bin/sh
# Play Doom on the emulated C64.
#   ./run.sh [wad file] [host options...]
# Starts VICE with the C64 stub program, then the Doom host that plays the
# part of the cartridge. Close the VICE window or press Ctrl-C to stop.
#
# Controls (C64 keyboard as mapped by VICE, or a joystick in port 2):
#   W/S forward/back   A/D turn   , . strafe   CTRL or fire button: shoot
#   SPACE use/open     SHIFT run  1-7 weapons  RETURN confirm  RUN/STOP (Esc) menu
cd "$(dirname "$0")"
WAD=${1:-wads/freedoom-0.13.0/freedoom1.wad}
[ $# -gt 0 ] && shift
make -s all || exit 1
[ -f "$WAD" ] || { echo "WAD file not found: $WAD"; exit 1; }
pkill -x x64sc 2>/dev/null; sleep 1
tools/start_vice.sh > build/vice.log 2>&1 &
VICE_PID=$!
trap 'kill $VICE_PID 2>/dev/null; pkill -x x64sc 2>/dev/null' EXIT INT TERM
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do nc -z 127.0.0.1 6502 2>/dev/null && break; sleep 1; done
sleep 4
./build/c64doom-host -iwad "$WAD" "$@"
