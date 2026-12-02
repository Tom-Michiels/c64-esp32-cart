/* Bus driver, rev C circuit. See hardware/README.md for the rules it follows. */
#include "bus.h"
#include "hal.h"
#include "pins.h"

unsigned long bus_timeouts;

static uint8_t rev8[256];
static uint8_t cfg_now, bank_now;
static uint16_t addr_now;
static int addr_known, md_is_out;

#define ST_PHI2   LO(PIN_S_PHI2)
#define ST_VALID  LO(PIN_S_VALID)
#define ST_GRANT  LO(PIN_S_GRANT)
#define ST_BA     LO(PIN_S_BA)
#define SPIN_LIMIT 200000           /* status polls before a wait gives up */

static void md_dir(int out) {
    if (out == md_is_out) return;
    if (out) hal_dir_out(MD_MASK, 0); else hal_dir_in(MD_MASK, 0);
    md_is_out = out;
}
static void md_put(uint8_t v) { hal_out_lo(MD_MASK, (uint32_t)rev8[v] << MD_SHIFT); }
static void pulse_lo(int pin) { hal_out_set(LO(pin), 0); hal_out_clr(LO(pin), 0); }
static void pulse_hi(int pin) { hal_out_set(0, HI(pin)); hal_out_clr(0, HI(pin)); }

/* Read one of the three sources that share the MD lines. */
static uint8_t md_get(int oe_pin) {
    md_dir(0);
    if (oe_pin >= 32) hal_out_clr(0, HI(oe_pin)); else hal_out_clr(LO(oe_pin), 0);
    uint8_t v = rev8[(hal_in_lo() >> MD_SHIFT) & 0xFF];
    if (oe_pin >= 32) hal_out_set(0, HI(oe_pin)); else hal_out_set(LO(oe_pin), 0);
    return v;
}

static void set_addr(uint16_t a);

static int wait_status(uint32_t mask, uint32_t want) {
    for (int i = 0; i < SPIN_LIMIT; i++)
        if ((hal_in_lo() & mask) == want) return 1;
    bus_timeouts++;
    return 0;
}

void bus_init(void) {
    for (int i = 0; i < 256; i++) {
        int r = 0;
        for (int b = 0; b < 8; b++) if (i & (1 << b)) r |= 0x80 >> b;
        rev8[i] = (uint8_t)r;
    }
    /* levels first, then directions: nothing may glitch active */
    hal_out_clr(LO(PIN_KEEP) | LO(PIN_STB_LO) | LO(PIN_STB_HI) | LO(PIN_STB_D) | MD_MASK, HI(PIN_STB_CFG) | HI(PIN_STB_BANK));
    hal_out_set(LO(PIN_TD_OE_N) | LO(PIN_BTN_OE_N), HI(PIN_TA_OE_N) | HI(PIN_RST_OUT_N) | HI(PIN_FORCE_N));
    hal_dir_out(LO(PIN_KEEP) | LO(PIN_STB_LO) | LO(PIN_STB_HI) | LO(PIN_STB_D) | LO(PIN_TD_OE_N) | LO(PIN_BTN_OE_N),
                HI(PIN_STB_CFG) | HI(PIN_STB_BANK) | HI(PIN_TA_OE_N) | HI(PIN_RST_OUT_N) | HI(PIN_FORCE_N));
    md_is_out = 0;
    md_dir(1);
    /* the byte-waiting flag can power up set: clock a 0 into it (KEEP is low) */
    pulse_lo(PIN_STB_D);
    bus_set_cfg(CFG_NWL | CFG_NWH | CFG_NTRAP2);
    bus_set_bank(BANK_NTRAP1);
    addr_known = 0;
    set_addr(0x00FF);       /* whenever the bus is granted the latches are on it: start somewhere harmless */
}

void bus_set_cfg(uint8_t cfg) { md_dir(1); md_put(cfg); pulse_hi(PIN_STB_CFG); cfg_now = cfg; }
uint8_t bus_cfg(void) { return cfg_now; }
void bus_set_bank(uint8_t bank) { md_dir(1); md_put(bank); pulse_hi(PIN_STB_BANK); bank_now = bank; }
uint8_t bus_bank(void) { return bank_now; }

void bus_c64_reset(int hold) {
    if (hold) hal_out_clr(0, HI(PIN_RST_OUT_N)); else hal_out_set(0, HI(PIN_RST_OUT_N));
}
int bus_c64_running(void) { int v = md_get(PIN_BTN_OE_N) & 1; md_dir(1); return v; }
uint8_t bus_buttons(void) { uint8_t v = (uint8_t)((~md_get(PIN_BTN_OE_N) >> 1) & 7); md_dir(1); return v; }

int bus_granted(void) { return (hal_in_lo() & ST_GRANT) != 0; }
void bus_arm(void) { hal_out_set(LO(PIN_KEEP), 0); }

int bus_wait_grant(uint64_t timeout_ns) {
    uint64_t end = hal_now_ns() + timeout_ns;
    while (!(hal_in_lo() & ST_GRANT))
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

int bus_force(void) {
    hal_out_set(LO(PIN_KEEP), 0);
    hal_out_clr(0, HI(PIN_FORCE_N));
    hal_out_set(0, HI(PIN_FORCE_N));
    return wait_status(ST_GRANT, ST_GRANT);
}

/* The VIC pulls BA low three cycles before it takes the bus. Returns once
 * BA has been low for more than three cycles and is still low: the CPU is
 * halted and bus_force() is safe, but only for as long as BA stays low. */
int bus_wait_badline(uint64_t timeout_ns) {
    uint64_t end = hal_now_ns() + timeout_ns;
    for (;;) {
        while (!(hal_in_lo() & ST_BA)) if (hal_now_ns() > end) return 0;      /* wait for BA high */
        while (hal_in_lo() & ST_BA) if (hal_now_ns() > end) return 0;         /* ... and its falling edge */
        int edges = 0, last = (hal_in_lo() & ST_PHI2) != 0, lost = 0;
        while (edges < 4) {                                                   /* four falling PHI2 edges with BA low */
            uint32_t st = hal_in_lo();
            if (st & ST_BA) { lost = 1; break; }
            int now = (st & ST_PHI2) != 0;
            if (last && !now) edges++;
            last = now;
        }
        if (!lost && !(hal_in_lo() & ST_BA)) return 1;
    }
}

/* A write cycle is over when the byte-waiting flag has cleared (the cycle
 * started) and PHI2 is low again (it ended). Only then may the latches change. */
static void cycle_done(void) { wait_status(ST_VALID | ST_PHI2, 0); }

void bus_release(void) {
    cycle_done();
    hal_out_clr(LO(PIN_KEEP), 0);
    wait_status(ST_GRANT, 0);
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

void bus_park(void) { md_dir(1); cycle_done(); set_addr(0x00FF); }

void bus_write(uint16_t addr, const uint8_t *data, size_t n) {
    md_dir(1);
    for (size_t i = 0; i < n; i++) {
        cycle_done();
        set_addr((uint16_t)(addr + i));
        md_put(data[i]);
        pulse_lo(PIN_STB_D);                    /* loads the data latch and asks for one write cycle */
    }
    cycle_done();
}

void bus_read(uint16_t addr, uint8_t *data, size_t n) {
    uint8_t cfg = cfg_now;
    md_dir(1);
    cycle_done();
    bus_set_cfg(cfg | CFG_RDMODE);
    for (size_t i = 0; i < n; i++) {
        wait_status(ST_PHI2, 0);
        /* While the VIC has the bus (BA low) the latches are off it, and
         * they come back one cycle after BA rises: wait that cycle out. */
        while (!(hal_in_lo() & ST_BA)) {
            wait_status(ST_BA, ST_BA);
            wait_status(ST_PHI2, ST_PHI2);
            wait_status(ST_PHI2, 0);
        }
        set_addr((uint16_t)(addr + i));
        wait_status(ST_PHI2, ST_PHI2);          /* one whole cycle with this address ... */
        wait_status(ST_PHI2, 0);                /* ... captured when PHI2 falls */
        data[i] = md_get(PIN_TD_OE_N);
        md_dir(1);
    }
    bus_set_cfg(cfg);
}

