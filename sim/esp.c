#include "esp.h"
#include <pthread.h>
#include <stdlib.h>
#include <string.h>
#include "netsim.h"
#include "../firmware/core/hal.h"
#include "build/cart_netlist.h"

esp_cfg_t esp_cfg = {.op_ns = 50.0, .write_ns = 63, .read_ns = 76, .fast_ns = 21, .md_ns = 94, .pulse_ns = 120,
                     .seed = 1, .start_ns = 2e6};     /* the firmware starts after the power-on clear of U12 */
unsigned long esp_ops, esp_stalls, esp_unknown_reads;

static pthread_t thread;
static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t cv = PTHREAD_COND_INITIALIZER;
static double fw_time, horizon;
static int fw_blocked, fw_done, stopping, started;
static void (*entry)(void);
static uint8_t g_out[49], g_dir[49];
static uint32_t rs;
static int in_strobe;       /* a fast strobe is high: the real pin layer holds interrupts off here */

static double frand(void) {
    rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5;
    return (rs & 0xFFFFFF) / (double)0x1000000;
}

/* Spend simulated time, then return when the C64 side has caught up. */
static void spend(double cost) {
    pthread_mutex_lock(&mu);
    fw_time += cost;
    if (esp_cfg.stall_rate_hz > 0 && (!in_strobe || esp_cfg.stall_in_strobe) && frand() < esp_cfg.stall_rate_hz * cost * 1e-9) {
        fw_time += esp_cfg.stall_min_ns + frand() * (esp_cfg.stall_max_ns - esp_cfg.stall_min_ns);
        esp_stalls++;
    }
    while (fw_time > horizon && !stopping) {
        fw_blocked = 1;
        pthread_cond_broadcast(&cv);
        pthread_cond_wait(&cv, &mu);
    }
    if (stopping) { fw_blocked = 1; pthread_cond_broadcast(&cv); pthread_mutex_unlock(&mu); pthread_exit(NULL); }
    ns_now = fw_time;
    esp_ops++;
    pthread_mutex_unlock(&mu);
}

static void *run(void *arg) {
    (void)arg;
    spend(esp_cfg.start_ns);
    entry();
    pthread_mutex_lock(&mu);
    fw_done = 1;
    pthread_cond_broadcast(&cv);
    pthread_mutex_unlock(&mu);
    return NULL;
}

void esp_start(void (*fw_main)(void)) {
    memset(g_out, 0, sizeof g_out); memset(g_dir, 0, sizeof g_dir);
    fw_time = 0; horizon = -1; fw_blocked = fw_done = stopping = 0;
    esp_ops = esp_stalls = esp_unknown_reads = 0;
    rs = esp_cfg.seed ? esp_cfg.seed : 1;
    entry = fw_main; started = 1;
    pthread_create(&thread, NULL, run, NULL);
}

void esp_run_until(double t) {
    if (!started) return;
    pthread_mutex_lock(&mu);
    horizon = t;
    if (!fw_done && fw_time <= horizon) {
        fw_blocked = 0;
        pthread_cond_broadcast(&cv);
        while (!fw_blocked && !fw_done) pthread_cond_wait(&cv, &mu);
    }
    pthread_mutex_unlock(&mu);
}

int esp_finished(void) { return fw_done; }
double esp_time(void) { return fw_time; }

void esp_stop(void) {
    if (!started) return;
    pthread_mutex_lock(&mu);
    stopping = 1;
    pthread_cond_broadcast(&cv);
    pthread_mutex_unlock(&mu);
    pthread_join(thread, NULL);
    started = 0;
}

/* ------------------------------------------------------------ hal.h */
static void apply(int g) {
    int n = GPIO_NET[g];
    if (n >= 0) ns_ext(n, g_dir[g] ? (g_out[g] ? V1 : V0) : VZ);
}
static void each(uint32_t lo, uint32_t hi, uint8_t *arr, uint8_t v) {
    for (int g = 0; g < 32; g++) if (lo & (1u << g)) { arr[g] = v; apply(g); }
    for (int g = 32; g < 49; g++) if (hi & (1u << (g - 32))) { arr[g] = v; apply(g); }
    ns_settle();
}
/* What each kind of access costs. The strobes (GPIO 12-14) and the status pins go the fast way on the real chip. */
#define FAST_OUT 0x7000u
static double cost_write(void) { return esp_cfg.write_ns > 0 ? esp_cfg.write_ns : esp_cfg.op_ns; }
static double cost_read(void) { return esp_cfg.read_ns > 0 ? esp_cfg.read_ns : esp_cfg.op_ns; }
static double cost_fast(void) { return esp_cfg.fast_ns > 0 ? esp_cfg.fast_ns : esp_cfg.op_ns; }
static double cost_out(uint32_t lo, uint32_t hi) { return (!hi && !(lo & ~FAST_OUT)) ? cost_fast() : cost_write(); }

void hal_out_set(uint32_t lo, uint32_t hi) { spend(cost_out(lo, hi)); each(lo, hi, g_out, 1); }
void hal_out_clr(uint32_t lo, uint32_t hi) { spend(cost_out(lo, hi)); each(lo, hi, g_out, 0); }
void hal_pulse(uint32_t lo, uint32_t hi) {
    if (esp_cfg.pulse_ns > 0 && !hi && !(lo & ~FAST_OUT)) {     /* as measured: 50 ns high, the rest around it */
        double rest = (esp_cfg.pulse_ns - 50) / 2;
        spend(rest); each(lo, hi, g_out, 1);
        in_strobe = 1; spend(50); in_strobe = 0;
        each(lo, hi, g_out, 0);
        spend(rest);
        return;
    }
    spend(cost_out(lo, hi)); each(lo, hi, g_out, 1);
    spend(40);
    spend(cost_out(lo, hi)); each(lo, hi, g_out, 0);
}
void hal_out_lo(uint32_t mask, uint32_t value) {
    spend(esp_cfg.md_ns > 0 ? esp_cfg.md_ns : cost_write());
    for (int g = 0; g < 32; g++) if (mask & (1u << g)) { g_out[g] = (value >> g) & 1; apply(g); }
    ns_settle();
}
void hal_dir_out(uint32_t lo, uint32_t hi) { spend(cost_write()); each(lo, hi, g_dir, 1); }
void hal_dir_in(uint32_t lo, uint32_t hi) { spend(cost_write()); each(lo, hi, g_dir, 0); }
static uint32_t read_pins(int first, int last) {
    uint32_t v = 0;
    for (int g = first; g <= last; g++) {
        int n = GPIO_NET[g];
        if (n < 0) continue;
        int x = ns_get(n);
        if (x == V1) v |= 1u << (g - first);
        else if (x != V0) { esp_unknown_reads++; if (frand() < 0.5) v |= 1u << (g - first); }
    }
    return v;
}
uint32_t hal_in_lo(void) { spend(cost_read()); return read_pins(0, 31); }
uint32_t hal_in_hi(void) { spend(cost_read()); return read_pins(32, 48); }
uint32_t hal_in_status(void) { spend(cost_fast()); return read_pins(0, 31); }
void hal_delay_ns(uint32_t ns) { spend((double)ns); }
uint64_t hal_now_ns(void) { spend(esp_cfg.op_ns); return (uint64_t)fw_time; }
