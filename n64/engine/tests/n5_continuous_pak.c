// Synthetic large continuous-state checkpoint through actual Controller Pak I/O.
#include "../harness.h"
#include "../pak.h"
#include "../particles.h"
#include <stdio.h>
#include <string.h>
static bool checkpoint(snapshot_state_t *state,const uint8_t *saved,size_t size){
    static const char *other="cpak1:/ZZZZ.HB-OTHER";
    static uint8_t actual[SNAPSHOT_MAX];
    uint8_t unrelated[512];for(unsigned i=0;i<sizeof unrelated;++i)unrelated[i]=(uint8_t)(i*17+3);
    uint32_t generation=0;
#ifndef CONTINUOUS_PAK_READ
    if(cpakfs_mount(JOYPAD_PORT_1,"cpak1:/")<0)return false;
    FILE *f=fopen(other,"wb");
    if(!f)return false;
    const bool wrote=fwrite(unrelated,1,sizeof unrelated,f)==sizeof unrelated;
    if(fclose(f) || !wrote)return false;
    cpakfs_unmount(JOYPAD_PORT_1);
    if(pak_save(state,&generation)!=PAK_OK || generation!=1 ||
       pak_save(state,&generation)!=PAK_OK || generation!=2)return false;
#endif
    particles_clear(state->world->particles);
    if(pak_load(state,&generation)!=PAK_OK)return false;
#ifdef CONTINUOUS_PAK_READ
    if(generation!=CONTINUOUS_PAK_READ)return false;
#else
    if(generation!=2)return false;
#endif
    if(state->world->particles->active!=82 || snapshot_write(state,91,actual,sizeof actual)!=size || memcmp(saved,actual,size))return false;
    if(cpakfs_mount(JOYPAD_PORT_1,"cpak1:/")<0)return false;
    FILE *sentinel=fopen(other,"rb");
    if(!sentinel)return false;
    uint8_t readback[512];const bool read=fread(readback,1,sizeof readback,sentinel)==sizeof readback;
    if(fclose(sentinel) || !read || memcmp(unrelated,readback,sizeof unrelated))return false;
    cpakfs_unmount(JOYPAD_PORT_1);
    debugf("MR64 continuous Pak products=82 bytes=%lu generation=%lu unrelated=512 exact=1\n",(unsigned long)size,(unsigned long)generation);
    return true;
}
#define CONTINUOUS_CHECKPOINT checkpoint
#define main continuous_run
#define printf debugf
#define puts(s) debugf("%s\n",s)
#include "../../host/continuous_particle_probe.c"
#undef main
#undef printf
#undef puts
int main(void){
    harness_init("continuous particle Pak");joypad_init();
    harness_done(continuous_run() ? "fail continuous particle Pak" : "ok continuous particle Pak");
}
