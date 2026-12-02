#include "audio.h"
#include "cart/c64mem.h"

#include <math.h>
#include <pthread.h>
#include <stdlib.h>
#include <string.h>

static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
void audio_lock(void)   { pthread_mutex_lock(&lock); }
void audio_unlock(void) { pthread_mutex_unlock(&lock); }

/* ================================================================ effects
 *
 * Samples go to the SID volume register. While effects play the level sits
 * mid-scale (8) and swings +-7 around it; when nothing plays it glides back
 * to 15 so the music gets full volume again.
 */

#define IDLE_LEVEL   15
#define CENTRE_LEVEL 8
#define HOLD_SAMPLES 1200           /* stay centred this long after the last effect */

typedef struct {
    const uint8_t *data;
    uint32_t len;                   /* samples */
    uint32_t pos, step;             /* 16.16 */
    int vol;                        /* 0..127 */
} sfx_t;

static sfx_t sfx[AUDIO_SFX_CHANNELS];
static int level = IDLE_LEVEL, hold, ramp_div;

void audio_sfx_start(int ch, const uint8_t *pcm, int len, int rate, int vol) {
    if (ch < 0 || ch >= AUDIO_SFX_CHANNELS || len <= 0) return;
    audio_lock();
    sfx[ch].data = pcm;
    sfx[ch].len = (uint32_t)len;
    sfx[ch].pos = 0;
    sfx[ch].step = (uint32_t)(rate * 65536.0 / C64_SAMPLE_HZ);
    sfx[ch].vol = vol;
    audio_unlock();
}

void audio_sfx_stop(int ch) {
    if (ch < 0 || ch >= AUDIO_SFX_CHANNELS) return;
    audio_lock();
    sfx[ch].data = NULL;
    audio_unlock();
}

void audio_sfx_volume(int ch, int vol) {
    if (ch < 0 || ch >= AUDIO_SFX_CHANNELS) return;
    audio_lock();
    sfx[ch].vol = vol;
    audio_unlock();
}

int audio_sfx_playing(int ch) {
    if (ch < 0 || ch >= AUDIO_SFX_CHANNELS) return 0;
    audio_lock();
    int p = sfx[ch].data != NULL;
    audio_unlock();
    return p;
}

static void mix_samples(uint8_t *out, int n) {
    for (int i = 0; i < n; i++) {
        int sum = 0, active = 0;
        for (int c = 0; c < AUDIO_SFX_CHANNELS; c++) {
            sfx_t *s = &sfx[c];
            if (!s->data) continue;
            uint32_t idx = s->pos >> 16;
            if (idx >= s->len) { s->data = NULL; continue; }
            sum += ((int)s->data[idx] - 128) * s->vol / 127;
            s->pos += s->step;
            active = 1;
        }
        if (active) hold = HOLD_SAMPLES;
        else if (hold) hold--;

        int target = hold ? CENTRE_LEVEL : IDLE_LEVEL;
        if (level != target && ++ramp_div >= 4) {       /* glide, do not click */
            level += level < target ? 1 : -1;
            ramp_div = 0;
        }
        int v = level + (sum * 7 + (sum >= 0 ? 64 : -64)) / 128;
        if (v < 0) v = 0;
        if (v > 15) v = 15;
        out[i] = (uint8_t)v;
    }
}

/* ================================================================== music
 *
 * Plays the two song formats found in Doom WADs - MUS (original Doom, 140
 * ticks per second) and standard MIDI files (Freedoom) - and arranges
 * whatever is sounding for three SID voices:
 *   voice 1: lead  - the highest note, pulse wave with a slow width sweep
 *   voice 2: bass  - the lowest note, sawtooth
 *   voice 3: kick and snare on noise when the percussion channel hits,
 *            otherwise a 50 Hz arpeggio over the remaining chord notes
 */

#define MUS_TICK_HZ 140.0
#define MAX_NOTES   32
#define MAX_TRACKS  32
#define MIN_LEVEL   16              /* notes quieter than this are left out */

enum { FMT_NONE, FMT_MUS, FMT_MIDI };

typedef struct { uint8_t ch, note, vel; uint32_t born; } note_t;
typedef struct { int start, pos, end; uint32_t next; uint8_t status; int done; } track_t;

static uint8_t *song;
static int song_len, song_fmt, song_loop, song_on, song_paused;
static int mus_vol = 127;
static uint32_t frame_ctr;

/* MUS */
static int mus_pos, mus_start;
static double tick_acc;
static uint32_t delay;

/* MIDI */
static track_t trk[MAX_TRACKS];
static int ntrk, division;
static double us_per_qn, midi_ticks;

static uint8_t ch_vel[16], ch_vol[16], ch_bend[16];
static note_t notes[MAX_NOTES];
static int nnotes;

static int drum_kind, drum_age;     /* 0 none, 1 kick, 2 snare, 3 hat, 4 crash */

static float note_freq[128];        /* SID frequency register values */
static int tables_ready;

typedef struct { int key; uint32_t born; int gate; } voice_t;
static voice_t voice[3];

static void init_tables(void) {
    for (int n = 0; n < 128; n++)
        note_freq[n] = (float)(440.0 * pow(2.0, (n - 69) / 12.0) * 16777216.0 / 985248.0);
    tables_ready = 1;
}

static void reset_song_state(void) {
    nnotes = 0;
    drum_kind = 0;
    for (int i = 0; i < 16; i++) { ch_vel[i] = 100; ch_vol[i] = 100; ch_bend[i] = 128; }
}

static unsigned be16(const uint8_t *p) { return (unsigned)p[0] << 8 | p[1]; }
static unsigned be32(const uint8_t *p) { return be16(p) << 16 | be16(p + 2); }

static uint32_t read_var(int *pos, int end) {
    uint32_t v = 0;
    for (int i = 0; i < 4 && *pos < end; i++) {
        uint8_t b = song[(*pos)++];
        v = v << 7 | (b & 127);
        if (!(b & 0x80)) break;
    }
    return v;
}

static void midi_rewind(void) {
    midi_ticks = 0;
    us_per_qn = 500000.0;
    for (int i = 0; i < ntrk; i++) {
        trk[i].pos = trk[i].start;
        trk[i].status = 0;
        trk[i].done = trk[i].pos >= trk[i].end;
        trk[i].next = trk[i].done ? 0 : read_var(&trk[i].pos, trk[i].end);
    }
}

static int midi_open(void) {
    if (song_len < 22) return 0;
    unsigned hlen = be32(song + 4);
    int n = (int)be16(song + 10);
    division = (int)be16(song + 12);
    if (division & 0x8000 || division == 0) return 0;      /* SMPTE timing: not supported */
    int pos = 8 + (int)hlen;
    ntrk = 0;
    while (n-- > 0 && ntrk < MAX_TRACKS && pos + 8 <= song_len && !memcmp(song + pos, "MTrk", 4)) {
        int len = (int)be32(song + pos + 4);
        trk[ntrk].start = pos + 8;
        trk[ntrk].end = pos + 8 + len > song_len ? song_len : pos + 8 + len;
        pos = trk[ntrk].end;
        ntrk++;
    }
    midi_rewind();
    return ntrk > 0;
}

void audio_music_play(const uint8_t *data, int len, int looping) {
    audio_lock();
    free(song);
    song = NULL;
    song_on = 0;
    song_fmt = FMT_NONE;
    if (len > 16 && (song = malloc((size_t)len)) != NULL) {
        memcpy(song, data, (size_t)len);
        song_len = len;
        song_loop = looping;
        song_paused = 0;
        reset_song_state();
        if (!memcmp(song, "MUS\x1a", 4)) {
            song_fmt = FMT_MUS;
            mus_start = song[6] | song[7] << 8;
            mus_pos = mus_start;
            delay = 0;
            tick_acc = 0;
            song_on = 1;
        } else if (!memcmp(song, "MThd", 4) && midi_open()) {
            song_fmt = FMT_MIDI;
            song_on = 1;
        }
    }
    audio_unlock();
}

void audio_music_stop(void) {
    audio_lock();
    song_on = 0;
    nnotes = 0;
    drum_kind = 0;
    audio_unlock();
}

void audio_music_pause(int paused) { audio_lock(); song_paused = paused; audio_unlock(); }
void audio_music_volume(int vol)   { audio_lock(); mus_vol = vol; audio_unlock(); }
int  audio_music_playing(void)     { audio_lock(); int p = song_on; audio_unlock(); return p; }

static void note_off(int ch, int note) {
    for (int i = 0; i < nnotes; i++)
        if (notes[i].ch == ch && notes[i].note == note) { notes[i] = notes[--nnotes]; return; }
}

static void channel_off(int ch) {
    for (int i = 0; i < nnotes; )
        if (notes[i].ch == ch) notes[i] = notes[--nnotes]; else i++;
}

static void drum_hit(int note) {
    int kind = (note == 35 || note == 36) ? 1
             : (note == 38 || note == 40 || note == 37 || note == 39) ? 2
             : (note == 42 || note == 44 || note == 46 || note == 51 || note == 53) ? 3
             : (note == 49 || note == 57 || note == 52 || note == 55) ? 4
             : (note >= 41 && note <= 50) ? 1 : 3;
    /* a hat must not cut off a kick or snare that just started */
    if (kind == 3 && drum_kind && drum_kind != 3 && drum_age < 4) return;
    drum_kind = kind;
    drum_age = 0;
}

static void note_on(int ch, int note, int vel) {
    note_off(ch, note);
    if (nnotes == MAX_NOTES) return;
    notes[nnotes].ch = (uint8_t)ch;
    notes[nnotes].note = (uint8_t)note;
    notes[nnotes].vel = (uint8_t)vel;
    notes[nnotes].born = frame_ctr;
    nnotes++;
}

/* MUS: process one group of events; returns 0 when the song ended. */
static int mus_step(void) {
    for (;;) {
        if (mus_pos >= song_len) return 0;
        uint8_t ev = song[mus_pos++];
        int ch = ev & 15, type = ev >> 4 & 7;
        switch (type) {
        case 0: note_off(ch, song[mus_pos++] & 127); break;
        case 1: {
            uint8_t b = song[mus_pos++];
            if (b & 0x80) ch_vel[ch] = song[mus_pos++] & 127;
            if (ch == 15) drum_hit(b & 127);
            else note_on(ch, b & 127, ch_vel[ch]);
            break;
        }
        case 2: ch_bend[ch] = song[mus_pos++]; break;
        case 3: {
            uint8_t sys = song[mus_pos++];
            if (sys == 10 || sys == 11) channel_off(ch);
            break;
        }
        case 4: {
            uint8_t ctrl = song[mus_pos++], val = song[mus_pos++];
            if (ctrl == 3) ch_vol[ch] = val & 127;
            break;
        }
        case 5: break;
        case 6:
            if (!song_loop) return 0;
            mus_pos = mus_start;
            nnotes = 0;
            return 1;
        default: mus_pos++; break;
        }
        if (ev & 0x80) {
            delay = read_var(&mus_pos, song_len);
            return 1;
        }
    }
}

/* MIDI: process the next event of one track. */
static void midi_event(track_t *t) {
    if (song[t->pos] & 0x80) t->status = song[t->pos++];
    uint8_t st = t->status;
    int ch = st & 15;
    const uint8_t *d = song + t->pos;
    switch (st >> 4) {
    case 0x8: t->pos += 2; if (ch != 9) note_off(ch, d[0] & 127); break;
    case 0x9:
        t->pos += 2;
        if (ch == 9) { if (d[1]) drum_hit(d[0] & 127); }
        else if (d[1]) note_on(ch, d[0] & 127, d[1] & 127);
        else note_off(ch, d[0] & 127);
        break;
    case 0xa: t->pos += 2; break;
    case 0xb:
        t->pos += 2;
        if (d[0] == 7) ch_vol[ch] = d[1] & 127;
        else if (d[0] == 120 || d[0] == 123) channel_off(ch);
        break;
    case 0xc: case 0xd: t->pos += 1; break;
    case 0xe: t->pos += 2; ch_bend[ch] = (uint8_t)(((d[1] & 127) << 7 | (d[0] & 127)) >> 6); break;
    case 0xf:
        if (st == 0xff) {
            uint8_t type = song[t->pos++];
            int len = (int)read_var(&t->pos, t->end);
            if (type == 0x51 && len == 3 && t->pos + 3 <= t->end)
                us_per_qn = (double)(song[t->pos] << 16 | song[t->pos + 1] << 8 | song[t->pos + 2]);
            if (type == 0x2f) t->done = 1;
            t->pos += len;
        } else if (st == 0xf0 || st == 0xf7) {
            int len = (int)read_var(&t->pos, t->end);
            t->pos += len;
        } else t->done = 1;
        break;
    default: t->done = 1; break;        /* data byte without a status: give up on the track */
    }
    if (t->pos >= t->end) t->done = 1;
    if (!t->done) t->next += read_var(&t->pos, t->end);
}

static void song_advance(void) {
    int guard = 0;
    if (song_fmt == FMT_MUS) {
        tick_acc += MUS_TICK_HZ / C64_FRAME_HZ;
        while (tick_acc >= 1.0 && song_on) {
            if (delay) { delay--; tick_acc -= 1.0; continue; }
            if (!mus_step() || ++guard > 2000) { song_on = 0; nnotes = 0; }
        }
    } else if (song_fmt == FMT_MIDI) {
        midi_ticks += 1e6 / C64_FRAME_HZ / us_per_qn * division;
        for (;;) {
            track_t *t = NULL;
            for (int i = 0; i < ntrk; i++)
                if (!trk[i].done && (!t || trk[i].next < t->next)) t = &trk[i];
            if (!t) {                                   /* every track has ended */
                nnotes = 0;
                if (song_loop) midi_rewind(); else song_on = 0;
                break;
            }
            if ((double)t->next > midi_ticks || ++guard > 5000) break;
            midi_event(t);
        }
    }
}

static unsigned bent_freq(const note_t *n) {
    float f = note_freq[n->note];
    int bend = ch_bend[n->ch];
    if (bend != 128) f *= powf(2.0f, (bend - 128) / 128.0f * 2.0f / 12.0f);
    return f > 65535.0f ? 65535u : (unsigned)f;
}

static void put_voice(uint8_t *r, unsigned freq, unsigned pw, int ctrl, int ad, int sr) {
    r[0] = freq & 0xff; r[1] = (uint8_t)(freq >> 8);
    r[2] = pw & 0xff;   r[3] = (uint8_t)(pw >> 8 & 15);
    r[4] = (uint8_t)ctrl; r[5] = (uint8_t)ad; r[6] = (uint8_t)sr;
}

/* Melodic voice: keep the gate up across note changes (legato) but drop it
 * for one frame when a freshly struck note takes over, so it gets an attack. */
static void melodic(uint8_t *r, voice_t *v, const note_t *n, unsigned pw, int wave, int ad, int sr) {
    if (!n) {
        r[4] = (uint8_t)wave;       /* gate off, release */
        v->gate = 0;
        v->key = -1;
        return;
    }
    int key = n->ch << 8 | n->note;
    int fresh = (key != v->key || n->born != v->born) && n->born + 1 >= frame_ctr;
    int gate = !(fresh && v->gate);
    v->key = key;
    v->born = n->born;
    v->gate = gate;
    int sustain = (sr >> 4) * mus_vol / 127;
    put_voice(r, bent_freq(n), pw, wave | gate, ad, sustain << 4 | (sr & 15));
}

static void music_frame(uint8_t *sid) {
    if (!tables_ready) init_tables();
    frame_ctr++;

    if (song_on && !song_paused) song_advance();
    int playing = song_on && !song_paused && mus_vol > 0;

    /* Pick lead (highest) and bass (lowest); the rest become the arpeggio. */
    const note_t *lead = NULL, *bass = NULL;
    const note_t *rest[MAX_NOTES];
    int nrest = 0;
    if (playing) {
        const note_t *aud[MAX_NOTES];
        int na = 0;
        for (int i = 0; i < nnotes; i++)
            if (notes[i].vel * ch_vol[notes[i].ch] / 127 >= MIN_LEVEL) aud[na++] = &notes[i];
        for (int i = 0; i < na; i++) {
            if (!lead || aud[i]->note > lead->note) lead = aud[i];
            if (!bass || aud[i]->note < bass->note) bass = aud[i];
        }
        if (bass == lead) bass = NULL;
        for (int i = 0; i < na; i++)
            if (aud[i] != lead && aud[i] != bass && aud[i]->note != lead->note &&
                !(bass && aud[i]->note == bass->note)) rest[nrest++] = aud[i];
    }

    unsigned lfo = frame_ctr & 127;                     /* slow pulse-width sweep */
    unsigned pw = 0x600 + (lfo < 64 ? lfo : 127 - lfo) * 24;
    melodic(sid + 0, &voice[0], lead, pw, 0x40, 0x09, 0xa7);
    melodic(sid + 7, &voice[1], bass, 0x800, 0x20, 0x08, 0xb6);

    /* Hats and cymbals only get the voice when no chord needs it. */
    if (drum_kind >= 3 && nrest) drum_kind = 0;

    uint8_t *r3 = sid + 14;
    if (playing && drum_kind) {
        static const struct { int frames; unsigned freq[6]; int wave[6]; int ad; } drums[5] = {
            {0, {0}, {0}, 0},
            {4, {0x0c00, 0x0700, 0x0400, 0x0280}, {0x81, 0x41, 0x11, 0x11}, 0x06},              /* kick  */
            {5, {0x5000, 0x2800, 0x3800, 0x3000, 0x2800}, {0x81, 0x41, 0x81, 0x81, 0x81}, 0x08}, /* snare */
            {2, {0xf000, 0xf000}, {0x81, 0x81}, 0x52},                                          /* hat: slow attack keeps it soft */
            {5, {0xc000, 0xb000, 0xa000, 0x9000, 0x8000}, {0x81, 0x81, 0x81, 0x81, 0x81}, 0x48},
        };
        int k = drum_kind;
        if (drum_age < drums[k].frames) {
            int gate = drum_age < 2;
            put_voice(r3, drums[k].freq[drum_age], 0x800, (drums[k].wave[drum_age] & 0xfe) | gate,
                      drums[k].ad, drums[k].ad & 15);
            drum_age++;
        } else {
            r3[4] = 0x80;
            drum_kind = 0;
        }
        voice[2].gate = 0;
    } else if (playing && nrest) {
        const note_t *n = rest[frame_ctr % (unsigned)nrest];
        int sustain = 8 * mus_vol / 127;
        put_voice(r3, bent_freq(n), 0x300, 0x41, 0x0a, sustain << 4 | 6);
        voice[2].gate = 1;
    } else {
        r3[4] = 0x40;
        voice[2].gate = 0;
        drum_kind = 0;
    }

    sid[21] = sid[22] = sid[23] = 0;                    /* no filter */
}

void audio_frame(uint8_t *sid, uint8_t *samples, int nsamples) {
    audio_lock();
    music_frame(sid);
    mix_samples(samples, nsamples);
    audio_unlock();
}
