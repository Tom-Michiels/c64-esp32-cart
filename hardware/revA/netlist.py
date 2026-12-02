"""The cartridge circuit as data: every part, where it sits, and what each pin
connects to. gen_board.py turns this into the KiCad board; gen_docs.py turns
it into the pin tables and BOM. Nothing here depends on KiCad.

Coordinates are millimetres, x to the right, y upwards from the edge that
plugs into the C64 (the finger edge is y = 0). Seen from the component side.
"""

BOARD_W = 68.0          # full width
BOARD_H = 99.0
TONGUE_W = 58.42        # the part that goes into the C64, as on stock cartridges
TONGUE_X = (BOARD_W - TONGUE_W) / 2
TONGUE_H = 26.0         # stays narrow this far up, then the board widens

SO20 = ("Package_SO", "SOIC-20W_7.5x12.8mm_P1.27mm")
SO14 = ("Package_SO", "SOIC-14_3.9x8.7mm_P1.27mm")
C0805 = ("Capacitor_SMD", "C_0805_2012Metric_Pad1.18x1.45mm_HandSolder")
R0805 = ("Resistor_SMD", "R_0805_2012Metric_Pad1.20x1.40mm_HandSolder")
C1206 = ("Capacitor_SMD", "C_1206_3216Metric_Pad1.33x1.80mm_HandSolder")

GND, V5, V33, VDEV = "GND", "+5V", "+3V3", "VDEV"
POWER_NETS = [GND, V5, V33, VDEV]

MD = ["MD%d" % i for i in range(8)]         # shared 8-bit bus from the ESP32
A = ["A%d" % i for i in range(16)]          # C64 address bus
D = ["D%d" % i for i in range(8)]           # C64 data bus
LQ = ["LQ%d" % i for i in range(8)]         # input latch outputs, before the series resistors


def latch574(oe, clk, d, q, vcc):
    """74x574 octal D flip-flop, SOIC-20. d[0] is D1 (pin 2), q[0] is Q1 (pin 19)."""
    pins = {1: oe, 10: GND, 11: clk, 20: vcc}
    for k in range(8):
        pins[2 + k] = d[k]
        pins[19 - k] = q[k]
    return pins


PARTS = []


def part(ref, value, fp, pos, rot, pins, desc):
    PARTS.append(dict(ref=ref, value=value, fp=fp, pos=pos, rot=rot,
                      pins={str(k): v for k, v in pins.items()}, desc=desc))


# ------------------------------------------------------------------ C64 edge
# Top side 1..22 (pin 1 on the left seen from the top, fingers towards you),
# bottom side A..Z directly underneath.
edge = {
    1: GND, 2: V5, 3: V5, 5: "RW", 7: "nIO1", 12: "BA", 13: "nDMA",
    14: D[7], 15: D[6], 16: D[5], 17: D[4], 18: D[3], 19: D[2], 20: D[1], 21: D[0], 22: GND,
    "A": GND, "C": "nRESET", "D": "nNMI", "E": "PHI2",
    "F": A[15], "H": A[14], "J": A[13], "K": A[12], "L": A[11], "M": A[10], "N": A[9], "P": A[8],
    "R": A[7], "S": A[6], "T": A[5], "U": A[4], "V": A[3], "W": A[2], "X": A[1], "Y": A[0], "Z": GND,
}
part("CN1", "C64 expansion port", ("c64doom", "C64_EDGE_44"), (TONGUE_X, 0), 0, edge,
     "Card edge, 2x22 fingers, 2.54 mm pitch")

# ------------------------------------------------------------- bus latches
# Layout idea for the right half, where A0-A7 (bottom fingers) and D0-D7 (top
# fingers) leave the connector at the same place: the data latches sit right
# above the fingers and take the top layer; the address-low lines run up the
# right-hand edge on the bottom layer to U1 further in.
part("U1", "74HCT574", SO20, (56.0, 48.0), -90,
     latch574("nAEN", "STB_LO", MD, A[0:8], V5), "Address low byte onto A0-A7")
part("U2", "74HCT574", SO20, (29.0, 19.5), -90,
     latch574("nAEN", "STB_HI", MD, A[8:16], V5), "Address high byte onto A8-A15")
part("U3", "74HCT574", SO20, (49.2, 19.5), -90,
     latch574("nWEN", "STB_D", MD, D, V5), "Write data onto D0-D7")
# Input latch: captures what the C64 writes to $DE00. Wired bit-reversed
# inside (D1 = D7 ... D8 = D0) so the traces do not cross; Qk drives MD(8-k).
part("U10", "74LVC574A", SO20, (49.2, 34.5), 90,
     latch574("IN_OE_N", "nIO1", D[::-1], LQ[::-1], V33), "C64 data bus to the ESP32 (3.3 V)")

# ------------------------------------------------------------ control logic
part("U4", "74AHCT74", SO14, (11.5, 48.0), -90, {
    1: V5, 2: "Y", 3: "nPHI2", 4: "nRESET", 5: "nGRANT", 6: "GRANT",       # FF1: bus grant
    13: "PHI2", 12: "VALID", 11: "AEN", 10: V5, 9: "RUN",                  # FF2: cycle runs
    7: GND, 14: V5}, "Flip-flops: GRANT, RUN")
part("U5", "74AHCT74", SO14, (23.5, 48.0), -90, {
    1: "nWEN", 2: "KEEP", 3: "STB_D", 4: V5, 5: "VALID",                   # FF1: byte waiting
    13: V5, 12: "BA", 11: "nPHI2", 10: V5, 9: "BAS",                       # FF2: BA, sampled
    7: GND, 14: V5}, "Flip-flops: VALID, BAS")
part("U6", "74AHCT00", SO14, (11.5, 34.0), -90, {
    1: "PHI2", 2: "PHI2", 3: "nPHI2",
    4: "nIO1", 5: "nGRANT", 6: "X",
    9: "X", 10: "KEEP", 8: "Y",
    12: "AEN", 13: "RUN", 11: "nWEN",
    7: GND, 14: V5}, "NAND gates: clock inverter, grant logic, write enable")
part("U7", "74AHCT00", SO14, (23.5, 34.0), -90, {
    1: "GRANT", 2: "BAS", 3: "nGB",
    4: "nGB", 5: "nGB", 6: "GB",
    9: "GB", 10: "PHI2", 8: "nAEN",
    12: "nAEN", 13: "nAEN", 11: "AEN",
    7: GND, 14: V5}, "NAND gates: address enable")
part("U8", "74HCT125", SO14, (12.5, 19.5), -90, {
    1: "nWEN", 2: GND, 3: "RW",
    4: "nGRANT", 5: GND, 6: "nDMA",
    10: "RST_OUT_N", 9: GND, 8: "nRESET",
    13: "NMI_OUT_N", 12: GND, 11: "nNMI",
    7: GND, 14: V5}, "Open-drain drivers: R/W, /DMA, /RESET, /NMI")
part("U9", "74LVC244A", SO20, (37.5, 48.0), -90, {
    1: GND, 19: GND, 10: GND, 20: V33,
    2: "PHI2", 18: "S_PHI2", 4: "VALID", 16: "S_VALID",
    6: "GRANT", 14: "S_GRANT", 8: "BA", 12: "S_BA",
    11: "nRESET", 9: "S_RESET", 13: "RUN", 7: "S_RUN",
    15: GND, 17: GND}, "5 V status signals down to 3.3 V for the ESP32")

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
    "IO12": "STB_LO", "IO13": "STB_HI", "IO14": "STB_D",
    "IO15": "S_PHI2", "IO16": "S_VALID", "IO17": "S_GRANT", "IO18": "S_BA",
    "IO3": "S_RESET", "IO46": "S_RUN",
    "IO1": "KEEP", "IO2": "IN_OE_N", "IO42": "RST_OUT_N", "IO41": "NMI_OUT_N",
    "IO40": "SD_CS", "IO39": "SD_SCK", "IO47": "SD_MOSI", "IO21": "SD_MISO",
}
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
for i in range(8):          # input latch outputs -> MD bus, 220R each
    part("R%d" % (i + 1), "220R", R0805, (33.0 + 1.9 * (i % 4), 37.0 if i < 4 else 32.6), 90,
         {1: LQ[7 - i], 2: MD[7 - i]}, "Series resistor, input latch to MD bus")
part("R9", "4k7", R0805, (21.0, 11.5), 0, {1: V5, 2: "RW"}, "R/W pull-up")
part("R10", "1k", R0805, (60.0, 95.5), 0, {1: V5, 2: "LED_A"}, "Power LED resistor")
part("D2", "LED", ("LED_SMD", "LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder"), (64.0, 95.5), 0,
     {1: GND, 2: "LED_A"}, "Power LED (C64 5 V present)")
part("D1", "SS14", ("Diode_SMD", "D_SMA_Handsoldering"), (51.5, 56.0), 180,
     {1: VDEV, 2: V5}, "Schottky: C64 5 V feeds the dev board, never the other way")

part("RN1", "10k x8", ("Resistor_THT", "R_Array_SIP9"), (8.0, 56.0), 0,
     dict([(1, GND)] + [(2 + i, MD[7 - i]) for i in range(8)]), "MD bus pull-downs")
part("RN2", "10k x4", ("Resistor_THT", "R_Array_SIP5"), (33.0, 56.0), 0,
     {1: GND, 2: "STB_LO", 3: "STB_HI", 4: "STB_D", 5: "KEEP"}, "Strobe and KEEP pull-downs")
part("RN3", "10k x4", ("Resistor_THT", "R_Array_SIP5"), (8.0, 95.5), 0,
     {1: V33, 2: "RST_OUT_N", 3: "NMI_OUT_N", 4: "IN_OE_N", 5: "SD_CS"}, "Pull-ups to 3.3 V")

decoupling = [("C1", "U1", (64.2, 45.5), V5), ("C2", "U2", (37.0, 17.0), V5),
              ("C3", "U3", (57.4, 17.0), V5), ("C4", "U4", (17.4, 46.5), V5),
              ("C5", "U5", (29.4, 46.5), V5), ("C6", "U6", (17.4, 32.5), V5),
              ("C7", "U7", (29.4, 32.5), V5), ("C8", "U8", (18.4, 18.0), V5),
              ("C9", "U9", (45.6, 45.5), V33), ("C10", "U10", (40.9, 39.0), V33)]
for ref, chip, pos, rail in decoupling:
    part(ref, "100n", C0805, pos, 90, {1: rail, 2: GND}, "Decoupling for %s" % chip)
part("C11", "10u", C1206, (10.5, 11.5), 0, {1: V5, 2: GND}, "Bulk, C64 5 V")
part("C12", "10u", C1206, (3.6, 57.5), 90, {1: V33, 2: GND}, "Bulk, 3.3 V")
part("C13", "10u", C1206, (64.5, 57.0), 90, {1: VDEV, 2: GND}, "Bulk, dev board 5 V")

# -------------------------------------------------------------- connectors
part("J4", "SD module", ("Connector_PinHeader_2.54mm", "PinHeader_1x06_P2.54mm_Vertical"), (36.0, 95.5), 90,
     {1: GND, 2: "SD_VCC", 3: "SD_MISO", 4: "SD_MOSI", 5: "SD_SCK", 6: "SD_CS"},
     "Optional microSD breakout: GND VCC MISO MOSI SCK CS")
part("JP1", "SD power", ("Jumper", "SolderJumper-3_P1.3mm_Open_RoundedPad1.0x1.5mm"), (28.0, 95.5), 0,
     {1: V33, 2: "SD_VCC", 3: V5}, "Solder bridge: SD module on 3.3 V (1-2) or 5 V (2-3)")
part("J5", "Debug", ("Connector_PinHeader_2.54mm", "PinHeader_1x08_P2.54mm_Vertical"), (2.6, 51.0), 0,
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
