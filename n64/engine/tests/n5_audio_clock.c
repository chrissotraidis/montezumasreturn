// Measure a continuously fed AI queue against the guest timer without decoding video.
#include "../harness.h"
#include <string.h>

int main(void) {
    harness_init("ending audio clock control");
    display_init(RESOLUTION_320x240, DEPTH_16_BPP, 2, GAMMA_NONE, FILTERS_RESAMPLE);
    audio_init(32000, AUDIO_DEFAULT_LATENCY);
    const int rate = audio_get_frequency();
    const int length = audio_get_buffer_length();
    // Round up to whole buffers. Measure the exact submitted count below.
    const int buffers = (20 * rate + length - 1) / length;
    const uint64_t started = get_ticks_us();
    const uint64_t deadline = started + 30000000;
    unsigned gaps = 0;
    for (int i = 0; i < buffers; ++i) {
        while (!audio_can_write()) {
            if (get_ticks_us() > deadline) harness_done("fail audio clock stalled");
            wait_ticks(TICKS_FROM_US(250));
        }
        if (i && !audio_get_queued_buffers()) ++gaps;
        int16_t *pcm = audio_write_begin();
        memset(pcm, 0, length * 2 * sizeof(*pcm));
        audio_write_end();
    }
    while (audio_get_queued_buffers()) {
        if (get_ticks_us() > deadline) harness_done("fail audio clock drain");
        wait_ticks(TICKS_FROM_US(250));
    }
    const uint64_t elapsed = get_ticks_us() - started;
    debugf("MR64 AI clock rate=%d length=%d buffers=%d samples=%d elapsed_us=%llu gaps=%u\n",
           rate, length, buffers, length * buffers, (unsigned long long)elapsed, gaps);
    harness_done(gaps ? "fail interrupted audio clock control" : "ok completed audio clock control");
}
