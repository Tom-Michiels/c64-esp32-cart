"""The cartridge circuit (rev B) as data: every part, where it sits, and what
each pin connects to. gen_board.py turns this into the KiCad board;
gen_docs.py turns it into the pin tables and BOM; sim_logic.py simulates the
control logic from it. Nothing here depends on KiCad.

Coordinates are millimetres, x to the right, y upwards from the edge that
plugs into the C64 (the finger edge is y = 0). Seen from the component side.
"""

REV = "B"
BOARD_W = 100.0
BOARD_H = 100.0
TONGUE_W = 58.42        # the part that goes into the C64, as on stock cartridges
TONGUE_X = 4.79         # the board grows to the right (pin 22 side), away from the C64's other ports
TONGUE_H = 26.0         # stays narrow this far up, then the board widens

SO20 = ("Package_SO", "SOIC-20W_7.5x12.8mm_P1.27mm")
SO14 = ("Package_SO", "SOIC-14_3.9x8.7mm_P1.27mm")
SOP32 = ("Package_SO", "SOP-32_11.305x20.495mm_P1.27mm")
SOP28 = ("Package_SO", "SOP-28_8.4x18.16mm_P1.27mm")
C0805 = ("Capacitor_SMD", "C_0805_2012Metric_Pad1.18x1.45mm_HandSolder")
R0805 = ("Resistor_SMD", "R_0805_2012Metric_Pad1.20x1.40mm_HandSolder")
C1206 = ("Capacitor_SMD", "C_1206_3216Metric_Pad1.33x1.80mm_HandSolder")
PINS = {SO20: 20, SO14: 14, SOP32: 32, SOP28: 28}

GND, V5, V33, VDEV = "GND", "+5V", "+3V3", "VDEV"
POWER_NETS = [GND, V5, V33, VDEV]

MD = ["MD%d" % i for i in range(8)]         # shared 8-bit bus from the ESP32
A = ["A%d" % i for i in range(16)]          # C64 address bus
D = ["D%d" % i for i in range(8)]           # C64 data bus
LQ = ["LQ%d" % i for i in range(8)]         # capture latch outputs, before the series resistors
BK = ["BK%d" % i for i in range(6)]         # ROM bank: address lines A13-A18 of the ROM RAMs


def latch574(oe, clk, d, q, vcc):
    """74x574 flip-flop / 74x573 latch, SOIC-20. d[0] is D1 (pin 2), q[0] is Q1 (pin 19)."""
    pins = {1: oe, 10: GND, 11: clk, 20: vcc}
    for k in range(8):
        pins[2 + k] = d[k]
        pins[19 - k] = q[k]
    return pins


def gates4(a1, b1, y1, a2, b2, y2, a3, b3, y3, a4, b4, y4):
    """Quad two-input gate (74x00 / 74x08 / 74x32), SOIC-14."""
    return {1: a1, 2: b1, 3: y1, 4: a2, 5: b2, 6: y2, 9: a3, 10: b3, 8: y3, 12: a4, 13: b4, 11: y4,
            7: GND, 14: V5}


def ram512k(oe, we, addr19, data8):
    """AS6C4008 / 628512 pinout, SOP-32. /CE is tied low."""
    a = addr19
    pins = {1: a[18], 2: a[16], 3: a[14], 4: a[12], 5: a[7], 6: a[6], 7: a[5], 8: a[4], 9: a[3],
            10: a[2], 11: a[1], 12: a[0], 13: data8[0], 14: data8[1], 15: data8[2], 16: GND,
            17: data8[3], 18: data8[4], 19: data8[5], 20: data8[6], 21: data8[7], 22: GND,
            23: a[10], 24: oe, 25: a[11], 26: a[9], 27: a[8], 28: a[13], 29: we, 30: a[17],
            31: a[15], 32: V5}
    return pins


PARTS = []


def part(ref, value, fp, pos, rot, pins, desc):
    PARTS.append(dict(ref=ref, value=value, fp=fp, pos=pos, rot=rot,
                      pins={str(k): v for k, v in pins.items()}, desc=desc))


# ------------------------------------------------------------------ C64 edge
# Top side 1..22 (pin 1 on the left seen from the top, fingers towards you),
# bottom side A..Z directly underneath.
edge = {
    1: GND, 2: V5, 3: V5, 4: "nIRQ", 5: "RW", 7: "nIO1", 8: "nGAME", 9: "nEXROM", 10: "nIO2",
    11: "nROML", 12: "BA", 13: "nDMA",
    14: D[7], 15: D[6], 16: D[5], 17: D[4], 18: D[3], 19: D[2], 20: D[1], 21: D[0], 22: GND,
    "A": GND, "B": "nROMH", "C": "nRESET", "D": "nNMI", "E": "PHI2",
    "F": A[15], "H": A[14], "J": A[13], "K": A[12], "L": A[11], "M": A[10], "N": A[9], "P": A[8],
    "R": A[7], "S": A[6], "T": A[5], "U": A[4], "V": A[3], "W": A[2], "X": A[1], "Y": A[0], "Z": GND,
}
part("CN1", "C64 expansion port", ("c64doom", "C64_EDGE_44"), (TONGUE_X, 0), 0, edge,
     "Card edge, 2x22 fingers, 2.54 mm pitch")

# ------------------------------------------------------------- bus latches
# Layout idea for the right half of the tongue, where A0-A7 (bottom fingers)
# and D0-D7 (top fingers) leave the connector at the same place: the data
# latches sit right above the fingers; the address-low lines run up the
# right-hand edge to U1 further in.
part("U1", "74HCT574", SO20, (63.0, 48.0), -90,
     latch574("nAEN", "STB_LO", MD, A[0:8], V5), "Address low byte onto A0-A7")
part("U2", "74HCT574", SO20, (29.0, 19.5), -90,
     latch574("nAEN", "STB_HI", MD, A[8:16], V5), "Address high byte onto A8-A15")
part("U3", "74HCT574", SO20, (49.2, 19.5), -90,
     latch574("nWEN", "STB_D", MD, D, V5), "Write data onto D0-D7")
# Capture latches (3.3 V parts, 5 V tolerant inputs). Both drive the LQ lines,
# which reach the MD bus through R1-R8; the ESP32 enables one at a time.
# Wired bit-reversed (D1 = bit 7 ... D8 = bit 0) so the traces do not cross.
part("U10", "74LVC574A", SO20, (49.2, 34.5), 90,
     latch574("TD_OE_N", "CAPCLK", D[::-1], LQ[::-1], V33),
     "Data capture: the byte on the C64 data bus at the end of a cycle")
TA_BITS = [A[0], A[1], A[2], A[3], A[4], A[5], A[8], "RW"]     # appear on MD7..MD0
part("U11", "74LVC573A", SO20, (65.5, 34.5), 90,
     latch574("TA_OE_N", "LE_TA", TA_BITS, LQ[::-1], V33),
     "Address capture: which I/O register was accessed, and read or write")

# ------------------------------------------------------------ control logic
part("U4", "74AHCT74", SO14, (11.5, 48.0), -90, {
    1: "FORCE_N", 2: "Y", 3: "nPHI2", 4: V5, 5: "nGRANT", 6: "GRANT",      # FF1: bus grant
    13: "PHI2", 12: "VALID", 11: "AEN", 10: V5, 9: "RUN",                  # FF2: cycle runs
    7: GND, 14: V5}, "Flip-flops: GRANT, RUN")
part("U5", "74AHCT74", SO14, (23.5, 48.0), -90, {
    1: "nWEN", 2: "KEEP", 3: "STB_D", 4: V5, 5: "VALID",                   # FF1: byte waiting
    13: V5, 12: "BA", 11: "nPHI2", 10: V5, 9: "BAS",                       # FF2: BA, sampled
    7: GND, 14: V5}, "Flip-flops: VALID, BAS")
part("U6", "74AHCT00", SO14, (9.0, 34.0), -90,
     gates4("PHI2", "PHI2", "nPHI2",
            "nTRIG", "nGRANT", "X",
            "X", "KEEP", "Y",
            "AEN", "RUN", "nWEN"), "NAND gates: clock inverter, grant logic, write enable")
part("U7", "74AHCT00", SO14, (21.0, 34.0), -90,
     gates4("GRANT", "BAS", "nGB",
            "nGB", "nGB", "GB",
            "GB", "PHI2", "nAEN",
            "nAEN", "nAEN", "AEN"), "NAND gates: address enable")
part("U15", "74AHCT08", SO14, (33.0, 34.0), -90,
     gates4("nIO1", "nIO2", "nCE_IO",
            "T1", "T2", "nTRIG",
            "nPHI2", "CAPEN", "CAPCLK",
            "nCE_IO", "nGRANT", "LE_TA"), "AND gates: I/O select, trap trigger, capture clocks")
part("U16", "74HCT32", SO14, (23.5, 73.5), 90,
     gates4("nIO2", "nTRAP2", "T2",
            "nIO1", "nTRAP1", "T1",
            "nWL", "nWEN", "nWR_L",
            "nWH", "nWEN", "nWR_H"), "OR gates: trap enables, RAM write strobes")
part("U8", "74HCT125", SO14, (12.5, 19.5), -90, {
    1: "nWEN", 2: GND, 3: "RW",
    4: "nGRANT", 5: GND, 6: "nDMA",
    10: "RST_OUT_N", 9: GND, 8: "nRESET",
    13: "RDMODE", 12: "nGRANT", 11: "CAPEN",            # CAPEN = nGRANT OR RDMODE (with pull-up R12)
    7: GND, 14: V5}, "Open-drain drivers: R/W, /DMA, /RESET; capture enable")
part("U14", "74HCT126", SO14, (11.5, 73.5), 90, {
    1: "EXROM_ON", 2: GND, 3: "nEXROM",
    4: "GAME_ON", 5: GND, 6: "nGAME",
    10: "IRQ_ON", 9: GND, 8: "nIRQ",
    13: "NMI_ON", 12: GND, 11: "nNMI",
    7: GND, 14: V5}, "Open-drain drivers: /EXROM, /GAME, /IRQ, /NMI")
part("U9", "74LVC244A", SO20, (37.5, 48.0), -90, {
    1: GND, 19: GND, 10: GND, 20: V33,
    2: "PHI2", 18: "S_PHI2", 4: "VALID", 16: "S_VALID",
    6: "GRANT", 14: "S_GRANT", 8: "BA", 12: "S_BA",
    11: "nRESET", 9: "S_RESET",
    13: GND, 15: GND, 17: GND}, "5 V status signals down to 3.3 V for the ESP32")

# -------------------------------------------------- registers set by the ESP32
# Configuration register. Cleared at power-on by R11/C14, never by C64 reset.
CFG_BITS = ["EXROM_ON", "GAME_ON", "IRQ_ON", "NMI_ON", "nWL", "nWH", "RDMODE", "nTRAP2"]
part("U12", "74HCT273", SO20, (38.5, 73.5), 90, {
    1: "nPOR", 11: "STB_CFG", 10: GND, 20: V5,
    3: MD[0], 2: CFG_BITS[0], 4: MD[1], 5: CFG_BITS[1], 7: MD[2], 6: CFG_BITS[2], 8: MD[3], 9: CFG_BITS[3],
    13: MD[4], 12: CFG_BITS[4], 14: MD[5], 15: CFG_BITS[5], 17: MD[6], 16: CFG_BITS[6], 18: MD[7], 19: CFG_BITS[7]},
    "Configuration register (MD0-7 = " + ", ".join(CFG_BITS) + ")")
# Bank register: MD0-5 = ROM bank, MD6 = I/O RAM page, MD7 = nTRAP1.
# Wired bit-reversed. Not cleared at power-on: KEEP low masks nTRAP1 until
# the firmware has set it.
part("U13", "74HCT574", SO20, (54.5, 73.5), 90,
     latch574(GND, "STB_BANK", MD[::-1], ["nTRAP1", "IOPG0"] + BK[::-1], V5),
     "Bank register: ROM bank (MD0-5), I/O RAM page (MD6), $DExx trap off (MD7)")

# ------------------------------------------------------------------ memory
rom_addr = A[0:13] + BK
part("U17", "AS6C4008-55", SOP32, (86.0, 52.5), -90, ram512k("nROML", "nWR_L", rom_addr, D),
     "512 KB RAM seen by the C64 as cartridge ROM at $8000 (ROML)")
part("U18", "AS6C4008-55", SOP32, (86.0, 69.0), -90, ram512k("nROMH", "nWR_H", rom_addr, D),
     "512 KB RAM seen by the C64 as cartridge ROM at $A000/$E000 (ROMH)")
part("U19", "AS6C62256-55", SOP28, (86.0, 36.0), -90, {
    10: A[0], 9: A[1], 8: A[2], 7: A[3], 6: A[4], 5: A[5], 4: A[6], 3: A[7], 25: A[8],
    24: GND, 21: GND, 23: GND, 2: GND,                  # chip A9-A12: unused
    26: "IOPG0", 1: GND,                                # chip A13: page; A14 unused
    11: D[0], 12: D[1], 13: D[2], 15: D[3], 16: D[4], 17: D[5], 18: D[6], 19: D[7],
    20: "nCE_IO", 22: GND, 27: "RW", 14: GND, 28: V5},
    "RAM behind $DE00-$DFFF: registers and data the C64 can read")

# ------------------------------------------------------------------ ESP32
# Plug-in ESP32-S3-DevKitC-1 (or a pin-compatible clone). J1 row nearest the
# logic; three alternative J3 rows for 22.86 / 25.40 / 27.94 mm wide boards.
DEVKIT_X, DEVKIT_Y = 7.33, 62.0
devkit_j1 = ["3V3", "3V3", "RST", "IO4", "IO5", "IO6", "IO7", "IO15", "IO16", "IO17", "IO18",
             "IO8", "IO3", "IO46", "IO9", "IO10", "IO11", "IO12", "IO13", "IO14", "5V", "GND"]
devkit_j3 = ["GND", "TX", "RX", "IO1", "IO2", "IO42", "IO41", "IO40", "IO39", "IO38", "IO37",
             "IO36", "IO35", "IO0", "IO45", "IO48", "IO47", "IO21", "IO20", "IO19", "GND", "GND"]
GPIO = {                     # ESP32 pin -> net
    "3V3": V33, "5V": VDEV, "GND": GND,
    "IO11": MD[0], "IO10": MD[1], "IO9": MD[2], "IO8": MD[3],
    "IO7": MD[4], "IO6": MD[5], "IO5": MD[6], "IO4": MD[7],
    "IO12": "STB_LO", "IO13": "STB_HI", "IO14": "STB_D", "IO46": "STB_BANK", "IO38": "STB_CFG",
    "IO15": "S_PHI2", "IO16": "S_VALID", "IO17": "S_GRANT", "IO18": "S_BA", "IO3": "S_RESET",
    "IO1": "KEEP", "IO48": "FORCE_N", "IO2": "TD_OE_N", "IO41": "TA_OE_N", "IO42": "RST_OUT_N",
    "IO40": "SD_CS", "IO39": "SD_SCK", "IO47": "SD_MOSI", "IO21": "SD_MISO",
}
ESP_OUTPUTS = {"STB_LO", "STB_HI", "STB_D", "STB_BANK", "STB_CFG", "KEEP", "FORCE_N", "TD_OE_N",
               "TA_OE_N", "RST_OUT_N", "SD_CS", "SD_SCK", "SD_MOSI"}
devkit = {}
for i, name in enumerate(devkit_j1):
    if name in GPIO:
        devkit["J1_%d" % (i + 1)] = GPIO[name]
for i, name in enumerate(devkit_j3):
    if name in GPIO:
        devkit["J3_%d" % (i + 1)] = GPIO[name]
part("A1", "ESP32-S3-DevKitC-1", ("c64doom", "ESP32_S3_DEVKITC_MULTI"), (DEVKIT_X, DEVKIT_Y), 0, devkit,
     "ESP32-S3 dev board with PSRAM (N16R8), on two 1x22 pin sockets")

# --------------------------------------------------------------- passives
for i in range(8):          # capture latch outputs -> MD bus, 220R each
    part("R%d" % (i + 1), "220R", R0805, (47.7 + 1.9 * (i % 4), 50.3 if i < 4 else 45.9), 90,
         {1: LQ[7 - i], 2: MD[7 - i]}, "Series resistor, capture latches to MD bus")
part("R9", "4k7", R0805, (21.0, 11.5), 0, {1: V5, 2: "RW"}, "R/W pull-up")
part("R10", "1k", R0805, (60.0, 95.5), 0, {1: V5, 2: "LED_A"}, "Power LED resistor")
part("R11", "100k", R0805, (66.0, 81.3), 0, {1: V5, 2: "nPOR"}, "Power-on clear for U12")
part("R12", "4k7", R0805, (38.9, 28.6), 90, {1: V5, 2: "CAPEN"}, "Pull-up: capture enable")
part("C14", "1u", C0805, (70.5, 81.3), 0, {1: "nPOR", 2: GND}, "Power-on clear for U12")
part("D2", "LED", ("LED_SMD", "LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder"), (64.0, 95.5), 0,
     {1: GND, 2: "LED_A"}, "Power LED (C64 5 V present)")
part("D1", "SS14", ("Diode_SMD", "D_SMA_Handsoldering"), (60.5, 56.3), 180,
     {1: VDEV, 2: V5}, "Schottky: C64 5 V feeds the dev board, never the other way")

part("RN1", "10k x8", ("Resistor_THT", "R_Array_SIP9"), (8.0, 56.0), 0,
     dict([(1, GND)] + [(2 + i, MD[7 - i]) for i in range(8)]), "MD bus pull-downs")
part("RN2", "10k x8", ("Resistor_THT", "R_Array_SIP9"), (33.0, 56.0), 0,
     {1: GND, 2: "STB_LO", 3: "STB_HI", 4: "STB_D", 5: "KEEP", 6: "STB_CFG", 7: "STB_BANK"},
     "Strobe and KEEP pull-downs (two resistors unused)")
part("RN3", "10k x5", ("Resistor_THT", "R_Array_SIP6"), (8.0, 95.5), 0,
     {1: V33, 2: "RST_OUT_N", 3: "TD_OE_N", 4: "TA_OE_N", 5: "FORCE_N", 6: "SD_CS"}, "Pull-ups to 3.3 V")

decoupling = [("C1", "U1", (71.2, 45.5), 90, V5), ("C2", "U2", (37.0, 17.0), 90, V5),
              ("C3", "U3", (57.4, 17.0), 90, V5), ("C4", "U4", (17.4, 46.5), 90, V5),
              ("C5", "U5", (29.4, 46.5), 90, V5), ("C6", "U6", (14.9, 32.5), 90, V5),
              ("C7", "U7", (26.9, 32.5), 90, V5), ("C8", "U8", (18.4, 18.0), 90, V5),
              ("C9", "U9", (45.6, 45.5), 90, V33), ("C10", "U10", (41.3, 39.0), 90, V33),
              ("C15", "U11", (57.4, 39.0), 90, V33), ("C16", "U12", (30.4, 76.0), 90, V5),
              ("C17", "U13", (46.4, 76.0), 90, V5), ("C18", "U14", (5.6, 75.0), 90, V5),
              ("C19", "U15", (38.9, 32.5), 90, V5), ("C20", "U16", (17.6, 75.0), 90, V5),
              ("C21", "U17", (97.7, 48.0), 90, V5), ("C22", "U18", (97.7, 64.5), 90, V5),
              ("C23", "U19", (96.8, 32.0), 90, V5)]
for ref, chip, pos, rot, rail in decoupling:
    part(ref, "100n", C0805, pos, rot, {1: rail, 2: GND}, "Decoupling for %s" % chip)
part("C11", "10u", C1206, (10.5, 11.5), 0, {1: V5, 2: GND}, "Bulk, C64 5 V")
part("C12", "10u", C1206, (3.6, 57.5), 90, {1: V33, 2: GND}, "Bulk, 3.3 V")
part("C13", "10u", C1206, (67.8, 57.2), 90, {1: VDEV, 2: GND}, "Bulk, dev board 5 V")

# -------------------------------------------------------------- connectors
part("J4", "SD module", ("Connector_PinHeader_2.54mm", "PinHeader_1x06_P2.54mm_Vertical"), (36.0, 95.5), 90,
     {1: GND, 2: "SD_VCC", 3: "SD_MISO", 4: "SD_MOSI", 5: "SD_SCK", 6: "SD_CS"},
     "Optional microSD breakout: GND VCC MISO MOSI SCK CS")
part("JP1", "SD power", ("Jumper", "SolderJumper-3_P1.3mm_Open_RoundedPad1.0x1.5mm"), (28.0, 95.5), 0,
     {1: V33, 2: "SD_VCC", 3: V5}, "Solder bridge: SD module on 3.3 V (1-2) or 5 V (2-3)")
part("J5", "Debug", ("Connector_PinHeader_2.54mm", "PinHeader_1x08_P2.54mm_Vertical"), (2.3, 51.0), 0,
     {1: GND, 2: "PHI2", 3: "GRANT", 4: "AEN", 5: "nWEN", 6: "VALID", 7: "RUN", 8: "STB_D"},
     "Logic analyser header")


def nets():
    """net name -> list of (ref, pad)"""
    out = {}
    for p in PARTS:
        for pad, net in p["pins"].items():
            out.setdefault(net, []).append((p["ref"], pad))
    return out


if __name__ == "__main__":
    n = nets()
    print("%d parts, %d nets" % (len(PARTS), len(n)))
    for name in sorted(n):
        if len(n[name]) < 2:
            print("  single-pin net:", name, n[name])
    for p in PARTS:
        npins = PINS.get(p["fp"])
        if npins:
            missing = [i for i in range(1, npins + 1) if str(i) not in p["pins"]]
            if missing:
                print("  %s (%s): pins not connected: %s" % (p["ref"], p["value"], missing))
