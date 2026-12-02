/* ESP32-S3 pin numbers of the cartridge, rev C. Must match hardware/netlist.py
 * (the simulator takes its mapping from the netlist, so a mismatch shows). */
#ifndef PINS_H
#define PINS_H

#define MD_SHIFT        4            /* MD7..MD0 = GPIO 4..11 (reversed) */
#define MD_MASK         (0xFFu << MD_SHIFT)

#define PIN_KEEP        1
#define PIN_TD_OE_N     2
#define PIN_BTN_OE_N    3
#define PIN_STB_LO      12
#define PIN_STB_HI      13
#define PIN_STB_D       14
#define PIN_S_PHI2      15
#define PIN_S_VALID     16
#define PIN_S_GRANT     17
#define PIN_S_BA        18
#define PIN_STB_CFG     38
#define PIN_TA_OE_N     41
#define PIN_RST_OUT_N   42
#define PIN_STB_BANK    46
#define PIN_FORCE_N     48

#define LO(pin)         (1u << (pin))
#define HI(pin)         (1u << ((pin) - 32))

/* configuration register (STB_CFG), bit = MD line */
#define CFG_EXROM       0x01
#define CFG_GAME        0x02
#define CFG_IRQ         0x04
#define CFG_NMI         0x08
#define CFG_NWL         0x10         /* 1: writes do not go to the ROML RAM */
#define CFG_NWH         0x20         /* 1: writes do not go to the ROMH RAM */
#define CFG_RDMODE      0x40
#define CFG_NTRAP2      0x80         /* 1: $DFxx does not trap */
/* bank register (STB_BANK) */
#define BANK_MASK       0x3F
#define BANK_IOPAGE     0x40
#define BANK_NTRAP1     0x80         /* 1: $DExx does not trap */

#endif
