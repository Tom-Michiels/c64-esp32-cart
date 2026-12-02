#!/bin/sh
# Flash the bench program over the board's own USB port and print what it reports.
# Works without buttons once a program with its console on that port is running
# (the first time: hold BOOT, tap RESET, release BOOT; see flash_usb.sh).
# Build first:
#   idf.py -B build_usb -D SDKCONFIG=build_usb/sdkconfig -D "SDKCONFIG_DEFAULTS=sdkconfig.defaults;sdkconfig.usb" build
. "${IDF_PATH:-$HOME/esp/esp-idf}/export.sh" > /dev/null 2>&1
cd "$(dirname "$0")"
PORT=$(ls /dev/cu.usbmodem* 2>/dev/null | head -1)
[ -n "$PORT" ] || { echo "no board found"; exit 1; }
(cd build_usb && python -m esptool --chip esp32s3 -p "$PORT" -b 460800 --before default_reset --after hard_reset write_flash "@flash_args") 2>&1 \
    | tr '\r' '\n' | grep -E "verified|Hard reset|rror|fatal"
sleep 3
python - <<'PY'
import glob, serial, time
p = serial.Serial(glob.glob('/dev/cu.usbmodem*')[0], 115200, timeout=0.5)
end = time.time() + 12
while time.time() < end:
    line = p.readline()
    if line:
        print(line.decode("ascii", "replace").rstrip()[:220])
PY
