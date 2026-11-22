#include "../harness.h"
#define MR64_LIGHT_MESSAGES_EMBEDDED 1
#define printf debugf
#define puts(s) debugf("%s\n",s)
#include "../../host/light_messages_probe.c"
#undef puts
#undef printf
int main(void){
    harness_init("compiled light messages");dfs_init(DFS_DEFAULT_LOCATION);
    int sizes[4];uint8_t *events=asset_load("rom:/events.bin",&sizes[0]);
    uint8_t *messages=asset_load("rom:/messages.bin",&sizes[1]);
    uint8_t *lights=asset_load("rom:/lights.bin",&sizes[2]);
    uint8_t *mode=asset_load("rom:/validation.bin",&sizes[3]);
    if(!events || !messages || !lights || !mode || sizes[0]<0 || sizes[1]<0 || sizes[2]<0 || sizes[3]!=1 || *mode>1)harness_done("fail light message assets");
    harness_done(light_messages_run(events,(unsigned)sizes[0],messages,(unsigned)sizes[1],lights,(unsigned)sizes[2],*mode!=0) ? "fail compiled light messages" : "ok compiled light messages");
}
