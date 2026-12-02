# System simulation

A cycle-exact C64 with an expansion port, the cartridge's own netlist
plugged into it, and the real bus driver running as a simulated ESP32.

```
make test          # all tests against ../hardware/netlist.py
build/simtest --roms <VICE C64 ROM folder> [-v] [--op NS] [--stall HZ MIN MAX] <test>|all
```

| Part | What |
|---|---|
| `third_party/chips/` | The "chips" emulator by Andre Weissflog (zlib licence): pin-level 6510 with the real RDY behaviour, VIC-II with bad lines, CIAs, SID. Unmodified |
| `sys.c` | The C64 around it: one bus cycle = clock low (video chip), clock high (CPU or cartridge); /DMA, /EXROM, /GAME, the I/O and ROM selects, BA, interrupts and reset on an expansion port. KERNAL, BASIC and character ROM come from the installed VICE |
| `gen_cmodel.py`, `netsim.c` | The cartridge: every chip, pin, net and pull resistor from `../hardware/netlist.py`, the logic equations from `../hardware/gal.py`. Four-valued signals, bus conflicts are detected. Each chip reacts one step after its inputs; nanosecond timing is the other bench's job (`../hardware/verify/`) |
| `esp.c` | The ESP32: runs `../firmware/core/bus.c` in a thread; every pin operation costs simulated time, by default what was measured on a real ESP32-S3 (`--op NS` gives a flat cost instead), optionally with random stalls (not inside a strobe unless asked) |
| `tests.c`, `tests/*.asm` | The tests: a firmware part, a 6510 program, and checks on memory and on bus statistics |
| `proofs.c` | One proof per use case, run as tests `bootmenu`, `crt`, `reu`, `modem`, `readout`, `doom`: what the ESP32 would do, as firmware on the real driver, against real 6510 code |
| `disk/` | The disk archiving proof, in VICE with full 1541 emulation: `disk/run.sh` (opens a VICE window for about a minute) |

What it reports as failures, whatever the test: bus conflicts, memory
written with undefined signals, CPU writes lost because the CPU was cut off
the bus, R/W low in the video chip's half cycle, cartridge reads of
registers that change when read, driver time-outs, transfers the driver
refused.

Options: `--ba-early` models a video chip that changes BA just before the
clock edge instead of just after it; `--stall-in-strobe` lets the random
stalls fall inside strobes too, as on an ESP32 pin layer that leaves
interrupts on (test `pair_stalls` then loses a trap: see
`../hardware/VERIFICATION.md`).

Results: `revD_result.txt` (rev D, all 18 pass), `revD_result_ba_early.txt` (the same with
`--ba-early`), `ioread_before_fix.txt` (the I/O read test on the logic before the independent
review: it fails), `disk/result.txt`, and for comparison
`../hardware/revC/sim/revC_baseline_result.txt` (rev C, 5 of 7 fail).
