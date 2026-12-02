"""Check netlist.py against pin tables transcribed from the datasheets (pins/*.csv).

  python3 pin_audit.py [netlist dir]

The CSV files were written from the manufacturers' documents by someone who
did not see the design. Here each chip's nets are read through the
datasheet's pin NAMES and compared with what the circuit is meant to be
(the logic equations of the README, restated below as EXPECT).
"""
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..")
sys.path.insert(0, src)
import netlist as N  # noqa: E402

CSV = {"74HCT574": "74HCT574", "74AHCT574": "74HCT574", "74LVC574A": "74LVC574A", "74LVC573A": "74LVC573A",
       "74HCT273": "74HCT273", "74AHCT273": "74HCT273", "74AHCT74": "74AHCT74", "74AHCT00": "74AHCT00",
       "74AHCT08": "74AHCT08", "74HCT32": "74HCT32", "74AHCT32": "74HCT32", "74HCT125": "74HCT125",
       "74AHCT125": "74HCT125", "74HCT126": "74HCT126", "74AHCT126": "74HCT126", "74LVC244A": "74LVC244A",
       "AS6C4008-55": "AS6C4008-55SIN", "AS6C62256-55": "AS6C62256-55SIN",
       "ATF22V10C": "ATF22V10C", "74AHCT14": "74AHCT14", "BSS138": "2N7002", "2N7002": "2N7002"}
problems = []
DIRS = {}


def table(name):
    rows = [r for r in csv.reader(l for l in open(os.path.join(HERE, "pins", name + ".csv")) if not l.startswith("#"))]
    DIRS.update({(name, r[0].strip()): r[2].strip() for r in rows[1:] if r})
    return {r[0].strip(): r[1].strip() for r in rows[1:] if r}


def by_name(ref):
    """datasheet pin name -> net, for one chip of the netlist"""
    p = next(q for q in N.PARTS if q["ref"] == ref)
    t = table(CSV[p["value"]])
    return {t[pin]: net for pin, net in p["pins"].items()}, t, p


def expect(ref, what, got, want):
    if got != want:
        problems.append("%s %s: netlist has %s, expected %s" % (ref, what, got, want))


# ------------------------------------------------------------ supplies
for p in N.PARTS:
    if p["value"] not in CSV:
        continue
    nm, t, _ = by_name(p["ref"])
    if p["value"] in ("ATF22V10C", "BSS138", "2N7002"):
        continue                                    # checked separately below
    rail = N.V33 if "LVC" in p["value"] else N.V5
    for name in ("VCC", "Vcc"):
        if name in t.values():
            expect(p["ref"], "supply pin", nm.get(name), rail)
    for name in ("GND", "Vss"):
        if name in t.values():
            expect(p["ref"], "ground pin", nm.get(name), N.GND)
    missing = sorted((m for m in set(t) - set(p["pins"]) if DIRS.get((CSV[p["value"]], m)) not in ("out", "output")), key=int)   # unused outputs may stay open
    if missing:
        problems.append("%s: pins left unconnected: %s" % (p["ref"], ", ".join("%s (%s)" % (m, t[m]) for m in missing)))

# ------------------------------------------------- registers and latches
MD, A, D, LQ, BK, TQ = N.MD, N.A, N.D, N.LQ, N.BK, N.TQ
REG = {  # ref: (enable, clock, {input net: output net})
    "U1": ("nAEN", "STB_LO", {MD[i]: A[i] for i in range(8)}),
    "U2": ("nAEN", "STB_HI", {MD[i]: A[8 + i] for i in range(8)}),
    "U3": ("nDOE", "STB_D", {MD[i]: D[i] for i in range(8)}),
    "U10": ("TD_OE_N", "LE_D", {D[i]: LQ[i] for i in range(8)}),
    "U11": (N.GND, "LE_TA", {"A0": TQ[0], "A1": TQ[1], "A2": TQ[2], "A3": TQ[3], "A4": TQ[4], "A5": TQ[5], "A8": TQ[6], "RW": TQ[7]}),
    "U20": ("TA_OE_N", "LE_D", {TQ[i]: LQ[7 - i] for i in range(8)}),      # so MD7..MD0 = A0 A1 A2 A3 A4 A5 A8 R/W
    "U13": (N.GND, "STB_BANK", dict([(MD[i], BK[i]) for i in range(6)] + [(MD[6], "IOPG0"), (MD[7], "TRAP1EN")])),
}
for ref, (oe, clk, want) in REG.items():
    nm, t, p = by_name(ref)
    expect(ref, "output enable", nm.get("/OE"), oe)
    expect(ref, "clock", nm.get("CLK", nm.get("LE")), clk)
    expect(ref, "data path", {nm["%dD" % k]: nm["%dQ" % k] for k in range(1, 9)}, want)
nm, t, p = by_name("U12")
expect("U12", "clear", nm.get("/CLR"), "nPOR")
expect("U12", "clock", nm.get("CLK"), "STB_CFG")
expect("U12", "data path", {nm["%dD" % k]: nm["%dQ" % k] for k in range(1, 9)},
       dict(zip(MD, ["EXROM_ON", "GAME_ON", "IRQ_ON", "NMI_ON", "WLEN", "WHEN", "RDMODE", "TRAP2EN"])))

# ------------------------------------------------- programmable logic chips
import gal  # noqa: E402
gal.check()
for ref in ("U21", "U22"):
    t = table("ATF22V10C")
    p = next(q for q in N.PARTS if q["ref"] == ref)
    g = gal.GALS[ref]
    expect(ref, "supply pin", p["pins"].get("24"), N.V5)
    expect(ref, "ground pin", p["pins"].get("12"), N.GND)
    for pin, net in g["inputs"].items():
        if DIRS.get(("ATF22V10C", str(pin))) not in ("input", "bidirectional"):
            problems.append("%s: %s is used as an input on pin %d, which is not one" % (ref, net, pin))
        expect(ref, "pin %d" % pin, p["pins"].get(str(pin)), net)
    for name, o in g["outputs"].items():
        if DIRS.get(("ATF22V10C", str(o["pin"]))) != "bidirectional":
            problems.append("%s: output %s is on pin %d, which cannot be an output" % (ref, name, o["pin"]))
        expect(ref, "pin %d" % o["pin"], p["pins"].get(str(o["pin"])), o["net"])
# what the two chips exchange, and where their clocks come from
expect("U21", "clock", gal.GALS["U21"]["inputs"][1], "nPHI2A")
expect("U22", "clock", gal.GALS["U22"]["inputs"][1], "PHI2B")

# ------------------------------------------------------ clock conditioning
nm, t, p = by_name("U23")
expect("U23", "inverters (in -> out)", sorted((nm["%dA" % k], nm.get("%dY" % k)) for k in range(1, 7)),
       sorted([("PHI2", "nPHI2A"), ("nPHI2A", "PHI2B")] + [(N.GND, None)] * 4))
t = table("74HC1G14")
u24 = next(q for q in N.PARTS if q["ref"] == "U24")["pins"]
expect("U24", "input, ground, output, supply", tuple(u24.get(next(k for k in t if t[k] == n)) for n in ("A", "GND", "Y", "VCC")),
       ("PHI2RC", N.GND, "nPHI2D", N.V5))

# ------------------------------------------------------ drivers and buffers
t = table("2N7002")
q1 = next(q for q in N.PARTS if q["ref"] == "Q1")["pins"]
expect("Q1", "gate, source, drain", tuple(q1[k] for k in sorted(t, key=lambda k: "GSD".index(t[k]))), ("RST_OUT", N.GND, "nRESET"))
nm, t, p = by_name("U14")
expect("U14", "buffers (enable, in, out)", sorted((nm["%dOE" % g], nm["%dA" % g], nm["%dY" % g]) for g in range(1, 5)),
       sorted([("EXROM_ON", N.GND, "nEXROM"), ("GAME_ON", N.GND, "nGAME"), ("IRQ_ON", N.GND, "nIRQ"), ("NMI_ON", N.GND, "nNMI")]))
nm, t, p = by_name("U9")
expect("U9", "first half enable", nm["/1OE"], N.GND)
expect("U9", "second half enable", nm["/2OE"], "BTN_OE_N")
expect("U9", "first half", {nm["1A%d" % k]: nm.get("1Y%d" % k) for k in range(1, 5)},
       {"WRQ": "SQ_WRQ", "VALID": "SQ_VALID", "nDMA": "SQ_NDMA", N.GND: None})
expect("U9", "second half", {nm["2A%d" % k]: nm["2Y%d" % k] for k in range(1, 5)},
       {"nRESET": LQ[0], "BTN1": LQ[1], "BTN2": LQ[2], "BTN3": LQ[3]})

# -------------------------------------------------------------- memories
for ref, oe, we in (("U17", "nROML", "nWR_L"), ("U18", "nROMH", "nWR_H")):
    nm, t, p = by_name(ref)
    expect(ref, "address pins", [nm["A%d" % i] for i in range(19)], A[:13] + BK)
    expect(ref, "data pins", [nm["DQ%d" % i] for i in range(8)], D)
    expect(ref, "CE#, OE#, WE#", (nm["CE#"], nm["OE#"], nm["WE#"]), (N.GND, oe, we))
nm, t, p = by_name("U19")
expect("U19", "address pins", [nm["A%d" % i] for i in range(15)], A[:9] + [N.GND] * 4 + ["IOPG0", N.GND])
expect("U19", "data pins", [nm["DQ%d" % i] for i in range(8)], D)
expect("U19", "CE#, OE#, WE#", (nm["CE#"], nm["OE#"], nm["WE#"]), ("nCE_IO", N.GND, "RW"))

# -------------------------------------------------------- edge connector
def norm(name):
    name = name.strip()
    if name.startswith("/"):
        name = "n" + name[1:]
    return {"R/W": "RW", "+5V": N.V5, "GND": N.GND}.get(name, name)


t = table("c64_expansion_port")
edge = next(q for q in N.PARTS if q["ref"] == "CN1")["pins"]
for pin, name in t.items():
    want = norm(name)
    if want == "DOT CLOCK":
        if pin in edge:
            problems.append("CN1 %s: the dot clock contact should stay unconnected" % pin)
        continue
    expect("CN1", "contact %s (%s)" % (pin, name), edge.get(pin), want)

# ------------------------------------------------------------- dev board
for hdr, mine in (("J1", N.devkit_j1), ("J3", N.devkit_j3)):
    t = table("esp32-s3-devkitc-1_" + hdr)
    for i, name in enumerate(mine):
        doc = t[str(i + 1)].replace("GPIO", "IO")
        doc = {"IO43": "TX", "IO44": "RX"}.get(doc, doc)
        if doc != name:
            problems.append("dev board %s pin %d: netlist assumes %s, Espressif's table says %s" % (hdr, i + 1, name, t[str(i + 1)]))

print("pin audit: %d chips, edge connector and dev board headers checked against %d datasheet tables" %
      (sum(1 for p in N.PARTS if p["value"] in CSV), len(set(CSV.values())) + 3))
for pr in problems:
    print("  MISMATCH " + pr)
print("%d mismatches" % len(problems))
sys.exit(1 if problems else 0)
