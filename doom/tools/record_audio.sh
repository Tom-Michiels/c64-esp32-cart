#!/bin/sh
# Record what the emulated SID plays during a Doom session to a WAV file.
#
# VICE only records while a real audio device is open, and with one open it
# runs at under half speed (see start_vice.sh). So this runs the game on the
# C64's clock (--c64-clock): slow to watch, but the recording is exactly what
# a real machine would play. Playback volume is kept low while recording and
# the file is normalised afterwards.
#
# Usage: record_audio.sh out.wav <6581|8580> <doom frames> [host options...]
cd "$(dirname "$0")/.."
OUT=$1; MODEL=$2; FRAMES=$3; shift 3
case "$MODEL" in 6581) ENGINE=256 ;; 8580) ENGINE=257 ;; *) echo "model must be 6581 or 8580"; exit 1 ;; esac
pkill -x x64sc; sleep 1; rm -f "$OUT"
(tools/start_vice.sh -sound -sounddev coreaudio -soundvolume 8 -sidenginemodel $ENGINE \
    -controlport2device 37 -soundrecdev wav -soundrecarg "$OUT" > build/vice.log 2>&1 &)
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do nc -z 127.0.0.1 6502 2>/dev/null && break; sleep 1; done
sleep 5
./build/c64doom-host --c64-clock --frames "$FRAMES" "$@" > build/host.log 2>&1
pkill -x x64sc; sleep 1
python3 - "$OUT" <<'PY'
import sys, wave
import numpy as np
w = wave.open(sys.argv[1]); p = w.getparams()
d = np.frombuffer(w.readframes(p.nframes), dtype=np.int16).astype(float)
w.close()
d = d[int(0.5 * p.framerate):]                     # drop the power-on click
peak = np.abs(d).max() or 1.0
out = wave.open(sys.argv[1], "wb"); out.setparams(p)
out.writeframes((d * (0.8 * 32767 / peak)).astype(np.int16).tobytes()); out.close()
print(f"{sys.argv[1]}: {len(d)/p.framerate:.1f} s, normalised (recorded peak was {int(peak)})")
PY
