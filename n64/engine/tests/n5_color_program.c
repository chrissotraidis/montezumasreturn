// Authored color program supplied in a private DFS; no game data in source.
#include "../harness.h"
#include <stdio.h>
#define MR64_COLOR_EMBEDDED 1
#define printf debugf
#include "../../host/color_program_probe.c"
#undef printf
int main(void){
    harness_init("color controller program");dfs_init(DFS_DEFAULT_LOCATION);
    int size;uint8_t *data=asset_load("rom:/program.bin",&size);
    if(!data || size<0)harness_done("fail color controller asset");
    harness_done(color_program_run(data,(unsigned)size) ? "fail color controller program" : "ok color controller program");
}
