#include "../harness.h"
#define MR64_HALLS_ACTIONS_EMBEDDED 1
#define printf debugf
#include "../../host/halls_actions_probe.c"
#undef printf

int main(void) {
    harness_init("Halls release actions");
    dfs_init(DFS_DEFAULT_LOCATION);
    const char *layouts[]={"wood","woodx"};
    const char *names[]={"events","throws","lights"};
    for (unsigned l=0;l<2;++l) {
        uint8_t *data[3];int bytes[3];
        for (unsigned i=0;i<3;++i) {
            char path[48];
            snprintf(path,sizeof path,"rom:/%s/%s.bin",layouts[l],names[i]);
            if (!(data[i]=asset_load(path,&bytes[i]))) harness_done("fail Halls action assets");
        }
        if (!check_actions(data[0],bytes[0],data[1],bytes[1],data[2],bytes[2])) harness_done("fail Halls release actions");
        for (unsigned i=0;i<3;++i) free(data[i]);
    }
    harness_done("ok Halls release actions");
}
