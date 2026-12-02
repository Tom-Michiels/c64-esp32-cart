/* The only door between the firmware and the hardware: the ESP32-S3's GPIO
 * registers, as plain functions. Two implementations exist:
 *   firmware/esp32/hal_esp32.c   real registers
 *   sim/esp.c                    the system simulator, where every call
 *                                costs simulated time
 * "lo" covers GPIO 0-31, "hi" covers GPIO 32-48 (bit 0 = GPIO 32).
 *
 * On the real chip a register write takes 84 ns and a read 138 ns
 * (measured). The three strobes and the three status pins therefore go
 * through the chip's fast pin instructions there: hal_pulse(),
 * hal_in_status(), and hal_out_set/clr for the strobe pins. */
#ifndef HAL_H
#define HAL_H
#include <stdint.h>

#ifdef ESP_PLATFORM
/* On the real chip these are inline: a call costs more than the pin operation itself (measured). */
#include "hal_esp32_inline.h"
#else
void     hal_out_set(uint32_t lo, uint32_t hi);          /* drive pins high */
void     hal_out_clr(uint32_t lo, uint32_t hi);          /* drive pins low */
void     hal_out_lo(uint32_t mask, uint32_t value);      /* GPIO 0-31: set the masked pins to value in one write */
void     hal_dir_out(uint32_t lo, uint32_t hi);          /* make pins outputs */
void     hal_dir_in(uint32_t lo, uint32_t hi);           /* make pins inputs (high impedance) */
void     hal_pulse(uint32_t lo, uint32_t hi);            /* pins high for at least 40 ns, then low again: a strobe */
uint32_t hal_in_lo(void);                                /* read GPIO 0-31 */
uint32_t hal_in_status(void);                            /* like hal_in_lo, but only the three status pins
                                                            (S_WRQ, S_VALID, S_NDMA) are valid: the quick read */
uint32_t hal_in_hi(void);                                /* read GPIO 32-48 */
void     hal_delay_ns(uint32_t ns);
#endif
uint64_t hal_now_ns(void);

#endif
