/* Bus driver for the cartridge: everything the ESP32 can do to the C64.
 * Hardware access goes through hal.h only. */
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

void    bus_init(void);                     /* safe pin states; registers to "everything off" */
void    bus_set_cfg(uint8_t cfg);           /* CFG_* bits, see pins.h */
uint8_t bus_cfg(void);
void    bus_set_bank(uint8_t bank);         /* BANK_* bits */
uint8_t bus_bank(void);
void    bus_c64_reset(int hold);            /* 1: pull /RESET low, 0: let go */
int     bus_c64_running(void);              /* 1 when the C64's /RESET line is high */
uint8_t bus_buttons(void);                  /* bit 0-2 = SW1-SW3, 1 = pressed */

int     bus_granted(void);
void    bus_arm(void);                      /* traps enabled from now on */
int     bus_wait_grant(uint64_t timeout_ns);/* 1 when the bus was granted in time */
void    bus_trap_info(bus_trap_t *t);       /* what the C64 did to cause the grant */
int     bus_force(void);                    /* take the bus now: only in reset or after bus_wait_badline() */
int     bus_wait_badline(uint64_t timeout_ns);  /* 1 when the VIC has had the bus for 3 cycles */
void    bus_release(void);                  /* hand the bus back; traps are off until bus_arm() */

void    bus_write(uint16_t addr, const uint8_t *data, size_t n);
void    bus_read(uint16_t addr, uint8_t *data, size_t n);
void    bus_park(void);                     /* point the address latches at a harmless address */

extern unsigned long bus_timeouts;          /* waits that gave up */
#endif
