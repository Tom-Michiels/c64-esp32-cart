/* ESP32-S3 pin numbers of the cartridge, rev D. Must match hardware/netlist.py
 * (the simulator takes its mapping from the netlist, so a mismatch shows). */
#ifndef PINS_H
#define PINS_H

#define MD_SHIFT        4            /* MD7..MD0 = GPIO 4..11 (reversed) */
#define MD_MASK         (0xFFu << MD_SHIFT)

#define PIN_ARM         1            /* out: traps may take the bus */
#define PIN_STB_CFG     2            /* out: load the configuration register */
#define PIN_RST_OUT     3            /* out: high pulls the C64's /RESET low */
#define PIN_STB_LO      12           /* out: load address low byte */
#define PIN_STB_HI      13           /* out: load address high byte */
#define PIN_STB_D       14           /* out: load data byte and request one bus cycle */
#define PIN_S_WRQ       15           /* in:  the requested cycle is about to run or running */
#define PIN_S_VALID     16           /* in:  a request is waiting */
#define PIN_S_NDMA      17           /* in:  low while the bus is granted */
#define PIN_REL         18           /* out: the next requested cycle ends the grant */
#define PIN_TD_OE_N     38           /* out: data capture onto MD */
#define PIN_TA_OE_N     41           /* out: address capture onto MD */
#define PIN_BTN_OE_N    42           /* out: /RESET level and buttons onto MD */
#define PIN_STB_BANK    46           /* out: load the bank register */
#define PIN_FREQ        48           /* out: ask for the bus (granted in reset or on a bad line) */

#define LO(pin)         (1u << (pin))
#define HI(pin)         (1u << ((pin) - 32))

/* configuration register (STB_CFG), bit = MD line; all 0 after power-on */
#define CFG_EXROM       0x01
#define CFG_GAME        0x02
#define CFG_IRQ         0x04
#define CFG_NMI         0x08
#define CFG_WLEN        0x10         /* write cycles also write the ROML RAM */
#define CFG_WHEN        0x20         /* write cycles also write the ROMH RAM */
#define CFG_RDMODE      0x40         /* requested cycles are reads */
#define CFG_TRAP2       0x80         /* $DFxx traps */
/* bank register (STB_BANK) */
#define BANK_MASK       0x3F
#define BANK_IOPAGE     0x40
#define BANK_TRAP1      0x80         /* $DExx traps */

#endif
