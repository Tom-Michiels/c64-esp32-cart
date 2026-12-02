"""Check the two programming files gal/U21.jed and gal/U22.jed against gal.py.

This does not trust the assembler. It reads the fuse list of each file,
rebuilds from it what a 22V10 with those fuses does, and compares that with
the equations in gal.py for every combination of the signals involved.

The 22V10 as modelled here (Lattice GAL22V10 / Atmel ATF22V10C data sheets):
  - 5892 fuses: 132 rows of 44 for the AND array, then two bits (S0, S1) for
    each of the ten output cells, then 64 signature bits. Fuse 0 = connected.
  - 44 columns: a true and an inverted line for each of 22 signals, in the
    order pin 1, 23, 2, 22, 3, 21, ... 11, 13. For pins 14-23 the signal is
    the cell's feedback.
  - row 0: asynchronous reset of all registers; row 131: synchronous preset.
    Then for the cells of pins 23 down to 14: one row for the output enable
    and 8, 10, 12, 14, 16, 16, 14, 12, 10, 8 rows that are ORed together.
  - S1 = 0: registered. The register takes the OR at the clock edge; the pin
    carries the register (S0 = 1) or its inverse (S0 = 0); the feedback line
    carries the INVERSE of the register.
    S1 = 1: combinational. The pin carries the OR (S0 = 1) or its inverse
    (S0 = 0); the feedback line carries the level on the pin.

  python3 verify/jed_check.py
"""
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import gal  # noqa: E402

COLS = [1, 23, 2, 22, 3, 21, 4, 20, 5, 19, 6, 18, 7, 17, 8, 16, 9, 15, 10, 14, 11, 13]
CELLS = [23, 22, 21, 20, 19, 18, 17, 16, 15, 14]
SIZE = [8, 10, 12, 14, 16, 16, 14, 12, 10, 8]
NFUSES = 5892


def read_jed(path):
    text = open(path, "rb").read().decode("ascii")
    start, end = text.index("\x02") if "\x02" in text else 0, None
    fuses, default, total, csum = None, 0, None, None
    for field in text.split("*"):
        f = field.strip()
        if f.startswith("QF"):
            total = int(f[2:])
            fuses = [default] * total
        elif f.startswith("F") and f[1:].strip() in ("0", "1"):
            default = int(f[1:])
            if fuses is not None:
                fuses = [default] * total
        elif f.startswith("L"):
            num, bits = f[1:].split(None, 1)
            bits = "".join(bits.split())
            for i, b in enumerate(bits):
                fuses[int(num) + i] = int(b)
        elif f.startswith("C") and len(f) == 5:
            csum = int(f[1:], 16)
    assert total == NFUSES, "%s: %s fuses, expected %d" % (path, total, NFUSES)
    calc = 0
    for i in range(0, total, 8):                    # fuse checksum: bytes, first fuse = bit 0
        calc += sum(b << k for k, b in enumerate(fuses[i:i + 8]))
    assert csum == calc & 0xFFFF, "%s: fuse checksum %04x, file says %04x" % (path, calc & 0xFFFF, csum)
    return fuses


class Chip:
    """What the fuses make of a 22V10."""

    def __init__(self, fuses):
        self.rows = [fuses[r * 44:(r + 1) * 44] for r in range(132)]
        self.signature = fuses[5828:5892]
        self.s0 = {p: fuses[5808 + 2 * i] for i, p in enumerate(CELLS)}
        self.s1 = {p: fuses[5809 + 2 * i] for i, p in enumerate(CELLS)}
        self.oe_row, self.or_rows = {}, {}
        r = 1
        for p, n in zip(CELLS, SIZE):
            self.oe_row[p] = r
            self.or_rows[p] = list(range(r + 1, r + 1 + n))
            r += 1 + n
        assert r == 131
        self.lits = [self.literals(r) for r in range(132)]      # a row with every line connected is never true
        self.dead = [any((p, False) in l and (p, True) in l for p, _ in l) for l in self.lits]

    def literals(self, row):
        """[(pin, inverted)] of the connected lines of a row"""
        return [(COLS[c // 2], c % 2 == 1) for c, f in enumerate(self.rows[row]) if f == 0]

    def used_pins(self):
        return {p for r in range(132) if not self.dead[r] for p, _ in self.lits[r]}

    def product(self, row, line):
        return not self.dead[row] and all(line[p] != inv for p, inv in self.lits[row])

    def evaluate(self, pin, reg):
        """pin: level on each input pin and on each combinational cell's pin; reg: register contents.
        Returns per cell: (value of the OR, output enabled)."""
        line = dict(pin)
        for p in CELLS:
            if self.s1[p] == 0:
                line[p] = not reg[p]                # registered: the feedback line is the inverted register
        out = {p: (any(self.product(r, line) for r in self.or_rows[p]), self.product(self.oe_row[p], line))
               for p in CELLS}
        return out, self.product(0, line), self.product(131, line)


def check(ref, fuses=None):
    """Compare one chip with gal.py. With `fuses` given (the self-test), stay quiet and return the verdict."""
    g = gal.GALS[ref]
    quiet = fuses is not None
    chip = Chip(fuses if quiet else read_jed(os.path.join(HERE, "..", "gal", ref + ".jed")))
    outs = g["outputs"]
    by_pin = {o["pin"]: (name, o) for name, o in outs.items()}
    in_pin = {net: pin for pin, net in g["inputs"].items()}
    problems = []

    # cell configuration
    for p in CELLS:
        if p in by_pin:
            name, o = by_pin[p]
            if chip.s1[p] != (0 if o.get("reg") else 1):
                problems.append("pin %d %s: registered/combinational bit wrong" % (p, name))
            if chip.s0[p] != (0 if o.get("low") else 1):
                problems.append("pin %d %s: polarity bit wrong" % (p, name))
        elif chip.s1[p] != 1:
            problems.append("pin %d is an input but its cell is set to registered (feedback would not come from the pin)" % p)

    # the signals either side talks about
    wanted = set()
    for o in outs.values():
        for t in o["terms"] + (o.get("oe") or []):
            for lit in t:
                n = lit.lstrip("!")
                wanted.add(outs[n]["pin"] if n in outs else in_pin[n])
    pins = sorted(wanted | chip.used_pins())
    stray = sorted(chip.used_pins() - wanted)
    if stray:
        problems.append("the fuses use pins that the equations do not: %s" % stray)

    def gal_value(terms, level):
        return any(all(level[l.lstrip("!")] != l.startswith("!") for l in t) for t in terms)

    cases = 0
    for bits in itertools.product((False, True), repeat=len(pins)):
        v = dict(zip(pins, bits))
        # gal.py's view: every input net by name, every own output by its logical value
        level = {net: v.get(pin, False) for net, pin in in_pin.items()}
        pin_level, reg = {p: v.get(p, False) for p in range(1, 24)}, {}
        for name, o in outs.items():
            x = v.get(o["pin"], False)
            if o.get("reg"):
                level[name] = x                     # x is the register
                reg[o["pin"]] = x
            else:
                level[name] = (not x) if o.get("low") else x    # x is the pin
        for p in CELLS:
            reg.setdefault(p, False)
        got, ar, sp = chip.evaluate(pin_level, reg)
        if ar or sp:
            problems.append("asynchronous reset or synchronous preset can become active")
            break
        for p in CELLS:
            value, enabled = got[p]
            if p not in by_pin:
                if enabled:
                    problems.append("pin %d is an input but its output can be enabled" % p)
                continue
            name, o = by_pin[p]
            want = gal_value(o["terms"], level)
            want_oe = gal_value(o["oe"], level) if o.get("oe") else True
            if value != want:
                problems.append("pin %d %s: logic differs, e.g. for %s" % (p, name, {k: int(b) for k, b in v.items()}))
            if enabled != want_oe:
                problems.append("pin %d %s: output enable differs" % (p, name))
        cases += 1
        if len(problems) > 5:
            break
    if quiet:
        return not problems
    bits = chip.signature
    sig = "".join(chr(sum(b << (7 - k) for k, b in enumerate(bits[i:i + 8]))) for i in range(0, 64, 8))
    print("%s: %d output cells, %d input cells, %d signals, %d combinations compared; signature %r; %d problems"
          % (ref, len(by_pin), len(CELLS) - len(by_pin), len(pins), cases, sig.rstrip("\x00"), len(problems)))
    for p in dict.fromkeys(problems):
        print("  PROBLEM " + p)
    return not problems


def self_test(ref, n=60):
    """A check that cannot fail proves nothing: damage one fuse at a time and see whether it is noticed.
    Only fuses that matter are tried: a line of a row in use, or a configuration bit."""
    import random
    rnd = random.Random(1)
    good = read_jed(os.path.join(HERE, "..", "gal", ref + ".jed"))
    chip = Chip(good)
    live = [r * 44 + c for r in range(132) if not chip.dead[r] for c in range(44)] + list(range(5808, 5828))
    missed = []
    for f in rnd.sample(live, n):
        bad = list(good)
        bad[f] ^= 1
        if check(ref, bad):
            missed.append(f)
    # A fault that is not noticed leaves the logic the same for every combination: it adds a
    # signal to a term whose other half a second term already covers (a*b*c + a*/c = a*b + a*/c).
    print("%s self-test: %d single-fuse faults injected, %d noticed, %d without effect on the logic%s"
          % (ref, n, n - len(missed), len(missed), "" if not missed else " (fuses %s)" % missed))
    return len(missed) <= n // 5        # terms that only prevent a glitch (TRIG's last two) are redundant on purpose


if __name__ == "__main__":
    ok = all([check(ref) for ref in gal.GALS])
    ok = all([self_test(ref) for ref in gal.GALS]) and ok
    sys.exit(0 if ok else 1)
