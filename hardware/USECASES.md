# What the C64 ESP32 cartridge is for

Each use case below says what you would do with it, which parts of the
board it relies on, and what it cannot do. "Supported" means the board has
the hardware for it. **Nothing here works until the firmware for it is
written**, and none of it has been tried on a real machine. For use cases
1, 2, 3, 4, 6, 8, 9 and 10 the riskiest step runs in simulation, with real
6510 code and the real bus driver (`VERIFICATION.md`, "Proofs per use
case"). Use cases 5 and 7 are built from the same steps (a trap as a call
gate, block transfers, the start menu) but have no proof of their own.

## The building blocks

| Block | What it gives | Parts |
|---|---|---|
| Write into the C64 | The ESP32 writes any RAM or I/O address, one byte per cycle (speed measured on a real ESP32-S3) | U1-U3, U21, U22 |
| Read from the C64 | The ESP32 reads any address, one byte per two cycles | U10, read mode |
| Trap | A C64 access to `$DE00-$DEFF` and/or `$DF00-$DFFF` halts the CPU right after the instruction that made it; the ESP32 sees the address (6 bits), read/write and the data, acts, and lets it continue | U11, U20, U10, U21, U22 |
| Take the bus unasked | The ESP32 asks for the bus; the logic grants it while the C64 is in reset, or on the next bad line when the VIC has already stopped the CPU | `FREQ`, U21 |
| ROM emulation | 2 x 512 KB RAM that the C64 sees as cartridge ROM, 64 banks | U17, U18, U13 |
| I/O RAM | 2 x 512 bytes at `$DE00-$DFFF` that the C64 reads and writes at full speed and the ESP32 can change | U19 |
| Control lines | `/EXROM`, `/GAME`, `/IRQ`, `/NMI`, `/RESET` under ESP32 control | U14, Q1, U12 |
| Buttons | Three push buttons on the cartridge that the ESP32 software can read | SW1-SW3, U9 |

Two rules shape everything:

- **The C64 cannot be made to wait for an answer.** A read from the
  cartridge must already be sitting in RAM (U17-U19). The ESP32 learns about
  the access one cycle later and prepares the next answer then.
- **The ESP32 can only change C64 memory or the I/O RAM while it has the
  bus:** inside a trap, in reset, or after grabbing it on a bad line. The
  control lines and the bank register need no bus.

## 1. ESP32 programs that use the C64 as screen, sound and keyboard

Doom is the first (emulator prototype in `../doom`). Anything the ESP32-S3 can run fits the same pattern:
other game ports, a video player, emulators of other machines.

- Uses: write into the C64 (picture, SID registers, samples), trap (the C64
  program hands over keyboard and joystick bytes through `$DE00`).
- Starts by itself at power-on (use case 2) instead of typing a `POKE`.
- Limits: as measured in the emulator prototype. About 10 KB per picture, so
  roughly a quarter of the CPU time is taken at 25 pictures per second.

## 2. Start menu and program loader

Switch on, get a menu, pick a program from SD card or Wi-Fi, it runs.

- Uses: take the bus in reset to put a small boot program into the ROM RAM,
  `/EXROM`, `/RESET`; then traps and writes to load the chosen file.
- Sequence: the ESP32 holds `/RESET`, forces a grant, loads the boot image
  into U17, pulls `/EXROM` low, releases reset. The C64 finds a cartridge
  and runs it. The boot program asks for a file through `$DE00`; the ESP32
  writes it into RAM, releases `/EXROM` and lets the C64 `RUN` it.
- The buttons give the menu a way in at any time: for example one button
  to reset the C64 back into the menu, one to restart the current program.
- Limits: single-file programs. Multi-part programs see use case 7.

## 3. Cartridge images (.crt)

- Uses: ROM emulation, bank register, `/EXROM` and `/GAME`, traps for the
  cartridge's own registers.
- How bank switching works here: the cartridge's register write to
  `$DExx`/`$DFxx` halts the CPU; the ESP32 reads what was written, sets the
  bank register and control lines the way that cartridge type would, and
  releases. The mapping logic is software, so new types need no hardware.
- Supported by the hardware:
  - plain 8 KB, 16 KB and Ultimax cartridges (no traps needed)
  - types that switch banks by writing or reading `$DE00-$DFFF`: Ocean,
    Magic Desk, C64 Game System, Dinamic, Fun Play, Super Games, Comal-80,
    Simons' BASIC and similar
  - EasyFlash images up to the full 1 MB, including their 256 bytes of RAM
    at `$DF00` (that page can run without traps)
- Not supported:
  - freezer cartridges (Action Replay, Final Cartridge III, Retro Replay):
    their freeze button needs cycle-exact logic, and their own RAM at
    `$8000` cannot be written by the C64 on this board
  - saving from inside EasyFlash games (they reprogram their flash chip;
    C64 writes to `$8000-$BFFF` do not reach U17/U18)
  - cartridges that switch banks by address alone (Zaxxon) or by timing
    (Epyx FastLoad)
- Limits: every bank switch stops the CPU for a few microseconds. Programs
  that switch banks inside tightly timed raster code may glitch. Register
  addresses are seen modulo 64. Register writes of any form work, also
  indexed ones like `STA $DE00,X`.

## 4. Internet modem

Existing terminal programs talking to bulletin boards over Wi-Fi.

- Uses: I/O RAM as the registers of an emulated serial chip (the ACIA of a
  SwiftLink or Turbo232 cartridge at `$DE00`), traps to react to register
  reads and writes, `/NMI`, take-the-bus-on-a-bad-line to deliver the first
  incoming byte, the ESP32's Wi-Fi.
- How: the terminal program reads and writes the four ACIA registers. Reads
  are answered from the I/O RAM; each access traps, and the ESP32 updates
  status and the next received byte before the CPU carries on. A byte that
  arrives while the C64 is doing something else is placed during the next
  bad line and announced with `/NMI`.
- Needs software that supports a SwiftLink-type cartridge. Programs that
  only know the user-port modem will not work: that is a different
  connector.
- Limits: the screen must be on (no bad lines otherwise, so no way to
  deliver the first byte). With Wi-Fi on, power the dev board from USB: the
  C64's 5 V supply is marginal for it.

## 5. Network, files and computing for new C64 programs

Programs written for this cartridge: fetch a web page, load and save files
on the SD card, ask the time, hand a calculation to the ESP32.

- Uses: trap as a call gate (write a command to `$DE00`), I/O RAM for
  results the C64 polls, writes into the C64 for bulk data.
- This is the easiest kind of software to get right: the C64 asks, the CPU
  is halted while the ESP32 answers, nothing depends on timing.

## 6. Memory expansion emulation

- REU (17xx RAM expansion): its registers at `$DF00-$DF0A` live in the I/O
  RAM and trap; the transfer command becomes a block read or write by the
  ESP32 against its own memory (several megabytes).
- GeoRAM-style paged RAM: the window at `$DE00` is the I/O RAM, running
  without traps; a write to the page register at `$DFFE/$DFFF` traps and
  the ESP32 swaps the 256 bytes.
- Limits: functional, not cycle-exact. Transfers run at the ESP32's pace
  and page swaps take around a millisecond, so RAM disks and GEOS should
  work, demos that count REU cycles will not. The REU's "start on write to
  `$FF00`" option is not available.

## 7. Loading and saving without a disk drive

- Uses: start menu ROM (use case 2), traps, read and write.
- How: the boot program points the KERNAL's LOAD and SAVE vectors at a stub
  that calls the cartridge. `LOAD "NAME",8` then comes from the SD card;
  `SAVE` works because the ESP32 can read C64 memory.
- Limits: only programs that load through the KERNAL. Games with their own
  fast loaders talk to the disk drive directly over the serial port, which
  this cartridge is not connected to.

## 8. Looking inside a running machine

Memory monitor, screenshots, cheats ("pokes"), watching variables from the
Mac over Wi-Fi while a program runs.

- Uses: take the bus on a bad line, read, write.
- How: on every bad line the VIC stops the CPU for 40 cycles. Once BA has
  been low for three cycles the CPU is guaranteed to be halted; the logic
  then grants a waiting request without the program's help. The ESP32
  does its reads and writes and lets go.
- A button is the natural trigger: press it and the ESP32 takes the next
  bad line to capture a screenshot or apply a cheat.
- Limits: needs the screen switched on. The ESP32 only asks; the logic
  takes the bus on the next bad line, so nothing depends on the ESP32
  being on time. CPU registers cannot be read, so a full freeze-and-resume
  snapshot is not possible.

## 9. Development tool

Send a freshly assembled program from the Mac over USB or Wi-Fi and have it
running a second later; reset the C64 remotely; read back memory after a
crash (after reset, C64 RAM is largely intact).

- Uses: reset, take the bus in reset, write, read, start menu.

## 10. Archiving floppy disks

Copy the disks in a real drive to image files (`.d64`, `.d71`, `.d81`) held
by the ESP32, and fetch them from another computer over Wi-Fi. The reverse
works the same way: write an image back onto a real disk.

- Setup: the drive stays on the C64's serial port as always. The cartridge
  has no connection to the drive; the C64 reads the disk and hands the data
  to the cartridge.
- Uses: start menu ROM (use case 2) to bring the copy program, trap as a
  call gate, read from the C64 (write into it when writing a disk), the
  ESP32's Wi-Fi, flash or SD card.
- How: the copy program asks the drive for one block at a time (the drive's
  own block-read command, `U1`), collects its 256 bytes in a buffer and
  writes to `$DE00`. The CPU halts, the ESP32 reads the buffer out of C64
  memory, adds it to the image and lets the C64 fetch the next block. Read
  errors the drive reports go into the image's error table, so a damaged
  block is marked as such. The finished image is stored on the ESP32 (flash
  or SD card) and offered for download on a web page it serves.
- Buttons: one press can mean "archive the disk that is in the drive now",
  with the ESP32 numbering the files, so a pile of disks needs no typing.
- Size: 175 KB for a 1541 disk side, 350 KB for a 1571 disk, 800 KB for a
  1581 disk. The recommended dev board has 8 MB of RAM and 16 MB of flash.
- Speed: with the drive's standard protocol (about 400 bytes per second) a
  1541 disk side takes 8 to 10 minutes. The copy program can instead load
  its own fast transfer routine into the drive, as the disk copiers of the
  time did; those copied a side in about a minute. That is a software
  choice and needs nothing from the board. Both figures are estimates, not
  measurements.
- Limits:
  - Sector copies only: whatever the drive's own software can read.
    Copy-protected originals that depend on non-standard tracks need a raw
    track image (`.g64`, `.nib`), and reading those takes a drive with a
    parallel cable to the C64's user port. This board neither provides nor
    prevents that.
  - While a block is coming in from the drive the ESP32 must leave the bus
    alone (no bad-line grabs): the C64's CPU does the serial timing itself.
  - With Wi-Fi on, power the dev board from USB.
  - Tapes are not covered: nothing here was worked out for the Datasette.

## Not possible with this board

| Wish | Why not |
|---|---|
| Raw track copies of copy-protected disks | Needs a drive with a parallel cable to the user port; sector copies work (use case 10) |
| The ESP32 reading a drive on its own, with the C64 off | The drive is on the serial port, which the board is not connected to |
| Freezer button | Needs logic that reacts within one bus cycle |
| Replacement KERNAL | Needs per-cycle switching of `/GAME` depending on the address |
| Disk drive emulation for games with fast loaders | The drive is on the serial port, not the expansion port |
| User-port devices (user-port modem, WiC64 software) | Different connector |
| Sound from the ESP32 mixed into the C64's audio | The expansion port has no audio pin |
| Speeding the C64 up | The 6510 stays the CPU; the ESP32 can only do work for it |
