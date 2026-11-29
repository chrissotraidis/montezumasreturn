// Two owned Controller Pak notes. A write never opens the newest valid note.
#include "pak.h"
#include "stage_paths.h"
#include <libdragon.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

static const char *paths[2]={"cpak1:/MR64.HB-TEMPLE.A","cpak1:/MR64.HB-TEMPLE.B"};
static const char *note_path(int slot) {
#ifdef MR64_ASSEMBLED
    if (!strcmp(stage_rom_root(),"rom:/t2/"))
        return slot ? "cpak1:/MR64.HB-SPIKES.B" : "cpak1:/MR64.HB-SPIKES.A";
    if (!strcmp(stage_rom_root(),"rom:/wood/"))
        return slot ? "cpak1:/MR64.HB-HALLS.B" : "cpak1:/MR64.HB-HALLS.A";
    if (!strcmp(stage_rom_root(),"rom:/christ/"))
        return slot ? "cpak1:/MR64.HB-RAT RACE.B" : "cpak1:/MR64.HB-RAT RACE.A";
    const char *root=stage_rom_root();
    // Keep alternate-layout notes separate from all ordinary and bonus saves.
    static const char *const bosses[]={"rom:/t1x/","rom:/recx/","rom:/unx/","rom:/waterx/","rom:/platterx/",
                                       "rom:/flingyx/","rom:/t2x/","rom:/christx/","rom:/woodx/"};
    for (unsigned i=0;i<sizeof bosses/sizeof bosses[0];++i) if (!strcmp(root,bosses[i])) {
        static char boss_note[]="cpak1:/MR64.HB-BOSS1.A";
        boss_note[sizeof boss_note-4]=(char)('1'+i);
        boss_note[sizeof boss_note-2]=slot ? 'B' : 'A';
        return boss_note;
    }
    if (!strncmp(root,"rom:/bonus",10) && root[10]>='1' && root[10]<='9' && root[11]=='/' && !root[12]) {
        static char bonus_note[]="cpak1:/MR64.HB-BONUS1.A";
        bonus_note[sizeof bonus_note-4]=root[10];
        bonus_note[sizeof bonus_note-2]=slot ? 'B' : 'A';
        return bonus_note;
    }
    if (!strcmp(stage_rom_root(),"rom:/flingy/"))
        return slot ? "cpak1:/MR64.HB-CIRCUS.B" : "cpak1:/MR64.HB-CIRCUS.A";
    if (!strcmp(stage_rom_root(),"rom:/platter/"))
        return slot ? "cpak1:/MR64.HB-MONKEY.B" : "cpak1:/MR64.HB-MONKEY.A";
    if (!strcmp(stage_rom_root(),"rom:/water/"))
        return slot ? "cpak1:/MR64.HB-DRAGONFLY.B" : "cpak1:/MR64.HB-DRAGONFLY.A";
    if (!strcmp(stage_rom_root(),"rom:/un/"))
        return slot ? "cpak1:/MR64.HB-LAVALORD.B" : "cpak1:/MR64.HB-LAVALORD.A";
    if (!strcmp(stage_rom_root(),"rom:/rec/"))
        return slot ? "cpak1:/MR64.HB-CAT CAVES.B" : "cpak1:/MR64.HB-CAT CAVES.A";
#endif
    return paths[slot];
}
// Preserve enough space for two owned generations on a blank 32 KiB Pak.
#define PAK_SNAPSHOT_MAX 14336
_Static_assert(PAK_SNAPSHOT_MAX==SNAPSHOT_DENSE_LIMIT,"dense threshold matches the two-copy Pak cap");
typedef struct { bool exists, owned, valid; size_t size, allocation; uint32_t generation; } note_t;

static pak_result_t mount_pak(void) {
    if (!joypad_is_connected(JOYPAD_PORT_1) ||
        joypad_get_accessory_type(JOYPAD_PORT_1)!=JOYPAD_ACCESSORY_TYPE_CONTROLLER_PAK) return PAK_MISSING;
    // Mount fresh for every operation; a removed/replaced Pak must not reuse
    // cached filesystem metadata from the previous accessory.
    cpakfs_unmount(JOYPAD_PORT_1);
    if (cpakfs_mount(JOYPAD_PORT_1,"cpak1:/")<0) return PAK_INVALID;
    return PAK_OK;
}
static uint32_t be32(const uint8_t *p) { return (uint32_t)p[0]<<24 | (uint32_t)p[1]<<16 | (uint32_t)p[2]<<8 | p[3]; }
static note_t read_note(snapshot_state_t *state,int index,uint8_t *data) {
    note_t note={0};
    FILE *f=fopen(note_path(index),"rb");
    if (!f) { note.exists=errno!=ENOENT; return note; }
    note.exists=true;
    struct stat stat;
    if (fstat(fileno(f),&stat)==0 && stat.st_size>=0) note.allocation=(size_t)stat.st_size;
    const size_t header=fread(data,1,SNAPSHOT_HEADER,f);
    // Name/game/publisher identify our namespace. Never replace an existing
    // note with an unrecognized payload, even if its filename collides.
    note.owned=header>=20 && !memcmp(data,SNAPSHOT_MAGIC,8) && snapshot_accepts_asset(state->asset_id,be32(data+16));
    // A newly-created own note can be empty if the first data write failed.
    // It contains no older committed snapshot and can be retried safely.
    if (!header) note.owned=true;
    if (note.owned && header==SNAPSHOT_HEADER) {
        const uint32_t size=be32(data+8);
        if (size>=SNAPSHOT_HEADER && size<=SNAPSHOT_MAX &&
            fread(data+SNAPSHOT_HEADER,1,size-SNAPSHOT_HEADER,f)==size-SNAPSHOT_HEADER) {
            note.size=size;
            note.valid=snapshot_validate(state,data,size,&note.generation);
        }
    }
    fclose(f);
    return note;
}
static int newest(const note_t notes[2]) {
    if (!notes[0].valid) return notes[1].valid ? 1 : -1;
    if (!notes[1].valid) return 0;
    const uint32_t difference=notes[1].generation-notes[0].generation;
    return difference && difference<0x80000000u ? 1 : 0;
}
static pak_result_t io_result(void) {
    return errno==ENOSPC || errno==EMFILE ? PAK_FULL : PAK_IO;
}

pak_result_t pak_save(snapshot_state_t *state,uint32_t *generation) {
    pak_result_t result=mount_pak();
    if (result!=PAK_OK) return result;
    uint8_t *data=malloc(SNAPSHOT_MAX),*verify=malloc(SNAPSHOT_MAX);
    if (!data || !verify) { result=PAK_IO; goto done; }
    note_t notes[2]={read_note(state,0,verify),read_note(state,1,verify)};
    const int latest=newest(notes),target=latest==0 ? 1 : 0;
    if (notes[target].exists && !notes[target].owned) { result=PAK_BAD_SAVE; goto done; }
    const uint32_t next=latest<0 ? 1 : notes[latest].generation+1;
    const size_t size=snapshot_write(state,next,data,SNAPSHOT_MAX);
    if (!size || size>PAK_SNAPSHOT_MAX) { result=PAK_TOO_LARGE; goto done; }
    cpakfs_stats_t stats;
    if (cpakfs_get_stats(JOYPAD_PORT_1,&stats)<0) { result=PAK_IO; goto done; }
    const size_t pages=(size+255)/256;
    const size_t available=(size_t)(stats.pages.total-stats.pages.used)+(notes[target].allocation+255)/256;
    if (pages>available || (!notes[target].exists && stats.notes.used>=stats.notes.total)) {
        result=PAK_FULL; goto done;
    }
    FILE *f=fopen(note_path(target),"wb");
    if (!f) { result=io_result(); goto done; }
    bool written=fwrite(data,1,size,f)==size;
    if (fflush(f)) written=false;
    if (fclose(f)) written=false;
    if (!written) { result=io_result(); goto done; }
    // Reopen through a fresh mount, not a cached file handle, before success.
    cpakfs_unmount(JOYPAD_PORT_1);
    result=mount_pak();
    if (result!=PAK_OK) goto done;
    const note_t checked=read_note(state,target,verify);
    if (!checked.valid || checked.size!=size || memcmp(data,verify,size)) { result=PAK_IO; goto done; }
    if (generation) *generation=next;
    debugf("MR64 pak saved slot=%c generation=%lu bytes=%lu pages=%lu crc=%08lx\n",
           'A'+target,(unsigned long)next,(unsigned long)size,(unsigned long)pages,
           (unsigned long)snapshot_crc(data,size));
    result=PAK_OK;
done:
    free(data); free(verify); cpakfs_unmount(JOYPAD_PORT_1);
    return result;
}
pak_result_t pak_load(snapshot_state_t *state,uint32_t *generation) {
    pak_result_t result=mount_pak();
    if (result!=PAK_OK) return result;
    uint8_t *data=malloc(SNAPSHOT_MAX);
    if (!data) { cpakfs_unmount(JOYPAD_PORT_1); return PAK_IO; }
    note_t notes[2]={read_note(state,0,data),read_note(state,1,data)};
    const int latest=newest(notes);
    if (latest<0) { result=notes[0].exists || notes[1].exists ? PAK_BAD_SAVE : PAK_EMPTY; goto done; }
    const note_t selected=read_note(state,latest,data);
    if (!selected.valid || !snapshot_read(state,data,selected.size,generation)) { result=PAK_BAD_SAVE; goto done; }
    debugf("MR64 pak loaded slot=%c generation=%lu bytes=%lu crc=%08lx\n",
           'A'+latest,(unsigned long)selected.generation,(unsigned long)selected.size,
           (unsigned long)snapshot_crc(data,selected.size));
    result=PAK_OK;
done:
    free(data); cpakfs_unmount(JOYPAD_PORT_1);
    return result;
}
const char *pak_message(pak_result_t result,bool saved) {
    switch (result) {
    case PAK_OK:return saved ? "Saved to Controller Pak" : "Loaded from Controller Pak";
    case PAK_MISSING:return "Insert a Controller Pak";
    case PAK_INVALID:return "Cannot read this Pak";
    case PAK_FULL:return "Controller Pak is full";
    case PAK_EMPTY:
#ifdef MR64_ASSEMBLED
        if (!strcmp(stage_rom_root(),"rom:/t2/")) return "No Spikes save on this Pak";
        if (!strcmp(stage_rom_root(),"rom:/wood/")) return "No Halls save on this Pak";
        if (!strcmp(stage_rom_root(),"rom:/christ/")) return "No Rat Race save on this Pak";
        if (strstr(stage_rom_root(),"x/")) return "No boss save on this Pak";
        if (!strncmp(stage_rom_root(),"rom:/bonus",10)) return "No bonus save on this Pak";
        if (!strcmp(stage_rom_root(),"rom:/flingy/")) return "No Circus save on this Pak";
        if (!strcmp(stage_rom_root(),"rom:/platter/")) return "No Monkey save on this Pak";
        if (!strcmp(stage_rom_root(),"rom:/water/")) return "No Dragonfly save on this Pak";
        if (!strcmp(stage_rom_root(),"rom:/un/")) return "No Lair save on this Pak";
        if (!strcmp(stage_rom_root(),"rom:/rec/")) return "No Cat Caves save on this Pak";
#endif
        return "No Temple save on this Pak";
    case PAK_BAD_SAVE:return "Incompatible or damaged save";
    case PAK_TOO_LARGE:return "Save exceeds the note limit";
    default:return "Controller Pak I/O failed";
    }
}
