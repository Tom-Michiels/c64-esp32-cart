/* Transport test: moving colour bars, a bouncing box, a SID tone and a
 * sample-channel click, plus a printout of joystick/keyboard changes. */
#include "cart/link.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static unsigned audio_frame;

static void audio(uint8_t *sid, uint8_t *samples, int n) {
    static const unsigned notes[4] = { 0x1125, 0x159a, 0x19b1, 0x224b };  /* C4 E4 G4 C5 (PAL) */
    unsigned note = notes[(audio_frame / 12) & 3];
    memset(sid, 0, C64_SID_REGS);
    sid[0] = note & 0xff;
    sid[1] = note >> 8;
    sid[5] = 0x09;                          /* attack 0, decay 9 */
    sid[6] = 0x80;                          /* sustain 8, release 0 */
    sid[4] = (audio_frame % 12) < 10 ? 0x11 : 0x10;   /* triangle, gate */
    audio_frame++;

    static unsigned phase;
    for (int i = 0; i < n; i++) {           /* 15 = idle level; brief click each second */
        unsigned t = phase++ % 7819;
        samples[i] = t < 200 ? (uint8_t)((t & 8) ? 15 : 4) : 15;
    }
}

static void make_frame(c64_frame_t *f, int t) {
    int bx = 20 + abs((t * 3) % 240 - 120);         /* box position in pixels (160 wide) */
    int by = 20 + abs((t * 2) % 280 - 140);
    for (int cy = 0; cy < 25; cy++) {
        for (int cx = 0; cx < 40; cx++) {
            int cell = cy * 40 + cx;
            int c1 = ((cx + t / 2) / 2) & 15;       /* scrolling bars */
            int c2 = (c1 + 1) & 15;
            f->screen[cell] = (uint8_t)(c1 << 4 | c2);
            f->colour[cell] = 1;                    /* white box */
            for (int y = 0; y < 8; y++) {
                uint8_t b = 0;
                for (int x = 0; x < 4; x++) {
                    int px = cx * 4 + x, py = cy * 8 + y;
                    int v = (y < 4) ? 1 : 2;        /* two bar colours per cell */
                    if (px >= bx && px < bx + 16 && py >= by && py < by + 24) v = 3;
                    b = (uint8_t)(b << 2 | v);
                }
                f->bitmap[cell * 8 + y] = b;
            }
        }
    }
}

int main(int argc, char **argv) {
    int seconds = argc > 1 ? atoi(argv[1]) : 10;
    int interval = argc > 2 ? atoi(argv[2]) : 2;
    if (link_start("127.0.0.1", 6502, audio)) {
        fprintf(stderr, "cannot reach VICE on 127.0.0.1:6502 (start x64sc with -binarymonitor)\n");
        return 1;
    }
    link_set_min_interval(interval);

    static c64_frame_t f;
    c64_input_t last, in;
    memset(&last, 0xff, sizeof last);
    int frames = seconds * 50 / interval;
    for (int t = 0; t < frames && link_alive(); t++) {
        make_frame(&f, t);
        link_submit_frame(&f);
        if (t == 20) link_debug_joystick(0x11);          /* up + fire */
        if (t == 40) link_debug_joystick(0x08);          /* right */
        if (t == 60) link_debug_joystick(0);
        if (t == frames / 2) link_screenshot("build/shot_a.ppm");
        if (t == frames / 2 + 7) link_screenshot("build/shot_b.ppm");
        link_get_input(&in);
        if (memcmp(&in, &last, sizeof in)) {
            printf("input: joy2=%02x joy1=%02x keys=", in.joy2, in.joy1);
            for (int i = 0; i < 8; i++) printf("%02x ", in.keys[i]);
            printf("\n");
            last = in;
        }
    }
    link_stats_t st;
    link_get_stats(&st);
    printf("c64 frames %lu, video frames %lu (%.1f fps), %.0f bytes/video frame, "
           "max %lu bytes in one c64 frame, sample underruns %lu\n",
           st.syncs, st.frames, st.syncs ? st.frames * C64_FRAME_HZ / st.syncs : 0.0,
           st.frames ? (double)st.bytes / st.frames : 0.0, st.max_bytes_per_sync, st.underruns);
    link_stop();
    return 0;
}
