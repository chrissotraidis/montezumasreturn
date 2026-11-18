// Offline XMIDI event renderer. TinySoundFont is an external MIT dependency,
// supplied from the same pinned toolkit and bank as the native reference.
// Input: MR64MI01 (big-endian event count, length ticks, tick/message pairs).
// Output: 24 kHz mono PCM WAV; loop mode exports the second full cycle so
// release tails cross the loop boundary. No game code or data is embedded.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define TSF_IMPLEMENTATION
#include "tsf.h"

enum { RATE = 24000, TICK_SAMPLES = RATE / 120 };
typedef struct { uint32_t tick, message; } event_t;
static double energy;
static float peak;
static uint64_t clipped, written;

static uint32_t be32(const unsigned char *p) {
    return (uint32_t)p[0]<<24 | (uint32_t)p[1]<<16 | (uint32_t)p[2]<<8 | p[3];
}
static void le16(FILE *f, uint16_t v) { fputc(v & 255, f); fputc(v >> 8, f); }
static void le32(FILE *f, uint32_t v) { le16(f, (uint16_t)v); le16(f, (uint16_t)(v >> 16)); }

static void reset(tsf *synth) {
    for (int ch = 0; ch < 16; ++ch) {
        tsf_channel_midi_control(synth, ch, 120, 0);
        tsf_channel_midi_control(synth, ch, 123, 0);
        tsf_channel_midi_control(synth, ch, 121, 0);
        tsf_channel_set_pitchwheel(synth, ch, 8192);
    }
}

static void message(tsf *synth, uint32_t msg) {
    if (msg == UINT32_MAX) { reset(synth); return; }
    const int kind = msg & 240, channel = msg & 15;
    const int a = (msg >> 8) & 127, b = (msg >> 16) & 127;
    switch (kind) {
    case 128: tsf_channel_note_off(synth, channel, a); break;
    case 144:
        if (b) tsf_channel_note_on(synth, channel, a, b / 127.f);
        else tsf_channel_note_off(synth, channel, a);
        break;
    case 176: tsf_channel_midi_control(synth, channel, a, b); break;
    case 192: tsf_channel_set_presetnumber(synth, channel, a, channel == 9); break;
    case 224: tsf_channel_set_pitchwheel(synth, channel, a | b << 7); break;
    }
}

static int render(tsf *synth, FILE *out, uint32_t samples) {
    while (samples) {
        float pcm[1024];
        const int n = samples > 1024 ? 1024 : (int)samples;
        tsf_render_float(synth, pcm, n, 0);
        if (out) for (int i = 0; i < n; ++i) {
            const float v = pcm[i];
            peak = fmaxf(peak, fabsf(v)); energy += v * v; ++written;
            clipped += fabsf(v) >= 1;
            const int16_t sample = (int16_t)(fmaxf(-1, fminf(1, v)) * 32767);
            le16(out, (uint16_t)sample);
        }
        samples -= (uint32_t)n;
    }
    return !out || !ferror(out);
}

int main(int argc, char **argv) {
    if (argc != 5 && argc != 6) {
        fprintf(stderr, "Usage: render_midi <events.bin> <bank.sf2> <out.wav> <loop:0|1> [gain_db=-12]\n");
        return 1;
    }
    const int looping = atoi(argv[4]);
    const float gain_db = argc == 6 ? strtof(argv[5], NULL) : -12;
    if (!isfinite(gain_db) || gain_db < -96 || gain_db > 12) return 1;
    FILE *input = fopen(argv[1], "rb");
    unsigned char header[16];
    if (!input || fread(header, 1, 16, input) != 16 || memcmp(header, "MR64MI01", 8)) return 2;
    const uint32_t count = be32(header + 8), length = be32(header + 12);
    if (!count || count > 256000 || !length || length > 120 * 60 * 60) return 2;
    event_t *events = calloc(count, sizeof *events);
    if (!events) return 2;
    for (uint32_t i = 0; i < count; ++i) {
        unsigned char data[8];
        if (fread(data, 1, 8, input) != 8) return 2;
        events[i] = (event_t){be32(data), be32(data + 4)};
        if (events[i].tick > length || (i && events[i].tick < events[i-1].tick)) return 2;
    }
    if (fgetc(input) != EOF) return 2;
    fclose(input);
    tsf *synth = tsf_load_filename(argv[2]);
    if (!synth) return 3;
    tsf_set_output(synth, TSF_MONO, RATE, gain_db);
    tsf_channel_set_bank_preset(synth, 9, 128, 0);
    FILE *output = fopen(argv[3], "wb");
    if (!output) return 4;
    const uint32_t tail = looping ? 0 : RATE * 2;
    const uint32_t samples = length * TICK_SAMPLES + tail;
    fwrite("RIFF", 1, 4, output); le32(output, 36 + samples * 2);
    fwrite("WAVEfmt ", 1, 8, output); le32(output, 16);
    le16(output, 1); le16(output, 1); le32(output, RATE);
    le32(output, RATE * 2); le16(output, 2); le16(output, 16);
    fwrite("data", 1, 4, output); le32(output, samples * 2);
    for (int cycle = 0; cycle < (looping ? 2 : 1); ++cycle) {
        uint32_t cursor = 0;
        FILE *sink = looping && !cycle ? NULL : output;
        for (uint32_t i = 0; i < count; ++i) {
            const uint32_t until = events[i].tick * TICK_SAMPLES;
            if (!render(synth, sink, until - cursor)) return 4;
            message(synth, events[i].message);
            cursor = until;
        }
        if (!render(synth, sink, length * TICK_SAMPLES - cursor)) return 4;
    }
    if (tail && !render(synth, output, tail)) return 4;
    int failed = ferror(output);
    if (fclose(output)) failed = 1;
    printf("samples=%llu peak=%.9g rms=%.9g clipped=%llu gain_db=%.3f\n",
           (unsigned long long)written, peak, sqrt(energy / written),
           (unsigned long long)clipped, gain_db);
    tsf_close(synth); free(events);
    return failed ? 4 : 0;
}
