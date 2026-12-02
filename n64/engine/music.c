// Stream the original room music pre-rendered from XMIDI. No score data here.
#include "stage_paths.h"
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
    int period;
    bool loop, event;
    uint64_t next_event, fade_end;
} slot_t;

static uint8_t *data;
static int room_count, track_count, last_room = -1, current = -1;
static slot_t slots[2];
static uint64_t rendered, energy;
static uint32_t peak, clipped, pump_worst, underruns;
static uint32_t cached_buffers,audited_samples,cache_mismatches,cache_audit_left;
static int16_t *capture;
static uint32_t capture_limit, capture_frames;
static uint64_t capture_start;
static bool running, io_hold, priming;
static int output_rate, output_buffer;
static music_pcm_sink_t pcm_sink;
void music_set_pcm_sink(music_pcm_sink_t sink) { pcm_sink=sink; }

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
    audio_init(32000, AUDIO_INIT_LATENCY_MS(240));
    output_rate=audio_get_frequency();
    priming=true;
    mixer_init(16);
    // Reserve 3 dB for coincident voices, preserving authored relative levels.
    mixer_set_vol(.7071f);
    output_buffer=audio_get_buffer_length();
    cache_audit_left=2u*(uint32_t)audio_get_num_buffers();
    for (int ch = 0; ch < 2; ++ch) mixer_ch_set_limits(ch, 16, 48000, 0);
    wav64_init_compression(2);
    running = true;
    debugf("MR64 music tracks=%d rate=%d buffer=%d\n", track_count,
           output_rate, audio_get_buffer_length());
    return true;
}

static int loop_track(void *ctx) {
    slot_t *slot = ctx;
    if (!slot->open || !slot->loop) { slot->event = false; return 0; }
    if (slot->fade_end && slot->next_event >= slot->fade_end) { slot->event = false; return 0; }
    const int ch = (int)(slot - slots);
    // Restart a finite waveform on an exact mixer event. This avoids the
    // pinned ULC decoder's saturated samples during automatic loop overread.
    wav64_play(&slot->wave, ch);
    if (slot->fade_end)
        mixer_ch_set_vol_ramp(ch, 0, 0, (int)(slot->fade_end - slot->next_event));
    slot->next_event += (uint32_t)slot->period;
    return slot->period;
}

static void close_slot(int ch) {
    if (!slots[ch].open) return;
    if (slots[ch].event) mixer_remove_event(loop_track, &slots[ch]);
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
        if (!(u16(cue + 2) & 1)) slots[current].loop = false;
        mixer_ch_set_vol_ramp(current, 0, 0, output_rate / 2);
        slots[current].fade_end = rendered + output_rate / 2;
        slots[current].close_at = (uint32_t)get_ticks_us() + 600000;
    }
    current = -1;
    if (track == -2) { debugf("MR64 music room=%d stop\n", room); return; }
    close_slot(next);
    char path[40];
    snprintf(path, sizeof path, "%smusic/m%02d.wav64",stage_rom_root(), track);
    wav64_open(&slots[next].wave, path);
    slots[next].open = true; slots[next].track = track;
    wav64_set_loop(&slots[next].wave, false);
    slots[next].loop = true;
    const int step = (int)(slots[next].wave.wave.frequency / output_rate * 4096);
    slots[next].period = (int)(((int64_t)slots[next].wave.wave.len * 4096 + step - 1) / step);
    wav64_play(&slots[next].wave, next);
    mixer_add_event(slots[next].period, loop_track, &slots[next]);
    slots[next].next_event = rendered + (uint32_t)slots[next].period;
    slots[next].event = true;
    mixer_ch_set_vol(next, 0, 0);
    const float volume = f32(cue + 4);
    mixer_ch_set_vol_ramp(next, volume, volume, output_rate * 5 / 2);
    current = next;
    const uint8_t *meta = data + 16 + 8 * room_count + 24 * track;
    debugf("MR64 music room=%d track=%d name=%.16s volume=%.4f\n", room, track, meta, volume);
}

void music_capture(int16_t *samples, uint32_t frames) {
    music_capture_at(samples, frames, rendered);
}

uint64_t music_frames(void) { return rendered; }

void music_io_hold(bool hold) {
    if (!running || hold==io_hold) return;
    io_hold=hold;
    // Push and callback audio use different ring cursors in the pinned driver.
    // Drain/close AI during blocking SI work, preserving mixer state and its
    // cached output rate. Reinitialize a clean push ring before resuming.
    if (hold) audio_close();
    else {
        audio_init(32000,AUDIO_INIT_LATENCY_MS(240));
        audio_set_buffer_granularity(output_buffer);
        cache_audit_left=2u*(uint32_t)audio_get_num_buffers();
        assertf(audio_get_frequency()==output_rate,"audio rate changed after Pak I/O");
        priming=true;
        music_pump();
    }
    debugf("MR64 audio io_hold=%d rendered=%llu\n",hold,(unsigned long long)rendered);
}

void music_capture_at(int16_t *samples, uint32_t frames, uint64_t start_frame) {
    capture = samples; capture_limit = frames; capture_frames = 0;
    capture_start = start_frame;
}

void music_pump(void) {
    if (!running || io_hold) return;
    if (rendered && !priming && audio_get_queued_buffers() == 0) {
        ++underruns;
        debugf("MR64 audio starvation frame=%llu\n",(unsigned long long)rendered);
    }
    const uint32_t now = (uint32_t)get_ticks_us();
    for (int ch = 0; ch < 2; ++ch)
        if (slots[ch].open && slots[ch].close_at && (int32_t)(now - slots[ch].close_at) >= 0)
            close_slot(ch);
    while (audio_can_write()) {
        const uint32_t start = (uint32_t)get_ticks_us();
        int16_t *pcm = audio_write_begin();
        const int frames = audio_get_buffer_length();
        mixer_poll(pcm, frames);
        // The mixer has completed its RSP writes. Read diagnostics and retained
        // captures through a freshly invalidated cached alias; AI still receives
        // the original, unchanged uncached buffer.
        const int16_t *samples=CachedAddr(pcm);
        const uintptr_t first=(uintptr_t)samples&~(uintptr_t)15;
        const size_t bytes=(((uintptr_t)samples+4u*(unsigned)frames-first)+15)&~(size_t)15;
        data_cache_hit_invalidate((void *)first,bytes);
        ++cached_buffers;
        uint64_t block_energy=0;
        // Reuse each square for RMS and peak detection. Only buffers that
        // reach the clipping threshold need a second pass for clip locations.
        uint32_t largest_square=0;
        int peak_value=0;
        for (int i=0;i<2*frames;++i) {
            const int value=samples[i];
            const uint32_t square=(uint32_t)(value*value);
            block_energy+=square;
            if (square>largest_square) {
                largest_square=square;
                peak_value=value;
            }
        }
        const uint32_t block_peak=(uint32_t)abs(peak_value);
        if (block_peak>peak) peak=block_peak;
        if (block_peak>=32767) {
            for (int i=0;i<2*frames;++i) {
                const int value=samples[i];
                if (abs(value)<32767) continue;
                if (clipped<4)
                    debugf("MR64 audio clip frame=%llu channel=%d value=%ld track=%d\n",
                           (unsigned long long)(rendered+i/2),i&1,(long)value,
                           current>=0 ? slots[current].track : -1);
                ++clipped;
            }
        }
        energy+=block_energy;
        // Compare the bounded startup window, including AI-buffer reuse.
        if (cache_audit_left) {
            for (int i=0;i<2*frames;++i) cache_mismatches+=samples[i]!=pcm[i];
            audited_samples+=2u*(uint32_t)frames;--cache_audit_left;
            assertf(!cache_mismatches,"audio: cached PCM disagrees with AI buffer");
        }
        if (capture && capture_frames < capture_limit && rendered + frames > capture_start) {
            const uint32_t skip = rendered < capture_start ? (uint32_t)(capture_start - rendered) : 0;
            uint32_t n = capture_limit - capture_frames;
            if (n > (uint32_t)frames - skip) n = (uint32_t)frames - skip;
            memcpy(capture + 2 * capture_frames, samples + 2 * skip, 4 * n);
            capture_frames += n;
        }
        if (pcm_sink) pcm_sink(samples,(uint32_t)frames,rendered,output_rate);
        rendered += (uint32_t)frames;
        audio_write_end();
        priming=false;
        const uint32_t elapsed = (uint32_t)get_ticks_us() - start;
        if (elapsed > pump_worst) pump_worst = elapsed;
    }
}

void music_report(void) {
    debugf("MR64 audio cached_buffers=%lu audited_samples=%lu mismatches=%lu\n",(unsigned long)cached_buffers,
           (unsigned long)audited_samples,(unsigned long)cache_mismatches);
    debugf("MR64 audio frames=%llu peak=%lu clipped=%lu rms=%.4f pump_worst_us=%lu underruns=%lu\n",
           (unsigned long long)rendered, (unsigned long)peak, (unsigned long)clipped,
           rendered ? sqrt((double)energy / (2 * rendered)) : 0, (unsigned long)pump_worst,
           (unsigned long)underruns);
}

void music_dump_capture(void) {
    const int rate = output_rate;
    music_reset();
    running = false;
    audio_close();
    music_dump_pcm(capture,capture_frames,rate);
}

void music_dump_pcm(const int16_t *samples,uint32_t frames,int rate) {
    debugf("MR64PCM BEGIN %d 2 %lu\n", rate, (unsigned long)frames);
    static const char hex[] = "0123456789abcdef";
#ifdef MR64_SHORT_FRAME_ROWS
    // Leave room for the message prefix in Android's 250-byte ISViewer buffer.
    enum { SAMPLES_PER_LINE = 48 };
#else
    enum { SAMPLES_PER_LINE = 256 };
#endif
    char line[4*SAMPLES_PER_LINE+1];
    for (uint32_t i = 0; i < frames * 2; i += SAMPLES_PER_LINE) {
        uint32_t n = frames * 2 - i;
        if (n > SAMPLES_PER_LINE) n = SAMPLES_PER_LINE;
        for (uint32_t j = 0; j < n; ++j) {
            const uint16_t v = (uint16_t)samples[i+j];
            for (int k = 0; k < 4; ++k) line[4*j+k] = hex[v >> (12-4*k) & 15];
        }
        line[4*n] = 0;
        debugf("MR64PCM DATA %s\n", line);
    }
    debugf("MR64PCM END\n");
}

#ifdef MR64_ASSEMBLED
void music_stage_close(void) {
    music_reset();
    running=false;
    mixer_close();
    audio_close();
    free(data); data=NULL;
}
#endif
