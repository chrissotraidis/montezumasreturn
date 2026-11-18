// Stream the original room music pre-rendered from XMIDI. No score data here.
#include "music.h"
#include <libdragon.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    wav64_t wave;
    bool open;
    int track;
    uint32_t close_at;
} slot_t;

static uint8_t *data;
static int room_count, track_count, last_room = -1, current = -1;
static slot_t slots[2];
static uint64_t rendered, energy;
static uint32_t peak, clipped, pump_worst, underruns;
static int16_t *capture;
static uint32_t capture_limit, capture_frames;
static bool running;

static uint16_t u16(const uint8_t *p) { return (uint16_t)(p[0] << 8 | p[1]); }
static float f32(const uint8_t *p) {
    uint32_t bits = (uint32_t)p[0]<<24 | (uint32_t)p[1]<<16 | (uint32_t)p[2]<<8 | p[3];
    float value; memcpy(&value, &bits, 4); return value;
}

bool music_init(const char *path, int rooms) {
    int size;
    data = asset_load(path, &size);
    if (!data || size < 16 || memcmp(data, "MR64MU01", 8)) return false;
    room_count = u16(data + 8); track_count = u16(data + 10);
    if (rooms != room_count || size != 16 + 8 * room_count + 24 * track_count) return false;
    for (int i = 0; i < rooms; ++i) {
        const int id = (int16_t)u16(data + 16 + 8 * i);
        const float volume = f32(data + 20 + 8 * i);
        if (id < -2 || id >= track_count || !isfinite(volume) || volume < 0 || volume > 1) return false;
    }
    audio_init(32000, 6);
    mixer_init(16);
    wav64_init_compression(2);
    running = true;
    debugf("MR64 music tracks=%d rate=%d buffer=%d\n", track_count,
           audio_get_frequency(), audio_get_buffer_length());
    return true;
}

static void close_slot(int ch) {
    if (!slots[ch].open) return;
    mixer_ch_stop(ch);
    wav64_close(&slots[ch].wave);
    memset(&slots[ch], 0, sizeof slots[ch]);
}

void music_reset(void) {
    for (int ch = 0; ch < 2; ++ch) close_slot(ch);
    current = -1; last_room = -1;
}

void music_room(int room) {
    if (!data || room < 0 || room >= room_count || room == last_room) return;
    last_room = room;
    const uint8_t *cue = data + 16 + 8 * room;
    const int track = (int16_t)u16(cue);
    if (track == -1 || (current >= 0 && slots[current].track == track)) return;
    const int next = current == 0 ? 1 : 0;
    if (current >= 0) {
        // Native SOUND ! keeps looping during the old song's fade; a bare
        // SOUND disables the old loop before requesting the same fade-out.
        if (!(u16(cue + 2) & 1)) wav64_set_loop(&slots[current].wave, false);
        mixer_ch_set_vol_ramp(current, 0, 0, audio_get_frequency() / 2);
        slots[current].close_at = (uint32_t)get_ticks_us() + 600000;
    }
    current = -1;
    if (track == -2) { debugf("MR64 music room=%d stop\n", room); return; }
    close_slot(next);
    char path[40];
    snprintf(path, sizeof path, "rom:/music/m%02d.wav64", track);
    wav64_open(&slots[next].wave, path);
    slots[next].open = true; slots[next].track = track;
    wav64_play(&slots[next].wave, next);
    mixer_ch_set_vol(next, 0, 0);
    const float volume = f32(cue + 4);
    mixer_ch_set_vol_ramp(next, volume, volume, audio_get_frequency() * 5 / 2);
    current = next;
    const uint8_t *meta = data + 16 + 8 * room_count + 24 * track;
    debugf("MR64 music room=%d track=%d name=%.16s volume=%.4f\n", room, track, meta, volume);
}

void music_capture(int16_t *samples, uint32_t frames) {
    capture = samples; capture_limit = frames; capture_frames = 0;
}

void music_pump(void) {
    if (!running) return;
    if (rendered && audio_get_queued_buffers() == 0) ++underruns;
    const uint32_t now = (uint32_t)get_ticks_us();
    for (int ch = 0; ch < 2; ++ch)
        if (slots[ch].open && slots[ch].close_at && (int32_t)(now - slots[ch].close_at) >= 0)
            close_slot(ch);
    while (audio_can_write()) {
        const uint32_t start = (uint32_t)get_ticks_us();
        int16_t *pcm = audio_write_begin();
        const int frames = audio_get_buffer_length();
        mixer_poll(pcm, frames);
        for (int i = 0; i < 2 * frames; ++i) {
            const int32_t value = pcm[i];
            const uint32_t magnitude = (uint32_t)abs(value);
            if (magnitude > peak) peak = magnitude;
            if (magnitude >= 32767 && clipped < 4)
                debugf("MR64 audio clip frame=%llu channel=%d value=%ld track=%d\n",
                       (unsigned long long)(rendered + i / 2), i & 1, (long)value,
                       current >= 0 ? slots[current].track : -1);
            clipped += magnitude >= 32767;
            energy += (uint64_t)(value * value);
        }
        if (capture && capture_frames < capture_limit) {
            uint32_t n = capture_limit - capture_frames;
            if (n > (uint32_t)frames) n = (uint32_t)frames;
            memcpy(capture + 2 * capture_frames, pcm, 4 * n);
            capture_frames += n;
        }
        rendered += (uint32_t)frames;
        audio_write_end();
        const uint32_t elapsed = (uint32_t)get_ticks_us() - start;
        if (elapsed > pump_worst) pump_worst = elapsed;
    }
}

void music_report(void) {
    debugf("MR64 audio frames=%llu peak=%lu clipped=%lu rms=%.4f pump_worst_us=%lu underruns=%lu\n",
           (unsigned long long)rendered, (unsigned long)peak, (unsigned long)clipped,
           rendered ? sqrt((double)energy / (2 * rendered)) : 0, (unsigned long)pump_worst,
           (unsigned long)underruns);
}

void music_dump_capture(void) {
    const int rate = audio_get_frequency();
    music_reset();
    running = false;
    audio_close();
    debugf("MR64PCM BEGIN %d 2 %lu\n", rate, (unsigned long)capture_frames);
    static const char hex[] = "0123456789abcdef";
    char line[1025];
    for (uint32_t i = 0; i < capture_frames * 2; i += 256) {
        uint32_t n = capture_frames * 2 - i;
        if (n > 256) n = 256;
        for (uint32_t j = 0; j < n; ++j) {
            const uint16_t v = (uint16_t)capture[i+j];
            for (int k = 0; k < 4; ++k) line[4*j+k] = hex[v >> (12-4*k) & 15];
        }
        line[4*n] = 0;
        debugf("MR64PCM DATA %s\n", line);
    }
    debugf("MR64PCM END\n");
}
