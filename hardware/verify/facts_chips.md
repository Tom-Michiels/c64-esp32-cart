# Chip facts for worst-case timing simulation

Collected 2026-11-17 from manufacturer datasheets fetched from the web. Every number was read from the named datasheet table; "n.s." = not specified there. Times in ns unless noted.

**Fetch status.** Nexperia (assets.nexperia.com) refused every request (HTTP 403 "Access Denied"), so **all 74-series data is from Texas Instruments** (SN74xxx; CD74HCTxxx where TI has no SN74 part, or as a second source). TI gives no minimum delays for HCT parts or the LVC244A. Alliance, Espressif and SG Micro documents came from the manufacturers' own sites.
Conditions: HCT - VCC as stated, input tr = tf = 6 ns, CL as stated, "85" = -40..85 C column. AHCT - VCC = 5 V +-0.5 V, input tr/tf 3 ns. TI base URL: `https://www.ti.com/lit/ds/symlink/<part>.pdf`.

## 1. 74HCT574 / 74AHCT574 (octal D flip-flop, 3-state)

**SN74HCT574** - https://www.ti.com/lit/ds/symlink/sn74hct574.pdf (SCLS177H, Aug 2024); tables 4.5 Timing Requirements, 4.6 Switching CL = 50 pF, 4.7 Switching CL = 150 pF. Values written `4.5 V / 5.5 V`. Minimum delays n.s.

| Parameter | 50 pF: 25C typ | 50 pF: 25C max | 50 pF: 85 max | 150 pF: 25C typ | 150 pF: 25C max | 150 pF: 85 max |
|---|---|---|---|---|---|---|
| tpd CLK->Q | 30 / 25 | 36 / 32 | 45 / 41 | 40 / 35 | 53 / 47 | 66 / 60 |
| ten OE->Q (tPZH/tPZL) | 26 / 23 | 30 / 27 | 38 / 34 | 34 / 29 | 47 / 39 | 59 / 78 (as printed) |
| tdis OE->Q (tPHZ/tPLZ) | 23 / 22 | 30 / 27 | 38 / 34 | n.s. | n.s. | n.s. |
| tt output transition | 10 / 9 | 12 / 11 | 15 / 14 | 18 / 16 | 42 / 38 | 53 / 48 |

| Requirement (min) | 4.5 V: 25C / 85 | 5.5 V: 25C / 85 |
|---|---|---|
| tsu D before CLK rising | 20 / 25 | 17 / 23 |
| th D after CLK rising | 5 / 5 | 5 / 5 |
| tw CLK high or low | 16 / 20 | 14 / 18 |

- fclock max (MHz), 25C / 85: 30 / 24 at 4.5 V, 33 / 27 at 5.5 V. Output drive (table 4.4, VCC 4.5 V): VOH >= 3.98 (25C) / 3.84 (85) at IOH = -6 mA; VOL <= 0.26 / 0.33 at IOL = 6 mA; VOH >= 4.4, VOL <= 0.1 at +-20 uA. IOZ +-0.5 / +-5 uA. Ci 3 typ, 10 max pF. Abs. max IO +-35 mA.
- Load scaling (derived from the two tables, 4.5 V, 85 max): tpd +21 ns per 100 pF = 0.21 ns/pF (typ 0.10 ns/pF); ten 0.21 ns/pF.
- Second source CD74HCT574 - https://www.ti.com/lit/ds/symlink/cd74hct574.pdf (SCHS183E, tables 5.5, 5.6), 4.5 V, 50 pF, 25C max / 85 max: tpd 33 / 41; tPZx 30 / 38; tPxZ 28 / 35; typ at 5 V, 15 pF: 15, 12, 11. tsu 12 / 15, th 5 / 5, tw 16 / 20. (tsu differs from SN74; use the fitted brand or the larger.)

**SN74AHCT574** - https://www.ti.com/lit/ds/symlink/sn74ahct574.pdf (SCLS245N, Jul 2024); tables 5.6, 5.7. Values written `15 pF / 50 pF`.

| Parameter | 25C typ | 25C max | -40..85 min | -40..85 max | -40..125 max |
|---|---|---|---|---|---|
| tPLH/tPHL CLK->Q | 5.5 / 7 | 8.6 / 10.6 | 1 / 1 | 10 / 12 | 11 / 13 |
| tPZH/tPZL OE->Q | 5 / 6 | 9 / 11 | 1 / 1 | 10.5 / 12.5 | 11.5 / 13.5 |
| tPHZ/tPLZ OE->Q | 5.5 / 7 | 9 / 10.1 | 1 / 1 | 10.5 / 11.5 | 11.5 / 13 |

- Timing requirements as printed in table 5.6 (same in all temperature columns): tw 5.5, tsu 3.5, th 1.5. **Caution:** the rows are worded "LE high / before LE falling / after LE falling" (latch wording; the SN74AHCT573 sheet prints 5 / 3.5 / 1.5). TI's sister flip-flop SN74AHCT374 (SCLS241O, table 5.6) prints tw CLK high or low 6.5, tsu 2.5, th 2.5. Until checked against a Nexperia sheet, simulate with the envelope **tw >= 6.5, tsu >= 3.5, th >= 2.5**.
- Output drive (table 5.5, VCC 4.5 V): VOH >= 3.94 (25C) / 3.8 (85) at -8 mA; VOL <= 0.36 / 0.44 at 8 mA. IOZ +-0.25 / +-2.5 uA. Ci 3 typ / 10 max, Co 3 pF. tsk(o) 1 max. Load scaling (derived, 15 -> 50 pF): +2 ns per 35 pF = 0.06 ns/pF on max delays.

## 2. 74AHCT74 (dual D flip-flop, PRE/CLR)

https://www.ti.com/lit/ds/symlink/sn74ahct74.pdf (SCLS263R, Oct 2023); tables 6.6 Timing Requirements, 6.7 Switching. Values `15 pF / 50 pF`. (Column headers are misprinted "SN54AHCT74" three times; -40..85 and -40..125 values are identical.)

| Parameter | 25C typ | 25C max | -40..85 min | -40..85 max | -40..125 max |
|---|---|---|---|---|---|
| tPLH/tPHL CLK->Q, /Q | 5.8 / 6.3 | 7.8 / 8.8 | 1 / 1 | 9 / 10 | 9 / 10 |
| tPLH/tPHL PRE or CLR->Q, /Q | 7.6 / 8.1 | 10.4 / 11.4 | 1 / 1 | 12 / 13 | 12 / 13 |

- Requirements (min, same in all temperature columns): tsu D before CLK rising 5; th D after CLK rising 0; tsu "PRE or CLR inactive" before CLK rising (recovery) 3.5; removal/hold of PRE, CLR after CLK: n.s.; tw PRE or CLR low 5; tw CLK 5.
- fmax (MHz): 15 pF 100 min / 160 typ at 25C, 80 min at -40..85; 50 pF 80 / 140, 65. Drive: VOH >= 3.8 at -8 mA, VOL <= 0.44 at 8 mA (4.5 V, 85). Ci 2 typ / 10 max pF.

## 3. Gates: 74AHCT00, 74AHCT08, 74AHCT32, 74HCT32

| Part (TI document, table) | Condition | 25C typ | 25C max | min | max over temperature |
|---|---|---|---|---|---|
| SN74AHCT00 tPLH/tPHL (SCLS229L, 6.6) | 15 pF / 50 pF | 5 / 5.5 | 6.9 / 7.9 | 1 / 1 | 8 / 9 (-40..85) |
| SN74AHCT08 tPLH/tPHL (SCLS237P, 6.6) | 15 pF / 50 pF | 5 / 5.5 | 6.9 / 7.9 | 1 / 1 | 8 / 9 (SN74 column) |
| SN74AHCT32 tPLH/tPHL (SCLS248O, 6.6) | 15 pF / 50 pF | 5 / 5.5 | 6.9 / 7.9 | 1 / 1 | 8 / 9 (-40..85); 9 / 10 (-40..125) |
| SN74HCT32 tpd (SCLS064G, 5.5) | 50 pF, 4.5 V / 5.5 V | 15 / 13 | 24 / 22 | n.s. | 30 / 27 (-40..85) |
| CD74HCT32 tpd (SCHS407, 6.5) | 50 pF, 4.5 V | 9 (5 V, 15 pF) | 24 | n.s. | 30 (-40..85); 36 (-55..125) |

Parts: sn74ahct00, sn74ahct08, sn74ahct32, sn74hct32, cd74hct32 at the TI base URL. HCT32 drive: VOH >= 3.84, VOL <= 0.33 at +-4 mA (4.5 V, 85). SN74HCT32 tt (50 pF): 15 / 19 max at 4.5 V. AHCT gates: +-8 mA as in section 1.

## 4. 3-state buffers: 74HCT125, 74HCT126, 74AHCT125, 74AHCT126

**SN74HCT125** - https://www.ti.com/lit/ds/symlink/sn74hct125.pdf (SCLS069G, Oct 2022); table 5.5 (two tables, 50 pF and 150 pF). Values `4.5 V / 5.5 V`. Minimum delays n.s.

| Parameter | 50 pF: 25C typ | 50 pF: 25C max | 50 pF: 85 max | 150 pF: 25C typ | 150 pF: 25C max | 150 pF: 85 max |
|---|---|---|---|---|---|---|
| tpd A->Y | 11 / 10 | 20 / 18 | 25 / 22 | 19 / 16 | 36 / 32 | 46 / 42 |
| ten OE->Y | 18 / 15 | 28 / 25 | 35 / 31 | 25 / 21 | 40 / 35 | 50 / 43 |
| tdis OE->Y | 15 / 13 | 26 / 23 | 33 / 30 | n.s. | n.s. | n.s. |
| tt | 8 / 7 | 15 / 14 | 19 / 17 | 17 / 14 | 42 / 38 | 53 / 48 |

Drive (4.5 V): VOH >= 3.98 / 3.84 at -6 mA, VOL <= 0.26 / 0.33 at 6 mA (25C / 85). Load scaling (derived, 4.5 V, 85 max): tpd 0.21 ns/pF, ten 0.15 ns/pF.

**CD74HCT125 / CD74HCT126** (TI has no SN74HCT126) - https://www.ti.com/lit/ds/symlink/cd74hct125.pdf (SCHS415A, table 5.6), https://www.ti.com/lit/ds/symlink/cd74hct126.pdf (SCHS416, table 6.5). VCC 4.5 V, CL 50 pF; tt max 12 / 15 / 18. Minimum delays n.s.

| Parameter | typ (5 V, 15 pF) | 25C max | -40..85 max | -55..125 max |
|---|---|---|---|---|
| HCT125 tpd A->Y | 10 | 25 | 31 | 38 |
| HCT126 tpd A->Y | 9 | 24 | 30 | 36 |
| HCT125 and HCT126 ten / tdis | 10 / 11 | 25 / 28 | 31 / 35 | 38 / 42 |

**SN74AHCT125 / SN74AHCT126** - https://www.ti.com/lit/ds/symlink/sn74ahct125.pdf (SCLS264R, table 5.5), https://www.ti.com/lit/ds/symlink/sn74ahct126.pdf (SCLS265S, table 5.6). Both print identical numbers. Values `15 pF / 50 pF`.

| Parameter | 25C typ | 25C max | -40..85 min | -40..85 max | '126 -40..125 max |
|---|---|---|---|---|---|
| tPLH/tPHL A->Y | 3.8 / 5.3 | 5.5 / 7.5 | 1 / 1 | 6.5 / 8.5 | 7 / 9.5 |
| tPZH/tPZL OE->Y | 3.6 / 5.1 | 5.1 / 7.1 | 1 / 1 | 6 / 8 | 6.5 / 9 |
| tPHZ/tPLZ OE->Y | 4.6 / 6.1 | 6.8 / 8.8 | 1 / 1 | 8 / 10 | 8.5 / 11 |

## 5. 74HCT273 (octal D flip-flop with clear)

**CD74HCT273** - https://www.ti.com/lit/ds/symlink/cd74hct273.pdf (SCHS174D, Oct 2025); tables 5.5, 5.6; VCC 4.5 V, CL 50 pF. **SN74HCT273** - https://www.ti.com/lit/ds/symlink/sn74hct273.pdf (SCLS068H, Feb 2025); tables 5.5, 5.7; CL 50 pF. Minimum delays n.s.

| Parameter | CD74HCT273: 25C / -40..85 / -55..125 | SN74HCT273 4.5 V: 25C / 85 | SN74HCT273 5.5 V: 25C / 85 |
|---|---|---|---|
| tpd CLK->Q max | 30 / 38 / 45 (typ 12 at 5 V, 15 pF) | 34 / 42 (typ 15) | 29 / 36 (typ 12) |
| tPHL CLR->Q max | 32 / 40 / 48 | 34 / 42 (typ 17) | 29 / 36 (typ 15) |
| tsu D before CLK (min) | 12 / 15 / 18 | 20 / 25 | 17 / 21 |
| th D after CLK (min) | 3 / 3 / 3 | 0 / 0 | 0 / 0 |
| CLR release before CLK (min) | tREM 10 / 13 / 15 | tsu "CLR inactive" 20 / 25 | 17 / 21 |
| tw CLK high or low (min) | 20 / 25 / 30 | 20 / 25 | 18 / 22 |
| tw CLR low (min) | 12 / 15 / 18 | 16 / 20 | 14 / 17 |

In SCLS068H table 5.7 both delay rows are labelled "CLR -> Any" (one tpd, one tPHL); their maxima are identical, so nothing above depends on the label. Output tt max 15 / 19 (25C / 85) in both. Envelope across both TI families at 4.5 V, -40..85: tsu 25, th 3, CLR recovery 25, tpd 42. Drive: VOH >= 3.84, VOL <= 0.33 at +-4 mA.

## 6. 74LVC574A, 74LVC573A, 74LVC244A at VCC = 3.3 V +-0.3 V

Load for all three (parameter-measurement table): CL = 50 pF, RL = 500 ohm, input tr/tf <= 2.5 ns, VM = 1.5 V.
SN74LVC574A - https://www.ti.com/lit/ds/symlink/sn74lvc574a.pdf (SCAS301R, Mar 2005; timing and switching tables). SN74LVC573A - https://www.ti.com/lit/ds/symlink/sn74lvc573a.pdf (SCAS300S, May 2014; tables 7.7, 7.9; only a -40..85 column). SN74LVC244A - https://www.ti.com/lit/ds/symlink/sn74lvc244a.pdf (SCAS414AG, Jun 2026; table 5.6).

| Parameter | 25C min / typ / max | -40..85 min / max | -40..125 min / max |
|---|---|---|---|
| '574A tpd CLK->Q | 2.2 / 4.6 / 6.8 | 2.2 / 7.0 | 2.2 / 7.0 |
| '574A ten OE->Q | 1.5 / 4.4 / 7.3 | 1.5 / 7.5 | 1.5 / 7.5 |
| '574A tdis OE->Q | 1.7 / 3.9 / 6.2 | 1.7 / 6.4 | 1.7 / 6.6 |
| '574A tsu D->CLK / th / tw CLK (min) | 2 / 1.5 / 3.3 | 2 / 1.5 / 3.3 | 2 / 1.5 / 3.3 |
| '573A tpd D->Q; tpd LE->Q | n.s. | 1.5 / 6.9; 2 / 7.7 | n.s. |
| '573A ten OE->Q; tdis OE->Q | n.s. | 1.5 / 7.5; 1.6 / 6.5 | n.s. |
| '573A tsu D before LE falling / th / tw LE high (min) | n.s. | 2 / 1.5 / 3.3 | n.s. |
| '244A tpd A->Y | n.s. / 3.9 / 5.7 | n.s. / 5.9 | n.s. / 7.2 |
| '244A ten OE->Y | n.s. / 4.5 / 7.4 | n.s. / 7.6 | n.s. / 9.4 |
| '244A tdis OE->Y | n.s. / 3.8 / 6.3 | n.s. / 6.5 | n.s. / 8 |

| Electrical item | Value (all three unless noted) |
|---|---|
| VIH min / VIL max (VCC 2.7-3.6 V) | 2.0 V / 0.8 V |
| Input voltage, recommended | 0 .. 5.5 V at any VCC 1.65-3.6 V -> **inputs are 5 V tolerant** |
| Input voltage, absolute max | -0.5 .. 6.5 V; IIK -50 mA for VI < 0 only (no clamp diode to VCC; '244A sect. 7.3.4 "negative clamping diodes only") |
| Output voltage | high-Z or power-off: abs. max 6.5 V, recommended 0 .. 5.5 V in 3-state ('574A, '573A); when driving: abs. max VCC + 0.5 V |
| Ioff (VCC = 0, VI or VO = 5.5 V) | +-10 uA max (-40..85); 25C: '574A +-4, '244A +-1 uA -> **power-off protected** |
| II (VI up to 5.5 V, VCC 3.6 V); IOZ (VO 0..5.5 V) | +-5 uA max; +-10 uA max (-40..85) |
| Output drive at VCC 3.0 V | VOH >= 2.4 V at -12 mA, >= 2.2 V at -24 mA; VOL <= 0.55 V at 24 mA (VOL <= 0.4 V at 12 mA, 2.7 V). Abs. max +-50 mA per output, +-100 mA through VCC/GND |
| Input edge-rate limit | 6 ns/V max ('574A, '573A); '244A rev AG table: n.s. |
| Ci / Co; tsk(o) | 4 pF / 5.5 pF typ; 1 ns max |

TI text ('573A sect. 9.1, '244A sect. 7.3.2): the Ioff circuitry disables the outputs when VCC = 0, so no current flows back through the device. Caveat ('574A, '244A): to hold high-Z during power up/down, tie OE to VCC through a pull-up.

## 7. Input characteristics across domains: HCT versus AHCT

Sources: Absolute Maximum Ratings, Recommended Operating Conditions and "Clamp Diode Structure" sections of the TI sheets listed in sections 1-5.

| Item | 74HCT (SN74HCT574/125/32/273, CD74HCT125/126/32/273) | 74AHCT (SN74AHCT574/74/00/08/32/125/126) |
|---|---|---|
| VIH min / VIL max (4.5-5.5 V) | 2.0 V / 0.8 V | 2.0 V / 0.8 V |
| Recommended input voltage | 0 .. VCC | 0 .. 5.5 V, independent of VCC |
| Abs. max input voltage | no VI row; limited by the clamp current | -0.5 .. 7 V |
| IIK clamp-current rating | +-20 mA, for VI < 0 **or VI > VCC** (CD74: VI > VCC + 0.5 V) | -20 mA, for VI < 0 only |
| Clamp diode from input to VCC | **yes** - "inputs and outputs ... have both positive and negative clamping diodes" (CD74HCT125 7.3.3, CD74HCT126/32 8.3.3, CD74HCT273 7.3.4) | **no** - "inputs ... have negative clamping diodes only" (SN74AHCT00 8.3.3, SN74AHCT74 8.3.3) |
| Input leakage II | +-1 uA max at VCC 5.5 V, VI = VCC or 0 | +-1 uA max, VI = 5.5 V or GND, specified for **VCC = 0 V to 5.5 V** |
| Drive an input while VCC = 0 V? | Outside recommended range: the diode conducts into the VCC rail and back-feeds it. Tolerated only if the current is limited to <= 20 mA (footnote: voltage ratings may be exceeded if clamp-current ratings are observed) | Yes: up to 5.5 V at VCC = 0 V, <= 1 uA |
| Outputs | diodes to VCC and GND, IOK +-20 mA | same; VO abs. max VCC + 0.5 V; "outputs should not be pulled above VCC"; no Ioff specified |
| Max input rise/fall | 500 ns at 4.5 V, 400 ns at 5.5 V (CD74HCT126 6.2); SN74HCT574/125/32 print 500 ns; SN74HCT273 prints "500 ns/V" | 20 ns/V |

## 8. Alliance SRAM: AS6C4008-55 (512K x 8) and AS6C62256-55 (32K x 8)

AS6C4008 - https://www.alliancememory.com/wp-content/uploads/AS6C4008.pdf (v1.4, Aug 2009). AS6C62256 - https://www.alliancememory.com/wp-content/uploads/AS6C62256-23-March-2016-rev1.2.pdf (rev 1.2). Table "AC Electrical Characteristics (1) Read Cycle, (2) Write Cycle" in each. **The -55 numbers are identical for both parts.** Conditions: VCC 2.7-5.5 V, TA -40..85 C (I grade), input levels 0.2 V .. VCC-0.2 V, tr/tf 3 ns, reference 1.5 V; output load AS6C4008 30 pF + 1 TTL, AS6C62256 50 pF + 1 TTL. No typical AC values are given.

| Read cycle | min | max | | Write cycle | min | max |
|---|---|---|---|---|---|---|
| tRC read cycle | 55 | - | | tWC write cycle | 55 | - |
| tAA address access | - | 55 | | tAW address valid to end of write | 50 | - |
| tACE chip-enable access | - | 55 | | tCW chip enable to end of write | 50 | - |
| tOE output-enable access | - | 30 | | tAS address set-up to start of write | 0 | - |
| tCLZ CE# low to output low-Z | 10 | - | | tWP write pulse width | 45 | - |
| tOLZ OE# low to output low-Z | 5 | - | | tWR write recovery (address hold after end of write) | 0 | - |
| tCHZ CE# high to high-Z | - | 20 | | tDW data valid to end of write | 25 | - |
| tOHZ OE# high to high-Z | - | 20 | | tDH data hold after end of write | 0 | - |
| tOH output hold from address change | 10 | - | | tOW output active after end of write | 5 | - |
| | | | | tWHZ WE# low to output high-Z | - | 20 |

- One table serves both write waveforms. WRITE CYCLE 1 (WE# controlled): tAS up to WE# falling, tWP = WE# low time, tWR / tDW / tDH referenced to WE# rising. WRITE CYCLE 2 (CE# controlled): tAS up to CE# falling, tCW = CE# low time, tWR / tDW / tDH referenced to CE# rising. tCLZ, tOLZ, tCHZ, tOHZ, tOW, tWHZ: CL = 5 pF, +-500 mV from steady state, characterised but not production tested.
- Write notes (both sheets): **"WE#, CE# must be high during all address transitions."** A write occurs during the overlap of CE# low and WE# low. With OE# low in a WE#-controlled write, tWP must be greater than tWHZ + tDW (20 + 25 = 45 ns). If CE# falls together with or after WE#, the outputs stay high-Z. While the I/O pins are in the output state, input signals must not be applied.
- Read notes: address must be valid before or coincident with CE# low, otherwise tAA limits; tCHZ < tCLZ and tOHZ < tOLZ at any given temperature and voltage.
- DC: AS6C4008 VIH min 2.4 V (VCC 4.5-5.5 V) / 2.2 V (2.7-4.5 V), VIL max 0.8 V / 0.6 V, VIH max VCC + 0.3 V. AS6C62256 VIH min 2.4 V, VIL max 0.6 V, VIH max VCC + 0.5 V. **VIH 2.4 V is above the 2.0 V TTL level.** VOH >= 2.4 V at -1 mA, VOL <= 0.4 V at 2 mA. CIN 6 pF, CI/O 8 pF max. ICC max 60 mA (4008) / 45 mA (62256). Abs. max terminal voltage -0.5 .. 6.5 V (4008) / 7.0 V (62256).

## 9. ESP32-S3 and ESP32-S3-WROOM-1

Chip: https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf (v2.2). Module: https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf (v1.8).

**Power-up glitches (chip Table 2-2).** Typical duration 60 us each.

| Pins | Glitch |
|---|---|
| GPIO1 .. GPIO14, GPIO15 (XTAL_32K_P), GPIO16 (XTAL_32K_N), GPIO17 | low-level (pin drives low) |
| GPIO18 | low-level, and high-level (pin drives high) |
| GPIO19 | low-level, and two high-level glitches; glitches plus delay span 3.2 ms |
| GPIO20 | pull-down glitch (weak pull-down), and two high-level glitches; span 2 ms |
| GPIO0, GPIO21, GPIO26 .. GPIO48 | not listed |

**Strapping pins (chip Tables 3-1 to 3-5).** Latched at chip reset; set-up 0 ms, hold >= 3 ms after CHIP_PU goes high.

| Pin | Internal default | Function and required level |
|---|---|---|
| GPIO0 | weak pull-up (1) | boot mode: 1 = SPI boot (normal); 0 together with GPIO46 = 0 = joint download boot |
| GPIO46 | weak pull-down (0) | must be 0 for download boot; any value for SPI boot; also ROM message printing |
| GPIO45 | weak pull-down (0) | VDD_SPI: 0 = 3.3 V, 1 = 1.8 V (while EFUSE_VDD_SPI_FORCE = 0) -> keep low on 3.3 V modules |
| GPIO3 | floating, no internal pull | JTAG source; ignored unless EFUSE_STRAP_JTAG_SEL = 1 (default eFuses: ignored) |

**Pin state at reset / after reset (chip Table 2-1).** IE = input enabled, WPU / WPD = weak pull-up / pull-down (45 kohm typ). "-" = nothing listed (no input enable, no pull).

| Pins | At reset | After reset |
|---|---|---|
| GPIO0; GPIO43 (U0TXD), GPIO44 (U0RXD); GPIO26 .. 32 (flash/PSRAM bus, not on module pins) | WPU, IE | WPU, IE |
| GPIO45, GPIO46 | WPD, IE | WPD, IE |
| GPIO1, 2, 3; GPIO47, 48 | IE | IE |
| GPIO4 .. 8; GPIO15, 16; GPIO19; GPIO21 | - | - (GPIO19: USB function by default) |
| GPIO20 | USB_PU (USB D+ pull-up) | USB_PU |
| GPIO9 .. 14; 17, 18; 33 .. 38; 40, 41, 42 | - | IE |
| GPIO39 (MTCK) | - | IE; plus WPU if EFUSE_DIS_PAD_JTAG = 0 (default) |

**Electrical (chip Tables 5-1, 5-2, 5-4, 5-7; module Tables 6-3, 6-4; 3.3 V, 25 C).**

| Item | Value |
|---|---|
| Max input voltage on a GPIO | VIH max = VDD + 0.3 V (3.6 V at 3.3 V); VIL min -0.3 V. No separate abs. max for IO pins (power pins: 3.6 V). Not 5 V tolerant; clamp-current rating n.s. |
| VIH min / VIL max | 0.75 x VDD (2.475 V at 3.3 V) / 0.25 x VDD (0.825 V) |
| VOH min / VOL max (high-impedance load); pin capacitance; leakage | 0.8 x VDD / 0.1 x VDD; 2 pF typ; 50 nA max |
| Output drive | IOH 40 mA typ (VOH >= 2.64 V), IOL 28 mA typ (VOL = 0.495 V), both at PAD_DRIVER = 3; min/max n.s. Default strength 20 mA; GPIO17/18 10 mA; GPIO19/20 40 mA. Cumulative IO current abs. max 1500 mA |
| Supply; Wi-Fi RX current | 3.0 / 3.3 / 3.6 V, source must deliver >= 0.5 A; RX: chip 88 (HT20) / 91 (HT40) mA, module 95 / 97 mA |
| Wi-Fi TX current, peak, 100 % duty | chip: 340 mA (11b 1 Mbps, 21 dBm), 291 (11g), 283 (HT20), 286 (HT40). Module: **355 mA** (11b, 20.5 dBm), 297, 286, 285. Typical/average: n.s. |

**Octal PSRAM pins (N4R8, N8R8, N16R8).** Module Table 3-1 note b: IO35, IO36, IO37 are connected to the Octal SPI PSRAM and are not available for other uses. Chip Table 2-14: octal mode uses GPIO33-36 as DQ4-DQ7 and GPIO37 as DQS/DM (GPIO33/34 are not brought out on the module), plus GPIO26-32 for CS/CLK/DQ0-3. R8 modules: ambient -40..65 C. Module EN must not float.

## 10. ESP32-S3-DevKitC-1 (v1.1)

Schematic: https://dl.espressif.com/dl/schematics/SCH_ESP32-S3-DevKitC-1_V1.1_20221130.pdf. User guide: https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html. Regulator datasheet: https://www.sg-micro.com/product/SGM2212 (SGM2212 Rev A.2, Jul 2023, "Electrical Characteristics").

| Item | Finding |
|---|---|
| 3.3 V regulator | U2 = SGM2212-3.3XKC3G/TR (SOT-223, 800 mA LDO); VIN = VCC_5V, VOUT = VCC_3V3; 10 uF + 0.1 uF on each side |
| Dropout, fixed 3.3 V version (typ 25C / max 25C / max Tj -40..125 C) | 100 mA: 50 / 60 / 80 mV; 500 mA: 240 / 280 / 380 mV; 800 mA: 390 / 450 / 610 mV (VOUT fallen to 95 % of nominal) |
| Regulator limits | current limit 810 mA min, 1100 mA typ; short-circuit 360 mA typ; VIN 2.7-20 V |
| Between USB 5 V and the "5V" pin | one Schottky per connector: D1 (USB-UART port VBUS) and D7 (ESP USB port VBUSB), both 1N5819HW-7-F, anode on VBUS, cathode on VCC_5V. Header J1 pin 21 ("5V") is wired directly to VCC_5V, i.e. after the diodes and at the LDO input; nothing else in between |
| "3V3" pins | J1 pins 1 and 2 = ESP_3V3, joined to VCC_3V3 (LDO output) by R24 = 0 ohm |
| Current available at the 3V3 pin | n.s. in user guide and schematic. Bound from the parts: 800 mA LDO (810 mA min limit) minus module (up to 355 mA peak TX), CP2102N and LEDs |
| Other | RGB LED on GPIO38 (v1.1); GPIO35/36/37 not usable on octal-memory boards |

## Not found / caveats

- Nexperia datasheets (all 74-series parts): could not be fetched (HTTP 403). All logic data is TI; Nexperia limits may differ.
- Minimum propagation/enable/disable delays for TI HCT parts (HCT574, HCT32, HCT125, HCT126, HCT273) and for SN74LVC244A rev AG: not specified. AHCT minimum is 1 ns in every table.
- 74HCT126: no TI SN74HCT126 exists; CD74HCT126 used. tdis at 150 pF (HCT574, HCT125): not specified.
- SN74AHCT574 set-up/hold/pulse-width table uses latch (LE) wording; see the envelope in section 1. SN74AHCT74: no removal/hold time for PRE/CLR, only the 3.5 ns "inactive" set-up.
- Printing faults copied as printed: SN74HCT273 rev H delay-row labels and "500 ns/V"; SN74HCT574 150 pF ten at 5.5 V (78 ns, larger than at 4.5 V).
- SRAM: no typical AC values, and no separate CE-controlled write numbers (one table for both waveforms). No datasheet states a ns/pF figure; the load slopes are derived from the two tabulated loads.
- ESP32-S3: no absolute-maximum IO-pin voltage or clamp current, no min/max IOH/IOL, no typical Wi-Fi TX current. DevKitC-1: no stated 3V3-pin current budget; 1N5819HW forward voltage not looked up; user guide calls the three supply options (USB, 5V pin, 3V3 pin) mutually exclusive.
