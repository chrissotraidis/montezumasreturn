// Exact cached/uncached palette shading across source and vertex changes.
#include "../engine/lights.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
#ifdef MR64_LIGHT_CACHE_ROM
#include "../engine/harness.h"
#endif
static unsigned failures;
#define CHECK(x) do { if(!(x)){++failures;printf("FAIL light cache line=%d\n",__LINE__);} } while(0)
static int checks(void){
    light_point_t points[LIGHT_MAX_RENDER]={0},previous[LIGHT_MAX_RENDER]={0};
    float cached[LIGHT_MAX_RENDER]={0},position[3]={0},normal[3]={0,0,1};
    light_material_t material={{0,0,1},{.81f,.37f,.13f},.2f,.05f};
    for(unsigned i=0;i<LIGHT_MAX_RENDER;++i){
        points[i]=(light_point_t){.position={(float)i*.13f,.4f,2.f+i*.2f},.intensity=.3f+i*.01f,.direction={0,0,-1},.kind=i%5};
    }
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
        uint32_t reference=17,actual=29,repeated=31;
        CHECK(lights_shade_palette_rgba(&material,position,normal,points,count,(uint8_t)tick,&reference));
        CHECK(lights_shade_palette_cached_rgba(&material,position,normal,points,count,(uint8_t)tick,cached,changed,&actual));
        CHECK(actual==reference);
        CHECK(lights_shade_palette_cached_rgba(&material,position,normal,points,count,(uint8_t)tick,cached,0,&repeated));
        CHECK(repeated==reference);
        memcpy(previous,points,sizeof points);old_count=count;
    }
    float saved[LIGHT_MAX_RENDER];memcpy(saved,cached,sizeof saved);
    points[7].intensity=NAN;uint32_t sentinel=0x12345678;
    CHECK(!lights_shade_palette_cached_rgba(&material,position,normal,points,LIGHT_MAX_RENDER,255,cached,255,&sentinel));
    CHECK(sentinel==0x12345678 && !memcmp(saved,cached,sizeof saved));
    points[7].intensity=1;cached[7]=NAN;memcpy(saved,cached,sizeof saved);
    CHECK(!lights_shade_palette_cached_rgba(&material,position,normal,points,LIGHT_MAX_RENDER,255,cached,0,&sentinel));
    CHECK(sentinel==0x12345678 && !memcmp(saved,cached,sizeof saved));
    CHECK(!lights_shade_palette_cached_rgba(&material,position,normal,points,1,255,NULL,1,&sentinel));
    printf("%s light contribution cache samples=2000\n",failures?"fail":"ok");return failures?1:0;
}
#ifndef MR64_LIGHT_CACHE_ROM
int main(void){return checks();}
#else
int main(void){
    harness_init("light contribution cache");
    const int result=checks();
    harness_done(result?"fail light contribution cache":"ok light contribution cache");
}
#endif
