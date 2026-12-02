# Connections

Generated from `netlist.py` by `gen_docs.py`: this is the schematic in table form.
Net names starting with `n` are active low. `S_` nets are 3.3 V copies for the ESP32.

## Parts

| Qty | Side | References | Value | Package | Buy |
|---|---|---|---|---|---|
| 1 | top | A1 | ESP32-S3-DevKitC-1 | 2 x 1x22 pin socket, 2.54 mm | ESP32-S3-DevKitC-1-N16R8 (or pin-compatible 44-pin clone) plus two 1x22 female sockets |
| 8 | top | C3 C8 C9 C10 C15 C16 C17 C18 | 100n | 0805 | 100 nF 16 V or more, X7R |
| 2 | top | C11 C13 | 10u | 1206 | 10 uF 10 V or more, X5R/X7R |
| 1 | top | C14 | 1u | 0805 | 1 uF 10 V or more, X5R/X7R |
| 1 | top | CN1 | C64 expansion port | PCB edge | no part: gold fingers on the board |
| 1 | top | D1 | SS14 | SMA (DO-214AC) | SS14 Schottky 1 A 40 V |
| 1 | top | D2 | LED | 0805 | any colour |
| 1 | top | J4 | SD module | 1x6 pin header, 2.54 mm | optional: header for a microSD breakout |
| 1 | top | J5 | Debug | 1x8 pin header, 2.54 mm | optional: logic analyser header |
| 1 | top | JP1 | SD power | solder jumper | no part: bridge with solder if the SD header is used |
| 1 | top | R9 | 4k7 | 0805 | 4.7 kohm |
| 1 | top | R10 | 1k | 0805 | 1 kohm |
| 1 | top | R11 | 100k | 0805 | 100 kohm |
| 1 | top | R13 | 10k | 0805 | 10 kohm |
| 3 | top | RN1 RN2 RN3 | 10k x8 | SIP-9, 2.54 mm | bussed resistor network, 8 x 10 kohm, pin 1 common |
| 3 | top | SW1 SW2 SW3 | Push button | 6 x 6 mm SMD tactile switch, gull-wing | C&K PTS645S series or any 6x6 mm SMD tactile switch with the same footprint |
| 2 | top | U3 U13 | 74HCT574 | SOIC-20 wide (7.5 mm) | 74HCT574D (Nexperia), SN74HCT574DW (TI) |
| 1 | top | U8 | 74HCT125 | SOIC-14 (3.9 mm) | 74HCT125D (Nexperia), SN74HCT125D (TI) |
| 1 | top | U9 | 74LVC244A | SOIC-20 wide (7.5 mm) | 74LVC244AD (Nexperia), SN74LVC244ADW (TI) |
| 1 | top | U10 | 74LVC574A | SOIC-20 wide (7.5 mm) | 74LVC574AD (Nexperia), SN74LVC574ADW (TI) |
| 1 | top | U11 | 74LVC573A | SOIC-20 wide (7.5 mm) | 74LVC573AD (Nexperia), SN74LVC573ADW (TI) |
| 1 | top | U12 | 74HCT273 | SOIC-20 wide (7.5 mm) | 74HCT273D (Nexperia), SN74HCT273DW (TI) |
| 1 | top | U14 | 74HCT126 | SOIC-14 (3.9 mm) | 74HCT126D (Nexperia), SN74HCT126D (TI) |
| 11 | bottom | C1 C2 C4 C5 C6 C7 C19 C20 C21 C22 C23 | 100n | 0805 | 100 nF 16 V or more, X7R |
| 1 | bottom | C12 | 10u | 1206 | 10 uF 10 V or more, X5R/X7R |
| 8 | bottom | R1 R2 R3 R4 R5 R6 R7 R8 | 220R | 0805 | 220 ohm 1% or 5% |
| 1 | bottom | R12 | 4k7 | 0805 | 4.7 kohm |
| 2 | bottom | U1 U2 | 74HCT574 | SOIC-20 wide (7.5 mm) | 74HCT574D (Nexperia), SN74HCT574DW (TI) |
| 2 | bottom | U4 U5 | 74AHCT74 | SOIC-14 (3.9 mm) | 74AHCT74D (Nexperia), SN74AHCT74D (TI) |
| 2 | bottom | U6 U7 | 74AHCT00 | SOIC-14 (3.9 mm) | 74AHCT00D (Nexperia), SN74AHCT00D (TI) |
| 1 | bottom | U15 | 74AHCT08 | SOIC-14 (3.9 mm) | 74AHCT08D (Nexperia), SN74AHCT08D (TI) |
| 1 | bottom | U16 | 74HCT32 | SOIC-14 (3.9 mm) | 74HCT32D (Nexperia), SN74HCT32D (TI) |
| 2 | bottom | U17 U18 | AS6C4008-55 | SOP-32, 11.3 mm body (525 mil) | AS6C4008-55SIN (Alliance): 5 V 512K x 8 static RAM, 55 ns |
| 1 | bottom | U19 | AS6C62256-55 | SOP-28, 8.4 mm body (330 mil) | AS6C62256-55SIN (Alliance): 5 V 32K x 8 static RAM, 55 ns |

## ESP32-S3 pins

| Header pin | ESP32 pin | Net | Direction |
|---|---|---|---|
| J1-1 | 3V3 | +3V3 | power |
| J1-2 | 3V3 | +3V3 | power |
| J1-3 | RST | - | not connected |
| J1-4 | IO4 | MD7 | out (in while reading U9, U10 or U11) |
| J1-5 | IO5 | MD6 | out (in while reading U9, U10 or U11) |
| J1-6 | IO6 | MD5 | out (in while reading U9, U10 or U11) |
| J1-7 | IO7 | MD4 | out (in while reading U9, U10 or U11) |
| J1-8 | IO15 | S_PHI2 | in |
| J1-9 | IO16 | S_VALID | in |
| J1-10 | IO17 | S_GRANT | in |
| J1-11 | IO18 | S_BA | in |
| J1-12 | IO8 | MD3 | out (in while reading U9, U10 or U11) |
| J1-13 | IO3 | BTN_OE_N | out |
| J1-14 | IO46 | STB_BANK | out |
| J1-15 | IO9 | MD2 | out (in while reading U9, U10 or U11) |
| J1-16 | IO10 | MD1 | out (in while reading U9, U10 or U11) |
| J1-17 | IO11 | MD0 | out (in while reading U9, U10 or U11) |
| J1-18 | IO12 | STB_LO | out |
| J1-19 | IO13 | STB_HI | out |
| J1-20 | IO14 | STB_D | out |
| J1-21 | 5V | VDEV | power |
| J1-22 | GND | GND | power |
| J3-1 | GND | GND | power |
| J3-2 | TX | - | not connected |
| J3-3 | RX | - | not connected |
| J3-4 | IO1 | KEEP | out |
| J3-5 | IO2 | TD_OE_N | out |
| J3-6 | IO42 | RST_OUT_N | out |
| J3-7 | IO41 | TA_OE_N | out |
| J3-8 | IO40 | SD_CS | out |
| J3-9 | IO39 | SD_SCK | out |
| J3-10 | IO38 | STB_CFG | out |
| J3-11 | IO37 | - | not connected |
| J3-12 | IO36 | - | not connected |
| J3-13 | IO35 | - | not connected |
| J3-14 | IO0 | - | not connected |
| J3-15 | IO45 | - | not connected |
| J3-16 | IO48 | FORCE_N | out |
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
| 4 | nWL | write cycles do NOT also write the ROML RAM (U17) |
| 5 | nWH | write cycles do NOT also write the ROMH RAM (U18) |
| 6 | RDMODE | U10 captures the data bus on every cycle, also while the bus is granted |
| 7 | nTRAP2 | accesses to $DF00-$DFFF do NOT halt the CPU |

**Bank register U13** (strobe `STB_BANK`, undefined after power-on): MD0-MD5 = ROM bank (8 KB steps, both ROM RAMs), MD6 = page of the I/O RAM, MD7 = 1: accesses to $DE00-$DEFF do NOT halt the CPU.

## Bytes the ESP32 reads

Set the MD pins to input, pull one output-enable low, read, release.

- `BTN_OE_N` low: MD0 = level of the C64's /RESET line (0 = in reset, or C64 off), MD1-MD3 = push buttons SW1-SW3 (0 = pressed).
- `TD_OE_N` low: U10, the captured data byte, MD0-MD7 = D0-D7.
- `TA_OE_N` low: U11, the captured access: MD7 = A0, MD6 = A1, MD5 = A2, MD4 = A3, MD3 = A4, MD2 = A5, MD1 = A8, MD0 = RW.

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

### U1  74HCT574 - Address low byte onto A0-A7 (bottom side)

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

### U2  74HCT574 - Address high byte onto A8-A15 (bottom side)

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

### U3  74HCT574 - Write data onto D0-D7 (top side)

| Pin | Net |
|---|---|
| 1 | nWEN |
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

### U4  74AHCT74 - Flip-flops: GRANT, RUN (bottom side)

| Pin | Net |
|---|---|
| 1 | FORCE_N |
| 2 | Y |
| 3 | nPHI2 |
| 4 | +5V |
| 5 | nGRANT |
| 6 | GRANT |
| 7 | GND |
| 8 | not connected |
| 9 | RUN |
| 10 | +5V |
| 11 | AEN |
| 12 | VALID |
| 13 | PHI2 |
| 14 | +5V |

### U5  74AHCT74 - Flip-flops: VALID, BAS (bottom side)

| Pin | Net |
|---|---|
| 1 | nWEN |
| 2 | KEEP |
| 3 | STB_D |
| 4 | +5V |
| 5 | VALID |
| 6 | not connected |
| 7 | GND |
| 8 | not connected |
| 9 | BAS |
| 10 | +5V |
| 11 | nPHI2 |
| 12 | BA |
| 13 | +5V |
| 14 | +5V |

### U6  74AHCT00 - NAND gates: clock inverter, grant logic, write enable (bottom side)

| Pin | Net |
|---|---|
| 1 | PHI2 |
| 2 | PHI2 |
| 3 | nPHI2 |
| 4 | nTRIG |
| 5 | nGRANT |
| 6 | X |
| 7 | GND |
| 8 | Y |
| 9 | X |
| 10 | KEEP |
| 11 | nWEN |
| 12 | AEN |
| 13 | RUN |
| 14 | +5V |

### U7  74AHCT00 - NAND gates: address enable (bottom side)

| Pin | Net |
|---|---|
| 1 | GRANT |
| 2 | BAS |
| 3 | nGB |
| 4 | nGB |
| 5 | nGB |
| 6 | GB |
| 7 | GND |
| 8 | nAEN |
| 9 | GB |
| 10 | PHI2 |
| 11 | AEN |
| 12 | nAEN |
| 13 | nAEN |
| 14 | +5V |

### U8  74HCT125 - Open-drain drivers: R/W, /DMA, /RESET; capture enable (top side)

| Pin | Net |
|---|---|
| 1 | nWEN |
| 2 | GND |
| 3 | RW |
| 4 | nGRANT |
| 5 | GND |
| 6 | nDMA |
| 7 | GND |
| 8 | nRESET |
| 9 | GND |
| 10 | RST_OUT_N |
| 11 | CAPEN |
| 12 | nGRANT |
| 13 | RDMODE |
| 14 | +5V |

### U9  74LVC244A - Status to the ESP32: four fast signals direct, /RESET and three buttons via the MD bus (top side)

| Pin | Net |
|---|---|
| 1 | GND |
| 2 | PHI2 |
| 3 | LQ3 |
| 4 | VALID |
| 5 | LQ2 |
| 6 | GRANT |
| 7 | LQ1 |
| 8 | BA |
| 9 | LQ0 |
| 10 | GND |
| 11 | nRESET |
| 12 | S_BA |
| 13 | BTN1 |
| 14 | S_GRANT |
| 15 | BTN2 |
| 16 | S_VALID |
| 17 | BTN3 |
| 18 | S_PHI2 |
| 19 | BTN_OE_N |
| 20 | +3V3 |

### U10  74LVC574A - Data capture: the byte on the C64 data bus at the end of a cycle (top side)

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
| 11 | CAPCLK |
| 12 | LQ0 |
| 13 | LQ1 |
| 14 | LQ2 |
| 15 | LQ3 |
| 16 | LQ4 |
| 17 | LQ5 |
| 18 | LQ6 |
| 19 | LQ7 |
| 20 | +3V3 |

### U11  74LVC573A - Address capture: which I/O register was accessed, and read or write (top side)

| Pin | Net |
|---|---|
| 1 | TA_OE_N |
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
| 12 | LQ0 |
| 13 | LQ1 |
| 14 | LQ2 |
| 15 | LQ3 |
| 16 | LQ4 |
| 17 | LQ5 |
| 18 | LQ6 |
| 19 | LQ7 |
| 20 | +3V3 |

### U12  74HCT273 - Configuration register (MD0-7 = EXROM_ON, GAME_ON, IRQ_ON, NMI_ON, nWL, nWH, RDMODE, nTRAP2) (top side)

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
| 12 | nWL |
| 13 | MD4 |
| 14 | MD5 |
| 15 | nWH |
| 16 | RDMODE |
| 17 | MD6 |
| 18 | MD7 |
| 19 | nTRAP2 |
| 20 | +5V |

### U13  74HCT574 - Bank register: ROM bank (MD0-5), I/O RAM page (MD6), $DExx trap off (MD7) (top side)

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
| 19 | nTRAP1 |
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

### U15  74AHCT08 - AND gates: I/O select, trap trigger, capture clocks (bottom side)

| Pin | Net |
|---|---|
| 1 | nIO1 |
| 2 | nIO2 |
| 3 | nCE_IO |
| 4 | T1 |
| 5 | T2 |
| 6 | nTRIG |
| 7 | GND |
| 8 | CAPCLK |
| 9 | nPHI2 |
| 10 | CAPEN |
| 11 | LE_TA |
| 12 | nCE_IO |
| 13 | nGRANT |
| 14 | +5V |

### U16  74HCT32 - OR gates: trap enables, RAM write strobes (bottom side)

| Pin | Net |
|---|---|
| 1 | nIO2 |
| 2 | nTRAP2 |
| 3 | T2 |
| 4 | nIO1 |
| 5 | nTRAP1 |
| 6 | T1 |
| 7 | GND |
| 8 | nWR_L |
| 9 | nWL |
| 10 | nWEN |
| 11 | nWR_H |
| 12 | nWH |
| 13 | nWEN |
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

## Other parts

| Ref | Value | Side | Pins | Purpose |
|---|---|---|---|---|
| C1 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U1 |
| C2 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U2 |
| C3 | 100n | top | 1=+5V, 2=GND | Decoupling for U3 |
| C4 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U4 |
| C5 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U5 |
| C6 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U6 |
| C7 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U7 |
| C8 | 100n | top | 1=+5V, 2=GND | Decoupling for U8 |
| C9 | 100n | top | 1=+3V3, 2=GND | Decoupling for U9 |
| C10 | 100n | top | 1=+3V3, 2=GND | Decoupling for U10 |
| C11 | 10u | top | 1=+5V, 2=GND | Bulk, C64 5 V |
| C12 | 10u | bottom | 1=+3V3, 2=GND | Bulk, 3.3 V |
| C13 | 10u | top | 1=VDEV, 2=GND | Bulk, dev board 5 V |
| C14 | 1u | top | 1=nPOR, 2=GND | Power-on clear for U12 |
| C15 | 100n | top | 1=+3V3, 2=GND | Decoupling for U11 |
| C16 | 100n | top | 1=+5V, 2=GND | Decoupling for U12 |
| C17 | 100n | top | 1=+5V, 2=GND | Decoupling for U13 |
| C18 | 100n | top | 1=+5V, 2=GND | Decoupling for U14 |
| C19 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U15 |
| C20 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U16 |
| C21 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U17 |
| C22 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U18 |
| C23 | 100n | bottom | 1=+5V, 2=GND | Decoupling for U19 |
| D1 | SS14 | top | 1=VDEV, 2=+5V | Schottky: C64 5 V feeds the dev board, never the other way |
| D2 | LED | top | 1=GND, 2=LED_A | Power LED (C64 5 V present) |
| J4 | SD module | top | 1=GND, 2=SD_VCC, 3=SD_MISO, 4=SD_MOSI, 5=SD_SCK, 6=SD_CS | Optional microSD breakout: GND VCC MISO MOSI SCK CS |
| J5 | Debug | top | 1=GND, 2=PHI2, 3=GRANT, 4=AEN, 5=nWEN, 6=VALID, 7=RUN, 8=STB_D | Logic analyser header |
| JP1 | SD power | top | 1=+3V3, 2=SD_VCC, 3=+5V | Solder bridge: SD module on 3.3 V (1-2) or 5 V (2-3) |
| R1 | 220R | bottom | 1=LQ7, 2=MD7 | Series resistor, capture latches to MD bus |
| R2 | 220R | bottom | 1=LQ6, 2=MD6 | Series resistor, capture latches to MD bus |
| R3 | 220R | bottom | 1=LQ5, 2=MD5 | Series resistor, capture latches to MD bus |
| R4 | 220R | bottom | 1=LQ4, 2=MD4 | Series resistor, capture latches to MD bus |
| R5 | 220R | bottom | 1=LQ3, 2=MD3 | Series resistor, capture latches to MD bus |
| R6 | 220R | bottom | 1=LQ2, 2=MD2 | Series resistor, capture latches to MD bus |
| R7 | 220R | bottom | 1=LQ1, 2=MD1 | Series resistor, capture latches to MD bus |
| R8 | 220R | bottom | 1=LQ0, 2=MD0 | Series resistor, capture latches to MD bus |
| R9 | 4k7 | top | 1=+5V, 2=RW | R/W pull-up |
| R10 | 1k | top | 1=+5V, 2=LED_A | Power LED resistor |
| R11 | 100k | top | 1=+5V, 2=nPOR | Power-on clear for U12 |
| R12 | 4k7 | bottom | 1=+5V, 2=CAPEN | Pull-up: capture enable |
| R13 | 10k | top | 1=+3V3, 2=BTN_OE_N | Pull-up: button read enable |
| RN1 | 10k x8 | top | 1=GND, 2=MD7, 3=MD6, 4=MD5, 5=MD4, 6=MD3, 7=MD2, 8=MD1, 9=MD0 | MD bus pull-downs |
| RN2 | 10k x8 | top | 1=GND, 2=STB_LO, 3=STB_HI, 4=STB_D, 5=KEEP, 6=STB_CFG, 7=STB_BANK | Strobe and KEEP pull-downs (two resistors unused) |
| RN3 | 10k x8 | top | 1=+3V3, 2=RST_OUT_N, 3=TD_OE_N, 4=TA_OE_N, 5=FORCE_N, 6=SD_CS, 7=BTN1, 8=BTN2, 9=BTN3 | Pull-ups to 3.3 V |
| SW1 | Push button | top | 1=BTN1, 2=GND | Push button 1 for the ESP32 software (pressed = 0) |
| SW2 | Push button | top | 1=BTN2, 2=GND | Push button 2 for the ESP32 software (pressed = 0) |
| SW3 | Push button | top | 1=BTN3, 2=GND | Push button 3 for the ESP32 software (pressed = 0) |

## Nets

| Net | Connected pins |
|---|---|
| +3V3 | U10.20, U11.20, U9.20, A1.J1_1, A1.J1_2, RN3.1, R13.1, C9.1, C10.1, C15.1, C12.1, JP1.1 |
| +5V | CN1.2, CN1.3, U1.20, U2.20, U3.20, U4.4, U4.10, U4.14, U5.4, U5.13, U5.10, U5.14, U6.14, U7.14, U15.14, U16.14, U8.14, U14.14, U12.20, U13.20, U17.32, U18.32, U19.28, R9.1, R10.1, R11.1, R12.1, D1.2, C1.1, C2.1, C3.1, C4.1, C5.1, C6.1, C7.1, C8.1, C16.1, C17.1, C18.1, C19.1, C20.1, C21.1, C22.1, C23.1, C11.1, JP1.3 |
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
| AEN | U4.11, U6.12, U7.11, J5.4 |
| BA | CN1.12, U5.12, U9.8 |
| BAS | U5.9, U7.2 |
| BK0 | U13.12, U17.28, U18.28 |
| BK1 | U13.13, U17.3, U18.3 |
| BK2 | U13.14, U17.31, U18.31 |
| BK3 | U13.15, U17.2, U18.2 |
| BK4 | U13.16, U17.30, U18.30 |
| BK5 | U13.17, U17.1, U18.1 |
| BTN1 | U9.13, RN3.7, SW1.1 |
| BTN2 | U9.15, RN3.8, SW2.1 |
| BTN3 | U9.17, RN3.9, SW3.1 |
| BTN_OE_N | U9.19, A1.J1_13, R13.2 |
| CAPCLK | U10.11, U15.8 |
| CAPEN | U15.10, U8.11, R12.2 |
| D0 | CN1.21, U3.19, U10.9, U17.13, U18.13, U19.11 |
| D1 | CN1.20, U3.18, U10.8, U17.14, U18.14, U19.12 |
| D2 | CN1.19, U3.17, U10.7, U17.15, U18.15, U19.13 |
| D3 | CN1.18, U3.16, U10.6, U17.17, U18.17, U19.15 |
| D4 | CN1.17, U3.15, U10.5, U17.18, U18.18, U19.16 |
| D5 | CN1.16, U3.14, U10.4, U17.19, U18.19, U19.17 |
| D6 | CN1.15, U3.13, U10.3, U17.20, U18.20, U19.18 |
| D7 | CN1.14, U3.12, U10.2, U17.21, U18.21, U19.19 |
| EXROM_ON | U14.1, U12.2 |
| FORCE_N | U4.1, A1.J3_16, RN3.5 |
| GAME_ON | U14.4, U12.5 |
| GB | U7.6, U7.9 |
| GND | CN1.1, CN1.22, CN1.A, CN1.Z, U1.10, U2.10, U3.10, U10.10, U11.10, U4.7, U5.7, U6.7, U7.7, U15.7, U16.7, U8.2, U8.5, U8.9, U8.7, U14.2, U14.5, U14.9, U14.12, U14.7, U9.1, U9.10, U12.10, U13.1, U13.10, U17.16, U17.22, U18.16, U18.22, U19.24, U19.21, U19.23, U19.2, U19.1, U19.22, U19.14, A1.J1_22, A1.J3_1, A1.J3_21, A1.J3_22, C14.2, D2.1, RN1.1, RN2.1, SW1.2, SW2.2, SW3.2, C1.2, C2.2, C3.2, C4.2, C5.2, C6.2, C7.2, C8.2, C9.2, C10.2, C15.2, C16.2, C17.2, C18.2, C19.2, C20.2, C21.2, C22.2, C23.2, C11.2, C12.2, C13.2, J4.1, J5.1 |
| GRANT | U4.6, U7.1, U9.6, J5.3 |
| IOPG0 | U13.18, U19.26 |
| IRQ_ON | U14.10, U12.6 |
| KEEP | U5.2, U6.10, A1.J3_4, RN2.5 |
| LED_A | R10.2, D2.2 |
| LE_TA | U11.11, U15.11 |
| LQ0 | U10.12, U11.12, U9.9, R8.1 |
| LQ1 | U10.13, U11.13, U9.7, R7.1 |
| LQ2 | U10.14, U11.14, U9.5, R6.1 |
| LQ3 | U10.15, U11.15, U9.3, R5.1 |
| LQ4 | U10.16, U11.16, R4.1 |
| LQ5 | U10.17, U11.17, R3.1 |
| LQ6 | U10.18, U11.18, R2.1 |
| LQ7 | U10.19, U11.19, R1.1 |
| MD0 | U1.9, U2.9, U3.2, U12.3, U13.9, A1.J1_17, R8.2, RN1.9 |
| MD1 | U1.8, U2.8, U3.3, U12.4, U13.8, A1.J1_16, R7.2, RN1.8 |
| MD2 | U1.7, U2.7, U3.4, U12.7, U13.7, A1.J1_15, R6.2, RN1.7 |
| MD3 | U1.6, U2.6, U3.5, U12.8, U13.6, A1.J1_12, R5.2, RN1.6 |
| MD4 | U1.5, U2.5, U3.6, U12.13, U13.5, A1.J1_7, R4.2, RN1.5 |
| MD5 | U1.4, U2.4, U3.7, U12.14, U13.4, A1.J1_6, R3.2, RN1.4 |
| MD6 | U1.3, U2.3, U3.8, U12.17, U13.3, A1.J1_5, R2.2, RN1.3 |
| MD7 | U1.2, U2.2, U3.9, U12.18, U13.2, A1.J1_4, R1.2, RN1.2 |
| NMI_ON | U14.13, U12.9 |
| PHI2 | CN1.E, U4.13, U6.1, U6.2, U7.10, U9.2, J5.2 |
| RDMODE | U8.13, U12.16 |
| RST_OUT_N | U8.10, A1.J3_6, RN3.2 |
| RUN | U4.9, U6.13, J5.7 |
| RW | CN1.5, U11.9, U8.3, U19.27, R9.2 |
| SD_CS | A1.J3_8, RN3.6, J4.6 |
| SD_MISO | A1.J3_18, J4.3 |
| SD_MOSI | A1.J3_17, J4.4 |
| SD_SCK | A1.J3_9, J4.5 |
| SD_VCC | J4.2, JP1.2 |
| STB_BANK | U13.11, A1.J1_14, RN2.7 |
| STB_CFG | U12.11, A1.J3_10, RN2.6 |
| STB_D | U3.11, U5.3, A1.J1_20, RN2.4, J5.8 |
| STB_HI | U2.11, A1.J1_19, RN2.3 |
| STB_LO | U1.11, A1.J1_18, RN2.2 |
| S_BA | U9.12, A1.J1_11 |
| S_GRANT | U9.14, A1.J1_10 |
| S_PHI2 | U9.18, A1.J1_8 |
| S_VALID | U9.16, A1.J1_9 |
| T1 | U15.4, U16.6 |
| T2 | U15.5, U16.3 |
| TA_OE_N | U11.1, A1.J3_7, RN3.4 |
| TD_OE_N | U10.1, A1.J3_5, RN3.3 |
| VALID | U4.12, U5.5, U9.4, J5.6 |
| VDEV | A1.J1_21, D1.1, C13.1 |
| X | U6.6, U6.9 |
| Y | U4.2, U6.8 |
| nAEN | U1.1, U2.1, U7.8, U7.12, U7.13 |
| nCE_IO | U15.3, U15.12, U19.20 |
| nDMA | CN1.13, U8.6 |
| nEXROM | CN1.9, U14.3 |
| nGAME | CN1.8, U14.6 |
| nGB | U7.3, U7.4, U7.5 |
| nGRANT | U4.5, U6.5, U15.13, U8.4, U8.12 |
| nIO1 | CN1.7, U15.1, U16.4 |
| nIO2 | CN1.10, U15.2, U16.1 |
| nIRQ | CN1.4, U14.8 |
| nNMI | CN1.D, U14.11 |
| nPHI2 | U4.3, U5.11, U6.3, U15.9 |
| nPOR | U12.1, R11.2, C14.1 |
| nRESET | CN1.C, U8.8, U9.11 |
| nROMH | CN1.B, U18.24 |
| nROML | CN1.11, U17.24 |
| nTRAP1 | U16.5, U13.19 |
| nTRAP2 | U16.2, U12.19 |
| nTRIG | U6.4, U15.6 |
| nWEN | U3.1, U5.1, U6.11, U16.10, U16.13, U8.1, J5.5 |
| nWH | U16.12, U12.15 |
| nWL | U16.9, U12.12 |
| nWR_H | U16.11, U18.29 |
| nWR_L | U16.8, U17.29 |
