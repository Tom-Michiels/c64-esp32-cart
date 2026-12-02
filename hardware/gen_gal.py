"""Write the source files for the two programmable logic chips from gal.py.

  python3 gen_gal.py        -> gal/U21.pld, gal/U22.pld

The format is the one GALasm and galette read (GAL22V10; the ATF22V10C is
programmed with the same fuse map). Then assemble them to JEDEC files:

  cargo install galette            (once; https://github.com/simon-frankau/galette)
  cd gal && galette U21.pld && galette U22.pld
  python3 verify/jed_check.py      compares the fuses with gal.py

and burn the two chips with a universal programmer.

In these files a name on the right-hand side means the level on that pin.
An active-low output is written "/NAME = ...", and where the equations in
gal.py use such an output as an input it appears here as "/NAME".
"""
import os

import gal

HERE = os.path.dirname(os.path.abspath(__file__))


def pin_name(net):
    """The assemblers take letters and digits only, eight at most: LE_D becomes LED."""
    name = {"+5V": "VCC"}.get(net, net).replace("_", "")
    assert name.isalnum() and len(name) <= 8, net
    return name


def write(ref):
    g = gal.GALS[ref]
    outs = g["outputs"]
    pins = gal.pins(ref)
    names = [pin_name(pins.get(i, "NC")) for i in range(1, 25)]
    # an unused pin must still have a unique-enough name for the assemblers
    names = [("NC" if n == "GND" and i != 11 else n) for i, n in enumerate(names)]   # a grounded spare input is not "GND" to the assembler

    def lit(l):
        neg = l.startswith("!")
        name = l.lstrip("!")
        if name in outs:                                  # own output: its pin, corrected for polarity
            o = outs[name]
            if o.get("low"):
                neg = not neg
            name = o["net"]
        return ("/" if neg else "") + pin_name(name)

    def sop(ts):
        return "\n      + ".join(" * ".join(lit(l) for l in t) for t in ts)

    used = [n for n in names if n != "NC"]
    assert len(set(used)) == len(used), "two pins with the same name"
    lines = ["GAL22V10", ref, "", " ".join(names[:12]), " ".join(names[12:]), ""]
    for name, o in outs.items():
        suffix = ".R" if o.get("reg") else ".T" if o.get("oe") else ""      # .T: output with its own enable term
        lhs = ("/" if o.get("low") else "") + pin_name(o["net"]) + suffix
        lines.append("%s = %s" % (lhs, sop(o["terms"])))
        if o.get("oe"):
            lines.append("%s.E = %s" % (pin_name(o["net"]), sop(o["oe"])))
        lines.append("")
    lines += ["DESCRIPTION", "", "%s: %s" % (ref, g["desc"]), "C64 ESP32 cartridge. Generated from gal.py; do not edit.", ""]
    os.makedirs(os.path.join(HERE, "gal"), exist_ok=True)
    path = os.path.join(HERE, "gal", ref + ".pld")
    open(path, "w").write("\n".join(lines))
    return path


if __name__ == "__main__":
    gal.check()
    for ref in gal.GALS:
        print("wrote", os.path.relpath(write(ref), HERE))
