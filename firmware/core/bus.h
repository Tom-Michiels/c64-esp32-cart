/* Bus driver for the cartridge (rev D): everything the ESP32 can do to the C64.
 * Hardware access goes through hal.h only.
 *
 * The hardware decides when the bus changes hands; nothing here has to be
 * on time. The ESP32 only asks:
 *   - a C64 access to a trapping page grants the bus by itself (bus_arm),
 *   - bus_request() is granted while the C64 is in reset, or on the next
 *     bad line (the screen must be on),
 *   - every transfer is one requested bus cycle, and bus_release() is a
 *     requested cycle that ends the grant.
 *
 * Rules the hardware cannot enforce:
 *   - While the bus is granted, the address in the latches is read in every
 *     cycle. A write to an I/O register is therefore surrounded by reads of
 *     that register: for the few that change when read ($DC0D, $DD0D,
 *     $D01E, $D01F, the clocks at $DC08-$DC0B and $DD08-$DD0B) write them
 *     only while the C64 is in reset, or accept the read.
 *   - A read is made in a cycle in which the video chip leaves the CPU free
 *     (the C64 sends reads from $D000-$DFFF to RAM otherwise), so it can
 *     take a whole bad line. On some machines it may be made twice.
 *   - No write cycles into $8000-$9FFF or $E000-$FFFF while /GAME is on and
 *     /EXROM is off: bus_write() refuses them.
 *   - Keep interrupts off around the strobes (the ESP32 pin layer does): a
 *     stretched data strobe repeats its cycle.
 */
#ifndef BUS_H
#define BUS_H
#include <stddef.h>
#include <stdint.h>

typedef struct {
    uint8_t page;       /* 0: $DExx (/IO1), 1: $DFxx (/IO2) */
    uint8_t reg;        /* low six address bits */
    uint8_t write;      /* 1: the C64 wrote, 0: it read */
    uint8_t data;       /* the byte on the data bus in that cycle */
} bus_trap_t;

void    bus_init(void);                     /* safe pin states; a grant left over from before an ESP32 reset
                                               is given back; both registers to "everything off" */
void    bus_set_cfg(uint8_t cfg);           /* CFG_* bits, see pins.h */
uint8_t bus_cfg(void);
void    bus_set_bank(uint8_t bank);         /* BANK_* bits */
uint8_t bus_bank(void);
void    bus_c64_reset(int hold);            /* 1: pull /RESET low, 0: let go */
int     bus_c64_running(void);              /* 1 when the C64's /RESET line is high */
uint8_t bus_buttons(void);                  /* bit 0-2 = SW1-SW3, 1 = pressed */

int     bus_granted(void);
int     bus_arm(int on);                    /* traps may take the bus. Disarming returns 1 if a trap got in
                                               first and the bus is granted: serve it */
int     bus_wait_grant(uint64_t timeout_ns);/* 1 when the bus was granted in time */
void    bus_trap_info(bus_trap_t *t);       /* what the C64 did; read it before any bus_read() */
int     bus_request(uint64_t timeout_ns);   /* ask for the bus; 1 when granted */
int     bus_release(void);                  /* hand the bus back */

/* 1 when every byte went; 0 when the bus is not granted, the range is refused, or a cycle did not
 * run in time (then nothing further was touched). After an access to $D000-$DFFF the latches are parked. */
int     bus_write(uint16_t addr, const uint8_t *data, size_t n);
int     bus_read(uint16_t addr, uint8_t *data, size_t n);
void    bus_park(void);                     /* point the address latches at a harmless address */

extern unsigned long bus_timeouts;          /* waits that gave up */
extern unsigned long bus_refused;           /* transfers refused: bus not granted, or the Ultimax rule */
extern unsigned long bus_stretched;         /* releases whose strobe was held up for more than a cycle or two: a trap
                                               that fired meanwhile was released unseen; look at the capture latches */
#endif
