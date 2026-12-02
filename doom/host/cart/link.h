/* The cartridge's per-frame service loop: video, audio and input.
 *
 * Runs in its own thread, in step with the C64's 50 Hz frame. This is the
 * part that becomes the ESP32 firmware's bus task later.
 */
#ifndef LINK_H
#define LINK_H

#include <stdint.h>
#include "c64mem.h"

typedef struct {
    uint8_t bitmap[C64_BITMAP_SIZE];
    uint8_t screen[C64_CELLS];      /* hi nibble = pixel %01, lo nibble = pixel %10 */
    uint8_t colour[C64_CELLS];      /* pixel %11 */
} c64_frame_t;

typedef struct {
    uint8_t joy2, joy1;             /* active low: bit0 up,1 down,2 left,3 right,4 fire */
    uint8_t keys[8];                /* active low, keys[col] bit row */
} c64_input_t;

typedef struct {
    unsigned long syncs;            /* C64 frames serviced */
    unsigned long frames;           /* video frames delivered */
    unsigned long bytes;            /* bytes written to the C64 */
    unsigned long max_bytes_per_sync;
    unsigned long underruns;        /* syncs where the sample ring ran dry */
} link_stats_t;

/* Called once per C64 frame from the link thread.
 * Fill sid[0..23] ($d400-$d417) and exactly nsamples bytes for $d418. */
typedef void (*link_audio_fn)(uint8_t *sid, uint8_t *samples, int nsamples);

int  link_start(const char *host, int port, link_audio_fn audio);

/* Without a thread: the caller runs the loop (the ESP32 bus task).
 * link_begin() once, then link_service_once() for every C64 frame. */
void link_begin(link_audio_fn audio);
int  link_service_once(void);                   /* 0, or -1 when the link is gone */
int  link_frame_pending(void);                  /* a submitted frame has not been taken yet */
void link_stop(void);
int  link_alive(void);

/* Hand over a finished frame. Blocks until the previous one is on its way,
 * which paces the caller to at most 50/min_interval frames per second. */
void link_submit_frame(const c64_frame_t *f);
void link_set_min_interval(int c64_frames);     /* default 2 = 25 fps */

/* Debug aid: save the C64 screen to a PPM at the next frame (emulator only). */
void link_screenshot(const char *path);

/* Debug aid: hold the joystick in port 2 in this state (emulator only). */
void link_debug_joystick(int value);

void link_get_input(c64_input_t *in);
void link_get_stats(link_stats_t *st);
unsigned long link_frame_count(void);       /* C64 frames since link_start */

#endif
