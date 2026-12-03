"""The cartridge circuit as data: every part, where it sits, and what
each pin connects to. gen_board.py turns this into the KiCad board;
gen_docs.py turns it into the pin tables and BOM; sim_logic.py simulates the
control logic from it. Nothing here depends on KiCad.

Coordinates are millimetres, x to the right, y upwards from the edge that
plugs into the C64 (the finger edge is y = 0). Seen from the component side.
"""

NAME = "C64 ESP32 cartridge"      # printed on the board and in the docs
LIB = "c64cart"                   # footprint library c64cart.pretty
REV = "D"
BOARD_W = 58.42         # a plain rectangle, as wide as a stock cartridge board
BOARD_H = 100.0
TONGUE_W = BOARD_W
TONGUE_X = 0.0
TONGUE_H = 26.0         # roughly how much of the board ends up inside the C64
CORNER_R = 3.0          # rounded corners at the far end
HOLES = [(3.2, 27.5), (BOARD_W - 3.2, 27.5), (3.1, 97.0), (BOARD_W - 3.1, 97.0)]   # M3 mounting holes
HOLE_KEEPOUT = 3.6      # no copper within this radius of a hole centre: a screw head or stand-off sits there

SO20 = ("Package_SO", "SOIC-20W_7.5x12.8mm_P1.27mm")
SO14 = ("Package_SO", "SOIC-14_3.9x8.7mm_P1.27mm")
SOP32 = ("Package_SO", "SOP-32_11.305x20.495mm_P1.27mm")
SOP28 = ("Package_SO", "SOP-28_8.4x18.16mm_P1.27mm")
DIP24 = ("Package_DIP", "DIP-24_W7.62mm_Socket_LongPads")
SOT23 = ("Package_TO_SOT_SMD", "SOT-23_Handsoldering")
C0603 = ("Capacitor_SMD", "C_0603_1608Metric_Pad1.08x0.95mm_HandSolder")
R0603 = ("Resistor_SMD", "R_0603_1608Metric_Pad0.98x0.95mm_HandSolder")
PINS = {SO20: 20, SO14: 14, SOP32: 32, SOP28: 28, DIP24: 24}

GND, V5, V33, VDEV = "GND", "+5V", "+3V3", "VDEV"
POWER_NETS = [GND, V5, V33, VDEV]

MD = ["MD%d" % i for i in range(8)]         # shared 8-bit bus from the ESP32
A = ["A%d" % i for i in range(16)]          # C64 address bus
D = ["D%d" % i for i in range(8)]           # C64 data bus
LQ = ["LQ%d" % i for i in range(8)]         # capture latch outputs, before the series resistors
BK = ["BK%d" % i for i in range(6)]         # ROM bank: address lines A13-A18 of the ROM RAMs
TQ = ["TQ%d" % i for i in range(8)]         # address capture, between its two stages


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


import gal  # noqa: E402  (the equations of the two programmable logic chips)

PARTS = []


def part(ref, value, fp, pos, rot, pins, desc):
    """pos, rot and the board side are set from the PLACE table further down."""
    PARTS.append(dict(ref=ref, value=value, fp=fp, pos=pos, rot=rot, side="F",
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
part("CN1", "C64 expansion port", (LIB, "C64_EDGE_44"), (TONGUE_X, 0), 0, edge,
     "Card edge, 2x22 fingers, 2.54 mm pitch")

# ------------------------------------------------------------- bus latches
# The address fingers are on the bottom of the board and the data fingers on
# the top, so the address latches sit on the bottom side right above their
# fingers and the data latches on the top side. U1 and U2 are wired
# bit-reversed (D1/Q1 = bit 7) because a chip on the bottom is mirrored.
# 74AHCT: fast enough for the ESP32's strobes (3.5 ns set-up), fast on and
# off the bus, and no input diode to the supply (ESP32 may run with the C64 off).
part("U1", "74AHCT574", SO20, None, 0,
     latch574("nAEN", "STB_LO", MD[::-1], A[7::-1], V5), "Address low byte onto A0-A7")
part("U2", "74AHCT574", SO20, None, 0,
     latch574("nAEN", "STB_HI", MD[::-1], A[15:7:-1], V5), "Address high byte onto A8-A15")
part("U3", "74AHCT574", SO20, None, -90,
     latch574("nDOE", "STB_D", MD, D, V5), "Write data onto D0-D7")
# Capture registers (3.3 V parts, 5 V tolerant inputs). U10 and U20 drive the
# LQ lines, which reach the MD bus through R1-R8; the ESP32 enables one at a time.
part("U10", "74LVC573A", SO20, None, 90,
     latch574("TD_OE_N", "LE_D", D[::-1], LQ[::-1], V33),
     "Data capture: the byte on the C64 data bus at the end of a trapping or read cycle")
TA_BITS = [A[0], A[1], A[2], A[3], A[4], A[5], A[8], "RW"]     # appear on MD7..MD0
part("U11", "74LVC573A", SO20, None, 90,
     latch574(GND, "LE_TA", TA_BITS, TQ, V33),
     "Address capture, first stage: closes when an I/O access is decoded")
part("U20", "74LVC573A", SO20, None, 90,
     latch574("TA_OE_N", "LE_D", TQ, LQ[::-1], V33),
     "Address capture, second stage: keeps the last trapping access for the ESP32")

# ------------------------------------------------------------ control logic
# Two ATF22V10C in sockets; their equations are in gal.py.
part("U21", "ATF22V10C", DIP24, None, 0, gal.pins("U21"), gal.GALS["U21"]["desc"])
part("U22", "ATF22V10C", DIP24, None, 0, gal.pins("U22"), gal.GALS["U22"]["desc"])
# Clock conditioning. U23: Schmitt-trigger inverters; nPHI2A clocks U21 one gate
# delay after PHI2 falls, PHI2B clocks U22 two gate delays after it rises.
# R17/C24 and U24 (a Schmitt inverter with CMOS
# thresholds, which makes the delay predictable) delay PHI2 by 45 to 145 ns
# for the start of the write strobes.
part("U23", "74AHCT14", SO14, None, 0, {
    1: "PHI2", 2: "nPHI2A", 3: "nPHI2A", 4: "PHI2B",
    5: GND, 9: GND, 11: GND, 13: GND, 7: GND, 14: V5},
    "Schmitt inverters: clock for U21, buffered clock for the delay")
part("U24", "74HC1G14", ("Package_TO_SOT_SMD", "SOT-23-5_HandSoldering"), None, 0,
     {2: "PHI2RC", 3: GND, 4: "nPHI2D", 5: V5}, "Schmitt inverter after the delay R17/C24")
part("U14", "74HCT126", SO14, None, 90, {
    1: "EXROM_ON", 2: GND, 3: "nEXROM",
    4: "GAME_ON", 5: GND, 6: "nGAME",
    10: "IRQ_ON", 9: GND, 8: "nIRQ",
    13: "NMI_ON", 12: GND, 11: "nNMI",
    7: GND, 14: V5}, "Open-drain drivers: /EXROM, /GAME, /IRQ, /NMI")
part("Q1", "BSS138", SOT23, None, 0, {1: "RST_OUT", 2: GND, 3: "nRESET"},
     "Pulls the C64's /RESET low when the ESP32 raises RST_OUT")
part("U9", "74LVC244A", SO20, None, -90, {
    1: GND, 10: GND, 20: V33,
    2: "WRQ", 18: "SQ_WRQ", 4: "VALID", 16: "SQ_VALID", 6: "nDMA", 14: "SQ_NDMA", 8: GND,
    # second half: read over the MD bus when BTN_OE_N is low
    19: "BTN_OE_N", 11: "nRESET", 9: LQ[0], 13: "BTN1", 7: LQ[1], 15: "BTN2", 5: LQ[2], 17: "BTN3", 3: LQ[3]},
    "Status to the ESP32: three fast signals direct, /RESET and three buttons via the MD bus")

# -------------------------------------------------- registers set by the ESP32
# Configuration register. Cleared at power-on by R11/C14, never by C64 reset.
# All bits are "1 = on", so the cleared state is "everything off".
CFG_BITS = ["EXROM_ON", "GAME_ON", "IRQ_ON", "NMI_ON", "WLEN", "WHEN", "RDMODE", "TRAP2EN"]
part("U12", "74AHCT273", SO20, None, 90, {
    1: "nPOR", 11: "STB_CFG", 10: GND, 20: V5,
    3: MD[0], 2: CFG_BITS[0], 4: MD[1], 5: CFG_BITS[1], 7: MD[2], 6: CFG_BITS[2], 8: MD[3], 9: CFG_BITS[3],
    13: MD[4], 12: CFG_BITS[4], 14: MD[5], 15: CFG_BITS[5], 17: MD[6], 16: CFG_BITS[6], 18: MD[7], 19: CFG_BITS[7]},
    "Configuration register (MD0-7 = " + ", ".join(CFG_BITS) + ")")
# Bank register: MD0-5 = ROM bank, MD6 = I/O RAM page, MD7 = TRAP1EN.
# Wired bit-reversed. Not cleared at power-on: nothing traps until the ESP32 raises ARM.
part("U13", "74AHCT574", SO20, None, 90,
     latch574(GND, "STB_BANK", MD[::-1], ["TRAP1EN", "IOPG0"] + BK[::-1], V5),
     "Bank register: ROM bank (MD0-5), I/O RAM page (MD6), $DExx traps on (MD7)")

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
# Plug-in ESP32-S3-DevKitC-1 clone with two USB-C sockets (ARCELI, N16R8), to
# the seller's dimension drawing: 44 pins in two rows 25.40 mm apart, its PCB
# 27.94 x 57.15 mm, the first pin 1.91 mm from the PCB end, and the module
# with the antenna reaching 6.24 mm beyond that end (63.39 mm over all).
# Espressif's own DevKitC-1 has rows 22.86 mm apart and does not fit.
# J1 row nearest the logic.
DEVKIT_ROW, DEVKIT_W, DEVKIT_LEN, DEVKIT_END, DEVKIT_ANT = 25.40, 27.94, 57.15, 1.91, 6.24
DEVKIT_X, DEVKIT_Y = 7.33, 62.0
devkit_j1 = ["3V3", "3V3", "RST", "IO4", "IO5", "IO6", "IO7", "IO15", "IO16", "IO17", "IO18",
             "IO8", "IO3", "IO46", "IO9", "IO10", "IO11", "IO12", "IO13", "IO14", "5V", "GND"]
devkit_j3 = ["GND", "TX", "RX", "IO1", "IO2", "IO42", "IO41", "IO40", "IO39", "IO38", "IO37",
             "IO36", "IO35", "IO0", "IO45", "IO48", "IO47", "IO21", "IO20", "IO19", "GND", "GND"]
GPIO = {                     # ESP32 pin -> net
    "3V3": V33, "5V": VDEV, "GND": GND,
    "IO11": MD[0], "IO10": MD[1], "IO9": MD[2], "IO8": MD[3],
    "IO7": MD[4], "IO6": MD[5], "IO5": MD[6], "IO4": MD[7],
    "IO12": "STB_LO", "IO13": "STB_HI", "IO14": "STB_D", "IO46": "STB_BANK", "IO2": "STB_CFG",
    "IO15": "S_WRQ", "IO16": "S_VALID", "IO17": "S_NDMA", "IO18": "E_REL", "IO42": "BTN_OE_N",
    "IO1": "E_ARM", "IO48": "E_FREQ", "IO38": "TD_OE_N", "IO41": "TA_OE_N", "IO3": "RST_OUT",
    # GPIO1-20 are driven low for a moment when the ESP32 powers up: only signals
    # that are inactive when low sit there; the three active-low enables do not.
    "IO40": "SD_CS", "IO39": "SD_SCK", "IO47": "SD_MOSI", "IO21": "SD_MISO",
}
ESP_OUTPUTS = {"STB_LO", "STB_HI", "STB_D", "STB_BANK", "STB_CFG", "E_ARM", "E_FREQ", "E_REL", "TD_OE_N",
               "TA_OE_N", "BTN_OE_N", "RST_OUT", "SD_CS", "SD_SCK", "SD_MOSI"}
devkit = {}
for i, name in enumerate(devkit_j1):
    if name in GPIO:
        devkit["J1_%d" % (i + 1)] = GPIO[name]
for i, name in enumerate(devkit_j3):
    if name in GPIO:
        devkit["J3_%d" % (i + 1)] = GPIO[name]
part("A1", "ESP32-S3-DevKitC-1", (LIB, "ESP32_S3_DEVKITC_254"), (DEVKIT_X, DEVKIT_Y), 0, devkit,
     "ESP32-S3 dev board with PSRAM (N16R8), rows 25.4 mm apart, on two 1x22 pin sockets")

# --------------------------------------------------------------- passives
for i in range(8):          # capture latch outputs -> MD bus, 220R each
    part("R%d" % (i + 1), "220R", R0603, (47.7 + 1.9 * (i % 4), 50.3 if i < 4 else 45.9), 90,
         {1: LQ[7 - i], 2: MD[7 - i]}, "Series resistor, capture latches to MD bus")
part("R10", "1k", R0603, (60.0, 95.5), 0, {1: V5, 2: "LED_A"}, "Power LED resistor")
part("R11", "100k", R0603, (66.0, 81.3), 0, {1: V5, 2: "nPOR"}, "Power-on clear for U12")
part("R12", "10k", R0603, None, 0, {1: "RST_OUT", 2: GND}, "Pull-down: no reset while the ESP32 starts")
part("C14", "1u", C0603, (70.5, 81.3), 0, {1: "nPOR", 2: GND}, "Power-on clear for U12")
# Empties C14 when the supply goes away, so that a quick off-and-on clears U12 as well.
part("D3", "1N4148W", ("Diode_SMD", "D_SOD-123"), None, 0, {1: V5, 2: "nPOR"},
     "Discharges the power-on clear capacitor (cathode, the marked end, to +5V)")
for ref, a, b in (("R14", "SQ_WRQ", "S_WRQ"), ("R15", "SQ_VALID", "S_VALID"), ("R16", "SQ_NDMA", "S_NDMA")):
    part(ref, "220R", R0603, None, 0, {1: a, 2: b}, "Series resistor, status line to the ESP32")
# The programmable logic chips' inputs may have a diode to their supply: 1k limits
# the current if the ESP32 drives them while the C64 is off.
for ref, a, b in (("R18", "E_ARM", "ARM"), ("R19", "E_FREQ", "FREQ"), ("R20", "E_REL", "REL"), ("R21", "STB_D", "VSET")):
    part(ref, "1k", R0603, None, 0, {1: a, 2: b}, "Series resistor, ESP32 to programmable logic")
part("R17", "1k", R0603, None, 0, {1: "PHI2B", 2: "PHI2RC"}, "Delay for the start of write strobes (with C24)")
part("C24", "100p", C0603, None, 0, {1: "PHI2RC", 2: GND}, "Delay for the start of write strobes (NP0/C0G)")
part("D2", "LED", ("LED_SMD", "LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder"), (64.0, 95.5), 0,
     {1: GND, 2: "LED_A"}, "Power LED (C64 5 V present)")
part("D1", "SS14", ("Diode_SMD", "D_SMA_Handsoldering"), (60.5, 56.3), 180,
     {1: VDEV, 2: V5}, "Schottky: C64 5 V feeds the dev board, never the other way")

part("RN1", "10k x8", ("Resistor_THT", "R_Array_SIP9"), (8.0, 56.0), 0,
     dict([(1, GND)] + [(2 + i, MD[7 - i]) for i in range(8)]), "MD bus pull-downs")
part("RN2", "10k x8", ("Resistor_THT", "R_Array_SIP9"), (33.0, 56.0), 0,
     {1: GND, 2: "STB_LO", 3: "STB_HI", 4: "STB_D", 5: "E_ARM", 6: "STB_CFG", 7: "STB_BANK", 8: "E_FREQ", 9: "E_REL"},
     "Pull-downs: strobes and requests stay inactive while the ESP32 starts")
part("RN3", "10k x8", ("Resistor_THT", "R_Array_SIP9"), (8.0, 95.5), 0,
     {1: V33, 2: "BTN1", 3: "BTN2", 4: "BTN3", 5: "TA_OE_N", 6: "TD_OE_N", 9: "SD_CS"},
     "Pull-ups to 3.3 V (two resistors unused)")
part("R13", "10k", R0603, None, 0, {1: V33, 2: "BTN_OE_N"}, "Pull-up: button read enable")
# With a logic chip missing or blank its outputs float. These five would then let the latches
# and the I/O RAM onto the C64's bus, so each is held inactive by a resistor.
for ref, net in (("R22", "nAEN"), ("R23", "nDOE"), ("R24", "nCE_IO"), ("R25", "nWR_H"), ("R26", "nWR_L")):
    part(ref, "10k", R0603, None, 0, {1: V5, 2: net}, "Pull-up: %s stays inactive without the logic chips" % net)
for i in (1, 2, 3):
    part("SW%d" % i, "Push button", ("Button_Switch_SMD", "SW_SPST_PTS645Sx43SMTR92"), None, 0,
         {1: "BTN%d" % i, 2: GND}, "Push button %d for the ESP32 software (pressed = 0)" % i)

# One 100 nF capacitor per chip. gen_board.py puts each one at the end of its
# chip, next to the supply pin, on the same side of the board.
decoupling = [("C1", "U1", V5), ("C2", "U2", V5), ("C3", "U3", V5), ("C4", "U20", V33), ("C5", "U21", V5),
              ("C6", "U22", V5), ("C7", "U23", V5), ("C8", "U24", V5), ("C9", "U9", V33), ("C10", "U10", V33),
              ("C15", "U11", V33), ("C16", "U12", V5), ("C17", "U13", V5), ("C18", "U14", V5),
              ("C21", "U17", V5), ("C22", "U18", V5), ("C23", "U19", V5)]
for ref, chip, rail in decoupling:
    part(ref, "100n", C0603, None, 0, {1: rail, 2: GND}, "Decoupling for %s" % chip)
    PARTS[-1]["decouples"] = chip
part("C11", "10u", C0603, (10.5, 11.5), 0, {1: V5, 2: GND}, "Bulk, C64 5 V")
part("C12", "10u", C0603, (3.6, 57.5), 90, {1: V33, 2: GND}, "Bulk, 3.3 V")
part("C13", "10u", C0603, (67.8, 57.2), 90, {1: VDEV, 2: GND}, "Bulk, dev board 5 V")

# -------------------------------------------------------------- connectors
part("J4", "SD module", ("Connector_PinHeader_2.54mm", "PinHeader_1x06_P2.54mm_Vertical"), (36.0, 95.5), 90,
     {1: GND, 2: "SD_VCC", 3: "SD_MISO", 4: "SD_MOSI", 5: "SD_SCK", 6: "SD_CS"},
     "Optional microSD breakout: GND VCC MISO MOSI SCK CS")
part("JP1", "SD power", ("Jumper", "SolderJumper-3_P1.3mm_Open_RoundedPad1.0x1.5mm"), (28.0, 95.5), 0,
     {1: V33, 2: "SD_VCC", 3: V5}, "Solder bridge: SD module on 3.3 V (1-2) or 5 V (2-3)")
part("J5", "Debug", ("Connector_PinHeader_2.54mm", "PinHeader_1x08_P2.54mm_Vertical"), (2.3, 51.0), 0,
     {1: GND, 2: "PHI2", 3: "nDMA", 4: "nAEN", 5: "nDOE", 6: "VALID", 7: "WRQ", 8: "LE_D"},
     "Logic analyser header")


# ---------------------------------------------------------------- placement
# ref: (x, y, rotation, side). F = top (component side with the dev board),
# B = bottom. Parts not listed here are placed by gen_board.py.
PLACE = {
    "CN1": (0.0, 0.0, 0, "F"),
    # top, near the fingers: clock conditioning, control-line drivers, the data latch
    "U23": (7.7, 19.5, -90, "F"), "U14": (20.5, 19.5, -90, "F"), "U3": (44.4, 19.5, -90, "F"),
    "Q1": (32.5, 21.0, 0, "F"), "R12": (36.3, 21.0, 90, "F"), "C11": (5.7, 11.5, 0, "F"),
    # top, between the fingers and the dev board: the three push buttons in one row,
    # clear of the dev board's antenna, which reaches to about 30 mm
    "SW1": (11.9, 26.7, 0, "F"), "SW2": (22.1, 26.7, 0, "F"), "SW3": (32.3, 26.7, 0, "F"),
    # the dev board along the left edge; nothing but small resistors under it on top
    "A1": (30.5, 38.0, 90, "F"),
    # top, right of the dev board: data capture, status buffer, the two registers ...
    "U10": (37.8, 45.0, 180, "F"), "U9": (37.8, 58.5, 180, "F"), "U13": (37.8, 72.0, 0, "F"), "U12": (37.8, 85.5, 0, "F"),
    # ... then the two programmable logic chips in sockets (pin 1 at the far end),
    # and SD header, power LED and debug header along the edge
    "U21": (45.8, 60.55, 0, "F"), "U22": (45.8, 91.75, 0, "F"),
    "RN3": (56.8, 32.72, 90, "F"), "J4": (56.8, 69.3, 0, "F"), "JP1": (56.8, 73.52, 90, "F"),
    "D2": (56.8, 77.83, 90, "F"), "R10": (56.8, 81.68, -90, "F"),
    # top, far end: two resistor networks and the debug header; on the bottom there,
    # the supply diode and its capacitor
    "RN1": (8.3, 94.5, 0, "F"), "RN2": (8.3, 97.8, 0, "F"), "J5": (32.1, 97.5, 90, "F"),
    "C13": (32.6, 94.6, 0, "B"), "D1": (39.8, 94.6, 0, "B"),
    # bottom, near the fingers: the address latches
    "U2": (24.2, 18.0, -90, "B"), "U1": (44.4, 18.0, -90, "B"),
    # bottom, between the fingers and the dev board: the two address-capture latches
    "U11": (14.2, 30.7, 90, "B"), "U20": (30.4, 30.7, 90, "B"),
    # bottom, under the dev board: the three memories with their pin rows across the
    # board, so that address and data lines run straight from one to the next;
    # each capacitor in the gap below its chip
    "U17": (19.07, 48.0, -90, "B"), "U18": (19.07, 66.5, -90, "B"), "U19": (20.34, 84.5, -90, "B"),
    "C21": (11.1, 38.4, 0, "B"), "C22": (11.1, 57.25, 0, "B"), "C23": (13.6, 76.0, 0, "B"),
    # bottom, under the four chips beside the dev board: their capacitors and resistors
    "C10": (35.0, 39.3, 0, "B"), "C9": (35.0, 52.8, 0, "B"), "C17": (40.6, 77.7, 180, "B"), "C16": (40.6, 91.2, 180, "B"),
    "R13": (36.8, 64.9, 0, "B"),
    "R11": (35.5, 89.0, 0, "B"), "C14": (35.5, 86.5, 0, "B"), "D3": (40.0, 89.0, 180, "B"), "C12": (40.0, 41.5, 90, "B"),
    # bottom, between the socket rows of U21 and U22: delay, series resistors, decoupling
    "C8": (49.6, 36.5, 0, "B"), "U24": (49.6, 39.5, 0, "B"), "R17": (49.6, 42.7, 0, "B"), "C24": (49.6, 45.3, 0, "B"),
    "R18": (49.6, 48.1, 0, "B"), "R19": (49.6, 50.7, 0, "B"), "R20": (49.6, 53.3, 0, "B"), "R21": (49.6, 55.9, 0, "B"),
    "C5": (49.6, 58.7, 0, "B"), "C6": (49.6, 89.85, 0, "B"),
    "R23": (49.6, 66.0, 0, "B"), "R22": (49.6, 68.6, 0, "B"), "R24": (49.6, 74.0, 0, "B"), "R25": (49.6, 76.5, 0, "B"),
    "R26": (49.6, 79.0, 0, "B"),
}
# Neighbouring pads on one signal that gen_board.py joins with a straight track on top
# before the autorouter starts: (part, pin, part, pin).
PRELINKS = [("RN3", "9", "J4", "6")]        # SD_CS: pull-up to the SD header, 3.6 mm apart

# The 5 V backbone, laid by gen_board.py before the autorouter starts: (side, width, points).
# The router on its own strings every 5 V pin on one 0.4 mm track, 150 mm long before it
# reaches the diode that feeds the dev board. This is a 1 mm track instead: from the two
# 5 V fingers up the left edge, round the mounting hole on the bottom, along the left edge
# and the far end to D1. The router hangs the chips on it wherever it is nearest.
# U11 sits 0.6 mm further right than it needs to, and RN1 and RN2 0.3 mm further up, to let it pass.
BACKBONE_NET = V5
BACKBONE = [
    ("F", 1.4, [(5.08, 4.05), (5.08, 9.3)]),                # finger 2, full width
    ("F", 1.4, [(7.62, 4.05), (7.62, 9.3)]),                # finger 3
    ("F", 1.0, [(7.62, 9.3), (5.08, 9.3), (4.84, 11.5), (2.2, 14.14), (2.2, 21.4), (2.2, 22.6)]),   # through C11's pad, to the left edge
    ("B", 1.0, [(2.2, 21.4), (2.2, 22.6)]),                 # joins the two vias on the bottom
    ("B", 0.8, [(2.2, 22.6), (3.2, 22.6), (7.5, 24.9), (7.5, 30.4), (2.2, 35.7)]),      # round the mounting hole, left of U11
    ("B", 1.0, [(2.2, 35.7), (2.2, 91.4), (3.75, 92.95), (41.46, 92.95), (42.3, 92.95), (42.3, 94.6)]),     # left edge, far end, D1's pad
    ("B", 0.4, [(41.46, 91.2), (41.46, 92.95)]),            # C16 onto the backbone
    ("B", 0.4, [(43.6, 92.3), (42.3, 92.95)]),              # ... and up through a via to U12's supply pin,
    ("F", 0.4, [(42.45, 91.22), (43.6, 92.3)]),             #     which sits right above C16 on the other side
]
# Every corner and end above is either on a pad centre (gen_board.py snaps points within 0.3 mm
# of one) or a corner of another piece: the autorouter only sees a connection at such points.
BACKBONE_VIAS = [(2.2, 21.4), (2.2, 22.6), (43.6, 92.3)]
# Read-back resistors R1-R8 and the status-line resistors R14-R16: on top under the
# dev board, each beside the socket pin of its ESP32 line
_j1_y = {GPIO[name]: 38.0 + 2.54 * i for i, name in enumerate(devkit_j1) if name in GPIO}
for p in PARTS:
    if p["ref"] in ["R%d" % i for i in (1, 2, 3, 4, 5, 6, 7, 8, 14, 15, 16)]:
        md = [n for n in p["pins"].values() if n in _j1_y][0]
        x = 27.3 if p["ref"] in ["R%d" % i for i in range(1, 9)] else 24.5    # R14-R16 clear of a ground via below
        PLACE[p["ref"]] = (x, _j1_y[md], 0 if p["pins"]["2"] == md else 180, "F")
for p in PARTS:
    if p["ref"] in PLACE:
        x, y, rot, side = PLACE[p["ref"]]
        p["pos"], p["rot"], p["side"] = (x, y), rot, side
    elif "decouples" not in p:
        raise SystemExit("no placement for " + p["ref"])


def inner_polygon(inset, y_lo=0.0):
    """The board outline pulled in by `inset`, starting at height y_lo, with
    the rounded far corners cut straight. For pours and the router."""
    w, h, r = BOARD_W, BOARD_H, CORNER_R + inset * 0.5
    d = inset
    return [(d, y_lo), (w - d, y_lo), (w - d, h - r), (w - r, h - d), (r, h - d), (d, h - r)]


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
