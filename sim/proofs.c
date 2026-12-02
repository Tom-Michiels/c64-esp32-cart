/* One proof per use case: is the hardware enough for it, with real 6510 code
 * on one side and the real bus driver on the other?  These are not the
 * applications, only their riskiest step. Included by tests.c.
 *
 * Each proof has a firmware part (fw_*, what the ESP32 would run) and a C64
 * part (tests/<name>.asm). */

static int on_screen(const char *text) {
    char line[41];
    for (int row = 0; row < 25; row++) {
        sys_screen_text(line, row);
        if (strstr(line, text)) return 1;
    }
    return 0;
}

static int run_until_flag(unsigned long max_cycles) {
    for (unsigned long i = 0; i < max_cycles; i += 1000) {
        sys_run(1000);
        if (sys_ram()[0xC1FF] == 0xA5) return 1;
        if (sys_ram()[0xC1FF] == 0xEE) return 0;
    }
    return 0;
}

/* ============================================================ boot menu */
/* Use cases 2 and 7: with the C64 held in reset the ESP32 puts a boot
 * program into the ROM memory and announces a cartridge. The boot program
 * asks for the cartridge to be switched off, starts BASIC, asks for the
 * chosen program, and runs it. */
static uint8_t boot_rom[512], boot_prg[64];
static size_t boot_rom_n, boot_prg_n;
static int boot_cmds[4], boot_ncmd;

static void fw_bootmenu(void) {
    bus_init();
    bus_c64_reset(1);
    hal_delay_ns(5000000);
    if (!bus_request(10000000)) return;
    bus_set_cfg(CFG_WLEN);
    bus_set_bank(0);
    bus_write(0x8000, boot_rom, boot_rom_n);            /* the boot image, bank 0 */
    bus_park();
    bus_set_cfg(CFG_EXROM);                             /* "an 8 KB cartridge is plugged in" */
    bus_set_bank(BANK_TRAP1);
    bus_arm(1);
    bus_release();
    bus_c64_reset(0);
    for (;;) {
        if (!bus_wait_grant(50000000)) continue;
        bus_trap_t t;
        bus_trap_info(&t);
        if (t.write && t.page == 0 && t.reg == 0) {
            if (boot_ncmd < 4) boot_cmds[boot_ncmd++] = t.data;
            if (t.data == 1) bus_set_cfg(0);            /* cartridge off: BASIC ROM is back at $A000 */
            if (t.data == 2) {                          /* the program the user picked, as a BASIC LOAD would leave it */
                uint8_t end[2] = {(uint8_t)(0x0801 + boot_prg_n), (uint8_t)((0x0801 + boot_prg_n) >> 8)};
                bus_write(0x0801, boot_prg, boot_prg_n);
                bus_write(0x002D, end, 2);
                bus_park();
                bus_arm(0);
                bus_set_bank(0);
                bus_release();
                fw_flag = 1;
                return;
            }
        }
        bus_release();
    }
}

static void t_bootmenu(void) {
    uint16_t addr;
    boot_rom_n = load_prg("bootrom", &addr, boot_rom, sizeof boot_rom);
    /* 10 POKE49663,165:PRINT"HELLO FROM SD" */
    static const uint8_t line[] = {0x0A, 0x00, 0x97, '4', '9', '6', '6', '3', ',', '1', '6', '5', 0x3A, 0x99, 0x22,
                                   'H', 'E', 'L', 'L', 'O', ' ', 'F', 'R', 'O', 'M', ' ', 'S', 'D', 0x22, 0x00};
    uint16_t next = (uint16_t)(0x0801 + 2 + sizeof line);
    boot_prg[0] = (uint8_t)next; boot_prg[1] = (uint8_t)(next >> 8);
    memcpy(boot_prg + 2, line, sizeof line);
    boot_prg[2 + sizeof line] = 0; boot_prg[3 + sizeof line] = 0;
    boot_prg_n = sizeof line + 4;
    fw_flag = 0; boot_ncmd = 0;
    start(1, fw_bootmenu);
    sys_ram()[0xC1FF] = 0;
    int done = run_until_flag(6000000);
    sys_run(300000);
    CHECK(addr == 0x8000, "boot image is not at $8000");
    CHECK(fw_flag, "firmware did not get to the end");
    CHECK(boot_ncmd == 2 && boot_cmds[0] == 1 && boot_cmds[1] == 2, "firmware saw %d commands (%d, %d), expected 1 then 2",
          boot_ncmd, boot_cmds[0], boot_cmds[1]);
    CHECK(done, "the loaded BASIC program did not run");
    CHECK(on_screen("38911 BASIC BYTES FREE"), "BASIC did not start with its full memory");
    CHECK(on_screen("HELLO FROM SD"), "the program's output is not on the screen");
    CHECK(on_screen("READY."), "no READY prompt after the program");
    CHECK(!memcmp(ns_ram("U17", NULL), boot_rom, boot_rom_n), "boot image is not in the ROM memory");
    CHECK(ns_get(N_nEXROM) == V1, "/EXROM still low");
    printf("    boot image %zu bytes, program %zu bytes; C64 halted for %lu cycles in all\n", boot_rom_n, boot_prg_n, sys_stats.dma_cycles);
    check_clean(0);
    finish();
}

/* ====================================================== cartridge image */
/* Use case 3: a bank-switched cartridge. The cartridge's own register is
 * emulated by the ESP32: the write halts the CPU, the ESP32 sets the bank
 * register, the CPU carries on and sees the new bank. */
#define CRT_BANKS 4
static uint8_t crt_img[CRT_BANKS][0x2000];
static int crt_writes, crt_reads;

static void fw_crt(void) {
    bus_init();
    bus_c64_reset(1);
    hal_delay_ns(5000000);
    if (!bus_request(10000000)) return;
    bus_set_cfg(CFG_WLEN);
    for (int b = 0; b < CRT_BANKS; b++) {
        bus_set_bank((uint8_t)b);
        bus_write(0x8000, crt_img[b], 0x2000);
    }
    bus_set_cfg(0);
    uint8_t under = 0xEE;
    bus_write(0x9000, &under, 1);                       /* what the C64's own RAM holds there */
    bus_park();
    bus_set_cfg(CFG_EXROM);
    bus_set_bank(BANK_TRAP1);                           /* bank 0, register traps on */
    bus_arm(1);
    bus_release();
    bus_c64_reset(0);
    for (;;) {
        if (!bus_wait_grant(50000000)) continue;
        bus_trap_t t;
        bus_trap_info(&t);
        if (t.page == 0 && t.reg == 0 && t.write) {
            crt_writes++;
            if (t.data & 0x80) bus_set_cfg(0);                              /* cartridge off */
            else bus_set_bank((uint8_t)((t.data & BANK_MASK) | BANK_TRAP1));
        } else crt_reads++;
        bus_release();
    }
}

static void t_crt(void) {
    static uint8_t code[1024];
    uint16_t addr;
    size_t n = load_prg("crt", &addr, code, sizeof code);
    uint8_t sums[CRT_BANKS];
    for (int b = 0; b < CRT_BANKS; b++) {
        memset(crt_img[b], 0xFF, 0x2000);
        memcpy(crt_img[b], code, n);
        crt_img[b][0x1000] = (uint8_t)(0xB0 + b);
        sums[b] = 0;
        for (int i = 0; i < 256; i++) {
            crt_img[b][0x1100 + i] = (uint8_t)(i * 3 + b * 17 + 1);
            sums[b] = (uint8_t)(sums[b] + crt_img[b][0x1100 + i]);
        }
    }
    crt_writes = crt_reads = 0;
    start(1, fw_crt);
    sys_ram()[0xC1FF] = 0;
    int done = run_until_flag(4000000);
    uint8_t *r = sys_ram();
    CHECK(done, "the cartridge program did not finish");
    for (int b = 0; b < CRT_BANKS; b++) {
        CHECK(r[0xC100 + b] == 0xB0 + b, "bank %d: read $%02X at $9000, expected $%02X", b, r[0xC100 + b], 0xB0 + b);
        CHECK(r[0xC110 + b] == sums[b], "bank %d: checksum of 256 bytes is $%02X, expected $%02X", b, r[0xC110 + b], sums[b]);
    }
    CHECK(r[0xC120] == 0xB1, "STA $DE00,X did not switch to bank 1 (read $%02X)", r[0xC120]);
    CHECK(r[0xC121] == 0xB2, "STA ($FB),Y did not switch to bank 2 (read $%02X)", r[0xC121]);
    CHECK(r[0xC122] == 0xB2, "a read of the register changed the bank (read $%02X)", r[0xC122]);
    CHECK(r[0xC123] == 0xEE, "cartridge off: read $%02X at $9000, expected the RAM underneath ($EE)", r[0xC123]);
    CHECK(crt_writes == 7, "firmware saw %d register writes, expected 7", crt_writes);
    printf("    %d banks of 8 KB loaded in reset; %d register writes and %d read served while running\n",
           CRT_BANKS, crt_writes, crt_reads);
    check_clean(0);
    finish();
}

/* ===================================================== memory expansion */
/* Use case 6: the register block of a 17xx RAM expansion lives in the I/O
 * RAM. Writing the command register halts the CPU; the ESP32 reads the
 * registers and moves the block between C64 memory and its own. */
static uint8_t reu_mem[0x20000], reu_buf[0x400];
static int reu_cmds, reu_other;

static void fw_reu(void) {
    bus_init();
    fw_wait_c64();
    bus_set_cfg(CFG_TRAP2);
    bus_arm(1);
    for (;;) {
        if (!bus_wait_grant(50000000)) continue;
        bus_trap_t t;
        bus_trap_info(&t);
        if (t.page == 1 && t.write && t.reg == 1 && (t.data & 0x80)) {
            uint8_t reg[7];
            bus_read(0xDF02, reg, 7);                   /* C64 address, expansion address, length */
            uint16_t c64a = (uint16_t)(reg[0] | (reg[1] << 8));
            uint32_t ra = (uint32_t)(reg[2] | (reg[3] << 8) | ((reg[4] & 1) << 16));
            uint16_t len = (uint16_t)(reg[5] | (reg[6] << 8));
            if (len <= sizeof reu_buf) {
                if ((t.data & 3) == 0) bus_read(c64a, reu_mem + ra, len);       /* stash */
                else if ((t.data & 3) == 1) bus_write(c64a, reu_mem + ra, len); /* fetch */
            }
            c64a = (uint16_t)(c64a + len); ra += len;   /* as the real one leaves its registers */
            reg[0] = (uint8_t)c64a; reg[1] = (uint8_t)(c64a >> 8);
            reg[2] = (uint8_t)ra; reg[3] = (uint8_t)(ra >> 8); reg[4] = (uint8_t)(0xF8 | (ra >> 16));
            reg[5] = 1; reg[6] = 0;
            bus_write(0xDF02, reg, 7);
            uint8_t status = 0x40;                      /* end of block */
            bus_write(0xDF00, &status, 1);
            bus_park();
            reu_cmds++;
        } else reu_other++;
        bus_release();
    }
}

static void t_reu(void) {
    reu_cmds = reu_other = 0;
    memset(reu_mem, 0, sizeof reu_mem);
    start(1, fw_reu);
    int done = run_prg("reu", 3000000);
    uint8_t *r = sys_ram();
    CHECK(done, "the C64 program did not finish, or found wrong data (flag $%02X)", r[0xC1FF]);
    int ok = 1;
    for (int i = 0; i < 256; i++)
        ok = ok && reu_mem[0x12345 + i] == (uint8_t)(i ^ 0xA5) && reu_mem[0x12445 + i] == (uint8_t)(i ^ 0x3C)
                && reu_mem[0x12545 + i] == (uint8_t)(i ^ 0xC3);
    CHECK(ok, "the block in the ESP32's memory is wrong");
    CHECK(r[0xC1F8] == 0x40, "status register read $%02X, expected $40", r[0xC1F8]);
    CHECK(r[0xC1F9] == 0x01, "length register after the transfer read $%02X, expected $01", r[0xC1F9]);
    CHECK(reu_cmds == 2, "firmware saw %d commands, expected 2", reu_cmds);
    printf("    2 transfers of 768 bytes; %d other register accesses trapped and passed; C64 halted %lu cycles\n",
           reu_other, sys_stats.dma_cycles);
    check_clean(0);
    finish();
}

/* ================================================================ modem */
/* Use case 4: the four registers of a serial chip (as on a SwiftLink
 * cartridge) at $DE00. Reads are answered from the I/O RAM; every access
 * traps, so the ESP32 keeps the registers current. A byte that arrives
 * while the C64 is doing something else is put there on a bad line and
 * announced with /NMI.
 *
 * The ESP32 has to know whether a grant is the answer to its own request or
 * a trap that came first. It leaves a mark for that: its last read in every
 * grant is from page 1 of the address space as the capture latches see it,
 * and only $DExx (page 0) traps. If the mark is still there, nothing trapped. */
static uint8_t modem_tx[16], modem_status;
static int modem_ntx, modem_delivered, modem_traps, modem_own;

static void modem_mark(void) { uint8_t dummy; bus_read(0x0100, &dummy, 1); }

static void fw_modem(void) {
    static const uint8_t incoming[5] = {'W', 'O', 'R', 'L', 'D'};
    uint8_t rx = 0, cfg = 0;
    int receiver_on = 0, rx_full = 0;
    bus_init();
    bus_c64_reset(1);
    hal_delay_ns(5000000);
    if (!bus_request(10000000)) return;
    modem_status = 0x10;                                /* transmit register empty */
    uint8_t zero[4] = {0, 0x10, 0, 0};
    bus_write(0xDE00, zero, 4);
    modem_mark();
    bus_set_bank(BANK_TRAP1);
    bus_arm(1);
    bus_release();
    bus_c64_reset(0);
    for (;;) {
        int want = receiver_on && !rx_full && modem_delivered < 5;
        int ok = want ? bus_request(20000000) : bus_wait_grant(20000000);
        if (!ok) continue;
        bus_trap_t t;
        bus_trap_info(&t);
        if (t.page == 1) {                              /* our mark: this grant is the bad line we asked for */
            modem_own++;
            if (want) {
                rx = incoming[modem_delivered++];
                modem_status |= 0x88;                   /* byte received, interrupt */
                uint8_t two[2] = {rx, modem_status};
                bus_write(0xDE00, two, 2);
                rx_full = 1;
            }
            modem_mark();
            bus_release();
            if (want) bus_set_cfg(cfg |= CFG_NMI);
            hal_delay_ns(300000);                       /* the next byte is not there at once */
            continue;
        }
        modem_traps++;
        if (t.write && t.reg == 0) {                    /* a byte to send; the write also landed in the data cell */
            if (modem_ntx < 16) modem_tx[modem_ntx++] = t.data;
            bus_write(0xDE00, &rx, 1);
        } else if (t.write && t.reg == 2) {
            receiver_on = t.data & 1;
        } else if (!t.write && t.reg == 1) {            /* status was read: the interrupt flag clears */
            if (modem_status & 0x80) {
                modem_status &= 0x7F;
                bus_write(0xDE01, &modem_status, 1);
                bus_set_cfg(cfg &= (uint8_t)~CFG_NMI);
            }
        } else if (!t.write && t.reg == 0) {            /* the received byte was taken */
            rx_full = 0;
            modem_status &= (uint8_t)~0x08;
            bus_write(0xDE01, &modem_status, 1);
        }
        modem_mark();
        bus_release();
    }
}

static void t_modem(void) {
    modem_ntx = modem_delivered = modem_traps = modem_own = 0;
    start(1, fw_modem);
    int done = run_prg("modem", 6000000);
    uint8_t *r = sys_ram();
    CHECK(done, "the terminal program did not finish (received %d of 5 bytes)", r[0xC1F0]);
    CHECK(modem_ntx == 5 && !memcmp(modem_tx, "HELLO", 5), "ESP32 got %d bytes to send: \"%.5s\"", modem_ntx, modem_tx);
    CHECK(!memcmp(r + 0xC200, "WORLD", 5), "C64 received \"%c%c%c%c%c\"", r[0xC200], r[0xC201], r[0xC202], r[0xC203], r[0xC204]);
    CHECK(ns_get(N_nNMI) != V0, "/NMI still low at the end");
    printf("    sent \"%.5s\", received \"%.5s\"; %d register accesses trapped, %d bytes placed on bad lines\n",
           modem_tx, (char *)r + 0xC200, modem_traps, modem_own);
    check_clean(0);
    finish();
}

/* ====================================================== memory read-out */
/* Use cases 8 and 9: a screenshot of a running machine. On bad lines the
 * ESP32 takes the bus without the program's help, reads screen memory,
 * colour memory and the video registers, and pokes one byte. */
static uint8_t shot_screen[1000], shot_colour[1000], shot_vic[4];
static int shot_grabs;

static void fw_readout(void) {
    bus_init();
    fw_wait_c64();
    hal_delay_ns(2600000000u);                          /* BASIC up, the program runs */
    shot_grabs = 0;
    for (int off = 0; off < 2000; off += 200) {         /* 200 bytes per bad line */
        while (!bus_request(100000000)) {}
        if (off < 1000) bus_read((uint16_t)(0x0400 + off), shot_screen + off, 200);
        else bus_read((uint16_t)(0xD800 + off - 1000), shot_colour + off - 1000, 200);
        bus_park();
        bus_release();
        shot_grabs++;
        hal_delay_ns(500000);
    }
    while (!bus_request(100000000)) {}
    bus_read(0xD020, shot_vic, 2);                      /* border and background colour */
    bus_read(0xD011, shot_vic + 2, 1);
    bus_read(0xD018, shot_vic + 3, 1);
    uint8_t poke = 0x77;
    bus_write(0xC1F8, &poke, 1);                        /* a "cheat": one byte changed under the program */
    bus_park();
    bus_release();
    shot_grabs++;
    fw_flag = 1;
}

static void t_readout(void) {
    static uint8_t buf[4096];
    uint16_t addr;
    size_t n = load_prg("spin", &addr, buf, sizeof buf);
    fw_flag = 0;
    start(1, fw_readout);
    sys_run(2500000);
    sys_load(addr, buf, n);
    sys_ram()[0xC1FF] = 0;
    sys_type("SYS49152\r");
    for (int i = 0; i < 400 && !fw_flag; i++) sys_run(10000);
    sys_run(20000);
    uint8_t *r = sys_ram(), *col = sys_color_ram();
    CHECK(fw_flag, "firmware did not finish (%d grabs)", shot_grabs);
    CHECK(!memcmp(shot_screen, r + 0x0400, 1000), "screen memory read by the ESP32 differs from the C64's");
    int colour_ok = 1;
    for (int i = 0; i < 1000; i++) colour_ok = colour_ok && (shot_colour[i] & 0x0F) == (col[i] & 0x0F);
    CHECK(colour_ok, "colour memory read by the ESP32 differs from the C64's");
    CHECK((shot_vic[0] & 0x0F) == 14 && (shot_vic[1] & 0x0F) == 6, "border/background read as %d/%d, expected 14/6", shot_vic[0] & 15, shot_vic[1] & 15);
    CHECK((shot_vic[2] & 0x7F) == 0x1B && (shot_vic[3] | 1) == 0x15, "video registers $D011/$D018 read as $%02X/$%02X", shot_vic[2], shot_vic[3]);
    CHECK(r[0xC1F8] == 0x77, "the poked byte did not arrive");
    int passes = r[0xC1F0] | (r[0xC1F1] << 8);
    CHECK(r[0xC1FF] != 0xEE && passes > 0, "the running program was disturbed");
    char line[41];
    sys_screen_text(line, 1);
    printf("    %d grabs; screen line 1 as read: \"%.38s\"; program made %d passes; C64 halted %lu of %lu cycles\n",
           shot_grabs, line, passes, sys_stats.dma_cycles, sys_stats.cycles);
    check_clean(0);
    finish();
}

/* ============================================================ Doom link */
/* Use case 1: the link code of the Doom prototype (doom/host/cart/link.c)
 * and its C64 program, on the real driver. Once per C64 frame the program
 * writes to $DE00; in that trap the ESP32 reads the control block, writes
 * a whole picture into the hidden buffer, the colour memory of the picture
 * that was just switched to, sound registers and samples. The pictures here
 * are patterns, not Doom's.
 *
 * While the ESP32 holds the bus the C64's processor stands still, and so
 * does its sample player. The link therefore plays the samples itself in
 * that time (cart_set_tick in cart.h). Without that, this test measured
 * 5725 of 7819 samples a second and pauses of 9.9 ms. */
#include "../doom/host/cart/link.h"
#include "../doom/host/cart/cart.h"

static int doom_next;                       /* next frame number to hand over */
static unsigned doom_sample;

static void doom_frame(c64_frame_t *f, int k) {
    for (int i = 0; i < C64_BITMAP_SIZE; i++) f->bitmap[i] = (uint8_t)(i * 7 + k * 13 + (i >> 8));
    for (int i = 0; i < C64_CELLS; i++) {
        f->screen[i] = (uint8_t)(i + k * 5);
        f->colour[i] = (uint8_t)((i + k) & 15);
    }
}
static void doom_audio(uint8_t *sid, uint8_t *samples, int n) {
    for (int i = 0; i < n; i++) samples[i] = (uint8_t)(doom_sample++ & 15);
    for (int i = 0; i < C64_SID_REGS; i++) sid[i] = 0;
}
static void fw_doom(void) {
    static c64_frame_t f;
    bus_init();
    fw_wait_c64();
    cart_open(NULL, 0);
    link_begin(doom_audio);
    link_set_min_interval(2);               /* a new picture every second C64 frame: 25 a second */
    for (;;) {
        if (!link_frame_pending()) {
            doom_frame(&f, doom_next++);
            link_submit_frame(&f);
        }
        link_service_once();
    }
}

static sys_hit_t doom_smp[40000], doom_col[400];

/* Statistics of the sample player: the C64 writes $D418 every 126 cycles when undisturbed. */
static void sample_report(unsigned long from_cycle, unsigned long cycles, unsigned long *max_gap, int *late, int *played) {
    *max_gap = 0; *late = 0; *played = 0;
    unsigned long prev = 0;
    for (int i = 0; i < sys_watch_count(0); i++) {
        if (doom_smp[i].cycle < from_cycle) continue;
        if (prev) {
            unsigned long gap = doom_smp[i].cycle - prev;
            if (gap > *max_gap) *max_gap = gap;
            if (gap > 126 + 40) (*late)++;
        }
        prev = doom_smp[i].cycle;
        (*played)++;
    }
    (void)cycles;
}

static void t_doom(void) {
    static uint8_t prg[2048];
    static c64_frame_t f;
    uint16_t addr;
    size_t n = load_prg("c64doom_cart", &addr, prg, sizeof prg);
    unsigned sys_addr = 0;
    for (size_t i = 0; i < 16 && i < n; i++)
        if (prg[i] == 0x9E) { for (size_t j = i + 1; prg[j] >= '0' && prg[j] <= '9'; j++) sys_addr = sys_addr * 10 + (unsigned)(prg[j] - '0'); break; }
    doom_next = 0; doom_sample = 0;
    start(1, fw_doom);
    sys_run(2500000);
    sys_load(addr, prg, n);
    char cmd[16];
    snprintf(cmd, sizeof cmd, "SYS%u\r", sys_addr);
    sys_type(cmd);
    sys_run(150000);                                    /* program started, first pictures on their way */
    sys_watch(0, 0xD418, doom_smp, 40000);
    sys_watch(1, 0xDBE7, doom_col, 400);                /* the last colour cell */
    unsigned long c0 = sys_stats.cycles, d0 = sys_stats.dma_cycles;
    link_stats_t s0, s1;
    link_get_stats(&s0);
    sys_run(985248);                                    /* one second of C64 time */
    link_get_stats(&s1);
    unsigned long cycles = sys_stats.cycles - c0, halted = sys_stats.dma_cycles - d0;
    for (int i = 0; i < 40000 && !(sys_raster() == 150); i++) sys_run(1);     /* stop in mid-picture, away from the switch */
    uint8_t *r = sys_ram(), *col = sys_color_ram();

    /* the picture on show must be one whole frame, with its own colours */
    int shown = r[0xC003] & 1, k = -1;
    const uint8_t *bm = r + (shown ? 0x6000 : 0x2000), *sc = r + (shown ? 0x4400 : 0x0400);
    for (int c = doom_next - 4; c < doom_next; c++) {
        if (c < 0) continue;
        doom_frame(&f, c);
        if (!memcmp(bm, f.bitmap, C64_BITMAP_SIZE)) { k = c; break; }
    }
    CHECK(sys_addr >= 0x0801 && sys_addr < 0x0900, "could not find the program's start address");
    CHECK(k >= 0, "the buffer on show is not one complete picture");
    if (k >= 0) {
        CHECK(!memcmp(sc, f.screen, C64_CELLS), "screen memory of the picture on show is wrong");
        int ok = 1;
        for (int i = 0; i < C64_CELLS; i++) ok = ok && (col[i] & 15) == f.colour[i];
        CHECK(ok, "colour memory does not belong to the picture on show");
    }
    double secs = cycles / 985248.0;
    double fps = (s1.frames - s0.frames) / secs;
    CHECK(fps > 24.0, "only %.1f pictures per second", fps);
    CHECK(s1.syncs - s0.syncs >= 49, "only %lu of 50 C64 frames were serviced", s1.syncs - s0.syncs);
    int worst = 0, ncol = sys_watch_count(1);
    for (int i = 0; i < ncol; i++) {
        int line = doom_col[i].raster;
        int after = line >= 251 ? line - 251 : line + 312 - 251;      /* lines after the switch at line 251 */
        if (after > worst) worst = after;
    }
    CHECK(ncol > 20 && worst < 312 - 251 + 50, "colour memory finished %d lines after the switch: into the picture", worst);
    unsigned long max_gap; int late, played;
    sample_report(c0, cycles, &max_gap, &late, &played);
    printf("    %.1f pictures per second, %lu bytes per picture burst at most, %lu bytes in all\n",
           fps, s1.max_bytes_per_sync, s1.bytes - s0.bytes);
    printf("    colour memory complete %d raster lines after the switch at worst (border lasts %d)\n", worst, 312 - 251 + 50);
    printf("    C64 processor halted %.0f %% of the time\n", 100.0 * halted / cycles);
    printf("    sound samples: %d played in that second (%.0f due), longest pause %.2f ms, %d pauses over 0.17 ms\n",
           played, cycles / 126.0, max_gap * 1.015e-3, late);
    CHECK(played > 0.97 * cycles / 126.0 && played < 1.03 * cycles / 126.0, "sample rate is off by more than 3 %%");
    CHECK(max_gap < 500, "a pause of %.1f ms in the sample stream", max_gap * 1.015e-3);
    check_clean(0);
    finish();
}
