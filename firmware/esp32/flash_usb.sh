#!/bin/sh
# Flash the bench program through the dev board's own USB port (the one
# labelled USB) and print what it reports.
#   1. idf.py -B build_usb -D SDKCONFIG=build_usb/sdkconfig -D "SDKCONFIG_DEFAULTS=sdkconfig.defaults;sdkconfig.usb" build
#   2. ./flash_usb.sh          then: hold BOOT, tap RESET, release BOOT
# It waits up to nine minutes for the chip to show up in flashing mode.
. "${IDF_PATH:-$HOME/esp/esp-idf}/export.sh" > /dev/null 2>&1
cd "$(dirname "$0")"
n=0
until ioreg -p IOUSB -l -w 0 2>/dev/null | grep -q '"idProduct" = 4097'; do      # 0x1001: the chip's flashing mode
    n=$((n+1)); [ $n -gt 270 ] && { echo "the board did not enter flashing mode"; exit 1; }
    sleep 2
done
sleep 1
PORT=$(ls /dev/cu.usbmodem* 2>/dev/null | head -1)
echo "flashing mode on $PORT"
(cd build_usb && python -m esptool --chip esp32s3 -p "$PORT" -b 460800 --before default_reset --after hard_reset write_flash "@flash_args") 2>&1 | tail -8 || exit 1
sleep 3
PORT=$(ls /dev/cu.usbmodem* 2>/dev/null | head -1)
echo "reading from $PORT"
python - "$PORT" <<'PY'
import serial, sys, time
p = serial.Serial(sys.argv[1], 115200, timeout=0.5)
end = time.time() + 22
while time.time() < end:
    line = p.readline()
    if line:
        print(line.decode("ascii", "replace").rstrip())
PY
