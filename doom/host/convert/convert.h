/* Frame converter: 320x200 true colour -> C64 multicolour bitmap.
 * Portable C, no OS dependencies: runs unchanged on the ESP32. */
#ifndef CONVERT_H
#define CONVERT_H

#include <stdint.h>
#include "cart/link.h"      /* c64_frame_t */

#define SRC_W 320
#define SRC_H 200
#define C64_W 160
#define C64_H 200

typedef struct {
    float gamma;        /* < 1 lifts dark areas (Doom is dark, the C64 palette is not) */
    float gain;         /* brightness multiplier applied after gamma */
    float saturation;   /* 1 = unchanged */
    float mix_penalty;  /* how strongly to avoid dithering between very different colours */
    float chroma_weight;/* > 1: prefer the right hue over the right brightness */
    int   bayer;        /* dither matrix size: 2 or 4 */
    int   palette;      /* 0 = Pepto, 1 = Colodore */
} c64conv_params_t;

extern uint8_t c64_palette[16][3];       /* set by c64conv_init */

void c64conv_default_params(c64conv_params_t *p);
void c64conv_init(const c64conv_params_t *p);       /* builds the lookup tables */

/* src: SRC_W*SRC_H pixels, 0x00RRGGBB */
void c64conv_frame(const uint32_t *src, c64_frame_t *out);

/* Decode a C64 frame back to RGB (C64_W*C64_H*3 bytes) for previews. */
void c64conv_render(const c64_frame_t *f, uint8_t *rgb);

#endif
