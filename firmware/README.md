# Firmware

| Path | What | State |
|---|---|---|
| `core/hal.h` | The only door to the hardware: the ESP32's GPIO registers as functions | used by both builds |
| `core/pins.h` | Pin numbers and register bits of the cartridge (rev D) | checked against the netlist by the simulator |
| `core/bus.c`, `core/bus.h` | The bus driver: grant, release, traps, block read and write, registers, buttons | runs in the system simulation (`../sim`), all tests pass |
| `esp32/` | ESP-IDF project: `hal.h` on the real ESP32-S3 (`main/hal_esp32.c`) and a bench program for a bare dev board (`main/main.c`) that measures pin speed and pauses | run on a real dev board: 450 ns per byte written, 795 ns per byte read (`esp32/bench_result.txt`). Flash it with `esp32/flash_usb.sh` (first time, with the BOOT and RESET buttons) or `esp32/flash_read.sh` |

The applications (boot menu, cartridge images, modem, disk archiver) do
not exist yet. What exists is a proof of the riskiest step of each, as
firmware routines on this driver with a C64 program to match:
`../sim/proofs.c`, `../sim/tests/*.asm`, `../sim/disk/`. They run in the
system simulation and are the starting point for the real thing.

The Doom link runs on the driver as well: `../doom/host/cart/cart_bus.c`
is its back end for the cartridge, beside the emulator back end.

## The pin layer on the real chip

`hal.h` is two things. In the simulator its functions are calls that cost
simulated time. On the ESP32 (`esp32/main/hal_esp32_inline.h`) they are
inline, and the three strobes and three status pins go through the
ESP32-S3's dedicated GPIO instructions: a GPIO register access takes 63 to
76 ns on this chip, a function call around it another 100 ns, and that was
too slow for one byte per C64 cycle. Consequences for anything built on it:

- Call `hal_esp32_init()` from the task that runs the bus and keep that
  task on its core: the fast pin instructions belong to one core.
- Nothing else may write GPIO 0-31 outputs: the data bus is written from a
  copy of the output register.
- Build with `CONFIG_COMPILER_OPTIMIZATION_PERF` (it is in
  `sdkconfig.defaults`).
- A strobe holds interrupts off for its 50 ns. That stops an ordinary
  interrupt from stretching it over several C64 cycles, which would
  repeat the requested cycle. It cannot stop interrupts above the
  operating system's level, or the other core being halted for a flash
  write: do not write to flash (settings, updates) while traps are armed
  or the bus is held. The driver counts release strobes that took too
  long (`bus_stretched`).
- This change compiles for the ESP32-S3 but has not been run on the dev
  board: the 79.5 ns per strobe in `esp32/bench_result.txt` was measured
  without it and will be a few nanoseconds more.

`esp32/factory_backup/` holds what the dev board ran before the bench
program was flashed.

## What the driver decides for you

After the independent review (`../hardware/VERIFICATION.md`):

- `bus_init()` gives back a grant left standing by an ESP32 that was
  reset while it held the bus.
- `bus_write()` and `bus_read()` return 0 instead of carrying on when the
  bus is not granted, when a cycle does not run in time, or when a write
  would go into `$8000-$9FFF` or `$E000-$FFFF` in Ultimax mode.
- After an access to `$D000-$DFFF` the address latches are moved back to
  a RAM address, because whatever they hold is read in every granted
  cycle.
- A read waits for a cycle in which the video chip leaves the CPU free;
  the logic chips see to that, the driver only waits longer.
- `bus_arm(0)` returns 1 if a trap got in before the disarm.

The rules that stay with the caller are at the top of `core/bus.h`.
