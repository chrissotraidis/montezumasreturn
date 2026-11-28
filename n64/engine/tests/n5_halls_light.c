#include "../harness.h"
#define MR64_HALLS_LIGHT_EMBEDDED 1
#define printf debugf
#include "../../host/halls_light_probe.c"
#undef printf
int main(void){
    harness_init("Halls projectile light generations");dfs_init(DFS_DEFAULT_LOCATION);
    int size=0,bytes=0;
    uint8_t *data=asset_load("rom:/lights.bin",&size),*trace=asset_load("rom:/native.bin",&bytes);
    if(!data || !trace || size<=0 || bytes<=0)harness_done("fail Halls light fixtures");
    harness_done(check_halls_light(data,(unsigned)size,trace,(unsigned)bytes) ?
                 "ok Halls projectile light generations" : "fail Halls projectile light generations");
}
