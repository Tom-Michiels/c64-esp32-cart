/* Audio chain test with known signals, for measuring a recording of the
 * emulated SID:
 *    0- 4 s  a C major scale played as MUS data (one note per 0.5 s)
 *    4- 7 s  a 440 Hz sine through the sample channel, no music
 *    7-13 s  real music from the WAD (lump given on the command line)
 *   13-19 s  the same music with a 440 Hz burst every second
 * Usage: test_audio file.wad [LUMPNAME]
 */
#include "audio/audio.h"
#include "cart/link.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static uint8_t sine[11025];             /* 1 s of 440 Hz at 11025 Hz */

static uint8_t *load_lump(const char *wad, const char *name, int *len) {
    FILE *f = fopen(wad, "rb");
    if (!f) return NULL;
    uint8_t h[12];
    if (fread(h, 1, 12, f) != 12) { fclose(f); return NULL; }
    int n = h[4] | h[5] << 8 | h[6] << 16 | h[7] << 24;
    long dir = h[8] | h[9] << 8 | h[10] << 16 | (long)h[11] << 24;
    uint8_t *out = NULL;
    for (int i = 0; i < n && !out; i++) {
        uint8_t e[16];
        fseek(f, dir + i * 16L, SEEK_SET);
        if (fread(e, 1, 16, f) != 16) break;
        char nm[9] = {0};
        memcpy(nm, e + 8, 8);
        if (strcasecmp(nm, name)) continue;
        long pos = e[0] | e[1] << 8 | e[2] << 16 | (long)e[3] << 24;
        *len = e[4] | e[5] << 8 | e[6] << 16 | e[7] << 24;
        out = malloc((size_t)*len);
        fseek(f, pos, SEEK_SET);
        if (fread(out, 1, (size_t)*len, f) != (size_t)*len) { free(out); out = NULL; }
    }
    fclose(f);
    return out;
}

/* MUS score: C major scale, 70 ticks (0.5 s) per note, on channel 0. */
static int make_scale(uint8_t *m) {
    static const uint8_t scale[8] = { 60, 62, 64, 65, 67, 69, 71, 72 };
    int p = 0;
    memcpy(m, "MUS\x1a", 4); p = 16;
    m[4] = 0; m[5] = 0; m[6] = 16; m[7] = 0;
    memset(m + 8, 0, 8);
    for (int i = 0; i < 8; i++) {
        m[p++] = 0x90; m[p++] = scale[i] | 0x80; m[p++] = 100; m[p++] = 70;    /* play, wait 70 */
        m[p++] = 0x80; m[p++] = scale[i]; m[p++] = 1;                          /* release, wait 1 */
    }
    m[p++] = 0x60;                                                           /* score end */
    return p;
}

/* Wait in C64 time, so the recording has the same layout at any emulator speed. */
static void wait_s(double seconds) {
    unsigned long until = link_frame_count() + (unsigned long)(seconds * C64_FRAME_HZ);
    while (link_frame_count() < until && link_alive()) usleep(2000);
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: test_audio file.wad [lump]\n"); return 1; }
    int muslen = 0;
    uint8_t *mus = load_lump(argv[1], argc > 2 ? argv[2] : "D_E1M1", &muslen);
    if (!mus) { fprintf(stderr, "music lump not found\n"); return 1; }
    for (int i = 0; i < 11025; i++) sine[i] = (uint8_t)(128 + 120 * sin(2 * M_PI * 440 * i / 11025.0));

    uint8_t scale[256];
    int scalelen = make_scale(scale);

    if (link_start("127.0.0.1", 6502, audio_frame)) { fprintf(stderr, "no VICE\n"); return 1; }
    wait_s(1);
    audio_music_play(scale, scalelen, 0);
    wait_s(4.2);
    audio_music_stop();
    wait_s(0.3);
    for (int i = 0; i < 3; i++) { audio_sfx_start(0, sine, 11025, 11025, 127); wait_s(1); }
    wait_s(0.5);
    audio_music_play(mus, muslen, 1);
    wait_s(6);
    for (int i = 0; i < 6; i++) { audio_sfx_start(0, sine, 5000, 11025, 127); wait_s(1); }
    audio_music_stop();
    wait_s(0.5);
    link_stop();
    return 0;
}
