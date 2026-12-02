#include "link.h"
#include "cart.h"

#include <pthread.h>
#include <stdio.h>
#include <string.h>

#define SMP_TARGET_FILL 250     /* keep the ring this full (of 255 usable) */

static pthread_t thread;
static pthread_mutex_t mtx = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t cond = PTHREAD_COND_INITIALIZER;

static int running, alive;
static int min_interval = 2;
static link_audio_fn audio_fn;

static c64_frame_t submitted;   /* guarded by mtx */
static int have_submitted;
static c64_input_t input;
static link_stats_t stats;
static char shot_path[512];
static int joy_request = -1;

/* State of the service loop between one sync and the next. */
static struct {
    c64_frame_t frame;                  /* frame being delivered */
    int colour_pending;
    int shown;                          /* buffer the C64 displays */
    int since_frame;
    uint8_t smp_write;
    uint8_t smp_read;                   /* the C64's read index, moved on by us while we hold the bus */
    uint8_t ring[C64_SMP_RING_SIZE];    /* copy of the sample ring in the C64 */
    uint8_t sid[C64_SID_REGS];
} sv;

/* The C64 plays one sample every 126 cycles from a timer interrupt. While
 * the cartridge holds the bus that interrupt cannot run, so the cartridge
 * plays the next sample itself: same ring, same index. */
#define SAMPLE_PERIOD_NS 127900         /* 126 cycles of 1.015 us */
static void sample_tick(void) {
    if (sv.smp_read == sv.smp_write) return;            /* ring empty: hold the level */
    cart_write(0xd418, &sv.ring[sv.smp_read], 1);
    sv.smp_read++;
}

static void service_reset(void) {
    memset(&sv, 0, sizeof sv);
    sv.since_frame = 1000;
}

/* Everything the cartridge does in one C64 frame: wait for the C64's sync
 * point, exchange the control block, deliver video and audio, let go.
 * The emulator back end calls this from its own thread; on the ESP32 it is
 * the body of the bus task. Returns 0, or -1 when the link is gone. */
int link_service_once(void) {
    uint8_t ctrl[C64_CTRL_SIZE];
    uint8_t samples[C64_SMP_RING_SIZE];

    if (cart_wait_sync()) return -1;
    if (cart_read(C64_CTRL, ctrl, sizeof ctrl)) return -1;
    cart_take_bytes_written();
    sv.smp_read = ctrl[CTRL_SMP_READ];

    /* Audio first, so the ring is full before the long video transfer:
     * one SID register frame, and top up the sample ring. */
    int fill = (uint8_t)(sv.smp_write - ctrl[CTRL_SMP_READ]);
    int n = SMP_TARGET_FILL - fill;
    if (n < 0) n = 0;
    if (audio_fn) audio_fn(sv.sid, samples, n);
    else memset(samples, 0x0f, (size_t)n);
    if (n) {
        int first = C64_SMP_RING_SIZE - sv.smp_write;
        if (first > n) first = n;
        memcpy(sv.ring + sv.smp_write, samples, (size_t)first);
        memcpy(sv.ring, samples + first, (size_t)(n - first));
        if (cart_write((uint16_t)(C64_SMP_RING + sv.smp_write), samples, (size_t)first)) return -1;
        if (n > first && cart_write(C64_SMP_RING, samples + first, (size_t)(n - first))) return -1;
        sv.smp_write = (uint8_t)(sv.smp_write + n);
        if (cart_write(C64_CTRL + CTRL_SMP_WRITE, &sv.smp_write, 1)) return -1;
    }
    if (cart_write(C64_CTRL + CTRL_SID_SHADOW, sv.sid, sizeof sv.sid)) return -1;

    /* The C64 flipped to our last frame at the top of this IRQ: its
     * colour RAM goes in now, while the raster is in the border. */
    if (sv.colour_pending && ctrl[CTRL_FRAME_READY] == 0) {
        if (cart_write(C64_COLOUR_RAM, sv.frame.colour, C64_CELLS)) return -1;
        sv.shown = ctrl[CTRL_BUF_SHOWN] & 1;
        sv.colour_pending = 0;
    }

    sv.since_frame++;
    int delivered = 0;
    if (!sv.colour_pending && sv.since_frame >= min_interval) {
        pthread_mutex_lock(&mtx);
        if (have_submitted) {
            memcpy(&sv.frame, &submitted, sizeof sv.frame);
            have_submitted = 0;
            delivered = 1;
            pthread_cond_broadcast(&cond);
        }
        pthread_mutex_unlock(&mtx);
    }
    if (delivered) {
        int back = sv.shown ^ 1;
        uint8_t b = (uint8_t)back, one = 1;
        if (cart_write(back ? C64_BITMAP_B : C64_BITMAP_A, sv.frame.bitmap, C64_BITMAP_SIZE)) return -1;
        if (cart_write(back ? C64_SCREEN_B : C64_SCREEN_A, sv.frame.screen, C64_CELLS)) return -1;
        if (cart_write(C64_CTRL + CTRL_BUF_SELECT, &b, 1)) return -1;
        if (cart_write(C64_CTRL + CTRL_FRAME_READY, &one, 1)) return -1;
        sv.colour_pending = 1;
        sv.since_frame = 0;
    }

    /* samples we played for the C64: tell it where the ring now stands */
    if (sv.smp_read != ctrl[CTRL_SMP_READ] && cart_write(C64_CTRL + CTRL_SMP_READ, &sv.smp_read, 1)) return -1;

    unsigned long bytes = cart_take_bytes_written();
    pthread_mutex_lock(&mtx);
    input.joy2 = ctrl[CTRL_JOY2];
    input.joy1 = ctrl[CTRL_JOY1];
    memcpy(input.keys, ctrl + CTRL_KEYMATRIX, 8);
    stats.syncs++;
    stats.frames += (unsigned long)delivered;
    stats.bytes += bytes;
    if (bytes > stats.max_bytes_per_sync) stats.max_bytes_per_sync = bytes;
    if (fill == 0 && stats.syncs > 1) stats.underruns++;
    pthread_mutex_unlock(&mtx);

    char path[sizeof shot_path];
    pthread_mutex_lock(&mtx);
    memcpy(path, shot_path, sizeof path);
    shot_path[0] = 0;
    int joy = joy_request;
    joy_request = -1;
    pthread_mutex_unlock(&mtx);
    if (joy >= 0) cart_debug_joystick(1, joy);    /* VICE counts ports from 0: this is control port 2 */
    if (path[0]) {
        cart_debug_screenshot(path);
        pthread_mutex_lock(&mtx);
        pthread_cond_broadcast(&cond);
        pthread_mutex_unlock(&mtx);
    }

    return cart_release() ? -1 : 0;
}

static void *service(void *arg) {
    (void)arg;
    while (running)
        if (link_service_once()) break;

    pthread_mutex_lock(&mtx);
    alive = 0;
    pthread_cond_broadcast(&cond);
    pthread_mutex_unlock(&mtx);
    return NULL;
}

/* For a back end that calls link_service_once() itself (the ESP32 bus task):
 * set up the state without a thread. */
void link_begin(link_audio_fn audio) {
    audio_fn = audio;
    running = alive = 1;
    have_submitted = 0;
    memset(&input, 0xff, sizeof input);
    memset(&stats, 0, sizeof stats);
    service_reset();
    cart_set_tick(sample_tick, SAMPLE_PERIOD_NS);
}

int link_frame_pending(void) {
    pthread_mutex_lock(&mtx);
    int p = have_submitted;
    pthread_mutex_unlock(&mtx);
    return p;
}

int link_start(const char *host, int port, link_audio_fn audio) {
    if (cart_open(host, port)) return -1;
    audio_fn = audio;
    running = alive = 1;
    memset(&input, 0xff, sizeof input);
    service_reset();
    cart_set_tick(sample_tick, SAMPLE_PERIOD_NS);
    if (pthread_create(&thread, NULL, service, NULL)) { running = alive = 0; return -1; }
    return 0;
}

void link_stop(void) {
    if (!running) return;
    running = 0;
    pthread_join(thread, NULL);
    cart_close();
}

int link_alive(void) {
    pthread_mutex_lock(&mtx);
    int a = alive;
    pthread_mutex_unlock(&mtx);
    return a;
}

void link_set_min_interval(int c64_frames) {
    min_interval = c64_frames < 1 ? 1 : c64_frames;
}

void link_submit_frame(const c64_frame_t *f) {
    pthread_mutex_lock(&mtx);
    while (have_submitted && alive) pthread_cond_wait(&cond, &mtx);
    memcpy(&submitted, f, sizeof submitted);
    have_submitted = 1;
    pthread_mutex_unlock(&mtx);
}

void link_screenshot(const char *path) {
    pthread_mutex_lock(&mtx);
    snprintf(shot_path, sizeof shot_path, "%s", path);
    pthread_mutex_unlock(&mtx);
}

void link_debug_joystick(int value) {
    pthread_mutex_lock(&mtx);
    joy_request = value;
    pthread_mutex_unlock(&mtx);
}

void link_get_input(c64_input_t *in) {
    pthread_mutex_lock(&mtx);
    *in = input;
    pthread_mutex_unlock(&mtx);
}

void link_get_stats(link_stats_t *st) {
    pthread_mutex_lock(&mtx);
    *st = stats;
    pthread_mutex_unlock(&mtx);
}

unsigned long link_frame_count(void) {
    pthread_mutex_lock(&mtx);
    unsigned long n = stats.syncs;
    pthread_mutex_unlock(&mtx);
    return n;
}
