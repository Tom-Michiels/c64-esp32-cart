/* Bench program for a BARE ESP32-S3 dev board (no cartridge, nothing wired).
 *
 * It answers what the simulation has to assume: how long each kind of pin
 * operation takes, how long the driver needs per byte when it never has to
 * wait for a C64, and how long the processor can be away without warning.
 * Results are printed on the serial console once per run; the strobe pins
 * toggle so a logic analyser can confirm the numbers:
 *   IO12 (STB_LO), IO14 (STB_D), IO4-IO11 (MD bus).
 */
#include <inttypes.h>
#include <stdio.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/gpio.h"
#include "esp_attr.h"
#include "esp_cpu.h"
#include "bus.h"
#include "hal.h"
#include "pins.h"

void hal_esp32_init(void);

#define CPU_MHZ 240
static inline uint32_t now(void) { return esp_cpu_get_cycle_count(); }
static double ns(uint32_t cycles, uint32_t n) { return (double)cycles * 1000.0 / CPU_MHZ / n; }
static uint8_t block[4096];

static void IRAM_ATTR measure(void) {
    enum { N = 20000 };
    uint32_t t0 = now();
    for (int i = 0; i < N; i++) { hal_out_set(LO(PIN_STB_CFG), 0); hal_out_clr(LO(PIN_STB_CFG), 0); }
    uint32_t t_reg_wr = now() - t0;
    t0 = now();
    for (int i = 0; i < N; i++) (void)hal_in_lo();
    uint32_t t_reg_rd = now() - t0;
    t0 = now();
    for (int i = 0; i < N; i++) hal_out_lo(MD_MASK, (uint32_t)i << MD_SHIFT);
    uint32_t t_md = now() - t0;
    t0 = now();
    for (int i = 0; i < N; i++) { hal_out_set(LO(PIN_STB_LO), 0); hal_out_clr(LO(PIN_STB_LO), 0); }
    uint32_t t_fast_wr = now() - t0;
    t0 = now();
    for (int i = 0; i < N; i++) (void)hal_in_status();
    uint32_t t_fast_rd = now() - t0;
    t0 = now();
    for (int i = 0; i < N; i++) hal_pulse(LO(PIN_STB_D), 0);
    uint32_t t_pulse = now() - t0;
    printf("register write %.1f ns, register read %.1f ns, data bus write %.1f ns\n",
           ns(t_reg_wr, 2 * N), ns(t_reg_rd, N), ns(t_md, N));
    printf("fast pin write %.1f ns, fast status read %.1f ns, strobe (50 ns high) %.1f ns\n",
           ns(t_fast_wr, 2 * N), ns(t_fast_rd, N), ns(t_pulse, N));

    /* the real driver, with nothing to wait for (the status pins are pulled low) */
    unsigned long before = bus_timeouts;
    t0 = now();
    bus_write(0x2000, block, sizeof block);
    uint32_t t_write = now() - t0;
    t0 = now();
    bus_read(0x2000, block, 1024);
    uint32_t t_read = now() - t0;
    printf("driver, not waiting for a C64: write %.0f ns per byte, read %.0f ns per byte (timeouts: %lu)\n",
           ns(t_write, sizeof block), ns(t_read, 1024), bus_timeouts - before);

    /* the longest time the loop was away, with interrupts allowed, over about two seconds */
    uint32_t worst = 0, last = now(), end = last + 2u * CPU_MHZ * 1000000u;
    while ((int32_t)(end - last) > 0) {
        uint32_t t = now();
        if (t - last > worst) worst = t - last;
        last = t;
    }
    printf("longest pause of a busy loop in 2 s, interrupts on: %.1f us\n", ns(worst, 1) / 1000.0);
    portDISABLE_INTERRUPTS();
    worst = 0; last = now(); end = last + CPU_MHZ * 200000u;         /* 0.2 s with interrupts off */
    while ((int32_t)(end - last) > 0) {
        uint32_t t = now();
        if (t - last > worst) worst = t - last;
        last = t;
    }
    portENABLE_INTERRUPTS();
    printf("longest pause in 0.2 s, interrupts off: %.2f us\n", ns(worst, 1) / 1000.0);
}

void app_main(void) {
    hal_esp32_init();
    /* no cartridge: hold the status inputs low so the driver sees "idle, not granted" ... */
    gpio_set_pull_mode(PIN_S_WRQ, GPIO_PULLDOWN_ONLY);
    gpio_set_pull_mode(PIN_S_VALID, GPIO_PULLDOWN_ONLY);
    gpio_set_pull_mode(PIN_S_NDMA, GPIO_PULLDOWN_ONLY);
    bus_init();
    for (int i = 0; i < (int)sizeof block; i++) block[i] = (uint8_t)(i * 7);
    for (int run = 1;; run++) {
        printf("\nC64 ESP32 cartridge bench, run %d (bare dev board)\n", run);
        measure();
        vTaskDelay(pdMS_TO_TICKS(3000));
    }
}
