#include "../harness.h"
#include <stdio.h>
#define MR64_SCENE_COMPACT_EMBEDDED 1
#define printf debugf
#define puts(s) debugf("%s\n",s)
#include "../../host/scene_compact_probe.c"
#undef puts
#undef printf
int main(void){
    harness_init("compact scene snapshot");
    dfs_init(DFS_DEFAULT_LOCATION);
    int size;uint8_t *data=asset_load("rom:/lights.bin",&size);
    harness_done(data && size>0 && !scene_compact_run(data,(unsigned)size) ?
        "ok compact scene snapshot" : "fail compact scene snapshot");
}
