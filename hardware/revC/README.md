# C64 ESP32 cartridge, rev C

A C64 expansion-port cartridge built around a plug-in ESP32-S3 dev board.
The ESP32 can write and read the C64's memory, emulate cartridge ROM,
answer accesses to the I/O area, and drive the C64's control lines. It is a
general-purpose board: what it can be used for, from running ESP32 programs
on the C64's screen to cartridge images, a Wi-Fi modem and archiving floppy
disks, is in [USECASES.md](USECASES.md).

The board is a plain 58.4 x 100 mm rectangle, as wide as a stock cartridge
board, with rounded far corners and four M3 mounting holes. 19 chips in
SOIC/SOP packages (1.27 mm pin pitch) sit on both sides, with 0805
passives, three through-hole resistor networks, three push buttons for the
ESP32 software and two pin sockets for the dev board. No fine-pitch parts
and no programmable logic.

> **Do not order rev C.** Verification found defects in the control logic that
> lose writes and corrupt data: see [VERIFICATION.md](VERIFICATION.md). A
> corrected rev D is in preparation. The rest of this page describes rev C.

**Status: untested prototype.** What has been checked:

- KiCad's design rule check on the routed board: 0 violations, 0 unconnected
  items (`./build.sh export` repeats it).
- The control logic, simulated gate by gate from the same netlist the board
  is built from (`python3 sim_logic.py 100`). Over 100 randomised runs:
  every strobed byte produced exactly one full-length write cycle; accesses
  to `$DExx`/`$DFxx` halted the CPU exactly when enabled; the capture
  latches held their contents for the whole grant; a forced grant during a
  VIC bus request worked; the grant flip-flop cleared itself from any
  power-up state.
- Chip pin numbers of the 74-series parts, against KiCad's symbol library.
  The two memory pinouts are from the standard 628512 and 62256 layouts,
  from memory: check them against the datasheet of the parts you buy.

What has not: no board has been built, the firmware does not exist, and all
timing margins are calculated, not measured. Order the minimum quantity and
expect a rev D.

Earlier versions are kept for reference: `revA/` (write-only, 10 chips,
two layers) and `revB/` (the same circuit as this one without buttons, all
parts on one side of a 100 x 100 mm board).

## Files

| File | What |
|---|---|
| `out/c64-esp32-cart-revC-gerbers.zip` | Upload this to JLCPCB |
| `USECASES.md` | What the board can and cannot be used for |
| `CONNECTIONS.md` | The schematic as tables: every chip pin by pin, every net, register bits |
| `BOM.csv` | Parts list |
| `cart.kicad_pcb`, `cart.kicad_pro`, `cart.kicad_dru` | The board, opens in KiCad 9 |
| `out/board_both_sides.png`, `out/copper_layers.png` | Renders (top and bottom; the four copper layers) |
| `netlist.py` | The circuit as data; everything else is generated from it. The board's name (`NAME`) is set here too |
| `gen_board.py`, `route.py`, `gen_docs.py`, `build.sh` | Regenerate board, routing, docs, Gerbers |
| `sim_logic.py`, `check_drc.py` | Logic simulation, design rule summary |
| `tools/freerouting-1.9.0.jar` | The autorouter |

There is no drawn schematic. `CONNECTIONS.md` and the description below take
its place.

## Ordering from JLCPCB

Upload `out/c64-esp32-cart-revC-gerbers.zip` and set:

| Option | Value |
|---|---|
| Layers | **4** |
| Dimensions | 58.4 x 100 mm (detected from the file) |
| PCB thickness | **1.6 mm** (the C64 connector needs this) |
| Surface finish | **ENIG** |
| Gold fingers | **Yes**, chamfer 30 degrees |
| Layer order, if asked | F_Cu, In1_Cu, In2_Cu, B_Cu |
| Everything else | defaults; any colour |

In the preview, inner layer 1 should be almost solid copper (the ground
plane, with many small holes where vias pass through). Four layers with
gold fingers cost noticeably more than a two-layer board; I have not
checked a quote. Do not order assembly: the
parts list has no JLCPCB part numbers.

The board uses 0.2 mm tracks, 0.17 mm clearances and 0.7 mm vias with
0.3 mm holes. The fingers stop 0.2 mm short of the board edge, and nothing
but the fingers sits in the first 8.6 mm.

## Building it

Parts sit on both sides. `BOM.csv` and `CONNECTIONS.md` say which side each
part is on. Solder in this order:

1. **Bottom side, surface-mount parts.** The board still lies flat. Chips
   U1, U2 (address latches), U4-U7, U15, U16 (logic), U17, U18 (the two
   large memories), U19 (the smaller one), their capacitors, R1-R8 (the
   block of eight, 220 ohm), R12, C12.
2. **Top side, surface-mount parts.** Start with the parts between the
   dev-board socket rows (U9, U13, U12, D1, C13, R11, C14): once the
   sockets are in, you cannot reach them. Then U3, U8, U10, U11, U14, the
   remaining small parts and the three push buttons.
3. Through-hole parts, from the top: the three resistor networks (dot =
   pin 1 = square pad), then the two 1x22 female pin sockets. One socket
   goes in the single row (J1). The other goes in whichever of the three J3
   rows matches your dev board: plug the sockets onto the dev board first,
   drop the assembly into the holes, then solder.
4. Optional: J5 debug header, J4 SD header (bridge JP1 to 3V3 or 5V to suit
   the SD module).

Things to watch:

- Pin 1 of every chip is marked with a dot and a triangle. Chips on the
  bottom are mirrored like everything else on that side: go by the marks.
- U9, U10 and U11 are the **3.3 V** parts (74LVC): do not swap them with
  5 V chips.
- The small capacitors right next to the chips have no printed name: they
  are all 100 nF (19 of them, on both sides). D1: stripe as printed.
- Dev board orientation: antenna end towards the C64, USB at the far end.
  The `3V3` and `5V G` marks at the ends of the J1 row must match the
  labels on the dev board's own pins. Check your board's pin order against
  `CONNECTIONS.md` before soldering the sockets.

Before plugging it into a C64, with the dev board removed: check there is
no short between finger 2/3 (+5V) and finger 1/22 (GND).

**Never plug or unplug the cartridge while the C64 is on.**

### Mounting holes

Four 3.2 mm holes for M3 screws, with no copper around them: two near the
far corners, two 31 mm from the finger edge. About three quarters of the
board hangs out behind the C64, so use them for stand-offs that rest on the
desk, or for a case. I assumed the cartridge goes roughly 20 mm into the
machine; if your C64's case reaches further back than 29 mm from the
finger edge, the lower pair of holes is inside it and cannot be used.

## How it works

### The bus cycle engine (unchanged from rev A)

The ESP32 cannot keep up with a 1 MHz bus cycle by cycle. It loads an
address (U1, U2) and a data byte (U3) at its own pace; the logic performs
exactly one correctly timed write cycle, then waits for the next byte.
While the bus is granted and nothing is waiting, the latches drive the last
address as a read cycle.

### Getting the bus

Three ways, all ending in the GRANT flip-flop pulling `/DMA` low:

1. **Trap.** The C64 reads or writes `$DE00-$DEFF` or `$DF00-$DFFF`. If
   KEEP is high and that page's trap is enabled, GRANT is set at the end of
   that cycle. The CPU stops at its next cycle.
2. **In reset.** The ESP32 pulls `/RESET` low and then pulses `FORCE_N`.
   The CPU is doing nothing useful, so nothing is lost. This is how the
   cartridge prepares the machine before it starts.
3. **On a bad line.** When `S_BA` has been low for more than three cycles,
   the VIC has already halted the CPU; pulsing `FORCE_N` then is safe.

Forcing a grant at any other time can swallow a CPU write cycle and crash
the running program.

The ESP32 ends a grant by pulling KEEP low; `/DMA` is released at the next
falling edge of PHI2. With KEEP low no trap fires at all.

### What a trap tells the ESP32

- U11 holds the accessed address (A0-A5 and A8, so 64 registers per page)
  and whether it was a read or a write. It closes when the access starts
  and stays closed until the bus is released.
- U10 holds the data byte of that cycle.

### Reading C64 memory

With `RDMODE` set, U10 captures the data bus at the end of every cycle. The
ESP32 loads an address, waits one cycle, and reads U10. Switch `RDMODE` on
only after reading the trap data, and off again before releasing the bus.

### Memory the C64 sees

- **U17, U18** (512 KB each) answer the C64's `/ROML` and `/ROMH` reads, so
  they look like cartridge ROM once `/EXROM` or `/GAME` is pulled low. The
  bank register U13 supplies their upper address lines: 64 banks of 8 KB
  per chip. The ESP32 fills them with ordinary write cycles: while `nWL`
  (or `nWH`) is 0, every write cycle also writes U17 (or U18) at the low
  13 address bits and the current bank. Such writes also land in C64 RAM at
  the address used, so load cartridge images while the machine is in reset.
- **U19** answers every access to `$DE00-$DFFF`: 512 bytes, two pages
  (bank register bit 6). The C64 reads and writes it directly at full
  speed; the ESP32 changes it with write cycles to `$DExx`/`$DFxx`.

### Buttons and reset sense

SW1-SW3 are free for the ESP32 software (menu, reset to menu, screenshot,
whatever the firmware decides). The ESP32 has no spare pins, so they share
the byte bus: with `BTN_OE_N` low, MD1-MD3 carry the three buttons
(0 = pressed) and MD0 the level of the C64's `/RESET` line. The dev
board's own BOOT button (IO0) can serve as a fourth button once the
firmware is running.

### Logic equations

```
nPHI2   = NOT PHI2                                    U6a
T1      = /IO1 OR nTRAP1,  T2 = /IO2 OR nTRAP2        U16
nTRIG   = T1 AND T2                                   U15   low = trapping access
GRANT'  = KEEP AND (GRANT OR nTRIG low)               U6b, U6c -> U4a on nPHI2 rising
GRANT   = 1 immediately while FORCE_N is low          U4a asynchronous input
BAS     = BA sampled on nPHI2 rising                  U5b
AEN     = GRANT AND BAS AND PHI2                      U7    address latches drive
RUN     = VALID sampled on AEN rising,                U4b   a write cycle is running
          cleared while PHI2 is low
nWEN    = NOT (AEN AND RUN)                           U6d   data latch drives, R/W low
VALID   = set by STB_D rising (if KEEP is high),      U5a
          cleared by nWEN low
nWR_L   = nWL OR nWEN,  nWR_H = nWH OR nWEN           U16   write strobes of U17, U18
nCE_IO  = /IO1 AND /IO2                               U15   chip enable of U19
CAPEN   = nGRANT OR RDMODE                            U8d + R12
CAPCLK  = nPHI2 AND CAPEN                             U15   clock of U10
LE_TA   = nCE_IO AND nGRANT                           U15   latch enable of U11
/DMA    = low while GRANT;  R/W = low while nWEN low  U8 (open drain)
```

### ESP32 side

| Signal | ESP32 pin | Meaning |
|---|---|---|
| MD0-MD7 | IO11, 10, 9, 8, 7, 6, 5, 4 | Byte bus to all latches and registers (note the reversed order) |
| STB_LO, STB_HI, STB_D | IO12, IO13, IO14 | Rising edge loads address low, address high, data (and requests the cycle) |
| STB_CFG, STB_BANK | IO38, IO46 | Rising edge loads the configuration / bank register from MD |
| KEEP | IO1 | High: traps enabled, grants held. Low: release the bus |
| FORCE_N | IO48 | Low pulse: take the bus now (only in reset or on a bad line) |
| TD_OE_N, TA_OE_N | IO2, IO41 | Low puts U10 (data) or U11 (address) on MD; set the MD pins to input first |
| RST_OUT_N | IO42 | Low pulls the C64's /RESET low |
| S_PHI2, S_VALID, S_GRANT, S_BA | IO15-IO18 | Status, readable in one register read |
| BTN_OE_N | IO3 | Low puts /RESET level (MD0) and the buttons (MD1-MD3) on MD; MD pins must be inputs |
| SD_CS, SD_SCK, SD_MOSI, SD_MISO | IO40, IO39, IO47, IO21 | Optional SD card |

The configuration and bank register bits are listed in `CONNECTIONS.md`.

Rules the firmware has to follow:

- Keep every output low or floating until the `/RESET` level (read through
  `BTN_OE_N`) is high, or you are deliberately holding reset. A C64 that is
  off reads as low, and driving into unpowered 5 V chips back-feeds it.
- Only one of `TD_OE_N`, `TA_OE_N` and `BTN_OE_N` may be low at a time, and
  only while the MD pins are inputs.
- Write the configuration and bank registers before raising KEEP. The bank
  register is undefined after power-on; the configuration register powers
  up as all zeros, which means "write cycles also write both ROM RAMs".
- Only pulse `STB_D` while `S_GRANT` is high, and never drop KEEP while
  VALID is high.
- After writing to an I/O address, park the address latches on a RAM
  address: idle cycles read whatever the latches point at, and reading a
  CIA interrupt register clears it.
- Raise KEEP again within a few cycles of releasing a trap, or the next
  trapping access is missed.
- On boards where IO38 or IO48 drives the on-board RGB LED, the LED will
  flicker. That is harmless.

### Power

The cartridge takes 5 V from the C64. D1 feeds the dev board's 5V pin, so a
USB cable can stay connected while the C64 is on, and USB never powers the
C64. The dev board's 3V3 pin powers U9-U11 and the button pull-ups. The C64 supplies about 450 mA
here at most: with Wi-Fi in use, power the dev board from USB.

## Timing: what is assumed

All unverified on hardware. Typical datasheet delays at 5 V.

| Event | After PHI2 rises at the port |
|---|---|
| Address latches enabled | about 27 ns |
| R/W low and data enabled | about 45 ns |
| ROM RAM data valid on a C64 read (/ROML low, then 30 ns) | well inside the cycle |
| I/O RAM data valid on a C64 read (two gates, then 55 ns) | about 150 ns |

| Event | After PHI2 falls |
|---|---|
| U10 captures the data bus | about 10 ns |
| Address released | about 20 ns |
| Data and R/W released | about 30-35 ns |
| I/O RAM write ends (when /IO1 or /IO2 rises) | about 50 ns |

## Known risks and open points

- **Start of the write cycle.** I could not pin down when the C64's RAM
  latches the address; the design aims to be at least as early as the 6510.
  If writes are unreliable, try 74AHCT574 for U1 and U2.
- **End-of-cycle captures and I/O RAM writes rely on the data bus holding
  its value for a few tens of nanoseconds after PHI2 falls.** Classic
  cartridges do the same, but it is not guaranteed by any datasheet.
- **Taking the bus on a bad line** needs the ESP32 to react within about
  35 microseconds, every time. Getting it wrong crashes the C64 program.
- **Each trap stops the CPU for a few microseconds.** Software with tight
  raster timing around cartridge register accesses may misbehave.
- **VALID is sampled asynchronously.** A strobe landing within a nanosecond
  of the sampling edge can in theory delay a cycle start.
- **Dense and autorouted.** Putting chips on both sides of a narrow board
  made routing tight: about 360 signal vias, and the ground plane is
  perforated by them. The board passes the design rule check, but nobody
  has reviewed it trace by trace. Ground pads and same-pin links were wired
  by script; the rest by Freerouting, without its optimisation pass. The
  one-sided rev B layout is electrically the calmer board.
- **Chips back to back.** U3 sits directly above U1, and several others
  overlap chips on the other side. Hand soldering is unaffected, but
  reworking one side heats the other.
- **Dev board fit.** Row spacings of 22.86, 25.40 and 27.94 mm are
  provided; pin order must match `CONNECTIONS.md`.
- **Leverage on the connector.** The board is 100 mm long and carries the
  dev board at the far end. Support it with stand-offs in the mounting
  holes rather than letting it hang from the expansion port.
- **Button access.** The buttons sit in a 21 mm strip beside the dev
  board, about 9 mm from its J1 socket row. I have not checked finger room
  with a dev board plugged in.
- **8580 SID.** Sample playback through the volume register is faint on
  that chip. This board does not address it.

## Still to do before it does anything

1. ESP32-S3 firmware: the bus driver for this board (`cart_esp32.c`), then
   the applications, starting with the boot sequence. The first application,
   Doom, exists as an emulator prototype in `../doom`.
2. A boot ROM image for the C64 side (menu, loader, disk archiver).
3. Bring-up with a logic analyser on J5: grant and release in reset, a
   single write to `$0400`, a read back, a full screen, then a trap.
