"""Static electrical rule checks on netlist.py (no simulation).

  python3 rules_check.py [netlist dir]

Every chip pin gets a role (input, output, three-state output, bidirectional)
and a supply domain; the checks then look at each net:

  A  5 V can reach a pin that does not tolerate it
  B  an input that nothing drives and no resistor holds
  C  two push-pull outputs on one net
  D  current paths into unpowered 5 V chips (C64 off, ESP32 on USB)
  E  ESP32 pins with restrictions, and what their power-up glitch does here
  F  three-state buses: who can drive, and is there a resistor for when nobody does

Exit status 1 when a check of class A, B or C fails.
"""
import os
import re
import sys

src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, src)
import netlist as N  # noqa: E402

IN, OUT, TRI, IO = "in", "out", "tri", "io"


def roles(value, ref=None):
    """pin number -> role, for one chip type (standard pinouts)."""
    r = {}
    v = value
    if v == "ATF22V10C":                    # from the equations: inputs, outputs, three-state outputs
        import gal
        g = gal.GALS[ref]
        r.update({p: IN for p in g["inputs"]})
        r.update({o["pin"]: (TRI if o.get("oe") else OUT) for o in g["outputs"].values()})
        return r
    if v == "74AHCT14":
        r.update({p: IN for p in (1, 3, 5, 9, 11, 13)})
        r.update({p: OUT for p in (2, 4, 6, 8, 10, 12)})
        return r
    if v == "74HC1G14":
        return {2: IN, 4: OUT}
    if v in ("BSS138", "2N7002"):
        return {1: IN, 3: TRI}
    if re.search(r"57[34]", v):
        r.update({1: IN, 11: IN})
        r.update({p: IN for p in range(2, 10)})
        r.update({p: TRI for p in range(12, 20)})
    elif "273" in v:
        r.update({1: IN, 11: IN})
        r.update({p: IN for p in (3, 4, 7, 8, 13, 14, 17, 18)})
        r.update({p: OUT for p in (2, 5, 6, 9, 12, 15, 16, 19)})
    elif re.search(r"T74$", v):
        r.update({p: IN for p in (1, 2, 3, 4, 10, 11, 12, 13)})
        r.update({p: OUT for p in (5, 6, 8, 9)})
    elif re.search(r"T(00|08|32)$", v):
        r.update({p: IN for p in (1, 2, 4, 5, 9, 10, 12, 13)})
        r.update({p: OUT for p in (3, 6, 8, 11)})
    elif re.search(r"T12[56]$", v):
        r.update({p: IN for p in (1, 2, 4, 5, 9, 10, 12, 13)})
        r.update({p: TRI for p in (3, 6, 8, 11)})
    elif "244" in v:
        r.update({p: IN for p in (1, 19, 2, 4, 6, 8, 11, 13, 15, 17)})
        r.update({p: TRI for p in (18, 16, 14, 12, 9, 7, 5, 3)})
    elif v.startswith("AS6C4008"):
        r.update({p: IN for p in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31)})
        r.update({p: IO for p in (13, 14, 15, 17, 18, 19, 20, 21)})
    elif v.startswith("AS6C62256"):
        r.update({p: IN for p in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 21, 22, 23, 24, 25, 26, 27)})
        r.update({p: IO for p in (11, 12, 13, 15, 16, 17, 18, 19)})
    return r


def family(value):
    if value == "ATF22V10C":
        return "GAL"
    if value in ("BSS138", "2N7002"):
        return "FET"
    if value == "74HC1G14":
        return "HCT"                    # 5 V CMOS with input diodes, like HCT for this purpose
    if "LVC" in value:
        return "LVC"
    if "AHCT" in value:
        return "AHCT"
    if "HCT" in value:
        return "HCT"
    if value.startswith("AS6C"):
        return "SRAM"
    return None


# What the C64 does on each expansion-port signal.
C64_DRIVES = {"PHI2": OUT, "BA": OUT, "nIO1": OUT, "nIO2": OUT, "nROML": OUT, "nROMH": OUT, "RW": IO,
              "nDMA": "oc", "nEXROM": "oc", "nGAME": "oc", "nIRQ": "oc", "nNMI": "oc", "nRESET": "oc"}
for n in N.A + N.D:
    C64_DRIVES[n] = IO

findings = {k: [] for k in "ABCDEF"}
nets = N.nets()
parts = {p["ref"]: p for p in N.PARTS}
gpio_of = {net: name for name, net in N.GPIO.items() if name.startswith("IO")}
pull = {}       # net -> list of (rail, ref)
series = {}     # net -> list of (other net, ref)
for p in N.PARTS:
    ref, pins = p["ref"], p["pins"]
    if ref.startswith("RN"):
        for k, net in pins.items():
            if k != "1":
                pull.setdefault(net, []).append((pins["1"], ref))
    elif re.match(r"R\d+$", ref):
        a, b = pins["1"], pins["2"]
        if a in N.POWER_NETS or b in N.POWER_NETS:
            sig, rail = (b, a) if a in N.POWER_NETS else (a, b)
            pull.setdefault(sig, []).append((rail, ref))
        else:
            series.setdefault(a, []).append((b, ref))
            series.setdefault(b, []).append((a, ref))


def always_enabled(p, pad):
    """A three-state output whose enable pin is tied to ground never lets go."""
    v, pad = p["value"], int(pad)
    if re.search(r"57[34]", v):
        return p["pins"].get("1") == N.GND
    if "244" in v:
        return p["pins"].get("1" if pad in (18, 16, 14, 12) else "19") == N.GND
    return False


def pins_on(net):
    """[(ref, pin, role, family)] for chips on a net."""
    out = []
    for ref, pad in nets.get(net, []):
        p = parts[ref]
        fam = family(p["value"])
        if fam:
            role = roles(p["value"], ref).get(int(pad))
            if role == TRI and always_enabled(p, pad):
                role = OUT
            out.append((ref, pad, role, fam))
    return out


def sources_5v(net):
    """Things that can put 5 V on this net."""
    s = []
    for ref, pad, role, fam in pins_on(net):
        if role in (OUT, TRI, IO) and fam in ("HCT", "AHCT", "SRAM", "GAL"):
            s.append("%s.%s output" % (ref, pad))
    if net in C64_DRIVES:
        s.append("C64")
    for rail, ref in pull.get(net, []):
        if rail == N.V5:
            s.append("pull-up %s to 5 V" % ref)
    return s


signal_nets = [n for n in sorted(nets) if n not in N.POWER_NETS]
rc_nodes = {p["pins"]["1"] for p in N.PARTS if p["value"] == "100p"}       # a delay capacitor: the node is defined by its RC

# ---- A: 5 V on pins that do not tolerate it (ESP32 pins)
for net in signal_nets:
    if net in gpio_of:
        s = sources_5v(net)
        if s:
            findings["A"].append("%s (ESP32 %s) can see 5 V from: %s" % (net, gpio_of[net], ", ".join(s)))
        for other, ref in series.get(net, []):
            s = sources_5v(other)
            if s:
                findings["A"].append("%s (ESP32 %s) can see 5 V through %s from: %s" % (net, gpio_of[net], ref, ", ".join(s)))

# ---- B, C, F: drivers and inputs per net
for net in signal_nets:
    ps = pins_on(net)
    ins = [p for p in ps if p[2] in (IN, IO)]
    push = [p for p in ps if p[2] == OUT]
    tri = [p for p in ps if p[2] in (TRI, IO)]
    ext = []
    if net in C64_DRIVES:
        ext.append("C64 (%s)" % C64_DRIVES[net])
    if net in gpio_of:
        ext.append("ESP32 %s" % gpio_of[net])
    for other, ref in series.get(net, []):
        ext.append("via %s from %s" % (ref, other))
    always = bool(push) or any("C64 (out)" in e for e in ext)
    held = bool(pull.get(net)) or any(pull.get(o) for o, _ in series.get(net, [])) or net in rc_nodes
    if len(push) > 1 or (push and tri):
        findings["C"].append("%s: %s" % (net, ", ".join("%s.%s" % (p[0], p[1]) for p in push + tri)))
    if ins and not always:
        who = ", ".join("%s.%s" % (p[0], p[1]) for p in ins)
        drivers = ", ".join(["%s.%s" % (p[0], p[1]) for p in tri] + ext) or "nothing"
        if not tri and not ext and not held:
            findings["B"].append("%s: inputs %s have no driver at all" % (net, who))
        elif not held and net not in C64_DRIVES:     # the C64's own bus and open-collector lines are held by the C64
            findings["F"].append("%s: driven only at times (%s) and no resistor holds it; inputs: %s" % (net, drivers, who))

# ---- D: back-feeding unpowered 5 V chips. HCT and SRAM inputs have a diode to VCC, AHCT inputs do not.
# The ATF22V10C datasheet does not say; it is treated as having one.
for net in signal_nets:
    victims = ["%s.%s" % (p[0], p[1]) for p in pins_on(net) if p[2] in (IN, IO) and p[3] in ("HCT", "SRAM", "GAL")]
    if not victims:
        continue
    src33 = []
    if net in gpio_of and net in N.ESP_OUTPUTS | set(N.MD):
        src33.append("ESP32 %s directly (no current limit)" % gpio_of[net])
    for rail, ref in pull.get(net, []):
        if rail == N.V33:
            src33.append("%s to 3.3 V (about 0.3 mA)" % ref)
    for other, ref in series.get(net, []):
        if any(p[3] == "LVC" and p[2] in (OUT, TRI) for p in pins_on(other)):
            src33.append("3.3 V chip output through %s (about 12 mA)" % ref)
    for other, ref in series.get(net, []):
        if other in gpio_of and other in N.ESP_OUTPUTS:
            src33.append("ESP32 %s through %s (about 3 mA)" % (gpio_of[other], ref))
    if src33:
        findings["D"].append("%s -> %s: %s" % (net, ", ".join(victims), "; ".join(src33)))

# ---- E: ESP32 pin restrictions (ESP32-S3 datasheet, see facts_chips.md section 9)
STRAP = {0: "boot mode (must be high at reset for normal boot)", 3: "JTAG source (ignored with default eFuses)",
         45: "flash voltage (must be low at reset)", 46: "boot mode / ROM messages (must be low at reset)"}
RESERVED = {19: "USB D-", 20: "USB D+", 35: "octal PSRAM", 36: "octal PSRAM", 37: "octal PSRAM", 43: "UART0 TX", 44: "UART0 RX"}
RESERVED.update({g: "module flash" for g in range(26, 33)})
for name, net in sorted(N.GPIO.items(), key=lambda kv: int(kv[0][2:]) if kv[0].startswith("IO") else -1):
    if not name.startswith("IO"):
        continue
    g = int(name[2:])
    if g in RESERVED:
        findings["E"].append("GPIO%d (%s) is reserved for %s" % (g, net, RESERVED[g]))
    if g in STRAP:
        held = ", ".join("%s to %s" % (ref, rail) for rail, ref in pull.get(net, [])) or "no resistor on the board"
        findings["E"].append("GPIO%d (%s) is a strapping pin: %s; here: %s" % (g, net, STRAP[g], held))
    if 1 <= g <= 20:
        others = [("%s.%s" % (p[0], p[1]), p[2]) for p in pins_on(net)]
        fight = [o for o, role in others if role in (OUT, TRI)]
        note = "the ESP32 drives it low for about 60 us at power-up"
        if g >= 18:
            note = "the ESP32 glitches it low and high at power-up"
        if fight:
            findings["E"].append("GPIO%d (%s): %s, against the output of %s" % (g, net, note, ", ".join(fight)))
        elif net.endswith("_N"):
            findings["E"].append("GPIO%d (%s): %s, which is this signal's active level" % (g, net, note))

TITLES = {"A": "5 V reaching pins that do not tolerate it", "B": "inputs with no driver", "C": "outputs shorted together",
          "D": "current into unpowered 5 V chips when the C64 is off and the ESP32 is on",
          "E": "ESP32 pin restrictions and power-up glitches",
          "F": "nets that float when nobody drives them"}
bad = 0
for k in "ABCDEF":
    print("%s. %s: %d" % (k, TITLES[k], len(findings[k])))
    for f in findings[k]:
        print("     " + f)
    if k in "ABC":
        bad += len(findings[k])
sys.exit(1 if bad else 0)
