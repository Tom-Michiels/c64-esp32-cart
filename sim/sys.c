/* A C64 with an expansion port, and the cartridge netlist plugged into it.
 *
 * The C64 is the "chips" emulator (pin-level 6510 with the real RDY rule,
 * VIC-II with bad lines, CIAs, real KERNAL and BASIC). Its per-cycle
 * function is replaced by the one below, which adds what an expansion
 * port needs: /DMA (halts the CPU and takes it off the bus), /EXROM and
 * /GAME (memory map), /IO1 /IO2 /ROML /ROMH, BA, /IRQ /NMI /RESET.
 *
 * One C64 cycle = PHI2 low (the VIC's half), then PHI2 high (the CPU's or
 * the cartridge's half). The cartridge netlist is settled at each edge and
 * the simulated ESP32 runs in between.
 */
#define CHIPS_IMPL
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "chips/chips_common.h"
#include "chips/m6502.h"
#include "chips/m6526.h"
#include "chips/m6569.h"
#include "chips/m6581.h"
#include "chips/kbd.h"
#include "chips/mem.h"
#include "chips/clk.h"
#include "systems/c1530.h"
#include "chips/m6522.h"
#include "systems/c1541.h"
#include "systems/c64.h"

#include "sys.h"
#include "netsim.h"
#include "esp.h"
#include "build/cart_netlist.h"

#define CYC  1015.0         /* ns, PAL */
#define HALF 507.0
#define POR_RC_CYCLES 1000  /* how long R11/C14 hold U12 cleared; really about 0.1 s, shortened */

sys_stats_t sys_stats;
int sys_trace;
int sys_ba_early;                   /* 1: BA changes just before the clock falls instead of just after */

static c64_t c64;
static int with_cart;
static double T;                    /* start time of the current cycle */
static unsigned long por_cycles;    /* cycles the C64's own power-on reset still lasts */
static int in_reset, ba_low, ba_run;
static uint32_t rs = 12345;
static uint8_t open_bus = 0xFF;
static struct { uint16_t addr; sys_hit_t *log; int max, n; } watch[4];     /* see sys_watch() */

static const int NA[16] = {N_A0, N_A1, N_A2, N_A3, N_A4, N_A5, N_A6, N_A7, N_A8, N_A9, N_A10, N_A11, N_A12, N_A13, N_A14, N_A15};
static const int ND[8] = {N_D0, N_D1, N_D2, N_D3, N_D4, N_D5, N_D6, N_D7};

static uint32_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return rs; }

enum { TGT_RAM, TGT_BASIC, TGT_KERNAL, TGT_CHAR, TGT_IO, TGT_ROML, TGT_ROMH, TGT_OPEN };
enum { OWN_CPU, OWN_CART, OWN_VIC, OWN_IDLE };

/* The PLA, as far as the CPU's side of it goes. pla_map() is the memory map;
 * pla() adds one more input of the real chip: every product term that selects
 * the I/O area for a READ contains BA. While the video chip holds BA low, a
 * read from $D000-$DFFF therefore gets the RAM underneath (nothing at all in
 * Ultimax mode), and /IO1 and /IO2 stay high. Writes are not affected. */
static int pla_map(uint16_t a, int game_n, int exrom_n);
static int pla(uint16_t a, int game_n, int exrom_n, int rw, int ba_is_low) {
    int t = pla_map(a, game_n, exrom_n);
    if (t == TGT_IO && rw && ba_is_low) return (!game_n && exrom_n) ? TGT_OPEN : TGT_RAM;
    return t;
}
static int pla_map(uint16_t a, int game_n, int exrom_n) {
    int L = c64.cpu_port & 1, H = (c64.cpu_port >> 1) & 1, C = (c64.cpu_port >> 2) & 1;
    if (!game_n && exrom_n) {                               /* Ultimax */
        if (a < 0x1000) return TGT_RAM;
        if (a < 0x8000) return TGT_OPEN;
        if (a < 0xA000) return TGT_ROML;
        if (a < 0xD000) return TGT_OPEN;
        if (a < 0xE000) return TGT_IO;
        return TGT_ROMH;
    }
    if (a >= 0xE000) return H ? TGT_KERNAL : TGT_RAM;
    if (a >= 0xD000) {
        if (!H && !L) return TGT_RAM;
        return C ? TGT_IO : TGT_CHAR;
    }
    if (a >= 0xC000) return TGT_RAM;
    if (a >= 0xA000) {
        if (!game_n && !exrom_n) return H ? TGT_ROMH : TGT_RAM;
        return (L && H) ? TGT_BASIC : TGT_RAM;
    }
    if (a >= 0x8000 && !exrom_n) return (L && H) ? TGT_ROML : TGT_RAM;
    return TGT_RAM;
}

static void ext_bus(int n_nets, const int *nets, unsigned value, int drive) {
    for (int i = 0; i < n_nets; i++) ns_ext(nets[i], drive ? ((value >> i) & 1 ? V1 : V0) : VZ);
}

void sys_init(int cartridge, uint32_t seed, const uint8_t *chars, const uint8_t *basic, const uint8_t *kernal) {
    memset(&sys_stats, 0, sizeof sys_stats);
    memset(watch, 0, sizeof watch);
    with_cart = cartridge;
    rs = seed * 2654435761u + 1;
    c64_init(&c64, &(c64_desc_t){
        .roms = {.chars = {.ptr = (void *)chars, .size = 0x1000}, .basic = {.ptr = (void *)basic, .size = 0x2000},
                 .kernal = {.ptr = (void *)kernal, .size = 0x2000}}});
    T = 0; por_cycles = 3000; in_reset = 1; ba_low = 0; ba_run = 0;
    if (with_cart) {
        ns_now = 0;
        ns_power_up(seed);
        /* the C64's own pull-ups on the open-collector lines */
        ns_ext_pull(N_nDMA, V1); ns_ext_pull(N_nEXROM, V1); ns_ext_pull(N_nGAME, V1);
        ns_ext_pull(N_nIRQ, V1); ns_ext_pull(N_nNMI, V1); ns_ext_pull(N_nRESET, V1); ns_ext_pull(N_RW, V1);
        ns_ext(N_PHI2, V0); ns_ext(N_BA, V1); ns_ext(N_nRESET, V0);
        ns_ext(N_nIO1, V1); ns_ext(N_nIO2, V1); ns_ext(N_nROML, V1); ns_ext(N_nROMH, V1);
        ext_bus(16, NA, 0xFFFF, 1); ext_bus(8, ND, 0xFF, 1);
        ns_ext(N_nPOR, V0);             /* R11/C14: the configuration register's power-on clear */
        ns_power_on();
    }
}

c64_t *sys_c64(void) { return &c64; }
uint8_t *sys_ram(void) { return c64.ram; }
uint8_t *sys_color_ram(void) { return c64.color_ram; }
int sys_raster(void) { return c64.vic.rs.v_count; }

void sys_watch(int slot, uint16_t addr, sys_hit_t *log, int max) {
    watch[slot].addr = addr; watch[slot].log = log; watch[slot].max = max; watch[slot].n = 0;
}
int sys_watch_count(int slot) { return watch[slot].n; }
double sys_time(void) { return T; }
int sys_in_reset(void) { return in_reset; }

static void cycle(void) {
    uint64_t pins = c64.pins;
    const double t = T;
    sys_stats.cycles++;

    /* ---------------------------------------------- PHI2 falls: VIC half */
    if (with_cart) {
        ns_now = t;
        if (sys_ba_early) { ns_ext(N_BA, ba_low ? V0 : V1); ns_settle(); }
        ns_ext(N_PHI2, V0);
        ns_settle();                                    /* flip-flops clock on what the bus still shows */
        /* The PLA drops its selects some tens of ns after the edge, and cartridge memory lets go
         * of the data bus; the RAM's answer to the VIC comes 200 ns later. In that order here too. */
        ns_ext(N_nIO1, V1); ns_ext(N_nIO2, V1); ns_ext(N_nROML, V1); ns_ext(N_nROMH, V1);
        ext_bus(8, ND, 0, 0);
        ns_settle();
        ext_bus(16, NA, 0xF000u | (rnd() & 0x0FFF), 1); /* the VIC's address; A12-A15 are pulled high */
        ext_bus(8, ND, rnd(), 1);                       /* RAM answers the VIC */
        ns_ext(N_RW, VZ);                               /* nobody drives R/W: the pull-up does */
        ns_ext(N_BA, ba_low ? V0 : V1);
        if (por_cycles) por_cycles--;
        ns_ext(N_nRESET, por_cycles ? V0 : VZ);
        if (sys_stats.cycles == POR_RC_CYCLES) ns_ext(N_nPOR, VZ);
        ns_settle();
        if (ns_get(N_RW) != V1) sys_stats.rw_low_in_vic_half++;
        esp_run_until(t + HALF);
    } else if (por_cycles) por_cycles--;

    int dma = 0, game_n = 1, exrom_n = 1, reset_low = por_cycles > 0;
    if (with_cart) {
        int d = ns_get(N_nDMA);
        if (d == VX || d == VZ) sys_stats.dma_unknown++;
        dma = d != V1;
        game_n = ns_get(N_nGAME) != V0;
        exrom_n = ns_get(N_nEXROM) != V0;
        reset_low = ns_get(N_nRESET) == V0;
    }
    if (dma) sys_stats.dma_cycles++;

    /* ------------------------------------------------------ CPU step */
    if (reset_low) {
        in_reset = 1;
    } else {
        if (in_reset) {
            in_reset = 0;
            c64.pins = pins;
            c64_reset(&c64);
            pins = c64.pins;
            ba_low = 0; ba_run = 0;
        }
        pins = m6502_tick(&c64.cpu, pins);
    }
    pins &= ~(M6502_IRQ | M6502_NMI | M6502_RDY | M6510_AEC);
    const uint16_t caddr = M6502_GET_ADDR(pins);
    const int crw = (pins & M6502_RW) != 0;

    const int vic_owns = ba_run >= 4;
    int owner = in_reset ? OWN_IDLE : OWN_CPU;
    if (dma) owner = OWN_CART;
    if (vic_owns && !in_reset) owner = OWN_VIC;
    if (dma && !in_reset && !vic_owns && !crw) {
        sys_stats.lost_cpu_writes++;
        if (sys_trace) fprintf(stderr, "cycle %lu: CPU write of $%02X to $%04X lost (bus granted to the cartridge)\n",
                               sys_stats.cycles, M6502_GET_DATA(pins), caddr);
    }

    if (getenv("DBG_OWN") && t > 6999000 && t < 7004000)
        fprintf(stderr, "  cycle at %.0f: dma %d in_reset %d ba_run %d vic_owns %d owner %d\n", t, dma, in_reset, ba_run, vic_owns, owner);
    /* ------------------------------------------- PHI2 rises: CPU half */
    uint16_t addr = caddr;
    int rw = crw, addr_ok = 1;
    if (owner == OWN_IDLE) { addr = 0x00FF; rw = 1; }
    if (owner == OWN_VIC) { addr = 0xF000u | (rnd() & 0x0FFF); rw = 1; }
    if (with_cart) {
        ns_now = t + HALF;
        ext_bus(16, NA, 0, 0); ext_bus(8, ND, 0, 0);    /* the VIC lets go of the bus at the clock edge */
        ns_ext(N_PHI2, V1);
        ns_settle();
        if (owner == OWN_CART) {
            ext_bus(16, NA, 0, 0); ext_bus(8, ND, 0, 0); ns_ext(N_RW, VZ);
        } else {
            ext_bus(16, NA, addr, 1);
            ns_ext(N_RW, owner == OWN_VIC ? VZ : (rw ? V1 : V0));
            if (owner == OWN_VIC) ext_bus(8, ND, rnd(), 1);
            else ext_bus(8, ND, M6502_GET_DATA(pins), !rw);
        }
        ns_settle();
    }
    uint16_t addr_at_start = addr;
    for (int pass = 0; pass < 2; pass++) {
        /* pass 0: address decode at the start of the half; pass 1: again at its end */
        if (with_cart && owner == OWN_CART) {
            unsigned unk;
            addr = (uint16_t)ns_get_bus(NA, 16, &unk);
            addr_ok = unk == 0;
            rw = ns_get(N_RW) != V0;
        }
        int tgt = pla(addr, game_n, exrom_n, rw, ba_low);
        int io1 = addr_ok && owner != OWN_VIC && tgt == TGT_IO && (addr & 0xFF00) == 0xDE00;
        int io2 = addr_ok && owner != OWN_VIC && tgt == TGT_IO && (addr & 0xFF00) == 0xDF00;
        int roml = addr_ok && owner != OWN_VIC && tgt == TGT_ROML && (rw || (!game_n && exrom_n));
        int romh = addr_ok && owner != OWN_VIC && tgt == TGT_ROMH && (rw || (!game_n && exrom_n));
        if (with_cart) {
            ns_ext(N_nIO1, io1 ? V0 : V1); ns_ext(N_nIO2, io2 ? V0 : V1);
            ns_ext(N_nROML, roml ? V0 : V1); ns_ext(N_nROMH, romh ? V0 : V1);
            ns_settle();
        }
        if (pass == 0) {
            addr_at_start = addr;
            if (with_cart) esp_run_until(t + CYC);
            ns_now = t + CYC - 1;
        }
    }
    if (owner == OWN_CART) {
        if (!addr_ok) sys_stats.floating_bus_cycles++;
        else if (addr != addr_at_start) sys_stats.addr_moved_in_cycle++;
        /* registers that change when read */
        uint16_t chk[2] = {addr_at_start, addr};
        for (int i = 0; i < 2; i++)
            if (addr_ok && rw && c64.io_mapped && (chk[i] == 0xDC0D || chk[i] == 0xDD0D || chk[i] == 0xD01E || chk[i] == 0xD01F)) {
                sys_stats.side_effect_reads++;
                if (sys_trace) fprintf(stderr, "cycle %lu: cartridge read $%04X, which changes when read\n", sys_stats.cycles, chk[i]);
                break;
            }
    }

    /* ---------------------------------- end of the half: the access */
    const int access = addr_ok && owner != OWN_VIC && owner != OWN_IDLE;
    const int tgt = pla(addr, game_n, exrom_n, rw, ba_low);
    uint8_t wdata = M6502_GET_DATA(pins);
    if (with_cart && access && !rw) {
        unsigned unk;
        wdata = (uint8_t)ns_get_bus(ND, 8, &unk);
        if (unk) { sys_stats.unknown_write_data++; wdata = (uint8_t)((wdata & ~unk) | (rnd() & unk)); }
    }
    uint64_t bp = (pins & ~(0xFFFFFFULL | M6502_RW)) | addr | ((uint64_t)(rw ? 0 : wdata) << 16) | (rw ? M6502_RW : 0);
    uint64_t vic_pins = bp & M6502_PIN_MASK, cia1_pins = vic_pins, cia2_pins = vic_pins, sid_pins = vic_pins;
    int color_ram = 0, port_io = 0, cart_io = 0, from_c64 = 0;
    uint8_t rdata = open_bus;
    if (access) {
        if (owner == OWN_CPU && M6510_CHECK_IO(pins)) port_io = 1;
        else if (tgt == TGT_IO) {
            if (addr < 0xD400) vic_pins |= M6569_CS;
            else if (addr < 0xD800) sid_pins |= M6581_CS;
            else if (addr < 0xDC00) color_ram = 1;
            else if (addr < 0xDD00) cia1_pins |= M6526_CS;
            else if (addr < 0xDE00) cia2_pins |= M6526_CS;
            else cart_io = 1;
        }
    }
    if (!in_reset) {
        sid_pins = m6581_tick(&c64.sid, sid_pins);
        if ((sid_pins & (M6581_CS | M6581_RW)) == (M6581_CS | M6581_RW)) { rdata = M6502_GET_DATA(sid_pins); from_c64 = 1; }
        const uint8_t pa = ~(c64.kbd_joy2_mask | c64.joy_joy2_mask);
        const uint8_t pb = ~(kbd_scan_columns(&c64.kbd) | c64.kbd_joy1_mask | c64.joy_joy1_mask);
        M6526_SET_PAB(cia1_pins, pa, pb);
        if (c64.cas_port & C64_CASPORT_READ) cia1_pins |= M6526_FLAG;
        cia1_pins = m6526_tick(&c64.cia_1, cia1_pins);
        kbd_set_active_lines(&c64.kbd, ~M6526_GET_PA(cia1_pins));
        if ((cia1_pins & (M6526_CS | M6526_RW)) == (M6526_CS | M6526_RW)) { rdata = M6502_GET_DATA(cia1_pins); from_c64 = 1; }
        M6526_SET_PAB(cia2_pins, 0xFF, 0xFF);
        cia2_pins = m6526_tick(&c64.cia_2, cia2_pins);
        c64.vic_bank_select = ((~M6526_GET_PA(cia2_pins)) & 3) << 14;
        if ((cia2_pins & (M6526_CS | M6526_RW)) == (M6526_CS | M6526_RW)) { rdata = M6502_GET_DATA(cia2_pins); from_c64 = 1; }
        vic_pins = m6569_tick(&c64.vic, vic_pins);
        if ((vic_pins & (M6569_CS | M6569_RW)) == (M6569_CS | M6569_RW)) { rdata = M6502_GET_DATA(vic_pins); from_c64 = 1; }
    }
    int irq = !in_reset && ((cia1_pins & M6502_IRQ) || (vic_pins & M6502_IRQ));
    int nmi = !in_reset && ((cia2_pins & M6502_IRQ) || (c64.kbd.scanout_column_masks[8] & 1));

    if (access && port_io) {
        pins = m6510_iorq(&c64.cpu, pins);
    } else if (access && rw) {
        if (color_ram) { rdata = (uint8_t)(c64.color_ram[addr & 0x3FF] | (open_bus & 0xF0)); from_c64 = 1; }
        else if (tgt == TGT_RAM) { rdata = c64.ram[addr]; from_c64 = 1; }
        else if (tgt == TGT_BASIC) { rdata = c64.rom_basic[addr & 0x1FFF]; from_c64 = 1; }
        else if (tgt == TGT_KERNAL) { rdata = c64.rom_kernal[addr & 0x1FFF]; from_c64 = 1; }
        else if (tgt == TGT_CHAR) { rdata = c64.rom_char[addr & 0x0FFF]; from_c64 = 1; }
        if (with_cart) {
            /* the C64 puts its answer on the data bus; cartridge memory answers through the netlist */
            ext_bus(8, ND, rdata, from_c64);
            ns_settle();
            unsigned unk;
            uint8_t seen = (uint8_t)ns_get_bus(ND, 8, &unk);
            if (unk) {
                if (cart_io || tgt == TGT_ROML || tgt == TGT_ROMH || from_c64) sys_stats.unknown_read_data++;
                seen = (uint8_t)((seen & ~unk) | (open_bus & unk));
            }
            rdata = seen;
        }
        if (owner == OWN_CPU) M6502_SET_DATA(pins, rdata);
        open_bus = rdata;
    } else if (access) {
        for (int w = 0; w < 4; w++)
            if (watch[w].max && watch[w].addr == addr && watch[w].n < watch[w].max)
                watch[w].log[watch[w].n++] = (sys_hit_t){sys_stats.cycles, c64.vic.rs.v_count};
        if (color_ram) c64.color_ram[addr & 0x3FF] = wdata & 0x0F;
        else if (tgt == TGT_IO || tgt == TGT_OPEN) { /* chips took it above, or nothing there */ }
        else if ((tgt == TGT_ROML || tgt == TGT_ROMH) && !game_n && exrom_n) { /* Ultimax: no RAM underneath */ }
        else c64.ram[addr] = wdata;
        if (owner == OWN_CART) sys_stats.cart_writes++;
        open_bus = wdata;
    }
    if (owner == OWN_CART && access && rw) sys_stats.cart_reads++;

    /* interrupt lines are wired-OR with the cartridge's drivers */
    if (with_cart) {
        ns_ext(N_nIRQ, irq ? V0 : VZ); ns_ext(N_nNMI, nmi ? V0 : VZ);
        ns_settle();
        irq = ns_get(N_nIRQ) == V0; nmi = ns_get(N_nNMI) == V0;
    }
    if (irq) pins |= M6502_IRQ;
    if (nmi) pins |= M6502_NMI;
    if (ba_low || dma) pins |= M6502_RDY;       /* RDY = BA and /DMA */

    /* BA as the VIC wants it from the next cycle on */
    ba_low = !in_reset && (vic_pins & M6569_BA) != 0;
    ba_run = ba_low ? ba_run + 1 : 0;

    c64.pins = pins;
    T = t + CYC;
}

void sys_run(unsigned long cycles) {
    for (unsigned long i = 0; i < cycles; i++) cycle();
}

int sys_run_until_pc(uint16_t pc, unsigned long max_cycles) {
    for (unsigned long i = 0; i < max_cycles; i++) {
        cycle();
        if ((c64.pins & M6502_SYNC) && M6502_GET_ADDR(c64.pins) == pc) return 1;
    }
    return 0;
}

void sys_load(uint16_t addr, const uint8_t *data, size_t n) { memcpy(c64.ram + addr, data, n); }
void sys_type(const char *text) {              /* into the KERNAL keyboard buffer */
    size_t n = strlen(text);
    for (size_t i = 0; i < n && i < 10; i++) c64.ram[0x277 + i] = (uint8_t)text[i];
    c64.ram[0xC6] = (uint8_t)(n > 10 ? 10 : n);
}
void sys_screen_text(char *out, int row) {     /* one screen line as ASCII */
    for (int i = 0; i < 40; i++) {
        uint8_t c = c64.ram[0x400 + row * 40 + i] & 0x7F;
        out[i] = c < 0x20 ? (char)(c + 0x40) : (c < 0x40 ? (char)c : '?');
    }
    out[40] = 0;
}
