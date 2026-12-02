# c64doom cartridge, rev A

A C64 expansion-port cartridge that lets a plug-in ESP32-S3 dev board write
straight into the C64's memory (DMA). Ten SOIC logic chips, a handful of 0805
parts, three resistor networks and two pin sockets: no fine-pitch parts, no
programmable logic.

**Status: untested prototype.** What has been checked:

- KiCad's design rule check on the routed board: 0 violations, 0 unconnected
  items (`./build.sh export` repeats it).
- The control logic, simulated gate by gate from the same netlist the board
  is built from (`python3 sim_logic.py 60`): over 60 randomised runs every
  strobed byte produced exactly one full-length write cycle, `/DMA` only
  changed while PHI2 was low, and no cycle started while the VIC held the bus.
- Chip pin numbers, against KiCad's symbol library.

What has not: no board has been built, the firmware for it does not exist
yet, and the timing margins below are calculated, not measured. Order the
minimum quantity and expect a rev B.

## Files

| File | What |
|---|---|
| `out/c64doom-cart-revA-gerbers.zip` | Upload this to JLCPCB |
| `cart.kicad_pcb`, `cart.kicad_pro`, `cart.kicad_dru` | The board, opens in KiCad 9 |
| `CONNECTIONS.md` | The schematic as tables: every chip pin by pin, every net |
| `BOM.csv` | Parts list |
| `out/board_top.png`, `out/board_bottom.png` | Renders |
| `netlist.py` | The circuit as data; everything else is generated from it |
| `gen_board.py`, `route.py`, `gen_docs.py`, `build.sh` | Regenerate board, routing, docs, Gerbers |
| `sim_logic.py`, `check_drc.py` | Logic simulation, design rule summary |
| `tools/freerouting-1.9.0.jar` | The autorouter (release 2.1.0 wrote incomplete results for this board) |

There is no drawn schematic. `CONNECTIONS.md` and the logic description below
take its place.

## Ordering from JLCPCB

Upload `out/c64doom-cart-revA-gerbers.zip` at jlcpcb.com and set:

| Option | Value |
|---|---|
| Layers | 2 |
| Dimensions | 68 x 99 mm (detected from the file) |
| PCB thickness | **1.6 mm** (the C64 connector needs this) |
| Surface finish | **ENIG** |
| Gold fingers | **Yes**, chamfer 30 degrees |
| Everything else | defaults; any colour |

The board uses 0.2 mm tracks, 0.17 mm clearances and 0.6 mm vias with
0.3 mm holes, all inside JLCPCB's standard 2-layer limits. The fingers stop
0.2 mm short of the board edge.

HASL instead of ENIG also works electrically and is cheaper, but the finish
on the fingers wears faster. Do not order PCB assembly: the parts list has
no JLCPCB part numbers and the board is meant to be soldered by hand.

## Building it

Solder in this order (lowest parts first):

1. The ten SOIC chips. Pin 1 is marked with a dot and a small triangle on
   the silkscreen. U9 and U10 are the two **3.3 V** parts (74LVC): do not
   swap them with the 5 V chips.
2. 0805 capacitors and resistors, D1 (stripe towards the right, as printed),
   the LED. The ten small capacitors right next to the chips have no
   printed name: they are all 100 nF. The block of eight resistors is
   R1-R8, all 220 ohm.
3. The three resistor networks (dot on the network = pin 1 = square pad).
4. Two 1x22 female pin sockets for the dev board. One goes in the single row
   (J1). The other goes in whichever of the three J3 rows matches your
   board: plug the sockets onto the dev board first, drop the assembly into
   the holes, then solder, so the alignment is right.
5. Optional: J5 debug header, J4 SD header (and bridge JP1 to 3V3 or 5V to
   suit the SD module).

Dev board orientation: antenna end on the left, USB on the right, seen with
the fingers pointing towards you. The `3V3` and `5V G` marks under the J1
row must match the labels on the dev board's own pins.

Before plugging it into a C64, with the dev board removed: check there is
no short between finger 2/3 (+5V) and finger 1/22 (GND).

**Never plug or unplug the cartridge while the C64 is on.**

## How it works

The ESP32 cannot keep up with a 1 MHz bus cycle by cycle, so it does not
try. It loads an address and a data byte into latches at its own pace; the
logic performs exactly one write cycle with correct C64 timing, then waits
for the next byte.

### Getting the bus

The C64 offers the bus by writing any value to `$DE00`. That write sets the
GRANT flip-flop, which pulls `/DMA` low: the CPU stops at its next cycle,
which is always a read, so nothing is lost. The value written is caught in
U10 and can be read by the ESP32: this is how keyboard and joystick state
reach it, one byte per grant.

The ESP32 ends the grant by pulling KEEP low; the logic releases `/DMA` at
the next falling edge of PHI2 and the CPU carries on.

Asserting `/DMA` at an arbitrary moment can swallow a CPU write cycle and
crash the machine. Tying it to a write the C64 itself makes avoids that.

### One write cycle

1. The ESP32 waits until `VALID` is low and `PHI2` is low.
2. It puts the address low byte on MD0-7 and pulses `STB_LO` (and `STB_HI`
   with the high byte, when that changes).
3. It puts the data byte on MD0-7 and pulses `STB_D`. This also sets VALID.
4. At the next PHI2 high phase in which the VIC does not need the bus, the
   logic drives address, data and R/W low for exactly that half cycle,
   and clears VALID.

If the ESP32 is slow or interrupted, the bus simply idles: the latches keep
driving the last address as a harmless read. At best this gives one byte
per cycle (about 1 MB/s); it never depends on the ESP32 meeting a deadline.

### Logic equations

```
nPHI2  = NOT PHI2                                   U6a
GRANT' = KEEP AND (GRANT OR /IO1 low)               U6b, U6c -> U4a, clocked by nPHI2
BAS    = BA sampled on nPHI2 rising                 U5b
AEN    = GRANT AND BAS AND PHI2                     U7     address latches drive
RUN    = VALID sampled on AEN rising,               U4b    a write cycle is running
         cleared while PHI2 is low
nWEN   = NOT (AEN AND RUN)                          U6d    data latch drives, R/W low
VALID  = set by STB_D rising (if KEEP is high),     U5a
         cleared by nWEN low
/DMA   = low while GRANT                            U8 (open drain)
R/W    = low while nWEN is low                      U8 (open drain)
```

`/RESET` forces GRANT off. With the dev board held in reset or not running,
KEEP is pulled low and the cartridge does nothing.

### ESP32 side

| Signal | ESP32 pin | Meaning |
|---|---|---|
| MD0-MD7 | IO11, 10, 9, 8, 7, 6, 5, 4 | Byte bus to the three latches (note the reversed order) |
| STB_LO, STB_HI, STB_D | IO12, IO13, IO14 | Rising edge loads address low, address high, data |
| KEEP | IO1 | High: accept and hold grants. Low: release the bus |
| S_PHI2, S_VALID, S_GRANT, S_BA | IO15-IO18 | Status, readable in one register read |
| S_RESET, S_RUN | IO3, IO46 | C64 /RESET level (low also means "C64 is off"), cycle running |
| IN_OE_N | IO2 | Low puts U10 (byte from the C64) on MD0-7; set the MD pins to input first |
| RST_OUT_N, NMI_OUT_N | IO42, IO41 | Low pulls the C64's /RESET or /NMI low |
| SD_CS, SD_SCK, SD_MOSI, SD_MISO | IO40, IO39, IO47, IO21 | Optional SD card |

Rules the firmware has to follow:

- Keep every output low or floating until `S_RESET` reads high. A C64 that
  is off reads as low, and driving into unpowered 5 V chips back-feeds it.
- Only pulse `STB_D` while `S_GRANT` is high, and never drop KEEP while
  VALID is high.
- After writing to an I/O address, park the address latches on a RAM
  address: idle cycles read from whatever the latches hold, and reading a
  CIA interrupt register clears it.
- Never write to `$DE00-$DEFF`.

### Power

The cartridge takes 5 V from the C64. D1 feeds the dev board's 5V pin, so a
USB cable can stay connected while the C64 is on, and USB never powers the
C64. The dev board's 3V3 pin powers U9 and U10. The C64 supplies at most
about 450 mA here: fine with Wi-Fi off, marginal with it on.

## Timing: what is assumed

All unverified on hardware. Typical datasheet delays at 5 V.

| Event | After PHI2 rises at the port |
|---|---|
| Address latches enabled (two AHCT gates, then HCT574 enable) | about 10 + 17 = 27 ns |
| R/W low and data enabled | about 45 ns |

| Event | After PHI2 falls |
|---|---|
| Address released | about 20 ns |
| Data and R/W released | about 30-35 ns |

The C64's RAM latches the row address when `/RAS` falls, which I could not
pin down from a datasheet; the design aims to have the address out at
least as early as the 6510 itself would. If writes turn out unreliable,
the first thing to try is 74AHCT574 for U1 and U2 (same pinout, about
10 ns faster).

## Known risks and open points

- **Timing margin at the start of the cycle**, as above.
- **Fast edges on a long bus.** There are no series resistors on the 24 bus
  lines. If writes are corrupted on some machines, slower parts (74HCT00 /
  74HCT74 for U4-U7) trade margin for cleaner edges.
- **VALID is sampled asynchronously.** A strobe landing within a nanosecond
  of the sampling edge can in theory delay a cycle start. The firmware
  strobes just after PHI2 falls, far from that edge.
- **Dev board fit.** Row spacings of 22.86, 25.40 and 27.94 mm are
  provided. Check that your board's pin order matches the table in
  `CONNECTIONS.md` before soldering the sockets.
- **Autorouted.** The layout was routed by Freerouting, with ground pours
  on both sides tied together by 133 stitching vias. It passes the design
  rule check, but nobody has reviewed it trace by trace, and bus lines are
  not length-matched (at 1 MHz that should not matter).
- **Width.** The board is 58.4 mm wide for the first 26 mm, like stock
  cartridge boards, then 68 mm. I have not checked the 68 mm part against a
  real case opening: it only matters if the cartridge goes in deeper than
  26 mm.
- **8580 SID.** Sample playback through the volume register is faint on
  that chip. This board does not address it.

## Still to do before it plays Doom

1. ESP32-S3 firmware: port `host/` (Doom, converter, audio, link loop) and
   write `cart_esp32.c` for the latch interface above.
2. Change the C64 program to offer the bus with writes to `$DE00` (sending
   its input bytes that way) instead of the emulator's breakpoint.
3. A loader: after `POKE 56832,0` the ESP32 can write the C64 program into
   memory and put `RUN` in the keyboard buffer, so no disk drive is needed.
4. Bring-up with a logic analyser on J5: grant and release, a single write
   to `$0400`, then a full screen.
