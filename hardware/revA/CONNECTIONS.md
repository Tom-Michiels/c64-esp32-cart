# Connections

Generated from `netlist.py` by `gen_docs.py`: this is the schematic in table form.
Net names starting with `n` are active low. `S_` nets are 3.3 V copies for the ESP32.

## Parts

| Qty | References | Value | Package | Buy |
|---|---|---|---|---|
| 1 | A1 | ESP32-S3-DevKitC-1 | 2 x 1x22 pin socket, 2.54 mm | ESP32-S3-DevKitC-1-N16R8 (or pin-compatible 44-pin clone) plus two 1x22 female sockets |
| 10 | C1 C2 C3 C4 C5 C6 C7 C8 C9 C10 | 100n | 0805 | 100 nF 16 V or more, X7R |
| 3 | C11 C12 C13 | 10u | 1206 | 10 uF 10 V or more, X5R/X7R |
| 1 | CN1 | C64 expansion port | PCB edge | no part: gold fingers on the board |
| 1 | D1 | SS14 | SMA (DO-214AC) | SS14 Schottky 1 A 40 V |
| 1 | D2 | LED | 0805 | any colour |
| 1 | J4 | SD module | 1x6 pin header, 2.54 mm | optional: header for a microSD breakout |
| 1 | J5 | Debug | 1x8 pin header, 2.54 mm | optional: logic analyser header |
| 1 | JP1 | SD power | solder jumper | no part: bridge with solder if the SD header is used |
| 8 | R1 R2 R3 R4 R5 R6 R7 R8 | 220R | 0805 | 220 ohm 1% or 5% |
| 1 | R9 | 4k7 | 0805 | 4.7 kohm |
| 1 | R10 | 1k | 0805 | 1 kohm |
| 1 | RN1 | 10k x8 | SIP-9, 2.54 mm | bussed resistor network, 8 x 10 kohm, pin 1 common |
| 2 | RN2 RN3 | 10k x4 | SIP-5, 2.54 mm | bussed resistor network, 4 x 10 kohm, pin 1 common |
| 3 | U1 U2 U3 | 74HCT574 | SOIC-20 wide (7.5 mm) | 74HCT574D (Nexperia), SN74HCT574DW (TI) |
| 2 | U4 U5 | 74AHCT74 | SOIC-14 (3.9 mm) | 74AHCT74D (Nexperia), SN74AHCT74D (TI) |
| 2 | U6 U7 | 74AHCT00 | SOIC-14 (3.9 mm) | 74AHCT00D (Nexperia), SN74AHCT00D (TI) |
| 1 | U8 | 74HCT125 | SOIC-14 (3.9 mm) | 74HCT125D (Nexperia), SN74HCT125D (TI) |
| 1 | U9 | 74LVC244A | SOIC-20 wide (7.5 mm) | 74LVC244AD (Nexperia), SN74LVC244ADW (TI) |
| 1 | U10 | 74LVC574A | SOIC-20 wide (7.5 mm) | 74LVC574AD (Nexperia), SN74LVC574ADW (TI) |

## ESP32-S3 pins

| Header pin | ESP32 pin | Net | Direction |
|---|---|---|---|
| J1-1 | 3V3 | +3V3 | power |
| J1-2 | 3V3 | +3V3 | power |
| J1-3 | RST | - | not connected |
| J1-4 | IO4 | MD7 | out (in while reading U10) |
| J1-5 | IO5 | MD6 | out (in while reading U10) |
| J1-6 | IO6 | MD5 | out (in while reading U10) |
| J1-7 | IO7 | MD4 | out (in while reading U10) |
| J1-8 | IO15 | S_PHI2 | in |
| J1-9 | IO16 | S_VALID | in |
| J1-10 | IO17 | S_GRANT | in |
| J1-11 | IO18 | S_BA | in |
| J1-12 | IO8 | MD3 | out (in while reading U10) |
| J1-13 | IO3 | S_RESET | in |
| J1-14 | IO46 | S_RUN | in |
| J1-15 | IO9 | MD2 | out (in while reading U10) |
| J1-16 | IO10 | MD1 | out (in while reading U10) |
| J1-17 | IO11 | MD0 | out (in while reading U10) |
| J1-18 | IO12 | STB_LO | out |
| J1-19 | IO13 | STB_HI | out |
| J1-20 | IO14 | STB_D | out |
| J1-21 | 5V | VDEV | power |
| J1-22 | GND | GND | power |
| J3-1 | GND | GND | power |
| J3-2 | TX | - | not connected |
| J3-3 | RX | - | not connected |
| J3-4 | IO1 | KEEP | out |
| J3-5 | IO2 | IN_OE_N | out |
| J3-6 | IO42 | RST_OUT_N | out |
| J3-7 | IO41 | NMI_OUT_N | out |
| J3-8 | IO40 | SD_CS | out |
| J3-9 | IO39 | SD_SCK | out |
| J3-10 | IO38 | - | not connected |
| J3-11 | IO37 | - | not connected |
| J3-12 | IO36 | - | not connected |
| J3-13 | IO35 | - | not connected |
| J3-14 | IO0 | - | not connected |
| J3-15 | IO45 | - | not connected |
| J3-16 | IO48 | - | not connected |
| J3-17 | IO47 | SD_MOSI | out |
| J3-18 | IO21 | SD_MISO | in |
| J3-19 | IO20 | - | not connected |
| J3-20 | IO19 | - | not connected |
| J3-21 | GND | GND | power |
| J3-22 | GND | GND | power |

## C64 expansion port

| Finger | Net | | Finger | Net |
|---|---|---|---|---|
| 1 | GND | | A | GND |
| 2 | +5V | | B | - |
| 3 | +5V | | C | nRESET |
| 4 | - | | D | nNMI |
| 5 | RW | | E | PHI2 |
| 6 | - | | F | A15 |
| 7 | nIO1 | | H | A14 |
| 8 | - | | J | A13 |
| 9 | - | | K | A12 |
| 10 | - | | L | A11 |
| 11 | - | | M | A10 |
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

### U1  74HCT574 - Address low byte onto A0-A7

| Pin | Net |
|---|---|
| 1 | nAEN |
| 2 | MD0 |
| 3 | MD1 |
| 4 | MD2 |
| 5 | MD3 |
| 6 | MD4 |
| 7 | MD5 |
| 8 | MD6 |
| 9 | MD7 |
| 10 | GND |
| 11 | STB_LO |
| 12 | A7 |
| 13 | A6 |
| 14 | A5 |
| 15 | A4 |
| 16 | A3 |
| 17 | A2 |
| 18 | A1 |
| 19 | A0 |
| 20 | +5V |

### U2  74HCT574 - Address high byte onto A8-A15

| Pin | Net |
|---|---|
| 1 | nAEN |
| 2 | MD0 |
| 3 | MD1 |
| 4 | MD2 |
| 5 | MD3 |
| 6 | MD4 |
| 7 | MD5 |
| 8 | MD6 |
| 9 | MD7 |
| 10 | GND |
| 11 | STB_HI |
| 12 | A15 |
| 13 | A14 |
| 14 | A13 |
| 15 | A12 |
| 16 | A11 |
| 17 | A10 |
| 18 | A9 |
| 19 | A8 |
| 20 | +5V |

### U3  74HCT574 - Write data onto D0-D7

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

### U4  74AHCT74 - Flip-flops: GRANT, RUN

| Pin | Net |
|---|---|
| 1 | +5V |
| 2 | Y |
| 3 | nPHI2 |
| 4 | nRESET |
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

### U5  74AHCT74 - Flip-flops: VALID, BAS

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

### U6  74AHCT00 - NAND gates: clock inverter, grant logic, write enable

| Pin | Net |
|---|---|
| 1 | PHI2 |
| 2 | PHI2 |
| 3 | nPHI2 |
| 4 | nIO1 |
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

### U7  74AHCT00 - NAND gates: address enable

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

### U8  74HCT125 - Open-drain drivers: R/W, /DMA, /RESET, /NMI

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
| 11 | nNMI |
| 12 | GND |
| 13 | NMI_OUT_N |
| 14 | +5V |

### U9  74LVC244A - 5 V status signals down to 3.3 V for the ESP32

| Pin | Net |
|---|---|
| 1 | GND |
| 2 | PHI2 |
| 3 | not connected |
| 4 | VALID |
| 5 | not connected |
| 6 | GRANT |
| 7 | S_RUN |
| 8 | BA |
| 9 | S_RESET |
| 10 | GND |
| 11 | nRESET |
| 12 | S_BA |
| 13 | RUN |
| 14 | S_GRANT |
| 15 | GND |
| 16 | S_VALID |
| 17 | GND |
| 18 | S_PHI2 |
| 19 | GND |
| 20 | +3V3 |

### U10  74LVC574A - C64 data bus to the ESP32 (3.3 V)

| Pin | Net |
|---|---|
| 1 | IN_OE_N |
| 2 | D7 |
| 3 | D6 |
| 4 | D5 |
| 5 | D4 |
| 6 | D3 |
| 7 | D2 |
| 8 | D1 |
| 9 | D0 |
| 10 | GND |
| 11 | nIO1 |
| 12 | LQ0 |
| 13 | LQ1 |
| 14 | LQ2 |
| 15 | LQ3 |
| 16 | LQ4 |
| 17 | LQ5 |
| 18 | LQ6 |
| 19 | LQ7 |
| 20 | +3V3 |

## Other parts

| Ref | Value | Pins | Purpose |
|---|---|---|---|
| C1 | 100n | 1=+5V, 2=GND | Decoupling for U1 |
| C2 | 100n | 1=+5V, 2=GND | Decoupling for U2 |
| C3 | 100n | 1=+5V, 2=GND | Decoupling for U3 |
| C4 | 100n | 1=+5V, 2=GND | Decoupling for U4 |
| C5 | 100n | 1=+5V, 2=GND | Decoupling for U5 |
| C6 | 100n | 1=+5V, 2=GND | Decoupling for U6 |
| C7 | 100n | 1=+5V, 2=GND | Decoupling for U7 |
| C8 | 100n | 1=+5V, 2=GND | Decoupling for U8 |
| C9 | 100n | 1=+3V3, 2=GND | Decoupling for U9 |
| C10 | 100n | 1=+3V3, 2=GND | Decoupling for U10 |
| C11 | 10u | 1=+5V, 2=GND | Bulk, C64 5 V |
| C12 | 10u | 1=+3V3, 2=GND | Bulk, 3.3 V |
| C13 | 10u | 1=VDEV, 2=GND | Bulk, dev board 5 V |
| D1 | SS14 | 1=VDEV, 2=+5V | Schottky: C64 5 V feeds the dev board, never the other way |
| D2 | LED | 1=GND, 2=LED_A | Power LED (C64 5 V present) |
| J4 | SD module | 1=GND, 2=SD_VCC, 3=SD_MISO, 4=SD_MOSI, 5=SD_SCK, 6=SD_CS | Optional microSD breakout: GND VCC MISO MOSI SCK CS |
| J5 | Debug | 1=GND, 2=PHI2, 3=GRANT, 4=AEN, 5=nWEN, 6=VALID, 7=RUN, 8=STB_D | Logic analyser header |
| JP1 | SD power | 1=+3V3, 2=SD_VCC, 3=+5V | Solder bridge: SD module on 3.3 V (1-2) or 5 V (2-3) |
| R1 | 220R | 1=LQ7, 2=MD7 | Series resistor, input latch to MD bus |
| R2 | 220R | 1=LQ6, 2=MD6 | Series resistor, input latch to MD bus |
| R3 | 220R | 1=LQ5, 2=MD5 | Series resistor, input latch to MD bus |
| R4 | 220R | 1=LQ4, 2=MD4 | Series resistor, input latch to MD bus |
| R5 | 220R | 1=LQ3, 2=MD3 | Series resistor, input latch to MD bus |
| R6 | 220R | 1=LQ2, 2=MD2 | Series resistor, input latch to MD bus |
| R7 | 220R | 1=LQ1, 2=MD1 | Series resistor, input latch to MD bus |
| R8 | 220R | 1=LQ0, 2=MD0 | Series resistor, input latch to MD bus |
| R9 | 4k7 | 1=+5V, 2=RW | R/W pull-up |
| R10 | 1k | 1=+5V, 2=LED_A | Power LED resistor |
| RN1 | 10k x8 | 1=GND, 2=MD7, 3=MD6, 4=MD5, 5=MD4, 6=MD3, 7=MD2, 8=MD1, 9=MD0 | MD bus pull-downs |
| RN2 | 10k x4 | 1=GND, 2=STB_LO, 3=STB_HI, 4=STB_D, 5=KEEP | Strobe and KEEP pull-downs |
| RN3 | 10k x4 | 1=+3V3, 2=RST_OUT_N, 3=NMI_OUT_N, 4=IN_OE_N, 5=SD_CS | Pull-ups to 3.3 V |

## Nets

| Net | Connected pins |
|---|---|
| +3V3 | U10.20, U9.20, A1.J1_1, A1.J1_2, RN3.1, C9.1, C10.1, C12.1, JP1.1 |
| +5V | CN1.2, CN1.3, U1.20, U2.20, U3.20, U4.1, U4.10, U4.14, U5.4, U5.13, U5.10, U5.14, U6.14, U7.14, U8.14, R9.1, R10.1, D1.2, C1.1, C2.1, C3.1, C4.1, C5.1, C6.1, C7.1, C8.1, C11.1, JP1.3 |
| A0 | CN1.Y, U1.19 |
| A1 | CN1.X, U1.18 |
| A10 | CN1.M, U2.17 |
| A11 | CN1.L, U2.16 |
| A12 | CN1.K, U2.15 |
| A13 | CN1.J, U2.14 |
| A14 | CN1.H, U2.13 |
| A15 | CN1.F, U2.12 |
| A2 | CN1.W, U1.17 |
| A3 | CN1.V, U1.16 |
| A4 | CN1.U, U1.15 |
| A5 | CN1.T, U1.14 |
| A6 | CN1.S, U1.13 |
| A7 | CN1.R, U1.12 |
| A8 | CN1.P, U2.19 |
| A9 | CN1.N, U2.18 |
| AEN | U4.11, U6.12, U7.11, J5.4 |
| BA | CN1.12, U5.12, U9.8 |
| BAS | U5.9, U7.2 |
| D0 | CN1.21, U3.19, U10.9 |
| D1 | CN1.20, U3.18, U10.8 |
| D2 | CN1.19, U3.17, U10.7 |
| D3 | CN1.18, U3.16, U10.6 |
| D4 | CN1.17, U3.15, U10.5 |
| D5 | CN1.16, U3.14, U10.4 |
| D6 | CN1.15, U3.13, U10.3 |
| D7 | CN1.14, U3.12, U10.2 |
| GB | U7.6, U7.9 |
| GND | CN1.1, CN1.22, CN1.A, CN1.Z, U1.10, U2.10, U3.10, U10.10, U4.7, U5.7, U6.7, U7.7, U8.2, U8.5, U8.9, U8.12, U8.7, U9.1, U9.19, U9.10, U9.15, U9.17, A1.J1_22, A1.J3_1, A1.J3_21, A1.J3_22, D2.1, RN1.1, RN2.1, C1.2, C2.2, C3.2, C4.2, C5.2, C6.2, C7.2, C8.2, C9.2, C10.2, C11.2, C12.2, C13.2, J4.1, J5.1 |
| GRANT | U4.6, U7.1, U9.6, J5.3 |
| IN_OE_N | U10.1, A1.J3_5, RN3.4 |
| KEEP | U5.2, U6.10, A1.J3_4, RN2.5 |
| LED_A | R10.2, D2.2 |
| LQ0 | U10.12, R8.1 |
| LQ1 | U10.13, R7.1 |
| LQ2 | U10.14, R6.1 |
| LQ3 | U10.15, R5.1 |
| LQ4 | U10.16, R4.1 |
| LQ5 | U10.17, R3.1 |
| LQ6 | U10.18, R2.1 |
| LQ7 | U10.19, R1.1 |
| MD0 | U1.2, U2.2, U3.2, A1.J1_17, R8.2, RN1.9 |
| MD1 | U1.3, U2.3, U3.3, A1.J1_16, R7.2, RN1.8 |
| MD2 | U1.4, U2.4, U3.4, A1.J1_15, R6.2, RN1.7 |
| MD3 | U1.5, U2.5, U3.5, A1.J1_12, R5.2, RN1.6 |
| MD4 | U1.6, U2.6, U3.6, A1.J1_7, R4.2, RN1.5 |
| MD5 | U1.7, U2.7, U3.7, A1.J1_6, R3.2, RN1.4 |
| MD6 | U1.8, U2.8, U3.8, A1.J1_5, R2.2, RN1.3 |
| MD7 | U1.9, U2.9, U3.9, A1.J1_4, R1.2, RN1.2 |
| NMI_OUT_N | U8.13, A1.J3_7, RN3.3 |
| PHI2 | CN1.E, U4.13, U6.1, U6.2, U7.10, U9.2, J5.2 |
| RST_OUT_N | U8.10, A1.J3_6, RN3.2 |
| RUN | U4.9, U6.13, U9.13, J5.7 |
| RW | CN1.5, U8.3, R9.2 |
| SD_CS | A1.J3_8, RN3.5, J4.6 |
| SD_MISO | A1.J3_18, J4.3 |
| SD_MOSI | A1.J3_17, J4.4 |
| SD_SCK | A1.J3_9, J4.5 |
| SD_VCC | J4.2, JP1.2 |
| STB_D | U3.11, U5.3, A1.J1_20, RN2.4, J5.8 |
| STB_HI | U2.11, A1.J1_19, RN2.3 |
| STB_LO | U1.11, A1.J1_18, RN2.2 |
| S_BA | U9.12, A1.J1_11 |
| S_GRANT | U9.14, A1.J1_10 |
| S_PHI2 | U9.18, A1.J1_8 |
| S_RESET | U9.9, A1.J1_13 |
| S_RUN | U9.7, A1.J1_14 |
| S_VALID | U9.16, A1.J1_9 |
| VALID | U4.12, U5.5, U9.4, J5.6 |
| VDEV | A1.J1_21, D1.1, C13.1 |
| X | U6.6, U6.9 |
| Y | U4.2, U6.8 |
| nAEN | U1.1, U2.1, U7.8, U7.12, U7.13 |
| nDMA | CN1.13, U8.6 |
| nGB | U7.3, U7.4, U7.5 |
| nGRANT | U4.5, U6.5, U8.4 |
| nIO1 | CN1.7, U10.11, U6.4 |
| nNMI | CN1.D, U8.11 |
| nPHI2 | U4.3, U5.11, U6.3 |
| nRESET | CN1.C, U4.4, U8.8, U9.11 |
| nWEN | U3.1, U5.1, U6.11, U8.1, J5.5 |
