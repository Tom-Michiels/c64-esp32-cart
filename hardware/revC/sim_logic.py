"""Gate-level simulation of the cartridge's control logic (U4-U8, U15, U16).

The gates and flip-flops are wired exactly as netlist.py says, so a wiring
mistake there shows up here. Each part has a propagation delay; the C64 side
(PHI2, BA, accesses to $DE00-$DFFF) and an "ESP32" that follows the firmware
rules with sloppy timing are simulated around it. It checks that:
  - /DMA only changes while PHI2 is low (except when the ESP32 forces it)
  - a write cycle (nWEN low) always spans one whole PHI2-high phase
  - every byte the ESP32 strobes produces exactly one write cycle
  - no write cycle starts while the VIC has asked for the bus (BA low)
  - an I/O access traps (grants the bus) exactly when it should: $DExx and
    $DFxx each only if enabled, nothing while KEEP is low
  - after a trap the address latch stays closed and the data latch is not
    clocked again until the bus is released (unless read mode is on)
  - the RAM write strobes follow the write cycle only when selected

This tests the logic, not the analogue timing on a real bus.
"""
import heapq
import random
import sys

import netlist as N

CYCLE, HIGH = 1015.0, 500.0          # PAL: about 985 kHz, PHI2 high for about half
DELAY = {"74AHCT00": 5.0, "74AHCT08": 5.0, "74HCT32": 11.0, "74AHCT74": 6.5}   # typical, ns


class Sim:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.t = 0.0
        self.q = []
        self.n = 0
        self.sig = {}
        self.watch = {}

    def set(self, net, val, delay=0.0):
        self.n += 1
        heapq.heappush(self.q, (self.t + delay, self.n, net, val))

    def on(self, net, fn):
        self.watch.setdefault(net, []).append(fn)

    def run(self, until):
        while self.q and self.q[0][0] <= until:
            self.t, _, net, val = heapq.heappop(self.q)
            old = self.sig.get(net)
            if old == val:
                continue
            self.sig[net] = val
            for fn in self.watch.get(net, []):
                fn(net, old, val)
        self.t = until


def build(sim):
    """Instantiate the control logic chips from the netlist."""
    parts = {p["ref"]: p for p in N.PARTS}
    s = sim.sig

    def const(net):
        return 1 if net == N.V5 else 0 if net == N.GND else None

    def val(net):
        c = const(net)
        return c if c is not None else s.get(net, 0)

    def gate(ref, fn, a, b, y):
        p = parts[ref]["pins"]
        na, nb, ny = p[str(a)], p[str(b)], p[str(y)]
        d = DELAY[parts[ref]["value"]]
        def upd(*_):
            sim.set(ny, fn(val(na), val(nb)), d)
        for net in {na, nb}:
            sim.on(net, upd)
        upd()

    def dff(ref, clr, d, clk, pre, q, nq):
        p = parts[ref]["pins"]
        nclr, nd, nclk, npre, q_net = p[str(clr)], p[str(d)], p[str(clk)], p[str(pre)], p[str(q)]
        nq_net = p.get(str(nq))
        delay = DELAY[parts[ref]["value"]]
        def out(v):
            sim.set(q_net, v, delay)
            if nq_net:
                sim.set(nq_net, 1 - v, delay)
        def asyn(*_):
            if not val(nclr):
                out(0)
            elif not val(npre):
                out(1)
        def clock(net, old, new):
            if old == 0 and new == 1 and val(nclr) and val(npre):
                out(val(nd))
        sim.on(nclk, clock)
        for net in (nclr, npre):
            if const(net) is None:
                sim.on(net, asyn)
        out(sim.rng.randint(0, 1))              # power-up state is unknown
        asyn()

    fns = {"74AHCT00": lambda a, b: 0 if (a and b) else 1,
           "74AHCT08": lambda a, b: 1 if (a and b) else 0,
           "74HCT32": lambda a, b: 1 if (a or b) else 0}
    for ref in ("U6", "U7", "U15", "U16"):
        fn = fns[parts[ref]["value"]]
        for a, b, y in ((1, 2, 3), (4, 5, 6), (9, 10, 8), (12, 13, 11)):
            gate(ref, fn, a, b, y)
    for ref in ("U4", "U5"):
        dff(ref, 1, 2, 3, 4, 5, 6)
        dff(ref, 13, 12, 11, 10, 9, 8)

    # U8 gate 4 (74HCT125) with pull-up R12: output follows the input while
    # its enable is low, and floats high otherwise.
    p = parts["U8"]["pins"]
    noe, a, y = p["13"], p["12"], p["11"]
    def tri(*_):
        sim.set(y, val(a) if not val(noe) else 1, 12.0)
    sim.on(noe, tri)
    sim.on(a, tri)
    tri()


def run(seed, cycles=4000):
    sim = Sim(seed)
    rng = sim.rng
    trap1 = rng.random() < 0.7                  # does $DExx trap in this run?
    trap2 = rng.random() < 0.5                  # does $DFxx trap in this run?
    init = dict(PHI2=0, BA=1, nIO1=1, nIO2=1, KEEP=0, STB_D=0, FORCE_N=1,
                nTRAP1=0 if trap1 else 1, nTRAP2=0 if trap2 else 1, RDMODE=0, nWL=1, nWH=1)
    sim.sig.update(init)
    build(sim)

    errors = []
    stats = dict(grants=0, strobes=0, writes=0, traps=0, ignored=0, forced=0, ram_writes=0)
    st = dict(wen_start=None, phi2_rise=0.0, phi2_fall=0.0, ba_low_since=None, last_cap=-1e9,
              expect_trap=None, forced_at=-1e9, grant_at=-1e9, settled=False, io_at=0.0, rd_off_at=-1e9, unjudged_io_at=-1e9, keep_at=-1e9)

    def err(msg):
        if st["settled"]:
            errors.append("%.0f: %s" % (sim.t, msg))

    # ---- checks
    def on_phi2(net, old, new):
        st["phi2_rise" if new else "phi2_fall"] = sim.t
    sim.on("PHI2", on_phi2)

    def on_grant(net, old, new):
        if old is None:
            return
        forced = sim.t - st["forced_at"] < 60
        if sim.sig["PHI2"] and not forced:
            err("GRANT changed while PHI2 high")
        if new:
            stats["grants"] += 1
            st["grant_at"] = sim.t
            if forced:
                stats["forced"] += 1
            elif st["expect_trap"] is True:
                stats["traps"] += 1
                if sim.t - st["last_cap"] > 30:
                    err("trap without a data capture clock")
            elif sim.t - st["unjudged_io_at"] < 1.5 * CYCLE or sim.t - st["keep_at"] < 1.5 * CYCLE:
                stats["traps"] += 1                   # access made while KEEP was changing: either outcome is fine
            else:
                err("bus granted without a trapping I/O access")
            st["expect_trap"] = None
    sim.on("GRANT", on_grant)

    def on_wen(net, old, new):
        if old is None:
            return
        if new == 0:
            st["wen_start"] = sim.t
            since = sim.t - st["phi2_rise"]
            if not sim.sig["PHI2"] or since > 40:
                err("write cycle started %.0f ns after PHI2 rose" % since)
            if st["ba_low_since"] is not None and sim.t - st["ba_low_since"] > 3.5 * CYCLE:
                err("write cycle while the VIC owns the bus")
            if not sim.sig.get("GRANT"):
                err("write cycle without GRANT")
        elif st["wen_start"] is not None:
            dur = sim.t - st["wen_start"]
            if sim.sig["PHI2"] or dur < HIGH - 40:
                err("write cycle cut short (%.0f ns)" % dur)
            stats["writes"] += 1
    sim.on("nWEN", on_wen)

    def on_le(net, old, new):
        if new == 1 and sim.sig.get("GRANT") and sim.t - st["grant_at"] > 30:
            err("address capture latch opened during a grant")
    sim.on("LE_TA", on_le)

    def on_cap(net, old, new):
        if new == 1:
            st["last_cap"] = sim.t
            # One last clock can slip through in the ~11 ns after read mode is
            # switched off; the ESP32 has finished reading by then.
            if (sim.sig.get("GRANT") and not sim.sig["RDMODE"] and sim.t - st["grant_at"] > 30
                    and sim.t - st["rd_off_at"] > 25):
                err("data capture clocked during a grant with read mode off")
    sim.on("CAPCLK", on_cap)

    def on_keep(net, old, new):
        st["keep_at"] = sim.t
    sim.on("KEEP", on_keep)

    def on_rdmode(net, old, new):
        if not new:
            st["rd_off_at"] = sim.t
    sim.on("RDMODE", on_rdmode)

    def on_wr(net, old, new):
        if new == 0:
            sel = "nWL" if net == "nWR_L" else "nWH"
            if sim.sig[sel] or sim.sig.get("nWEN", 1):
                err("%s low without a selected write cycle" % net)
            stats["ram_writes"] += 1
    sim.on("nWR_L", on_wr)
    sim.on("nWR_H", on_wr)

    def on_strobe(net, old, new):
        if new:
            stats["strobes"] += 1
    sim.on("STB_D", on_strobe)

    # ---- C64: clock, bad lines, and a program that touches the I/O area now and then
    c64 = dict(next_io=30)

    def cycle(k):
        t0 = k * CYCLE
        phase = k % 504
        if phase == 100:
            sim.set("BA", 0, 20); st["ba_low_since"] = t0
        if phase == 143:
            sim.set("BA", 1, 20); st["ba_low_since"] = None
        sim.set("PHI2", 1, CYCLE - HIGH)
        sim.set("PHI2", 0, CYCLE)
        halted = sim.sig.get("GRANT") or (st["ba_low_since"] is not None and t0 - st["ba_low_since"] > 3 * CYCLE)
        if st["expect_trap"] is True and t0 - st["io_at"] > 1.5 * CYCLE:
            err("I/O access should have trapped but did not")
            st["expect_trap"] = None
        if not halted:
            c64["next_io"] -= 1
            if c64["next_io"] <= 0:
                line = rng.choice(["nIO1", "nIO2"])
                sim.set(line, 0, CYCLE - HIGH + 60)          # decoded a little after PHI2 rises
                sim.set(line, 1, CYCLE + 55)                 # released after it falls
                st["io_at"] = t0
                will = bool(sim.sig["KEEP"]) and (trap1 if line == "nIO1" else trap2)
                # KEEP may still be changing: only judge accesses made with KEEP steady
                st["expect_trap"] = will if esp["state"] in ("idle", "off") else None
                if st["expect_trap"] is None:
                    st["unjudged_io_at"] = t0
                if st["expect_trap"] is False:
                    stats["ignored"] += 1
                    st["expect_trap"] = None
                c64["next_io"] = rng.randint(8, 400)

    # ---- ESP32 following the firmware rules, with sloppy timing
    esp = dict(todo=0, state="off", wake=0.0)

    def esp_step():
        s = sim.sig
        if sim.t < esp["wake"]:
            return
        if esp["state"] == "off":                       # traps disabled for a while
            if rng.random() < 0.00002:
                sim.set("KEEP", 1, 10)
                esp["state"] = "rearm"
        elif esp["state"] == "idle":
            if s.get("GRANT"):
                esp["todo"] = rng.choice([0, 1, 3, 20, 200])
                sel = rng.choice([(1, 1), (0, 1), (1, 0)])   # which RAM the writes also go to
                sim.set("nWL", sel[0]); sim.set("nWH", sel[1])
                sim.set("RDMODE", rng.randint(0, 1) if esp["todo"] else 0, 400)
                esp["state"] = "send"
                esp["wake"] = sim.t + 450
            elif (st["ba_low_since"] is not None and sim.t - st["ba_low_since"] > 4 * CYCLE
                  and sim.t - st["ba_low_since"] < 30 * CYCLE and rng.random() < 0.002):
                st["forced_at"] = sim.t + 5                  # CPU is stopped by the VIC: safe to take the bus
                sim.set("FORCE_N", 0, 5)
                sim.set("FORCE_N", 1, 45)
                esp["wake"] = sim.t + 100
            elif rng.random() < 0.00001:
                sim.set("KEEP", 0, 10)
                esp["state"] = "off"
                esp["wake"] = sim.t + 50
        elif esp["state"] == "send":
            if esp["todo"] == 0:
                if not s.get("VALID") and not s["PHI2"]:
                    sim.set("RDMODE", 0)
                    sim.set("KEEP", 0, rng.uniform(20, 3000))
                    esp["state"] = "release"
            elif not s.get("VALID") and not s["PHI2"]:
                d = rng.choice([rng.uniform(40, 300), rng.uniform(40, 300), rng.uniform(300, 5000)])
                sim.set("STB_D", 1, d)
                sim.set("STB_D", 0, d + 25)
                esp["wake"] = sim.t + d + 40
                esp["todo"] -= 1
        elif esp["state"] == "release":
            if not s.get("GRANT") and not s["KEEP"]:
                sim.set("KEEP", 1, rng.uniform(100, 4000))
                esp["state"] = "rearm"
        elif esp["state"] == "rearm":
            if s["KEEP"]:
                esp["state"] = "idle"

    # Power-up: flip-flops in unknown states, KEEP pulled low. Whatever the
    # GRANT flip-flop came up as, it must clear itself within a few cycles.
    for k in range(1, 6):
        cycle_t = k * CYCLE
        sim.set("PHI2", 1, CYCLE - HIGH)
        sim.set("PHI2", 0, CYCLE)
        sim.run(cycle_t + CYCLE)
    if sim.sig.get("GRANT"):
        errors.append("GRANT did not clear itself after power-up")
    st["settled"] = True
    stats["grants"] = 0
    stats["writes"] = 0

    for k in range(7, cycles):
        sim.run(k * CYCLE)
        cycle(k)
        t_end = (k + 1) * CYCLE
        t = k * CYCLE
        while t < t_end:                         # the ESP32 polls every 20 ns
            sim.run(t)
            esp_step()
            t += 20
        sim.run(t_end)

    pending = 1 if sim.sig.get("VALID") or sim.sig.get("RUN") else 0
    if stats["strobes"] != stats["writes"] + pending:
        errors.append("strobed %d bytes but %d write cycles happened" % (stats["strobes"], stats["writes"]))
    return stats, errors


if __name__ == "__main__":
    runs = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    total = {}
    bad = 0
    for seed in range(runs):
        stats, errors = run(seed)
        for k, v in stats.items():
            total[k] = total.get(k, 0) + v
        if errors:
            bad += 1
            print("seed %d: %d problems, first: %s" % (seed, len(errors), errors[0]))
    print("%d runs: %d grants (%d by trap, %d forced), %d I/O accesses correctly ignored, "
          "%d bytes strobed, %d write cycles, %d RAM write strobes, %d runs with problems"
          % (runs, total["grants"], total["traps"], total["forced"], total["ignored"],
             total["strobes"], total["writes"], total["ram_writes"], bad))
    sys.exit(1 if bad else 0)
