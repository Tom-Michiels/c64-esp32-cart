# Datasheet facts: ATF22V10C, 74AHCT14, 2N7002

Collected 2026-11-17. Numbers are copied from the manufacturer PDF tables (text extracted
with pdftotext from the fetched PDFs, figures checked by rendering the page). Where a
datasheet is silent the entry says "not specified". Anything that is not from a
manufacturer datasheet is marked "(non-datasheet)".

Sources (abbreviations used below):

| Tag | Document | URL |
|---|---|---|
| [A] | Atmel ATF22V10C / ATF22V10CQ, doc 0735U-PLD-7/10 (rev U, 05/2010) | https://ww1.microchip.com/downloads/en/DeviceDoc/doc0735.pdf |
| [Z] | Atmel ATF22V10CZ / ATF22V10CQZ, doc 0778L-PLD-8/10 (rev L, 08/2010, with 06/2014 note) | https://ww1.microchip.com/downloads/en/DeviceDoc/doc0778.pdf |
| [T] | TI SN54AHCT14 / SN74AHCT14, SCLS246T, Oct 1995, revised Oct 2023 | https://www.ti.com/lit/ds/symlink/sn74ahct14.pdf |
| [O1] | onsemi 2N7002L / 2V7002L, 2N7002L/D Rev. 11, June 2024 | https://www.onsemi.com/pdf/datasheet/2n7002l-d.pdf |
| [O2] | onsemi 2N7000 / 2N7002 / NDS7002A, NDS7002A/D Rev. 11, March 2025 | https://www.onsemi.com/pdf/datasheet/nds7002a-d.pdf |
| [D] | Diodes Inc. 2N7002, DS11303 Rev. 33-2, July 2013 | https://www.diodes.com/assets/Datasheets/ds11303.pdf |
| [O3] | onsemi BSS138L / BVSS138L, BSS138LT1/D Rev. 15, Sept 2026 | https://www.onsemi.com/pdf/datasheet/bss138lt1-d.pdf |
| [O4] | onsemi BSS138, BSS138/D Rev. 7, April 2024 | https://www.onsemi.com/pdf/datasheet/bss138-d.pdf |
| [O5] | onsemi 2N7002K / 2V7002K, 2N7002K/D Rev. 20, Oct 2023 | https://www.onsemi.com/pdf/datasheet/2n7002k-d.pdf |

Not fetchable (HTTP 403 / refused), so NOT used: Nexperia 74AHC_AHCT14 and 2N7002 PDFs,
microchip.com product page, xgecu.com device lists, Lattice GAL22V10 datasheet.

---------------------------------------------------------------------------------------

## 1. Microchip (Atmel) ATF22V10C / CQ / CQZ

### 1.1 Orderable parts, DIP-24, production status

Source: [A] section 12.1 "Atmel ATF22V10C(Q) Green Package Options", [Z] section 11.1/11.2
"Ordering Information", [Z] section 13 "Revision History".

| Ordering code | tPD / tS / tCO (ns) | Package | Range | Datasheet status |
|---|---|---|---|---|
| ATF22V10C-7PX | 7.5 / 3.5 / 4.5 (tCO 5.5 in DIP, see 1.2) | 24P3 PDIP | Commercial 0..70 C | listed (green) |
| ATF22V10C-10PU | 10 / 4.5 / 6.5 | 24P3 PDIP | Industrial -40..85 C | listed (green) |
| ATF22V10C-15PU | 15 / 10 / 8 | 24P3 PDIP | Industrial -40..85 C | listed (green) |
| ATF22V10CQZ-20PU | 20 / 14 / 12 | 24P3 PDIP | Industrial -40..85 C | listed (green) |
| ATF22V10CQ-15xx | 15 / 10 / 8 | PLCC only (ATF22V10CQ-15JU) | Industrial | no DIP version of the CQ |
| ATF22V10C-5JX | 5 / 3 / 4 | PLCC only | Commercial | no DIP version of the -5 |
| ATF22V10CQZ-20PC / -20PI | 20 / 14 / 12 | 24P3 PDIP, non-green | Com / Ind | shaded: "being obsoleted and are not recommended for new designs" |
| ATF22V10CZ-12PC, -15PC, -15PI | 12 or 15 | 24P3 PDIP | Com / Ind | "06/2014 The ATF22V10CZ is obsolete. Replaced by ATF22V10CQZ." |

Other green packages in [A]: -7SX, -10SU (24S SOIC), -10XU (24X TSSOP), -7JU/-10JU/-15JU (28J PLCC).
24P3 = "24-pin, 0.300" Wide, Plastic Dual Inline Package (PDIP)".
[A] 12.2: a commercial part may be used at industrial temperature by down-grading one speed
grade ("7ns PX = 10ns PU") and de-rating power by 30%.

Active production: the datasheets carry no lifecycle statement for C-10PU / C-15PU / CQZ-20PU
(only the obsolescence notes above). The Microchip product page could not be fetched (403), so
"active" is NOT confirmed at the manufacturer. Distributor evidence (non-datasheet, 2026-11-17):
findchips.com/search/ATF22V10C-10PU shows stock at several distributors (Farnell 380, Avnet 23, ...)
and a "Projected EOL: 2040-11-16" note on the Microchip listing; search-result snippets show DigiKey
"Active" and Octopart "Production" for ATF22V10C-15PU, LCSC lists ATF22V10CQZ-20PU (PDIP-24), and a
Microchip PCN CAAN-23LVPD603 (new final test site, first ship est. 10 Apr 2025) covering these parts.
Current availability of ATF22V10C-7PX: not confirmed.

### 1.2 AC timing

Source: [A] section 4.3 "AC Characteristics" (ATF22V10C, CQ-15 uses the -15 column);
[Z] section 4.3 "AC Characteristics" for the CQZ-20 column. Conditions: over the operating range
of 1.3 (VCC 5 V +/-5 % commercial, +/-10 % industrial); timing reference 1.5 V, input drive
levels 0.0 V / 3.0 V ([A] 4.2 note 1). All values ns unless stated. "-" = not specified.

| Symbol | Parameter | -7 min | -7 max | -10 min | -10 max | -15 min | -15 max | CQZ-20 min | CQZ-20 max |
|---|---|---|---|---|---|---|---|---|---|
| tPD | Input or feedback to combinatorial (non-registered) output | 3.0 | 7.5 | 3.0 | 10.0 | 3.0 | 15.0 | 3 | 20 |
| tCO | Clock to output | 2.0 | 4.5 (5.5 for DIP, note 2) | 2.0 | 6.5 | 2.0 | 8.0 | 2 | 12 |
| tCF | Clock to feedback | - | 2.5 | - | 2.5 | - | 2.5 | - | 8 |
| tS | Input or feedback set-up before clock | 3.5 | - | 4.5 | - | 10.0 | - | 14 | - |
| tH | Hold time | 0 | - | 0 | - | 0 | - | 0 | - |
| tW | Clock width (tWL and tWH) | 3.0 | - | 3.0 | - | 6.0 | - | 10 | - |
| fMAX ext | External feedback 1/(tS+tCO), MHz | 125.0 (111 for DIP, note 3) | - | 90.0 | - | 55.5 | - | 38.5 | - |
| fMAX int | Internal feedback 1/(tS+tCF), MHz | 142.0 | - | 117.0 | - | 80.0 | - | 45.5 | - |
| fMAX none | No feedback 1/(tWH+tWL), MHz | 166.0 | - | 125.0 | - | 83.3 | - | 50.0 | - |
| tEA | Input or I/O to output enable | 3.0 | 7.5 | 3.0 | 10.0 | 3.0 | 15.0 | 3 | 20 |
| tER | Input or I/O to output disable | 3.0 | 7.5 | 3.0 | 9.0 | 3.0 | 15.0 | 3 | 20 |
| tAP | Input or I/O to asynchronous reset of register | 3.0 | 10.0 | 3.0 | 12.0 | 3.0 | 20.0 | 3 | 22 |
| tAW | Asynchronous reset width | 7.0 | - | 8.0 | - | 15.0 | - | 20 | - |
| tAR | Asynchronous reset recovery time | 5.0 | - | 6.0 | - | 10.0 | - | 20 | - |
| tSP | Set-up time, synchronous preset | 4.5 | - | 6.0 | - | 10.0 | - | 14 | - |
| tSPR | Synchronous preset to clock recovery time | 5.0 | - | 8.0 | - | 10.0 | - | 14 | - |

Notes: [A] note 2 "5.5ns for DIP package devices" (tCO of -7); note 3 "111MHz for DIP package
devices" (external fMAX of -7). In the PDF the -15 values of tAW/tAR/tSP/tSPR are printed in the
"Max" column position; they are minimum requirements like in the other grades. The -5 grade
(PLCC only) is omitted. [Z] also lists tPZX/tPXZ "OE pin to output enable/disable" 2..20 ns for -20.
Output test load: figure only ([A] 4.5.2), values not extracted -> not recorded here.

### 1.3 DC characteristics

Source: [A] section 3 "Absolute Maximum Ratings", section 4 "DC and AC Operating Conditions",
section 4.1 "DC Characteristics", section 4.6 "Pin Capacitance"; [Z] sections 3, 4.1, 4.5.

| Parameter | Condition | Min | Typ | Max | Unit |
|---|---|---|---|---|---|
| VCC | Commercial / Industrial | 4.75 / 4.5 | 5.0 | 5.25 / 5.5 | V |
| VIH input high | - | 2.0 | - | VCC + 0.75 | V |
| VIL input low | - | -0.5 | - | 0.8 | V |
| VOH | VIN = VIH or VIL, VCC = min, IOH = -4.0 mA | 2.4 | - | - | V |
| VOL | VIN = VIH or VIL, VCC = min, IOL = 16 mA (Com., Ind.; 12 mA Mil.) | - | - | 0.5 | V |
| IIL input or I/O low leakage | 0 <= VIN <= VIL(max) | - | - | -10 | uA |
| IIH input or I/O high leakage | 3.5 V <= VIN <= VCC | - | - | 10 | uA |
| IOS output short circuit | VOUT = 0.5 V, one output, <= 30 s | - | - | -130 | mA |
| CIN ([A]) | VIN = 0 V, f = 1 MHz, 25 C, sampled | - | 5 | 8 | pF |
| COUT ([A]) | VOUT = 0 V, f = 1 MHz | - | 6 | 8 | pF |
| CIN / CI/O ([Z], CQZ) | 0 V, f = 1 MHz | - | 8 | 10 | pF |

Leakage is specified only for VIN <= 0.8 V and VIN >= 3.5 V (the keeper circuit conducts in
between). VOH is a TTL-level guarantee (2.4 V at -4 mA); a CMOS-level VOH is not specified
(only the typical curve "output source current vs output voltage").

Supply current ([A] 4.1; VCC = max, outputs open):

| Variant | ICC standby (VIN = max) typ / max | ICC2 clocked, f = 15 MHz typ / max |
|---|---|---|
| C-5, -7, -10 commercial | 85 / 130 mA | - / 150 mA |
| C-10 industrial | 90 / 140 mA | - / 160 mA (Ind., Mil.) |
| C-15 industrial | 65 / 115 mA | 70 / 125 mA |
| CQ-15 industrial (PLCC only) | 35 / 70 mA | 40 / 80 mA |
| IPD, PD pin mode (C/CQ) | 10 / 500 uA (Com.), 10 / 650 uA (Ind.), VIN = 0 or max | - |

Supply current CQZ ([Z] 4.1; VCC = max, outputs open):

| Variant | ISB standby (VIN = max) typ / max | ICC clocked, f = 15 MHz typ / max |
|---|---|---|
| CQZ-20 commercial | 5 / 100 uA | 40 / 60 mA |
| CQZ-20 industrial | 5 / 120 uA | 40 / 80 mA |
| CZ-12/-15 (obsolete) | 5 / 100 uA (Com.), 5 / 120 uA (Ind.) | 90 / 150 mA (Com.), 90 / 180 mA (CZ-15 Ind.) |

The CQZ reaches its uA standby through "Input Transition Detection"; it wakes on input edges.

Absolute maximum ratings ([A] 3, identical wording in [Z] 3):
- "Voltage on Any Pin with Respect to Ground: -2.0V to +7.0V(1)".
- Note 1: "Minimum voltage is -0.6V DC, which may undershoot to -2.0V for pulses of less than
  20ns. Maximum output pin voltage is VCC + 0.75V DC, which may overshoot to 7.0V for pulses of
  less than 20ns."
- Voltage on input pins during programming: -2.0 V to +14.0 V. Storage -65..+150 C.
- 2,000 V ESD protection, 200 mA latch-up immunity (Features).

Inputs driven while VCC = 0, protection diodes to VCC: not specified. The datasheet has no
power-off / hot-insertion / IOFF statement and no input-diode description. Figure 8-1 only shows
a box "ESD PROTECTION CIRCUIT" on the input plus the keeper connected to VCC. The operating
limit VIH(max) = VCC + 0.75 V and the note "maximum output pin voltage is VCC + 0.75V DC" imply
that pins (certainly the I/O pins) must not be held more than 0.75 V above VCC, so driving
pins with 5 V into an unpowered device is outside the specification.

Pin keeper ([A] section 8 "Input and I/O Pin-keeper Circuits", Figure 8-1/8-2; [Z] section 8):
- Present on every input pin and every I/O pin ("allow each ATF22V10C pin to hold its previous
  value even when it is not being driven by an external source or by the device's output buffer").
- Implemented as weak feedback inverters (figure: inverter fed back through "100K"); "no DC
  current required to hold the pins in either logic state".
- "can easily be overdriven by standard TTL- or CMOS-compatible drivers. The typical overdrive
  current required is 40uA." Max overdrive current: not specified.
- Consequence: an undriven pin holds its last level, it is not pulled to a defined level; the
  level right after power-up of an undriven pin is not specified.

### 1.4 Power-up behaviour

Source: [A] section 4.7 "Power-up Reset", Figure 4-1, Table 7-1; [Z] section 4.6 and Table 7-1.

- "At a point delayed slightly from VCC crossing VRST, all registers will be reset to the low
  state. The output state will depend on the polarity of the output buffer."
  (So a registered output pin is low if programmed active-high and high if programmed
  active-low/inverting - inference from that sentence; the pin is only driven if its OE term is true.)
- tPR power-up reset time: typ 600 ns, max 1000 ns. Min: not specified.
- VRST power-up reset voltage: typ 3.8 V, max 4.5 V. Min: not specified.
- Required conditions: "1. The VCC rise must be monotonic, and starts below 0.7V  2. After reset
  occurs, all input and feedback setup times must be met before driving the clock pin high
  3. The clock must remain stable during tPR".
- VCC rise-time limit (min/max slew): not specified. Behaviour on brown-out that does not go
  below 0.7 V: not specified (reset is then not guaranteed).
- State of combinatorial outputs and of the outputs while VCC < VRST: not specified.
- Register preload exists for test vectors only ([A] 4.8), via the programmer.

### 1.5 Macrocell facts

Source: [A] Figure 1-1 "Logic Diagram" and section 11 "Functional Logic Diagram" (figures);
[Z] section 1 text, section 10 text and Figure 10-1.

- 12 dedicated inputs (pins 1-11, 13; pin 1 is also the clock) and 10 I/O macrocells (pins 14-23)
  ([Z] 10: "12 inputs and 10 I/O macrocells").
- Product terms per output ("Ten outputs are each allocated 8 to 16 product terms"), read from
  the OR-gate labels in the functional logic diagram (DIP pin numbers):
  pin 23: 8, pin 22: 10, pin 21: 12, pin 20: 14, pin 19: 16, pin 18: 16, pin 17: 14, pin 16: 12,
  pin 15: 10, pin 14: 8. (Figure is a low-resolution bitmap; the same distribution is in the
  open-source galette chip table, OLMC sizes 9,11,13,15,17,17,15,13,11,9 including the OE row -
  non-datasheet cross-check.)
- Each macrocell additionally has its own output-enable product term (row "OE" per macrocell;
  Figure 1-1 "OE PRODUCT TERMS"). There is no dedicated OE pin on the 22V10.
- One global asynchronous reset product term ("ASYNCHRONOUS RESET", first row) and one global
  synchronous preset product term ("SYNCHRONOUS PRESET", last row), common to all ten registers.
- "Each macrocell can be configured into one of four output configurations: active high/low,
  registered/combinatorial output" ([Z] 10) - i.e. programmable output polarity and a
  per-macrocell register bypass. Up to 10 flip-flops, one common clock (pin 1).
- Feedback source (register /Q in registered mode versus pin in combinatorial mode): not specified
  in the text of either Atmel datasheet; the figures show the feedback only as a line out of the
  "OUTPUT LOGIC" block. The usual 22V10 rule (registered: feedback from the register;
  combinatorial: feedback from the I/O pin, so the pin can be an input when OE is off) could not
  be confirmed from a fetched manufacturer document. tCF (2.5 ns) is the datasheet's
  "clock to feedback" figure for the registered path.
- 64-bit user electronic signature, one security fuse ([A] 5, 6).
- Optional power-down pin: pin 4 (DIP/SOIC) becomes PD when the power-down fuse is set; then
  "Designs using the power-down pin may not use the PD pin logic array input" ([A] 9). The text
  says supply current is then "less than 100mA" (sic, the IPD table says 10 uA typ, 500/650 uA max).
  The CZ/CQZ has no PD pin (pin 4 is a plain input in [Z]).

### 1.6 Programming

Datasheet ([A] Features, section 7; [Z] Features, section 7):
- "Advanced Flash Technology - Reprogrammable", "100 Erase/Write Cycles", "20-year Data Retention".
- "Programming/erasing is performed using standard PLD programmers." (electrically erasable in
  the programmer, no UV, no in-system programming described; in-circuit programming: not specified.)
- [A] 9 note: "Some programmers list the 22V10 JEDEC compatible 22V10C (no PD used) separately
  from the non-22V10 JEDEC compatible 22V10CEX (with PD used)".

Programmers (non-datasheet, collected from the web, lower confidence):
- XGecu official device lists (xgecu.com TL866II_List.txt / T48_List.txt / T56_List.txt) could not
  be fetched (connection refused). So the presence of "ATF22V10C" in the T48 / T56 lists is NOT
  confirmed from XGecu. Indirect evidence for TL866II Plus: a user report says XGecu software
  10.31 programs ATF22(L)V10CZ in "ATF22V10CZ" mode on a TL866II+
  (https://gitlab.com/michael.dreher42/minipro/-/issues/2).
- Open-source minipro: README (https://gitlab.com/DavidGriffith/minipro, stable 0.7.4) lists
  TL866CS, TL866A, TL866II+, T48 and T56; the T56 needs "algorithm" files from the XGecu package;
  the man page (mankier.com/1/minipro, 2025-04-12) calls T56 support "very experimental".
  src/main.c has a PLD/JEDEC path with database entries "ATF22V10C" and "...(UES)" variants,
  UES handling and power-down-fuse handling, and prints "Warning! JED file doesn't match the
  selected device!" when the JED fuse count QF differs from the fuse count of the selected
  database entry (warning only, it continues).
- Reported minipro problems: (a) EEVblog, June 2021, TL866II+ fw 04.2.123,
  `minipro -p ATF22V10C -w x.jed` with a WinCUPL g22v10 JED: mismatch warning, then
  "Verification failed at address 0x16C6" (= fuse 5830, i.e. just above the 5828 logic fuses);
  thread shows no resolution (https://eevblog.com/forum/oshw/minipro-for-tl866ii-plus-error-with-jed-file).
  (b) gitlab michael.dreher42/minipro issue 2, minipro 0.4-73: same warning/verify error in
  "ATF22V10CZ" mode and a segfault in "ATF22V10CZ(UES)" mode; open, no resolution shown.
  Likely cause (inference, not confirmed): the plain entry expects a 5828-fuse PAL-mode JED while
  G22V10 produces 5892 fuses (64 UES bits included), so the "(UES)" entry has to be selected
  for a QF5892 file. Whether current minipro (0.7.x) programs ATF22V10C cleanly: not confirmed.
  (c) AtariAge (search snippet only, page returned 403): one user got over-current / pin-detect
  errors with ATF22V10C in Xgpro on a TL866II Plus, and states that in Xgpro "ATF22V10C(UES)"
  is the selector for a part without power-down on pin 4.
- Practical conclusion: generate a 5892-fuse JED (GAL mode, no PD) and select the matching
  "(UES)" device entry; keep the vendor Xgpro software as fallback.

### 1.7 Assemblers / compilers producing JEDEC

- Datasheet [A] Table 10-1 "Compiler Mode Selection" (WinCUPL device names):
  PAL mode (5828 fuses): P22V10 (P22V10LCC for PLCC); GAL mode (5892 fuses): G22V10 (G22V10LCC);
  power-down mode (5893 fuses): G22V10CP (G22V10CPLCC). Note 1: only the power-down device types
  "create a JEDEC file which when programmed in Atmel ATF22V10C devices will enable the power-down
  mode feature. All other device types have the feature disabled". The PD configuration "appears
  as a separate fuse bit in the JEDEC file" ([A] 9). For a design that uses pin 4 as a normal
  input: WinCUPL device G22V10 (QF5892). [Z] Table 9-1 lists only P22V10 / G22V10 for the CZ/CQZ.
  The same table names Synario (legacy commercial tool).
- galette (non-datasheet, https://github.com/simon-frankau/galette): src/chips.rs defines GAL16V8,
  GAL20V8, GAL22V10, GAL20RA10; 22V10 = 24 pins, 132 rows x 44 columns, total 5892 fuses, OLMC
  pins 14..23; GALasm-style .pld input, JEDEC output; README: "I have had success with a MiniPro
  TL866". No ATF-specific device and no power-down fuse (5892-fuse file = PD disabled).
- GALasm (non-datasheet, https://github.com/daveho/GALasm): galasm.h supports GAL16V8, GAL20V8,
  GAL22V10, GAL20RA10; NUMOFFUSES22V10 = 5892; README: "Commercial use is strictly forbidden".
- WinCUPL availability/licence, and other tools (PALASM, Opal Jr, ProChip Designer): not checked.

---------------------------------------------------------------------------------------

## 2. 74AHCT14 hex Schmitt-trigger inverter (TI SN74AHCT14)

Source for the whole block: [T] https://www.ti.com/lit/ds/symlink/sn74ahct14.pdf (SCLS246T).
The Nexperia 74AHC_AHCT14 PDF returned 403 and was not used.

Thresholds - [T] section 6.5 "Electrical Characteristics" (limits identical at 25 C and over
-40..125 C for SN74AHCT14; typ not specified):

| Parameter | VCC | Min | Typ | Max | Unit |
|---|---|---|---|---|---|
| VT+ positive-going threshold | 4.5 V | 0.9 | - | 1.9 | V |
| VT+ | 5.5 V | 1.0 | - | 2.1 | V |
| VT- negative-going threshold | 4.5 V | 0.5 | - | 1.5 | V |
| VT- | 5.5 V | 0.6 | - | 1.7 | V |
| dVT hysteresis (VT+ - VT-) | 4.5 V | 0.4 | - | 1.4 | V |
| dVT | 5.5 V | 0.4 | - | 1.5 | V |

Propagation delay - [T] section 6.6 "Switching Characteristics" (A to Y, tPLH and tPHL identical;
VCC 4.5..5.5 V):

| Load | 25 C min | 25 C typ | 25 C max | -40..125 C min | -40..125 C max | Unit |
|---|---|---|---|---|---|---|
| CL = 15 pF | not specified | 4 | 7 | 1 | 8 | ns |
| CL = 50 pF | not specified | 5.5 | 8 | 1 | 9 | ns |

Output drive - [T] 6.3 "Recommended Operating Conditions", 6.5, 6.1:

| Parameter | Condition | 25 C | -40..125 C | Unit |
|---|---|---|---|---|
| IOH / IOL recommended max | VCC 4.5..5.5 V | -8 / 8 | -8 / 8 | mA |
| VOH min | VCC = 4.5 V, IOH = -50 uA | 4.4 (typ 4.5) | 4.4 | V |
| VOH min | VCC = 4.5 V, IOH = -8 mA | 3.94 | 3.8 | V |
| VOL max | VCC = 4.5 V, IOL = 50 uA | 0.1 | 0.1 | V |
| VOL max | VCC = 4.5 V, IOL = 8 mA | 0.36 | 0.44 | V |
| IO continuous, absolute max | VO = 0..VCC | +/-25 | | mA |
| Current through VCC or GND, absolute max | | +/-50 | | mA |

Inputs - [T] 6.1 "Absolute Maximum Ratings", 6.3, 6.5, 8.3, 9.2.2:
- VI absolute max: -0.5 V to 7 V, independent of VCC (VO is limited to VCC + 0.5 V).
- Input clamp current IIK is specified only for VI < 0 (-20 mA); there is no positive clamp
  rating, whereas the output clamp IOK covers "VO < 0 or VO > VCC". So: clamp diode to GND only,
  no input diode to VCC.
- II input leakage: VI = 5.5 V or GND, tested at "VCC = 0 V to 5.5 V": +/-0.1 uA max (25 C),
  +/-1 uA max (-40..125 C). The VCC = 0 V test condition means an input may sit at up to 5.5 V
  with the device unpowered and draws only leakage.
- Recommended VI: 0 to 5.5 V; "Inputs are overvoltage tolerant allowing them to go as high as
  5.5 V at any valid VCC" (9.2.2, application section).
- ICC 2 uA max (25 C) / 20 uA max at VCC 5.5 V, VI = VCC or GND; dICC 1.35 mA (25 C) / 1.5 mA max
  per input at 3.4 V (TTL-level input adds supply current); Ci 2 pF typ, 10 pF max; Cpd 12 pF typ.
- Maximum input rise/fall time: no dt/dv row in the Recommended Operating Conditions -> not
  specified / no limit; 8.3: "Inputs accept very slow or noisy inputs". Unused inputs must be
  tied to VCC or GND (6.3 note 1).
- Outputs must not be pulled above VCC (9.2.2); outputs have a diode to VCC (IOK for VO > VCC).
- ESD 2000 V HBM, 1000 V CDM.

Pinout (D/N/PW 14-pin, [T] Table 5-1): 1 1A, 2 1Y, 3 2A, 4 2Y, 5 3A, 6 3Y, 7 GND, 8 4Y, 9 4A,
10 5Y, 11 5A, 12 6Y, 13 6A, 14 VCC.

---------------------------------------------------------------------------------------

## 3. 2N7002 N-channel MOSFET, SOT-23

Sources: [O1], [O2] (onsemi), [D] (Diodes Inc.). The Nexperia PDF returned 403 and was not used.
All values at 25 C unless stated.

| Parameter | Condition | Min | Typ | Max | Unit | Source / table |
|---|---|---|---|---|---|---|
| VGS(th) | VDS = VGS, ID = 250 uA | 1.0 | - | 2.5 | V | [O1] "Electrical Characteristics - On" |
| VGS(th) | VDS = VGS, ID = 250 uA | 1 | 2.1 | 2.5 | V | [O2] "Electrical Characteristics" (2N7002) |
| VGS(th) | VDS = VGS, ID = 250 uA | 1.0 | - | 2.5 | V | [D] "Electrical Characteristics" |
| RDS(on) | VGS = 10 V, ID = 500 mA | - | 1.2 [O2] | 7.5 | Ohm | [O1], [O2] |
| RDS(on) | VGS = 10 V, ID = 500 mA, 125 C (100 C in [O2]) | - | 1.7 [O2] | 13.5 | Ohm | [O1], [O2] |
| RDS(on) | VGS = 5.0 V, ID = 50 mA | - | 1.7 [O2] | 7.5 | Ohm | [O1], [O2] |
| RDS(on) | VGS = 5.0 V, ID = 50 mA, 125 C (100 C in [O2]) | - | 2.4 [O2] | 13.5 | Ohm | [O1], [O2] |
| RDS(on) | VGS = 5.0 V, ID = 50 mA | - | 3.2 | 7.5 | Ohm | [D] |
| RDS(on) | VGS = 10 V, ID = 500 mA | - | - | 5.0 (13.5 at 125 C, typ 4.4) | Ohm | [D] |
| RDS(on) at VGS = 2.5 V / 3.3 V / 4.5 V | - | not specified | not specified | not specified | | all three (nearest stated: 5.0 V) |
| VDS(on) | VGS = 5.0 V, ID = 50 mA | - | - | 0.375 | V | [O1] |
| VGS max continuous | - | - | - | +/-20 | V | [O1], [O2], [D] "Maximum Ratings" |
| VGS max non-repetitive / pulsed | tp <= 50 us ([O1]) | - | - | +/-40 | V | [O1], [O2], [D] |
| Ciss input capacitance | VDS = 25 V, VGS = 0, f = 1 MHz | - | 20 [O2], 22 [D] | 50 | pF | [O1], [O2], [D] |
| Coss / Crss | same | - | 11 / 4 [O2] | 25 / 5 | pF | [O1], [O2] |
| IGSS gate leakage | VGS = +/-20 V | - | - | +/-100 ([D]: +/-10) | nA | [O1], [O2], [D] |
| VDSS / ID continuous | - | - | - | 60 V / 115 mA ([D]: 170-210 mA) | | [O1], [O2], [D] |

SOT-23 pin numbering:
- [O1]: "SOT-23 CASE 318 STYLE 21", style table "STYLE 21: PIN 1. GATE 2. SOURCE 3. DRAIN".
- [O2]: SOT-23 CASE 318-08 drawing: "1 - Gate, 2 - Source, 3 - Drain".
- [D]: top-view drawing with D on the single-lead side and G, S on the two-lead side; pin numbers
  not printed in the text.
- So: pin 1 = gate, pin 2 = source, pin 3 = drain (pin 3 is the lone lead).

Is the 2N7002 fully on at 3.3 V gate drive? Not guaranteed by any of the three datasheets:
VGS(th) can be up to 2.5 V (at only 250 uA) and RDS(on) is specified no lower than VGS = 5 V.
At 3.3 V the worst-case overdrive is 0.8 V; usable for uA..low-mA pull-down loads on a typical
part, but marginal by the numbers.

Logic-level alternatives (same SOT-23 pinout 1 = G, 2 = S, 3 = D):

| Part | VGS(th) min / typ / max | RDS(on) stated at low VGS | VGS max | Ciss | Source |
|---|---|---|---|---|---|
| onsemi BSS138L (BSS138LT1G) | 0.85 / - / 1.5 V (VDS = VGS, ID = 1 mA) | 5.6 typ, 10 max Ohm at VGS = 2.75 V, ID < 200 mA, -40..85 C; 3.5 max at 5.0 V, 200 mA | +/-20 V | 40 typ, 50 max pF | [O3], "CASE 318 STYLE 21" |
| onsemi BSS138 | 0.8 / 1.3 / 1.5 V (ID = 1 mA) | 1.0 typ, 6.0 max Ohm at VGS = 4.5 V, 0.22 A; 0.7 / 3.5 at 10 V (nothing below 4.5 V) | +/-20 V | 27 typ pF | [O4], marking diagram 1 Gate, 2 Source, 3 Drain |
| onsemi 2N7002K | 1.0 / - / 2.3 V (ID = 250 uA) | 1.33 typ, 2.5 max Ohm at VGS = 4.5 V, 200 mA; 1.19 / 1.6 at 10 V | +/-20 V | 24.5 typ, 45 max pF | [O5], schematic Gate 1, Source 2, Drain 3 |

Recommendation from these numbers: BSS138L (BSS138LT1G) - VGS(th) max 1.5 V and an RDS(on) limit
guaranteed at VGS = 2.75 V, i.e. below 3.3 V. The plain BSS138 has the same 1.5 V threshold but
its RDS(on) is only guaranteed from 4.5 V. The 2N7002K (VGS(th) max 2.3 V, RDS(on) from 4.5 V) is
not guaranteed at 3.3 V either; note its ESD gate protection raises gate leakage (IGSS +/-10 uA
max at +/-20 V, 450 nA at +/-10 V, 150 nA at +/-5 V).

## 74HC1G14 (U24), added later

Source: onsemi MC74HC1G14, Rev. 20 (January 2026), https://www.onsemi.com/pdf/datasheet/mc74hc1g14-d.pdf

- Pinout SC-74A / SOT-23-5: 1 NC, 2 A, 3 GND, 4 Y, 5 VCC (page 1, read from the figure and the pin table).
- Thresholds at VCC = 4.5 V (DC table, page 3, as extracted): VT+ typ 3.0 V, max 3.15 V; VT- min 1.35 V, typ 2.3 V;
  hysteresis 0.40 to 1.40 V. The VT+ minimum and the VT- maximum did not extract; with the hysteresis limits they
  lie at or inside 1.75 V and 2.75 V. The timing bench uses VT+ 1.7 to 3.15 V and VT- 1.35 to 2.75 V.
- Propagation delay: 3.5 ns typ, 20 ns max at 5 V / 15 pF (-40 to 85 C); 25 ns max at 4.5 V / 50 pF (less certain extraction).
- Output drive is half that of the 74HC series (2 mA).
