#include "../engine/throw_clock.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static float clock_f32(const uint8_t *p) {
    const uint32_t bits=(uint32_t)p[0]<<24|(uint32_t)p[1]<<16|(uint32_t)p[2]<<8|p[3];
    float value;
    memcpy(&value,&bits,sizeof value);
    return value;
}
static bool clock_verify(const uint8_t *data,int size) {
    if (size<=8 || (size-8)%12 || memcmp(data,"MR64TC01",8)) return false;
    throw_clock_t clock={0};
    unsigned starts=0,accepted=0,waiting=0;
    for (int offset=8;offset<size;offset+=12) {
        const uint8_t *p=data+offset;
        const float dt=clock_f32(p),expected=clock_f32(p+4);
        if (!isfinite(dt) || dt<=0 || !isfinite(expected) || expected<0) return false;
        if (p[8]) {
            clock=(throw_clock_t){.remaining=expected};
            ++starts;
        } else throw_clock_step(&clock,dt);
        if (p[9]) {
            if (!throw_clock_take(&clock)) return false;
            ++accepted;
        }
        if (fabsf(clock.remaining-expected)>.000025f || clock.ready!=p[10]) return false;
        waiting+=clock.ready;
    }
    printf("MR64 boss cooldowns=%u accepted=%u waiting=%u updates=%d\n",starts,accepted,waiting,(size-8)/12);
    return starts && starts==accepted && waiting;
}
static bool clock_limits(void) {
    throw_clock_t clock;
    throw_clock_schedule(&clock,0,1,32767);
    if (clock.ready || clock.remaining!=1.01f) return false;
    throw_clock_step(&clock,clock.remaining);
    if (clock.ready || clock.remaining!=0) return false;
    throw_clock_schedule(&clock,0,1,0);
    throw_clock_step(&clock,.016f);
    throw_clock_step(&clock,.016f);
    return clock.remaining==0 && throw_clock_take(&clock) && !throw_clock_take(&clock);
}
#ifndef MR64_CLOCK_EMBEDDED
int main(int argc,char **argv) {
    if (argc!=3 || !clock_limits()) return 1;
    for (int i=1;i<argc;++i) {
        FILE *fp=fopen(argv[i],"rb");
        if (!fp || fseek(fp,0,SEEK_END)) return 1;
        long length=ftell(fp);
        if (length<8 || length>4000000 || fseek(fp,0,SEEK_SET)) return 1;
        uint8_t *data=malloc(length);
        if (!data || fread(data,1,length,fp)!=(size_t)length || !clock_verify(data,length)) return 1;
        fclose(fp);free(data);
    }
    return 0;
}
#endif
