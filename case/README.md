# Case for the C64 ESP32 cartridge

![The case with the board in it](renders/hero.png)

| | |
|---|---|
| ![From the far end](renders/rear.png) | ![From above](renders/top.png) |
| ![From the side](renders/side.png) | ![Keys and label](renders/detail.png) |

The board on its own, with the ESP32 dev board and the two logic chips
plugged in, is in `renders/board.png`, `renders/board_top.png` and
`renders/board_bottom.png`.

These are renderings of the design files, made with Blender Cycles; the
case has not been printed. Two things in them are finishing steps and not
part of the print: the engraved name, stripes and numbers are filled with
paint, and the resin is polished clear.

A two-part case for resin printing in a dark, smoked transparent resin, with
three button caps. Designed in [SolidCraft](https://github.com/tangency-labs/solidcraft)
0.53 as command scripts: `gen_case.py` holds every dimension and writes the
scripts, `solidcraft-cli` builds them.

**Status: designed and checked in CAD, never printed.** Four numbers about
your C64 and three about your dev board are assumptions (see "Measure
first"). Measure them, put them in `gen_case.py`, and build again before
printing.

## What it is

- **Upper shell**: covers the board and the ESP32 dev board on its sockets.
  One opening in the far wall takes both USB-C plugs.
- **The look** follows cartridges of the 1980s: bevelled instead of rounded
  edges; five grip ribs across the far end of the lid that run on down
  both sides; a sunk label field with "C64 ESP32" in slanted Futura, four
  stripes that thin out and "EXPANSION CARTRIDGE"; one groove all round
  the upper shell; three square keys in a sunk field, numbered 1 to 3.
- **Lower shell**: a tray with a rim that the upper shell sits over, four
  feet, and a nut pocket in the bottom of each foot.
- **Neck**: both shells continue as a low sleeve towards the C64. It goes
  into the cartridge opening, so the tall part ends just behind the C64's
  rear wall.
- **Screws**: four M3 x 30 socket head cap screws from the top, through the
  board's own mounting holes, into M3 nuts in the feet. The rubber feet
  cover the nuts.
- **Keys**: three loose square pins with a collar. They rest on the push
  buttons and cannot fall out once the case is closed.

| | |
|---|---|
| Outside, without neck | 63.6 x 82.8 x 28.4 mm |
| Neck | 63.6 wide, 12.7 high, 8.8 long |
| Walls | 2.2 mm; 1.3 mm at the bottom of the grooves and the engraving |
| Room above the board | 19.0 mm; the dev board's tallest parts reach 15.8 mm |
| Room below the board | 3.4 mm |
| Feet | 11 mm round, 5.8 mm long, plus a 5 mm rubber foot |

## Measure first

These are in the first lines of `gen_case.py`.

**Your C64 (breadbin)**

| Name | Assumed | How to measure |
|---|---|---|
| `C64_WALL_Y` | 19.0 mm | Plug in any cartridge board fully. From the outside of the C64's rear wall to the board's finger edge: measure how much of the board sticks out and subtract from its length |
| `DESK_TO_PCB_TOP` | 18.0 mm | From the desk to the top face of that plugged-in board. This sets the length of the feet |
| Opening | at least 64.5 x 13.5 mm | Width and height of the cartridge opening in the rear wall, and where the board sits in it. The neck is 63.6 x 12.7 mm, with the board's top face 5.5 mm under the neck's top |
| Rear wall | flat and upright | If the wall around the opening leans or steps, tell me its shape |

If `C64_WALL_Y` comes out above 20.5 mm, the buttons would sit inside the
front wall of the case: that needs a change to the board, not to the case.

**Your dev board on its sockets**

| Name | Assumed | How to measure |
|---|---|---|
| `SOCKET_H` + `HEADER_H` + `DEV_PCB_T` | 8.5 + 2.54 + 1.6 mm | With the dev board plugged into its two sockets: from the cartridge board's top face to the dev board's top face (12.6 mm assumed) |
| `USB_X` | 12.4 and 23.1 mm | Centres of the two USB-C sockets, from the cartridge board's left edge. Taken from the seller's drawing, good to about half a millimetre |
| `USB_PLUG_W`, `USB_PLUG_H` | 13 x 8 mm | The moulded grip of your USB-C cables. It has to go 9 mm into the case |

## Print

Files in `print/`: `case_top`, `case_bottom` and `case_button`, each as STEP
and STL. Print the button three times.

- Resin: a smoked or dark transparent one. Brittle resins crack at the
  screw tubes; a tough or ABS-like transparent resin is the safer choice.
- Orientation: tilt the shells 30 to 45 degrees with the outside faces
  away from the supports, so that support marks end up inside. Clear resin
  shows every mark.
- The engraving is 0.4 mm deep, the label and key fields 0.5 and 0.6 mm,
  the grooves 0.9 mm. They print best facing away from the build plate.
  The smallest letters are 2 mm high: check that your printer and resin
  resolve them, or make them larger (`style_top` in `gen_case.py`).
- After curing, wet-sand the outside (800 to 2000 grit) and clear-coat it
  if you want it glass-like. Uncoated, it stays frosted where sanded.
- For the look in the pictures, fill the engraving with paint before the
  clear coat: white for the name, the small text and the numbers; red,
  orange, yellow and blue for the four stripes. Flood the engraving, let
  it set, and wipe the surface clean.
- Check the fit of an M3 nut in a foot and of a cap in its hole on the
  first print; printers differ by a few tenths.

## Assemble

1. Press an M3 nut into each foot from below. A drop of glue keeps it in.
2. Lay the finished board in the lower shell, fingers out through the
   neck. It rests on four posts.
3. Drop the three keys into the upper shell from the inside, turn
   the shell over while holding them, and lower it over the board. Its
   four tubes land on the board around the screw holes.
4. Four M3 x 30 screws from the top. Tighten gently: resin cracks.
5. Stick a rubber foot (11 mm round, 5 mm high, for example 3M Bumpon
   SJ5303 clear) under each foot.

The dev board's own BOOT and RST buttons are not reachable with the case
closed. Flashing through the USB-C socket marked for the serial converter
does not need them.

## Checked

`./build.sh` rebuilds the parts and puts shells, caps, a block model of the
dev board with two USB plugs, and KiCad's 3D model of the cartridge board
together. The two large memory chips under the board are added as blocks,
3.0 mm high, because KiCad has no 3D model for their package. SolidCraft's interference check then finds **no overlap** between
the case parts and anything else. Closer than 0.3 mm are only the pairs that
are meant to be: the two shells where they meet, and each key 0.1 mm under
its guide.

Not checked: the real dev board (only its drawing), the C64 (only
assumptions), and whether the tall thin screw tubes survive in your resin.

## Files

| File | What |
|---|---|
| `gen_case.py` | All dimensions; writes the SolidCraft scripts into `build/` |
| `build.sh` | Builds the parts, exports `print/`, runs the fit check |
| `check.sh` | Builds one part and prints what SolidCraft measured |
| `render.sh`, `blender_scene.py` | Product pictures into `renders/` (`./render.sh final`): the case from SolidCraft and the board from KiCad, lit and rendered in Blender Cycles. The dev board, the two logic chips and the two large memories are simple models made in the script |
| `board.step` | The cartridge board with its parts, exported from KiCad |
| `print/` | STEP and STL of the three parts |
| `renders/` | Pictures |
