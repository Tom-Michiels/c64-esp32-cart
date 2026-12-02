#!/usr/bin/env python3
"""Measure a recording of tools/audio_test.sh: scale pitches, sine level, music."""
import sys, wave
import numpy as np

def load(path):
    w = wave.open(path); sr = w.getframerate()
    d = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
    if w.getnchannels() == 2: d = d.reshape(-1, 2).mean(axis=1)
    return d, sr

def spectrum(seg, sr):
    seg = seg - seg.mean()
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) / len(seg) * 4
    return np.fft.rfftfreq(len(seg), 1 / sr), sp

def fundamental(seg, sr, lo=100, hi=1200):
    f, sp = spectrum(seg, sr)
    m = (f >= lo) & (f <= hi)
    return f[m][np.argmax(sp[m])], sp[m].max()

d, sr = load(sys.argv[1])
env = np.array([np.abs(d[i:i + sr // 20] - d[i:i + sr // 20].mean()).max() for i in range(0, len(d) - sr // 20, sr // 20)])
print(f"length {len(d)/sr:.1f}s, peak {int(np.abs(d).max())}")
on = np.argmax(env > 0.25 * env.max()) / 20.0
print(f"first sound at {on:.2f}s")
want = [261.6, 293.7, 329.6, 349.2, 392.0, 440.0, 493.9, 523.3]
print("scale:")
for i, wf in enumerate(want):
    a = int((on + 0.1 + i * 0.507) * sr)
    f0, amp = fundamental(d[a:a + int(0.3 * sr)], sr)
    print(f"  note {i}: expected {wf:6.1f} Hz, measured {f0:6.1f} Hz, level {amp:6.1f}")
print("sine through the sample channel (expected 440 Hz):")
a = int((on + 4.6) * sr)
f, sp = spectrum(d[a:a + sr], sr)
k = np.argmax(sp[(f > 100)]) + np.argmax(f > 100)
print(f"  strongest {f[k]:.0f} Hz, level {sp[k]:.1f}; rms {np.sqrt(((d[a:a+sr]-d[a:a+sr].mean())**2).mean()):.1f}")
a = int((on + 8.0) * sr)
seg = d[a:a + 4 * sr]
print(f"music only: rms {np.sqrt(((seg-seg.mean())**2).mean()):.1f}")
f, sp = spectrum(seg, sr)
top = np.argsort(sp)[-8:][::-1]
print("  strongest partials:", ", ".join(f"{f[i]:.0f}Hz" for i in top))
a = int((on + 13.5) * sr)
if a + 4 * sr < len(d):
    seg = d[a:a + 4 * sr]
    f, sp = spectrum(seg, sr)
    k = np.argmin(np.abs(f - 440))
    print(f"music + sine bursts: rms {np.sqrt(((seg-seg.mean())**2).mean()):.1f}, 440 Hz level {sp[k-2:k+3].max():.1f}")
else:
    print("recording ends before the music + sine section")
