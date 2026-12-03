# C64 ESP32 cartridge

![The cartridge in its case](case/renders/hero.png)

![The assembled board: the ESP32 dev board and the two logic chips plugged in](case/renders/board.png)

A general-purpose expansion-port cartridge for the Commodore 64, built
around a plug-in ESP32-S3 dev board. The ESP32 can write and read the C64's
memory, stand in for cartridge ROM, answer accesses to the I/O area and
drive the C64's control lines, and it brings Wi-Fi, storage and a much
faster processor.

**Status:** the board design is at rev D. Checking the previous revision
against datasheets and in simulation found defects in its control logic;
rev D fixes them with two socketed programmable logic chips and passes all
checks (`hardware/VERIFICATION.md`). The board is routed and the files for
the two logic chips are made. No board has been built. The firmware
so far is the bus driver, plus one proof per use case that runs in the
simulation. The driver's speed is measured on a real ESP32-S3: 450 ns per
byte written, inside one C64 bus cycle. Doom, the first
application, runs as a prototype against the VICE emulator.

| Folder | What |
|---|---|
| `hardware/` | The cartridge: KiCad board, Gerbers for JLCPCB, parts list, build guide |
| `order/` | What to upload to JLCPCB and what to buy at Mouser |
| `case/` | A printable case in the style of a 1980s cartridge, designed in SolidCraft, with product pictures |
| `hardware/USECASES.md` | What the board can be used for, and what it cannot |
| `hardware/VERIFICATION.md` | What was checked, what was found, what is still open |
| `firmware/` | The ESP32 bus driver: runs in the simulator and builds for the ESP32-S3 |
| `sim/` | System simulation: cycle-exact C64 + the cartridge netlist + the firmware |
| `doom/` | Doom with the C64 as screen, sound chip and keyboard: emulator prototype of the first application |

The pictures in `case/renders/` are computer renderings (Blender Cycles) of
the design files in this repository. Nothing in them has been built.

Licences and the third-party parts that are fetched separately:
[LICENSE.md](LICENSE.md).

What the board is meant for (details and limits in `hardware/USECASES.md`):

1. ESP32 programs that use the C64 as screen, sound and keyboard (Doom)
2. Start menu and program loader at power-on
3. Cartridge images (.crt), up to 1 MB
4. Internet modem over Wi-Fi
5. Network, file and computing services for new C64 programs
6. Memory expansion emulation (REU, GeoRAM style)
7. Loading and saving without a disk drive
8. Looking inside a running machine: monitor, screenshots, cheats
9. Development tool: push a program from another computer and run it
10. Archiving floppy disks to image files, fetched over Wi-Fi

The name is a working title. It is set in one place for the board
(`NAME` in `hardware/netlist.py`, plus the front label in `gen_board.py`
and the file name in `build.sh`).
