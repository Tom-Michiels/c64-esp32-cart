"""The control logic of rev D: two ATF22V10C programmable logic chips.

This file is the single source for their equations. From it come
  - the pin connections in netlist.py,
  - the chip models in both simulators (sim/gen_cmodel.py, verify/gen_verilog.py),
  - the source files for the GAL assembler (gen_gal.py).

Each output is a sum of products. A term is a list of literals; "!" negates.
A literal is either the net on one of the chip's pins, or the name of one
of the chip's own outputs:
  - a registered output feeds back its register,
  - a combinational output feeds back the level on its pin.
"low" means the pin carries the inverse of the equation (active-low signal).
"sync" marks a register that samples a signal from the ESP32 or the video
chip, which may change at any moment: either outcome of such a sample is
acceptable, and the result is not used for half a clock cycle.
Registers load on the rising edge of pin 1.

How the logic works is described in README.md ("How it works").
"""

# 22V10: pin 1 clock/input, 2-11 and 13 inputs, 14-23 input/output cells.
INPUT_PINS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13]
CELL_PINS = [14, 15, 16, 17, 18, 19, 20, 21, 22, 23]
TERMS_PER_PIN = {14: 8, 15: 10, 16: 12, 17: 14, 18: 16, 19: 16, 20: 14, 21: 12, 22: 10, 23: 8}

# A requested cycle is running when the request flip-flop (REQT, toggled when
# a request is accepted at the rising clock edge) differs from its copy
# (ACKT, taken at the falling edge). Written out both ways round:
REQ1, REQ2 = ["REQT", "!ACKT"], ["!REQT", "ACKT"]
WRITE1 = REQ1 + ["!RDMODE", "!REL", "PHI2"]             # ... and it is a write, clock high
WRITE2 = REQ2 + ["!RDMODE", "!REL", "PHI2"]
READ1 = REQ1 + ["RDMODE", "!REL", "PHI2"]               # ... and it is a read
READ2 = REQ2 + ["RDMODE", "!REL", "PHI2"]

GALS = {
    # ---------------------------------------------------------------- U21
    # Bus control. Clocked by nPHI2A: its registers change a few ns after
    # PHI2 has fallen, so every signal they gate with PHI2 is clean.
    "U21": {
        "desc": "GAL A: bus grant, address and data enables, R/W, capture latch enable",
        "inputs": {1: "nPHI2A", 2: "PHI2", 3: "BA", 4: "TRIG", 5: "REL", 6: "FREQ", 7: "nRESET",
                   8: "ARM", 9: "RDMODE", 10: "WSTB", 11: "REQT",
                   13: "GND"},          # unused
        "outputs": {
            # The bus is granted (and /DMA pulled low):
            "GRANT": dict(pin=23, net="nDMA", low=True, reg=True, sync=True, oe=[["GRANT"]], terms=[
                ["PEND", "!TRIG", "ARM"],               # the cycle after the last trapping access
                ["FREQ", "!nRESET"],                    # the ESP32 asks while the C64 is in reset
                # ... or the VIC has had BA low for three cycles, and the cycle that just ended was
                # not a CPU write (R/W, read on this chip's own R/W pin while it is not driving it):
                # the 6510 finishes up to three writes after BA falls, and with a video chip whose
                # BA changes before the clock edge the third sample comes one cycle early.
                ["FREQ", "!BA", "!B1", "!B2", "!RWLOW"],
                ["GRANT", "REQT", "ACKT"],              # held while no requested cycle is ending ...
                ["GRANT", "!REQT", "!ACKT"],
                ["GRANT", "!REL"],                      # ... or it ends without REL set
            ]),
            "PEND": dict(pin=22, net="PEND", reg=True, terms=[["TRIG", "!GRANT", "ARM"]]),
            "B1": dict(pin=21, net="BAS1", reg=True, sync=True, terms=[["BA"]]),    # BA one and two cycles ago
            "B2": dict(pin=20, net="BAS2", reg=True, terms=[["B1"]]),
            # Follows REQT when the requested cycle has done its work. A write, or the releasing
            # cycle, always has. A read counts only if the latches were on the bus (B1) and BA is
            # high at the end of the cycle: the C64's address decoder sends reads from $D000-$DFFF
            # to the RAM underneath while BA is low. Otherwise the request stays up and the read
            # is made again in the next cycle that qualifies. (If the video chip changes BA
            # before this clock edge rather than after it, a good read is now and then made twice.)
            "ACKT": dict(pin=19, net="ACKT", reg=True, sync=True, terms=[
                ["REQT", "!RDMODE"], ["REQT", "REL"], ["REQT", "B1", "BA"],
                ["ACKT", "RDMODE", "!REL", "!B1"], ["ACKT", "RDMODE", "!REL", "!BA"]]),
            # A requested cycle is running (status for the ESP32, and clears the byte-waiting flag)
            "WRQ": dict(pin=18, net="WRQ", terms=[REQ1, REQ2]),
            # Address latches on the bus: CPU half of every granted cycle the VIC does not want,
            # and for as long as a write strobe is still active
            "AEN": dict(pin=17, net="nAEN", low=True, terms=[["GRANT", "B1", "PHI2"], ["GRANT", "B1", "WSTB"]]),
            # Data latch on the bus
            "DOE": dict(pin=16, net="nDOE", low=True, terms=[WRITE1, WRITE2, ["GRANT", "WSTB"]]),
            # R/W: driven for the whole grant, low in the write phase
            "RWLOW": dict(pin=15, net="RW", low=True, oe=[["GRANT"]], terms=[WRITE1, WRITE2, ["GRANT", "WSTB"]]),
            # Capture latches open: during a trapping access, or during a requested read cycle.
            # They close when the clock falls and keep the last such cycle.
            "LED": dict(pin=14, net="LE_D", terms=[["PHI2", "TRIG"], READ1, READ2]),
        },
    },
    # ---------------------------------------------------------------- U22
    # Decoding, strobes and request intake. Clocked by PHI2B: its one register
    # changes a few ns after PHI2 has risen.
    "U22": {
        "desc": "GAL B: trap detection, request intake, memory write strobes, I/O RAM select",
        "inputs": {1: "PHI2B", 2: "PHI2", 3: "nPHI2D", 4: "nIO1", 5: "nIO2", 6: "nDMA", 7: "WLEN",
                   8: "WHEN", 9: "VSET", 10: "TRAP1EN", 11: "TRAP2EN", 13: "nDOE", 14: "BAS1", 15: "WRQ"},
        "outputs": {
            # Toggles when a waiting byte is accepted: the bus is ours in this cycle, and no
            # earlier request is still running (WRQ). VALID is set by the ESP32 at any moment,
            # so this register can hesitate; VALID's last term gives it time to settle.
            "REQT": dict(pin=23, net="REQT", reg=True, sync=True, terms=[
                ["REQT", "!VALID"], ["REQT", "nDMA"], ["REQT", "!BAS1"], ["REQT", "WRQ"],
                ["!REQT", "VALID", "!nDMA", "BAS1", "!WRQ"]]),
            # A trapping access is on the bus (only while the bus is not granted). A latch: open
            # while the clock is high, then holding what it saw when the clock fell until the
            # delayed clock falls too. U21 samples it in that time, so what counts is /IO1 and
            # /IO2 at the falling clock edge, as for any I/O chip, and a short false select after
            # the edge is not seen. The last two terms only keep the output steady at the edge.
            "TRIG": dict(pin=22, net="TRIG", terms=[
                ["!nIO1", "TRAP1EN", "nDMA", "PHI2"], ["!nIO2", "TRAP2EN", "nDMA", "PHI2"],
                ["TRIG", "!PHI2", "!nPHI2D"],
                ["!nIO1", "TRAP1EN", "nDMA", "TRIG", "!nPHI2D"], ["!nIO2", "TRAP2EN", "nDMA", "TRIG", "!nPHI2D"]]),
            # Byte waiting: set by the data strobe, only while granted. Cleared when its cycle
            # runs, and then not before the delayed clock: REQT has settled by that time.
            "VALID": dict(pin=21, net="VALID", terms=[
                ["VSET", "!nDMA"], ["VALID", "!nDMA", "!WRQ"], ["VALID", "!nDMA", "!PHI2"],
                ["VALID", "!nDMA", "nPHI2D"]]),
            # Write strobes: start after the address is on the bus (PHI2D), end with the clock
            "WSTB": dict(pin=20, net="WSTB", terms=[["!nDOE", "PHI2", "!nPHI2D"]]),
            "WRL": dict(pin=19, net="nWR_L", low=True, terms=[["!nDOE", "PHI2", "!nPHI2D", "WLEN"]]),
            "WRH": dict(pin=18, net="nWR_H", low=True, terms=[["!nDOE", "PHI2", "!nPHI2D", "WHEN"]]),
            # I/O RAM selected: inside the same window, so its writes end with the clock too
            "CEIO": dict(pin=17, net="nCE_IO", low=True, terms=[["!nIO1", "PHI2", "!nPHI2D"], ["!nIO2", "PHI2", "!nPHI2D"]]),
            # Address capture, first stage: open in the clock-high phase until an I/O access is decoded
            "LEA": dict(pin=16, net="LE_TA", terms=[["PHI2", "nIO1", "nIO2"]]),
        },
    },
}


def pins(ref):
    """pin number -> net, for netlist.py"""
    g = GALS[ref]
    p = {12: "GND", 24: "+5V"}
    p.update(g["inputs"])
    for o in g["outputs"].values():
        p[o["pin"]] = o["net"]
    return p


def check():
    for ref, g in GALS.items():
        used = set(g["inputs"])
        for name, o in g["outputs"].items():
            assert o["pin"] in CELL_PINS and o["pin"] not in used, (ref, name, "pin")
            used.add(o["pin"])
            assert len(o["terms"]) <= TERMS_PER_PIN[o["pin"]], (ref, name, "too many product terms")
            known = set(g["inputs"].values()) | set(g["outputs"])
            assert not (set(g["inputs"].values()) - {"GND"}) & set(g["outputs"]), (ref, "an input net is named like an output")
            for t in o["terms"] + (o.get("oe") or []):
                for lit in t:
                    assert lit.lstrip("!") in known, (ref, name, lit)
        for pin in g["inputs"]:
            assert pin in INPUT_PINS or pin in CELL_PINS, (ref, pin)
    return True


if __name__ == "__main__":
    check()
    for ref, g in GALS.items():
        print("%s  %s" % (ref, g["desc"]))
        print("   inputs: " + ", ".join("%d=%s" % kv for kv in sorted(g["inputs"].items())))
        for name, o in g["outputs"].items():
            eq = " # ".join(" & ".join(t) for t in o["terms"])
            print("   pin %2d %-7s %s%s %s %s" % (o["pin"], o["net"], "!" if o.get("low") else "", name,
                                               ":=" if o.get("reg") else "=", eq))
