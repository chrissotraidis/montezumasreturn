// Synthetic/privately supplied controller program: decoder atomicity and stream.
#include "../engine/lights.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static int color_program_run(uint8_t *data,unsigned size){
    light_color_program_t program;
    if(!lights_color_decode(data,size,&program) || (program.nodes[0].kind!=LIGHT_COLOR_KEY && program.nodes[0].kind!=LIGHT_COLOR_HELD_KEY))return 2;
    const light_color_program_t saved_program=program;
    for(unsigned fault=0;fault<3;++fault){
        uint8_t saved[4];unsigned offset=fault==0 ? 12 : fault==1 ? 8 : 28;
        memcpy(saved,data+offset,4);
        if(fault==0)data[offset]=1;
        if(fault==1){data[10]=0;data[11]=(uint8_t)program.count;}
        if(fault==2){data[offset]=0x7f;data[offset+1]=0x80;data[offset+2]=0;data[offset+3]=1;}
        const bool rejected=!lights_color_decode(data,size,&program) && !memcmp(&program,&saved_program,sizeof program);
        memcpy(data+offset,saved,4);if(!rejected)return 3;
    }
    light_color_state_t state;lights_color_reset(&state);uint32_t random=1;float color[3]={9,8,7};
    state.nodes[0].clock=NAN;const light_color_state_t invalid=state;
    if(lights_color_step(&program,&state,&random,.016f,color) || random!=1 || memcmp(&state,&invalid,sizeof state) || color[0]!=9 || color[1]!=8 || color[2]!=7)return 4;
    lights_color_reset(&state);
    const float times[]={0,.008f,.016f,.024f,.1f,.35f};
    for(unsigned step=0;step<512;++step){
        if(!lights_color_step(&program,&state,&random,times[step%6],color))return 5;
        printf("MR64COLOR %u %lu %.9g %.9g %.9g\n",step,(unsigned long)random,color[0],color[1],color[2]);
    }
    printf("ok color program\n");return 0;
}
#ifndef MR64_COLOR_EMBEDDED
int main(int argc,char **argv){
    if(argc!=2)return 1;
    FILE *file=fopen(argv[1],"rb");if(!file)return 1;
    uint8_t data[912];const size_t size=fread(data,1,sizeof data,file);const int tail=fgetc(file);fclose(file);
    if(tail!=EOF)return 1;
    return color_program_run(data,(unsigned)size);
}
#endif
