/* Doom engine sound and music modules, backed by audio.c. */
#include "audio.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "doomtype.h"
#include "i_sound.h"
#include "m_misc.h"
#include "w_wad.h"
#include "z_zone.h"
#include "deh_str.h"

int use_libsamplerate = 0;
float libsamplerate_scale = 0.65f;

static boolean use_prefix;

static snddevice_t devices[] = {
    SNDDEVICE_SB, SNDDEVICE_PAS, SNDDEVICE_GUS, SNDDEVICE_WAVEBLASTER,
    SNDDEVICE_SOUNDCANVAS, SNDDEVICE_AWE32, SNDDEVICE_ADLIB, SNDDEVICE_GENMIDI,
};

/* ---------------------------------------------------------------- effects */

static boolean snd_init(boolean use_sfx_prefix) { use_prefix = use_sfx_prefix; return true; }
static void snd_shutdown(void) {}
static void snd_update(void) {}

static int snd_lump(sfxinfo_t *sfx) {
    char name[16];
    if (sfx->link) sfx = sfx->link;
    if (use_prefix) M_snprintf(name, sizeof name, "ds%s", DEH_String(sfx->name));
    else M_StringCopy(name, DEH_String(sfx->name), sizeof name);
    return W_GetNumForName(name);
}

static int snd_start(sfxinfo_t *sfx, int channel, int vol, int sep) {
    (void)sep;                                  /* the SID is mono */
    if (channel < 0 || channel >= AUDIO_SFX_CHANNELS) return -1;
    int lump = sfx->lumpnum;
    int lumplen = W_LumpLength(lump);
    const uint8_t *d = W_CacheLumpNum(lump, PU_STATIC);
    if (lumplen < 8 + 33 || d[0] != 3 || d[1] != 0) return -1;
    int rate = d[2] | d[3] << 8;
    int len = d[4] | d[5] << 8 | d[6] << 16 | d[7] << 24;
    if (len > lumplen - 8 || len <= 32) return -1;
    audio_sfx_start(channel, d + 8 + 16, len - 32, rate, vol);  /* skip the DMX padding */
    return channel;
}

static void snd_params(int channel, int vol, int sep) { (void)sep; audio_sfx_volume(channel, vol); }
static void snd_stop(int channel) { audio_sfx_stop(channel); }
static boolean snd_playing(int channel) { return audio_sfx_playing(channel) ? true : false; }
static void snd_cache(sfxinfo_t *sounds, int n) { (void)sounds; (void)n; }

sound_module_t DG_sound_module = {
    devices, sizeof devices / sizeof devices[0],
    snd_init, snd_shutdown, snd_lump, snd_update, snd_params,
    snd_start, snd_stop, snd_playing, snd_cache,
};

/* ------------------------------------------------------------------ music */

typedef struct { uint8_t *data; int len; } song_t;

static boolean mus_init(void) { return true; }
static void mus_shutdown(void) { audio_music_stop(); }
static void mus_volume(int v) { audio_music_volume(v); }
static void mus_pause(void) { audio_music_pause(1); }
static void mus_resume(void) { audio_music_pause(0); }

static void *mus_register(void *data, int len) {
    song_t *s = malloc(sizeof *s);
    if (!s) return NULL;
    s->data = malloc((size_t)len);
    s->len = len;
    if (s->data) memcpy(s->data, data, (size_t)len);
    return s;
}

static void mus_unregister(void *handle) {
    song_t *s = handle;
    if (!s) return;
    free(s->data);
    free(s);
}

static void mus_play(void *handle, boolean looping) {
    song_t *s = handle;
    if (s && s->data) audio_music_play(s->data, s->len, looping);
}

static void mus_stop(void) { audio_music_stop(); }
static boolean mus_is_playing(void) { return audio_music_playing() ? true : false; }

music_module_t DG_music_module = {
    devices, sizeof devices / sizeof devices[0],
    mus_init, mus_shutdown, mus_volume, mus_pause, mus_resume,
    mus_register, mus_unregister, mus_play, mus_stop, mus_is_playing, NULL,
};
