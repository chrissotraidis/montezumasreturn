// Exact cached/uncached palette shading across source and vertex changes.
#include "../engine/lights.h"
#include <math.h>
#include <float.h>
#include <stdio.h>
#include <string.h>
#ifdef MR64_PREPARED_LIGHTS_ROM
#include "../engine/harness.h"
#endif
static unsigned failures;
#define CHECK(x) do { if(!(x)){++failures;printf("FAIL prepared light line=%d\n",__LINE__);} } while(0)
static int checks(void){
    light_point_t points[LIGHT_MAX_RENDER]={0},previous[LIGHT_MAX_RENDER]={0};
    float cached[LIGHT_MAX_RENDER]={0},position[3]={0},normal[3]={0,0,1};
    light_material_t material={{0,0,1},{.81f,.37f,.13f},.2f,.05f};
    for(unsigned i=0;i<LIGHT_MAX_RENDER;++i){
        points[i]=(light_point_t){.position={(float)i*.13f,.4f,2.f+i*.2f},.intensity=.3f+i*.01f,.direction={0,0,-1},.kind=i%5};
    }
    // Exercise every encoded high byte, including the signed-response wrap.
    for(unsigned row=0;row<256;row++){
        const unsigned high=255-row;
        const unsigned coordinate=(high ? high*256 : 65536)+128;
        const float ambient=(float)((65280.0-coordinate)/65024.0);
        const double darkest=(double).17f;
        const unsigned scale=(unsigned)((darkest+(1-darkest)*row/255)*256+.5);
        for(unsigned tint=0;tint<2;tint++){
            const light_material_t test={.albedo={1,tint ? .5f : 1,1},.ambient=ambient};
            const unsigned white=(unsigned)((float)scale/256*255+.5);
            const unsigned green=(unsigned)(test.albedo[1]*(float)scale/256*255+.5);
            uint32_t actual=0;
            CHECK(lights_shade_palette_rgba(&test,position,normal,NULL,0,(uint8_t)row,&actual));
            CHECK(actual==((white<<24)|(green<<16)|(white<<8)|row));
        }
    }
    float partial[5]={0,0,0,0,12345};
    float prewarmed[5]={0,0,0,0,12345};
    unsigned old_count=0;
    for(unsigned tick=0;tick<2000;++tick){
        const unsigned count=(tick/19)%9,slot=tick%LIGHT_MAX_RENDER;
        points[slot].intensity=(tick%31)*.017f;
        if(tick%7==0)points[slot].position[0]+=.003f;
        if(tick%11==0){light_point_t temporary=points[0];points[0]=points[7];points[7]=temporary;}
        const bool new_vertex=tick%23==0;
        if(new_vertex){position[0]=(tick%17)*.02f;material.response=tick%46 ? -.007f : .05f;material.ambient=(tick%13)*.1f;}
        unsigned changed=0;
        for(unsigned i=0;i<count;++i)
            if(new_vertex || i>=old_count || memcmp(points+i,previous+i,sizeof *points))changed|=1u<<i;
        light_batch_t batch={0};
        CHECK(lights_batch_prepare(&batch,points,count));
        uint32_t reference=17,actual=29,repeated=31;
        CHECK(lights_shade_palette_rgba(&material,position,normal,points,count,(uint8_t)tick,&reference));
        CHECK(lights_shade_palette_batch_cached_rgba(&material,position,normal,&batch,(uint8_t)tick,cached,changed,&actual));
        CHECK(actual==reference);
        CHECK(lights_shade_palette_batch_cached_rgba(&material,position,normal,&batch,(uint8_t)tick,cached,0,&repeated));
        CHECK(repeated==reference);
        CHECK(lights_shade_palette_batch_slots(&material,position,normal,&batch,(uint8_t)tick,partial,4,changed,&actual));
        CHECK(actual==reference && partial[4]==12345);
        CHECK(lights_shade_prewarmed_vertex(&material,position,normal,&batch,(uint8_t)tick,prewarmed,4,changed,&actual));
        CHECK(actual==reference && !memcmp(prewarmed,partial,sizeof partial));
        memcpy(previous,points,sizeof points);old_count=count;
    }
    // Split mesh vertices share a position, but have different surface
    // normals, material responses, albedos and alpha values.
    for (unsigned trial=0;trial<256;++trial) {
        light_point_t source={.kind=LIGHT_DIRECTIONAL,.intensity=.1f*(1+trial%11),
                              .position={1,2,3},.direction={0,0,trial%3==0 ? 0 : (trial%3==1 ? -1 : 1)}};
        light_batch_t shared={0};
        CHECK(lights_batch_prepare(&shared,&source,1));
        light_beam_t beam={0};
        shared.beam=&beam;
        for (unsigned face=0;face<9;++face) {
            const float point[]={trial*.002f,.33f,.5f};
            const float facing[]={0,0,face%3 ? 1 : -1};
            light_material_t surface={.albedo={1,face%2 ? .7f : 1,1},.ambient=.4f,
                                      .response=face%4 ? .05f : -.07f};
            float slot=0;
            uint32_t reference,actual;
            CHECK(lights_shade_palette_rgba(&surface,point,facing,&source,1,face,&reference));
            CHECK(lights_shade_prewarmed_vertex(&surface,point,facing,&shared,face,&slot,1,1,&actual));
            CHECK(actual==reference);
        }
    }
    light_batch_t batch={0};
    CHECK(lights_batch_prepare(&batch,points,LIGHT_MAX_RENDER));
    const light_batch_t previous_batch=batch;
    for(unsigned invalid=0;invalid<5;++invalid){
        const light_point_t saved_point=points[7];
        if(invalid==0)points[7].intensity=NAN;
        if(invalid==1)points[7].intensity=-1;
        if(invalid==2)points[7].kind=5;
        if(invalid==3)points[7].position[1]=INFINITY;
        if(invalid==4)points[7].direction[2]=NAN;
        CHECK(!lights_batch_prepare(&batch,points,LIGHT_MAX_RENDER));
        CHECK(batch.points==previous_batch.points && batch.count==previous_batch.count);
        points[7]=saved_point;
    }
    CHECK(!lights_batch_prepare(&batch,points,LIGHT_MAX_RENDER+1));
    CHECK(!lights_batch_prepare(&batch,NULL,1));
    CHECK(!lights_batch_prepare(NULL,points,1));
    CHECK(lights_batch_prepare(&batch,points,LIGHT_MAX_RENDER));
    float saved[LIGHT_MAX_RENDER];memcpy(saved,cached,sizeof saved);
    uint32_t sentinel=0x12345678;
    const float ambient=material.ambient;material.ambient=NAN;
    CHECK(!lights_shade_palette_batch_cached_rgba(&material,position,normal,&batch,255,cached,255,&sentinel));
    CHECK(sentinel==0x12345678 && !memcmp(saved,cached,sizeof saved));material.ambient=ambient;
    cached[7]=NAN;memcpy(saved,cached,sizeof saved);
    CHECK(!lights_shade_palette_batch_cached_rgba(&material,position,normal,&batch,255,cached,0,&sentinel));
    CHECK(sentinel==0x12345678 && !memcmp(saved,cached,sizeof saved));
    CHECK(!lights_shade_palette_batch_cached_rgba(&material,position,normal,NULL,255,cached,255,&sentinel));
    CHECK(!lights_shade_palette_batch_cached_rgba(&material,position,normal,&batch,255,NULL,255,&sentinel));
    CHECK(lights_batch_prepare(&batch,NULL,0) && batch.count==0);
    // Zero intensity defers a quantized-distance singularity; a later positive
    // sample must still reject atomically with the checked shader's result.
    light_point_t near={.position={0,0,1e-30f},.kind=LIGHT_POINT};
    const float origin[3]={0},up[3]={0,0,1};material.response=1;
    CHECK(lights_batch_prepare(&batch,&near,1));
    uint32_t reference=17,actual=19;
    CHECK(lights_shade_palette_rgba(&material,origin,up,&near,1,255,&reference));
    CHECK(lights_shade_palette_batch_cached_rgba(&material,origin,up,&batch,255,cached,1,&actual));
    CHECK(reference==actual);
    near.intensity=1;CHECK(lights_batch_prepare(&batch,&near,1));
    memcpy(saved,cached,sizeof saved);reference=actual=17;
    CHECK(!lights_shade_palette_rgba(&material,origin,up,&near,1,255,&reference));
    CHECK(!lights_shade_palette_batch_cached_rgba(&material,origin,up,&batch,255,cached,1,&actual));
    CHECK(actual==reference && !memcmp(saved,cached,sizeof saved));
#ifndef MR64_PREPARED_LIGHTS_ROM
    // N64 traps on this subtraction before either shader can test isfinite.
    // The original checked shader has a separate expected-trap ROM diagnostic.
    light_point_t far={.position={FLT_MAX,0,0},.kind=LIGHT_POINT};
    const float opposite[3]={-FLT_MAX,0,0},side[3]={1,0,0};
    for(unsigned intensity=0;intensity<2;++intensity){
        far.intensity=(float)intensity;CHECK(lights_batch_prepare(&batch,&far,1));
        memcpy(saved,cached,sizeof saved);reference=actual=17;
        CHECK(!lights_shade_palette_rgba(&material,opposite,side,&far,1,255,&reference));
        CHECK(!lights_shade_palette_batch_cached_rgba(&material,opposite,side,&batch,255,cached,1,&actual));
        CHECK(actual==reference && !memcmp(saved,cached,sizeof saved));
    }
#endif
    printf("%s prepared light batch samples=2000\n",failures?"fail":"ok");return failures?1:0;
}
#ifndef MR64_PREPARED_LIGHTS_ROM
int main(void){return checks();}
#else
int main(void){
    harness_init("prepared light batch");
    const int result=checks();
    harness_done(result?"fail prepared light batch":"ok prepared light batch");
}
#endif
