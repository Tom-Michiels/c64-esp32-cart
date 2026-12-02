/* cart.h on the real cartridge: the bus driver in firmware/core.
 *
 * The C64 program announces its sync point by writing to $DE00. That
 * access traps: the cartridge is granted the bus one cycle later and keeps
 * it, with the C64's processor halted, until cart_release(). */
#include "cart.h"
#include "../../../firmware/core/bus.h"
#include "../../../firmware/core/hal.h"
#include "../../../firmware/core/pins.h"

#define CHUNK 32                        /* bytes between two looks at the clock */

static unsigned long written;
static void (*tick_fn)(void);
static uint64_t tick_period, tick_next;
static int in_tick;

void cart_set_tick(void (*fn)(void), unsigned period_ns) { tick_fn = fn; tick_period = period_ns; }

static void tick(void) {
    if (!tick_fn || in_tick) return;
    uint64_t now = hal_now_ns();
    if (now < tick_next) return;
    tick_next += tick_period;
    if (tick_next < now) tick_next = now + tick_period;     /* fell behind (a bad line, an interrupt): do not bunch up */
    in_tick = 1;
    tick_fn();
    in_tick = 0;
}

int cart_open(const char *host, int port) {
    (void)host; (void)port;
    bus_set_bank(BANK_TRAP1);           /* accesses to $DExx trap */
    bus_arm(1);
    return 0;
}

void cart_close(void) {
    bus_arm(0);
    bus_set_bank(0);
}

int cart_wait_sync(void) {
    for (int tries = 0; tries < 50; tries++)
        if (bus_wait_grant(100000000)) {                /* 100 ms; the C64 syncs every 20 ms */
            tick_next = hal_now_ns() + tick_period;
            return 0;
        }
    return -1;
}

int cart_read(uint16_t addr, uint8_t *buf, size_t len) {
    while (len) {
        size_t n = len < CHUNK ? len : CHUNK;
        bus_read(addr, buf, n);
        addr = (uint16_t)(addr + n); buf += n; len -= n;
        tick();
    }
    return 0;
}

int cart_write(uint16_t addr, const uint8_t *buf, size_t len) {
    written += len;
    while (len) {
        size_t n = len < CHUNK ? len : CHUNK;
        bus_write(addr, buf, n);
        addr = (uint16_t)(addr + n); buf += n; len -= n;
        tick();
    }
    return 0;
}

int cart_release(void) {
    bus_park();
    bus_release();
    return 0;
}

unsigned long cart_take_bytes_written(void) { unsigned long n = written; written = 0; return n; }
int cart_debug_screenshot(const char *path) { (void)path; return -1; }
int cart_debug_joystick(int port, int value) { (void)port; (void)value; return -1; }
