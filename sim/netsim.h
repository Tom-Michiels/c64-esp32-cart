/* Unit-delay simulator for the cartridge netlist (build/cart_netlist.h).
 *
 * Four-valued nets (0, 1, floating, unknown), drive strengths (supply >
 * chip output > series resistor > pull resistor), tri-state buses with
 * contention detection. Every chip takes one step ("delta") to react, so
 * flip-flops see the inputs as they were before a clock edge propagated.
 * Nanosecond timing is not modelled here; that is the Verilog bench's job.
 */
#ifndef NETSIM_H
#define NETSIM_H
#include <stdint.h>
#include <stdio.h>
#include <stddef.h>

enum { V0 = 0, V1 = 1, VZ = 2, VX = 3 };

typedef struct {
    unsigned long contention;     /* two outputs fighting on a net */
    unsigned long stray_write;    /* SRAM address changed while write-enabled */
    unsigned long x_write;        /* SRAM write with unknown control, address or data */
    unsigned long x_clock;        /* flip-flop clocked by an unknown level */
    unsigned long oscillation;    /* network did not settle */
} ns_stats_t;

extern ns_stats_t ns_stats;
extern double ns_now;             /* simulated time in ns, for log lines */
extern FILE *ns_log;              /* NULL = no log */

void ns_power_up(uint32_t seed);          /* random flip-flop and latch contents; then set the outside signals ... */
void ns_power_on(void);                   /* ... and let the circuit find its first state */
void ns_ext(int net, int v);              /* outside world drives a net: V0, V1, or VZ to let go */
void ns_ext_pull(int net, int v);         /* outside pull resistor: V0, V1 or VZ for none */
void ns_settle(void);
int  ns_get(int net);                     /* V0, V1, VZ or VX */
unsigned ns_get_bus(const int *nets, int n, unsigned *unknown);   /* nets[0] = bit 0 */
void ns_switch(int index, int pressed);
uint8_t *ns_ram(const char *ref, size_t *size);
int  ns_net(const char *name);            /* -1 if there is no such net */
const char *ns_net_name(int net);
void ns_dump(FILE *f);                    /* all nets with their values */

#endif
