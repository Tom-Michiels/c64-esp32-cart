/* Audio engine: Doom music -> SID registers, Doom effects -> 4-bit samples.
 * Portable C. The Doom-facing glue is in dg_sound.c. */
#ifndef AUDIO_H
#define AUDIO_H

#include <stdint.h>

/* Called by the link once per C64 frame (50 Hz): fill the 24 SID registers
 * and nsamples sample bytes for $d418. */
void audio_frame(uint8_t *sid, uint8_t *samples, int nsamples);

/* Music (MUS data as found in the WAD). */
void audio_music_play(const uint8_t *mus, int len, int looping);
void audio_music_stop(void);
void audio_music_pause(int paused);
void audio_music_volume(int vol);           /* 0..127 */
int  audio_music_playing(void);

/* Effects: unsigned 8-bit PCM. */
#define AUDIO_SFX_CHANNELS 8
void audio_sfx_start(int channel, const uint8_t *pcm, int len, int rate, int vol);  /* vol 0..127 */
void audio_sfx_stop(int channel);
void audio_sfx_volume(int channel, int vol);
int  audio_sfx_playing(int channel);

void audio_lock(void);
void audio_unlock(void);

#endif
