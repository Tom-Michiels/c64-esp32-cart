/* Bus-level access to the C64, as the cartridge sees it.
 *
 * Two backends implement this:
 *   cart_vice.c  - VICE binary monitor over TCP (emulator prototype)
 *   cart_esp32.c - the real DMA cartridge (later phase)
 *
 * Usage per C64 frame:
 *   cart_wait_sync();   C64 has reached its sync point, the bus is ours
 *   cart_read/write();  any number of transfers
 *   cart_release();     hand the bus back, C64 runs on
 */
#ifndef CART_H
#define CART_H

#include <stddef.h>
#include <stdint.h>

int  cart_open(const char *host, int port);     /* 0 on success */
void cart_close(void);

int  cart_wait_sync(void);                      /* 0 on success, -1 if the link died */
int  cart_read(uint16_t addr, uint8_t *buf, size_t len);
int  cart_write(uint16_t addr, const uint8_t *buf, size_t len);
int  cart_release(void);

/* On the real cartridge the C64's processor stands still while the cartridge
 * holds the bus, and so does anything the C64 does on a timer (the sample
 * player). A back end that halts the C64 calls fn every period_ns while it
 * transfers, between cart_wait_sync() and cart_release(); fn may call
 * cart_write(). The emulator back end stops the whole machine, timers
 * included, and never calls it. */
void cart_set_tick(void (*fn)(void), unsigned period_ns);

/* Bytes written since the last call: the DMA budget on real hardware. */
unsigned long cart_take_bytes_written(void);

/* Debug aid: save the C64's current picture as a PPM. Emulator backend only. */
int cart_debug_screenshot(const char *path);

/* Debug aid: press joystick directions/fire on a control port. Emulator backend only. */
int cart_debug_joystick(int port, int value);

#endif
