# Licences

Copyright (c) 2026 Tom Michiels.

| What | Licence |
|---|---|
| The hardware design: `hardware/`, `order/`, `case/`, with their documents, pictures and generating scripts | [CERN Open Hardware Licence Version 2 - Permissive](LICENSES/CERN-OHL-P-2.0.txt) (CERN-OHL-P-2.0) |
| The software: `firmware/`, `sim/`, `doom/`, and the presentation's build script | [MIT](LICENSES/MIT.txt) |
| `presentation/c64-esp32-cartridge.pptx` | CERN-OHL-P-2.0, as documentation of the hardware |

Source location for the hardware: https://github.com/Tom-Michiels/c64-esp32-cart

This is an untested prototype. Both licences disclaim all warranty; read
`hardware/VERIFICATION.md` before you build anything from it.

## Not in this repository

These are other people's work. The build scripts expect them where the table
says; none of them is covered by the licences above.

| What | Where it goes | From | Licence |
|---|---|---|---|
| "chips" emulators by Andre Weissflog | `sim/third_party/chips/` | https://github.com/floooh/chips (commit 7ef8776) | zlib |
| doomgeneric | `doom/host/doomgeneric-src/` | https://github.com/ozkl/doomgeneric (commit e257a09) | GPL-2.0 |
| Freedoom 0.13.0 | `doom/wads/freedoom-0.13.0/` | https://github.com/freedoom/freedoom/releases/tag/v0.13.0 | BSD-3-Clause |
| Freerouting 1.9.0 | `hardware/tools/freerouting-1.9.0.jar` | https://github.com/freerouting/freerouting/releases/tag/v1.9.0 | GPL-3.0 |
| SolidCraft 0.53 | `../solidcraft/` (next to this repository), built with `cargo build --locked --release -p solidcraft-cli` | https://github.com/tangency-labs/solidcraft (commit 268da0dc) | Apache-2.0 |

A program that links doomgeneric is a GPL work as a whole; the MIT licence
here covers this repository's own files only.

The C64's KERNAL, BASIC and character ROMs are not here either: the
simulator reads them from an installed VICE emulator.

Engraved on the case and used in the documents are the names "C64" and
"ESP32", which belong to their owners; this project is not affiliated with
them.
