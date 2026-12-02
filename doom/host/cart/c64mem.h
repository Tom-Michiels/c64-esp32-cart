/* Shared memory layout between the cartridge and c64/c64doom.asm. */
#ifndef C64MEM_H
#define C64MEM_H

#define C64_BITMAP_A    0x2000
#define C64_SCREEN_A    0x0400
#define C64_BITMAP_B    0x6000
#define C64_SCREEN_B    0x4400
#define C64_COLOUR_RAM  0xd800

#define C64_BITMAP_SIZE 8000
#define C64_CELLS       1000

#define C64_CTRL        0xc000
#define C64_CTRL_SIZE   0x40
#define CTRL_FRAME_READY 0x00
#define CTRL_BUF_SELECT  0x01
#define CTRL_FRAME_COUNT 0x02
#define CTRL_BUF_SHOWN   0x03
#define CTRL_SMP_WRITE   0x04
#define CTRL_SMP_READ    0x05
#define CTRL_SID_SHADOW  0x10
#define CTRL_JOY2        0x30
#define CTRL_JOY1        0x31
#define CTRL_KEYMATRIX   0x32

#define C64_SID_REGS    24          /* $d400-$d417; $d418 belongs to the sample player */
#define C64_SMP_RING    0xc100
#define C64_SMP_RING_SIZE 256

#define C64_SYNC_ADDR   0x0a00      /* breakpoint address for the emulator backend */

#define C64_FRAME_HZ    50.125      /* PAL: 985248 / (312*63) */
#define C64_SAMPLE_HZ   7819.4      /* 985248 / 126 */

#endif
