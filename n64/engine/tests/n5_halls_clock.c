#include "../harness.h"
#define MR64_CLOCK_EMBEDDED
#define printf debugf
#include "../../host/halls_clock_probe.c"
#undef printf

int main(void) {
    harness_init("Halls throw countdown");dfs_init(DFS_DEFAULT_LOCATION);
    if (!clock_limits()) harness_done("fail Halls clock limits");
    const char *paths[]={"rom:/normal.bin","rom:/alternate.bin"};
    for (unsigned i=0;i<2;++i) {
        int size;
        uint8_t *data=asset_load(paths[i],&size);
        if (!data || !clock_verify(data,size)) harness_done("fail Halls countdown");
        free(data);
    }
    harness_done("ok Halls throw countdown");
}
