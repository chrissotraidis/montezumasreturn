// Compare full-buffer and file-backed samplers without game-specific keys.
#include "animation.h"
#include "residency.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static uint16_t u16(const uint8_t *p) { return (uint16_t)(p[0]<<8|p[1]); }
static uint32_t u32(const uint8_t *p) { return (uint32_t)p[0]<<24|(uint32_t)p[1]<<16|(uint32_t)p[2]<<8|p[3]; }
static bool read_file(void *ctx,uint32_t off,void *data,uint32_t size) {
    FILE *file=ctx;return !fseek(file,(long)off,SEEK_SET) && fread(data,1,size,file)==size;
}
static unsigned payload_calls;
static const uint8_t *payload(void *ctx,int clip) { ++payload_calls;return residency_get(ctx,clip,false); }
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
    // Keep the full-buffer oracle on the first-matching-track scan.
    full.consecutive_tracks=false;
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
        }
    }
    // Exercise the ordinary pose entry point against the uncached full-buffer
    // oracle. The synthetic binding uses the already allocated first state;
    // no archive bytes or authored bindings are modified.
    void *full_pose_cache=full.pose_cache;full.pose_cache=NULL;
    if (!stream.pose_cache || !full.states || !stream.states) return 2;
    full.binding_of[0]=stream.binding_of[0]=0;
    unsigned poses=0,hits=0;
    for (int pass=0;pass<3;++pass) for (int c=0;c<clips;++c)
        for (int n=0;n<3;++n) for (int blend=0;blend<4;++blend)
            for (int f=0;f<4;++f) {
                const float fps=30.f; // Synthetic fixture clip rate.
                const float sample_frame=pass ? 0 : (float)f*.5f;
                const animation_state_t state={.clip=c,.role=ANIM_DEATH,
                    .seconds=sample_frame/fps,.definition=0xffff,
                    .previous_clip=(c+clips-1)%clips,.previous_frame=pass==2 ? .25f : (float)(3-f)*.25f,
                    .blend_elapsed=(float)blend*.15f};
                full.states[0]=stream.states[0]=state;
                // Node 128 collides with node 0 in the bounded sample table.
                const int node=n==2 ? 128 : n;
                for (int repeat=0;repeat<2;++repeat) {
                    float a[12],b[12];for (int k=0;k<12;++k) a[k]=b[k]=-123.f;
                    const unsigned reads=payload_calls;
                    const bool expected=animations_sample_blended(&full,state.previous_clip,state.previous_frame,
                        c,sample_frame,state.blend_elapsed,node,a,a+9);
                    if (animations_pose(&stream,0,node,b,b+9)!=expected || memcmp(a,b,sizeof a)) return 1;
                    if (repeat) {
                        if (payload_calls!=reads) return 1;
                        ++hits;
                    }
                    ++poses;
                }
            }
    free(full_pose_cache);
    printf("ok exact pose cache samples=%u repeated_hits=%u\n",poses,hits);
    printf("ok animation cache clips=%d samples=%u blends=%u loads=%u evictions=%u peak=%zu limit=%zu\n",
           clips,samples,blends,cache.loads,cache.evictions,cache.peak,cache.limit);
    residency_destroy(&cache);fclose(file);free(raw);free(index);return 0;
}
