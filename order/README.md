# Ordering the C64 ESP32 cartridge, rev D

Two orders: the bare boards from JLCPCB, the parts from Mouser. Both lists
were checked on 29 November 2026 (the 0603 resistors and capacitors on
1 December); prices and stock change.

Read `../hardware/VERIFICATION.md` first: the design is checked in
simulation and by two independent reviews, and it has never been built.
Order the minimum quantity.

The findings of the independent logic review are fixed in the logic
chips' files and the driver, and simulated; none of them needed a change
to the board beyond the diode D3 that is already on it. What is left open
is listed in `../hardware/VERIFICATION.md` ("Independent review of the
logic").

## 1. Boards: JLCPCB

1. Go to jlcpcb.com, "Instant Quote", and add the Gerber file
   `jlcpcb/c64-esp32-cart-revD-gerbers.zip`.
2. Check what the form detected: **4 layers**, **58.4 x 100 mm**.
3. Set these and leave the rest as it comes:

| Option | Value |
|---|---|
| PCB Qty | 5 (the minimum) |
| PCB Thickness | **1.6 mm** |
| Surface Finish | **ENIG** |
| Gold Fingers | **Yes** |
| Beveling | **30°** |
| Min via hole size/diameter | 0.3mm/(0.4/0.45mm), the default |
| Mark on PCB | "Remove Mark" if it is free, otherwise as offered |
| PCB Assembly, Stencil | off |

4. The price for five boards was **$25.30** plus shipping. If it comes out
   much higher, an option changed by itself: look at the via hole size
   first (0.25 mm adds about $37).
5. In the Gerber preview, inner layer 1 should be almost solid copper, and
   the board should look like `jlcpcb/board_both_sides.png`.

## 2. Parts: Mouser Belgium

`mouser_basket.csv` holds 28 lines, every one found in stock at mouser.be.

1. Go to mouser.be and open the basket.
2. Drag `mouser_basket.csv` onto "Upload a spreadsheet" (or use "Browse
   your files"). Tell the assistant that the first column is the Mouser
   part number and the second the quantity.
3. Where it asks about packaging, take "Cut Tape".

The total is about **77 euros before VAT**, just above Mouser's 75 euro
limit for free delivery (otherwise 25 euros). If the basket shows less
than 75 euros, add a spare of anything. The list is for one board, with
spares of the cheap parts and of the parts that are easy to damage or
lose: three extra logic chips, one extra large memory, one extra socket of
each kind. Those spares are what lift the order over the limit.

All resistors and capacitors are **0603**; the LED is 0805. If you have
0603 parts in stock, delete those lines (22 to 29 of the file) and check
the total against the 75 euro limit again. The 10 uF capacitors in 0603
keep about half of their value at 5 V; that is enough here, they only
back up the supply next to seventeen 100 nF capacitors.

Not at Mouser, because they did not have them when I looked:

- The two large memories are **Infineon CY62148ELL-55SXI** instead of the
  Alliance AS6C4008-55SIN. Same package, same supply, control and data
  pins, checked against Infineon's datasheet; two address pins are swapped,
  which does not matter for a memory. If you prefer the Alliance part,
  Farnell Belgium had 860 in stock (order code 4260916).
- The small memory is the AS6C62256-55**SCN** (0 to 70 °C) instead of
  -55SIN: the same chip in the same package.
- The push buttons are PTS645S**K**43SMTR92 instead of ...SM43...: same
  size and footprint, a little stiffer.

## 3. What the two orders do not cover

- **The ESP32-S3 dev board.** You have one; the board is drawn for exactly
  that ARCELI clone (pin rows 25.4 mm apart). Before it goes on this board,
  check the two points about clone boards in `../hardware/README.md`
  ("Power").
- **A programmer for the two logic chips**, for example an XGecu T48. The
  files to burn are `../hardware/gal/U21.jed` and `U22.jed`.
- An SD card module, if you want one on J4.
- **For the case** (`../case/README.md`): four M3 x 30 socket head cap
  screws, four M3 nuts, four stick-on rubber feet (11 mm round, 5 mm high),
  and the resin.

## What is in which file

| File | What |
|---|---|
| `jlcpcb/c64-esp32-cart-revD-gerbers.zip` | The board, for JLCPCB |
| `jlcpcb/board_both_sides.png` | What it should look like |
| `mouser_basket.csv` | Mouser part numbers and quantities, with what each line is for |
| `../hardware/BOM.csv` | The full parts list by reference, for any other supplier |
