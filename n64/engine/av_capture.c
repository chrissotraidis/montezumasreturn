#include "av_capture.h"
#include "harness.h"
#include "music.h"

enum { WINDOWS=4, FRAMES=64000, PIXELS=320*240 };
typedef struct {
    int16_t pcm[FRAMES*2];
    uint16_t pixels[PIXELS];
    uint64_t audio_start;
    uint32_t count,tick,frame;
    float stage;
    int rate;
    bool requested,imaged;
} recording_t;
static recording_t *recordings;
static unsigned active, pending;

static void pcm_sink(const int16_t *pcm,uint32_t frames,uint64_t start,int rate) {
    for (unsigned id=0; active && id<WINDOWS; ++id) {
        unsigned bit=1u<<id;
        if (!(active&bit)) continue;
        recording_t *r=&recordings[id];
        if (!r->count) { r->audio_start=start; r->rate=rate; }
        const uint32_t count=frames<FRAMES-r->count ? frames : FRAMES-r->count;
        memcpy(r->pcm+2*r->count,pcm,4*count);
        r->count+=count;
        if (r->count==FRAMES) active&=~bit;
    }
}
void av_init(void) {
    recordings=calloc(WINDOWS,sizeof *recordings);
    if (!recordings) harness_done("fail AV capture allocation");
    music_set_pcm_sink(pcm_sink);
}
void av_request(int id,uint32_t tick,float stage) {
    if (id<0 || id>=WINDOWS || recordings[id].requested) return;
    recordings[id].requested=true;
    recordings[id].tick=tick; recordings[id].stage=stage;
    active|=1u<<id; pending|=1u<<id;
}
bool av_frame_pending(void) { return pending!=0; }
void av_frame(const surface_t *fb) {
    if (!pending) return;
    if (fb->width!=320 || fb->height!=240 || fb->stride!=640) harness_done("fail AV framebuffer format");
    for (unsigned id=0;id<WINDOWS;++id) {
        if (!(pending&(1u<<id))) continue;
        recording_t *r=&recordings[id];
        memcpy(r->pixels,fb->buffer,sizeof r->pixels);
        r->frame=harness_frame_number(); r->imaged=true;
    }
    pending=0;
}
bool av_complete(void) {
    for (int i=0;i<WINDOWS;++i)
        if (!recordings[i].imaged || recordings[i].count!=FRAMES) return false;
    return true;
}
void av_dump(void) {
    if (!av_complete()) harness_done("fail incomplete AV capture");
    static const char *names[]={"opening","enemy","boss","exit"};
    for (int i=0;i<WINDOWS;++i) {
        recording_t *r=&recordings[i];
        const surface_t image={.buffer=r->pixels,.width=320,.height=240,.stride=640,.flags=FMT_RGBA16};
        debugf("MR64AV BEGIN %s tick=%lu stage=%.6f frame=%lu audio_start=%llu\n",names[i],
               (unsigned long)r->tick,r->stage,(unsigned long)r->frame,(unsigned long long)r->audio_start);
        harness_dump_saved(&image,r->frame);
        music_dump_pcm(r->pcm,r->count,r->rate);
        debugf("MR64AV END %s\n",names[i]);
    }
}
