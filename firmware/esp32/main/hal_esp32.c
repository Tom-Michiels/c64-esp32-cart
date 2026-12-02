/* hal.h on the real ESP32-S3.
 *
 * A GPIO register write takes 84 ns and a read 138 ns on this chip
 * (measured, 240 MHz). That is too slow for the pins that move with every
 * byte, so the three strobes (GPIO 12-14) and the three status inputs
 * (GPIO 15-17) are bound to the chip's "dedicated GPIO": special processor
 * instructions that set or read up to eight pins in a few nanoseconds.
 * They only work on the processor core that set them up: call
 * hal_esp32_init() from the task that runs the bus, and keep it on its core.
 *
 * The data bus (GPIO 4-11) stays on the register, written in ONE access
 * from a copy kept here. Nothing else may therefore write GPIO 0-31
 * outputs behind this file's back. */
#include "hal.h"
#include "pins.h"
#include "driver/dedic_gpio.h"
#include "driver/gpio.h"
#include "esp_attr.h"
#include "esp_cpu.h"
#include "esp_timer.h"
#include "hal/dedic_gpio_cpu_ll.h"
#include "soc/gpio_struct.h"

#include <stdlib.h>

#define CPU_MHZ   240
_Static_assert(PIN_STB_LO == 12 && PIN_STB_HI == 13 && PIN_STB_D == 14, "hal_esp32_inline.h expects the strobes on GPIO 12-14");
_Static_assert(PIN_S_WRQ == 15 && PIN_S_VALID == 16 && PIN_S_NDMA == 17, "hal_esp32_inline.h expects the status pins on GPIO 15-17");

uint32_t hal_out_copy;              /* GPIO 0-31 output register as last written here */

void hal_esp32_init(void) {
    static const int pins[] = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 38, 41, 42, 46, 48};
    for (unsigned i = 0; i < sizeof pins / sizeof pins[0]; i++) {
        gpio_reset_pin(pins[i]);                        /* plain GPIO, input, no pull */
        gpio_set_pull_mode(pins[i], GPIO_FLOATING);
        gpio_set_direction(pins[i], GPIO_MODE_INPUT);
        gpio_set_drive_capability(pins[i], GPIO_DRIVE_CAP_2);
    }
    hal_out_copy = 0;
    GPIO.out_w1tc = 0xFFFFFFFFu & ~((1u << 19) | (1u << 20));      /* all low; GPIO 19/20 are the USB port */

    static const int strobes[] = {PIN_STB_LO, PIN_STB_HI, PIN_STB_D};
    static const int status[] = {PIN_S_WRQ, PIN_S_VALID, PIN_S_NDMA};
    dedic_gpio_bundle_handle_t ob, ib;
    dedic_gpio_bundle_config_t oc = {.gpio_array = strobes, .array_size = 3, .flags = {.out_en = 1}};
    dedic_gpio_bundle_config_t ic = {.gpio_array = status, .array_size = 3, .flags = {.in_en = 1}};
    uint32_t mask;
    ESP_ERROR_CHECK(dedic_gpio_new_bundle(&oc, &ob));
    ESP_ERROR_CHECK(dedic_gpio_get_out_mask(ob, &mask));
    if (mask != 7u) abort();                            /* hal_esp32_inline.h counts on channels 0-2 */
    ESP_ERROR_CHECK(dedic_gpio_new_bundle(&ic, &ib));
    ESP_ERROR_CHECK(dedic_gpio_get_in_mask(ib, &mask));
    if (mask != 7u) abort();
    dedic_gpio_cpu_ll_write_mask(7u, 0);
    for (int i = 0; i < 3; i++) gpio_set_direction(strobes[i], GPIO_MODE_INPUT);   /* the driver turns them on */
}

uint64_t IRAM_ATTR hal_now_ns(void) { return (uint64_t)esp_timer_get_time() * 1000; }
