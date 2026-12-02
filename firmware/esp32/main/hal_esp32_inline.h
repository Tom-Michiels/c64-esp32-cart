/* The pin operations of hal.h on the real ESP32-S3, inline. See hal_esp32.c. */
#ifndef HAL_ESP32_INLINE_H
#define HAL_ESP32_INLINE_H
#include <stdint.h>
#include "freertos/FreeRTOS.h"
#include "esp_cpu.h"
#include "hal/dedic_gpio_cpu_ll.h"
#include "soc/gpio_struct.h"

/* The strobes are GPIO 12-14 on fast output channels 0-2, the status pins GPIO 15-17
 * on fast input channels 0-2 (hal_esp32_init() checks that it got those channels). */
#define HAL_FAST_OUT   0x00007000u
#define HAL_FAST_SHIFT 12
#define HAL_STATUS_SHIFT 15
#define HAL_INLINE static inline __attribute__((always_inline))

extern uint32_t hal_out_copy;       /* GPIO 0-31 output register as last written */

HAL_INLINE void hal_out_set(uint32_t lo, uint32_t hi) {
    if (lo & HAL_FAST_OUT) { uint32_t m = (lo & HAL_FAST_OUT) >> HAL_FAST_SHIFT; dedic_gpio_cpu_ll_write_mask(m, m); lo &= ~HAL_FAST_OUT; }
    if (lo) { hal_out_copy |= lo; GPIO.out_w1ts = lo; }
    if (hi) GPIO.out1_w1ts.val = hi;
}
HAL_INLINE void hal_out_clr(uint32_t lo, uint32_t hi) {
    if (lo & HAL_FAST_OUT) { dedic_gpio_cpu_ll_write_mask((lo & HAL_FAST_OUT) >> HAL_FAST_SHIFT, 0); lo &= ~HAL_FAST_OUT; }
    if (lo) { hal_out_copy &= ~lo; GPIO.out_w1tc = lo; }
    if (hi) GPIO.out1_w1tc.val = hi;
}
/* A strobe: at least 40 ns high. The fast pins need a pause for that; two register writes are further apart anyway.
 * Interrupts are held off for its length: a data strobe that an interrupt stretches over several C64 cycles
 * would repeat its bus cycle in each of them. (Interrupts above the operating system's level still get through.) */
HAL_INLINE void hal_pulse(uint32_t lo, uint32_t hi) {
    if (!hi && !(lo & ~HAL_FAST_OUT)) {
        uint32_t m = lo >> HAL_FAST_SHIFT;
        UBaseType_t level = portSET_INTERRUPT_MASK_FROM_ISR();
        dedic_gpio_cpu_ll_write_mask(m, m);
        __asm__ __volatile__("nop; nop; nop; nop; nop; nop; nop; nop; nop; nop; nop; nop");    /* 12 cycles = 50 ns at 240 MHz */
        dedic_gpio_cpu_ll_write_mask(m, 0);
        portCLEAR_INTERRUPT_MASK_FROM_ISR(level);
    } else {
        hal_out_set(lo, hi);
        hal_out_clr(lo, hi);
    }
}
HAL_INLINE void hal_out_lo(uint32_t mask, uint32_t value) {
    hal_out_copy = (hal_out_copy & ~mask) | (value & mask);
    GPIO.out = hal_out_copy;
}
HAL_INLINE void hal_dir_out(uint32_t lo, uint32_t hi) { if (lo) GPIO.enable_w1ts = lo; if (hi) GPIO.enable1_w1ts.val = hi; }
HAL_INLINE void hal_dir_in(uint32_t lo, uint32_t hi) { if (lo) GPIO.enable_w1tc = lo; if (hi) GPIO.enable1_w1tc.val = hi; }
HAL_INLINE uint32_t hal_in_lo(void) { return GPIO.in; }
HAL_INLINE uint32_t hal_in_hi(void) { return GPIO.in1.val; }
HAL_INLINE uint32_t hal_in_status(void) { return (dedic_gpio_cpu_ll_read_in() & 7u) << HAL_STATUS_SHIFT; }

/* A short wait, counted in processor cycles (240 MHz). Inline, so that the cycle count is worked out when compiling. */
HAL_INLINE void hal_delay_ns(uint32_t ns) {
    uint32_t cycles = (ns * 240u + 999u) / 1000u, start = esp_cpu_get_cycle_count();
    while (esp_cpu_get_cycle_count() - start < cycles) { }
}

#endif
