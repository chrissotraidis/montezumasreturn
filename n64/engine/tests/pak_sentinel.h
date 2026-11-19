// Test-only unrelated note on a fresh, private virtual Controller Pak.
static void pak_sentinel(bool create) {
    uint8_t expected[512],actual[512];
    for (int i=0;i<512;++i) expected[i]=(uint8_t)(i*37+11);
    if (cpakfs_mount(JOYPAD_PORT_1,"cpak1:/")!=0) harness_done("fail sentinel mount");
    FILE *f=fopen("cpak1:/TEST.HB-KEEPTHIS.X","rb");
    if (!f && create) {
        f=fopen("cpak1:/TEST.HB-KEEPTHIS.X","wb");
        if (!f || fwrite(expected,1,sizeof expected,f)!=sizeof expected || fclose(f)!=0)
            harness_done("fail sentinel create");
        f=fopen("cpak1:/TEST.HB-KEEPTHIS.X","rb");
    }
    if (!f || fread(actual,1,sizeof actual,f)!=sizeof actual || fgetc(f)!=EOF ||
        memcmp(actual,expected,sizeof actual)) harness_done("fail unrelated note preservation");
    if (fclose(f)!=0 || cpakfs_unmount(JOYPAD_PORT_1)!=0) harness_done("fail sentinel close");
    debugf("MR64 pak sentinel preserved=512\n");
}
