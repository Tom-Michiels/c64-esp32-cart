/* C64 + expansion port + cartridge netlist: see sys.c. */
#ifndef SYS_H
#define SYS_H
#include <stddef.h>
#include <stdint.h>

typedef struct {
    unsigned long cycles;
    unsigned long dma_cycles;           /* cycles with /DMA low */
    unsigned long cart_writes, cart_reads;
    unsigned long lost_cpu_writes;      /* the CPU wrote while it was cut off the bus */
    unsigned long floating_bus_cycles;  /* /DMA low and nobody driving the address bus */
    unsigned long addr_moved_in_cycle;  /* cartridge changed the address during PHI2 high */
    unsigned long side_effect_reads;    /* cartridge read a register that changes when read */
    unsigned long rw_low_in_vic_half;   /* R/W not high during the VIC's half cycle */
    unsigned long dma_unknown;          /* /DMA neither high nor low */
    unsigned long unknown_read_data, unknown_write_data;
} sys_stats_t;

extern sys_stats_t sys_stats;
extern int sys_trace;
extern int sys_ba_early;            /* model a video chip whose BA changes before the clock edge, not after */

void sys_init(int cartridge, uint32_t seed, const uint8_t *chars, const uint8_t *basic, const uint8_t *kernal);
void sys_run(unsigned long cycles);
int  sys_run_until_pc(uint16_t pc, unsigned long max_cycles);   /* 1 when an instruction at pc is fetched */
void sys_load(uint16_t addr, const uint8_t *data, size_t n);    /* straight into C64 RAM */
void sys_type(const char *text);                                /* up to 10 keys */
void sys_screen_text(char *out41, int row);
uint8_t *sys_ram(void);
uint8_t *sys_color_ram(void);
int sys_raster(void);                                           /* raster line the video chip is on */
typedef struct { unsigned long cycle; int raster; } sys_hit_t;
void sys_watch(int slot, uint16_t addr, sys_hit_t *log, int max);   /* log every write to addr (4 slots; max 0 = off) */
int sys_watch_count(int slot);
double sys_time(void);
int sys_in_reset(void);

#endif
