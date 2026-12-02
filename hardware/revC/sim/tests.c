/* Tests of the cartridge in the system simulation.
 *   simtest [--roms DIR] [--seed N] [--op NS] [--stall HZ MIN MAX] [-v] <test>|all
 * Each test has a firmware part (runs in the simulated ESP32) and a C64
 * part, and ends with checks on memory and on the bus statistics. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "sys.h"
#include "netsim.h"
#include "esp.h"
#include "../firmware/core/bus.h"
#include "../firmware/core/hal.h"
#include "../firmware/core/pins.h"
#include "build/cart_netlist.h"

static uint8_t rom_chars[0x1000], rom_basic[0x2000], rom_kernal[0x2000];
static const char *roms_dir = ".";
static uint32_t seed = 1;
static int verbose, fails;

#define CHECK(cond, ...) do { if (!(cond)) { fails++; printf("    FAIL: "); printf(__VA_ARGS__); printf("\n"); } } while (0)

static void load_file(const char *dir, const char *name, uint8_t *dst, size_t n) {
    char path[1024];
    snprintf(path, sizeof path, "%s/%s", dir, name);
    FILE *f = fopen(path, "rb");
    if (!f || fread(dst, 1, n, f) != n) { fprintf(stderr, "cannot read %s\n", path); exit(2); }
    fclose(f);
}

static size_t load_prg(const char *name, uint16_t *addr, uint8_t *dst, size_t max) {
    char path[1024];
    snprintf(path, sizeof path, "build/%s.prg", name);
    FILE *f = fopen(path, "rb");
    if (!f) { fprintf(stderr, "cannot read %s\n", path); exit(2); }
    int lo = fgetc(f), hi = fgetc(f);
    *addr = (uint16_t)(lo | (hi << 8));
    size_t n = fread(dst, 1, max, f);
    fclose(f);
    return n;
}

static void start(int cart, void (*fw)(void)) {
    sys_init(cart, seed, rom_chars, rom_basic, rom_kernal);
    if (cart && fw) esp_start(fw);
}
static void finish(void) { esp_stop(); }

static void print_stats(void) {
    printf("    cycles %lu, /DMA low %lu, cartridge writes %lu reads %lu, ESP32 pin operations %lu\n",
           sys_stats.cycles, sys_stats.dma_cycles, sys_stats.cart_writes, sys_stats.cart_reads, esp_ops);
}
/* Things that must never happen, whatever the test does. */
static void check_clean(int allow_lost_writes) {
    CHECK(ns_stats.contention == 0, "%lu bus contentions", ns_stats.contention);
    CHECK(ns_stats.x_write == 0, "%lu memory writes with unknown signals", ns_stats.x_write);
    CHECK(ns_stats.x_clock == 0, "%lu unknown clock levels", ns_stats.x_clock);
    CHECK(ns_stats.oscillation == 0, "logic did not settle %lu times", ns_stats.oscillation);
    CHECK(sys_stats.dma_unknown == 0, "/DMA undefined in %lu cycles", sys_stats.dma_unknown);
    CHECK(sys_stats.rw_low_in_vic_half == 0, "R/W low in the VIC half of %lu cycles", sys_stats.rw_low_in_vic_half);
    CHECK(sys_stats.side_effect_reads == 0, "%lu cartridge reads of registers that change when read", sys_stats.side_effect_reads);
    CHECK(sys_stats.unknown_write_data == 0, "%lu writes of undefined data", sys_stats.unknown_write_data);
    CHECK(bus_timeouts == 0, "%lu driver timeouts", bus_timeouts);
    if (!allow_lost_writes) CHECK(sys_stats.lost_cpu_writes == 0, "%lu CPU writes lost", sys_stats.lost_cpu_writes);
}

/* ------------------------------------------------- shared firmware parts */
typedef struct { uint8_t page, reg, write, data; } ev_t;
static ev_t evlog[8192];
static int nev, fw_flag, fw_count;

static void fw_wait_c64(void) { while (!bus_c64_running()) hal_delay_ns(200000); }

/* Serve traps until the C64 writes to $DE3F: log each one, hand the bus back, re-arm. */
static void fw_trap_logger(void) {
    bus_init();
    fw_wait_c64();
    bus_set_cfg(CFG_NWL | CFG_NWH);         /* $DFxx traps */
    bus_set_bank(0);                        /* $DExx traps, I/O RAM page 0 */
    bus_arm();
    for (;;) {
        if (!bus_wait_grant(50000000)) continue;
        bus_trap_t t;
        bus_trap_info(&t);
        if (nev < 8192) evlog[nev++] = (ev_t){t.page, t.reg, t.write, t.data};
        if (t.write && t.page == 0 && t.reg == 0x3F) {
            bus_set_cfg(CFG_NWL | CFG_NWH | CFG_NTRAP2);
            bus_set_bank(BANK_NTRAP1);
            bus_release();
            fw_flag = 1;
            return;
        }
        bus_release();
        bus_arm();
    }
}

static int run_prg(const char *name, unsigned long max_cycles) {
    static uint8_t buf[4096];
    uint16_t addr;
    size_t n = load_prg(name, &addr, buf, sizeof buf);
    sys_run(2500000);                       /* BASIC is up */
    sys_load(addr, buf, n);
    sys_ram()[0xC1FF] = 0;
    char cmd[16];
    snprintf(cmd, sizeof cmd, "SYS%u\r", addr);
    sys_type(cmd);
    for (unsigned long i = 0; i < max_cycles; i += 1000) {
        sys_run(1000);
        if (sys_ram()[0xC1FF] == 0xA5) return 1;
    }
    return 0;
}

/* ------------------------------------------------------------------ boot */
static void fw_idle(void) { bus_init(); }

static void t_boot(void) {
    /* The C64 must start as if nothing were plugged in, from any power-up state. */
    unsigned long powerup_dma = 0;
    for (uint32_t s = 1; s <= 8; s++) {
        seed = s;
        start(1, fw_idle);
        sys_run(2000);
        powerup_dma += sys_stats.dma_cycles;
        unsigned long before = sys_stats.dma_cycles;
        sys_run(2700000);
        char line[41];
        sys_screen_text(line, 5);
        CHECK(!strncmp(line, "READY.", 6), "seed %u: no READY prompt, line 5 is \"%.20s\"", s, line);
        CHECK(sys_stats.dma_cycles == before, "seed %u: /DMA low after power-up", s);
        check_clean(0);
        finish();
    }
    if (powerup_dma) printf("    note: /DMA was low for %lu cycle(s) right at power-up (C64 still in reset)\n", powerup_dma);
    seed = 1;
}

/* ------------------------------------------------------------ reset load */
static uint8_t pattern[600], readback[600];
static int rb_ok;
static void fw_reset_load(void) {
    bus_init();
    bus_c64_reset(1);
    hal_delay_ns(5000000);
    bus_force();
    for (int i = 0; i < 600; i++) pattern[i] = (uint8_t)(i * 7 + 3);
    bus_write(0xC000, pattern, 600);                    /* C64 RAM */
    bus_read(0xC000, readback, 600);
    rb_ok = !memcmp(pattern, readback, 600);
    bus_set_cfg(CFG_NWH | CFG_NTRAP2);                  /* writes now also go to the ROML RAM */
    bus_set_bank(BANK_NTRAP1 | 5);
    bus_write(0x8000, pattern, 300);                    /* bank 5 */
    bus_set_bank(BANK_NTRAP1 | 6);
    bus_write(0x9F00, pattern + 300, 256);              /* bank 6 */
    bus_set_cfg(CFG_NWL | CFG_NWH | CFG_NTRAP2);
    bus_set_bank(BANK_NTRAP1);
    bus_park();
    bus_release();
    bus_c64_reset(0);
    fw_flag = 1;
}

static void t_reset_load(void) {
    fw_flag = 0;
    start(1, fw_reset_load);
    for (int i = 0; i < 400 && !fw_flag; i++) sys_run(10000);
    CHECK(fw_flag, "firmware did not finish");
    CHECK(rb_ok, "read-back of C64 RAM differs from what was written");
    CHECK(!memcmp(sys_ram() + 0xC000, pattern, 600), "C64 RAM at $C000 is wrong");
    uint8_t *u17 = ns_ram("U17", NULL);
    CHECK(!memcmp(u17 + 5 * 0x2000, pattern, 300), "ROML RAM bank 5 is wrong");
    CHECK(!memcmp(u17 + 6 * 0x2000 + 0x1F00, pattern + 300, 256), "ROML RAM bank 6 is wrong");
    sys_run(2700000);
    char line[41];
    sys_screen_text(line, 5);
    CHECK(!strncmp(line, "READY.", 6), "C64 did not boot after the load");
    CHECK(!memcmp(sys_ram() + 0xC000, pattern, 600), "the loaded data did not survive the boot");
    check_clean(0);
    if (verbose) print_stats();
    finish();
}

/* ----------------------------------------------------------- store modes */
static void t_modes(void) {
    nev = 0; fw_flag = 0;
    start(1, fw_trap_logger);
    int done = run_prg("modes", 3000000);
    CHECK(done, "the C64 program did not finish");
    static const struct { int idx; uint8_t want; const char *what; } EXP[] = {
        {0x00, 0x11, "STA $DE00"}, {0x02, 0x22, "STA $DE00,X"}, {0x03, 0x33, "STA $DE00,Y"},
        {0x04, 0x44, "STA ($FB),Y"}, {0x05, 0x51, "INC $DE05"}, {0x06, 0x66, "STX $DE06"},
        {0x07, 0x77, "STY $DE07"}, {0x0B, 0x76, "ASL $DE0B"}, {0x0C, 0xCC, "STA $DE0C,X (X=0)"},
        {0x10, 0x88, "STA $DF08"}, {0x11, 0xAA, "STA $DEFF,X -> $DF09"},
    };
    uint8_t *r = sys_ram() + 0xC100;
    for (size_t i = 0; i < sizeof EXP / sizeof EXP[0]; i++)
        CHECK(r[EXP[i].idx] == EXP[i].want, "%-22s read back $%02X, expected $%02X", EXP[i].what, r[EXP[i].idx], EXP[i].want);
    int writes = 0;
    for (int i = 0; i < nev; i++) writes += evlog[i].write;
    printf("    firmware saw %d traps, %d of them writes; CPU writes lost: %lu\n", nev, writes, sys_stats.lost_cpu_writes);
    check_clean(0);
    finish();
}

/* -------------------------------------------------- back-to-back writes */
static void t_pair(void) {
    nev = 0; fw_flag = 0;
    start(1, fw_trap_logger);
    int done = run_prg("pair", 3000000);
    CHECK(done, "the C64 program did not finish");
    int n[3] = {0, 0, 0};
    for (int i = 0; i < nev; i++) if (evlog[i].write && evlog[i].page == 0 && evlog[i].reg < 3) n[evlog[i].reg]++;
    CHECK(n[0] == 50 && n[1] == 50 && n[2] == 50, "firmware saw %d/%d/%d of 50/50/50 register writes", n[0], n[1], n[2]);
    check_clean(0);
    finish();
}

/* ------------------------------------------------------------ throughput */
static uint8_t big[4096], big_rb[4096];
static uint64_t t_write_ns, t_read_ns;
static void fw_throughput(void) {
    bus_init();
    fw_wait_c64();
    bus_set_bank(0);
    bus_arm();
    while (!bus_wait_grant(50000000)) {}
    for (int i = 0; i < 4096; i++) big[i] = (uint8_t)(i ^ (i >> 5) ^ 0x3C);
    uint64_t t0 = hal_now_ns();
    bus_write(0x2000, big, 4096);
    uint64_t t1 = hal_now_ns();
    bus_read(0x2000, big_rb, 1024);
    uint64_t t2 = hal_now_ns();
    t_write_ns = t1 - t0; t_read_ns = t2 - t1;
    bus_park();
    bus_set_bank(BANK_NTRAP1);
    bus_release();
    fw_flag = 1;
}

static void t_throughput(void) {
    static const uint8_t prog[] = {0x8D, 0x00, 0xDE, 0x4C, 0x03, 0xC0};    /* STA $DE00 ; JMP * */
    static const double OPS[] = {25, 50, 100};
    double keep = esp_cfg.op_ns;
    for (int k = 0; k < 3; k++) {
        esp_cfg.op_ns = OPS[k];
        fw_flag = 0;
        start(1, fw_throughput);
        sys_run(2500000);
        sys_load(0xC000, prog, sizeof prog);
        sys_type("SYS49152\r");
        for (int i = 0; i < 400 && !fw_flag; i++) sys_run(10000);
        CHECK(fw_flag, "firmware did not finish");
        CHECK(!memcmp(sys_ram() + 0x2000, big, 4096), "written block is wrong in C64 RAM");
        CHECK(!memcmp(big_rb, big, 1024), "read-back differs");
        printf("    %3.0f ns per pin operation: write %.2f cycles/byte, read %.2f cycles/byte\n",
               OPS[k], t_write_ns / 1015.0 / 4096, t_read_ns / 1015.0 / 1024);
        check_clean(0);
        finish();
    }
    esp_cfg.op_ns = keep;
}

/* --------------------------------------------------------- bad-line grab */
static uint8_t peek[16];
static uint32_t late_ns;                    /* how long the ESP32 dawdles between "safe now" and taking the bus */
static void fw_badline(void) {
    bus_init();
    fw_wait_c64();
    hal_delay_ns(2600000000u);              /* BASIC up, test program started */
    fw_count = 0;
    for (int i = 0; i < 150; i++) {
        if (!bus_wait_badline(100000000)) continue;
        if (late_ns) hal_delay_ns(late_ns);
        bus_force();
        bus_read(0xC200, peek, 8);
        bus_park();
        bus_release();
        fw_count++;
        hal_delay_ns(3000000);
    }
    fw_flag = 1;
}

static void badline_run(const char *label) {
    static uint8_t buf[4096];
    uint16_t addr;
    size_t n = load_prg("spin", &addr, buf, sizeof buf);
    fw_flag = 0;
    start(1, fw_badline);
    sys_run(2500000);
    sys_load(addr, buf, n);
    sys_ram()[0xC1FF] = 0;
    sys_type("SYS49152\r");
    for (int i = 0; i < 300 && !fw_flag; i++) sys_run(10000);
    int passes = sys_ram()[0xC1F0] | (sys_ram()[0xC1F1] << 8);
    printf("    %s: %d grabs, program made %d passes, %s; CPU writes lost %lu, floating-bus cycles %lu\n", label, fw_count, passes,
           sys_ram()[0xC1FF] == 0xEE ? "AND DETECTED CORRUPTION" : "no corruption seen", sys_stats.lost_cpu_writes, sys_stats.floating_bus_cycles);
}

static void t_badline(void) {
    badline_run("punctual ESP32");
    CHECK(fw_flag, "firmware did not finish");
    CHECK(fw_count > 100, "only %d grabs succeeded", fw_count);
    CHECK(sys_ram()[0xC1FF] != 0xEE && (sys_ram()[0xC1F0] | sys_ram()[0xC1F1]), "the C64 program was disturbed");
    CHECK(peek[1] == (1 ^ 0x5A) && peek[7] == (7 ^ 0x5A), "memory read during the grab is wrong");
    check_clean(0);
    finish();
}

static void t_badline_late(void) {
    /* The same with an ESP32 that is sometimes interrupted for 5-60 microseconds. */
    esp_cfg_t keep = esp_cfg;
    esp_cfg.stall_rate_hz = 3000; esp_cfg.stall_min_ns = 5000; esp_cfg.stall_max_ns = 60000;
    badline_run("ESP32 with 5-60 us stalls");
    CHECK(sys_stats.lost_cpu_writes == 0 && sys_ram()[0xC1FF] != 0xEE, "a late grab cut off the running program");
    check_clean(1);
    finish();
    esp_cfg = keep;
}

static void t_badline_window(void) {
    /* How late may the ESP32 be after it has seen the bad line? Not a pass/fail test on its own:
     * it measures the window that the firmware has to hit every single time. */
    static const uint32_t LATE[] = {0, 10000, 20000, 30000, 36000, 40000, 50000};
    int first_bad = -1;
    for (int k = 0; k < 7; k++) {
        late_ns = LATE[k];
        char label[40];
        snprintf(label, sizeof label, "%2u us late", LATE[k] / 1000);
        badline_run(label);
        if (first_bad < 0 && (sys_stats.lost_cpu_writes || sys_ram()[0xC1FF] == 0xEE)) first_bad = k;
        finish();
    }
    late_ns = 0;
    CHECK(first_bad < 0, "a grab that comes %u us after the safe moment was detected cuts into the running program; nothing in the hardware prevents it", LATE[first_bad < 0 ? 0 : first_bad] / 1000);
}

/* ------------------------------------------------------------- registry */
static const struct { const char *name; void (*fn)(void); const char *what; } TESTS[] = {
    {"boot", t_boot, "C64 boots to BASIC with the idle cartridge, 8 power-up states"},
    {"reset_load", t_reset_load, "ESP32 loads C64 RAM and the ROM memory while holding reset"},
    {"modes", t_modes, "every store instruction to $DExx/$DFxx with traps on"},
    {"pair", t_pair, "register writes four cycles apart are all seen"},
    {"throughput", t_throughput, "block write and read speed for three ESP32 pin speeds"},
    {"badline", t_badline, "taking the bus on bad lines under a running program"},
    {"badline_late", t_badline_late, "the same with an ESP32 that is sometimes late"},
    {"badline_window", t_badline_window, "how late a bad-line grab may be before it does damage"},
};

int main(int argc, char **argv) {
    const char *which = NULL;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--roms") && i + 1 < argc) roms_dir = argv[++i];
        else if (!strcmp(argv[i], "--seed") && i + 1 < argc) seed = (uint32_t)atoi(argv[++i]);
        else if (!strcmp(argv[i], "--op") && i + 1 < argc) esp_cfg.op_ns = atof(argv[++i]);
        else if (!strcmp(argv[i], "--stall") && i + 3 < argc) {
            esp_cfg.stall_rate_hz = atof(argv[++i]); esp_cfg.stall_min_ns = atof(argv[++i]); esp_cfg.stall_max_ns = atof(argv[++i]);
        }
        else if (!strcmp(argv[i], "-v")) { verbose = 1; sys_trace = 1; ns_log = stderr; }
        else which = argv[i];
    }
    if (!which) { fprintf(stderr, "usage: simtest [--roms DIR] [--seed N] [--op NS] [-v] <test>|all\n"); return 2; }
    load_file(roms_dir, "chargen-901225-01.bin", rom_chars, sizeof rom_chars);
    load_file(roms_dir, "basic-901226-01.bin", rom_basic, sizeof rom_basic);
    load_file(roms_dir, "kernal-901227-03.bin", rom_kernal, sizeof rom_kernal);
    int total = 0, failed = 0;
    for (size_t i = 0; i < sizeof TESTS / sizeof TESTS[0]; i++) {
        if (strcmp(which, "all") && strcmp(which, TESTS[i].name)) continue;
        int before = fails;
        printf("%-12s %s\n", TESTS[i].name, TESTS[i].what);
        TESTS[i].fn();
        total++;
        if (fails != before) failed++; else printf("    ok\n");
    }
    printf("%d test(s), %d failed, cartridge rev %s\n", total, failed, CART_REV);
    return failed ? 1 : 0;
}
