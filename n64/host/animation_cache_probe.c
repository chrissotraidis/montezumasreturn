// Compare full-buffer and file-backed samplers without game-specific keys.
#include "animation.h"
#include "residency.h"
#include <stdio.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
static uint16_t u16(const uint8_t *p) { return (uint16_t)(p[0]<<8|p[1]); }
static uint32_t u32(const uint8_t *p) { return (uint32_t)p[0]<<24|(uint32_t)p[1]<<16|(uint32_t)p[2]<<8|p[3]; }
static float f32(const uint8_t *p) { uint32_t bits=u32(p);float f;memcpy(&f,&bits,4);return f; }
static bool read_file(void *ctx,uint32_t off,void *data,uint32_t size) {
    FILE *file=ctx;return !fseek(file,(long)off,SEEK_SET) && fread(data,1,size,file)==size;
}
static const uint8_t *payload(void *ctx,int clip) { return residency_get(ctx,clip,false); }
int main(int argc,char **argv) {
    if (argc!=2) return 2;
    FILE *file=fopen(argv[1],"rb");if (!file) return 2;
    if (fseek(file,0,SEEK_END)) return 2;
    const long length=ftell(file);if (length<16 || length>64*1024*1024) return 2;
    uint8_t *raw=malloc((size_t)length);
    if (!raw || !read_file(file,0,raw,(uint32_t)length)) return 2;
    const int clips=u16(raw+8),bindings=u16(raw+10),header=16+20*clips+16*bindings;
    if (header>length) return 2;
    uint8_t *index=malloc((size_t)header);memcpy(index,raw,(size_t)header);
    size_t largest=16;
    for (int c=0;c<clips;++c) {
        const uint32_t off=u32(raw+16+20*c+16),end=c+1<clips ? u32(raw+16+20*(c+1)+16) : (uint32_t)length;
        if (end<off || end>(uint32_t)length) return 2;
        const size_t size=(end-off+15)&~(size_t)15;if (size>largest) largest=size;
    }
    residency_cache_t cache;
    if (!residency_init(&cache,clips,2*largest,false,file,read_file)) return 2;
    for (int c=0;c<clips;++c) {
        cache.entries[c].offset=u32(raw+16+20*c+16);
        cache.entries[c].size=(c+1<clips ? u32(raw+16+20*(c+1)+16) : (uint32_t)length)-cache.entries[c].offset;
    }
    animations_t full,stream;
    if (!animations_init(&full,raw,(int)length,4096) ||
        !animations_init_stream(&stream,index,header,(int)length,4096,&cache,payload)) return 2;
    if (!residency_trim(&cache)) return 2;
    unsigned samples=0,blends=0;
    for (int c=0;c<clips;++c) {
        const uint8_t *clip=raw+16+20*c,*tracks=raw+u32(clip+16);
        for (int n=0;n<u16(clip+10);++n) for (int f=0;f<3;++f) {
            const float frame=(u16(clip+8)-1)*(f==0 ? 0.f : f==1 ? .371f : 1.f);
            float a[12],b[12];const int node=u16(tracks+16*n);
            if (!animations_sample(&full,c,node,frame,a,a+9) ||
                !animations_sample(&stream,c,node,frame,b,b+9) || memcmp(a,b,sizeof a)) return 1;
            ++samples;
            if (!animations_sample_blended(&full,(c+clips-1)%clips,frame,c,frame,.15f,node,a,a+9) ||
                !animations_sample_blended(&stream,(c+clips-1)%clips,frame,c,frame,.15f,node,b,b+9) ||
                memcmp(a,b,sizeof a)) return 1;
            ++blends;
            if (bindings) {
                const int instance=u16(index+16+20*clips);
                animation_state_t *s=&stream.states[stream.binding_of[instance]];
                s->clip=(uint16_t)c;s->role=ANIM_IDLE;s->seconds=frame/f32(clip+12);
                s->previous_clip=(uint16_t)((c+clips-1)%clips);s->previous_frame=frame;s->blend_elapsed=.15f;
                const float last=(float)u16(clip+8)-1;
                const float wrapped=last>0 ? fmodf(s->seconds*f32(clip+12),last) : 0;
                if (!animations_sample_blended(&full,s->previous_clip,frame,c,wrapped,.15f,node,a,a+9)) return 1;
                for (int repeat=0;repeat<2;++repeat)
                    if (!animations_pose(&stream,instance,node,b,b+9) || memcmp(a,b,sizeof a)) return 1;
            }
        }
    }
    printf("ok animation cache clips=%d samples=%u blends=%u loads=%u evictions=%u peak=%zu limit=%zu\n",
           clips,samples,blends,cache.loads,cache.evictions,cache.peak,cache.limit);
    uint32_t queries,hits;animations_cache_stats(&stream,&queries,&hits);
    if (bindings && (!queries || !hits)) return 1;
    printf("ok joint cache queries=%u hits=%u\n",queries,hits);
    residency_destroy(&cache);fclose(file);free(raw);free(index);return 0;
}
