# C64 (PAL, 6510 + 6569) expansion-port bus facts

Collected 2026-11-17 from fetched sources only. Labels: **P** = PRIMARY (datasheet / Commodore schematic / Commodore manual),
**D** = DERIVED (computation shown), **C** = COMMUNITY (measurement or third-party design, author named).
Edge names: PHI0 = VIC pin 17 / CPU pin 1; PHI2 = CPU pin 39 = port pin E. "↑/↓" = rising/falling. All times ns.
L = lag PHI0→PHI2 (see A). No 6569 datasheet was found: all VIC numbers are the **6567** spec sheet (dot clock 8.182 MHz).

## Sources
| Tag | Source |
|---|---|
| 6510 | MOS 6510 datasheet scan, pp. 3-7: https://www.zimmers.net/anonftp/pub/cbm/documents/chipdata/6510.zip |
| 6567 | Commodore spec 318014 "6567 Video Controller", sheets 14-21: https://www.zimmers.net/anonftp/pub/cbm/documents/chipdata/6567_vicII_preliminary.pdf (same scan in 6567.zip) |
| 6526 / 6581 | MOS datasheets: .../chipdata/6526.zip (p.4-5), .../chipdata/6581.zip (p.9) |
| SCH407 | C64 schematic 251138 rev B (board 250407): https://www.zimmers.net/anonftp/pub/cbm/schematics/computers/c64/251138-1of2-left.gif , -right.gif, 251138-2of2-left.gif |
| SCH469 | C64 schematic 250469 rev A: .../c64/250469-rev.A-left.gif |
| PRG | C64 Programmer's Reference Guide p.366-368: https://www.zimmers.net/cbmpics/cbm/c64/c64prg.txt |
| C128PRM | C128 Programmer's Reference Manual p.635 (C64-mode DMA): https://www.manualslib.com/manual/862628/Commodore-128.html?page=645 |
| LS08 / LS139 | TI: https://www.ti.com/lit/ds/symlink/sn74ls08.pdf , https://www.ti.com/lit/ds/symlink/sn74ls139a.pdf |
| F4164 | Fairchild F4164 DRAM: https://www.minuszerodegrees.net/memory/4164/datasheet_F4164.pdf (also Mitsubishi M5K4164ANP, silicon-ark.co.uk) |
| PLA | T. Giesel, "The C64 PLA Dissected" r1.1: http://skoe.de/docs/c64-dissected/pla/c64_pla_dissected_a4ds.pdf |
| 64doc | J. West / M. Mäkelä, 64doc v1.8: https://www.zimmers.net/anonftp/pub/cbm/documents/chipdata/64doc |
| BAUER | C. Bauer, "The MOS 6567/6569 ...": https://www.zimmers.net/cbmpics/cbm/c64/vic-ii.txt |
| GZ02 | G. Zweijtzer, cbm-hackers 2002-04-22: http://www.softwolves.pp.se/misc/arkiv/cbm-hackers/7/7112.html |
| WIKI | c64-wiki "Hardware internals of the C64": https://www.c64-wiki.com/wiki/Hardware_Assembly_of_the_C64 |
| 8726 | W. Moser, CSG 8726R1 Technical Reference 1.0: .../chipdata/CSG8726TechRefDoc-1.0.zip |
| U64 | G. Zweijtzer, 1541 Ultimate FPGA: https://github.com/GideonZ/1541ultimate/tree/master/fpga/cart_slot/vhdl_source (slot_timing.vhd, slot_master_v4.vhd, reu.vhd) |
| EF3 | T. Giesel, EasyFlash: https://gitlab.com/skoe/easyflash/-/tree/master/Hardware (ef3-vhdl/src/exp_bus_ctrl.vhdl, cart_io2ram.vhdl, architecture.txt, doc/src/kernal-cartridge.tex; kicad-logic-tht/easyflash.net) |
| KFF | K. Jørgensen, Kung Fu Flash: https://github.com/KimJorgensen/KungFuFlash/blob/master/firmware/stm32f4xx/c64_interface.h |
| TR | TeensyROM: https://github.com/SensoriumEmbedded/TeensyROM (Source/Teensy/MinimalBoot/Common/Common_Defs.h, ISRs.c; docs/Architecture/DMA-Phi2-Timing.md) |
| KAW | R. Rossi, VIC-II Kawari: https://github.com/randyrossi/vicii-kawari/blob/main/hdl/addressgen.v |

## A. Clocking
| Item | Value | Label / source |
|---|---|---|
| PAL bus clock | 985.248 kHz | C, BAUER §2.2 (SCH407 prints "0.98 MHz PAL", dot clock 7.88 MHz, crystal 17.734472 MHz: P) |
| Cycle time | 1014.97 ns; half = 507.5 | D: 1/985248 Hz |
| PHI0 high / low | 465-500 / 475-510 | P, 6567 Tph/Tpl (NTSC part, period 977.8). PAL: not found; measured high ≈ 508 (C, PLA fig. 3.2, ±5) |
| PHI2 out pulse width | 420-510 (at 1.5 V), rise/fall ≤ 25 | P, 6510 PWφ2, TR/TF (1 MHz column) |
| PHI0→PHI2 lag L | no datasheet value | not found in 6510 sheet |
| L measured | PHI2↑ 45 after PHI0↑; PHI2↓ 30 after PHI0↓; PHI2 high ≈ 492 | C, read off PLA fig. 3.2 (200 MHz logic analyser, ±5 ns, plus my pixel reading ±3) |
| L other reports | "about 30 ns" (GZ02); "30-40 ns, temperature dependent" (WIKI citing GZ02 + Giesel forum post) | C |
| AEC vs PHI0 | AEC↑/↓ 10-30 after PHI0↑/↓ | P, 6567 Taec |
| AEC at the CPU | + 8 typ / 15 max (rising), + 10 typ / 20 max (falling) | P, LS08 tPLH/tPHL; gate per section D |
| AEC vs PHI2 at port | CPU-side AEC↓ occurs 10-50 after PHI0↓, i.e. from 35 before to 20 after PHI2↓ | D: Taec + LS08 tPHL − L(30..45) |
PHI2 passes through ferrite bead FB5 between CPU pin 39 and the port (P, SCH407 sheet 2).

## B. 6510 as bus master (6510 sheet, 1 MHz column, load 1 TTL + 30 pF for clocks)
| Parameter | min | typ | max | Reference edge (from timing diagram) |
|---|---|---|---|---|
| TADS address set-up | | 100 | 300 | from PHI2↓ (start of cycle), not from PHI2↑ |
| TRWS R/W set-up | | 100 | 300 | from PHI2↓ |
| TAES address enable after AEC↑ | | | 75 | AEC↑ |
| TDES data enable after AEC↑ | | | 120 | AEC↑ |
| TAED / TDED disable after AEC↓ | | | 120 / 130 | AEC↓ |
| TMDS write data valid | | 150 | 200 | after PHI2↑ |
| THA address hold | 10 | 30 | | after PHI2↓ |
| THRW R/W hold | 10 | 30 | | after PHI2↓ |
| THW write data hold | 10 | 30 | | after PHI2↓ |
| TDSU read data stable before | 100 | | | PHI2↓ |
| THR read data hold | 10 | | | after PHI2↓ |
| TACC memory access time | | | 575 | from address valid |
All P. In the C64 the CPU is tri-stated during PHI0 low, so address/R/W validity is set by AEC:
- D: address + R/W valid ≤ Taec(30) + LS08(15) + TAES(75) = 120 after PHI0↑ = **≤ 75-90 after PHI2↑** (L = 45..30).
- C: measured address settles 95-100 after PHI0↑ = **50-55 after PHI2↑**; changes again 56-74 after PHI0↓ = 27-44 after PHI2↓ (PLA fig. 3.2, my reading). WIKI reads the same figure as "60-75 ns after Φ2↑".
- C: "R/W low about 40 ns after PHI2↑ on writes, data valid about 40 ns later" (WIKI, unsourced measurement).
- C: what cartridges assume: R/W valid 135 after PHI2↑ (TR nS_RWnReady); address ≈ 104 after PHI2↑ (KFF PAL_PHI2_HIGH); address 160, data +120 (SIDKick-pico via WIKI).

## C. VIC-II half cycle and DRAM timing (6567 sheet 19 table + sheet 21 figure; "Clk" = PHI0 out)
RAS and CAS pulse in **both** half cycles with the same parameters relative to each PHI0 edge (P: "provided twice each clock out cycle", fig. 1).
| Parameter | min | max | Meaning |
|---|---|---|---|
| Trlh Clk→RAS high | 23 (digit unclear, 22-23) | 50 | after every PHI0 edge |
| Trhl Clk→RAS low | 155 | 190 | after every PHI0 edge |
| Trp RAS high width | 135 | | |
| Trcd RAS low→CAS low | 25 | 65 | |
| Tchl Clk→CAS low | | 220 | |
| Tclh Clk→CAS high | 15 | 35 | |
| Taec Clk→AEC | 10 | 30 | |
| Tba Clk→BA | | 300 | |
| Tasrout VIC addr set-up to RAS low | 35 | | VIC memory read |
| Trahout VIC row hold after RAS low | 30 | 45 | |
| Tasc VIC column set-up to CAS low | 0 | | |
| Tcah VIC addr hold after CAS high | 20 | 50 | |
| Tasrin µP address set-up to RAS low | 25 | | VIC register access: A0-A5 latched on RAS↓ |
| Trahin µP address hold after RAS low | 0 | | |
| Tcacout data out after CAS low | | 220 | register read |
| Toff Clk high→data off (as printed) | 80 | 135 | register read; figure shows it after PHI0↓ |
| Tds data-in set-up to Clk | 50 | | memory / µP write / colour data, before PHI0↓ (µP write) |
| Tdh data-in hold after Clk | 40 | | after PHI0↓ |
- D: VIC row address is on the bus no later than Trhl − Tasrout = 120..155 after PHI0↓. "Tadd" (Clk→address out) is drawn in fig. 1 but has no value in the table: not found.
- C: measured on a PAL board (PLA fig. 3.2, my reading, ±5): after PHI0↑: CAS↑ 20, RAS↑ 30, /CASRAM↑ 50, RAS↓ 175, CAS↓ 225, mux row→column 240, /CASRAM↓ at DRAM 250. After PHI0↓: CAS↑ 25, RAS↑ 35, /CASRAM↑ 55.
- C: KAW (FPGA VIC replacement, PAL): RAS/CAS rise at dot4x tick 0, RAS falls tick 4, CAS falls tick 6-7 of 16 per half cycle (tick = 31.7 ns); absolute offset to PHI0 not established here.
- P (SCH407): R/W goes **directly to DRAM /WE** (pin 3). /RAS from VIC to DRAM pin 4. DRAM /CAS = PLA /CASRAM through R42 (82 Ω PAL) with C204 to GND. Address mux U13/U25 74LS257: /OE = inverted VIC AEC (U8 7406), select from VIC /CAS (C203 82 pF PAL on that line); B inputs = A0-A7 (row), A inputs = A8-A15 (column). The mux follows the **VIC's AEC, not /DMA**, so a cartridge driving the address bus during a DMA'd PHI2-high cycle addresses the DRAM.
- P (F4164-3 = 200 ns grade; SCH407 prints "4164-2"; the zimmers parts README for these schematics lists "4164-20"): tASR 0, tRAH 25, tASC 0, tCAH 55, tWCS −10, tWCH 55, tWP 55, tDS 0, tDH 55. Data is strobed by the **later** of /CAS↓ and /WE↓ (early write: on /CAS↓).

Requirements for a cartridge mastering the bus in PHI2-high (D unless noted; subtract L = 30..45 to convert PHI0↑ to PHI2↑):
| What | Requirement | Computation |
|---|---|---|
| A0-A7 (row) valid at port | before ≈ 135 after PHI0↑ = **≈ 90 after PHI2↑** | Trhl min 155 − LS257 data delay (assumed ≈ 20, datasheet not fetched) − L 45 |
| A0-A5 for VIC register | ≥ 25 before RAS↓ → by 130 after PHI0↑ = 85 after PHI2↑ | Trhl min − Tasrin |
| Address stable until | ≥ 280 after PHI2↑ | C, Giesel (EF3 kernal doc): Tchl 220 + PLA 35 + DRAM hold 10-20 |
| R/W low | before /CASRAM↓: earliest 155+25+20 = 200 after PHI0↑ = **155 after PHI2↑**; typical 250 / 205 | Trhl min + Trcd min + PLA 20; measured value above |
| Write data valid | by the same /CASRAM↓ (tDS 0) | as above. Note 6510 TMDS max 200 exceeds the earliest case |
| Write data + R/W hold | until /CASRAM↓ latest + 55 = 220+40+55 = 315 after PHI0↑ = **285 after PHI2↑** | Tchl max + PLA 40 + tDH/tWCH; R42/C204 RC not included |
| R/W high again | before the VIC half's /CASRAM↓, i.e. < ≈ 200 after PHI0↓ (earliest), and after tWCH | see below |
If R/W is still low when /CASRAM falls in the following VIC half cycle (≈ 200-260 after PHI0↓), the DRAM does an early write of whatever is on the data bus into the cell the VIC addresses: in VIC cycles /CASRAM = /CAS for RAM addresses (PLA term p30; P via PLA doc), and /WE is the raw R/W line. Nothing but pull-up R51 (E) returns R/W high once the driver releases. I/O and colour RAM are not written in a VIC half cycle (all #IO terms and #GRW need AEC high).

## D. /DMA, BA, RDY
- P (SCH407 sheet 1; SCH469 identical with U3): /DMA (port pin 13) feeds two gates of one 74LS08 (U27): **RDY = BA AND /DMA** (pins 9,10→8) and **CPU AEC = VIC AEC AND /DMA** (pins 4,5→6). No other connection of /DMA is visible on sheet 1. Pull-up 3.3 kΩ (RP4).
- P (LS08): /DMA↓ → RDY↓ and CPU-AEC↓ after 10 typ / 20 max; release 8 typ / 15 max. Then CPU address, data, R/W go hi-Z within TAED/TDED ≤ 120/130 (6510).
- D: to pull /DMA low a cartridge sinks 5 V/3.3 k + 2 × 0.4 mA (LS08 IIL) ≈ 2.3 mA.
- P (PRG p.368): "/DMA should only be pulled low when the φ2 clock is low"; the device "must conform to the VIC-II timing"; line is pulled up. Described as "ls ttl input".
- P (C128PRM p.635): if the CPU is in a write cycle when RDY goes low it ignores RDY until the next read cycle, but AEC still tri-states it, so "the write cycles following the /DMA input do not actually write, causing memory corruption"; a DMA source "must monitor the φ2 and BA outputs".
- P (6567 sheet 15): BA goes low during phase 1; "three Phase 2 times are allowed after BA low"; "on the fourth Phase 2 after BA low, AEC will remain low". BA delay ≤ 300 after the PHI0 edge (Tba). PRG: BA "will go low 3 cycles before the VIC-II takes over".
- C (64doc, BAUER): RDY low stops the CPU on the next **read** cycle with the address held on the bus; RDY is ignored on writes; maximum consecutive writes = **3** (BRK/IRQ/NMI push sequence). The 6510 datasheet itself does not describe RDY (not found). WIKI (unsourced): RDY sampled on PHI0↑, IRQ/NMI on PHI0↓.
- C (EF3 kernal doc, Giesel): asserting /DMA inside a PHI2 cycle and releasing it before the cycle ends made some C64s crash; rejected as a technique.

## E. Pull-ups inside the C64
| Signal | 250407 (SCH407) | 250469 (SCH469) | Label |
|---|---|---|---|
| R/W | R51 **1.5 kΩ** | RP5 3.3 kΩ (pin 2, my reading) | P |
| /DMA | RP4 3.3 kΩ | RP4 3.3 kΩ | P |
| /IRQ | RP4 3.3 kΩ (pin 2; scan partly illegible) | RP4 3.3 kΩ | P |
| /NMI | RP3 3.3 kΩ (sheet 2, at CPU pin 4) | not read | P / not found |
| /RESET | driven by 7406 open collector (U8 pin 6); pull-up value not legible | RP6 1 kΩ on 7406 (U22) output | not found / P |
| /EXROM, /GAME | RP4 3.3 kΩ each | RP4 3.3 kΩ each | P |
| A12-A15 | RP4 3.3 kΩ each | RP4 3.3 kΩ each | P |
| /LORAM,/HIRAM,/CHAREN | R43-R45 3.3 kΩ | not read | P |
AEC low: CPU drivers off; the VIC drives A0-A11 only (A8-A11 directly, A0-A7 through latch U26 74LS373); A12-A15 float up through RP4, so the port shows $Fxxx and a cartridge can pull them (C, PLA doc §2.4; WIKI). R/W floats high through its pull-up.

## F. /IO1, /IO2, /ROML, /ROMH
- P (SCH407): PLA F5 (/IO) enables half of U15 74LS139 (select A11,A10 → /VIC,/SID,/COLOR,/CIAS); /CIAS enables the second half (select A9,A8 → /CIA1,/CIA2,**/IO1,/IO2**). /ROML = PLA F6, /ROMH = PLA F7, direct. **No PHI2 term anywhere**; the PLA inputs are /CAS, /LORAM, /HIRAM, /CHAREN, /VA14, A15-A12, BA, /AEC, R/W, /EXROM, /GAME, VA13, VA12.
- P via PLA doc (JEDEC dump): every #IO term contains "not n_aec" (AEC high). Read terms additionally need **BA high**; write terms do not. So /IO1,/IO2 are never asserted in a VIC half cycle, nor in an AEC-low PHI2 cycle, and reads of $D000-$DFFF get no I/O select while BA is low (U64 relies on this, section J).
- #ROML: p19 (8k/16k cart, $8000-$9FFF, read, AEC high) or p20 (Ultimax, $8000-$9FFF, read **or write**, AEC high). #ROMH: p21 ($A000-$BFFF 16k read), p22 (Ultimax $E000-$FFFF, read or write), p23 (**VIC access**, Ultimax, VA13·VA12, AEC low). So /ROMH can be low in a VIC half cycle (Ultimax only); /ROML cannot.
- PLA delay: C, measured 20-40 (PLA table 3.4; 82S100: /CASRAM 35/25, /ROMH 25/25 LH/HL). Signetics 82S100 datasheet: typ 35, max 80 (as quoted by Giesel in EF3 kernal doc; original sheet not fetched).
- P (LS139A, 5 V, 25 °C, 15 pF): enable→output tPLH 16 typ/24 max, tPHL 21/32; select→output 13/20 and 22/33 (2 levels), 18/29 and 25/38 (3 levels).
- D, assert: address valid (95-120 after PHI0↑) + PLA (20-40, max 80) + 2 × LS139 enable tPHL (21 typ, 32 max) → /IOx low ≈ 160-200 typ, 264 worst after PHI0↑ = **≈ 115-170 typ, ≈ 235 worst after PHI2↑**. /ROML,/ROMH: address + PLA ≈ 115-160 after PHI0↑ = ≈ 70-130 after PHI2↑. C: TR waits 150 after PHI2↑ ("delay through PLA to decode IO1/2, ROML/H").
- D, deassert: AEC↓ (10-30 after PHI0↓) + PLA (20-40) + 2 × LS139 tPLH (16 typ, 24 max) → /IOx high ≈ 62-118 after PHI0↓ = **≈ 17-88 after PHI2↓**; /ROMx ≈ 30-70 after PHI0↓ = from 15 before to 40 after PHI2↓. The selects therefore end on AEC, slightly after PHI2↓ at the port, while the CPU's address hold is only ≥ 10. Not included in either sum: the AEC→/AEC inverter U8 (7406, open collector with 1 kΩ pull-up; datasheet not fetched).
- Early in the cycle the decoder sees AEC high before the CPU address is valid (A12-A15 start from the pulled-up $F state), so qualify with PHI2 and a delay rather than using /IOx edges as a clock (D; consistent with EF3/U64 practice in J).

## G. 6502/6510 bus cycles (C, 64doc "tables show what happens on the bus"; R = read, W = write)
| Instruction class | Cycles after opcode fetch (cycle 1 = R PC) |
|---|---|
| STA/STX/STY abs | 2 R PC (lo), 3 R PC (hi), 4 **W** addr |
| STA abs,X / abs,Y | 2 R PC, 3 R PC, 4 **R addr+I with un-fixed high byte** (dummy read), 5 **W** addr+I |
| STA (zp),Y | 2 R PC, 3 R ptr, 4 R ptr+1, 5 **R addr+Y un-fixed** (dummy read), 6 **W** addr+Y |
| STA (zp,X) | 2 R PC, 3 R ptr (dummy), 4 R ptr+X, 5 R ptr+X+1, 6 **W** addr |
| STA/STY zp,X ; STX zp,Y | 2 R PC, 3 R zp (dummy), 4 **W** zp+I (high byte always 0) |
| INC/DEC/ASL/LSR/ROL/ROR abs | 2 R PC, 3 R PC, 4 R addr, 5 **W addr (old value)**, 6 **W addr (new value)** |
| same, abs,X | 2 R PC, 3 R PC, 4 R addr+X un-fixed (dummy), 5 R addr+X, 6 **W old**, 7 **W new** |
| same, zp / zp,X | zp: 2 R PC, 3 R, 4 W old, 5 W new; zp,X: 2 R PC, 3 R zp (dummy), 4 R, 5 W old, 6 W new |
| LDA etc. abs,X / abs,Y | 2 R PC, 3 R PC, 4 R addr+I (un-fixed high byte); **5 R addr+I only if page crossed** |
| LDA (zp),Y | 2 R PC, 3 R ptr, 4 R ptr+1, 5 R addr+Y (un-fixed); **6 R addr+Y only if page crossed** |
| LDA (zp,X) | 2 R PC, 3 R ptr (dummy), 4 R ptr+X, 5 R ptr+X+1, 6 R addr |
| BRK | 1 R PC, 2 R PC, 3 **W** $0100,S (PCH), 4 **W** (PCL), 5 **W** (P), 6 R $FFFE, 7 R $FFFF |
| IRQ / NMI | 7 cycles, "timing diagram is much like BRK's": 2 reads, **3 writes**, 2 vector reads |
| JSR | 1 R PC, 2 R PC, 3 R $0100,S (dummy), 4 **W** PCH, 5 **W** PCL, 6 R PC |
| PHA/PHP | 1 R PC, 2 R PC (dummy), 3 **W** $0100,S |
Rules stated in 64doc: an un-fixed indexed address is "smaller by $100" on page cross; store instructions always do the dummy read first; RMW writes the unmodified value, then the modified one; "-RDY is ignored during writes ... the maximum number of consecutive writes is 3, which occurs during interrupts except -RESET". Longest non-interrupt write run is 2 (RMW, JSR) (D, from the tables).

## H. I/O chip write requirements (all P)
| Chip | Data set-up | Data hold | Select / address / R/W |
|---|---|---|---|
| 6526 CIA (1 MHz) | TDS ≥ 150 before PHI2↓ | TDH ≥ 0 | TWCS ≥ 420 (/CS low while φ2 high, from the later of φ2↑ or /CS↓, must last to end of φ2); TADS ≥ 0, TADH ≥ 10; TRWS ≥ 0, TRWH ≥ 0. Read: TACC ≤ 550 from RS, TCO ≤ 320 from /CS, TDR ≥ 50 |
| 6581 SID | TVD ≥ 80 before PHI2↓ | TDH ≥ 10 | TW ≥ 350 (write pulse from the latest of φ2↑, /CS↓, R/W↓ to φ2↓); TAWS ≥ 0, TAH ≥ 10, TCH ≥ 0, TWH ≥ 0; φ2 high TC ≥ 450. Read: TACC ≤ 350, TDH ≥ 20 |
| 6567 VIC | Tds ≥ 50 before **PHI0↓** | Tdh ≥ 40 after **PHI0↓** | A0-A5 latched on RAS↓: Tasrin ≥ 25, Trahin ≥ 0; /CS "recognized only while AEC and Phase 0 are high" |
- D: VIC hold at the port = 40 − L = ≥ 10 after PHI2↓ (L = 30) or met 5 before PHI2↓ (L = 45).
- D: CIA TWCS 420 and SID TW 350 cannot be met literally in a C64: /CIAx is low only ≈ 115-170 after PHI2↑ (F), leaving ≈ 320-380 of a ≈ 492 PHI2-high. A cartridge master cannot do better than the CPU here, but must not be later.
- 8580 SID, 8565 VIC, 8500 CPU datasheets: not fetched.

## I. Expansion port electricals (P, PRG p.366-367)
- +5 V pins 2,3: "Total USER PORT and CARTRIDGE devices can draw no more than **450 mA**."
- D0-D7, A0-A15: "unbuffered, 1 LS TTL load max". BA: "unbuffered, 1 LS load max". /DMA, /GAME, /EXROM: "LS TTL input". /IO1: "unbuffered I/O"; /IO2, /ROML, /ROMH: "buffered LS TTL output". /RESET, /NMI: "buffered TTL out, unbuffered in".
- 6510 outputs are specified for 1 TTL load + 130 pF, IOL 1.6 mA at 0.5 V, IOH −100 µA at 2.4 V (P, 6510). No per-pin current limit for the port found beyond these.

## J. Proven designs
1. **Commodore REU (8726)** — C (8726 §2.3.2-2.3.3): DMA "immediately starts after the 6510 completed that last write operation" (the write to $DF01, or to $FF00 with the trigger option), one byte per cycle, stops when the VIC takes the bus. No ns values for the real chip found. U64's clone (reu.vhd / slot_master_v4.vhd) pulls /DMA low straight from the REU state machine and releases it on the PHI2↓ event.
2. **1541 Ultimate / U64** — C (slot_timing.vhd at 50 MHz, slot_master_v4.vhd): for a general freeze, /DMA is asserted only on the PHI2↓ event and only when the R/W history is "write then read" (previous CPU cycle W, current R), or after BA has been low for 14 cycles. While stopped it parks address $FFFF, R/W high. Address + R/W are driven only while `/DMA low AND PHI2 high (recovered) AND not VIC cycle`; loaded 400 after PHI2↓. Write data is enabled 80 (+1 clock = 100) after PHI2↑ and dropped at PHI2↓ (+1 clock for hold). Slave I/O writes are sampled ≈ 360 after PHI2↑. DMA reads proceed only with BA high; DMA writes proceed whenever it is not a VIC cycle (PLA BA term, F). "VIC cycle" = BA low at the last 3 PHI2↑ samples (source comment: "Patch: 2 cycles only").
3. **EasyFlash 3** — C (exp_bus_ctrl.vhdl, 25 MHz CPLD): `wr = (R/W low) AND PHI2(synchronised)`; R/W alone is not trusted because it can be low in PHI2-low on a C128. Register write pulse `wp` in the 40 ns slot **320-360 after PHI2↑**; `wp_end` 400-440; read pulse 280-320. $DF00 RAM: `ram_write = /IO2 low AND wr` (combinational, PHI2-qualified). Kernal mode: address lines not touched before 280 after PHI2↑, released ≈ 360.
   **EasyFlash 1 (TTL)** — D from easyflash.net (my reading): /WE = dot-clock-timed pulse from a 74HCT74 pair gated by PHI2 AND write; register clocks /DE00, /DE02 = NAND(/WE active AND /IO1, A1). So writes are PHI2-qualified and latch near the end of PHI2-high.
4. **Kung Fu Flash** (no DMA) — C (c64_interface.h; timer counts from PHI2↓, ≈ 6.0 ns/tick on PAL since a cycle is 168-169 ticks): address + control sampled at tick 102-103 (≈ 615 after PHI2↓ = ≈ 105 after PHI2↑); write data read at 131 (≈ 785 = ≈ 280 after PHI2↑); data bus released at 150-153 (≈ 900-915 = ≈ 100 before PHI2↓); VIC half: address at 187 (≈ 105 after PHI2↓), control stable at 202 (≈ 195), release at 230 (≈ 365). User trim ±20 ticks. The ns conversions are mine and good to about ±15.
5. **TeensyROM** — C (Common_Defs.h, DMA-Phi2-Timing.md, PAL set): slave: R/W valid 135, PLA decode 150, latch write data 220, stop driving read data 390 after PHI2↑; VIC half: look for /ROMH 210, release 365 after PHI2↓. DMA: wait for a write followed by a read (ISRs.c), assert /DMA **40 after PHI2↓** (≈ 108 on the scope); per byte: sample BA 200 after PHI2↓ and skip the cycle if low; drive R/W + address 454 after PHI2↓ (≈ 53 before PHI2↑; earlier disturbs the VIC cycle, later gives write errors); latch read data 844 after PHI2↓ (≈ 337 after PHI2↑); release write data 884 after PHI2↓ (≈ 377 after PHI2↑, ≈ 131 before PHI2↓); data hold ≥ 485 after set-up "collapses" on PAL. /DMA is released only inside PHI2 low.
Common practice: assert and release /DMA just after PHI2↓, on a read cycle that follows a write; own the bus only in PHI2-high cycles with AEC high; release everything by PHI2↓.

## Open / not found
1. 6569 (PAL) AC characteristics: no datasheet found; section C uses the 6567 sheet (8.182 MHz) plus one PAL logic-analyser capture. Whether the ns values scale with the 7.88 MHz dot clock is unverified.
2. PHI0→PHI2 delay: not in the 6510 datasheet; only community values (30 / 30-40 / 45↑,30↓).
3. 6510 RDY set-up time and sampling edge: not in the datasheet; only 64doc/BAUER behaviour and an unsourced wiki line.
4. "Tadd" (VIC address-out delay) has no value; 74LS257, 74LS373, 7406 datasheets not fetched (TI download timed out); the ≈ 20 ns mux delay in C is an assumption.
5. Signetics 82S100 sheet not fetched; typ 35 / max 80 is Giesel's quotation. Measured 20-40.
6. Pull-ups: /RESET on 250407 (value illegible), /NMI on 250469 (not read), /IRQ on 250407 (RP4 pin 2, scan unclear), R/W on 250469 (RP5 3.3 kΩ is my reading of the scan).
7. Real 8726 /DMA edge timing in ns and the REU schematic: not found/consulted. 8580, 8565, 8500 datasheets not fetched.
8. visual6502-based documentation not consulted; the IRQ/NMI row in G rests on 64doc's "much like BRK".
9. No Lemon64/codebase64 thread on safe /DMA assertion was retrieved; the C128 PRM and three open designs are used instead.
10. Conflicts: (a) address-valid after PHI2↑: 50-55 (my reading of PLA fig. 3.2) vs 60-75 (WIKI, same figure) vs ≤ 75-90 (datasheet-derived) vs 105-160 assumed by cartridges. (b) 6510 TMDS max 200 after PHI2↑ vs earliest derived /CASRAM↓ 155 after PHI2↑ (typical measured 205). (c) CIA TWCS / SID TW minimums vs the C64's own late chip selects. (d) U64 treats the bus as VIC-owned after 2 BA-low cycles (patched) vs the 3-cycle rule in the 6567 sheet.
