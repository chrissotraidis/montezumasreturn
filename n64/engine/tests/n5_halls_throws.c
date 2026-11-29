#include "../harness.h"
#define MR64_HALLS_THROWS_EMBEDDED 1
#define printf debugf
#include "../../host/halls_throw_probe.c"
#undef printf

int main(void) {
    harness_init("Halls throw queue");dfs_init(DFS_DEFAULT_LOCATION);
    if (!verify_limits()) harness_done("fail Halls queue capacity");
    const char *paths[]={"rom:/normal.bin","rom:/alternate.bin"};
    for (unsigned i=0;i<2;++i) {
        int bytes=0;
        uint8_t *data=asset_load(paths[i],&bytes);
        if (!data || !verify(data,bytes)) harness_done("fail Halls throw queue");
        free(data);
    }
    harness_done("ok Halls throw queue");
}
