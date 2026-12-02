# Pin tables — sources, package facts, open points

All tables were transcribed on 2026-11-17 from documents fetched from the web that day.
Nothing was filled in from memory, and no design file of the project was read.

Conventions used in the CSV files

- `pin,name,direction,note`; direction is one of `in / out / io / power / nc`.
- ICs: direction is seen from the IC. C64 port: direction is seen from the C64 (`out` = driven by the C64).
- An overbar in the source is written as a leading `/` (logic ICs, C64 port). The Alliance SRAM datasheets
  print `CE#`, `WE#`, `OE#` themselves, so those names are kept as printed.
- All IC pinouts are the top view of the stated package, pin 1 at the notch/dot, counted counter-clockwise.

## Things that need attention (summary)

1. **Nexperia could not be fetched.** `assets.nexperia.com` and `www.nexperia.com` answer HTTP 403 to
   automated clients (curl and the fetch tool). All 74-series tables therefore come from **TI** datasheets,
   each cross-checked against a second document (another TI family datasheet and/or Diodes Inc.).
   Nexperia pin names (D0..D7, Q0..Q7, CP, nOE ...) were *not* verified.
2. **TI SN74HCT574 datasheet SCLS177H (Aug 2024) contains a wrong pin table.** "Table 3-1. Pin Functions"
   lists `1OE, 1A1, 2Y4, 1A2 ... 2OE, VCC` (a '244 pinout). The pin *diagram* on the same page is the
   correct '574 pinout. The CSV follows the diagram; confirmed by the diagrams in TI CD74HCT574 (SCHS183E)
   and TI SN74HC574 (SCLS148H).
3. **TI SN74HCT273 datasheet SCLS068H (Feb 2025) contains a wrong pin diagram.** The
   "DB, DW, N, NS, or PW package (Top View)" drawing labels pin 8 = 4Q and pin 9 = 4D. Its own
   "Table 4-1. Pin Functions" and its FK drawing say pin 8 = 4D, pin 9 = 4Q. The CSV follows the table;
   confirmed by TI CD74HCT273 SCHS174D (diagram and table) and TI SN74HC273 SCLS136F (table).
4. TI SN74AHCT74 SCLS263R and SN74AHCT00 SCLS229L have scrambled TYPE/DESCRIPTION columns in their pin
   tables (pin numbers and names are right and match the diagrams). Directions in the CSVs follow the
   function tables / the second source.
5. **74HCT126**: TI has no SN74HCT126 (URL returns 404); the TI HCT126 is CD74HCT126 (SCHS416). Same pinout
   and polarity in Diodes Inc. 74HCT126.
6. C64 port: no Commodore document was found that says in words which row is on the component side of a
   cartridge. See the C64 section for exactly what each source says and what is derived.
7. AS6C62256: the datasheet PDF is on alliancememory.com but I could not find the product page that links
   it (the AS6C4008 PDF *is* linked from its product page), so I cannot confirm Rev 1.2 is the latest.

## 1. AS6C4008-55SIN (Alliance Memory, 512K x 8 SRAM, 32-pin SOP)

- Source: <https://www.alliancememory.com/wp-content/uploads/AS6C4008.pdf> — "AS6C4008 512K X 8 BIT LOW
  POWER CMOS SRAM", August 2009, v1.4 (linked from <https://www.alliancememory.com/as6c4008/>).
- Pinout: page 2, "PIN CONFIGURATION", figure "SOP/ P-DIP" (read from the rendered page image, not only
  from extracted text).
- Ordering table (p.14): "AS6C4008-55SIN 512k x 8 5V 32pin 450mil SOP -40ºC to 85ºC 55"; part numbering:
  "S = 32 pin 450 mil SOP", "I = Industrial", "N = Lead Free ROHS Compliant".
- Package drawing p.8 "32 pin 450 mil SOP Package Outline Dimension" (INCH is base, MM is reference):

  | Sym | Meaning (from the drawing) | inch | mm |
  |---|---|---|---|
  | E  | body width | 0.445 ±0.005 | 11.303 ±0.127 |
  | E1 | overall width across leads (tip to tip) | 0.555 ±0.012 | 14.097 ±0.305 |
  | e  | lead pitch | 0.050 (TYP) | 1.270 (TYP) |
  | D  | body length | 0.817 (MAX) | 20.75 (MAX) |
  | A  | overall height | 0.118 (MAX) | 2.997 (MAX) |
  | A1 | stand-off | 0.004 (MIN) | 0.102 (MIN) |
  | A2 | body thickness | 0.111 (MAX) | 2.82 (MAX) |
  | b  | lead width | 0.016 (TYP) | 0.406 (TYP) |
  | c  | lead thickness | 0.008 (TYP) | 0.203 (TYP) |
  | L  | foot length | 0.0347 ±0.008 | 0.881 ±0.203 |
  | L1 | lead length (body to tip) | 0.055 ±0.008 | 1.397 ±0.203 |
  | S  | end distance (drawn at the end lead; meaning not stated) | 0.026 (MAX) | 0.660 (MAX) |
  | y  | coplanarity | 0.004 (MAX) | 0.101 (MAX) |

  Only D is given as a MAX with no nominal. "Meaning" is my reading of where each symbol sits in the
  drawing (E in the end view on the body, E1 in the top view across the lead tips, D along the body).
- Note: this is a wide ("450 mil") SOP — 14.1 mm across the leads, not a 300-mil SOIC.

## 2. AS6C62256-55SIN (Alliance Memory, 32K x 8 SRAM, 28-pin SOP)

- Source: <https://www.alliancememory.com/wp-content/uploads/AS6C62256-23-March-2016-rev1.2.pdf> —
  "AS6C62256 32K X 8 BIT LOW POWER CMOS SRAM", Rev 1.2, March 23 2016 (page header still says
  "February 2007", the date of Rev 1.0).
- Pinout: "PIN CONFIGURATION", figure "PDIP/SOP" (read from the rendered page image).
- Ordering table: "AS6C62256-55SIN 32k x 8 2.7-5.5V 28pin 330mil SOP -40ºC to 85ºC 55".
- Package drawing "28 pin 330 mil SOP Package Outline Dimension":

  | Sym | Meaning (from the drawing) | inch | mm |
  |---|---|---|---|
  | E  | body width | 0.340 (MAX) | 8.636 (MAX) |
  | E1 | overall width across leads (tip to tip) | 0.465 ±0.012 | 11.811 ±0.305 |
  | e  | lead pitch | 0.050 (TYP) | 1.270 (TYP) |
  | D  | body length | 0.728 (MAX) | 18.491 (MAX) |
  | A  | overall height | 0.120 (MAX) | 3.048 (MAX) |
  | A1 | stand-off | 0.002 (MIN) | 0.05 (MIN) |
  | A2 | body thickness | 0.098 ±0.005 | 2.489 ±0.127 |
  | b  | lead width | 0.016 (TYP) | 0.406 (TYP) |
  | c  | lead thickness | 0.010 (TYP) | 0.254 (TYP) |
  | L  | foot length | 0.05 (MAX) | 1.270 (MAX) |
  | L1 | lead length (body to tip) | 0.067 ±0.008 | 1.702 ±0.203 |
  | S  | end distance (drawn at the end lead; meaning not stated) | 0.047 (MAX) | 1.194 (MAX) |
  | y  | coplanarity | 0.003 (MAX) | 0.076 (MAX) |

  Body width E and body length D are given only as MAX values. This is a "330 mil" SOP — 11.8 mm across
  the leads, wider than a 300-mil SOIC-28 (and narrower than the 4008's package).

## 3. 20-pin logic (SO20 = TI package "DW", SOIC-20)

| CSV | Primary source (TI) | Cross-check | Result |
|---|---|---|---|
| 74HCT574 | SN74HCT574 SCLS177H, Aug 2024 — **diagram** | CD74HCT574 SCHS183E (Oct 2022) diagram; SN74HC574 SCLS148H (May 2022) diagram | agree; TI's own Table 3-1 is wrong (see top) |
| 74LVC574A | SN74LVC574A SCAS301R, Mar 2005 — page-1 diagram | Diodes 74LVC574A DS35898 Rev. 1-2 | agree |
| 74LVC573A | SN74LVC573A SCAS300S, May 2014 — diagram + table | Diodes 74LVC573A DS35897 Rev. 2-2 | agree |
| 74HCT273 | SN74HCT273 SCLS068H, Feb 2025 — **table** | CD74HCT273 SCHS174D (Oct 2025); SN74HC273 SCLS136F (Apr 2022) | agree; TI's own DW diagram has 8/9 swapped (see top) |
| 74LVC244A | SN74LVC244A SCAS414AG, June 2026 — Figure 4-2 + Table 4-1 | Diodes 74LVC244A DS35888 Rev. 1-2 | agree |

URLs: `https://www.ti.com/lit/ds/symlink/<part>.pdf` with part = sn74hct574, sn74lvc574a, sn74lvc573a,
sn74hct273, sn74lvc244a, cd74hct574, sn74hc574, cd74hct273, sn74hc273;
`https://www.diodes.com/assets/Datasheets/<74LVC244A|74LVC573A|74LVC574A>.pdf`.

- '574 and '573 share one pinout: 1 = /OE, 2..9 = 1D..8D, 10 = GND, 11 = CLK ('574) or LE ('573),
  12..19 = 8Q..1Q, 20 = VCC. Note the Q outputs run **backwards** up the right side (pin 19 = 1Q).
- '273: 1 = /CLR, 11 = CLK, no output enable; D/Q are interleaved (2=1Q 3=1D 4=2D 5=2Q 6=3Q 7=3D 8=4D 9=4Q
  12=5Q 13=5D 14=6D 15=6Q 16=7Q 17=7D 18=8D 19=8Q).
- Name variants seen in the fetched documents: TI SN74 uses 1D..8D / 1Q..8Q / CLK; TI CD74HCT574 uses
  D0..D7 / Q0..Q7 / CP; Diodes uses D1..D8 / Q1..Q8. Same pins in all.
- Function tables (TI): '574: /OE=L, CLK rising: Q=D; /OE=H: Z. '573: /OE=L, LE=H: Q=D; LE=L: hold; /OE=H: Z.
  '273: /CLR=L: Q=L; /CLR=H, CLK rising: Q=D. '244: /OE=L: Y=A; /OE=H: Z.
- Package size (TI "Device Information", not the mechanical drawing): DW (SOIC, 20) 12.80 mm x 10.3 mm
  including pins, body 12.80 mm x 7.50 mm (from SN74HCT574 and SN74HCT273). Pitch not transcribed.

## 4. 14-pin logic (SO14 = TI package "D", SOIC-14)

| CSV | Primary source (TI) | Cross-check | Result |
|---|---|---|---|
| 74AHCT74 | SN74AHCT74 SCLS263R, Oct 2023 — diagram + Table 5-1 names/pins | CD74HCT74 SCHS409 (June 2020) diagram + table | agree |
| 74AHCT00 | SN74AHCT00 SCLS229L, May 2023 — Figure 5-1 + Table 5-1 | Diodes 74AHCT00 DS35348 Rev. 3-2 | agree |
| 74AHCT08 | SN74AHCT08 SCLS237P, Oct 2023 — Figure 5-1 + Table 5-1 | Diodes 74AHCT08 DS35351 Rev. 3-2 | agree |
| 74HCT32 | SN74HCT32 SCLS064G, Oct 2022 — diagram | Diodes 74HCT32 DS35334 Rev. 3-2 | agree |
| 74HCT125 | SN74HCT125 SCLS069G, Oct 2022 — diagram + function table | Diodes 74HCT125 DS35336 Rev. 3-2 | agree |
| 74HCT126 | CD74HCT126 SCHS416, June 2020 — diagram + table + function table | Diodes 74HCT126 DS35337 Rev. 3-2 | agree |

URLs: `https://www.ti.com/lit/ds/symlink/<part>.pdf` with part = sn74ahct74, sn74ahct00, sn74ahct08,
sn74hct32, sn74hct125, cd74hct126, cd74hct74; `https://www.diodes.com/assets/Datasheets/<74AHCT00|74AHCT08|74HCT32|74HCT125|74HCT126>.pdf`.

- '00 / '08 / '32 share one pinout: 1A 1B 1Y 2A 2B 2Y GND | 3Y 3A 3B 4Y 4A 4B VCC (pins 1..7 | 8..14).
  Gates 3 and 4 have the **output first** (pin 8 = 3Y, pin 11 = 4Y).
- '125 / '126 share one pinout: 1 = 1OE, 2 = 1A, 3 = 1Y, 4 = 2OE, 5 = 2A, 6 = 2Y, 7 = GND, 8 = 3Y, 9 = 3A,
  10 = 3OE, 11 = 4Y, 12 = 4A, 13 = 4OE, 14 = VCC. They differ only in enable polarity:
  - **74HCT125: enable ACTIVE LOW.** TI function table: OE=L,A=H -> Y=H; OE=L,A=L -> Y=L; OE=H -> Z.
    Diodes: "Data Enable Input (active low)".
  - **74HCT126: enable ACTIVE HIGH.** TI CD74HCT126 function table: OE=L -> Z; OE=H,A=L -> Y=L; OE=H,A=H -> Y=H.
    Diodes: "Data Enable Input (active high)".
- '74: 1 = /1CLR, 2 = 1D, 3 = 1CLK, 4 = /1PRE, 5 = 1Q, 6 = /1Q, 7 = GND, 8 = /2Q, 9 = 2Q, 10 = /2PRE,
  11 = 2CLK, 12 = 2D, 13 = /2CLR, 14 = VCC. Note the mirror: side 1 has Q then /Q (5, 6); side 2 has /Q then
  Q (8, 9). /PRE and /CLR are asynchronous and active low (TI function table).
- Package size (TI "Device Information"): D (SOIC, 14) body 8.65 mm x 3.90/3.91 mm
  (SN74AHCT74 page says 8.7 mm x 6 mm including pins, body 8.7 mm x 3.91 mm).

## 5. ESP32-S3-DevKitC-1 (J1, J3)

Sources (all Espressif):

- User guide v1.1: <https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html>
  (the un-versioned `user_guide.html` returns 404).
- User guide v1.0: <https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.0.html>
- Schematic v1.1: <https://dl.espressif.com/dl/schematics/SCH_ESP32-S3-DevKitC-1_V1.1_20221130.pdf> (Rev V1.1, 2022-11-30)
- Schematic v1.0: <https://dl.espressif.com/dl/SCH_ESP32-S3-DEVKITC-1_V1_20210312C.pdf> (Rev V1.0)
- Dimensions: <https://dl.espressif.com/dl/schematics/esp_idf/DXF_ESP32-S3-DevKitC-1_V1.1_20220429.pdf> and the `.dxf` beside it (Rev 1.1, 2022-04-29)
- Pin-layout picture: <https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/_images/ESP32-S3_DevKitC-1_pinlayout_v1.1.jpg>
- Module datasheet: <https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf> (v1.8)

The CSV rows were generated mechanically from the HTML tables of the v1.1 guide (J1 and J3, No. 1..22, in
table order) and compared by eye with connectors J1 / J3 (CON22X1) in the v1.1 schematic: identical.
The guide says: "The numbering is the same as in the Board Schematic (PDF)."

Order, for quick reference:

- J1 1..22: 3V3, 3V3, RST, 4, 5, 6, 7, 15, 16, 17, 18, 8, 3, 46, 9, 10, 11, 12, 13, 14, 5V, G
- J3 1..22: G, TX(GPIO43), RX(GPIO44), 1, 2, 42, 41, 40, 39, 38, 37, 36, 35, 0, 45, 48, 47, 21, 20, 19, G, G

Physical facts

- **Pin 1 end:** pin 1 of both J1 and J3 is at the **antenna (module) end**; pin 22 of both is at the
  **USB-connector end**. Evidence: the official pin-layout picture and the dimension drawing both show the
  silkscreen labels starting "3V3, 3V3, RST, 4 ..." and "G, TX, RX, 1, 2 ..." at the antenna end and ending
  "... 14, 5V, G" and "... 19, G, G" next to the USB connectors — the same sequences as table rows 1..22.
  (The designators "J1"/"J3" are not printed on those drawings; the rows are identified by their unique
  label sequences.)
- **Sides:** viewed from the top (component side) with the **USB connectors pointing down** (antenna up):
  **J1 is the left row, J3 is the right row.** In the same view the USB-to-UART connector (J2, silk "UART")
  is bottom-left, on the J1 side, and the ESP32-S3 native USB connector (J4, silk "USB") is bottom-right, on
  the J3 side. (With the USB connectors pointing up it is the other way round: J3 left, J1 right.)
- **Row spacing:** 22.86 mm (0.9 in) centre to centre. The dimension drawing gives board width 25.40 mm and
  1.27 mm from each long edge to the hole centres; the DXF has the 22 holes of each row at x = 1.27 mm and
  x = 24.13 mm. (22.86 is therefore derived, 25.40 - 2 x 1.27, and confirmed from the DXF coordinates; it is
  not a dimension printed on the drawing.)
- **Pin pitch:** 2.54 mm (printed on the drawing; DXF hole spacing 2.54 mm), 22 pins per row.
- Board outline per drawing: 62.74 mm x 25.40 mm. In the DXF the pin-22 hole centres are 7.96 mm from the
  USB-end board edge (the drawing dimensions that zone as 8.00 mm).
- **v1.0 vs v1.1:** quote (v1.1 guide, "Hardware Revision Details"): "Both the initial and v1.1 versions of
  ESP32-S3-DevKitC-1 are available on the market. The main difference lies in the GPIO assignment for the RGB
  LED: the initial version uses GPIO48, whereas v1.1 uses GPIO38." The component tables say "Addressable RGB
  LED, driven by GPIO48." (v1.0) and "... driven by GPIO38." (v1.1). The J1/J3 tables of the two guides are
  identical except that the "RGB LED" remark moves from J3 pin 16 (GPIO48) to J3 pin 10 (GPIO38). Both
  schematics show the LED (SK68XXMINI-HS) driven through R17 0 ohm.
- **Octal flash/PSRAM modules (N16R8, N8R8, N32R16V ...): GPIO35, GPIO36, GPIO37 are not usable**
  (J3 pins 13, 12, 11). Quote (both guides): "For boards with Octal SPI flash/PSRAM memory embedded
  ESP32-S3-WROOM-1/1U modules, and boards with ESP32-S3-WROOM-2 modules, the pins GPIO35, GPIO36 and GPIO37
  are used for the internal communication between ESP32-S3 and SPI flash/PSRAM memory, thus not available for
  external use." Module datasheet v1.8: "For modules with Octal SPI PSRAM, i.e., modules embedded with
  ESP32-S3R8 or ESP32-S3R16V, pins IO35, IO36, and IO37 are connected to the Octal SPI PSRAM and are not
  available for other" [uses]. The same datasheet lists N8R8 and N16R8 as "(Quad SPI)" flash + "8 MB (Octal
  SPI)" PSRAM.
- **5V pin (J1 pin 21) = schematic net VCC_5V.** VCC_5V is fed from the USB-to-UART connector's VBUS through
  Schottky diode **D1 1N5819HW-7-F** and from the ESP USB connector's VBUS (net VBUSB) through Schottky diode
  **D7 1N5819HW-7-F** (anodes at the USB side, cathodes joined at VCC_5V). There is no regulator between USB
  and the 5V pin. VCC_5V feeds LDO **U2 SGM2212-3.3XKC3G/TR**, whose output is VCC_3V3; J1 pins 1 and 2 are
  net ESP_3V3, connected to VCC_3V3 through R24 0 ohm. Same diodes and LDO in the v1.0 schematic.
  The guide lists three "mutually exclusive" supply options: USB port(s), "5V and G (GND) pins",
  "3V3 and G (GND) pins".
- Other on-board connections visible in the schematic (noted in the CSV): GPIO43/GPIO44 go to the CP2102N
  USB-to-UART bridge through 0 ohm resistors (R9, R7); GPIO19/GPIO20 go to the ESP USB connector D-/D+;
  GPIO0 = BOOT button (SW1); RST = net CHIP_PU = RESET button (SW2), 10 k pull-up R5 + 1 uF C6.

## 6. C64 expansion (cartridge) port

Sources

1. **Commodore 64 Programmer's Reference Guide** (Commodore; dated 1982 in the archive.org metadata),
   chapter 6 "The Expansion Port", pp. 366-368, and Appendix I "Pinouts for Input/Output Devices", p. 396.
   Page scans read from <https://archive.org/details/c64-programmer-ref>. Primary.
2. **Commodore schematic 251138 rev B, sheet 1 of 2** ("Commodore 64 Schematic Diagram"), connector
   "CARTRIDGE/EXPANSION (44 PIN FEMALE) CN6":
   <https://www.zimmers.net/anonftp/pub/cbm/schematics/computers/c64/251138-1of2-left.gif> (and `-right.gif`).
   Primary. (This is the factory schematic; the text of the service manual itself was not fetched.)
3. C64-Wiki "Expansion Port": <https://www.c64-wiki.com/wiki/Expansion_Port> and German
   <https://www.c64-wiki.de/wiki/Expansionsport>. Secondary.
4. The Hardware Book: <https://www.hardwarebook.info/C64_Cartridge_Expansion> (same table on
   <https://old.pinouts.ru/Motherboard/CartridgeC64_pinout.shtml>). Secondary; cites the PRG.
5. <https://tietokonesivut.kasettilamerit.fi/hardware/misc/64_cartexp.htm> (same table on retroisle.com
   "C64 Ports and Pinouts"). Secondary.
6. Two independent open-hardware cartridge PCB layouts (KiCad files, parsed):
   OpenC64Cart <https://github.com/SukkoPera/OpenC64Cart> (`OpenC64Cart.kicad_pcb`, footprint `C64-Cart`) and
   Versa64Cart v1.1 <https://github.com/bwack/Versa64Cart> (`Versa64Cart.kicad_pcb`). Used only for the
   physical side/orientation question.

Signal assignment — do the sources agree? **Yes.** The PRG chapter-6 table, the PRG Appendix I table, the
C64-Wiki table and the Hardware Book table give the same signal on every one of the 44 contacts (checked
programmatically for the two web tables, by eye for the PRG scans). The schematic sheet agrees for every
contact it shows (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14-21, 22, A, B, C, E, F-Y, Z); **pin D (/NMI)
is not on sheet 1** and sheet 2 was not checked. Differences are only in spelling and in direction:

- Names: PRG ch. 6 prints I/O1, I/O2 with overbars, Appendix I without; pin E is "phi 2" in ch. 6,
  "S 02" in Appendix I, "S02" in the Hardware Book, "PHI2" on C64-Wiki; the Hardware Book prefixes the buses
  (CA15.., CD7..) and calls pin 5 "/CR/W". The Hardware Book's description column says "Cartridge Data 7" for
  all eight data pins (copy error in that page; the names CD7..CD0 are right).
- Directions: the PRG gives explicit directions only for some pins (quoted in the CSV notes). For /RESET and
  /NMI the PRG says "buff'ed ttl out/unbuff'ed in" while C64-Wiki says "In"; the CSV uses `io` and quotes
  both. /IRQ, R/W, A0-A15, D0-D7 are `io` (C64-Wiki "In/Out"; PRG: with /DMA low "the address bus, the data
  bus, and the Read/Write line of the 6510 processor chip enter high-impedance state mode").
- Dot clock: PRG says "8.18 MHz" (NTSC); C64-Wiki gives 7.88 MHz for PAL.
- +5V: PRG "(Total USER PORT and CARTRIDGE devices can draw no more than 450 mA.)"

Physical layout — what each source literally says

- PRG p. 366: "The expansion connector is a 44-pin (22/22) female edge connector on the back of the
  Commodore 64. With the Commodore 64 facing you, the expansion connector is on the far right of the back of
  the computer. To use the connector, a 44-pin (22/22) male edge connector is required." Then "The expansion
  bus is arranged as follows:" and a drawing of the connector with the **upper row labelled, left to right,
  "22 21 20 19 18 17 16 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1"** and the **lower row labelled, left to right,
  "Z Y X W V U T S R P N M L K J H F E D C B A"**. The identical drawing is on p. 396. The PRG does **not**
  caption the viewpoint and never mentions the cartridge board's sides.
- C64-Wiki (English) shows the same drawing captioned "Pin assignment of (Memory) Expansion Port on the
  computer"; C64-Wiki (German) captions it "Kontaktbelegung (von außen auf Buchse gesehen)" — i.e. seen from
  outside, looking at the socket.
- kasettilamerit.fi / retroisle: "44 pin female edge at the computer." with the table split under the
  headings "Top" (pins 1 ... 22) and "Bottom" (pins A ... Z).
- OpenC64Cart footprint `C64-Cart`: pads 1..22 on `F.Cu`, pads A..Z on `B.Cu`; pad A is at the same position
  as pad 1, pad Z as pad 22; in the board file the 28-pin EPROM socket is on `F.Cu`. With the edge fingers at
  the bottom of the layout (towards the viewer, front side up) pad 1 is at the left (x = 2.54 mm) and pad 22
  at the right (x = 55.88 mm). Versa64Cart v1.1: same — 1..22 on `F.Cu` with the DIP-28 socket, A..Z on
  `B.Cu`, pad 1 at the left and pad 22 at the right with the fingers towards the viewer.

Conclusions (all sources consistent; none contradicts)

- **Rows / sides:** contacts **1-22 are the upper row** of the port and mate with the **upper side of an
  inserted cartridge board — the component side of a standard cartridge**. Contacts **A-Z are the lower
  row** and mate with the **lower (solder) side**. A is directly beneath 1, Z directly beneath 22.
- **Looking at the port from behind the computer:** upper row 22 ... 1 from left to right, so **pin 1 is at
  the right-hand end** and pin 22 at the left-hand end; lower row Z ... A, so **pin A is at the right-hand
  end** (under pin 1) and Z at the left.
- **Looking down on a cartridge board, component side up, edge fingers pointing away from you** (the way
  you hold it to push it into the port from behind the computer): **pin 1 is on the right**, pin 22 on the
  left; A is under 1 on the underside (right), Z under 22 (left). Equivalently, with the fingers pointing
  towards you, pin 1 is on the left.
- Pitch: 2.54 mm (0.1 in) per C64-Wiki and both KiCad footprints (not stated in the PRG).

How sure

- Signal-to-contact assignment: high (PRG twice, factory schematic, two web references, all identical).
- "1-22 on top, pin 1 at the right seen from behind": the PRG drawing shows exactly this arrangement but
  has no viewpoint caption; the viewpoint comes from the German C64-Wiki caption and the "Top/Bottom" table,
  and is consistent with both cartridge layouts. I consider it reliable, but it rests on secondary sources
  for the viewpoint.
- "1-22 = component side of a standard cartridge": **no Commodore document was found that states this in
  words.** It follows from top row = 1-22 plus the two open-hardware cartridge layouts, which both put 1-22
  on the component (front) side. A cartridge's "component side" is a convention of the cartridge, not of the
  port; a board with parts on the underside would still have 1-22 on its upper side when inserted.
- Derived, not quoted: since the PRG says the port is at the far right of the back when the C64 faces you,
  seen from behind it is at the far left, and pin 1 (right-hand end, seen from behind) is the end nearer the
  middle of the machine.

## Documents that could not be fetched

- Nexperia datasheets and product pages (HTTP 403 for automated clients). Not used anywhere.
- TI `sn74hct126.pdf` (HTTP 404 — no such TI part); CD74HCT126 used instead.
- Diodes Inc. 74HCT273, 74HCT574, 74AHCT74 (HTTP 404); onsemi MM74HCT574 (returned HTML). TI CD74HCT273 /
  SN74HC273, CD74HCT574 / SN74HC574 and CD74HCT74 were used as second sources for those three parts instead.
- commodore.ca PRG PDF (HTTP 406) and the devili.iki.fi PRG page I tried (404); the archive.org scan was used.
- Commodore 64 service manual text, and sheet 2 of schematic 251138 (not fetched / not checked).
