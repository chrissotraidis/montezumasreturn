// Exercise the real directory reader and writer with a temporary host filesystem.
#include <assert.h>
#include "pak.c"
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
int main(void) {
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
