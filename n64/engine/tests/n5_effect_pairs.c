// Synthetic comparison through the actual RSP mixer. No AI/listening claim.
#include <libdragon.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include "../harness.h"

static unsigned read_u16(const uint8_t *p) {
    return (unsigned)p[0] << 8 | p[1];
}

static void require(bool good, const char *why) {
    if (!good) harness_done(why);
}

int main(void) {
    harness_init("effect-stream-equivalence");
    timer_init();
    require(dfs_init(DFS_DEFAULT_LOCATION) == 0, "fail filesystem init");
    audio_init(32000, AUDIO_INIT_LATENCY_MS(240));
    mixer_init(2);
    for (int ch = 0; ch < 2; ++ch) mixer_ch_set_limits(ch, 16, 48000, 0);
    require(dfs_rom_size("pairs.bin") > 0, "fail missing pair fixture");
    int size = 0;
    uint8_t *pairs = asset_load("rom:/pairs.bin", &size);
    require(pairs && size >= 12 && !memcmp(pairs, "MR64EQ01", 8), "fail pair header");
    const unsigned count = read_u16(pairs + 8);
    require(count > 0 && count <= 1024 && size == 12 + 2 * (int)count, "fail pair count");
    enum { FRAMES = 512 };
    int16_t *out = malloc_uncached(FRAMES * 4);
    require(out != NULL, "fail sample allocation");
    uint64_t compared = 0, nonzero = 0;
    unsigned cases = 0;
    const float pitches[] = {1, .75f, 1.5f, 1};
    for (unsigned s = 0; s < count; ++s) {
        const unsigned id = read_u16(pairs + 12 + 2 * s);
        char name[64];
        wav64_t waves[2];
        snprintf(name, sizeof name, "rom:/reference/s%03u.wav64", id);
        wav64_open(&waves[0], name);
        snprintf(name, sizeof name, "rom:/effects/s%03u.wav64", id);
        wav64_open(&waves[1], name);
        require(waves[0].wave.len == waves[1].wave.len &&
                waves[0].wave.frequency == waves[1].wave.frequency &&
                waves[0].wave.channels == 1 && waves[1].wave.channels == 1,
                "fail waveform metadata");
        for (unsigned mode = 0; mode < 4; ++mode) {
            const float frequency = waves[0].wave.frequency * pitches[mode];
            int start = 0;
            double seek_time = -1;
            for (int ch = 0; ch < 2; ++ch) {
                mixer_ch_stop(ch);
                wav64_set_loop(&waves[ch], false);
                wav64_play(&waves[ch], ch);
                mixer_ch_set_freq(ch, frequency);
                mixer_ch_set_vol(ch, ch == 0 ? .25f : 0, ch == 1 ? .25f : 0);
                if (mode == 3) {
                    // Compressed audio only permits codec-defined seek points.
                    double actual = wav64_seek(&waves[ch], ch,
                        (double)waves[ch].wave.len / 2 / waves[ch].wave.frequency);
                    require(ch == 0 || actual == seek_time, "fail seek position mismatch");
                    seek_time = actual;
                    start = (int)llround(actual * waves[ch].wave.frequency);
                }
            }
            // Cast before multiplication: long effects overflow 32-bit products.
            const uint32_t frames = (uint32_t)ceil((double)(waves[0].wave.len - start) *
                audio_get_frequency() / frequency) + 2 * FRAMES;
            uint32_t different = 0, active = 0;
            for (uint32_t pos = 0; pos < frames; pos += FRAMES) {
                const int16_t *pcm = CachedAddr(out);
                // Retire the previous inspection before the RSP writes again.
                data_cache_hit_invalidate((void *)pcm, FRAMES * 4);
                mixer_poll(out, FRAMES);
                data_cache_hit_invalidate((void *)pcm, FRAMES * 4);
                for (int i = 0; i < FRAMES; ++i) {
                    different += pcm[2 * i] != pcm[2 * i + 1];
                    active += pcm[2 * i] != 0;
                }
                compared += FRAMES;
            }
            nonzero += active;
            ++cases;
            debugf("MR64 effect_pair id=%u mode=%u frames=%lu differences=%lu nonzero=%lu\n",
                id, mode, (unsigned long)frames, (unsigned long)different, (unsigned long)active);
            require(different == 0, "fail streamed PCM mismatch");
        }
        mixer_ch_stop(0);
        mixer_ch_stop(1);
        wav64_close(&waves[0]);
        wav64_close(&waves[1]);
    }
    require(cases == 4 * count && nonzero > 1000, "fail empty equivalence proof");
    debugf("MR64 effect_pairs count=%u cases=%u compared_frames=%llu nonzero=%llu rate=%d\n",
        count, cases, (unsigned long long)compared, (unsigned long long)nonzero,
        audio_get_frequency());
    audio_close();
    harness_done("ok effect stream equivalence");
}
