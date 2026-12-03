# Verification of the C64 ESP32 cartridge

**Status.** Rev C must not be ordered: checking it against datasheets and
in two simulators confirmed five defects that corrupt data or lose writes,
and several weaknesses (table "Findings on rev C" below). None was a wrong
pin or a wrong footprint: the board would have been built correctly and
then misbehaved.

Rev D replaces the control logic with two programmable logic chips and
fixes all of them. It passes every check listed here, and there is now a
working proof in simulation for the riskiest step of each use case. Still
open before an order: the measurements on real hardware (section "Not done
yet").

Nothing here has been tried on hardware. "Confirmed" means: reproduced in a
simulation of the board's own netlist, or read from a datasheet.

## Rev D: results

| Check | Result |
|---|---|
| Pin audit | 0 mismatches: 17 chips, the transistor, the edge connector and both dev-board headers against 19 datasheet tables; the logic chips' pins against `gal.py` |
| Rule check | No 5 V on ESP32 pins, no floating inputs, no shorted outputs. The four ESP32 lines into the logic chips go through 1 k resistors; no active-low signal sits on an ESP32 pin that glitches at power-up |
| System simulation | 18 of 18 tests pass (`../sim/revD_result.txt`), and again for a video chip that changes BA before the clock edge instead of after it (`../sim/revD_result_ba_early.txt`): six proofs per use case (see below), and twelve bus tests: boot from 8 power-up states; loading C64 RAM and both ROM memories in reset; every store form to a trapping register; register writes four cycles apart; bad-line grabs under a running program; 36,000 reads from the I/O area straight through bad lines; the driver's rules (restart while holding the bus, refused transfers); and the first five again with an ESP32 that is interrupted for 5 to 60 µs, 20,000 times a second (not inside a strobe: the pin layer holds interrupts off there) |
| Timing bench | 32 runs (all-maximum, all-minimum, 30 random-delay) with the chip speeds of the parts list, and 10 more with two 10 ns logic chips: 0 violations. Every write to C64 RAM, to both ROM memories and to the I/O RAM correct; every read correct with the video chip stopping the CPU at random (404 times); every trap capture correct including indexed-store and `INC`-type sequences, with the C64's false I/O select modelled; no CPU write lost (`verify/revD_timing_result.txt`). The same bench reports wrong reads in every run when given the equations from before the logic review |
| Programming files | `gal/U21.jed` and `gal/U22.jed`, assembled with galette 0.3.0 from the equations as changed after the logic review. Read back fuse by fuse and compared with `gal.py` for all 65,536 combinations of the 16 signals each chip uses: no difference. Of 60 single-fuse faults injected per file, 59 and 54 are noticed; the others change nothing in the logic (in U22 they fall in the two terms that only keep the trap latch steady at the clock edge) (`python3 verify/jed_check.py`) |
| Speed | Measured on a real ESP32-S3 dev board (nothing attached): the driver needs 450 ns per byte written and 795 ns per byte read; one C64 cycle is 1,015 ns. With that timing in the simulation: 1.07 C64 cycles per byte written, 2.16 per byte read (`../firmware/esp32/bench_result.txt`) |
| Board | Routed on four layers: design rule check 0 violations, 0 unconnected. Board audit: 600 pads carry the nets of the netlist, 0 problems (details below the next table). The layout was reviewed by measurement and changed on 3 December 2026 (see "Review of the layout") |

What changed, finding by finding:

| # | Rev C finding | Rev D |
|---|---|---|
| 1 | Trap cuts off a following write | The bus is granted one cycle after the last access to the trapping page. Test `modes`: 11 of 11 store forms correct, 0 writes lost |
| 2 | ROM memory write strobes race the address | Strobes open after the address is on the bus (a delayed copy of the clock) and close with the clock; the address is held until they have closed. Address latches are 74AHCT |
| 3 | I/O RAM write ended by the decoder | The I/O RAM is selected only inside the same window; its write ends with the clock |
| 4 | Write-cycle flip-flop without margin | Replaced: a request is taken in at the rising clock edge by one flip-flop and acknowledged at the falling edge by another; nothing depends on gate delays |
| 5 | ESP32 too fast for 74HCT latches | 74AHCT (3.5 ns set-up) |
| 6 | Late bad-line grab crashes the C64 | The ESP32 only raises a request; the logic grants it when BA has been low for three cycles, or in reset. Test `badline_late` passes with a deliberately dawdling ESP32 |
| 7 | Trap re-arm depends on ESP32 speed | Traps stay armed; the bus is released by a requested cycle. Test `pair_stalls` passes |
| 8 | R/W only released after a write | R/W is driven for the whole grant and released high |
| 9 | Flip-flops power up at random | The logic chips reset their registers at power-up. Test `boot`: /DMA never low |
| 10 | Current into unpowered chips | 74AHCT where the ESP32 drives chips directly; 1 k in series into the logic chips |
| 11 | ESP32 power-up glitches | 220 Ω in the three status lines; the active-low enables moved to pins that do not glitch |
| 12 | Bus overlap with the video chip | Shorter with 74AHCT, not gone: see the README's risks |
| 13 | Read mode cannot tell valid captures | A read is now a requested cycle, which only runs when the cartridge owns the bus |
| 14 | Speed | Measured: the ESP32 is fast enough for one byte per cycle when writing, after the pin layer was rewritten (see "The ESP32's real speed"). Reading takes two cycles per byte |

One limit is new and documented: an `INC $DEF0,X`-type instruction whose
index crosses from a trapped page into an untrapped one still loses a
write. I know of no software that does this.

**The rev D board.** Same size and layer count as rev C (58.4 x 100 mm,
four layers), but arranged differently, because the rev C arrangement with
two sockets added could not be routed: 38 connections stayed open. Now the
dev board sits along the left edge, the four register chips stand in a
column beside it, the two sockets right of those, and the three memories
lie under the dev board with their pin rows across the board, so that
address and data lines run straight from one to the next. With 0.2 mm
tracks this still left 14 connections open; with 0.15 mm tracks and 0.6 mm
vias (0.3 mm hole) it routes completely. Both are inside JLCPCB's
standard limits for four layers (0.09 mm track and gap, 0.15 mm of copper
around a hole). An earlier version had 0.25 mm holes: JLCPCB's order form
charges about 37 dollars extra for those, which I had wrongly taken to be
free.

- KiCad's design rule check: 0 violations, 0 unconnected.
- Board audit (`verify/pcb_audit.py`): every one of 600 pads carries the
  net the netlist gives it; bottom-side chips mirrored correctly;
  connector, sockets and dev-board rows oriented as for rev C; memory
  footprints fit the package drawings; farthest capacitor 5.1 mm from its
  supply pin. Four capacitors (C9, C10, C16, C17) sit on the bottom,
  under the supply pin of their chip on top, joined to it by a via beside
  the pin (since 3 December 2026; see "Review of the layout").
- The circuit that was simulated and the circuit on the board differ in
  one detail: which resistor of the network RN3 pulls up which line. All
  eight resistors are alike, so no simulation was repeated for it.
- The mounting holes near the C64 moved from 31 to 27.5 mm from the finger
  edge to make room for the sockets.
- No track, via or pour comes within 3.6 mm of a mounting-hole centre
  (nearest copper: 3.75 mm).

## Independent review of the board

Before ordering, a reviewer who had seen none of the checks above read the
netlist, the board file and the Gerbers against datasheets and the
Espressif and Commodore documents. No wrong pin, mirrored connector,
5 V path into the ESP32 or Gerber error was found: the edge connector
matches the port's pin table and a proven open cartridge board, the
dev-board rows match Espressif's drawings for both board versions, all
pads carry their nets, and the Gerber set regenerates identically.

What the review did find, and what was done:

| Finding | Done |
|---|---|
| SW1 and SW2 sat under the dev board's antenna, which overhangs the board end by about 6 mm | Moved 5 mm towards the C64, clear of the antenna; SW3 was clear already |
| With a logic chip missing or blank, five enable lines float and the latches and I/O RAM could drive the C64's bus | R22-R26, 10 k pull-ups to 5 V on `nAEN`, `nDOE`, `nCE_IO`, `nWR_H`, `nWR_L` |
| Copper under the mounting-screw heads, among it a 3.3 V track and a `/ROMH` track | A copper keep-out of 3.6 mm radius around every hole, on all layers |
| Two ATF22V10C-10PU can take 180 mA (320 mA worst case) of the 450 mA the C64 allows, and USB does not reliably take the ESP32's load off the C64 | README: the low-power chip for U21, and leave D1 off to run the dev board from USB only |
| Clone dev boards: regulator drop and how the 5V pin is wired are unknown | README: two things to check on a clone before use |
| JP1 can join 5 V and 3.3 V if all three pads are bridged | README warning |
| Parts list called the memory package "525 mil"; the trade name is 450 mil | Corrected; the footprint was right |

Not changed: the antenna still sits over ground copper and points at the
C64, so Wi-Fi range will be reduced; small silkscreen texts are below
JLCPCB's recommended 1 mm height and may print blurred.

The board was routed again after these changes: design rule check 0
violations, 0 unconnected; all audits pass.

**0603 parts (1 December 2026).** All resistors and capacitors went from
0805 (and 1206 for the three 10 uF capacitors) to 0603 with hand-solder
pads; the LED stays 0805. No connection changed, so the logic and timing
simulations are the same circuit as before and were not repeated. The
100 nF capacitors moved 0.3 mm closer to their chips. One connection is
now laid by the script instead of the autorouter: the 3.6 mm of `SD_CS`
between RN3 and the SD header, which the autorouter kept leaving open.
The board was routed again: design rule check 0 violations, 0
unconnected; board audit (644 pads), pin audit and rule check as before.
The 10 uF capacitors keep roughly half their value at 5 V in this size,
which is enough for their job as supply reservoirs.

**Buttons in one row (1 December 2026).** SW3 moved 5 mm towards the C64
and the three buttons now stand in one row, 26.7 mm from the finger edge,
10.2 mm apart. No connection changed.

**Dev board footprint to the bought board (1 December 2026).** The three
alternative socket rows (22.86 / 25.40 / 27.94 mm) became one, 25.40 mm
from the J1 row, after the seller's dimension drawing of the ARCELI clone
that the speed measurements were made on. The drawing also gives the
antenna tip: 29.9 mm from the finger edge, where "about 30 mm" was assumed
before. The pin order in the seller's pin-out picture matches
`CONNECTIONS.md`. The spacing has not been measured on the board itself.
Routed again after both changes: design rule check 0 violations, 0
unconnected; board audit, pin audit and rule check pass.

## Review of the layout

On 3 December 2026 the routed board was reviewed by measurement: a script
read every track, via, pad and copper zone out of the board file and
measured supply paths, ground connections, the ground plane, how far lines
run beside each other, distances to holes and edges, and soldering gaps.
The design rule check was repeated with the copper zones filled afresh and
with the silkscreen checks switched on, and the Gerber files in the order
folder were compared with a fresh export.

Nothing was found that makes the board unusable. What was found, and what
was done about it:

| Finding | Done |
|---|---|
| The autorouter had strung all 5 V pins on one 0.4 mm track: 153 mm and 0.23 ohm from the fingers to D1, which feeds the dev board, and 240 mm and 0.37 ohm to the farthest memory. A Wi-Fi burst of 0.5 A dropped about 0.12 V on it, on top of the diode's drop, and every chip saw that dip | A 5 V backbone 1 mm wide, laid by the script before the autorouter starts (`BACKBONE` in `netlist.py`): from fingers 2 and 3 up the left edge, round the mounting hole on the bottom side, along the left edge and the far end into D1's pad. Now 0.07 ohm to D1; no chip is more than 0.21 ohm from the fingers |
| C16 sits right under the supply pin of U12 on the other side, but the copper between them went round by U22: 23 mm. The board audit measured straight-line distance and called it "directly under the pin" | The script now puts a via beside the supply pin for every capacitor that sits on the other side from its chip (C9, C10, C16, C17). The audit measures the copper path as well and fails above 12 mm: longest now 5.6 mm (C16). It earned its keep at once: the first re-route had the same fault at C9, 31 mm |
| Each ground finger and each 5 V finger left the finger area on one 0.4 mm track, the ground fingers with one via into the plane | Tracks 1.4 mm wide, nearly the width of a finger, and two vias for each pair of ground fingers |
| 29 silkscreen texts were under 0.8 mm high (the smallest 0.55 mm, with lines of 0.08 mm), and 32 silkscreen items lay on top of each other | No text under 0.8 mm, all lines 0.15 mm. The resistor networks are named beside them and their value is in one group label; the SD header's outline is left off to make room for its pin names. Left: the six SD pin names stand within 0.1 mm of the socket outlines, and JP1's outline is 0.4 mm from the board edge |
| 55 of the 83 parts have no printed name | `out/placement.pdf`: both sides, every part with its name, values by colour |
| The two large memories have no 3D model in KiCad, so the case's fit check ran without them | Added to the fit check as blocks 3.0 mm high (the package's maximum): no overlap, 0.4 mm of air |

To make room, U11 moved 0.6 mm to the right and RN1 and RN2 0.3 mm towards
the far end. No connection changed, so the logic and timing simulations
are the same circuit as before and were not repeated. The step that reads
the autorouter's result now also removes tracks the router laid on top of
pre-laid ones and cuts a track where another ends on it, so that every
junction is a proper one.

After the changes: design rule check 0 violations, 0 unconnected, also with
freshly filled zones and every track error listed; board audit 600 pads, 0
problems; pin audit 0 mismatches; rule check as before; the case's fit
check 0 overlaps.

Found in order: the ground plane is one piece and its longest gap is
7 mm; every surface-mount ground pad reaches a via into the plane within
2.8 mm; no inner copper under the fingers; no via in a pad; nothing within
3.5 mm of a mounting-hole centre; one place where a through-hole pin is
closer than 0.5 mm to a surface-mount pad of another part (U21's socket
beside U24, 0.47 mm); the Gerber files in the order folder are the ones
this board exports.

Measured and left as it is, because only a scope on a built board can
judge it:

- **Lines side by side.** Clock and strobe lines run up to 27 mm beside
  one other signal at 0.2 mm or less (`STB_CFG` beside `MD4`; `STB_HI`
  beside `MD1` 20 mm; `PHI2` beside `A6` 23 mm), and `RW` runs 43 mm
  beside `/IO1`. Two thirds of all track is on the two layers that lie
  more than 1 mm from the ground plane, where lines couple more strongly.
  My estimate is a disturbance of 0.1 to 0.3 V against a threshold of
  0.8 V. Nowhere does a line on the inner signal layer run on top of one
  on the bottom for more than 7 mm.
- **Load on the C64's bus.** Each data line is 97 to 133 mm of track with
  five chip pins on it, the address lines A0 to A12 61 to 128 mm with
  three to five, `PHI2` 177 mm with three and the debug header.

Not done: looking at the tracks one by one, and anything that needs the
real board.

## Independent review of the logic

A second reviewer, again without the checks above, read the equations of
the two logic chips, the bus driver and the C64 documents, looking for a
sequence in which the cartridge does the wrong thing.

Not found: a way for the cartridge to take the bus from a CPU that is
writing (beyond the `INC $DEF0,X` case this report already lists), a
state the logic cannot leave by a C64 reset, or anything that damages
hardware.

Found, and what was done. The board is unchanged except for D3; everything
else is in the two logic chips' files and the driver:

| # | Finding | Done | Checked by |
|---|---|---|---|
| 1 | A requested **read** from `$D000-$DFFF` returned the RAM underneath instead of the I/O chip when it ran in the first cycle in which the video chip had pulled BA low: the C64's own address decoder switches the I/O chips off for reads while BA is low. Writes were not affected | U21: a read is acknowledged only at the end of a cycle in which the latches were on the bus and BA is high; otherwise the request stays up and the read is made again. U22: no new request is accepted while one is still up | System simulation, test `ioread`: before 49 wrong reads in 36,000, after 0. Timing bench: before 2 to 8 wrong reads in every run, after 0 in 32 runs with 404 BA falls, placed from 40 ns before to 270 ns after the clock edge |
| 2 | If the ESP32 was reset while it held the bus, the grant stayed and the C64 stood still | Driver: `bus_init()` gives a standing grant back; `bus_request()` looks again two cycles after giving up | System simulation, test `driver` |
| 3 | The request flag crosses from the ESP32's clock to the C64's through one flip-flop. If it hesitated, the "byte waiting" flag could clear without the cycle having run | U22: the flag is not cleared before the delayed clock, 45 ns or more after the flip-flop was clocked | Timing bench, which lets that flip-flop fall either way whenever its input changes too close to the clock: 146 such cases in 32 runs, no byte lost |
| 4 | In Ultimax mode the C64 selects the ROM memories for writes too, so a write cycle into `$8000-$9FFF` or `$E000-$FFFF` set a ROM memory's outputs against the data latch | Driver: `bus_write()` refuses such a range while /GAME is on and /EXROM off | Test `driver` |
| 5 | Trap detection sampled /IO1 and /IO2 a few nanoseconds after the clock fell, where the C64 may already have let go of them, and where it can give a short false select ("I/O glitch") | U22: the trap signal is now a latch that holds what it saw when the clock fell. What counts is the state at the clock edge, as for every I/O chip in the machine | Timing bench with the false select modelled (626 of them in 14 of 32 runs): no false and no missed trap. Sweep of the release moment: the old logic missed traps when /IO ended exactly with the clock, the new one does not; both fail if it ends 5 ns before the clock, which would also break the C64's own I/O chips |
| 6 | Driver: a strobe stretched by an interrupt repeats its cycle; time-outs were counted but not acted on; writes to I/O registers are surrounded by reads; taking ARM away could lose a trap | The ESP32 pin layer holds interrupts off for the length of a strobe; transfers stop and report when a cycle does not run; the address is moved off the I/O area after every access to it; `bus_arm(0)` reports a trap that got in first. Rules for the rest are in `README.md` and `../firmware/core/bus.h` | Tests `driver`, `ioread`, and the stall tests |
| 7 | Switching the C64 off and straight on again could leave the configuration register uncleared | Board: diode D3 across R11 | Board routed again, all audits pass |

Two more things came out of making the simulators stricter for these
fixes, and are fixed as well:

- **Taking the bus on a bad line could cut off a CPU write.** The logic
  waited for three BA-low samples. On a C64 whose video chip changes BA
  just before the clock edge instead of after it, the third sample comes
  one cycle early, in a cycle in which the 6510 may still be writing. U21
  now also requires that the cycle just ended was not a write (it reads
  the C64's R/W line on its own R/W pin while it is not driving it). The
  whole system suite now passes for both BA timings (`simtest --ba-early`).
- **The timing bench's model of a hesitating flip-flop** let the pin and
  the chip's internal feedback take different values. Corrected; it made
  the old runs slightly too lenient, not too strict.

What remains open from this review:

- **A release strobe held high over several C64 cycles** (an interrupt
  above the level the pin layer can hold off, or a flash write on the
  ESP32's other core, in the middle of the 50 ns pulse) releases a trap
  that fires in that time without the firmware seeing it. The capture
  latches still hold that access, and the driver counts such releases
  (`bus_stretched`). The simulation shows it when told to interrupt
  strobes (`simtest --stall-in-strobe pair_stalls`). A cure in the logic
  needs one more chip input than the board has; firmware rule: no flash
  writes while traps are armed.
- **Reads made twice** on a C64 whose BA changes before the clock edge:
  see finding 1. Only registers that change when read notice.
- **Not re-measured:** the strobe on the real ESP32 now masks interrupts,
  which adds a few nanoseconds to the 79.5 ns measured before.
- U21 has one unused input (pin 13, on ground). Wiring the delayed clock
  to it as a reserve was tried and dropped: with that extra track the
  router left a connection open in three attempts out of four.

## Proofs per use case

One proof for the riskiest step of each use case: real 6510 code on the
C64 side, the real bus driver on the ESP32 side, the board's own netlist in
between (`../sim/proofs.c`; the disk copy runs in VICE). These are not the
applications, and none of it has run on hardware.

| Use case | What was shown | Result |
|---|---|---|
| 2 Start menu (and the loading step of 7) | In reset the ESP32 puts a boot program into the ROM memory and pulls `/EXROM`. The KERNAL starts it; it asks for the cartridge to be switched off, starts BASIC, asks for a program, runs it | BASIC comes up with 38911 bytes free, the loaded program runs and prints. C64 halted 110 cycles in all |
| 3 Cartridge images | A bank-switched cartridge (four 8 KB banks, register at `$DE00`) with the register emulated by the ESP32 | Every bank reads back correctly, also after `STA $DE00,X` and `STA ($FB),Y`; a read of the register switches nothing; "cartridge off" shows the RAM underneath |
| 4 Modem | The registers of a SwiftLink-type serial chip in the I/O RAM. A terminal-style program sends five bytes by polling and receives five by interrupt, each placed on a bad line and announced with `/NMI` | "HELLO" out, "WORLD" in, in order; 21 register accesses served |
| 6 Memory expansion | The 17xx register block at `$DF00`: stash three pages into the ESP32, wipe them, fetch them back elsewhere | Data identical, status and length registers as the real one leaves them |
| 8, 9 Looking inside | Under a running program: screen memory, colour memory and video registers read in 11 bad-line grabs, one byte poked | Screenshot identical to the C64's memory, program undisturbed, C64 halted 0.17 % of the time |
| 1 Doom | The prototype's own link code (`../doom/host/cart/link.c`) and C64 program on the real driver: a full picture every second C64 frame, colour memory, sound registers, samples | 25.0 pictures a second, 9,351 bytes in the largest burst, colour memory complete 42 raster lines after the switch (the border lasts 111), C64 halted 29 % of the time |
| 10 Disk archiving | In VICE with full 1541 emulation: a C64 program reads all 683 blocks with the drive's block-read command and hands each over (`../sim/disk/`). The emulator's monitor stands in for the cartridge, so this shows the method, not bus timing; the hand-over itself is the trap-and-read of the memory expansion proof | The copy is byte-identical to the original image |

Two things the proofs turned up, both solved in software:

- **Doom's sound samples.** While the cartridge holds the bus the C64's
  processor stands still, and with it the timer interrupt that plays the
  samples. With the link as the emulator prototype had it, only 5,725 of
  7,819 samples a second were played, with pauses of 9.9 ms. The link now
  plays the samples itself while it holds the bus: 7,950 a second (2 %
  fast), longest pause 0.2 ms. The emulator had hidden this, because its
  monitor stops the timers too.
- **Whose grant is it?** With traps armed and a bus request pending, a
  grant can be either. The firmware tells them apart by a mark: its last
  read in every grant is from an address the trap logic would record as the
  other I/O page. If the mark is still in the capture latches at the next
  grant, nothing trapped. This works when only one of the two pages traps.

The simulator's C64 needed one correction for the cartridge proofs: it let
the video chip's data onto the bus before the ROM select had gone, which
showed as a bus clash at every clock edge. On the real machine the select
goes first; the model now does it in that order.

## The ESP32's real speed

Measured on your dev board (ESP32-S3, 16 MB flash, 8 MB PSRAM, 240 MHz),
with nothing connected to its pins, so without a C64 to wait for:

| | Time |
|---|---|
| One GPIO register write / read | 63 ns / 76 ns |
| One write or read through the chip's fast pin instructions | 13 ns / 21 ns |
| One strobe (50 ns high) | 80 ns |
| The driver, per byte written | 450 ns |
| The driver, per byte read | 795 ns |
| Longest pause of a busy loop, interrupts on / off | 5.8 us / 0.06 us |

The simulation had assumed 50 ns per pin operation. The first run on the
real chip gave 84 ns per write and 138 ns per read, and 1.6 us for a byte:
two C64 cycles per byte, which would have had Doom halt the C64 for more
than half the time. Three changes to the firmware's pin layer brought the
byte time down to 450 ns, with no change to the board:

- the three strobes and the three status lines use the ESP32-S3's
  "dedicated GPIO" instructions instead of registers;
- the pin operations are compiled into the driver instead of being called
  (a call cost about 100 ns, more than the operation inside it);
- the project is compiled for speed, and the driver runs from RAM.

With the measured timing in the simulator's ESP32, a block write runs at
1.07 C64 cycles per byte and a block read at 2.16. Reads stay at two
cycles because the byte has to be fetched from the capture latch before
the next request can go out. The applications mostly write.

The pauses measured are far below what the simulation's stall tests throw
at the logic (5 to 60 us, 20,000 times a second). Not measured: the same
with Wi-Fi or the SD card in use.

## How it was checked

| Check | What it does | Run it |
|---|---|---|
| Pin audit | Compares every chip pin, the edge connector and the dev-board headers with pin tables transcribed from the manufacturers' documents by a helper that never saw the design | `python3 verify/pin_audit.py` |
| Board audit | Reads `cart.kicad_pcb`: net on every pad, mirroring of bottom-side chips, connector and socket orientation, memory footprints against package drawings, capacitor distance | KiCad's Python: `verify/pcb_audit.py` |
| Programming files | Reads the fuse list of each `.jed` file, works out what a 22V10 with those fuses does (from the data sheet's description of the chip, not from the assembler), and compares it with `gal.py` for every combination of the signals involved; then damages single fuses to see that the comparison notices | `python3 verify/jed_check.py` |
| Rule check | Voltage domains, floating inputs, shorted outputs, current into unpowered chips, ESP32 pin restrictions | `python3 verify/rules_check.py` |
| System simulation | A cycle-exact C64 (the "chips" emulator with real KERNAL and BASIC) with an expansion port; the cartridge netlist generated from `netlist.py`; the real driver code from `firmware/core` running as a simulated ESP32 whose pin operations cost time | `make -C sim test` |
| Timing bench | The same netlist in Verilog with datasheet minimum and maximum delays, set-up/hold/recovery checks, SRAM write-timing checks, and a C64 bus model whose timings vary inside their measured ranges | `verify/run_timing.sh` |
| Independent review | A second reader went through netlist and README without my notes | (report folded into the table below) |

Sources for all numbers: `verify/facts_c64.md` (C64 bus), `verify/facts_chips.md`
(chips and ESP32), `verify/pins/` (pin tables, `notes.md`).

## Findings on rev C

| # | Finding | Evidence | Effect | Fix |
|---|---|---|---|---|
| 1 | **A trap takes the CPU off the bus before an indexed store or `INC`/`ASL` has done its write.** The 6510 first reads the address ("dummy read"); that read triggers the trap; the write that follows is lost. | System simulation, test `modes`: 5 of 11 store forms read back wrong, 8 CPU writes lost. Found independently by both reviews. | Breaks software that sets cartridge registers with `STA $DFxx,X` (REU, some cartridge images, possibly terminal programs) | Grant the bus one cycle after the last access to the trapped page. That cycle is the next instruction's opcode fetch, and the cycle after an opcode fetch is always a read. |
| 2 | **Writes into the two ROM memories race the address.** The address latches leave the bus one gate after the clock falls, the write strobe ends three gates later; at the start the strobe can also come before the address. | Timing bench: 62 to 64 of 64 test bytes flagged or corrupt at maximum and at random delays; the memory's datasheet forbids address changes while write is enabled. System simulation flags every such write. | Corrupt cartridge images | End every write strobe with the clock itself; faster address latches (74AHCT574). |
| 3 | **Writes to the I/O RAM are ended by the address decoder, not by the clock.** The decoder lets go 17 to 88 ns after the clock falls, after the address has already changed. | Timing bench: stray-write violations on every C64 write to `$DExx`, 4 to 5 of 64 bytes wrong per run. | Other cells of the I/O RAM get overwritten | Write only while PHI2 is high. Also stops the I/O RAM from driving the data bus into the video chip's half cycle (seen as bus conflicts in the system simulation). |
| 4 | **The flip-flop that starts a write cycle is released and clocked two gate delays apart.** With fast chips that is less than the 3.5 ns it needs. | Timing bench, 8 runs: the write engine stalls in 3 (all-minimum delays and 2 of 6 random-delay runs); in a fourth run 100 of 332 writes into C64 RAM go wrong. | Write cycles that do not happen or are cut short, depending on the individual chips | Restructure: a proper two-stage hand-over of the "byte waiting" flag, clocked by the bus clock. |
| 5 | **The ESP32 can be too fast for the 74HCT574 latches**, which want data 25 ns before the strobe. | Timing bench: set-up violations on U1, U2, U3, U13 whenever a pin operation takes less than about 30 ns. | Wrong address or data latched, now and then | 74AHCT574 (3.5 ns), and a guaranteed gap in the driver. |
| 6 | **Taking the bus on a bad line is only safe for about 36 µs after the firmware has seen it; nothing in the hardware refuses a late grab.** | System simulation, test `badline_window`: no damage up to 36 µs late, corrupted program from 40 µs. | A single late interrupt on the ESP32 crashes the C64 program | Let the hardware decide: a request line, and logic that grants only while BA has been low for three cycles (or the C64 is in reset). |
| 7 | **Re-arming traps depends on the ESP32 being quick** (register writes four cycles apart must each be caught). | Passes with a punctual ESP32 (`pair`: 50/50/50 seen). Not protected against a stall. | A missed register write, silently | Release with a pulse instead of a level, so traps stay armed. |
| 8 | **R/W is let go, not driven high, after a cartridge write.** | Not reproduced in the timing bench. On paper the cartridge releases it 40 to 70 ns later than the C64's own CPU does, which eats into a margin the C64 already uses. | Possible stray write into C64 RAM on some machines | Drive R/W for the whole grant. Costs nothing. |
| 9 | **Two flip-flops can power up set.** | System simulation, test `boot`: in 4 of 8 power-up states /DMA is low for one cycle, in 2 of them with one write of random data. | None at power-up (the C64 is in reset and its RAM is empty) | Solved by the restructuring of 4. |
| 10 | **Current flows into the unpowered 5 V chips when the ESP32 runs from USB and the C64 is off.** 74HCT inputs have a diode to their supply; 74AHCT inputs do not. | Rule check: 14 nets (the eight MD lines, five strobes, reset). `facts_chips.md` section 7. | Back-feeds the C64's 5 V rail; up to 12 mA per line through the read-back resistors | 74AHCT for every chip that takes ESP32 signals. |
| 11 | **ESP32 power-up glitches.** For about 60 µs it drives GPIO1-17 low: against the status buffer's outputs on four pins, and it enables two read-back sources at once. | Rule check E, ESP32-S3 datasheet. | Short conflicts at every power-up; no logic error | Series resistors on the four status lines. |
| 12 | **Bus overlap with the video chip at the end of a granted cycle**, up to about 70 ns with 74HCT latches; and one cycle per bad-line grab in which nobody drives the address bus. | Timing facts; system simulation counts the floating cycles. | Stress on the video chip's outputs; probably harmless | 74AHCT latches shorten it to about 40 ns. Remains a known weakness. |
| 13 | **Read mode cannot tell a valid capture from an invalid one** while the video chip has the bus. | Review; the driver now waits out BA plus one cycle. | Wrong bytes read if the firmware is careless | A "capture valid" status bit. |
| 14 | **Speed.** A block write runs at 1.06 C64 cycles per byte if an ESP32 pin operation takes 50 ns or less, and 2.15 cycles per byte at 100 ns. | System simulation, test `throughput`. | At 2 cycles per byte Doom would halt the C64 for over half the time | Measured since: see "The ESP32's real speed". Address counters are not needed for writing. |

## What checked out

- **Pins:** 0 mismatches. All 19 chips, the 44 edge contacts and both
  dev-board headers match the datasheet tables. The two memory pinouts,
  which I had written from memory, are right.
- **Board:** 628 pads carry the nets of the netlist; all bottom-side chips
  are mirrored correctly; contact 1 is on the left with the fingers towards
  you and A sits under 1; dev-board pin 1 is at the C64 end, J1 on the
  right, rows 22.86 / 25.40 / 27.94 mm apart; the memory footprints fit
  the package drawings; every chip's capacitor is within 3.2 mm of its
  supply pin.
- **Voltages:** no 5 V source reaches an ESP32 pin; no floating inputs; no
  shorted outputs.
- **Function, in the system simulation:** the C64 boots to BASIC with the
  cartridge idle from 8 power-up states; the ESP32 loads C64 RAM and the
  ROM memory while holding reset, and the machine boots afterwards with the
  data intact; plain `STA`/`STX`/`STY` to a register trap correctly;
  bad-line grabs under a running program do no harm when on time.
- **Timing bench:** in the 4 of 8 runs not hit by finding 4, all 332
  cartridge writes into C64 RAM land at the right address with the right
  data, read-back is correct, and all trap captures are correct. No run
  showed R/W still low in the video chip's half cycle.

One orientation fact rests on weaker sources than I would like: that row
1-22 is the upper side of an inserted cartridge. No Commodore document
says it in words; it follows from the Programmer's Reference Guide drawing
and from two open cartridge layouts. Comparing the board with any real
cartridge settles it.

## Not done yet

- The driver as changed after the logic review has only run in the
  simulator. It compiles for the ESP32-S3; the bench on the dev board was
  not repeated.
- Burning the two `.jed` files into real chips. The files are made and
  checked (see the results table); no programmer has seen them.

- On the dev board: the same measurements with Wi-Fi or the SD card busy.
- On the C64: slot dimensions; optionally bus timing.
- Simulation cannot settle: signal quality on the autorouted board, the
  spread between C64 board revisions, and the real phase of the port's
  clock against the video chip's bus control.
