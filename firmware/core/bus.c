/* Bus driver, rev D circuit. The protocol is in hardware/README.md. */
#include "bus.h"
#include "hal.h"
#include "pins.h"

unsigned long bus_timeouts, bus_refused, bus_stretched;

static void set_addr(uint16_t a);
static uint8_t rev8[256];
static uint8_t cfg_now, bank_now;
static uint16_t addr_now;
static int addr_known, md_is_out;

#define ST_WRQ    LO(PIN_S_WRQ)
#define ST_VALID  LO(PIN_S_VALID)
#define ST_NDMA   LO(PIN_S_NDMA)
#define SPIN_LIMIT 400000           /* status polls before a wait gives up */

static void md_dir(int out) {
    if (out == md_is_out) return;
    if (out) hal_dir_out(MD_MASK, 0); else hal_dir_in(MD_MASK, 0);
    md_is_out = out;
}
static void md_put(uint8_t v) { hal_out_lo(MD_MASK, (uint32_t)rev8[v] << MD_SHIFT); }
static void pulse_lo(int pin) { hal_pulse(LO(pin), 0); }
static void pulse(int pin) { if (pin >= 32) hal_pulse(0, HI(pin)); else hal_pulse(LO(pin), 0); }

/* Read one of the three sources that share the MD lines. */
static uint8_t md_get(int oe_pin) {
    md_dir(0);
    if (oe_pin >= 32) hal_out_clr(0, HI(oe_pin)); else hal_out_clr(LO(oe_pin), 0);
    hal_delay_ns(30);
    uint8_t v = rev8[(hal_in_lo() >> MD_SHIFT) & 0xFF];
    if (oe_pin >= 32) hal_out_set(0, HI(oe_pin)); else hal_out_set(LO(oe_pin), 0);
    return v;
}

static int wait_status(uint32_t mask, uint32_t want) {
    for (int i = 0; i < SPIN_LIMIT; i++)
        if ((hal_in_status() & mask) == want) return 1;
    bus_timeouts++;
    return 0;
}

/* No request waiting and none running: the latches may change. 0 when that did
 * not happen in time; the latches must then be left alone, or the cycle that is
 * still to come would run with the wrong address or data. (A read can wait for
 * a whole bad line, or for several sprite lines: the hardware runs it only in
 * a cycle in which the video chip leaves the CPU free.) */
static int idle(void) { return wait_status(ST_VALID | ST_WRQ, 0); }

static int in_range(uint16_t addr, size_t n, uint16_t first, uint32_t end) {
    return n && (uint32_t)addr < end && (uint32_t)addr + n > first;
}
/* In Ultimax mode (/GAME low, /EXROM high) the C64 selects the cartridge's ROM
 * memories for writes too. A write cycle into those ranges would set a ROM
 * memory's outputs against the data latch. Load images with both lines off. */
static int ultimax_clash(uint16_t addr, size_t n) {
    return (cfg_now & CFG_GAME) && !(cfg_now & CFG_EXROM) &&
           (in_range(addr, n, 0x8000, 0xA000) || in_range(addr, n, 0xE000, 0x10000));
}
/* Whatever address is in the latches is read in every cycle the bus is ours.
 * Never leave them pointing into the I/O area. */
static void leave_io(uint16_t addr, size_t n) {
    if (in_range(addr, n, 0xD000, 0xE000)) set_addr(0x00FF);
}

/* Load the address latches. While the bus is granted they are on the bus
 * in every cycle, as a read. Going through low byte 00 when the high byte
 * changes keeps half-updated addresses away from registers that change
 * when read ($DC0D, $DD0D, $D01E, $D01F). */
static void set_addr(uint16_t a) {
    if (!addr_known || (a >> 8) != (addr_now >> 8)) {
        md_put(0); pulse_lo(PIN_STB_LO);
        md_put((uint8_t)(a >> 8)); pulse_lo(PIN_STB_HI);
        md_put((uint8_t)a); pulse_lo(PIN_STB_LO);
    } else if ((a & 0xFF) != (addr_now & 0xFF)) {
        md_put((uint8_t)a); pulse_lo(PIN_STB_LO);
    }
    addr_now = a; addr_known = 1;
}

void bus_init(void) {
    for (int i = 0; i < 256; i++) {
        int r = 0;
        for (int b = 0; b < 8; b++) if (i & (1 << b)) r |= 0x80 >> b;
        rev8[i] = (uint8_t)r;
    }
    /* levels first, then directions: nothing may glitch active */
    hal_out_clr(LO(PIN_ARM) | LO(PIN_REL) | LO(PIN_STB_LO) | LO(PIN_STB_HI) | LO(PIN_STB_D) | LO(PIN_STB_CFG) | LO(PIN_RST_OUT) | MD_MASK,
                HI(PIN_STB_BANK) | HI(PIN_FREQ));
    hal_out_set(0, HI(PIN_TD_OE_N) | HI(PIN_BTN_OE_N) | HI(PIN_TA_OE_N));
    hal_dir_out(LO(PIN_ARM) | LO(PIN_REL) | LO(PIN_STB_LO) | LO(PIN_STB_HI) | LO(PIN_STB_D) | LO(PIN_STB_CFG) | LO(PIN_RST_OUT),
                HI(PIN_STB_BANK) | HI(PIN_TA_OE_N) | HI(PIN_TD_OE_N) | HI(PIN_BTN_OE_N) | HI(PIN_FREQ));
    md_is_out = 0;
    md_dir(1);
    /* A grant left standing by an ESP32 that was reset or reflashed in the middle of its
     * work: the C64 has stood still since, and its own reset does not end a grant. Give
     * the bus back before anything else. (A request that was still waiting has run by then.) */
    if (bus_granted()) { hal_delay_ns(3000); bus_release(); }
    bus_set_cfg(0);
    bus_set_bank(0);
    addr_known = 0;
    set_addr(0x00FF);       /* whenever the bus is granted the latches are on it: start somewhere harmless */
}

void bus_set_cfg(uint8_t cfg) { md_dir(1); md_put(cfg); pulse(PIN_STB_CFG); cfg_now = cfg; }
uint8_t bus_cfg(void) { return cfg_now; }
void bus_set_bank(uint8_t bank) { md_dir(1); md_put(bank); pulse(PIN_STB_BANK); bank_now = bank; }
uint8_t bus_bank(void) { return bank_now; }

void bus_c64_reset(int hold) {
    if (hold) hal_out_set(LO(PIN_RST_OUT), 0); else hal_out_clr(LO(PIN_RST_OUT), 0);
}
int bus_c64_running(void) { int v = md_get(PIN_BTN_OE_N) & 1; md_dir(1); return v; }
uint8_t bus_buttons(void) { uint8_t v = (uint8_t)((~md_get(PIN_BTN_OE_N) >> 1) & 7); md_dir(1); return v; }

int bus_granted(void) { return !(hal_in_status() & ST_NDMA); }

/* Disarming: a trap that fired before ARM went low has been granted by the time this
 * returns, and the return value says so; serve it. An access in the very cycle in which
 * ARM goes low is not trapped at all: it reads or writes the I/O RAM like any access to
 * a page whose trap is off. To switch traps off without that doubt, do it while the bus
 * is granted or the C64 is in reset. */
int bus_arm(int on) {
    if (on) { hal_out_set(LO(PIN_ARM), 0); return 0; }
    hal_out_clr(LO(PIN_ARM), 0);
    hal_delay_ns(100);
    return bus_granted();
}

int bus_wait_grant(uint64_t timeout_ns) {
    uint64_t end = hal_now_ns() + timeout_ns;
    while (hal_in_status() & ST_NDMA)
        if (hal_now_ns() > end) return 0;
    return 1;
}

void bus_trap_info(bus_trap_t *t) {
    uint8_t a = md_get(PIN_TA_OE_N);            /* MD7..MD0 = A0 A1 A2 A3 A4 A5 A8 R/W */
    t->data = md_get(PIN_TD_OE_N);
    md_dir(1);
    t->reg = rev8[a] & 0x3F;
    t->page = (a >> 1) & 1;
    t->write = !(a & 1);
}

/* The hardware grants this when it is safe: at once while the C64 is in
 * reset, otherwise when the video chip has stopped the CPU (a bad line). */
int bus_request(uint64_t timeout_ns) {
    hal_out_set(0, HI(PIN_FREQ));
    int ok = bus_wait_grant(timeout_ns);
    hal_out_clr(0, HI(PIN_FREQ));
    if (!ok) {                                  /* granted while we were giving up? The hardware looks at
                                                   FREQ once per cycle and shows a grant a moment later. */
        hal_delay_ns(2500);
        ok = bus_granted();
    }
    return ok;
}

/* One requested cycle with REL high: a read of the parked address that ends the grant. */
int bus_release(void) {
    md_dir(1);
    int ok = idle();        /* even if a request hangs: with REL high the hardware drops it and the grant */
    hal_out_set(LO(PIN_REL), 0);
    uint64_t t0 = hal_now_ns();
    pulse_lo(PIN_STB_D);
    /* If something held this strobe high for several C64 cycles (an interrupt above the level
     * the pin layer masks, a flash write on the other core), a trap that fired in that time was
     * granted and released again at once, unseen. The capture latches still hold it. */
    if (hal_now_ns() - t0 > 3000) bus_stretched++;
    ok &= idle();           /* the releasing cycle has run. (Not "wait until the grant is gone":
                               the C64 may have trapped again before we look.) */
    hal_out_clr(LO(PIN_REL), 0);
    return ok;
}

void bus_park(void) { md_dir(1); if (idle()) set_addr(0x00FF); }

int bus_write(uint16_t addr, const uint8_t *data, size_t n) {
    if (!bus_granted() || ultimax_clash(addr, n)) { bus_refused++; return 0; }
    md_dir(1);
    if (!idle()) return 0;
    if (cfg_now & CFG_RDMODE) bus_set_cfg(cfg_now & (uint8_t)~CFG_RDMODE);
    for (size_t i = 0; i < n; i++) {
        if (!idle()) return 0;
        set_addr((uint16_t)(addr + i));
        md_put(data[i]);
        pulse_lo(PIN_STB_D);                    /* loads the data latch and asks for one write cycle */
    }
    if (!idle()) return 0;
    leave_io(addr, n);
    return 1;
}

int bus_read(uint16_t addr, uint8_t *data, size_t n) {
    uint8_t cfg = cfg_now;
    if (!bus_granted()) { bus_refused++; return 0; }
    md_dir(1);
    if (!idle()) return 0;
    bus_set_cfg(cfg | CFG_RDMODE);
    int ok = 1;
    for (size_t i = 0; i < n && ok; i++) {
        set_addr((uint16_t)(addr + i));
        pulse_lo(PIN_STB_D);                    /* asks for one read cycle */
        ok = idle();                            /* it has run, in a cycle in which the video chip left the CPU free */
        if (!ok) break;
        hal_delay_ns(60);                       /* the capture clock follows the end of the cycle */
        data[i] = md_get(PIN_TD_OE_N);
        md_dir(1);
    }
    if (ok) { leave_io(addr, n); bus_set_cfg(cfg); }
    return ok;
}
