#include "convert.h"

#include <math.h>
#include <string.h>

/* Two reference palettes for a PAL C64. Real machines and monitors vary. */
static const uint8_t palette_pepto[16][3] = {
    {0x00,0x00,0x00}, {0xff,0xff,0xff}, {0x68,0x37,0x2b}, {0x70,0xa4,0xb2},
    {0x6f,0x3d,0x86}, {0x58,0x8d,0x43}, {0x35,0x28,0x79}, {0xb8,0xc7,0x6f},
    {0x6f,0x4f,0x25}, {0x43,0x39,0x00}, {0x9a,0x67,0x59}, {0x44,0x44,0x44},
    {0x6c,0x6c,0x6c}, {0x9a,0xd2,0x84}, {0x6c,0x5e,0xb5}, {0x95,0x95,0x95},
};
static const uint8_t palette_colodore[16][3] = {
    {0x00,0x00,0x00}, {0xff,0xff,0xff}, {0x81,0x33,0x38}, {0x75,0xce,0xc8},
    {0x8e,0x3c,0x97}, {0x56,0xac,0x4d}, {0x2e,0x2c,0x9b}, {0xed,0xf1,0x71},
    {0x8e,0x50,0x29}, {0x55,0x38,0x00}, {0xc4,0x6c,0x71}, {0x4a,0x4a,0x4a},
    {0x7b,0x7b,0x7b}, {0xa9,0xff,0x9f}, {0x70,0x6d,0xeb}, {0xb2,0xb2,0xb2},
};
uint8_t c64_palette[16][3];

#define BG 0                        /* $d021: black, shared by every cell */

static c64conv_params_t par;
static uint8_t  tone[256];          /* 8-bit channel -> tone-mapped 8-bit */
static uint16_t mixlut[32768];      /* rgb555 -> c1 | c2<<4 | ratio<<8 (ratio 0..16) */
static int      paldist[16][16];

static const uint8_t bayer4[4][4] = {
    { 0, 8, 2,10}, {12, 4,14, 6}, { 3,11, 1, 9}, {15, 7,13, 5},
};
static const uint8_t bayer2[2][2] = { {2, 10}, {14, 6} };

/* Colour distance in YUV. chroma_weight > 1 punishes hue errors harder than
 * brightness errors, which keeps greys grey instead of dithering them out of
 * blue and brown. */
static float dist3(const float *a, const float *b) {
    float dr = a[0] - b[0], dg = a[1] - b[1], db = a[2] - b[2];
    float dy = 0.299f * dr + 0.587f * dg + 0.114f * db;
    float du = 0.492f * (db - dy), dv = 0.877f * (dr - dy);
    return dy * dy + par.chroma_weight * (du * du + dv * dv);
}

void c64conv_default_params(c64conv_params_t *p) {
    p->gamma = 0.9f;
    p->gain = 1.1f;
    p->saturation = 1.4f;
    p->mix_penalty = 0.12f;
    p->chroma_weight = 2.0f;
    p->bayer = 4;
    p->palette = 0;
}

void c64conv_init(const c64conv_params_t *p) {
    if (p) par = *p; else c64conv_default_params(&par);
    memcpy(c64_palette, par.palette == 1 ? palette_colodore : palette_pepto, sizeof c64_palette);

    for (int i = 0; i < 256; i++) {
        float v = powf(i / 255.0f, par.gamma) * par.gain * 255.0f;
        tone[i] = (uint8_t)(v > 255.0f ? 255 : v);
    }

    float pal[16][3];
    for (int i = 0; i < 16; i++)
        for (int k = 0; k < 3; k++) pal[i][k] = c64_palette[i][k];
    for (int i = 0; i < 16; i++)
        for (int j = 0; j < 16; j++) paldist[i][j] = (int)dist3(pal[i], pal[j]);

    /* For every rgb555 colour find the pair of C64 colours and the mixing
     * ratio that approximates it best when dithered. */
    for (int c = 0; c < 32768; c++) {
        float t[3] = { (float)((c >> 10 & 31) * 255 / 31), (float)((c >> 5 & 31) * 255 / 31),
                       (float)((c & 31) * 255 / 31) };
        float grey = 0.299f * t[0] + 0.587f * t[1] + 0.114f * t[2];
        for (int k = 0; k < 3; k++) {
            t[k] = grey + (t[k] - grey) * par.saturation;
            if (t[k] < 0) t[k] = 0;
            if (t[k] > 255) t[k] = 255;
        }
        float best = 1e30f; int b1 = 0, b2 = 0, br = 0;
        for (int i = 0; i < 16; i++) {
            for (int j = i; j < 16; j++) {
                int r = 0;
                if (i != j) {       /* project the target onto the segment i..j */
                    float num = 0, den = 0;
                    for (int k = 0; k < 3; k++) {
                        float d = pal[j][k] - pal[i][k];
                        num += (t[k] - pal[i][k]) * d;
                        den += d * d;
                    }
                    float f = num / den;
                    r = (int)lrintf(f * 16.0f);
                    if (r < 0) r = 0;
                    if (r > 16) r = 16;
                }
                float m[3];
                for (int k = 0; k < 3; k++) m[k] = pal[i][k] + (pal[j][k] - pal[i][k]) * (float)r / 16.0f;
                float mixed = (r == 0 || r == 16) ? 0.0f : 1.0f;
                float e = dist3(t, m) + mixed * par.mix_penalty * dist3(pal[i], pal[j]);
                if (e < best) { best = e; b1 = i; b2 = j; br = r; }
            }
        }
        mixlut[c] = (uint16_t)(b1 | b2 << 4 | br << 8);
    }
}

void c64conv_frame(const uint32_t *src, c64_frame_t *out) {
    static uint8_t pix[C64_H][C64_W];       /* dithered C64 colour per pixel */

    for (int y = 0; y < C64_H; y++) {
        const uint32_t *s = src + y * SRC_W;
        for (int x = 0; x < C64_W; x++) {
            uint32_t a = s[2 * x], b = s[2 * x + 1];
            unsigned r = (tone[a >> 16 & 255] + tone[b >> 16 & 255]) >> 4;   /* average, to 5 bits */
            unsigned g = (tone[a >> 8 & 255] + tone[b >> 8 & 255]) >> 4;
            unsigned bl = (tone[a & 255] + tone[b & 255]) >> 4;
            uint16_t m = mixlut[r << 10 | g << 5 | bl];
            unsigned thr = par.bayer == 2 ? bayer2[y & 1][x & 1] : bayer4[y & 3][x & 3];
            pix[y][x] = (uint8_t)(((unsigned)(m >> 8) > thr) ? (m >> 4 & 15) : (m & 15));
        }
    }

    for (int cy = 0; cy < 25; cy++) {
        for (int cx = 0; cx < 40; cx++) {
            int hist[16] = {0};
            for (int y = 0; y < 8; y++)
                for (int x = 0; x < 4; x++) hist[pix[cy * 8 + y][cx * 4 + x]]++;

            /* Colours in the cell besides the background, most frequent first. */
            int cand[16], nc = 0;
            for (int c = 0; c < 16; c++)
                if (c != BG && hist[c]) cand[nc++] = c;
            for (int i = 1; i < nc; i++) {
                int c = cand[i], j = i;
                while (j > 0 && hist[cand[j - 1]] < hist[c]) { cand[j] = cand[j - 1]; j--; }
                cand[j] = c;
            }

            int sel[3] = { BG, BG, BG };
            if (nc <= 3) {
                for (int i = 0; i < nc; i++) sel[i] = cand[i];
            } else {
                /* Too many colours: try every trio of the most frequent ones
                 * and keep the one that misrepresents the fewest pixels. */
                int lim = nc > 8 ? 8 : nc;
                long best = -1;
                for (int a = 0; a < lim; a++)
                    for (int b = a + 1; b < lim; b++)
                        for (int c = b + 1; c < lim; c++) {
                            long cost = 0;
                            for (int i = 0; i < nc; i++) {
                                int col = cand[i];
                                int d = paldist[col][BG];
                                if (paldist[col][cand[a]] < d) d = paldist[col][cand[a]];
                                if (paldist[col][cand[b]] < d) d = paldist[col][cand[b]];
                                if (paldist[col][cand[c]] < d) d = paldist[col][cand[c]];
                                cost += (long)d * hist[col];
                            }
                            if (best < 0 || cost < best) {
                                best = cost; sel[0] = cand[a]; sel[1] = cand[b]; sel[2] = cand[c];
                            }
                        }
            }
            /* Fixed slot order keeps a cell's bytes stable from frame to frame. */
            for (int i = 0; i < 2; i++)
                for (int j = i + 1; j < 3; j++)
                    if (sel[j] < sel[i]) { int t = sel[i]; sel[i] = sel[j]; sel[j] = t; }

            uint8_t code[16];
            for (int c = 0; c < 16; c++) {
                int bestd = paldist[c][BG], bc = 0;
                for (int i = 0; i < 3; i++)
                    if (paldist[c][sel[i]] < bestd) { bestd = paldist[c][sel[i]]; bc = i + 1; }
                code[c] = (uint8_t)bc;
            }

            int cell = cy * 40 + cx;
            out->screen[cell] = (uint8_t)(sel[0] << 4 | sel[1]);
            out->colour[cell] = (uint8_t)sel[2];
            for (int y = 0; y < 8; y++) {
                const uint8_t *p = &pix[cy * 8 + y][cx * 4];
                out->bitmap[cell * 8 + y] =
                    (uint8_t)(code[p[0]] << 6 | code[p[1]] << 4 | code[p[2]] << 2 | code[p[3]]);
            }
        }
    }
}

void c64conv_render(const c64_frame_t *f, uint8_t *rgb) {
    for (int y = 0; y < C64_H; y++) {
        for (int x = 0; x < C64_W; x++) {
            int cell = (y >> 3) * 40 + (x >> 2);
            int bits = f->bitmap[cell * 8 + (y & 7)] >> (6 - 2 * (x & 3)) & 3;
            int c = bits == 0 ? BG : bits == 1 ? f->screen[cell] >> 4
                  : bits == 2 ? f->screen[cell] & 15 : f->colour[cell] & 15;
            memcpy(rgb + (y * C64_W + x) * 3, c64_palette[c], 3);
        }
    }
}
