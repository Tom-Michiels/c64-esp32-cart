/* See netsim.h. Chip behaviour is written here by hand; which chips there
 * are and how they are wired comes from the generated cart_netlist.h. */
#include "netsim.h"
#include <stdlib.h>
#include <string.h>
#include "build/cart_netlist.h"

ns_stats_t ns_stats;
double ns_now;
FILE *ns_log;

enum { S_NONE = 0, S_PULL = 1, S_RES = 2, S_DRIVE = 3, S_SUPPLY = 4 };

static uint8_t net_v[NNETS];                 /* resolved value */
static uint8_t nat_v[NNETS], nat_s[NNETS];   /* value and strength without series resistors */
static uint8_t ext_v[NNETS], extpull_v[NNETS];
static uint8_t outv[NCHIPS][33];             /* what a chip pin drives (VZ: nothing) */
static uint8_t st[NCHIPS][40];               /* flip-flop contents, previous clock levels */
static uint8_t *ram[NCHIPS];
static uint32_t ram_prev_addr[NCHIPS];
static uint8_t sw_pressed[NSWITCHES + 1];
static int booting;
static uint32_t rng_state = 1;

/* connectivity, built once */
static int ndrv[NNETS], drv_chip[NNETS][12], drv_pin[NNETS][12];
static int nrd[NNETS], rd_chip[NNETS][16];
static int nlink[NNETS], link_to[NNETS][2];
static int built;

static uint8_t net_dirty[NNETS], chip_dirty[NCHIPS];
static int dirty_nets[NNETS], n_dirty_nets, dirty_chips[NCHIPS], n_dirty_chips;

static uint32_t rnd(void) {
    rng_state ^= rng_state << 13; rng_state ^= rng_state >> 17; rng_state ^= rng_state << 5;
    return rng_state;
}

static void mark_net(int n) {
    if (n >= 0 && !net_dirty[n]) { net_dirty[n] = 1; dirty_nets[n_dirty_nets++] = n; }
}
static void mark_chip(int c) {
    if (!chip_dirty[c]) { chip_dirty[c] = 1; dirty_chips[n_dirty_chips++] = c; }
}

static void build(void) {
    for (int c = 0; c < NCHIPS; c++) {
        for (int p = 0; p < CHIPDEF[c].npins; p++) {
            int n = CHIPDEF[c].pin[p];
            if (n < 0 || NET_SUPPLY[n] >= 0) continue;      /* supplies need no driver or reader lists */
            int seen = 0;
            for (int i = 0; i < nrd[n]; i++) if (rd_chip[n][i] == c) seen = 1;
            if (!seen) rd_chip[n][nrd[n]++] = c;
            drv_chip[n][ndrv[n]] = c; drv_pin[n][ndrv[n]] = p + 1; ndrv[n]++;
        }
    }
    for (int i = 0; i < NLINKS; i++) {
        link_to[LINKDEF[i].a][nlink[LINKDEF[i].a]++] = LINKDEF[i].b;
        link_to[LINKDEF[i].b][nlink[LINKDEF[i].b]++] = LINKDEF[i].a;
    }
    built = 1;
}

/* Value and strength of a net from everything except series resistors. */
static void native(int n, uint8_t *v, uint8_t *s) {
    if (NET_SUPPLY[n] >= 0) { *v = (uint8_t)NET_SUPPLY[n]; *s = S_SUPPLY; return; }
    int have = 0, val = VZ, fight = 0;
    if (ext_v[n] != VZ) { have = 1; val = ext_v[n]; }
    for (int i = 0; i < ndrv[n]; i++) {
        int d = outv[drv_chip[n][i]][drv_pin[n][i]];
        if (d == VZ) continue;
        if (!have) { have = 1; val = d; }
        else if (d != val) { fight = 1; }
    }
    if (have) {
        if (fight) {
            if (!booting) {
                ns_stats.contention++;
                if (ns_log && ns_stats.contention <= 40) {
                    fprintf(ns_log, "%.0f ns: contention on %s:", ns_now, NET_NAME[n]);
                    if (ext_v[n] != VZ) fprintf(ns_log, " outside=%c", "01ZX"[ext_v[n]]);
                    for (int i = 0; i < ndrv[n]; i++) if (outv[drv_chip[n][i]][drv_pin[n][i]] != VZ)
                        fprintf(ns_log, " %s.%d=%c", CHIPDEF[drv_chip[n][i]].ref, drv_pin[n][i], "01ZX"[outv[drv_chip[n][i]][drv_pin[n][i]]]);
                    fprintf(ns_log, "\n");
                    if (ns_stats.contention == 1 && getenv("NS_DUMP")) ns_dump(ns_log);
                }
            }
            val = VX;
        }
        *v = (uint8_t)val; *s = S_DRIVE; return;
    }
    int pv = VZ;
    if (extpull_v[n] != VZ) pv = extpull_v[n];
    for (int i = 0; i < NPULLS; i++) if (PULLDEF[i].net == n) {
        if (pv == VZ) pv = PULLDEF[i].val; else if (pv != PULLDEF[i].val) pv = VX;
    }
    for (int i = 0; i < NSWITCHES; i++) if (SWITCHDEF[i].net == n && sw_pressed[i]) { *v = V0; *s = S_DRIVE; return; }
    if (pv != VZ) { *v = (uint8_t)pv; *s = S_PULL; return; }
    *v = VZ; *s = S_NONE;
}

static uint8_t final_value(int n) {
    uint8_t v = nat_v[n], s = nat_s[n];
    for (int i = 0; i < nlink[n]; i++) {
        int o = link_to[n][i];
        uint8_t ov = nat_v[o], os = nat_s[o] >= S_DRIVE ? S_RES : nat_s[o];
        if (os == S_NONE) continue;
        if (os > s) { v = ov; s = os; }
        else if (os == s && ov != v) v = VX;
    }
    return v;
}

static int in(int c, int pin) {
    int n = CHIPDEF[c].pin[pin - 1];
    if (n < 0) return VX;
    int v = net_v[n];
    return v == VZ ? VX : v;
}
static void drive(int c, int pin, int v) {
    if (outv[c][pin] != v) { outv[c][pin] = (uint8_t)v; mark_net(CHIPDEF[c].pin[pin - 1]); }
}
static int and2(int a, int b) { return (a == V0 || b == V0) ? V0 : (a == V1 && b == V1) ? V1 : VX; }
static int or2(int a, int b) { return (a == V1 || b == V1) ? V1 : (a == V0 && b == V0) ? V0 : VX; }
static int inv(int a) { return a == V0 ? V1 : a == V1 ? V0 : VX; }

static const int GATE[4][3] = {{1, 2, 3}, {4, 5, 6}, {9, 10, 8}, {12, 13, 11}};
static const int BUF4[4][3] = {{1, 2, 3}, {4, 5, 6}, {10, 9, 8}, {13, 12, 11}};     /* enable, in, out */
static const int D273[8] = {3, 4, 7, 8, 13, 14, 17, 18}, Q273[8] = {2, 5, 6, 9, 12, 15, 16, 19};
static const int A512[19] = {12, 11, 10, 9, 8, 7, 6, 5, 27, 26, 23, 25, 4, 28, 3, 31, 2, 30, 1};
static const int D512[8] = {13, 14, 15, 17, 18, 19, 20, 21};
static const int A32[15] = {10, 9, 8, 7, 6, 5, 4, 3, 25, 24, 21, 23, 2, 26, 1};
static const int D32[8] = {11, 12, 13, 15, 16, 17, 18, 19};

/* Rising edge on a clock pin; an unknown level spoils the stored bits. */
static int clocked(int c, int slot, int clk, int nbits, int first) {
    int prev = st[c][slot];
    st[c][slot] = (uint8_t)clk;
    if (booting) return 0;
    if (prev == V0 && clk == V1) return 1;
    if (clk == VX && prev != VX) {
        ns_stats.x_clock++;
        if (ns_log && ns_stats.x_clock <= 20) fprintf(ns_log, "%.0f ns: unknown clock level at %s\n", ns_now, CHIPDEF[c].ref);
        for (int k = 0; k < nbits; k++) st[c][first + k] = VX;
    }
    return 0;
}

static void sram(int c, const int *apins, int na, const int *dpins, int ce_pin, int oe_pin, int we_pin) {
    int ce = in(c, ce_pin), oe = in(c, oe_pin), we = in(c, we_pin);
    uint32_t addr = 0; int ax = 0;
    for (int i = 0; i < na; i++) { int v = in(c, apins[i]); if (v == VX) ax = 1; else if (v) addr |= 1u << i; }
    int writing = (ce == V0 && we == V0), maybe = (ce != V1 && we != V1) && !writing;
    if (!booting && (writing || maybe)) {
        int d = 0, dx = 0;
        for (int i = 0; i < 8; i++) { int v = in(c, dpins[i]); if (v == VX) dx = 1; else if (v) d |= 1 << i; }
        if (maybe || ax || dx) {
            ns_stats.x_write++;
            if (ns_log && ns_stats.x_write <= 20)
                fprintf(ns_log, "%.0f ns: %s written with unknown %s\n", ns_now, CHIPDEF[c].ref, maybe ? "control" : ax ? "address" : "data");
            if (!ax) ram[c][addr] = (uint8_t)rnd();
        } else {
            if (st[c][0] && ram_prev_addr[c] != addr) {
                ns_stats.stray_write++;
                if (ns_log && ns_stats.stray_write <= 20)
                    fprintf(ns_log, "%.0f ns: %s address moved %05X -> %05X while write-enabled\n", ns_now, CHIPDEF[c].ref, ram_prev_addr[c], addr);
            }
            ram[c][addr] = (uint8_t)d;
        }
    }
    st[c][0] = (uint8_t)writing; ram_prev_addr[c] = addr;
    int reading = (ce == V0 && oe == V0 && we == V1), unsure = !reading && ce != V1 && oe != V1 && we != V0;
    for (int i = 0; i < 8; i++)
        drive(c, dpins[i], reading ? (ax ? VX : ((ram[c][addr] >> i) & 1)) : unsure ? VX : VZ);
}

/* Programmable logic chip: equations from gal.py (see gen_cmodel.py for the encoding). */
static void gal(int c) {
    const short *d = NULL;
    for (int k = 0; k < NGALS; k++) if (GALDEF[k].chip == c) d = GALDEF[k].data;
    int nout = *d++;
    int pin[10], low[10], reg[10], val[10], en[10];
    const short *start = d;
    /* first pass: where each output's description starts, and its pin */
    const short *pos[10];
    for (int o = 0; o < nout; o++) {
        pos[o] = d;
        pin[o] = d[0]; low[o] = d[1]; reg[o] = d[2];
        d += 3;
        for (int part = 0; part < 2; part++) { int nt = *d++; for (int t = 0; t < nt; t++) d += 1 + d[0]; }
    }
    (void)start;
    /* second pass: evaluate */
    for (int o = 0; o < nout; o++) {
        const short *q = pos[o] + 3;
        for (int part = 0; part < 2; part++) {
            int nt = *q++, sum = V0;
            for (int t = 0; t < nt; t++) {
                int nl = *q++, prod = V1;
                for (int l = 0; l < nl; l++) {
                    int code = *q++, neg = code & 4096, v;
                    if (code & 2048) {
                        int k = code & 2047;
                        if (reg[k]) v = st[c][k];
                        else { v = in(c, pin[k]); if (low[k]) v = inv(v); }
                    } else v = in(c, code & 2047);
                    if (neg) v = inv(v);
                    prod = and2(prod, v);
                }
                sum = or2(sum, prod);
            }
            if (part == 0) val[o] = sum; else en[o] = nt ? sum : V1;
        }
    }
    if (clocked(c, 30, in(c, 1), 0, 0)) {
        int changed = 0;
        for (int o = 0; o < nout; o++) if (reg[o] && st[c][o] != val[o]) { st[c][o] = (uint8_t)val[o]; changed = 1; }
        if (changed) mark_chip(c);      /* outputs and enables that depend on the registers follow one step later */
    }
    for (int o = 0; o < nout; o++) {
        int v = reg[o] ? st[c][o] : val[o];
        if (booting && v == VX) v = V0;
        if (low[o]) v = inv(v);
        drive(c, pin[o], en[o] == V1 ? v : en[o] == V0 ? VZ : VX);
    }
}

static void eval(int c) {
    switch (CHIPDEF[c].type) {
    case T_GAL: gal(c); break;
    case T_1G14: drive(c, 4, inv(in(c, 2))); break;
    case T_NMOS: { int g = in(c, 1); drive(c, 3, g == V1 ? V0 : g == V0 ? VZ : VX); break; }
    case T_00: for (int g = 0; g < 4; g++) drive(c, GATE[g][2], inv(and2(in(c, GATE[g][0]), in(c, GATE[g][1])))); break;
    case T_08: for (int g = 0; g < 4; g++) drive(c, GATE[g][2], and2(in(c, GATE[g][0]), in(c, GATE[g][1]))); break;
    case T_32: for (int g = 0; g < 4; g++) drive(c, GATE[g][2], or2(in(c, GATE[g][0]), in(c, GATE[g][1]))); break;
    case T_14: { static const int P[6][2] = {{1, 2}, {3, 4}, {5, 6}, {9, 8}, {11, 10}, {13, 12}};
        for (int g = 0; g < 6; g++) drive(c, P[g][1], inv(in(c, P[g][0]))); break; }
    case T_125: case T_126:
        for (int g = 0; g < 4; g++) {
            int en = in(c, BUF4[g][0]);
            if (CHIPDEF[c].type == T_125) en = inv(en);
            drive(c, BUF4[g][2], en == V1 ? in(c, BUF4[g][1]) : en == V0 ? VZ : VX);
        }
        break;
    case T_244:
        for (int h = 0; h < 2; h++) {
            int en = inv(in(c, h ? 19 : 1));
            for (int k = 0; k < 4; k++) {
                int a = h ? 11 + 2 * k : 2 + 2 * k, y = h ? 9 - 2 * k : 18 - 2 * k;
                drive(c, y, en == V1 ? in(c, a) : en == V0 ? VZ : VX);
            }
        }
        break;
    case T_574: {
        if (clocked(c, 8, in(c, 11), 8, 0)) for (int k = 0; k < 8; k++) st[c][k] = (uint8_t)in(c, 2 + k);
        int oe = in(c, 1);
        for (int k = 0; k < 8; k++) drive(c, 19 - k, oe == V0 ? st[c][k] : oe == V1 ? VZ : VX);
        break; }
    case T_573: {
        int le = in(c, 11), oe = in(c, 1);
        for (int k = 0; k < 8; k++) {
            int d = in(c, 2 + k);
            if (le == V1) st[c][k] = (uint8_t)d; else if (le == VX && st[c][k] != d && !booting) st[c][k] = VX;
            drive(c, 19 - k, oe == V0 ? st[c][k] : oe == V1 ? VZ : VX);
        }
        break; }
    case T_273: {
        int mr = in(c, 1);
        int edge = clocked(c, 8, in(c, 11), 8, 0);
        for (int k = 0; k < 8; k++) {
            if (mr == V0) st[c][k] = V0;
            else if (mr == VX && !booting) st[c][k] = VX;
            else if (edge) st[c][k] = (uint8_t)in(c, D273[k]);
            drive(c, Q273[k], st[c][k]);
        }
        break; }
    case T_74:
        for (int f = 0; f < 2; f++) {
            static const int P[2][6] = {{1, 2, 3, 4, 5, 6}, {13, 12, 11, 10, 9, 8}};   /* clr d clk pre q nq */
            int clr = in(c, P[f][0]), pre = in(c, P[f][3]);
            int edge = clocked(c, 2 + f, in(c, P[f][2]), 1, f);
            if (clr == V0 && pre == V0) { drive(c, P[f][4], V1); drive(c, P[f][5], V1); continue; }
            if (clr == V0) st[c][f] = V0;
            else if (pre == V0) st[c][f] = V1;
            else if ((clr == VX || pre == VX) && !booting) st[c][f] = VX;
            else if (edge) st[c][f] = (uint8_t)in(c, P[f][1]);
            drive(c, P[f][4], st[c][f]); drive(c, P[f][5], inv(st[c][f]));
        }
        break;
    case T_RAM512: sram(c, A512, 19, D512, 22, 24, 29); break;
    case T_RAM32: sram(c, A32, 15, D32, 20, 22, 27); break;
    }
}

void ns_settle(void) {
    static int fin[NNETS];
    for (int round = 0; n_dirty_nets || n_dirty_chips; round++) {
        if (round > 200) {
            ns_stats.oscillation++;
            if (ns_log) fprintf(ns_log, "%.0f ns: network does not settle\n", ns_now);
            n_dirty_nets = n_dirty_chips = 0;
            memset(net_dirty, 0, sizeof net_dirty); memset(chip_dirty, 0, sizeof chip_dirty);
            break;
        }
        int nfin = 0;
        static uint8_t fin_flag[NNETS];
        for (int i = 0; i < n_dirty_nets; i++) {
            int n = dirty_nets[i]; uint8_t v, s;
            net_dirty[n] = 0;
            native(n, &v, &s);
            nat_v[n] = v; nat_s[n] = s;
            if (!fin_flag[n]) { fin_flag[n] = 1; fin[nfin++] = n; }
            for (int k = 0; k < nlink[n]; k++) { int o = link_to[n][k]; if (!fin_flag[o]) { fin_flag[o] = 1; fin[nfin++] = o; } }
        }
        n_dirty_nets = 0;
        for (int i = 0; i < nfin; i++) {
            int n = fin[i]; fin_flag[n] = 0;
            uint8_t v = final_value(n);
            if (v != net_v[n] && getenv("DBG_NET") && strstr(getenv("DBG_NET"), NET_NAME[n]) && ns_now > 6990000 && ns_now < 7010000)
                fprintf(stderr, "  %.0f ns %s -> %c\n", ns_now, NET_NAME[n], "01ZX"[v]);
            if (v != net_v[n]) { net_v[n] = v; for (int k = 0; k < nrd[n]; k++) mark_chip(rd_chip[n][k]); }
        }
        int nc = n_dirty_chips; static int todo[NCHIPS];
        memcpy(todo, dirty_chips, sizeof(int) * (size_t)nc);
        n_dirty_chips = 0;
        for (int i = 0; i < nc; i++) chip_dirty[todo[i]] = 0;
        for (int i = 0; i < nc; i++) eval(todo[i]);
    }
}

void ns_power_up(uint32_t seed) {
    if (!built) build();
    rng_state = seed ? seed : 1;
    memset(&ns_stats, 0, sizeof ns_stats);
    memset(sw_pressed, 0, sizeof sw_pressed);
    n_dirty_nets = n_dirty_chips = 0;
    memset(net_dirty, 0, sizeof net_dirty); memset(chip_dirty, 0, sizeof chip_dirty);
    for (int n = 0; n < NNETS; n++) { ext_v[n] = VZ; extpull_v[n] = VZ; net_v[n] = VX; nat_v[n] = VZ; nat_s[n] = S_NONE; }
    for (int c = 0; c < NCHIPS; c++) {
        for (int p = 0; p < 33; p++) outv[c][p] = VZ;
        for (int k = 0; k < 40; k++) st[c][k] = (uint8_t)(rnd() & 1);
        int t = CHIPDEF[c].type;
        if (t == T_GAL) for (int k = 0; k < 30; k++) st[c][k] = V0;       /* its registers power up cleared */
        if (t == T_RAM512 || t == T_RAM32) {
            size_t sz = t == T_RAM512 ? (1u << 19) : (1u << 15);
            if (!ram[c]) ram[c] = malloc(sz);
            for (size_t i = 0; i < sz; i++) ram[c][i] = (uint8_t)rnd();
            st[c][0] = 0;
        }
    }
    booting = 1;        /* until ns_power_on(): nothing clocks, nothing is counted */
}

void ns_power_on(void) {
    for (int n = 0; n < NNETS; n++) mark_net(n);
    for (int c = 0; c < NCHIPS; c++) mark_chip(c);
    ns_settle();
    for (int c = 0; c < NCHIPS; c++) mark_chip(c);      /* record clock levels once everything is stable */
    ns_settle();
    booting = 0;
}

void ns_ext(int net, int v) { if (net >= 0 && ext_v[net] != v) { ext_v[net] = (uint8_t)v; mark_net(net); } }
void ns_ext_pull(int net, int v) { if (net >= 0 && extpull_v[net] != v) { extpull_v[net] = (uint8_t)v; mark_net(net); } }
int ns_get(int net) { return net_v[net]; }
unsigned ns_get_bus(const int *nets, int n, unsigned *unknown) {
    unsigned v = 0, u = 0;
    for (int i = 0; i < n; i++) { int x = net_v[nets[i]]; if (x == V1) v |= 1u << i; else if (x != V0) u |= 1u << i; }
    if (unknown) *unknown = u;
    return v;
}
void ns_switch(int index, int pressed) {
    if (index >= 0 && index < NSWITCHES) { sw_pressed[index] = (uint8_t)pressed; mark_net(SWITCHDEF[index].net); }
}
uint8_t *ns_ram(const char *ref, size_t *size) {
    for (int c = 0; c < NCHIPS; c++) if (!strcmp(CHIPDEF[c].ref, ref) && ram[c]) {
        if (size) *size = CHIPDEF[c].type == T_RAM512 ? (1u << 19) : (1u << 15);
        return ram[c];
    }
    return NULL;
}
int ns_net(const char *name) { for (int n = 0; n < NNETS; n++) if (!strcmp(NET_NAME[n], name)) return n; return -1; }
const char *ns_net_name(int net) { return NET_NAME[net]; }
void ns_dump(FILE *f) {
    for (int n = 0; n < NNETS; n++) fprintf(f, "%-10s %c%s", NET_NAME[n], "01ZX"[net_v[n]], (n % 6 == 5) ? "\n" : "  ");
    fprintf(f, "\n");
}
