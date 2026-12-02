"""Write BOM.csv and CONNECTIONS.md from netlist.py (plain Python, no KiCad)."""
import csv
import os
import re

import netlist as N

HERE = os.path.dirname(os.path.abspath(__file__))

# What to buy for each value. Part numbers are examples of the exact logic
# family and package; any manufacturer's equivalent in the same package works.
BUY = {
    "74AHCT574": ("SOIC-20 wide (7.5 mm)", "SN74AHCT574DWR (TI) or 74AHCT574D (Nexperia). Must be AHCT, not HCT"),
    "74AHCT273": ("SOIC-20 wide (7.5 mm)", "SN74AHCT273DWR (TI) or 74AHCT273D (Nexperia). Must be AHCT, not HCT"),
    "74AHCT14":  ("SOIC-14 (3.9 mm)", "74AHCT14D (Nexperia) or SN74AHCT14D (TI)"),
    "74HC1G14":  ("SOT-23-5 (SOT-753)", "74HC1G14GV (Nexperia) or MC74HC1G14DBVT1G (onsemi). Must be HC, not AHC, AHCT or LVC: its switching thresholds set the delay"),
    "ATF22V10C": ("DIP-24, 7.62 mm wide, in a socket",
                  "U22: ATF22V10C-10PU (10 ns). U21: ATF22V10CQZ-20PU (low power; keeps the cartridge well inside "
                  "the C64's 450 mA) or also -10PU. Plus two 24-pin sockets, 7.62 mm wide (Mill-Max 110-44-324-41-001000). "
                  "To be programmed with gal/U21.jed and gal/U22.jed"),
    "BSS138":    ("SOT-23", "BSS138 (onsemi BSS138L or equivalent N-channel, on at 2.75 V gate)"),
    "100p":      ("0603", "100 pF NP0/C0G, 5% or better"),
    "74HCT574":  ("SOIC-20 wide (7.5 mm)", "74HCT574D (Nexperia), SN74HCT574DW (TI)"),
    "74LVC574A": ("SOIC-20 wide (7.5 mm)", "74LVC574AD (Nexperia), SN74LVC574ADW (TI)"),
    "74LVC244A": ("SOIC-20 wide (7.5 mm)", "74LVC244AD (Nexperia), SN74LVC244ADW (TI)"),
    "74AHCT74":  ("SOIC-14 (3.9 mm)", "74AHCT74D (Nexperia), SN74AHCT74D (TI)"),
    "74AHCT00":  ("SOIC-14 (3.9 mm)", "74AHCT00D (Nexperia), SN74AHCT00D (TI)"),
    "74HCT125":  ("SOIC-14 (3.9 mm)", "74HCT125D (Nexperia), SN74HCT125D (TI)"),
    "74HCT126":  ("SOIC-14 (3.9 mm)", "74HCT126D (Nexperia), SN74HCT126D (TI)"),
    "74AHCT08":  ("SOIC-14 (3.9 mm)", "74AHCT08D (Nexperia), SN74AHCT08D (TI)"),
    "74HCT32":   ("SOIC-14 (3.9 mm)", "74HCT32D (Nexperia), SN74HCT32D (TI)"),
    "74HCT273":  ("SOIC-20 wide (7.5 mm)", "74HCT273D (Nexperia), SN74HCT273DW (TI)"),
    "74LVC573A": ("SOIC-20 wide (7.5 mm)", "74LVC573AD (Nexperia), SN74LVC573ADW (TI)"),
    "AS6C4008-55": ("SOP-32, 11.3 mm body (sold as \"450 mil\"), 14.1 mm over the leads",
                    "AS6C4008-55SIN (Alliance) or CY62148ELL-55SXI (Infineon; same package, power, control and data pins, "
                    "checked against its datasheet): 5 V 512K x 8 static RAM, 55 ns"),
    "AS6C62256-55": ("SOP-28, 8.4 mm body (330 mil)",
                     "AS6C62256-55SIN or -55SCN (Alliance): 5 V 32K x 8 static RAM, 55 ns"),
    "100k":      ("0603", "100 kohm"),
    "1u":        ("0603", "1 uF 10 V or more, X5R/X7R"),
    "10k":       ("0603", "10 kohm"),
    "Push button": ("6 x 6 mm SMD tactile switch, gull-wing",
                    "C&K PTS645SK43SMTR92 LFS, or another PTS645S...SMTR92 (6 x 6 mm, gull-wing)"),
    "220R":      ("0603", "220 ohm 1% or 5%"),
    "4k7":       ("0603", "4.7 kohm"),
    "1k":        ("0603", "1 kohm"),
    "100n":      ("0603", "100 nF 16 V or more, X7R"),
    "10u":       ("0603", "10 uF 10 V or more, X5R"),
    "1N4148W":   ("SOD-123", "1N4148W, or any small signal diode in SOD-123. The marked end (cathode) goes to +5V"),
    "SS14":      ("SMA (DO-214AC)", "SS14 Schottky 1 A 40 V. Leave it out to run the dev board from USB only"),
    "LED":       ("0805", "any colour"),
    "10k x8":    ("SIP-9, 2.54 mm", "bussed resistor network, 8 x 10 kohm, pin 1 common (Bourns 4609X-101-103LF)"),
    "SD module": ("1x6 pin header, 2.54 mm", "optional: header for a microSD breakout"),
    "Debug":     ("1x8 pin header, 2.54 mm", "optional: logic analyser header"),
    "SD power":  ("solder jumper", "no part: bridge with solder if the SD header is used"),
    "ESP32-S3-DevKitC-1": ("2 x 1x22 pin socket, 2.54 mm",
                           "ESP32-S3-DevKitC-1-N16R8 clone with pin rows 25.4 mm apart (ARCELI, two USB-C sockets) plus two 1x22 female sockets (Samtec SSW-122-01-T-S)"),
    "C64 expansion port": ("PCB edge", "no part: gold fingers on the board"),
}


def side(p):
    if "decouples" in p and p["ref"] not in N.PLACE:    # placed automatically: same side as its chip
        p = next(q for q in N.PARTS if q["ref"] == p["decouples"])
    return "bottom" if p["side"] == "B" else "top"


def natural(ref):
    m = re.match(r"([A-Z]+)(\d+)", ref)
    return (m.group(1), int(m.group(2)))


def bom():
    groups = {}
    for p in N.PARTS:
        groups.setdefault((p["value"], side(p)), []).append(p["ref"])
    rows = []
    for (value, sd), refs in groups.items():
        pkg, what = BUY[value]
        rows.append((sorted(refs, key=natural), value, pkg, what, sd))
    rows.sort(key=lambda r: (r[4] != "top", natural(r[0][0])))
    with open(os.path.join(HERE, "BOM.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Qty", "Side", "References", "Value", "Package", "Buy"])
        for refs, value, pkg, what, sd in rows:
            w.writerow([len(refs), sd, " ".join(refs), value, pkg, what])
    return rows


def connections(rows):
    out = ["# Connections", "",
           "Generated from `netlist.py` by `gen_docs.py`: this is the schematic in table form.",
           "Net names starting with `n` are active low. `S_` nets are 3.3 V copies for the ESP32.", ""]

    out += ["## Parts", "", "| Qty | Side | References | Value | Package | Buy |", "|---|---|---|---|---|---|"]
    for refs, value, pkg, what, sd in rows:
        out.append("| %d | %s | %s | %s | %s | %s |" % (len(refs), sd, " ".join(refs), value, pkg, what))
    out.append("")

    out += ["## ESP32-S3 pins", "", "| Header pin | ESP32 pin | Net | Direction |", "|---|---|---|---|"]
    outputs = N.ESP_OUTPUTS
    for hdr, names in (("J1", N.devkit_j1), ("J3", N.devkit_j3)):
        for i, name in enumerate(names):
            net = N.GPIO.get(name, "-")
            if net.startswith("MD"):
                d = "out (in while reading U9, U10 or U20)"
            elif net in outputs:
                d = "out"
            elif net.startswith("S_") or net == "SD_MISO":
                d = "in"
            elif net in N.POWER_NETS:
                d = "power"
            else:
                d = "not connected"
            out.append("| %s-%d | %s | %s | %s |" % (hdr, i + 1, name, net, d))
    out.append("")

    out += ["## Registers the ESP32 writes", "",
            "Put the value on MD0-MD7 and pulse the strobe.", "",
            "**Configuration register U12** (strobe `STB_CFG`, all bits 0 after power-on):", "",
            "| MD bit | Net | Meaning when 1 |", "|---|---|---|"]
    meaning = {"EXROM_ON": "pull /EXROM low", "GAME_ON": "pull /GAME low", "IRQ_ON": "pull /IRQ low",
               "NMI_ON": "pull /NMI low", "WLEN": "write cycles also write the ROML RAM (U17)",
               "WHEN": "write cycles also write the ROMH RAM (U18)",
               "RDMODE": "requested bus cycles are reads (captured in U10) instead of writes",
               "TRAP2EN": "accesses to $DF00-$DFFF take the bus (if ARM is high)"}
    for i, bit in enumerate(N.CFG_BITS):
        out.append("| %d | %s | %s |" % (i, bit, meaning[bit]))
    out += ["", "**Bank register U13** (strobe `STB_BANK`, undefined after power-on): MD0-MD5 = ROM bank "
            "(8 KB steps, both ROM RAMs), MD6 = page of the I/O RAM, "
            "MD7 = 1: accesses to $DE00-$DEFF take the bus (if ARM is high).", "",
            "## Bytes the ESP32 reads", "",
            "Set the MD pins to input, pull one output-enable low, read, release.", "",
            "- `BTN_OE_N` low: MD0 = level of the C64's /RESET line (0 = in reset, or C64 off), "
            "MD1-MD3 = push buttons SW1-SW3 (0 = pressed).",
            "- `TD_OE_N` low: U10, the captured data byte, MD0-MD7 = D0-D7.",
            "- `TA_OE_N` low: U20, the captured access: "
            + ", ".join("MD%d = %s" % (7 - i, b) for i, b in enumerate(N.TA_BITS)) + ".", ""]

    out += ["## C64 expansion port", "", "| Finger | Net | | Finger | Net |", "|---|---|---|---|---|"]
    edge = next(p for p in N.PARTS if p["ref"] == "CN1")["pins"]
    top = [str(i) for i in range(1, 23)]
    bottom = list("ABCDEFHJKLMNPRSTUVWXYZ")
    for t, b in zip(top, bottom):
        out.append("| %s | %s | | %s | %s |" % (t, edge.get(t, "-"), b, edge.get(b, "-")))
    out.append("")

    out += ["## Integrated circuits, pin by pin", ""]
    for p in sorted((p for p in N.PARTS if p["ref"].startswith("U")), key=lambda p: natural(p["ref"])):
        out += ["### %s  %s - %s (%s side)" % (p["ref"], p["value"], p["desc"], side(p)), "",
                "| Pin | Net |", "|---|---|"]
        npins = N.PINS.get(p["fp"], max(int(k) for k in p["pins"]))
        for pin in range(1, npins + 1):
            out.append("| %d | %s |" % (pin, p["pins"].get(str(pin), "not connected")))
        out.append("")

    import gal
    out += ["## Programmable logic (U21, U22)", "",
            "From `gal.py`. `!` is NOT, `&` AND, `#` OR; `:=` loads on the rising edge of pin 1; "
            "an active-low pin carries the inverse of its equation.", ""]
    for ref, g in gal.GALS.items():
        out += ["**%s** - %s" % (ref, g["desc"]), "", "| Pin | Net | Equation |", "|---|---|---|"]
        for name, o in g["outputs"].items():
            eq = " # ".join(" & ".join(t) for t in o["terms"])
            oe = (" (driven only while: %s)" % " # ".join(" & ".join(t) for t in o["oe"])) if o.get("oe") else ""
            out.append("| %d | %s | `%s%s %s %s`%s |" % (o["pin"], o["net"], "!" if o.get("low") else "", name,
                                                       ":=" if o.get("reg") else "=", eq, oe))
        out.append("")
    out += ["## Other parts", "", "| Ref | Value | Side | Pins | Purpose |", "|---|---|---|---|---|"]
    for p in sorted((p for p in N.PARTS if not p["ref"].startswith(("U", "CN", "A"))), key=lambda p: natural(p["ref"])):
        pins = ", ".join("%s=%s" % (k, v) for k, v in sorted(p["pins"].items(), key=lambda kv: int(kv[0])))
        out.append("| %s | %s | %s | %s | %s |" % (p["ref"], p["value"], side(p), pins, p["desc"]))
    out.append("")

    out += ["## Nets", "", "| Net | Connected pins |", "|---|---|"]
    for name, pins in sorted(N.nets().items()):
        out.append("| %s | %s |" % (name, ", ".join("%s.%s" % rp for rp in pins)))
    out.append("")
    with open(os.path.join(HERE, "CONNECTIONS.md"), "w") as f:
        f.write("\n".join(out))


if __name__ == "__main__":
    rows = bom()
    connections(rows)
    print("wrote BOM.csv (%d lines) and CONNECTIONS.md" % len(rows))
