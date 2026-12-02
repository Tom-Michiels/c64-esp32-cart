"""Turn netlist.py into a structural Verilog module for the timing bench.

  python3 gen_verilog.py [netlist dir] > build/cart.v

Every chip becomes an instance of a model from models.v, connected pin by
pin. Delay limits are the datasheet numbers in facts_chips.md; outputs that
drive the C64 bus get extra delay for its capacitance (BUS_PF).
"""
import os
import re
import sys

src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, src)
import netlist as N  # noqa: E402

BUS_PF = 100.0          # C64 bus capacitance beyond the datasheet's 50 pF test load
BUS = set(N.A + N.D + ["RW"])

# value -> (module, parameters, ns per pF for the output derating)
M = {
    "74HCT574":  ("octal", dict(LATCH=0, PD_MIN=3, PD_MAX=45, EN_MIN=3, EN_MAX=38, DIS_MIN=3, DIS_MAX=38, TSU=25, TH=5), 0.21),
    "74AHCT574": ("octal", dict(LATCH=0, PD_MIN=1, PD_MAX=12, EN_MIN=1, EN_MAX=12.5, DIS_MIN=1, DIS_MAX=11.5, TSU=3.5, TH=2.5), 0.06),
    "74LVC574A": ("octal", dict(LATCH=0, PD_MIN=2.2, PD_MAX=7.0, EN_MIN=1.5, EN_MAX=7.5, DIS_MIN=1.7, DIS_MAX=6.4, TSU=2, TH=1.5), 0),
    "74LVC573A": ("octal", dict(LATCH=1, PD_MIN=1.5, PD_MAX=7.7, EN_MIN=1.5, EN_MAX=7.5, DIS_MIN=1.6, DIS_MAX=6.5, TSU=2, TH=1.5), 0),
    "74HCT273":  ("reg273", dict(PD_MIN=3, PD_MAX=42, TSU=25, TH=3, TREC=25), 0),
    "74AHCT273": ("reg273", dict(PD_MIN=1, PD_MAX=12, TSU=5, TH=1, TREC=3.5), 0),
    "74AHCT74":  ("dual_dff", dict(PD_MIN=1, PD_MAX=10, AS_MIN=1, AS_MAX=13, TSU=5, TH=0.5, TREC=3.5), 0),
    "74AHCT00":  ("quad_gate", dict(KIND=0, TMIN=1, TMAX=9), 0),
    "74AHCT08":  ("quad_gate", dict(KIND=1, TMIN=1, TMAX=9), 0),
    "74HCT32":   ("quad_gate", dict(KIND=2, TMIN=3, TMAX=30), 0),
    "74AHCT32":  ("quad_gate", dict(KIND=2, TMIN=1, TMAX=9), 0),
    "74HCT125":  ("quad_tribuf", dict(ACTIVE=0, PD_MIN=3, PD_MAX=25, EN_MIN=3, EN_MAX=35, DIS_MIN=3, DIS_MAX=33), 0.21),
    "74AHCT125": ("quad_tribuf", dict(ACTIVE=0, PD_MIN=1, PD_MAX=8.5, EN_MIN=1, EN_MAX=8, DIS_MIN=1, DIS_MAX=10), 0.06),
    "74HCT126":  ("quad_tribuf", dict(ACTIVE=1, PD_MIN=3, PD_MAX=30, EN_MIN=3, EN_MAX=31, DIS_MIN=3, DIS_MAX=35), 0),
    "74AHCT126": ("quad_tribuf", dict(ACTIVE=1, PD_MIN=1, PD_MAX=8.5, EN_MIN=1, EN_MAX=8, DIS_MIN=1, DIS_MAX=10), 0),
    "74LVC244A": ("buf244", {}, 0),
    "74AHCT14":  ("hex_inv", dict(TMIN=1, TMAX=9), 0),
    "AS6C4008-55": ("sram512", {}, 0),
    "AS6C62256-55": ("sram32", {}, 0),
}


GAL_SPEED = {"20": (20, 12, 14), "15": (15, 8, 10), "10": (10, 6.5, 4.5), "7": (7.5, 5.5, 3.5)}   # tPD, tCO, tS


def ohms(v):
    m = re.match(r"([\d.]+)([kKR]?)(\d*)$", v)
    mult = 1000.0 if m.group(2) in "kK" and m.group(2) else 1.0
    return float(m.group(1) + ("." + m.group(3) if m.group(3) else "")) * mult


def farads(v):
    m = re.match(r"([\d.]+)([pnu])$", v)
    return float(m.group(1)) * {"p": 1e-12, "n": 1e-9, "u": 1e-6}[m.group(2)]


def gal_module(ref):
    """Behavioural model of one programmable logic chip from gal.py."""
    import gal
    g = gal.GALS[ref]
    outs = g["outputs"]
    pin_of = {net: pin for pin, net in g["inputs"].items()}

    def lit(l):
        neg = l.startswith("!")
        name = l.lstrip("!")
        if name in outs:
            o = outs[name]
            e = ("ri_%s" % name) if o.get("reg") else ("(p%d ^ 1'b%d)" % (o["pin"], 1 if o.get("low") else 0))
        else:
            e = "p%d" % pin_of[name]
        return ("~" if neg else "") + e

    def sop(ts):
        return " | ".join("(" + " & ".join(lit(l) for l in t) + ")" for t in ts) if ts else "1'b1"

    v = ["module gal_%s #(parameter real TPD = 10, parameter real TCO = 6.5, parameter real TS = 4.5)" % ref,
         "    (%s);" % ", ".join("inout p%d" % i for i in range(1, 25))]
    regs = [n for n, o in outs.items() if o.get("reg")]
    if regs:
        v.append("    reg %s;" % ", ".join("ri_" + n for n in regs))
    for name, o in outs.items():
        v.append("    wire f_%s = %s;" % (name, sop(o["terms"])))
        v.append("    wire e_%s = %s;" % (name, sop(o.get("oe") or [])))
        v.append("    reg v_%s, en_%s; real d_%s, t_%s;" % (name, name, name, name))
        if o.get("reg"):
            v.append("    initial begin v_%s = 0; ri_%s = 0; t_%s = -1000; #0.001 d_%s = delay_pick.pick(2, TCO); end" % (name, name, name, name))
            v.append("    always @(f_%s) t_%s = $realtime;" % (name, name))
            v.append("    always @(posedge p1) begin")
            v.append("        if ($realtime - t_%s < TS && $realtime > 100) begin" % name)
            if o.get("sync"):
                # one outcome, the same on the pin and on the feedback line
                v.append("            begin : pick_%s reg r; r = $urandom & 1; v_%s <= #(d_%s) r; ri_%s <= #(1.5) r; end" % (name, name, name, name))
                v.append("            // an asynchronous input caught in transition: either value may result")
                v.append("            tb.sync_events = tb.sync_events + 1;")
            else:
                v.append('            $display("VIOLATION %%m %s set-up: input changed %%.1f ns before the clock at %%.1f", $realtime - t_%s, $realtime);' % (name, name))
                v.append("            v_%s <= #(d_%s) 1'bx; ri_%s <= #(1.5) 1'bx;" % (name, name, name))
            v.append("        end else begin v_%s <= #(d_%s) f_%s; ri_%s <= #(1.5) f_%s; end" % (name, name, name, name, name))
            v.append("    end")
        else:
            v.append("    initial begin v_%s = 0; #0.001 d_%s = delay_pick.pick(3, TPD); end" % (name, name))
            v.append("    always @(f_%s) v_%s <= #(d_%s) f_%s;" % (name, name, name, name))
        v.append("    initial en_%s = 0;" % name)
        v.append("    always @(e_%s) en_%s <= #(d_%s) e_%s;" % (name, name, name, name))
        v.append("    assign p%d = (en_%s === 1'b1) ? (v_%s ^ 1'b%d) : (en_%s === 1'b0) ? 1'bz : 1'bx;"
                 % (o["pin"], name, name, 1 if o.get("low") else 0, name))
    v.append("endmodule")
    return "\n".join(v)


def vname(net):
    return re.sub(r"[^A-Za-z0-9_]", "_", net.replace("+5V", "V5").replace("+3V3", "V33"))


nets = sorted(N.nets())
outside = set()
for p in N.PARTS:
    if p["ref"] in ("CN1", "A1"):               # the edge connector and the dev board are the outside world
        outside.update(p["pins"].values())
ports = [n for n in nets if n in outside and n not in N.POWER_NETS]
inner = [n for n in nets if n not in outside and n not in N.POWER_NETS]
out = ["// Generated by gen_verilog.py from netlist.py (rev %s). Do not edit." % N.REV,
       "`timescale 1ns/1ps", "module cart (%s);" % ", ".join("inout " + vname(n) for n in ports),
       "    supply1 V5, V33, VDEV;", "    supply0 GND;", "    wire %s;" % ", ".join(vname(n) for n in inner)]
gal_modules = []
# Speed grades of the two programmable logic chips. U22 times the end of every
# memory write, so it has to be the 10 ns part; U21 may be the low-power 20 ns one.
grades = {"U21": os.environ.get("GAL_GRADE_A", "20"), "U22": os.environ.get("GAL_GRADE_B", "10")}
for p in N.PARTS:
    ref, val, pins = p["ref"], p["value"], p["pins"]
    if val == "ATF22V10C":
        conn = ", ".join(".p%s(%s)" % (k, vname(v)) for k, v in sorted(pins.items(), key=lambda kv: int(kv[0])))
        tpd, tco, ts = GAL_SPEED[grades[ref]]
        gal_modules.append(gal_module(ref))
        out.append("    gal_%s #(.TPD(%s), .TCO(%s), .TS(%s)) %s (%s);" % (ref, tpd, tco, ts, ref, conn))
    elif val == "74HC1G14":
        # Schmitt inverter behind an RC delay: find the R and C on its input
        node = pins["2"]
        r = next(q for q in N.PARTS if q["ref"].startswith("R") and node in q["pins"].values() and not q["ref"].startswith("RN"))
        c = next(q for q in N.PARTS if q["ref"].startswith("C") and node in q["pins"].values())
        tau = ohms(r["value"]) * farads(c["value"]) * 1e9
        out.append("    rc_schmitt #(.TAU(%.1f)) %s (.a(%s), .y(%s));   // %s, %s" % (tau, ref, vname(node), vname(pins["4"]), r["ref"], c["ref"]))
    elif val in ("BSS138", "2N7002"):
        out.append("    assign (strong0, highz1) %s = (%s === 1'b1) ? 1'b0 : 1'bz;   // %s" % (vname(pins["3"]), vname(pins["1"]), ref))
    elif val in M:
        mod, par, per_pf = M[val]
        par = dict(par)
        if per_pf and any(net in BUS for net in pins.values()):
            for k in ("PD_MAX", "EN_MAX"):
                par[k] = round(par[k] + per_pf * BUS_PF, 1)
        ps = ", ".join(".%s(%s)" % (k, v) for k, v in par.items())
        conn = ", ".join(".p%s(%s)" % (k, vname(v)) for k, v in sorted(pins.items(), key=lambda kv: int(kv[0])))
        out.append("    %s %s%s (%s);" % (mod, "#(%s) " % ps if ps else "", ref, conn))
    elif ref.startswith("RN"):
        rail = pins["1"]
        for k, net in sorted(pins.items(), key=lambda kv: int(kv[0])):
            if k != "1":
                out.append("    assign (weak0, weak1) %s = %s;   // %s" % (vname(net), "1'b1" if rail != N.GND else "1'b0", ref))
    elif re.match(r"R\d+$", ref):
        a, b = pins["1"], pins["2"]
        if a in N.POWER_NETS or b in N.POWER_NETS:
            sig, rail = (b, a) if a in N.POWER_NETS else (a, b)
            if not sig.startswith("LED") and sig != "RW":       # R/W's pull-up is modelled in the bench (slow rise)
                out.append("    assign (weak0, weak1) %s = %s;   // %s" % (vname(sig), "1'b1" if rail != N.GND else "1'b0", ref))
        else:
            out.append("    rtran %s (%s, %s);" % (ref, vname(a), vname(b)))
out.append("endmodule")
print("\n".join(out))
print("\n".join(gal_modules))

# Instance for the bench: buses as vectors, everything else by name.
def tbname(n):
    m = re.match(r"(A|D|MD)(\d+)$", n)
    return "%s[%s]" % (m.group(1), m.group(2)) if m else vname(n)

scalars = [vname(n) for n in ports if not re.match(r"(A|D|MD)\d+$", n)]
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "dut.vh"), "w") as f:
    f.write("// Generated by gen_verilog.py. Do not edit.\n")
    f.write("wire [15:0] A;\nwire [7:0] D, MD;\nwire %s;\n" % ", ".join(scalars))
    f.write("cart dut (%s);\n" % ", ".join(".%s(%s)" % (vname(n), tbname(n)) for n in ports))
