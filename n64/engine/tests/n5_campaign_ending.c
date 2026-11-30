// Play the disc finale from the assembled filesystem and observe the entire stream.
#include "../harness.h"
#include "../finale.h"
#include <malloc.h>

static unsigned shown, max_gap;
static int last_frame=-1;
static float last_time, audio_seconds;
static uint64_t started, previous_return, longest_gap;
static unsigned empty_queue_pictures;
static bool source_format, audio_finished;
static const int capture_frames[]={300,1450};
static surface_t pictures[2];
enum { MOVIE_FRAMES=1530, GRID_ROWS=6, GRID_COLUMNS=8 };
static uint8_t samples[MOVIE_FRAMES][GRID_ROWS*GRID_COLUMNS*3];

// Retain a moving grid from the rendered surface. Defer log I/O until
// playback finishes so the debug transport cannot set the movie pace.
static void sample_picture(int frame, const surface_t *screen) {
    if (frame<0 || frame>=MOVIE_FRAMES || screen->width!=320 || screen->height!=192 ||
        surface_get_format(screen)!=FMT_RGBA32) harness_done("fail ending sample surface");
    uint8_t *out=samples[frame];
    for (int y=(7*frame)%32;y<192;y+=32) {
        const uint8_t *row=(const uint8_t *)screen->buffer+y*screen->stride;
        for (int x=(11*frame)%40;x<320;x+=40) {
            memcpy(out,row+x*4,3);
            out+=3;
        }
    }
}

static void report_samples(void) {
    static const char hex[]="0123456789abcdef";
    char line[sizeof samples[0]*2+1];
    for (unsigned frame=0;frame<MOVIE_FRAMES;++frame) {
        for (unsigned i=0;i<sizeof samples[0];++i) {
            const uint8_t value=samples[frame][i];
            line[2*i]=hex[value>>4];
            line[2*i+1]=hex[value&15];
        }
        line[sizeof line-1]=0;
        // Each half fits in the Android core's ISViewer message buffer.
        const unsigned half=sizeof samples[0];
        debugf("MR64 ending pixels frame=%u half=0 rgb=%.*s\n",frame,(int)half,line);
        debugf("MR64 ending pixels frame=%u half=1 rgb=%s\n",frame,line+half);
    }
}

static void observe(void *context, int frame, float seconds, fmv_control_t *ctrl) {
    (void)context;
    const uint64_t arrived=get_ticks_us();
    if (shown) {
        const uint64_t gap=arrived-previous_return;
        if (gap>longest_gap) longest_gap=gap;
        if (audio_get_queued_buffers()==0 && mixer_ch_playing(0)) ++empty_queue_pictures;
    }
    if (!shown) {
        started=arrived;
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
    if (!finale_sync_audio(ctrl,seconds,&audio_seconds)) harness_done("fail ending audio stalled");
    if (ctrl->audio && !mixer_ch_playing(0)) audio_finished=true;
    const surface_t *screen=rdpq_get_attached();
    rspq_wait();
    sample_picture(frame,screen);
    for (unsigned i=0;i<sizeof capture_frames/sizeof capture_frames[0];++i) {
        if (frame!=capture_frames[i]) continue;
#ifdef MR64_ENDING_PLANE_TRACE
        yuv_frame_t planes=video_get_frame(ctrl->video);
        for (int y=8;y<192;y+=24) {
            char grid[16*6+1];
            for (int x=10;x<320;x+=20) {
                const surface_t *ch[3]={&planes.y,&planes.u,&planes.v};
                for (int c=0;c<3;++c) {
                    const int scale=c?2:1;
                    const uint8_t *row=(const uint8_t*)ch[c]->buffer+(y/scale)*ch[c]->stride;
                    sprintf(grid+(x/20)*6+2*c,"%02x",row[x/scale]);
                }
            }
            debugf("MR64 plane sample=%d y=%d yuv=%s\n",frame,y,grid);
        }
#endif
        pictures[i]=surface_alloc(surface_get_format(screen),screen->width,screen->height);
        memcpy(pictures[i].buffer,screen->buffer,screen->stride*screen->height);
    }
    if (frame%150==0) {
        debugf("MR64 ending frame=%d time=%.3f audio=%.3f used=%d\n",
               frame,seconds,audio_seconds,mallinfo().uordblks);
        debugf("MR64 movie clock frame=%d elapsed_us=%llu gap_us=%llu empty=%u rate=%d queued=%d\n",
               frame,(unsigned long long)(arrived-started),(unsigned long long)longest_gap,
               empty_queue_pictures,audio_get_frequency(),audio_get_queued_buffers());
    }
    previous_return=get_ticks_us();
}

int main(void) {
    harness_init("assembled ending");
    if (dfs_init(DFS_DEFAULT_LOCATION)!=DFS_ESUCCESS) harness_done("fail ending filesystem");
    rdpq_init();
    audio_init(32000,4);
    mixer_init(8);
    video_register_codec(&h264_codec);
    finale_play(observe);
    const uint64_t movie_returned=get_ticks_us();
    const int queued=audio_get_queued_buffers();
    int remaining;
    if (!finale_drain_audio(&remaining)) harness_done("fail ending audio drain");
    const uint64_t drained=get_ticks_us();
    debugf("MR64 movie tail last_us=%llu return_us=%llu drain_us=%llu gap_us=%llu empty=%u\n",
           (unsigned long long)(previous_return-started),
           (unsigned long long)(movie_returned-previous_return),
           (unsigned long long)(drained-movie_returned),(unsigned long long)longest_gap,empty_queue_pictures);
    debugf("MR64 ending audio queue=%d remaining=%d\n",queued,remaining);
    const double elapsed=(drained-started)/1e6;
    debugf("MR64 ending presented=%u last=%d seconds=%.3f audio=%.3f ended=%d max_gap=%u elapsed=%.3f\n",
           shown,last_frame,last_time,audio_seconds,audio_finished,max_gap,elapsed);
    for (unsigned i=0;i<sizeof pictures/sizeof pictures[0];++i) {
        if (!pictures[i].buffer) harness_done("fail ending capture");
        harness_dump_saved(&pictures[i],capture_frames[i]);
        surface_free(&pictures[i]);
    }
    report_samples();
    harness_done(source_format && shown==1530 && !max_gap && last_frame==1529 &&
                 last_time>101 && audio_finished && audio_seconds>101.8f && elapsed>101 && elapsed<103 ?
                 "ok finale played through last frame" : "fail incomplete finale");
}
