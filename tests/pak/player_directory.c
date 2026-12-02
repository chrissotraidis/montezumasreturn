// Exercise the real directory reader and writer with a temporary host filesystem.
#include <assert.h>
#include <stdio.h>
#include <errno.h>
#include <string.h>

// Inject a read error on the chosen stdio call without modifying the note on disk.
static int reads_until_error;
static size_t read_note_bytes(void *ptr,size_t size,size_t count,FILE *file) {
    if (reads_until_error && --reads_until_error==0)
        assert(freopen("/dev/null","w",file));
    return fread(ptr,size,count,file);
}
static const char *unreadable_path;
static FILE *open_note_file(const char *path,const char *mode) {
    if (unreadable_path && !strcmp(mode,"rb") && !strcmp(path,unreadable_path)) {
        errno=EIO;
        return NULL;
    }
    return fopen(path,mode);
}
#define fopen open_note_file
#define fread read_note_bytes
#include "pak.c"
#undef fread
#undef fopen
bool joypad_is_connected(int port){return port==JOYPAD_PORT_1;}
int joypad_get_accessory_type(int port){(void)port;return JOYPAD_ACCESSORY_TYPE_CONTROLLER_PAK;}
int cpakfs_mount(int port,const char *dir){(void)port;(void)dir;return 0;}
int cpakfs_unmount(int port){(void)port;return 0;}
static int free_pages=123,free_notes=16;
int cpakfs_get_stats(int port,cpakfs_stats_t *stats) {
    (void)port;stats->pages.total=123;stats->pages.used=123-free_pages;
    stats->notes.total=16;stats->notes.used=16-free_notes;return 0;
}
static const char *stage="rom:/t1/";
const char *stage_rom_root(void){return stage;}
// This fixture has no moving bodies to refresh after a successful restore.
void bodies_refresh(bodies_t *b){(void)b;}

static void strike_note(void) {
    bodies_t bodies={0};world_t world={.bodies=&bodies,.room_count=1};
    events_t events={0};actors_t actors={0};animations_t animations={0};
    campaign_t campaign={.lives=3};
    player_t player={.health=1,.rope=-1,.attack_kind=ATTACK_KICK,.attack_phase=2,.attack_timer=.15f,
                     .strike_pose=STRIKE_TURN_RIGHT};
    snapshot_state_t state={&world,&events,&actors,&animations,&campaign,&player,42};
    uint32_t generation=0;
    assert(pak_save(&state,&generation)==PAK_OK && generation==1);
    uint8_t stored[SNAPSHOT_MAX],legacy[SNAPSHOT_MAX];
    FILE *f=fopen(note_path(0),"rb");assert(f);
    size_t bytes=fread(stored,1,sizeof stored,f);fclose(f);
    for (int read=1;read<=3;++read) {
        // The generation-one note has a header, payload and directional footer.
        player.health=.25f;
        reads_until_error=read;
        assert(pak_save(&state,&generation)==PAK_IO && generation==1);
        assert(!fopen(note_path(1),"rb"));
        reads_until_error=read;
        assert(pak_load(&state,&generation)==PAK_IO && player.health==.25f);
        player.health=1;
        f=fopen(note_path(0),"rb");assert(f);
        assert(fread(legacy,1,sizeof legacy,f)==bytes && !memcmp(legacy,stored,bytes));
        fclose(f);
    }
    // The second read fetches the selected note into the restore buffer.
    for (int read=4;read<=6;++read) {
        reads_until_error=read;
        player.health=.25f;
        assert(pak_load(&state,&generation)==PAK_IO && player.health==.25f);
    }
    player.health=1;
    player.strike_pose=STRIKE_STRAIGHT;
    const size_t size=snapshot_write(&state,1,legacy,sizeof legacy);
    assert(size && bytes==size+8 && !memcmp(legacy,stored,size));
    assert(pak_load(&state,&generation)==PAK_OK && player.strike_pose==STRIKE_TURN_RIGHT);
    f=fopen(note_path(0),"r+b");assert(f);fseek(f,-1,SEEK_END);fputc(stored[bytes-1]^1,f);fclose(f);
    assert(pak_load(&state,&generation)==PAK_OK && player.strike_pose==STRIKE_STRAIGHT);
    assert(pak_save(&state,&generation)==PAK_OK && generation==2);
    f=fopen(note_path(1),"rb");assert(f);
    assert(fread(stored,1,sizeof stored,f)==size);fclose(f);
    // The older slot is readable, but the latest committed slot cannot be opened.
    unreadable_path=note_path(1);
    player.health=.25f;
    assert(pak_load(&state,&generation)==PAK_IO && generation==2 && player.health==.25f);
    assert(pak_save(&state,&generation)==PAK_IO && generation==2);
    unreadable_path=NULL;
    assert(pak_load(&state,&generation)==PAK_OK && generation==2 && player.health==1);

    player.attack_kind=ATTACK_PUNCH;
    player.jump_pose_seconds=.656f;
    player.strike_pose=STRIKE_TURN_LEFT;
    assert(pak_save(&state,&generation)==PAK_OK && generation==3);
    f=fopen(note_path(0),"rb");assert(f);
    bytes=fread(stored,1,sizeof stored,f);fclose(f);
    player.jump_pose_seconds=0;
    player.strike_pose=STRIKE_STRAIGHT;
    assert(snapshot_write(&state,3,legacy,sizeof legacy)==size);
    assert(bytes==size+20 && !memcmp(legacy,stored,size));
    assert(pak_load(&state,&generation)==PAK_OK && player.jump_pose_seconds==.656f &&
           player.strike_pose==STRIKE_TURN_LEFT);
    assert(snapshot_write(&state,3,legacy,sizeof legacy)==size+4);
    player.jump_pose_seconds=0;
    assert(snapshot_read(&state,legacy,size+4,NULL) && player.jump_pose_seconds==.656f);
    f=fopen(note_path(0),"r+b");assert(f);fseek(f,-1,SEEK_END);fputc(stored[bytes-1]^1,f);fclose(f);
    assert(pak_load(&state,&generation)==PAK_OK && !player.jump_pose_seconds && player.strike_pose==STRIKE_TURN_LEFT);
    // The portable codec also writes motion directly into the protected record.
    f=fopen(note_path(0),"wb");assert(f);
    assert(fwrite(legacy,1,size+4,f)==size+4);fclose(f);
    assert(pak_load(&state,&generation)==PAK_OK && player.jump_pose_seconds==.656f &&
           player.strike_pose==STRIKE_TURN_LEFT);
    player.jump_pose_seconds=0;
    player.walking=true;
    player.walk_frame=6.25f;
    size_t gait_size=snapshot_write(&state,4,legacy,sizeof legacy);assert(gait_size);
    f=fopen(note_path(0),"wb");assert(f);
    assert(fwrite(legacy,1,gait_size,f)==gait_size);fclose(f);
    player.walking=false;player.walk_frame=0;
    assert(pak_load(&state,&generation)==PAK_OK && generation==4 &&
           player.walking && player.walk_frame==6.25f);
    player.contact_count=1;
    player.previous_load[1]=-981.25f;
    assert(pak_save(&state,&generation)==PAK_OK && generation==5);
    player.previous_load[1]=0; player.walk_frame=0;
    assert(pak_load(&state,&generation)==PAK_OK && generation==5 &&
           player.previous_load[1]==-981.25f && player.walk_frame==6.25f &&
           player.strike_pose==STRIKE_TURN_LEFT);
    f=fopen(note_path(1),"r+b");assert(f);
    uint8_t stale[24];
    assert(fseek(f,-(long)sizeof stale,SEEK_END)==0 &&
           fread(stale,1,sizeof stale,f)==sizeof stale);
    assert(fseek(f,-1,SEEK_END)==0);int last=fgetc(f);assert(last!=EOF);
    assert(fseek(f,-1,SEEK_END)==0 && fputc(last^1,f)!=EOF);fclose(f);
    // Simulate page padding left by an older, longer note.
    f=fopen(note_path(0),"ab");assert(f);
    assert(fwrite(stale,1,sizeof stale,f)==sizeof stale);fclose(f);
    assert(pak_load(&state,&generation)==PAK_OK && generation==4 &&
           !player.previous_load[1] && player.walk_frame==6.25f);

}
int main(void) {
    strike_note();
    player_names_t p={0};
    assert(pak_players_read(&p)==PAK_OK && !p.count && !p.selected);
    // Neither a full Pak nor a full note table may create an empty directory note.
    free_pages=0;
    assert(pak_player_select("MAX",&p)==PAK_FULL && !p.count);
    assert(!fopen(directory_paths[0],"rb"));
    free_pages=123;free_notes=0;
    assert(pak_player_select("MAX",&p)==PAK_FULL && !p.count);
    assert(!fopen(directory_paths[0],"rb"));
    // A previous interrupted creation left an empty note with its own slot.
    FILE *empty=fopen(directory_paths[0],"wb");assert(empty);fclose(empty);
    assert(pak_players_read(&p)==PAK_OK && !p.count);
    assert(pak_player_select("MAX",&p)==PAK_OK && p.count==1 && p.selected==1);
    reads_until_error=1;
    assert(pak_player_select("B",&p)==PAK_IO && p.count==1 && p.selected==1);
    assert(!fopen(directory_paths[1],"rb"));
    assert(pak_players_read(&p)==PAK_OK && p.count==1 && p.selected==1);
    free_notes=15;
    pak_use_player(&p);
    assert(!strcmp(note_path(0),"cpak1:/MR64.HB-S1 MAX.A"));
    stage="rom:/woodx/";assert(!strcmp(note_path(1),"cpak1:/MR64.HB-B9 MAX.B"));
    stage="rom:/bonus9/";assert(!strcmp(note_path(1),"cpak1:/MR64.HB-T9 MAX.B"));
    assert(pak_player_select("B",&p)==PAK_OK && p.count==2 && p.selected==2);
    // Replacing the older generation reuses its existing page and note slot.
    free_pages=free_notes=0;
    assert(pak_player_select("MAX",&p)==PAK_OK && p.count==2 && p.selected==1);
    assert(pak_player_select("BAD/NAME",&p)==PAK_BAD_SAVE && p.selected==1);
    FILE *file=fopen(directory_paths[0],"r+b");assert(file);
    fseek(file,20,SEEK_SET);fputc(0x7f,file);fclose(file);
    assert(pak_players_read(&p)==PAK_OK && p.selected==2);
    file=fopen(directory_paths[0],"wb");assert(file);fputs("UNRELATED",file);fclose(file);
    assert(pak_player_select("MAX",&p)==PAK_BAD_SAVE && p.selected==2);
    file=fopen(directory_paths[0],"rb");char foreign[10]={0};assert(fread(foreign,1,9,file)==9);fclose(file);
    assert(!strcmp(foreign,"UNRELATED"));
    assert(pak_player_select("B",&p)==PAK_OK && p.count==2);
    puts("ok directory recovery, namespaced layouts, unrelated data and legacy profiles");
}
