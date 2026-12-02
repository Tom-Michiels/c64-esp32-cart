/* The simulated ESP32: runs the firmware in its own thread and makes every
 * hal.h call cost simulated time, so firmware and C64 advance together. */
#ifndef ESP_H
#define ESP_H
#include <stdint.h>

typedef struct {
    double op_ns;           /* cost of one GPIO register access */
    /* As measured on a real ESP32-S3 (firmware/esp32/bench_result.txt); 0 = use op_ns:
     * a register write, a register read, an access through the fast pin instructions
     * (strobes, status), a data-bus write and a whole strobe, the last two including
     * the driver's own code around them. */
    double write_ns, read_ns, fast_ns, md_ns, pulse_ns;
    double stall_rate_hz;   /* random stalls (interrupts, cache misses): how often */
    double stall_min_ns, stall_max_ns;
    int stall_in_strobe;    /* 1: a stall may also fall inside a strobe (an ESP32 pin layer that leaves interrupts on) */
    double start_ns;        /* when the firmware's main starts */
    uint32_t seed;
} esp_cfg_t;

extern esp_cfg_t esp_cfg;
extern unsigned long esp_ops, esp_stalls, esp_unknown_reads;

void esp_start(void (*fw_main)(void));
void esp_run_until(double t_ns);    /* let the firmware act up to this time */
int  esp_finished(void);            /* fw_main returned */
void esp_stop(void);                /* end the firmware thread */
double esp_time(void);

#endif
