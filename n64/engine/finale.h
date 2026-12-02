// Feed AI on its own clock between the movie's 15 Hz picture presentations.
#pragma once
#include <libdragon.h>

static inline void finale_play(void (*picture)(void *, int, float, fmv_control_t *)) {
    // The picture callback already paces against audible samples. The SDK's
    // skip controller uses the mixer cursor, which includes queued audio.
    fmv_play("rom:/ending/FINAL.h264", &(fmv_parms_t){
        .disable_frame_skipping = true,
        .osd_callback = picture,
    });
}

static inline bool finale_sync_audio(fmv_control_t *ctrl,float seconds,float *position) {
    const uint64_t deadline=get_ticks_us()+2000000;
    while (ctrl->audio && mixer_ch_playing(0)) {
        *position=mixer_ch_get_pos(0)/ctrl->audio->wave.frequency;
        while (audio_can_write() && mixer_ch_playing(0)) {
            int16_t *pcm=audio_write_begin();
            *position=mixer_ch_get_pos(0)/ctrl->audio->wave.frequency;
            mixer_poll(pcm,audio_get_buffer_length());
            audio_write_end();
        }
        if (!mixer_ch_playing(0)) break;
        *position=mixer_ch_get_pos(0)/ctrl->audio->wave.frequency;
        const float queued=(float)(audio_get_queued_buffers()*audio_get_buffer_length())/audio_get_frequency();
        if (*position-queued+.016f>=seconds) break;
        if (get_ticks_us()>deadline) return false;
        wait_ticks(TICKS_FROM_US(500));
    }
    return true;
}

// Let AI consume every soundtrack buffer before closing its clock. Some AI
// implementations retain the final software queue bit until a subsequent
// submission. Append silence behind the last soundtrack buffer so FIFO order
// identifies its retirement even when that final bit stays set.
static inline bool finale_drain_audio(int *remaining) {
    const uint64_t deadline=get_ticks_us()+2000000;
    bool silence=false;
    for (;;) {
        const int queued=audio_get_queued_buffers();
        *remaining=queued-(silence && queued>0 ? 1 : 0);
        if (!*remaining || get_ticks_us()>deadline) {
            debugf("MR64 ending tail queued=%d silence_submitted=%d soundtrack_remaining=%d\n",
                   queued,silence,*remaining);
            return !*remaining;
        }
        if (!silence && queued==1 && audio_can_write()) {
            audio_write_silence();
            silence=true;
        } else wait_ticks(TICKS_FROM_US(500));
    }
}
