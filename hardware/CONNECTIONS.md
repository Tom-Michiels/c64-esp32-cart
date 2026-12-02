# Connections

Generated from `netlist.py` by `gen_docs.py`: this is the schematic in table form.
Net names starting with `n` are active low. `S_` nets are 3.3 V copies for the ESP32.

## Parts

| Qty | Side | References | Value | Package | Buy |
|---|---|---|---|---|---|
| 1 | top | A1 | ESP32-S3-DevKitC-1 | 2 x 1x22 pin socket, 2.54 mm | ESP32-S3-DevKitC-1-N16R8 clone with pin rows 25.4 mm apart (ARCELI, two USB-C sockets) plus two 1x22 female sockets (Samtec SSW-122-01-T-S) |
| 3 | top | C3 C7 C18 | 100n | 0603 | 100 nF 16 V or more, X7R |
| 1 | top | C11 | 10u | 0603 | 10 uF 10 V or more, X5R |
| 1 | top | CN1 | C64 expansion port | PCB edge | no part: gold fingers on the board |
| 1 | top | D2 | LED | 0805 | any colour |
| 1 | top | J4 | SD module | 1x6 pin header, 2.54 mm | optional: header for a microSD breakout |
| 1 | top | J5 | Debug | 1x8 pin header, 2.54 mm | optional: logic analyser header |
| 1 | top | JP1 | SD power | solder jumper | no part: bridge with solder if the SD header is used |
| 1 | top | Q1 | BSS138 | SOT-23 | BSS138 (onsemi BSS138L or equivalent N-channel, on at 2.75 V gate) |
| 11 | top | R1 R2 R3 R4 R5 R6 R7 R8 R14 R15 R16 | 220R | 0603 | 220 ohm 1% or 5% |
| 1 | top | R10 | 1k | 0603 | 1 kohm |
| 1 | top | R12 | 10k | 0603 | 10 kohm |
| 3 | top | RN1 RN2 RN3 | 10k x8 | SIP-9, 2.54 mm | bussed resistor network, 8 x 10 kohm, pin 1 common (Bourns 4609X-101-103LF) |
| 3 | top | SW1 SW2 SW3 | Push button | 6 x 6 mm SMD tactile switch, gull-wing | C&K PTS645SK43SMTR92 LFS, or another PTS645S...SMTR92 (6 x 6 mm, gull-wing) |
| 2 | top | U3 U13 | 74AHCT574 | SOIC-20 wide (7.5 mm) | SN74AHCT574DWR (TI) or 74AHCT574D (Nexperia). Must be AHCT, not HCT |
| 1 | top | U9 | 74LVC244A | SOIC-20 wide (7.5 mm) | 74LVC244AD (Nexperia), SN74LVC244ADW (TI) |
| 1 | top | U10 | 74LVC573A | SOIC-20 wide (7.5 mm) | 74LVC573AD (Nexperia), SN74LVC573ADW (TI) |
| 1 | top | U12 | 74AHCT273 | SOIC-20 wide (7.5 mm) | SN74AHCT273DWR (TI) or 74AHCT273D (Nexperia). Must be AHCT, not HCT |
| 1 | top | U14 | 74HCT126 | SOIC-14 (3.9 mm) | 74HCT126D (Nexperia), SN74HCT126D (TI) |
| 2 | top | U21 U22 | ATF22V10C | DIP-24, 7.62 mm wide, in a socket | U22: ATF22V10C-10PU (10 ns). U21: ATF22V10CQZ-20PU (low power; keeps the cartridge well inside the C64's 450 mA) or also -10PU. Plus two 24-pin sockets, 7.62 mm wide (Mill-Max 110-44-324-41-001000). To be programmed with gal/U21.jed and gal/U22.jed |
| 1 | top | U23 | 74AHCT14 | SOIC-14 (3.9 mm) | 74AHCT14D (Nexperia) or SN74AHCT14D (TI) |
| 14 | bottom | C1 C2 C4 C5 C6 C8 C9 C10 C15 C16 C17 C21 C22 C23 | 100n | 0603 | 100 nF 16 V or more, X7R |
| 2 | bottom | C12 C13 | 10u | 0603 | 10 uF 10 V or more, X5R |
| 1 | bottom | C14 | 1u | 0603 | 1 uF 10 V or more, X5R/X7R |
| 1 | bottom | C24 | 100p | 0603 | 100 pF NP0/C0G, 5% or better |
| 1 | bottom | D1 | SS14 | SMA (DO-214AC) | SS14 Schottky 1 A 40 V. Leave it out to run the dev board from USB only |
| 1 | bottom | D3 | 1N4148W | SOD-123 | 1N4148W, or any small signal diode in SOD-123. The marked end (cathode) goes to +5V |
| 1 | bottom | R11 | 100k | 0603 | 100 kohm |
| 6 | bottom | R13 R22 R23 R24 R25 R26 | 10k | 0603 | 10 kohm |
| 5 | bottom | R17 R18 R19 R20 R21 | 1k | 0603 | 1 kohm |
| 2 | bottom | U1 U2 | 74AHCT574 | SOIC-20 wide (7.5 mm) | SN74AHCT574DWR (TI) or 74AHCT574D (Nexperia). Must be AHCT, not HCT |
| 2 | bottom | U11 U20 | 74LVC573A | SOIC-20 wide (7.5 mm) | 74LVC573AD (Nexperia), SN74LVC573ADW (TI) |
| 2 | bottom | U17 U18 | AS6C4008-55 | SOP-32, 11.3 mm body (sold as "450 mil"), 14.1 mm over the leads | AS6C4008-55SIN (Alliance) or CY62148ELL-55SXI (Infineon; same package, power, control and data pins, checked against its datasheet): 5 V 512K x 8 static RAM, 55 ns |
| 1 | bottom | U19 | AS6C62256-55 | SOP-28, 8.4 mm body (330 mil) | AS6C62256-55SIN or -55SCN (Alliance): 5 V 32K x 8 static RAM, 55 ns |
| 1 | bottom | U24 | 74HC1G14 | SOT-23-5 (SOT-753) | 74HC1G14GV (Nexperia) or MC74HC1G14DBVT1G (onsemi). Must be HC, not AHC, AHCT or LVC: its switching thresholds set the delay |

## ESP32-S3 pins

| Header pin | ESP32 pin | Net | Direction |
|---|---|---|---|
| J1-1 | 3V3 | +3V3 | power |
| J1-2 | 3V3 | +3V3 | power |
| J1-3 | RST | - | not connected |
| J1-4 | IO4 | MD7 | out (in while reading U9, U10 or U20) |
| J1-5 | IO5 | MD6 | out (in while reading U9, U10 or U20) |
| J1-6 | IO6 | MD5 | out (in while reading U9, U10 or U20) |
| J1-7 | IO7 | MD4 | out (in while reading U9, U10 or U20) |
| J1-8 | IO15 | S_WRQ | in |
| J1-9 | IO16 | S_VALID | in |
| J1-10 | IO17 | S_NDMA | in |
| J1-11 | IO18 | E_REL | out |
| J1-12 | IO8 | MD3 | out (in while reading U9, U10 or U20) |
| J1-13 | IO3 | RST_OUT | out |
| J1-14 | IO46 | STB_BANK | out |
| J1-15 | IO9 | MD2 | out (in while reading U9, U10 or U20) |
| J1-16 | IO10 | MD1 | out (in while reading U9, U10 or U20) |
| J1-17 | IO11 | MD0 | out (in while reading U9, U10 or U20) |
| J1-18 | IO12 | STB_LO | out |
| J1-19 | IO13 | STB_HI | out |
| J1-20 | IO14 | STB_D | out |
| J1-21 | 5V | VDEV | power |
| J1-22 | GND | GND | power |
| J3-1 | GND | GND | power |
| J3-2 | TX | - | not connected |
| J3-3 | RX | - | not connected |
| J3-4 | IO1 | E_ARM | out |
| J3-5 | IO2 | STB_CFG | out |
| J3-6 | IO42 | BTN_OE_N | out |
| J3-7 | IO41 | TA_OE_N | out |
| J3-8 | IO40 | SD_CS | out |
| J3-9 | IO39 | SD_SCK | out |
| J3-10 | IO38 | TD_OE_N | out |
| J3-11 | IO37 | - | not connected |
| J3-12 | IO36 | - | not connected |
| J3-13 | IO35 | - | not connected |
| J3-14 | IO0 | - | not connected |
| J3-15 | IO45 | - | not connected |
| J3-16 | IO48 | E_FREQ | out |
| J3-17 | IO47 | SD_MOSI | out |
| J3-18 | IO21 | SD_MISO | in |
| J3-19 | IO20 | - | not connected |
| J3-20 | IO19 | - | not connected |
| J3-21 | GND | GND | power |
| J3-22 | GND | GND | power |

## Registers the ESP32 writes

Put the value on MD0-MD7 and pulse the strobe.

**Configuration register U12** (strobe `STB_CFG`, all bits 0 after power-on):

| MD bit | Net | Meaning when 1 |
|---|---|---|
| 0 | EXROM_ON | pull /EXROM low |
| 1 | GAME_ON | pull /GAME low |
| 2 | IRQ_ON | pull /IRQ low |
| 3 | NMI_ON | pull /NMI low |
| 4 | WLEN | write cycles also write the ROML RAM (U17) |
| 5 | WHEN | write cycles also write the ROMH RAM (U18) |
| 6 | RDMODE | requested bus cycles are reads (captured in U10) instead of writes |
| 7 | TRAP2EN | accesses to $DF00-$DFFF take the bus (if ARM is high) |

**Bank register U13** (strobe `STB_BANK`, undefined after power-on): MD0-MD5 = ROM bank (8 KB steps, both ROM RAMs), MD6 = page of the I/O RAM, MD7 = 1: accesses to $DE00-$DEFF take the bus (if ARM is high).

## Bytes the ESP32 reads

Set the MD pins to input, pull one output-enable low, read, release.

- `BTN_OE_N` low: MD0 = level of the C64's /RESET line (0 = in reset, or C64 off), MD1-MD3 = push buttons SW1-SW3 (0 = pressed).
- `TD_OE_N` low: U10, the captured data byte, MD0-MD7 = D0-D7.
- `TA_OE_N` low: U20, the captured access: MD7 = A0, MD6 = A1, MD5 = A2, MD4 = A3, MD3 = A4, MD2 = A5, MD1 = A8, MD0 = RW.

## C64 expansion port

| Finger | Net | | Finger | Net |
|---|---|---|---|---|
| 1 | GND | | A | GND |
| 2 | +5V | | B | nROMH |
| 3 | +5V | | C | nRESET |
| 4 | nIRQ | | D | nNMI |
| 5 | RW | | E | PHI2 |
| 6 | - | | F | A15 |
| 7 | nIO1 | | H | A14 |
| 8 | nGAME | | J | A13 |
| 9 | nEXROM | | K | A12 |
| 10 | nIO2 | | L | A11 |
| 11 | nROML | | M | A10 |
| 12 | BA | | N | A9 |
| 13 | nDMA | | P | A8 |
| 14 | D7 | | R | A7 |
| 15 | D6 | | S | A6 |
| 16 | D5 | | T | A5 |
| 17 | D4 | | U | A4 |
| 18 | D3 | | V | A3 |
| 19 | D2 | | W | A2 |
| 20 | D1 | | X | A1 |
| 21 | D0 | | Y | A0 |
| 22 | GND | | Z | GND |

## Integrated circuits, pin by pin

### U1  74AHCT574 - Address low byte onto A0-A7 (bottom side)

| Pin | Net |
|---|---|
| 1 | nAEN |
| 2 | MD7 |
| 3 | MD6 |
| 4 | MD5 |
| 5 | MD4 |
| 6 | MD3 |
| 7 | MD2 |
| 8 | MD1 |
| 9 | MD0 |
| 10 | GND |
| 11 | STB_LO |
| 12 | A0 |
| 13 | A1 |
| 14 | A2 |
| 15 | A3 |
| 16 | A4 |
| 17 | A5 |
| 18 | A6 |
| 19 | A7 |
| 20 | +5V |

### U2  74AHCT574 - Address high byte onto A8-A15 (bottom side)

| Pin | Net |
|---|---|
| 1 | nAEN |
| 2 | MD7 |
| 3 | MD6 |
| 4 | MD5 |
| 5 | MD4 |
| 6 | MD3 |
| 7 | MD2 |
| 8 | MD1 |
| 9 | MD0 |
| 10 | GND |
| 11 | STB_HI |
| 12 | A8 |
| 13 | A9 |
| 14 | A10 |
| 15 | A11 |
| 16 | A12 |
| 17 | A13 |
| 18 | A14 |
| 19 | A15 |
| 20 | +5V |

### U3  74AHCT574 - Write data onto D0-D7 (top side)

| Pin | Net |
|---|---|
| 1 | nDOE |
| 2 | MD0 |
| 3 | MD1 |
| 4 | MD2 |
| 5 | MD3 |
| 6 | MD4 |
| 7 | MD5 |
| 8 | MD6 |
| 9 | MD7 |
| 10 | GND |
| 11 | STB_D |
| 12 | D7 |
| 13 | D6 |
| 14 | D5 |
| 15 | D4 |
| 16 | D3 |
| 17 | D2 |
| 18 | D1 |
| 19 | D0 |
| 20 | +5V |

### U9  74LVC244A - Status to the ESP32: three fast signals direct, /RESET and three buttons via the MD bus (top side)

| Pin | Net |
|---|---|
| 1 | GND |
| 2 | WRQ |
| 3 | LQ3 |
| 4 | VALID |
| 5 | LQ2 |
| 6 | nDMA |
| 7 | LQ1 |
| 8 | GND |
| 9 | LQ0 |
| 10 | GND |
| 11 | nRESET |
| 12 | not connected |
| 13 | BTN1 |
| 14 | SQ_NDMA |
| 15 | BTN2 |
| 16 | SQ_VALID |
| 17 | BTN3 |
| 18 | SQ_WRQ |
| 19 | BTN_OE_N |
| 20 | +3V3 |

### U10  74LVC573A - Data capture: the byte on the C64 data bus at the end of a trapping or read cycle (top side)

| Pin | Net |
|---|---|
| 1 | TD_OE_N |
| 2 | D7 |
| 3 | D6 |
| 4 | D5 |
| 5 | D4 |
| 6 | D3 |
| 7 | D2 |
| 8 | D1 |
| 9 | D0 |
| 10 | GND |
| 11 | LE_D |
| 12 | LQ0 |
| 13 | LQ1 |
| 14 | LQ2 |
| 15 | LQ3 |
| 16 | LQ4 |
| 17 | LQ5 |
| 18 | LQ6 |
| 19 | LQ7 |
| 20 | +3V3 |

### U11  74LVC573A - Address capture, first stage: closes when an I/O access is decoded (bottom side)

| Pin | Net |
|---|---|
| 1 | GND |
| 2 | A0 |
| 3 | A1 |
| 4 | A2 |
| 5 | A3 |
| 6 | A4 |
| 7 | A5 |
| 8 | A8 |
| 9 | RW |
| 10 | GND |
| 11 | LE_TA |
| 12 | TQ7 |
| 13 | TQ6 |
| 14 | TQ5 |
| 15 | TQ4 |
| 16 | TQ3 |
| 17 | TQ2 |
| 18 | TQ1 |
| 19 | TQ0 |
| 20 | +3V3 |

### U12  74AHCT273 - Configuration register (MD0-7 = EXROM_ON, GAME_ON, IRQ_ON, NMI_ON, WLEN, WHEN, RDMODE, TRAP2EN) (top side)

| Pin | Net |
|---|---|
| 1 | nPOR |
| 2 | EXROM_ON |
| 3 | MD0 |
| 4 | MD1 |
| 5 | GAME_ON |
| 6 | IRQ_ON |
| 7 | MD2 |
| 8 | MD3 |
| 9 | NMI_ON |
| 10 | GND |
| 11 | STB_CFG |
| 12 | WLEN |
| 13 | MD4 |
| 14 | MD5 |
| 15 | WHEN |
| 16 | RDMODE |
| 17 | MD6 |
| 18 | MD7 |
| 19 | TRAP2EN |
| 20 | +5V |

### U13  74AHCT574 - Bank register: ROM bank (MD0-5), I/O RAM page (MD6), $DExx traps on (MD7) (top side)

| Pin | Net |
|---|---|
| 1 | GND |
| 2 | MD7 |
| 3 | MD6 |
| 4 | MD5 |
| 5 | MD4 |
| 6 | MD3 |
| 7 | MD2 |
| 8 | MD1 |
| 9 | MD0 |
| 10 | GND |
| 11 | STB_BANK |
| 12 | BK0 |
| 13 | BK1 |
| 14 | BK2 |
| 15 | BK3 |
| 16 | BK4 |
| 17 | BK5 |
| 18 | IOPG0 |
| 19 | TRAP1EN |
| 20 | +5V |

### U14  74HCT126 - Open-drain drivers: /EXROM, /GAME, /IRQ, /NMI (top side)

| Pin | Net |
|---|---|
| 1 | EXROM_ON |
| 2 | GND |
| 3 | nEXROM |
| 4 | GAME_ON |
| 5 | GND |
| 6 | nGAME |
| 7 | GND |
| 8 | nIRQ |
| 9 | GND |
| 10 | IRQ_ON |
| 11 | nNMI |
| 12 | GND |
| 13 | NMI_ON |
| 14 | +5V |

### U17  AS6C4008-55 - 512 KB RAM seen by the C64 as cartridge ROM at $8000 (ROML) (bottom side)

| Pin | Net |
|---|---|
| 1 | BK5 |
| 2 | BK3 |
| 3 | BK1 |
| 4 | A12 |
| 5 | A7 |
| 6 | A6 |
| 7 | A5 |
| 8 | A4 |
| 9 | A3 |
| 10 | A2 |
| 11 | A1 |
| 12 | A0 |
| 13 | D0 |
| 14 | D1 |
| 15 | D2 |
| 16 | GND |
| 17 | D3 |
| 18 | D4 |
| 19 | D5 |
| 20 | D6 |
| 21 | D7 |
| 22 | GND |
| 23 | A10 |
| 24 | nROML |
| 25 | A11 |
| 26 | A9 |
| 27 | A8 |
| 28 | BK0 |
| 29 | nWR_L |
| 30 | BK4 |
| 31 | BK2 |
| 32 | +5V |

### U18  AS6C4008-55 - 512 KB RAM seen by the C64 as cartridge ROM at $A000/$E000 (ROMH) (bottom side)

| Pin | Net |
|---|---|
| 1 | BK5 |
| 2 | BK3 |
| 3 | BK1 |
| 4 | A12 |
| 5 | A7 |
| 6 | A6 |
| 7 | A5 |
| 8 | A4 |
| 9 | A3 |
| 10 | A2 |
| 11 | A1 |
| 12 | A0 |
| 13 | D0 |
| 14 | D1 |
| 15 | D2 |
| 16 | GND |
| 17 | D3 |
| 18 | D4 |
| 19 | D5 |
| 20 | D6 |
| 21 | D7 |
| 22 | GND |
| 23 | A10 |
| 24 | nROMH |
| 25 | A11 |
| 26 | A9 |
| 27 | A8 |
| 28 | BK0 |
| 29 | nWR_H |
| 30 | BK4 |
| 31 | BK2 |
| 32 | +5V |

### U19  AS6C62256-55 - RAM behind $DE00-$DFFF: registers and data the C64 can read (bottom side)

| Pin | Net |
|---|---|
| 1 | GND |
| 2 | GND |
| 3 | A7 |
| 4 | A6 |
| 5 | A5 |
| 6 | A4 |
| 7 | A3 |
| 8 | A2 |
| 9 | A1 |
| 10 | A0 |
| 11 | D0 |
| 12 | D1 |
| 13 | D2 |
| 14 | GND |
| 15 | D3 |
| 16 | D4 |
| 17 | D5 |
| 18 | D6 |
| 19 | D7 |
| 20 | nCE_IO |
| 21 | GND |
| 22 | GND |
| 23 | GND |
| 24 | GND |
| 25 | A8 |
| 26 | IOPG0 |
| 27 | RW |
| 28 | +5V |

### U20  74LVC573A - Address capture, second stage: keeps the last trapping access for the ESP32 (bottom side)

| Pin | Net |
|---|---|
| 1 | TA_OE_N |
| 2 | TQ0 |
| 3 | TQ1 |
| 4 | TQ2 |
| 5 | TQ3 |
| 6 | TQ4 |
| 7 | TQ5 |
| 8 | TQ6 |
| 9 | TQ7 |
| 10 | GND |
| 11 | LE_D |
| 12 | LQ0 |
| 13 | LQ1 |
| 14 | LQ2 |
| 15 | LQ3 |
| 16 | LQ4 |
| 17 | LQ5 |
| 18 | LQ6 |
| 19 | LQ7 |
| 20 | +3V3 |

### U21  ATF22V10C - GAL A: bus grant, address and data enables, R/W, capture latch enable (top side)

| Pin | Net |
|---|---|
| 1 | nPHI2A |
| 2 | PHI2 |
| 3 | BA |
| 4 | TRIG |
| 5 | REL |
| 6 | FREQ |
| 7 | nRESET |
| 8 | ARM |
| 9 | RDMODE |
| 10 | WSTB |
| 11 | REQT |
| 12 | GND |
| 13 | GND |
| 14 | LE_D |
| 15 | RW |
| 16 | nDOE |
| 17 | nAEN |
| 18 | WRQ |
| 19 | ACKT |
| 20 | BAS2 |
| 21 | BAS1 |
| 22 | PEND |
| 23 | nDMA |
| 24 | +5V |

### U22  ATF22V10C - GAL B: trap detection, request intake, memory write strobes, I/O RAM select (top side)

| Pin | Net |
|---|---|
| 1 | PHI2B |
| 2 | PHI2 |
| 3 | nPHI2D |
| 4 | nIO1 |
| 5 | nIO2 |
| 6 | nDMA |
| 7 | WLEN |
| 8 | WHEN |
| 9 | VSET |
| 10 | TRAP1EN |
| 11 | TRAP2EN |
| 12 | GND |
| 13 | nDOE |
| 14 | BAS1 |
| 15 | WRQ |
| 16 | LE_TA |
| 17 | nCE_IO |
| 18 | nWR_H |
| 19 | nWR_L |
| 20 | WSTB |
| 21 | VALID |
| 22 | TRIG |
| 23 | REQT |
| 24 | +5V |

### U23  74AHCT14 - Schmitt inverters: clock for U21, buffered clock for the delay (top side)

| Pin | Net |
|---|---|
| 1 | PHI2 |
| 2 | nPHI2A |
| 3 | nPHI2A |
| 4 | PHI2B |
| 5 | GND |
| 6 | not connected |
| 7 | GND |
| 8 | not connected |
| 9 | GND |
| 10 | not connected |
| 11 | GND |
| 12 | not connected |
| 13 | GND |
| 14 | +5V |

### U24  74HC1G14 - Schmitt inverter after the delay R17/C24 (bottom side)

| Pin | Net |
|---|---|
| 1 | not connected |
| 2 | PHI2RC |
| 3 | GND |
| 4 | nPHI2D |
| 5 | +5V |

## Programmable logic (U21, U22)

From `gal.py`. `!` is NOT, `&` AND, `#` OR; `:=` loads on the rising edge of pin 1; an active-low pin carries the inverse of its equation.

**U21** - GAL A: bus grant, address and data enables, R/W, capture latch enable

| Pin | Net | Equation |
|---|---|---|
| 23 | nDMA | `!GRANT := PEND & !TRIG & ARM # FREQ & !nRESET # FREQ & !BA & !B1 & !B2 & !RWLOW # GRANT & REQT & ACKT # GRANT & !REQT & !ACKT # GRANT & !REL` (driven only while: GRANT) |
| 22 | PEND | `PEND := TRIG & !GRANT & ARM` |
| 21 | BAS1 | `B1 := BA` |
| 20 | BAS2 | `B2 := B1` |
| 19 | ACKT | `ACKT := REQT & !RDMODE # REQT & REL # REQT & B1 & BA # ACKT & RDMODE & !REL & !B1 # ACKT & RDMODE & !REL & !BA` |
| 18 | WRQ | `WRQ = REQT & !ACKT # !REQT & ACKT` |
| 17 | nAEN | `!AEN = GRANT & B1 & PHI2 # GRANT & B1 & WSTB` |
| 16 | nDOE | `!DOE = REQT & !ACKT & !RDMODE & !REL & PHI2 # !REQT & ACKT & !RDMODE & !REL & PHI2 # GRANT & WSTB` |
| 15 | RW | `!RWLOW = REQT & !ACKT & !RDMODE & !REL & PHI2 # !REQT & ACKT & !RDMODE & !REL & PHI2 # GRANT & WSTB` (driven only while: GRANT) |
| 14 | LE_D | `LED = PHI2 & TRIG # REQT & !ACKT & RDMODE & !REL & PHI2 # !REQT & ACKT & RDMODE & !REL & PHI2` |

**U22** - GAL B: trap detection, request intake, memory write strobes, I/O RAM select

| Pin | Net | Equation |
|---|---|---|
| 23 | REQT | `REQT := REQT & !VALID # REQT & nDMA # REQT & !BAS1 # REQT & WRQ # !REQT & VALID & !nDMA & BAS1 & !WRQ` |
| 22 | TRIG | `TRIG = !nIO1 & TRAP1EN & nDMA & PHI2 # !nIO2 & TRAP2EN & nDMA & PHI2 # TRIG & !PHI2 & !nPHI2D # !nIO1 & TRAP1EN & nDMA & TRIG & !nPHI2D # !nIO2 & TRAP2EN & nDMA & TRIG & !nPHI2D` |
| 21 | VALID | `VALID = VSET & !nDMA # VALID & !nDMA & !WRQ # VALID & !nDMA & !PHI2 # VALID & !nDMA & nPHI2D` |
| 20 | WSTB | `WSTB = !nDOE & PHI2 & !nPHI2D` |
| 19 | nWR_L | `!WRL = !nDOE & PHI2 & !nPHI2D & WLEN` |
| 18 | nWR_H | `!WRH = !nDOE & PHI2 & !nPHI2D & WHEN` |
| 17 | nCE_IO | `!CEIO = !nIO1 & PHI2 & !nPHI2D # !nIO2 & PHI2 & !nPHI2D` |
| 16 | LE_TA | `LEA = PHI2 & nIO1 & nIO2` |

## Other parts

| Ref | Value | Side | Pins | Purpose |
|---|---|---|---|---|
| C1 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U1 |
| C2 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U2 |
| C3 | 100n | top | 1=+5V, 2=GND | Decoupling for U3 |
| C4 | 100n | bottom | 1=+3V3, 2=GND | Decoupling for U20 |
| C5 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U21 |
| C6 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U22 |
| C7 | 100n | top | 1=+5V, 2=GND | Decoupling for U23 |
| C8 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U24 |
| C9 | 100n | bottom | 1=+3V3, 2=GND | Decoupling for U9 |
| C10 | 100n | bottom | 1=+3V3, 2=GND | Decoupling for U10 |
| C11 | 10u | top | 1=+5V, 2=GND | Bulk, C64 5 V |
| C12 | 10u | bottom | 1=+3V3, 2=GND | Bulk, 3.3 V |
| C13 | 10u | bottom | 1=VDEV, 2=GND | Bulk, dev board 5 V |
| C14 | 1u | bottom | 1=nPOR, 2=GND | Power-on clear for U12 |
| C15 | 100n | bottom | 1=+3V3, 2=GND | Decoupling for U11 |
| C16 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U12 |
| C17 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U13 |
| C18 | 100n | top | 1=+5V, 2=GND | Decoupling for U14 |
| C21 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U17 |
| C22 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U18 |
| C23 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U19 |
| C24 | 100p | bottom | 1=PHI2RC, 2=GND | Delay for the start of write strobes (NP0/C0G) |
| D1 | SS14 | bottom | 1=VDEV, 2=+5V | Schottky: C64 5 V feeds the dev board, never the other way |
| D2 | LED | top | 1=GND, 2=LED_A | Power LED (C64 5 V present) |
| D3 | 1N4148W | bottom | 1=+5V, 2=nPOR | Discharges the power-on clear capacitor (cathode, the marked end, to +5V) |
| J4 | SD module | top | 1=GND, 2=SD_VCC, 3=SD_MISO, 4=SD_MOSI, 5=SD_SCK, 6=SD_CS | Optional microSD breakout: GND VCC MISO MOSI SCK CS |
| J5 | Debug | top | 1=GND, 2=PHI2, 3=nDMA, 4=nAEN, 5=nDOE, 6=VALID, 7=WRQ, 8=LE_D | Logic analyser header |
| JP1 | SD power | top | 1=+3V3, 2=SD_VCC, 3=+5V | Solder bridge: SD module on 3.3 V (1-2) or 5 V (2-3) |
| Q1 | BSS138 | top | 1=RST_OUT, 2=GND, 3=nRESET | Pulls the C64's /RESET low when the ESP32 raises RST_OUT |
| R1 | 220R | top | 1=LQ7, 2=MD7 | Series resistor, capture latches to MD bus |
| R2 | 220R | top | 1=LQ6, 2=MD6 | Series resistor, capture latches to MD bus |
| R3 | 220R | top | 1=LQ5, 2=MD5 | Series resistor, capture latches to MD bus |
| R4 | 220R | top | 1=LQ4, 2=MD4 | Series resistor, capture latches to MD bus |
| R5 | 220R | top | 1=LQ3, 2=MD3 | Series resistor, capture latches to MD bus |
| R6 | 220R | top | 1=LQ2, 2=MD2 | Series resistor, capture latches to MD bus |
| R7 | 220R | top | 1=LQ1, 2=MD1 | Series resistor, capture latches to MD bus |
| R8 | 220R | top | 1=LQ0, 2=MD0 | Series resistor, capture latches to MD bus |
| R10 | 1k | top | 1=+5V, 2=LED_A | Power LED resistor |
| R11 | 100k | bottom | 1=+5V, 2=nPOR | Power-on clear for U12 |
| R12 | 10k | top | 1=RST_OUT, 2=GND | Pull-down: no reset while the ESP32 starts |
| R13 | 10k | bottom | 1=+3V3, 2=BTN_OE_N | Pull-up: button read enable |
| R14 | 220R | top | 1=SQ_WRQ, 2=S_WRQ | Series resistor, status line to the ESP32 |
| R15 | 220R | top | 1=SQ_VALID, 2=S_VALID | Series resistor, status line to the ESP32 |
| R16 | 220R | top | 1=SQ_NDMA, 2=S_NDMA | Series resistor, status line to the ESP32 |
| R17 | 1k | bottom | 1=PHI2B, 2=PHI2RC | Delay for the start of write strobes (with C24) |
| R18 | 1k | bottom | 1=E_ARM, 2=ARM | Series resistor, ESP32 to programmable logic |
| R19 | 1k | bottom | 1=E_FREQ, 2=FREQ | Series resistor, ESP32 to programmable logic |
| R20 | 1k | bottom | 1=E_REL, 2=REL | Series resistor, ESP32 to programmable logic |
| R21 | 1k | bottom | 1=STB_D, 2=VSET | Series resistor, ESP32 to programmable logic |
| R22 | 10k | bottom | 1=+5V, 2=nAEN | Pull-up: nAEN stays inactive without the logic chips |
| R23 | 10k | bottom | 1=+5V, 2=nDOE | Pull-up: nDOE stays inactive without the logic chips |
| R24 | 10k | bottom | 1=+5V, 2=nCE_IO | Pull-up: nCE_IO stays inactive without the logic chips |
| R25 | 10k | bottom | 1=+5V, 2=nWR_H | Pull-up: nWR_H stays inactive without the logic chips |
| R26 | 10k | bottom | 1=+5V, 2=nWR_L | Pull-up: nWR_L stays inactive without the logic chips |
| RN1 | 10k x8 | top | 1=GND, 2=MD7, 3=MD6, 4=MD5, 5=MD4, 6=MD3, 7=MD2, 8=MD1, 9=MD0 | MD bus pull-downs |
| RN2 | 10k x8 | top | 1=GND, 2=STB_LO, 3=STB_HI, 4=STB_D, 5=E_ARM, 6=STB_CFG, 7=STB_BANK, 8=E_FREQ, 9=E_REL | Pull-downs: strobes and requests stay inactive while the ESP32 starts |
| RN3 | 10k x8 | top | 1=+3V3, 2=BTN1, 3=BTN2, 4=BTN3, 5=TA_OE_N, 6=TD_OE_N, 9=SD_CS | Pull-ups to 3.3 V (two resistors unused) |
| SW1 | Push button | top | 1=BTN1, 2=GND | Push button 1 for the ESP32 software (pressed = 0) |
| SW2 | Push button | top | 1=BTN2, 2=GND | Push button 2 for the ESP32 software (pressed = 0) |
| SW3 | Push button | top | 1=BTN3, 2=GND | Push button 3 for the ESP32 software (pressed = 0) |

## Nets

| Net | Connected pins |
|---|---|
| +3V3 | U10.20, U11.20, U20.20, U9.20, A1.J1_1, A1.J1_2, RN3.1, R13.1, C4.1, C9.1, C10.1, C15.1, C12.1, JP1.1 |
| +5V | CN1.2, CN1.3, U1.20, U2.20, U3.20, U21.24, U22.24, U23.14, U24.5, U14.14, U12.20, U13.20, U17.32, U18.32, U19.28, R10.1, R11.1, D3.1, D1.2, R22.1, R23.1, R24.1, R25.1, R26.1, C1.1, C2.1, C3.1, C5.1, C6.1, C7.1, C8.1, C16.1, C17.1, C18.1, C21.1, C22.1, C23.1, C11.1, JP1.3 |
| A0 | CN1.Y, U1.12, U11.2, U17.12, U18.12, U19.10 |
| A1 | CN1.X, U1.13, U11.3, U17.11, U18.11, U19.9 |
| A10 | CN1.M, U2.14, U17.23, U18.23 |
| A11 | CN1.L, U2.15, U17.25, U18.25 |
| A12 | CN1.K, U2.16, U17.4, U18.4 |
| A13 | CN1.J, U2.17 |
| A14 | CN1.H, U2.18 |
| A15 | CN1.F, U2.19 |
| A2 | CN1.W, U1.14, U11.4, U17.10, U18.10, U19.8 |
| A3 | CN1.V, U1.15, U11.5, U17.9, U18.9, U19.7 |
| A4 | CN1.U, U1.16, U11.6, U17.8, U18.8, U19.6 |
| A5 | CN1.T, U1.17, U11.7, U17.7, U18.7, U19.5 |
| A6 | CN1.S, U1.18, U17.6, U18.6, U19.4 |
| A7 | CN1.R, U1.19, U17.5, U18.5, U19.3 |
| A8 | CN1.P, U2.12, U11.8, U17.27, U18.27, U19.25 |
| A9 | CN1.N, U2.13, U17.26, U18.26 |
| ACKT | U21.19 |
| ARM | U21.8, R18.2 |
| BA | CN1.12, U21.3 |
| BAS1 | U21.21, U22.14 |
| BAS2 | U21.20 |
| BK0 | U13.12, U17.28, U18.28 |
| BK1 | U13.13, U17.3, U18.3 |
| BK2 | U13.14, U17.31, U18.31 |
| BK3 | U13.15, U17.2, U18.2 |
| BK4 | U13.16, U17.30, U18.30 |
| BK5 | U13.17, U17.1, U18.1 |
| BTN1 | U9.13, RN3.2, SW1.1 |
| BTN2 | U9.15, RN3.3, SW2.1 |
| BTN3 | U9.17, RN3.4, SW3.1 |
| BTN_OE_N | U9.19, A1.J3_6, R13.2 |
| D0 | CN1.21, U3.19, U10.9, U17.13, U18.13, U19.11 |
| D1 | CN1.20, U3.18, U10.8, U17.14, U18.14, U19.12 |
| D2 | CN1.19, U3.17, U10.7, U17.15, U18.15, U19.13 |
| D3 | CN1.18, U3.16, U10.6, U17.17, U18.17, U19.15 |
| D4 | CN1.17, U3.15, U10.5, U17.18, U18.18, U19.16 |
| D5 | CN1.16, U3.14, U10.4, U17.19, U18.19, U19.17 |
| D6 | CN1.15, U3.13, U10.3, U17.20, U18.20, U19.18 |
| D7 | CN1.14, U3.12, U10.2, U17.21, U18.21, U19.19 |
| EXROM_ON | U14.1, U12.2 |
| E_ARM | A1.J3_4, R18.1, RN2.5 |
| E_FREQ | A1.J3_16, R19.1, RN2.8 |
| E_REL | A1.J1_11, R20.1, RN2.9 |
| FREQ | U21.6, R19.2 |
| GAME_ON | U14.4, U12.5 |
| GND | CN1.1, CN1.22, CN1.A, CN1.Z, U1.10, U2.10, U3.10, U10.10, U11.1, U11.10, U20.10, U21.12, U21.13, U22.12, U23.5, U23.9, U23.11, U23.13, U23.7, U24.3, U14.2, U14.5, U14.9, U14.12, U14.7, Q1.2, U9.1, U9.10, U9.8, U12.10, U13.1, U13.10, U17.16, U17.22, U18.16, U18.22, U19.24, U19.21, U19.23, U19.2, U19.1, U19.22, U19.14, A1.J1_22, A1.J3_1, A1.J3_21, A1.J3_22, R12.2, C14.2, C24.2, D2.1, RN1.1, RN2.1, SW1.2, SW2.2, SW3.2, C1.2, C2.2, C3.2, C4.2, C5.2, C6.2, C7.2, C8.2, C9.2, C10.2, C15.2, C16.2, C17.2, C18.2, C21.2, C22.2, C23.2, C11.2, C12.2, C13.2, J4.1, J5.1 |
| IOPG0 | U13.18, U19.26 |
| IRQ_ON | U14.10, U12.6 |
| LED_A | R10.2, D2.2 |
| LE_D | U10.11, U20.11, U21.14, J5.8 |
| LE_TA | U11.11, U22.16 |
| LQ0 | U10.12, U20.12, U9.9, R8.1 |
| LQ1 | U10.13, U20.13, U9.7, R7.1 |
| LQ2 | U10.14, U20.14, U9.5, R6.1 |
| LQ3 | U10.15, U20.15, U9.3, R5.1 |
| LQ4 | U10.16, U20.16, R4.1 |
| LQ5 | U10.17, U20.17, R3.1 |
| LQ6 | U10.18, U20.18, R2.1 |
| LQ7 | U10.19, U20.19, R1.1 |
| MD0 | U1.9, U2.9, U3.2, U12.3, U13.9, A1.J1_17, R8.2, RN1.9 |
| MD1 | U1.8, U2.8, U3.3, U12.4, U13.8, A1.J1_16, R7.2, RN1.8 |
| MD2 | U1.7, U2.7, U3.4, U12.7, U13.7, A1.J1_15, R6.2, RN1.7 |
| MD3 | U1.6, U2.6, U3.5, U12.8, U13.6, A1.J1_12, R5.2, RN1.6 |
| MD4 | U1.5, U2.5, U3.6, U12.13, U13.5, A1.J1_7, R4.2, RN1.5 |
| MD5 | U1.4, U2.4, U3.7, U12.14, U13.4, A1.J1_6, R3.2, RN1.4 |
| MD6 | U1.3, U2.3, U3.8, U12.17, U13.3, A1.J1_5, R2.2, RN1.3 |
| MD7 | U1.2, U2.2, U3.9, U12.18, U13.2, A1.J1_4, R1.2, RN1.2 |
| NMI_ON | U14.13, U12.9 |
| PEND | U21.22 |
| PHI2 | CN1.E, U21.2, U22.2, U23.1, J5.2 |
| PHI2B | U22.1, U23.4, R17.1 |
| PHI2RC | U24.2, R17.2, C24.1 |
| RDMODE | U21.9, U12.16 |
| REL | U21.5, R20.2 |
| REQT | U21.11, U22.23 |
| RST_OUT | Q1.1, A1.J1_13, R12.1 |
| RW | CN1.5, U11.9, U21.15, U19.27 |
| SD_CS | A1.J3_8, RN3.9, J4.6 |
| SD_MISO | A1.J3_18, J4.3 |
| SD_MOSI | A1.J3_17, J4.4 |
| SD_SCK | A1.J3_9, J4.5 |
| SD_VCC | J4.2, JP1.2 |
| SQ_NDMA | U9.14, R16.1 |
| SQ_VALID | U9.16, R15.1 |
| SQ_WRQ | U9.18, R14.1 |
| STB_BANK | U13.11, A1.J1_14, RN2.7 |
| STB_CFG | U12.11, A1.J3_5, RN2.6 |
| STB_D | U3.11, A1.J1_20, R21.1, RN2.4 |
| STB_HI | U2.11, A1.J1_19, RN2.3 |
| STB_LO | U1.11, A1.J1_18, RN2.2 |
| S_NDMA | A1.J1_10, R16.2 |
| S_VALID | A1.J1_9, R15.2 |
| S_WRQ | A1.J1_8, R14.2 |
| TA_OE_N | U20.1, A1.J3_7, RN3.5 |
| TD_OE_N | U10.1, A1.J3_10, RN3.6 |
| TQ0 | U11.19, U20.2 |
| TQ1 | U11.18, U20.3 |
| TQ2 | U11.17, U20.4 |
| TQ3 | U11.16, U20.5 |
| TQ4 | U11.15, U20.6 |
| TQ5 | U11.14, U20.7 |
| TQ6 | U11.13, U20.8 |
| TQ7 | U11.12, U20.9 |
| TRAP1EN | U22.10, U13.19 |
| TRAP2EN | U22.11, U12.19 |
| TRIG | U21.4, U22.22 |
| VALID | U22.21, U9.4, J5.6 |
| VDEV | A1.J1_21, D1.1, C13.1 |
| VSET | U22.9, R21.2 |
| WHEN | U22.8, U12.15 |
| WLEN | U22.7, U12.12 |
| WRQ | U21.18, U22.15, U9.2, J5.7 |
| WSTB | U21.10, U22.20 |
| nAEN | U1.1, U2.1, U21.17, R22.2, J5.4 |
| nCE_IO | U22.17, U19.20, R24.2 |
| nDMA | CN1.13, U21.23, U22.6, U9.6, J5.3 |
| nDOE | U3.1, U21.16, U22.13, R23.2, J5.5 |
| nEXROM | CN1.9, U14.3 |
| nGAME | CN1.8, U14.6 |
| nIO1 | CN1.7, U22.4 |
| nIO2 | CN1.10, U22.5 |
| nIRQ | CN1.4, U14.8 |
| nNMI | CN1.D, U14.11 |
| nPHI2A | U21.1, U23.2, U23.3 |
| nPHI2D | U22.3, U24.4 |
| nPOR | U12.1, R11.2, C14.1, D3.2 |
| nRESET | CN1.C, U21.7, Q1.3, U9.11 |
| nROMH | CN1.B, U18.24 |
| nROML | CN1.11, U17.24 |
| nWR_H | U22.18, U18.29, R25.2 |
| nWR_L | U22.19, U17.29, R26.2 |
