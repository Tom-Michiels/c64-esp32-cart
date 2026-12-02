/* Disk archiving proof, the cartridge's side. Takes each block the C64
 * program hands over and builds a .d64 image from them; then compares the
 * image with the file the emulated drive was reading.
 *
 * The cartridge is stood in for by VICE's binary monitor (cart_vice.c), as
 * in the Doom prototype: functional only, no bus timing.
 *
 *   diskhost original.d64 copy.d64
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "../../doom/host/cart/cart.h"

#define IMAGE 174848                    /* 683 blocks of 256 bytes */

static int sectors(int track) { return track < 18 ? 21 : track < 25 ? 19 : track < 31 ? 18 : 17; }
static long offset(int track, int sector) {
    long blocks = 0;
    for (int t = 1; t < track; t++) blocks += sectors(t);
    return (blocks + sector) * 256;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: diskhost original.d64 copy.d64\n"); return 2; }
    static uint8_t image[IMAGE], original[IMAGE], seen[683];
    memset(image, 0xEE, sizeof image);
    FILE *f = fopen(argv[1], "rb");
    if (!f || fread(original, 1, IMAGE, f) != IMAGE) { fprintf(stderr, "cannot read %s\n", argv[1]); return 2; }
    fclose(f);
    if (cart_open("127.0.0.1", 6502)) { fprintf(stderr, "no emulator on port 6502\n"); return 2; }
    /* The stand-in attaches after the C64 program has started: tell the program it may begin. */
    for (int i = 0; i < 100; i++) {
        uint8_t hello = 0, go = 0x5A;
        cart_read(0xC005, &hello, 1);                   /* any command stops the emulator ... */
        if (hello == 0xA5) cart_write(0xC004, &go, 1);
        cart_release();                                 /* ... and this lets it run again */
        if (hello == 0xA5) break;
        struct timespec ts = {0, 100000000};
        nanosleep(&ts, NULL);
    }
    time_t t0 = time(NULL);
    int blocks = 0, errors = 0, bad_place = 0;
    for (;;) {
        uint8_t ctrl[4], buf[256], zero = 0;
        if (cart_wait_sync() || cart_read(0xC000, ctrl, 4)) { fprintf(stderr, "link lost after %d blocks\n", blocks); return 1; }
        if (ctrl[0] == 1) {
            if (cart_read(0xC100, buf, 256)) return 1;
            int t = ctrl[1], s = ctrl[2];
            if (t < 1 || t > 35 || s >= sectors(t)) bad_place++;
            else {
                memcpy(image + offset(t, s), buf, 256);
                seen[offset(t, s) / 256] = 1;
            }
            if (ctrl[3] >= 20) { errors++; fprintf(stderr, "drive reports error %d at track %d sector %d\n", ctrl[3], t, s); }
            blocks++;
            if (getenv("DISK_VERBOSE")) fprintf(stderr, "block %d: track %d sector %d status %d\n", blocks, t, s, ctrl[3]);
            cart_write(0xC000, &zero, 1);
        }
        if (ctrl[0] == 2) break;                        /* finished: still stopped at the sync point */
        cart_release();
    }
    cart_close();                                       /* removes the checkpoint and lets the C64 run on */
    f = fopen(argv[2], "wb");
    if (f) { fwrite(image, 1, IMAGE, f); fclose(f); }
    int missing = 0, differ = 0;
    for (int b = 0; b < 683; b++) {
        if (!seen[b]) missing++;
        else if (memcmp(image + b * 256, original + b * 256, 256)) differ++;
    }
    printf("%d blocks handed over in %ld s; %d never seen, %d differ from the original, %d drive errors, %d with a bad track or sector\n",
           blocks, (long)(time(NULL) - t0), missing, differ, errors, bad_place);
    int ok = blocks == 683 && !missing && !differ && !errors && !bad_place && !memcmp(image, original, IMAGE);
    printf(ok ? "the copy is identical to the original image\n" : "FAIL: the copy is not identical\n");
    return ok ? 0 : 1;
}
