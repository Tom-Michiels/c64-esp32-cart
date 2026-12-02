/* doomgeneric platform layer: the C64 is the screen, the speaker and the
 * keyboard. Everything here except the pthread/clock calls moves to the
 * ESP32 as is. */
#include "doomgeneric.h"
#include "doomkeys.h"

#include "cart/link.h"
#include "convert/convert.h"
#include "audio/audio.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static int   offline;               /* no C64 attached: convert only */
static const char *dump_dir;        /* save source + converted frames here */
static int   dump_every = 35;
static int   shot_every;            /* emulator screenshots */
static const char *joy_script;      /* "frame:state,frame:state,..." for unattended tests */
static int   c64_clock;             /* game time follows the C64's frame counter */
static long  max_frames;
static long  frame_no;
static c64conv_params_t conv_params;

/* ---------------------------------------------------------------- input */

typedef struct { uint8_t col, bit; unsigned char key; } keymap_t;

/* C64 keyboard matrix position (column = CIA port A line, bit = port B line). */
static const keymap_t keymap[] = {
    {1, 1, KEY_UPARROW},    /* W */
    {1, 5, KEY_DOWNARROW},  /* S */
    {1, 2, KEY_LEFTARROW},  /* A */
    {2, 2, KEY_RIGHTARROW}, /* D */
    {5, 7, KEY_STRAFE_L},   /* , */
    {5, 4, KEY_STRAFE_R},   /* . */
    {7, 4, KEY_USE},        /* SPACE */
    {7, 2, KEY_FIRE},       /* CTRL */
    {0, 1, KEY_ENTER},      /* RETURN */
    {7, 7, KEY_ESCAPE},     /* RUN/STOP */
    {1, 7, KEY_RSHIFT},     /* left SHIFT: run */
    {6, 4, KEY_RSHIFT},     /* right SHIFT */
    {7, 1, KEY_TAB},        /* left arrow: automap */
    {7, 0, '1'}, {7, 3, '2'}, {1, 0, '3'}, {1, 3, '4'},
    {2, 0, '5'}, {2, 3, '6'}, {3, 0, '7'},
    {3, 1, 'y'}, {4, 7, 'n'},
};
#define NKEYS (sizeof keymap / sizeof keymap[0])

static const unsigned char joymap[5] = {
    KEY_UPARROW, KEY_DOWNARROW, KEY_LEFTARROW, KEY_RIGHTARROW, KEY_FIRE,
};

#define NSLOTS (NKEYS + 5)
static uint8_t slot_down[NSLOTS];
static struct { unsigned char key; uint8_t pressed; } evq[64];
static unsigned ev_head, ev_tail;

static void push_event(unsigned char key, int pressed) {
    unsigned next = (ev_head + 1) % 64;
    if (next == ev_tail) return;
    evq[ev_head].key = key;
    evq[ev_head].pressed = (uint8_t)pressed;
    ev_head = next;
}

static void poll_input(void) {
    if (offline) return;
    c64_input_t in;
    link_get_input(&in);
    /* A joystick in port 2 pulls keyboard columns low: ignore the keyboard
     * while the stick is deflected, as every C64 game has to. */
    int joy_active = (in.joy2 & 0x1f) != 0x1f;
    for (unsigned i = 0; i < NSLOTS; i++) {
        int down;
        if (i < NKEYS) down = !joy_active && !(in.keys[keymap[i].col] >> keymap[i].bit & 1);
        else down = !(in.joy2 >> (i - NKEYS) & 1);
        if (down != slot_down[i]) {
            slot_down[i] = (uint8_t)down;
            push_event(i < NKEYS ? keymap[i].key : joymap[i - NKEYS], down);
            if (i == NKEYS + 4) push_event(KEY_ENTER, down);    /* fire also confirms in menus */
        }
    }
}

int DG_GetKey(int *pressed, unsigned char *key) {
    if (ev_tail == ev_head) poll_input();
    if (ev_tail == ev_head) return 0;
    *pressed = evq[ev_tail].pressed;
    *key = evq[ev_tail].key;
    ev_tail = (ev_tail + 1) % 64;
    return 1;
}

/* ---------------------------------------------------------------- video */

static void write_ppm(const char *path, const uint8_t *rgb, int w, int h, int xrep) {
    FILE *f = fopen(path, "wb");
    if (!f) return;
    fprintf(f, "P6\n%d %d\n255\n", w * xrep, h);
    for (int i = 0; i < w * h; i++)
        for (int r = 0; r < xrep; r++) fwrite(rgb + i * 3, 1, 3, f);
    fclose(f);
}

void DG_Init(void) {
    c64conv_init(&conv_params);
    if (!offline) {
        if (link_start("127.0.0.1", 6502, audio_frame)) {
            fprintf(stderr, "c64doom: no C64 on 127.0.0.1:6502 (run tools/start_vice.sh first)\n");
            exit(1);
        }
    }
}

void DG_DrawFrame(void) {
    static c64_frame_t frame;
    c64conv_frame((const uint32_t *)DG_ScreenBuffer, &frame);

    if (dump_dir && frame_no % dump_every == 0) {
        static uint8_t rgb[SRC_W * SRC_H * 3];
        char path[600];
        for (int i = 0; i < SRC_W * SRC_H; i++) {
            uint32_t p = DG_ScreenBuffer[i];
            rgb[i * 3] = p >> 16 & 255; rgb[i * 3 + 1] = p >> 8 & 255; rgb[i * 3 + 2] = p & 255;
        }
        snprintf(path, sizeof path, "%s/src_%05ld.ppm", dump_dir, frame_no);
        write_ppm(path, rgb, SRC_W, SRC_H, 1);
        c64conv_render(&frame, rgb);
        snprintf(path, sizeof path, "%s/c64_%05ld.ppm", dump_dir, frame_no);
        write_ppm(path, rgb, C64_W, C64_H, 2);
    }

    if (!offline) {
        if (!link_alive()) { fprintf(stderr, "c64doom: link to the C64 lost\n"); exit(1); }
        link_submit_frame(&frame);
        if (joy_script) {               /* inject joystick states at the listed frames */
            char *end;
            long at = strtol(joy_script, &end, 10);
            if (*end == ':' && frame_no >= at) {
                link_debug_joystick((int)strtol(end + 1, &end, 0));
                joy_script = *end == ',' ? end + 1 : NULL;
            }
        }
        if (shot_every && frame_no % shot_every == 0) {
            char path[600];
            snprintf(path, sizeof path, "%s/vice_%05ld.ppm", dump_dir ? dump_dir : "build", frame_no);
            link_screenshot(path);
        }
        if (frame_no % 250 == 249) {
            static link_stats_t prev;
            static double prev_t;
            struct timespec ts;
            clock_gettime(CLOCK_MONOTONIC, &ts);
            double t = (double)ts.tv_sec + ts.tv_nsec * 1e-9;
            link_stats_t st;
            link_get_stats(&st);
            unsigned long syncs = st.syncs - prev.syncs, frames = st.frames - prev.frames;
            if (prev_t > 0)
                fprintf(stderr, "c64doom: %.1f fps, C64 at %.0f%% of real speed, %.0f bytes/frame, "
                        "peak %lu bytes in one C64 frame, sample underruns %lu\n",
                        frames / (t - prev_t), syncs / (t - prev_t) / C64_FRAME_HZ * 100.0,
                        frames ? (double)(st.bytes - prev.bytes) / frames : 0.0,
                        st.max_bytes_per_sync, st.underruns);
            prev = st;
            prev_t = t;
        }
    }

    frame_no++;
    if (max_frames && frame_no >= max_frames) {
        if (!offline) link_stop();
        exit(0);
    }
}

/* With --c64-clock the game runs in C64 time, not wall-clock time. That
 * keeps game, picture and sound in step when the emulator runs slower than
 * a real machine (as it does while recording audio). */
static uint32_t c64_ms(void) { return (uint32_t)(link_frame_count() * 1000.0 / C64_FRAME_HZ); }

void DG_SleepMs(uint32_t ms) {
    if (!c64_clock) { usleep(ms * 1000); return; }
    uint32_t until = c64_ms() + ms;
    while (c64_ms() < until && link_alive()) usleep(1000);
}

uint32_t DG_GetTicksMs(void) {
    if (c64_clock) return c64_ms();
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint32_t)(ts.tv_sec * 1000 + ts.tv_nsec / 1000000);
}

void DG_SetWindowTitle(const char *title) { (void)title; }

/* ----------------------------------------------------------------- main */

int main(int argc, char **argv) {
    /* Our own options come first, everything else goes to the Doom engine. */
    char *dargv[64];
    int dargc = 0;
    dargv[dargc++] = argv[0];
    c64conv_default_params(&conv_params);
    for (int i = 1; i < argc; i++) {
        const char *a = argv[i];
        int more = i + 1 < argc;
        if (!strcmp(a, "--offline")) offline = 1;
        else if (!strcmp(a, "--dump") && more) dump_dir = argv[++i];
        else if (!strcmp(a, "--dump-every") && more) dump_every = atoi(argv[++i]);
        else if (!strcmp(a, "--shot-every") && more) shot_every = atoi(argv[++i]);
        else if (!strcmp(a, "--frames") && more) max_frames = atol(argv[++i]);
        else if (!strcmp(a, "--c64-clock")) c64_clock = 1;
        else if (!strcmp(a, "--joy-script") && more) joy_script = argv[++i];
        else if (!strcmp(a, "--fps50")) link_set_min_interval(1);
        else if (!strcmp(a, "--gamma") && more) conv_params.gamma = (float)atof(argv[++i]);
        else if (!strcmp(a, "--gain") && more) conv_params.gain = (float)atof(argv[++i]);
        else if (!strcmp(a, "--saturation") && more) conv_params.saturation = (float)atof(argv[++i]);
        else if (!strcmp(a, "--mix-penalty") && more) conv_params.mix_penalty = (float)atof(argv[++i]);
        else if (!strcmp(a, "--chroma") && more) conv_params.chroma_weight = (float)atof(argv[++i]);
        else if (!strcmp(a, "--palette") && more) conv_params.palette = !strcmp(argv[++i], "colodore");
        else if (!strcmp(a, "--bayer") && more) conv_params.bayer = atoi(argv[++i]);
        else if (dargc < 63) dargv[dargc++] = argv[i];
    }
    dargv[dargc] = NULL;

    doomgeneric_Create(dargc, dargv);
    for (;;) doomgeneric_Tick();
}
