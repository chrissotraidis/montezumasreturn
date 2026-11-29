// Read independently converted stages from one production-format DragonFS.
#include "../harness.h"
#include "../stage_paths.h"
#include <stdio.h>
#include <string.h>

static const struct { const char *stage, *first_room; } stages[]={
    {"t1","CANNY"},{"rec","SEEYA"},{"un","ASTARTT"},{"water","WENTER"},{"platter","INAPE"},
    {"flingy","FIVEJUMP"},{"t2","INCOME"},{"christ","WELCOME"},{"wood","DROPIN"},{"bonus1","BOUNCE"},{"bonus2","WHIRL"},
    {"bonus3","TRAP"},{"bonus4","ANGLES"},{"bonus5","TOP"},{"bonus6","BONUS8"},
    {"bonus7","FLIPPER"},{"bonus8","BA"},{"bonus9","GEMBOX"},
#ifdef MR64_INCLUDE_BOSS_STAGES
    {"t1x","PLACEX"},{"recx","ZX"},{"unx","SURFACEX"},{"waterx","DROPITX"},{"platterx","GONE2X"},
    {"flingyx","KGROOMX"},{"t2x","SWITCHDX"},{"christx","RBOSSX"},{"woodx","MROOMX"},
#endif
};

static FILE *stage_file(const char *name) {
    const char *path=STAGE_ROM(name);
    FILE *file=fopen(path,"rb");
    if (!file) { debugf("MR64 missing %s\n",path); harness_done("fail assembly file"); }
    return file;
}

static void read_bytes(FILE *file,void *data,size_t size) {
    if (fread(data,1,size,file)!=size) harness_done("fail assembly short read");
}

static void check_file(const char *name) {
    uint32_t first;
    FILE *file=stage_file(name);
    read_bytes(file,&first,sizeof first);
    fclose(file);
}

static unsigned streams(bool music) {
    FILE *file=stage_file(music ? "music.bin" : "effects.bin");
    struct { char magic[8]; uint16_t a,b; } header;
    read_bytes(file,&header,sizeof header);
    fclose(file);
    if (memcmp(header.magic,music ? "MR64MU01" : "MR64FX02",8)) harness_done("fail assembly audio");
    unsigned count=music ? header.b : header.a;
    for (unsigned i=0;i<count;++i) {
        char name[32];
        snprintf(name,sizeof name,music ? "music/m%02u.wav64" : "effects/s%03u.wav64",i);
        check_file(name);
    }
    return count;
}

int main(void) {
    harness_init("multi-stage cartridge assets");
    if (dfs_init(DFS_DEFAULT_LOCATION)!=DFS_ESUCCESS) harness_done("fail campaign filesystem");
    uint32_t save_ids[sizeof stages/sizeof stages[0]];
    for (unsigned i=0;i<sizeof stages/sizeof stages[0];++i) {
        const char *stage=stages[i].stage;
        stage_directory(stage);
        FILE *level=stage_file("level.bin");
        struct { char magic[8]; uint16_t rooms,textures; } header;
        read_bytes(level,&header,sizeof header);
        if (memcmp(header.magic,"MR64LV05",8) || !header.rooms) harness_done("fail assembly level");
        for (unsigned t=0;t<header.textures;++t) {
            struct { char name[8]; uint16_t width,height; } texture;
            char name[32];
            read_bytes(level,&texture,sizeof texture);
            snprintf(name,sizeof name,"tex/%.8s.sprite",texture.name);
            check_file(name);
        }
        char first[8];
        read_bytes(level,first,sizeof first);
        fclose(level);
        if (strncmp(first,stages[i].first_room,8)) {
            debugf("MR64 %s first room %.8s expected %s\n",stage,first,stages[i].first_room);
            harness_done("fail assembly first room");
        }
        FILE *save=stage_file("saveid.bin");
        read_bytes(save,&save_ids[i],sizeof save_ids[i]);
        fclose(save);
        for (unsigned prev=0;prev<i;++prev)
            if (save_ids[i]==save_ids[prev]) harness_done("fail assembly save identity");
        check_file("events.bin");check_file("actors.bin");
        if (!strcmp(stage,"wood")) check_file("throw-actions.bin");
        unsigned music=streams(true),effects=streams(false);
        debugf("MR64 assembled %s first=%.8s rooms=%u textures=%u music=%u effects=%u save=%08lx\n",
               stage,first,header.rooms,header.textures,music,effects,(unsigned long)save_ids[i]);
    }
#ifdef MR64_INCLUDE_BOSS_STAGES
    harness_done("ok nine campaign nine bonus and nine Boss Start asset sets");
#else
    harness_done("ok nine campaign and nine bonus asset sets");
#endif
}
