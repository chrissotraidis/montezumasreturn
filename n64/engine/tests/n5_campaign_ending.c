// Play the disc finale from the assembled filesystem and observe the entire stream.
#include "../harness.h"
#include <malloc.h>

static unsigned shown, max_gap;
static int last_frame=-1;
static float last_time, audio_seconds;
static uint64_t started;
static bool source_format, audio_finished;
static const int capture_frames[]={300,1450};
static surface_t pictures[2];

static void observe(void *context, int frame, float seconds, fmv_control_t *ctrl) {
    (void)context;
    if (!shown) {
        started=get_ticks_us();
        const video_info_t video=video_get_info(ctrl->video);
        source_format=video.width==320 && video.height==192 &&
                      video.framerate==15 && ctrl->audio &&
                      ctrl->audio->wave.channels==2 && ctrl->audio->wave.frequency==22050;
        debugf("MR64 ending dimensions=%dx%d fps=%.3f aspect=%.3f stereo=%d\n",
               video.width,video.height,video.framerate,video.aspect_ratio,
               ctrl->audio && ctrl->audio->wave.channels==2);
    }
    if (frame<=last_frame) harness_done("fail ending frame order");
    const unsigned gap=frame-last_frame-1;
    if (gap>max_gap) max_gap=gap;
    ++shown;
    last_frame=frame;
    last_time=seconds;
    // A 15 Hz picture leaves several AI buffers to fill between presentations.
    // Feed the mixer on the sound clock while waiting for this picture's time.
    const uint64_t deadline=get_ticks_us()+2000000;
    while (ctrl->audio && mixer_ch_playing(0)) {
        // Once a one-shot channel stops libdragon resets its cursor to zero.
        audio_seconds=mixer_ch_get_pos(0)/ctrl->audio->wave.frequency;
        while (audio_can_write() && mixer_ch_playing(0)) {
            int16_t *pcm=audio_write_begin();
            audio_seconds=mixer_ch_get_pos(0)/ctrl->audio->wave.frequency;
            mixer_poll(pcm,audio_get_buffer_length());
            audio_write_end();
        }
        if (!mixer_ch_playing(0)) break;
        audio_seconds=mixer_ch_get_pos(0)/ctrl->audio->wave.frequency;
        const float queued=(float)(audio_get_queued_buffers()*audio_get_buffer_length())/audio_get_frequency();
        if (audio_seconds-queued+.016f>=seconds) break;
        if (get_ticks_us()>deadline) harness_done("fail ending audio stalled");
        wait_ticks(TICKS_FROM_US(500));
    }
    if (ctrl->audio && !mixer_ch_playing(0)) audio_finished=true;
    for (unsigned i=0;i<sizeof capture_frames/sizeof capture_frames[0];++i) {
        if (frame!=capture_frames[i]) continue;
        const surface_t *screen=rdpq_get_attached();
        pictures[i]=surface_alloc(surface_get_format(screen),screen->width,screen->height);
        rspq_wait();
        memcpy(pictures[i].buffer,screen->buffer,screen->stride*screen->height);
    }
    if (frame%150==0)
        debugf("MR64 ending frame=%d time=%.3f audio=%.3f used=%d\n",
               frame,seconds,audio_seconds,mallinfo().uordblks);
}

int main(void) {
    harness_init("assembled ending");
    if (dfs_init(DFS_DEFAULT_LOCATION)!=DFS_ESUCCESS) harness_done("fail ending filesystem");
    rdpq_init();
    audio_init(32000,4);
    mixer_init(8);
    video_register_codec(&h264_codec);
    fmv_play("rom:/ending/FINAL.h264",&(fmv_parms_t){.osd_callback=observe});
    const double elapsed=(get_ticks_us()-started)/1e6;
    debugf("MR64 ending presented=%u last=%d seconds=%.3f audio=%.3f ended=%d max_gap=%u elapsed=%.3f\n",
           shown,last_frame,last_time,audio_seconds,audio_finished,max_gap,elapsed);
    for (unsigned i=0;i<sizeof pictures/sizeof pictures[0];++i) {
        if (!pictures[i].buffer) harness_done("fail ending capture");
        harness_dump_saved(&pictures[i],capture_frames[i]);
        surface_free(&pictures[i]);
    }
    harness_done(source_format && shown==1530 && !max_gap && last_frame==1529 &&
                 last_time>101 && audio_finished && audio_seconds>101.8f && elapsed>101 && elapsed<103 ?
                 "ok finale played through last frame" : "fail incomplete finale");
}
