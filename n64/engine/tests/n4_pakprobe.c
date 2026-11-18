// Read-only accessory/filesystem probe. Never formats or writes a Pak.
#include <libdragon.h>
#include <errno.h>
#include "../harness.h"

int main(void) {
    harness_init("n4_pakprobe");
    joypad_init();
    for (int i=0;i<120;++i) { joypad_poll(); wait_ms(16); }
    const int accessory=joypad_get_accessory_type(JOYPAD_PORT_1);
    debugf("MR64 pak probe connected=%d accessory=%d expected=%d\n",
           joypad_is_connected(JOYPAD_PORT_1),accessory,JOYPAD_ACCESSORY_TYPE_CONTROLLER_PAK);
    if (accessory!=JOYPAD_ACCESSORY_TYPE_CONTROLLER_PAK) harness_done("fail no Controller Pak");
    const int result=cpakfs_mount(JOYPAD_PORT_1,"cpak1:/");
    debugf("MR64 pak probe mount=%d errno=%d\n",result,errno);
    if (result<0) harness_done("ok Controller Pak detected, filesystem unavailable");
    cpakfs_stats_t stats;
    if (cpakfs_get_stats(JOYPAD_PORT_1,&stats)<0) harness_done("fail Pak stats");
    debugf("MR64 pak probe banks=%d pages=%d/%d notes=%d/%d\n",stats.num_banks,
           stats.pages.used,stats.pages.total,stats.notes.used,stats.notes.total);
    cpakfs_unmount(JOYPAD_PORT_1);
    harness_done("ok Controller Pak readable");
}
