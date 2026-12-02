# Doom for the C64 ESP32 cartridge (emulator prototype)

The first application for the cartridge in `../hardware`. The program files
keep the name `c64doom`: that is this Doom port, not the board.

The Doom engine runs outside the C64 (later: on an ESP32-S3 in a cartridge).
The C64 is the screen (VIC-II multicolour bitmap), the sound chip (SID) and
the keyboard/joystick. The cartridge writes straight into C64 memory; the
C64 program never copies data.

This prototype runs on a Mac against the VICE emulator. VICE's binary
monitor stands in for the cartridge: it lets the host process read and
write the emulated C64's memory once per frame.

## Run it

```
./run.sh                      # Freedoom phase 1, wads/freedoom-0.13.0/freedoom1.wad
./run.sh /path/to/DOOM1.WAD   # any Doom 1 IWAD
```

Controls (VICE's C64 keyboard, or a joystick in port 2):
W/S forward/back, A/D turn, `,` `.` strafe, CTRL or fire to shoot, SPACE to
use, SHIFT to run, 1-7 weapons, RETURN to confirm, RUN/STOP (Esc) for the menu.

Live play is silent. To hear the SID, record a session:

```
tools/record_audio.sh out.wav 6581 700 -iwad wads/freedoom-0.13.0/freedoom1.wad
```

Requirements: VICE 3.9 at `/Applications/vice-arm64-gtk3-3.9` (override with
`VICE=...`), `64tass`, a C compiler, Python 3 with numpy and Pillow for the
tools.

## Layout

| Path | What |
|---|---|
| `c64/c64doom.asm` | The C64 program: VIC setup, buffer flip, SID register copy, input scan, sample NMI |
| `host/cart/c64mem.h` | Memory layout shared by both sides |
| `host/cart/cart.h` | Bus access as the cartridge sees it; `cart_vice.c` is the emulator backend, `cart_bus.c` the one for the real cartridge (on the driver in `../firmware/core`) |
| `host/cart/link.c` | Per-frame service loop: video, audio, input. Becomes the ESP32 bus task |
| `host/convert/` | 320x200 true colour to C64 multicolour cells |
| `host/audio/audio.c` | MUS and MIDI music to three SID voices; effects to 4-bit samples |
| `host/audio/dg_sound.c`, `host/main_c64.c` | Glue to the Doom engine (doomgeneric) |
| `host/doomgeneric-src/` | Doom engine, unmodified third-party code (GPL) |
| `host/test_pattern.c`, `host/test_audio.c` | Transport and audio tests with known signals |
| `tools/` | VICE launcher, audio recording and analysis, converter preview |
| `recordings/` | Gameplay audio from both SID models, screenshots |
| `../hardware/` | The cartridge itself: KiCad board, Gerbers, parts list, build guide, use cases |

## What was measured

All in VICE 3.9, PAL C64.

- **Video:** 25.0-25.1 frames per second with the C64 at 100% of real speed.
  10,364 bytes are written per video frame; the largest burst in a single
  C64 frame is 9,277 bytes.
- **Input:** joystick states injected into the emulated control port opened
  the menu, chose a skill level, started E1M1 and moved the player
  (`recordings/gameplay_in_vice.png`). The keyboard path uses the same scan
  routine but was not exercised automatically.
- **Music:** a C major scale sent as MUS data was recorded from the emulated
  SID at 262, 294, 330, 350, 392, 440, 494 and 524 Hz. Freedoom's MIDI songs
  play through the same arranger.
- **Effects:** a 440 Hz test tone through the sample channel is as loud as
  the music on a 6581 and about seven times weaker on an 8580.

## On the cartridge (simulation)

`cart_bus.c` and the C64 program built with `-D CART=1` (it then announces
its sync point with a write to `$DE00`) run in the system simulation of the
rev D board (`../sim`, test `doom`), with test pictures instead of Doom's:
25.0 pictures a second, the largest burst 9,351 bytes, colour memory
complete 42 raster lines after the switch, the C64's processor halted 29 %
of the time.

One thing differs from the emulator: while the cartridge holds the bus the
C64's processor stands still, and so does its sample player. The link
therefore plays the samples itself during that time (`cart_set_tick` in
`cart.h`). Without it only 73 % of the samples were played, with pauses of
10 ms.

## Known limits

- **No live sound in the emulator.** With an audio device open, every
  monitor stop costs VICE about 50 ms and the C64 runs at 41% speed. Live
  play therefore runs with sound off and the host paces the emulator;
  recordings are made in C64 time. This is a limit of the stand-in
  cartridge, not of the design.
- **Effects are faint on an 8580 SID** (C64C boards). Options: the
  "digiboost" resistor mod, a different sample technique, or feeding the
  cartridge's own DAC into the SID's EXT IN.
- **Effects duck the music.** Samples use the SID volume register, so the
  music drops to about half volume while an effect plays.
- **Picture:** three colours plus black per 4x8 cell from a fixed 16-colour
  palette. Reds turn brown, the status bar digits and red menu text are hard
  to read, and full-screen damage flashes become a single-colour frame.
- **Music arrangement** is three voices picked from whatever the song plays
  (highest note, lowest note, arpeggio or drums). It was checked for pitch
  and timing, not judged by ear.

## The real cartridge

A board design (rev C, untested) is in `../hardware/`: 19 SOIC/SOP chips on
both sides of a 58.4 x 100 mm four-layer board, three push buttons and a
plug-in ESP32-S3 dev board, with Gerbers ready for JLCPCB.
Besides writing into C64 memory it can read it, emulate cartridge ROM and
answer I/O accesses, so it is meant as a general ESP32 cartridge, not only
for Doom: see `../hardware/USECASES.md` and `../hardware/README.md`. No firmware
exists for it yet. What the emulator prototype tells us about the Doom job:

- **DMA budget.** A PAL frame has 19,656 CPU cycles and DMA moves one byte
  per cycle. One video frame (10,364 bytes) every two C64 frames halts the
  CPU for about 27% of the time. Spread evenly, that is about 30 bytes per
  raster line.
- **Colour RAM** cannot be double-buffered. The link writes its 1,000 bytes
  right after the buffer flip, at the start of the bottom border; on
  hardware this has to finish before the raster reaches the picture again
  (about 110 lines later).
- **Sample timing.** DMA halts the CPU and delays the sample NMI. Either
  keep DMA bursts short and regular, or let the cartridge write `$d418`
  itself and drop the NMI.
- **Hardware.** The ESP32-S3 cannot do cycle-exact DMA on a 5 V bus on its
  own. The board solves this with latches and a few gates: the ESP32
  loads address and data at its own pace and the logic performs one
  correctly timed write cycle per byte (respecting the VIC's BA line).
- **Porting.** `convert/`, `audio/audio.c` and `link.c` use only C, pthreads
  and a clock. The converter keeps a 64 KB lookup table and one 32,000-byte
  work buffer. Its speed on the ESP32-S3 has not been measured.
