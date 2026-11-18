// Synthetic durability/failure cases on an explicitly fresh private Pak.
// Never run this fixture against a user's existing accessory image.
#include <errno.h>
#include <sys/stat.h>

static void pak_require(bool pass,const char *message) {
    if (!pass) harness_done(message);
}
static void pak_test_mount(void) {
    pak_require(cpakfs_mount(JOYPAD_PORT_1,"cpak1:/")==0,"fail fixture Pak mount");
}
static void pak_test_keep(const uint8_t expected[512]) {
    uint8_t actual[512];
    pak_test_mount();
    FILE *f=fopen("cpak1:/TEST.HB-KEEPTHIS.X","rb");
    pak_require(f && fread(actual,1,sizeof actual,f)==sizeof actual,"fail sentinel read");
    fclose(f); cpakfs_unmount(JOYPAD_PORT_1);
    pak_require(!memcmp(expected,actual,sizeof actual),"fail unrelated Pak note changed");
}
__attribute__((noreturn)) static void pak_fs_probe(snapshot_state_t *state) {
    joypad_init();
    for (int i=0;i<120;++i) { joypad_poll(); wait_ms(16); }
    music_io_hold(true);
    pak_test_mount();
    cpakfs_stats_t stats;
    pak_require(cpakfs_get_stats(JOYPAD_PORT_1,&stats)==0 && !stats.pages.used && !stats.notes.used,
                "fail fixture requires empty private Pak");
    uint8_t sentinel[512];
    for (int i=0;i<512;++i) sentinel[i]=(uint8_t)(i*37+11);
    FILE *f=fopen("cpak1:/TEST.HB-KEEPTHIS.X","wb");
    pak_require(f && fwrite(sentinel,1,sizeof sentinel,f)==sizeof sentinel,"fail sentinel create");
    pak_require(fclose(f)==0,"fail sentinel close");
    cpakfs_unmount(JOYPAD_PORT_1);

    uint32_t generation=0;
    state->events->points=111;
    pak_require(pak_save(state,&generation)==PAK_OK && generation==1,"fail first save generation");
    pak_test_mount();
    pak_require(cpakfs_get_stats(JOYPAD_PORT_1,&stats)==0,"fail free-space fixture stats");
    const int free_pages=stats.pages.total-stats.pages.used;
    uint8_t page[256]={0};
    f=fopen("cpak1:/TEST.HB-FULLBLOCKS.X","wb");
    pak_require(f!=NULL,"fail full-Pak fixture open");
    for (int i=0;i<free_pages;++i) pak_require(fwrite(page,1,256,f)==256,"fail full-Pak fixture fill");
    pak_require(fclose(f)==0,"fail full-Pak fixture close");
    cpakfs_unmount(JOYPAD_PORT_1);
    state->events->points=222;
    pak_require(pak_save(state,NULL)==PAK_FULL,"fail full-Pak save rejection");
    pak_require(pak_load(state,&generation)==PAK_OK && generation==1 && state->events->points==111,
                "fail previous save after full-Pak rejection");
    pak_test_mount();
    pak_require(remove("cpak1:/TEST.HB-FULLBLOCKS.X")==0,"fail filler cleanup");
    cpakfs_unmount(JOYPAD_PORT_1);
    debugf("MR64 pak fixture full_space=pass previous_generation=1\n");

    // Exhaust note entries while enough pages remain for the next snapshot.
    pak_test_mount();
    for (int i=0;i<14;++i) {
        char path[48]; snprintf(path,sizeof path,"cpak1:/TEST.HB-NOTE%02d.X",i);
        f=fopen(path,"wb"); pak_require(f && fwrite(page,1,256,f)==256,"fail note-table fixture create");
        pak_require(fclose(f)==0,"fail note-table fixture close");
    }
    cpakfs_unmount(JOYPAD_PORT_1);
    pak_require(pak_save(state,NULL)==PAK_FULL,"fail full-note-table rejection");
    pak_require(pak_load(state,&generation)==PAK_OK && generation==1 && state->events->points==111,
                "fail previous save after full-note-table rejection");
    pak_test_mount();
    for (int i=0;i<14;++i) {
        char path[48]; snprintf(path,sizeof path,"cpak1:/TEST.HB-NOTE%02d.X",i);
        pak_require(remove(path)==0,"fail note-table fixture cleanup");
    }
    cpakfs_unmount(JOYPAD_PORT_1);
    debugf("MR64 pak fixture full_notes=pass previous_generation=1\n");
    for (int g=2;g<=3;++g) {
        state->events->points=111*g;
        pak_require(pak_save(state,&generation)==PAK_OK && generation==(uint32_t)g,"fail save rotation");
    }
    state->events->points=0;
    pak_require(pak_load(state,&generation)==PAK_OK && generation==3 && state->events->points==333,
                "fail newest-generation selection");
    pak_test_keep(sentinel);

    pak_test_mount();
    f=fopen("cpak1:/MR64.HB-TEMPLE.A","r+b");
    pak_require(f && fseek(f,200,SEEK_SET)==0,"fail corruption fixture open");
    int byte=fgetc(f);
    pak_require(byte!=EOF && fseek(f,200,SEEK_SET)==0 && fputc(byte^0x80,f)!=EOF,
                "fail corruption fixture write");
    pak_require(fclose(f)==0,"fail corruption fixture close");
    cpakfs_unmount(JOYPAD_PORT_1);
    state->events->points=0;
    pak_require(pak_load(state,&generation)==PAK_OK && generation==2 && state->events->points==222,
                "fail CRC fallback to older generation");
    state->events->points=444;
    pak_require(pak_save(state,&generation)==PAK_OK && generation==3,"fail corrupt-slot repair");
    state->events->points=0;
    pak_require(pak_load(state,&generation)==PAK_OK && generation==3 && state->events->points==444,
                "fail repaired-generation load");
    debugf("MR64 pak fixture corruption=pass rotation=pass generation=%lu\n",(unsigned long)generation);

    state->asset_id^=1;
    pak_require(pak_load(state,NULL)==PAK_BAD_SAVE && state->events->points==444,
                "fail incompatible save rejection");
    pak_require(pak_save(state,NULL)==PAK_BAD_SAVE,"fail incompatible save preservation");
    state->asset_id^=1;
    pak_require(pak_load(state,&generation)==PAK_OK && generation==3 && state->events->points==444,
                "fail prior notes after incompatible operation");
    pak_test_keep(sentinel);
    debugf("MR64 pak fixture unrelated_note=pass incompatible_assets=pass synthetic=1\n");
    music_io_hold(false);
    harness_done("ok synthetic Pak durability and failure cases");
}
