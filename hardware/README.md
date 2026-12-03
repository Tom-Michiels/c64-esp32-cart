# C64 ESP32 cartridge, rev D

| Top, with the dev board and the two logic chips plugged in | Bottom |
|---|---|
| ![Top side of the assembled board](../case/renders/board_top.png) | ![Bottom side of the board](../case/renders/board_bottom.png) |

Renderings of the design files (`../case/render.sh`): nothing has been
built. The bare board as JLCPCB delivers it is in `out/board_both_sides.png`.

A C64 expansion-port cartridge built around a plug-in ESP32-S3 dev board.
The ESP32 can write and read the C64's memory, emulate cartridge ROM,
answer accesses to the I/O area, and drive the C64's control lines. It is a
general-purpose board: what it can be used for, from running ESP32 programs
on the C64's screen to cartridge images, a Wi-Fi modem and archiving floppy
disks, is in [USECASES.md](USECASES.md).

The board is a plain 58.4 x 100 mm rectangle, as wide as a stock cartridge
board, with rounded far corners and four M3 mounting holes. Seventeen
chips: fourteen in SOIC/SOP packages (1.27 mm pin pitch) and one five-pin
gate on both sides of the board, and two programmable logic chips in DIP
sockets. Around them 0603 resistors and capacitors (the LED is 0805), one transistor, three resistor
networks, three push buttons and two pin sockets for the dev board.

**Status: untested prototype.** Rev D exists because checking rev C found
defects in its control logic; that story, what was checked and how, and
what is still open are in [VERIFICATION.md](VERIFICATION.md). In short:

- The control logic now lives in two ATF22V10C chips in sockets. If a
  logic error shows on the real board, they can be reprogrammed.
- Every pin was checked against datasheet tables, the board file pad by
  pad, and the circuit passes two simulations with the real driver code:
  a cycle-exact C64 running 6510 programs, and a nanosecond timing bench
  at minimum, maximum and random chip delays.
- No board has been built. Real signals on a real C64 are the part no
  simulation covers. Order the minimum quantity.

Earlier versions are kept for reference in `revA/`, `revB/` and `revC/`.
Do not build those.

## Files

| File | What |
|---|---|
| `out/c64-esp32-cart-revD-gerbers.zip` | Upload this to JLCPCB |
| `gal/U21.jed`, `gal/U22.jed` | **Burn these into the two programmable logic chips** |
| `gal/U21.pld`, `gal/U22.pld` | Their source, generated from `gal.py`; the `.fus`, `.pin` and `.chp` files beside them are the assembler's listings |
| `VERIFICATION.md` | What was checked, what was found, what is still open |
| `USECASES.md` | What the board can and cannot be used for |
| `CONNECTIONS.md` | The schematic as tables: every chip pin by pin, every net, register bits, logic equations |
| `BOM.csv` | Parts list |
| `out/placement.pdf`, `out/placement_top.png`, `out/placement_bottom.png` | **Where every part goes**, both sides, each with its name; values by colour |
| `cart.kicad_pcb`, `cart.kicad_pro`, `cart.kicad_dru` | The board, opens in KiCad 9 |
| `netlist.py`, `gal.py` | The circuit and the logic equations as data; everything else is generated from them |
| `gen_board.py`, `route.py`, `gen_docs.py`, `gen_placement.py`, `gen_gal.py`, `build.sh` | Regenerate board, routing, docs, placement drawing, logic sources, Gerbers |
| `verify/` | Pin tables from datasheets, the audits, the timing bench, the collected facts |
| `../sim/` | The system simulation; `../firmware/core/` the bus driver it runs |

There is no drawn schematic. `CONNECTIONS.md` and the description below take
its place.

## Ordering from JLCPCB

Upload `out/c64-esp32-cart-revD-gerbers.zip` and set:

| Option | Value |
|---|---|
| Layers | **4** |
| Dimensions | 58.4 x 100 mm (detected from the file) |
| PCB thickness | **1.6 mm** (the C64 connector needs this) |
| Surface finish | **ENIG** |
| Gold fingers | **Yes** |
| Beveling | **30°** |
| Min via hole size/diameter | leave at 0.3mm/(0.4/0.45mm): the vias are 0.3 mm holes in 0.6 mm pads |
| Layer order, if asked | F_Cu, In1_Cu, In2_Cu, B_Cu |
| Smallest track and gap | 0.15 mm (nothing to select: JLCPCB's limit for four layers is 0.09 mm) |
| Everything else | defaults; any colour |

On 29 November 2026 their form priced five boards with these options at
$25.30 before shipping. If the price is far above that after the upload,
look for an option that changed by itself, in particular the via hole size
(0.25 mm costs about $37 more).

In the preview, inner layer 1 should be almost solid copper (the ground
plane). Do not order assembly: the parts list has no JLCPCB part numbers.

## The two programmable logic chips

U21 and U22 are ATF22V10C (a "GAL"): 24-pin chips that hold a few dozen
logic gates and flip-flops each, defined by a file burnt into them.

- **Which ones to buy.** For U22 take the 10 ns part, **ATF22V10C-10PU**:
  it ends every memory write and closes the address capture. Do not use a
  20 ns part there: the timing bench then reports the address capture
  closing after the address has gone. U21 can be the low-power **ATF22V10CQZ-20PU**,
  or a second -10PU. The -10PU draws up to 160 mA, the CQZ almost
  nothing; with two -10PU the cartridge takes noticeably more from the
  C64's 5 V.
- **What to burn.** `gal/U21.jed` into U21, `gal/U22.jed` into U22. They
  are standard 22V10 files (5892 fuses, with the chip's name as signature),
  assembled from `gal/U21.pld` and `gal/U22.pld` with galette 0.3.0. A
  separate check (`verify/jed_check.py`) reads the fuses back and compares
  what a 22V10 does with them against `gal.py`, for every input
  combination: no difference.
- **Which entry in the programmer's device list.** The one for your exact
  chip that takes a 5892-fuse file. Atmel's datasheet calls that "GAL
  mode"; programmers usually list it as `ATF22V10C(UES)` (or
  `ATF22V10CQZ(UES)`). The plain entry without "(UES)" expects 5828 fuses
  and may reject the file. Do not pick an entry with power-down ("CEX",
  5893 fuses). I have not tried this on a programmer, and others have
  reported trouble with ATF22V10 files in the open-source `minipro`; the
  programmer's own software is the safer choice. Program and verify both
  chips before you solder anything.
- **How.** Any universal programmer that lists the ATF22V10C (for example
  XGecu T48 or TL866II Plus; the open-source `minipro` program drives
  both). The chips can be erased and rewritten about 100 times.
- Put them in sockets, pin 1 at the far end of the board (away from the
  C64), notch as printed.

## Building it

Parts sit on both sides. Print `out/placement.pdf`: it shows every part on
each side with its name, which the silkscreen has no room for, and its
value as a colour. `BOM.csv` and `CONNECTIONS.md` say the same as lists.
Solder in this order:

1. **Bottom side, surface-mount parts.** The board still lies flat. U1, U2
   (address latches), U11, U20 (address capture), U17, U18 (the two large
   memories), U19 (the smaller one) and the capacitor below each memory.
   Between the socket rows of U21 and U22: U24 (the five-pin one), R17-R21
   (1 k), C24 (100 pF), R22-R26 (10 k), three 100 nF capacitors. Under the four chips that
   sit beside the dev board on the other side: four 100 nF capacitors, R11,
   C14, D3 (the bar on the diode towards the bar printed on the board), R13
   and C12. At the far end: D1 and C13.
2. **Top side, surface-mount parts.** First R1-R8 and R14-R16, between the
   dev-board socket rows: once the sockets are in, you cannot reach them.
   Then U10, U9, U13 and U12, the column right of the J1 row. Check their
   left-hand pins carefully now: the J1 socket will stand 0.4 mm from
   those pads. Then U3, U14, U23, Q1, R12, the three push buttons, D2, R10.
3. **Through-hole parts, from the top:** the three resistor networks (dot =
   pin 1 = square pad; RN1 and RN2 across the far end, RN3 along the right
   edge), the two 24-pin sockets, then the two 1x22 female pin sockets for
   the dev board: plug the sockets onto the dev board first, drop the
   assembly into the holes, then solder.
4. Optional: J5 debug header at the far end (square pad = ground), J4 SD
   header on the right edge (bridge JP1 to 3V3 or 5V to suit the SD module).

Things to watch:

- Pin 1 of every chip is marked with a dot and a triangle. Chips on the
  bottom are mirrored like everything else on that side: go by the marks.
- U9, U10, U11 and U20 are the **3.3 V** parts (74LVC): do not swap them
  with 5 V chips.
- U1, U2, U3, U12 and U13 must be **74AHCT**, not 74HCT: the HCT versions
  are too slow for the ESP32's strobes and let current into the board
  when the C64 is off.
- U24 must be a 74**HC**1G14, not AHC, AHCT or LVC: its switching
  thresholds set a delay.
- The small capacitors next to the chips have no printed name: they are
  all 100 nF, except C24 (100 pF) between the socket rows. The placement
  drawing names each one. D1: stripe as printed.
- Dev board orientation: antenna end towards the C64, USB at the far end.
  The `3V3` mark at the near end of the J1 row and the `5V G` mark beside
  its last two pins must match the labels on the dev board's own pins.
- J4 has no printed outline: the names of its six pins stand upright beside
  them (`G V MI MO CK CS`, `G` at the square pad).

Before plugging it into a C64, with the dev board removed: check there is
no short between finger 2/3 (+5V) and finger 1/22 (GND).

**Never plug or unplug the cartridge while the C64 is on.**

### Mounting holes

Four 3.2 mm holes for M3 screws, with no copper on any layer within
3.6 mm of each centre (room for a screw head or a stand-off): two near the
far corners, two 27.5 mm from the finger edge. About three quarters of the
board hangs out behind the C64, so use them for stand-offs that rest on the
desk, or for a case. I assumed the cartridge goes roughly 20 mm into the
machine; if your C64's case reaches further back than 25 mm from the
finger edge, the lower pair of holes is inside it and cannot be used. The
three buttons stand in one row, 24 to 30 mm from the finger edge: just
behind the C64, and just clear of the dev board's antenna, whose tip is
29.9 mm from the finger edge.

A printable case for the board, with caps for the three buttons and feet
that bring it level with the C64, is in [../case](../case/README.md).

## How it works

The ESP32 cannot keep up with a 1 MHz bus cycle by cycle, and it cannot be
relied on to be punctual. So it never has to be: it only asks, and the
logic picks the moment.

### One requested cycle at a time

The ESP32 loads an address into U1/U2 and, for a write, a byte into U3. The
strobe that loads U3 (`STB_D`) also says "one bus cycle, please". At the
next rising edge of the C64's clock in which the cartridge owns the bus,
the logic accepts the request and that cycle is carried out:

- with `RDMODE` clear: a **write** of U3's byte to the address;
- with `RDMODE` set: a **read**, whose data byte is kept in U10;
- with `REL` high: a read that also **ends the grant**.

`S_VALID` (request waiting) and `S_WRQ` (cycle running) tell the ESP32 when
it may load the next one. If the ESP32 is quick, that is one byte per C64
cycle; if it is slow or interrupted, cycles simply pass unused, as reads of
whatever address the latches hold.

A **read** is only taken from a cycle in which the video chip leaves the
CPU free (BA high). While BA is low the C64's own address decoder sends
reads from `$D000-$DFFF` to the RAM underneath, so U21 keeps the request up
(`S_WRQ` stays high) and makes the read again in the next good cycle; on a
bad line that is some 45 cycles later. Writes are not affected and are
never repeated. If a C64's video chip changes BA unusually early, a good
read is now and then made twice, which only matters for the few registers
that change when read.

### Getting the bus

All three ways end in the GRANT flip-flop of U21 pulling `/DMA` low:

1. **Trap.** With `ARM` high and the page enabled, a C64 access to
   `$DE00-$DEFF` or `$DF00-$DFFF` is remembered, and the bus is granted
   one cycle after the last such access. What counts is the state of
   `/IO1` and `/IO2` at the moment the clock falls, as for any I/O chip:
   U22 holds that state for U21 to sample, so the short false select the
   C64 can produce just after the clock edge is not taken for an access. That cycle is the next
   instruction's opcode fetch; the cycle after an opcode fetch is always a
   read, so the CPU halts cleanly. Indexed stores and `INC`-type
   instructions, which touch the address two or three times, therefore
   work.
2. **In reset.** The ESP32 pulls `/RESET` low (`RST_OUT`) and raises
   `FREQ`. Granted at the next clock edge.
3. **On a bad line.** The ESP32 raises `FREQ` while the C64 runs. The logic
   waits until BA has been low for three cycles, when the video chip has
   stopped the CPU, and grants then. The ESP32 just waits for `S_NDMA` to
   go low. The screen must be on, or there are no bad lines.

### What a trap tells the ESP32

- U20 holds the last trapping access: its address bits A0-A5 and A8, and
  whether it was a read or a write. (U11 catches the address early in the
  cycle, while it is certainly valid; U20 takes it over.)
- U10 holds the data byte of that cycle.

Both are overwritten by the next requested read, so the firmware reads
them first.

### Memory the C64 sees

- **U17, U18** (512 KB each) answer the C64's `/ROML` and `/ROMH` reads, so
  they look like cartridge ROM once `/EXROM` or `/GAME` is pulled low. The
  bank register U13 supplies their upper address lines: 64 banks of 8 KB
  per chip. With `WLEN` (or `WHEN`) set, every cartridge write cycle also
  writes U17 (or U18) at the low 13 address bits and the current bank.
  Such writes also land in C64 RAM at the address used, so load cartridge
  images while the machine is in reset.
- **U19** answers accesses to `$DE00-$DFFF`: 512 bytes, two pages (bank
  register bit 6). The C64 reads and writes it directly; the ESP32 changes
  it with write cycles to `$DExx`/`$DFxx`.
- All three are only written inside a window in the clock-high phase: it
  opens 45 to 145 ns after the clock rises (R17, C24, U24), when the
  address is on the bus, and closes with the clock.

### Buttons and reset sense

SW1-SW3 are free for the ESP32 software. With `BTN_OE_N` low, MD1-MD3 carry
the three buttons (0 = pressed) and MD0 the level of the C64's `/RESET`
line. The dev board's own BOOT button (IO0) can serve as a fourth button
once the firmware is running.

### The logic itself

The equations of U21 and U22 are listed in `CONNECTIONS.md` and defined in
`gal.py`, with a comment on each. U23 squares up the C64's clock: U21
changes state just after the clock falls, U22 just after it rises, so the
signals each of them gates with the clock are stable when it matters.

### ESP32 side

| Signal | ESP32 pin | Meaning |
|---|---|---|
| MD0-MD7 | IO11, 10, 9, 8, 7, 6, 5, 4 | Byte bus to all latches and registers (note the reversed order) |
| STB_LO, STB_HI | IO12, IO13 | Rising edge loads address low / high byte |
| STB_D | IO14 | Rising edge loads the data byte and requests one bus cycle |
| STB_CFG, STB_BANK | IO2, IO46 | Rising edge loads the configuration / bank register from MD |
| ARM | IO1 | High: traps may take the bus |
| FREQ | IO48 | High: the ESP32 wants the bus (granted in reset or on a bad line) |
| REL | IO18 | High: the next requested cycle ends the grant |
| RST_OUT | IO3 | High pulls the C64's /RESET low |
| S_WRQ, S_VALID, S_NDMA | IO15, IO16, IO17 | Cycle running; request waiting; bus granted (low) |
| TD_OE_N, TA_OE_N | IO38, IO41 | Low puts U10 (data) or U20 (address) on MD; set the MD pins to input first |
| BTN_OE_N | IO42 | Low puts /RESET level (MD0) and the buttons (MD1-MD3) on MD |
| SD_CS, SD_SCK, SD_MOSI, SD_MISO | IO40, IO39, IO47, IO21 | Optional SD card |

The configuration and bank register bits are listed in `CONNECTIONS.md`.
All of them are "1 = on", and the configuration register clears itself at
power-on.

Rules the firmware has to follow (`../firmware/core/bus.c` does):

- Keep every output low or floating until the `/RESET` level (read through
  `BTN_OE_N`) is high, or you are deliberately holding reset. A C64 that is
  off reads as low.
- Only one of `TD_OE_N`, `TA_OE_N` and `BTN_OE_N` may be low at a time, and
  only while the MD pins are inputs.
- Load latches and strobe `STB_D` only while `S_VALID` and `S_WRQ` are both
  low. Keep `STB_D` high for at least 40 ns and take it low again within
  about 400 ns, with interrupts off: held over a whole cycle it asks twice.
- When the address high byte changes, go through low byte `00` first:
  while the bus is granted the latches are on it as a read in every cycle,
  and reading a CIA interrupt register clears it. Park them on a RAM
  address when idle.
- Read the trap information before requesting any read cycle.
- A requested read can stay pending for a whole bad line, or for several
  lines with many sprites: wait for `S_WRQ` to go low, and leave the
  latches alone until it does.
- A write to an I/O register is surrounded by reads of the same register,
  because the latches are on the bus in every granted cycle. For the
  registers that change when read (`$DC0D`, `$DD0D`, `$D01E`, `$D01F`, the
  clocks at `$DC08-$DC0B` and `$DD08-$DD0B`) write only while the C64 is
  in reset, or accept the read. Move the latches off the I/O area right
  after any access to it.
- No write cycles into `$8000-$9FFF` or `$E000-$FFFF` while `/GAME` is on
  and `/EXROM` is off (Ultimax mode): the C64 selects the ROM memories for
  writes there too, and their outputs would meet the data latch. Load
  images with both lines off.
- At start-up, look at `S_NDMA` first: if the ESP32 was reset while it
  held the bus, the grant is still standing and the C64 with it (its own
  reset does not end a grant). One release cycle gives the bus back.
- Take `ARM` low only while the bus is granted or the C64 is in reset if
  no access may go unseen: an access in the very cycle `ARM` drops is not
  trapped.
- After a release, take `REL` low before the next request.
- With traps armed and a bus request pending, mark the capture latches
  before every release (a read from an address on the other I/O page), so
  that the next grant can be told apart: mark still there, it is the
  request; otherwise a trap came first and must be served.
- While the bus is held, nothing on the C64 runs, timer interrupts
  included. Whatever the C64 does on a timer (Doom's sample player) the
  firmware has to do itself during long transfers.
- Do not enable traps on a page that holds program code, and note the one
  remaining exception: an `INC $DEF0,X`-type instruction whose index
  crosses out of a trapped page into an untrapped one loses its write.

### Power

The cartridge takes 5 V from the C64. D1 feeds the dev board's 5V pin, so a
USB cable can stay connected while the C64 is on, and USB never powers the
C64. The dev board's 3V3 pin powers U9, U10, U11, U20 and the button
pull-ups.

The 5 V runs on a backbone 1 mm wide: from fingers 2 and 3 up the left
edge, round the mounting hole on the bottom side, along the left edge and
the far end to D1 (`BACKBONE` in `netlist.py`). The chips hang on it with
0.4 mm tracks. The four ground fingers each have a track as wide as the
finger and two vias into the ground plane.

The C64 supplies 450 mA at most to the expansion and user ports together.
Two ATF22V10C-10PU alone can take 180 mA (320 mA worst case), which is why
the low-power ATF22V10CQZ-20PU is the better choice for U21. With Wi-Fi in
use the dev board's bursts go above the limit. Plugging in USB does not by
itself take the load off the C64: the dev board joins USB and D1 through
diodes, and both arrive at about 4.5 V. To be sure the ESP32 runs from USB
only, leave D1 off the board; the cartridge then needs the USB cable.

D3 empties C14 when the 5 V goes away, so that switching the C64 off and
straight on again still clears the cartridge's configuration register;
without it the register could keep its old contents through a short
interruption.

R22-R26 hold the five lines that enable the latches and memories inactive
when a logic chip is missing or blank, so an unprogrammed board does not
fight the C64's bus. Program and verify the chips first all the same.

The footprint is drawn for one particular clone: the ARCELI
"ESP32-S3-DevKitC-1" with two USB-C sockets (Amazon B0CP3YCP57), to the
seller's dimension drawing. Its pin rows are 25.40 mm apart, its PCB is
27.94 x 57.15 mm, and the module with the antenna reaches 6.24 mm beyond
the PCB (63.39 mm over all). Espressif's own DevKitC-1 has its rows
22.86 mm apart and does **not** fit this board. The drawing shows two
pairs of solder pads on the dev board, marked `IN-OUT` and `RGB`; leave
both open. As far as I know `IN-OUT` bridges the diode between the USB
socket and the 5V pin, and `RGB` connects the RGB LED to IO48; measure
rather than trust that.

Before using a clone dev board, check two things on it: that its 5V pin is
not wired straight to the USB socket (the official board has a diode
there; without one, the C64 would feed a connected computer), and that its
regulator copes with about 4.4 V in. The dev board's own RGB LED shares a
pin with one of the cartridge's lines (IO48 or IO38, depending on the
board version) and will flicker; that is harmless.

On JP1 bridge two pads only: all three joined would put 5 V on the 3.3 V
rail. With the SD module on 5 V, its data output must still be 3.3 V.

## Timing

From the timing bench (`verify/run_timing.sh`), datasheet minimum and
maximum delays, C64 timings from `verify/facts_c64.md`. Not measured.

| Event | After PHI2 rises at the port |
|---|---|
| Address latches on the bus | by about 40 ns (needed: about 90 ns) |
| R/W low and data on the bus, write cycle | by about 70 ns (needed: about 150 ns) |
| Memory write window opens | 45 to 165 ns |
| I/O RAM data valid on a C64 read | by about 310 ns (needed: about 380 ns) |

| Event | After PHI2 falls |
|---|---|
| Memory write window closes (U22, 10 ns part) | 3 to 10 ns |
| Capture latches close | 3 to 20 ns |
| Address latches off the bus | by about 30 ns; after a write, by about 50 ns |

## Known risks and open points

- **Not built.** Everything above is simulation and datasheet arithmetic.
- **Overlap with the video chip.** The cartridge can only time itself by
  the port's clock, which lags the video chip's bus control. At the end of
  a granted cycle both may drive the address bus for some tens of
  nanoseconds. The cartridge's drivers are the stronger ones, so its
  address stands, but it is a stress the stock machine does not have.
- **The write-window delay** (R17, C24, U24) has a wide tolerance, 45 to
  145 ns. The bench passes across it; if writes to the memories fail on
  the real board, this is the first thing to measure.
- **End of a C64 write into the I/O RAM** relies on the 6510 holding its
  address for the 10 ns its datasheet promises; hence the 10 ns part for
  U22.
- **Reads made twice.** If your C64's video chip changes BA within about
  40 ns of its clock edge, a requested read is now and then repeated. The
  data is right either way; only registers that change when read notice.
- **Trap detection** depends, like every I/O chip in the machine, on
  `/IO1` and `/IO2` still being low when the clock falls. Datasheet
  arithmetic leaves no margin for that; measured machines have 25 to 60 ns.
  It is the first thing to put a scope on if traps are missed.
- **The logic chips need programming.** The files are made and checked
  against the equations, but not tried on a programmer or a chip. Whether
  your programmer handles the ATF22V10C without trouble is worth a test
  before soldering sockets.
- **Dense and autorouted**: 0.15 mm tracks and 0.6 mm vias, finer than
  rev C's, though well inside what JLCPCB makes as standard. The layout
  was measured by script (`VERIFICATION.md`, "Review of the layout"), not
  looked at track by track. Clock and strobe lines run up to a few
  centimetres beside other signals: look at `STB_*` and `LE_D` with a
  scope during bring-up.
- **Chips back to back** on both sides: reworking one side heats the other.
- **Dev board fit.** One row spacing only, 25.40 mm, taken from the
  seller's drawing of the ARCELI board and not yet measured on the board
  itself: check it with a caliper (ten pin pitches) before ordering. Pin
  order must match `CONNECTIONS.md`.
- **Leverage on the connector.** Support the board with stand-offs in the
  mounting holes rather than letting it hang from the expansion port.
- **Button access.** The buttons are close behind the C64's rear edge.
- **8580 SID.** Sample playback through the volume register is faint on
  that chip. This board does not address it.

## Still to do

1. Burn the two `.jed` files into chips and verify them in the
   programmer.
2. The applications. For the riskiest step of each use case there is a
   proof in the system simulation (`VERIFICATION.md`, "Proofs per use
   case"); the programs around those steps are not written.
3. Measurements on the dev board with Wi-Fi and the SD card in use. Pin
   speed and pauses of the bare board are measured
   (`../firmware/esp32/bench_result.txt`): 450 ns per byte written, 795 ns
   per byte read.
4. Measurements on the C64: slot dimensions for the mounting holes and
   buttons; optionally the bus timing with a scope.
5. Then: order, solder, and bring up with a logic analyser on J5: grant
   and release in reset, a single write to `$0400`, a read back, a full
   screen, then a trap.
