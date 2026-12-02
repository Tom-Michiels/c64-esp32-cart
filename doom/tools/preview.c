/* Converter preview: PPM (320x200, P6) in -> PPM (320x200, C64 rendition) out.
 * Usage: preview in.ppm out.ppm [gamma gain saturation mix_penalty bayer] */
#include "convert/convert.h"

#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: preview in.ppm out.ppm [gamma gain sat penalty bayer]\n"); return 1; }
    c64conv_params_t p;
    c64conv_default_params(&p);
    if (argc > 3) p.gamma = (float)atof(argv[3]);
    if (argc > 4) p.gain = (float)atof(argv[4]);
    if (argc > 5) p.saturation = (float)atof(argv[5]);
    if (argc > 6) p.mix_penalty = (float)atof(argv[6]);
    if (argc > 7) p.bayer = atoi(argv[7]);
    if (argc > 8) p.chroma_weight = (float)atof(argv[8]);
    c64conv_init(&p);

    FILE *f = fopen(argv[1], "rb");
    int w, h, maxv;
    if (!f || fscanf(f, "P6 %d %d %d", &w, &h, &maxv) != 3 || w != SRC_W || h != SRC_H) {
        fprintf(stderr, "need a %dx%d binary PPM\n", SRC_W, SRC_H);
        return 1;
    }
    fgetc(f);
    static uint32_t src[SRC_W * SRC_H];
    for (int i = 0; i < SRC_W * SRC_H; i++) {
        int r = fgetc(f), g = fgetc(f), b = fgetc(f);
        src[i] = (uint32_t)(r << 16 | g << 8 | b);
    }
    fclose(f);

    static c64_frame_t frame;
    static uint8_t rgb[C64_W * C64_H * 3];
    c64conv_frame(src, &frame);
    c64conv_render(&frame, rgb);

    f = fopen(argv[2], "wb");
    fprintf(f, "P6\n%d %d\n255\n", SRC_W, SRC_H);
    for (int y = 0; y < C64_H; y++)
        for (int x = 0; x < C64_W; x++) {
            fwrite(rgb + (y * C64_W + x) * 3, 1, 3, f);     /* double-wide pixels */
            fwrite(rgb + (y * C64_W + x) * 3, 1, 3, f);
        }
    fclose(f);
    return 0;
}
