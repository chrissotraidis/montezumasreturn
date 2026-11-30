// Two owned Controller Pak notes. A write never opens the newest valid note.
#include "pak.h"
#include "stage_paths.h"
#include <libdragon.h>
#include <errno.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

static const char *paths[2]={"cpak1:/MR64.HB-TEMPLE.A","cpak1:/MR64.HB-TEMPLE.B"};
static const char *legacy_note_path(int slot) {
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
#ifdef MR64_ASSEMBLED
static char player_name[PLAYER_NAME_LENGTH+1];
void pak_use_player(const player_names_t *players) {
    if (players->selected && players->selected<=players->count)
        memcpy(player_name,players->names[players->selected-1],sizeof player_name);
    else player_name[0]=0;
}
#endif
static const char *note_path(int slot) {
#ifdef MR64_ASSEMBLED
    if (player_name[0]) {
        // The first two characters encode the layout and stage. The name and
        // generation fit the Controller Pak's 16-character title limit.
        static const char *const regular[]={"t1","rec","un","water","platter","flingy","t2","christ","wood"};
        const char *root=stage_rom_root()+5;
        char type='S',stage='1';
        if (!strncmp(root,"bonus",5)) {type='T';stage=root[5];}
        else {
            for (unsigned i=0;i<9;++i) {
                const size_t n=strlen(regular[i]);
                if (!strncmp(root,regular[i],n) && (root[n]=='/' || root[n]=='x')) {
                    type=root[n]=='x' ? 'B' : 'S';stage=(char)('1'+i);break;
                }
            }
        }
        static char path[48];
        snprintf(path,sizeof path,"cpak1:/MR64.HB-%c%c %s.%c",type,stage,player_name,slot ? 'B' : 'A');
        return path;
    }
#endif
    return legacy_note_path(slot);
}
// Preserve enough space for two owned generations on a blank 32 KiB Pak.
#define PAK_SNAPSHOT_MAX 14336
_Static_assert(PAK_SNAPSHOT_MAX==SNAPSHOT_DENSE_LIMIT,"dense threshold matches the two-copy Pak cap");
typedef struct { bool exists, owned, valid, io_failed; size_t size, allocation; uint32_t generation; uint8_t strike_pose, walk_variant; float jump_seconds, walk_frame; bool walking, has_load; float previous_load[3]; } note_t;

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
static void store_be32(uint8_t p[4],uint32_t n) {
    p[0]=(uint8_t)(n>>24);p[1]=(uint8_t)(n>>16);p[2]=(uint8_t)(n>>8);p[3]=(uint8_t)n;
}
static note_t finish_note_read(FILE *file,note_t note) {
    note.io_failed=ferror(file)!=0;
    if (fclose(file)!=0) note.io_failed=true;
    if (note.io_failed) note.valid=false;
    return note;
}
static note_t read_note(snapshot_state_t *state,int index,uint8_t *data) {
    note_t note={0};
    FILE *f=fopen(note_path(index),"rb");
    if (!f) { note.io_failed=errno!=ENOENT; return note; }
    note.exists=true;
    struct stat stat;
    if (fstat(fileno(f),&stat)==0 && stat.st_size>=0) note.allocation=(size_t)stat.st_size;
    const size_t header=fread(data,1,SNAPSHOT_HEADER,f);
    // Name/game/publisher identify our namespace. Never replace an existing
    // note with an unrecognized payload, even if its filename collides.
    note.owned=header>=20 && !memcmp(data,SNAPSHOT_MAGIC,8) && snapshot_accepts_asset(state->asset_id,be32(data+16));
    // A newly-created own note can be empty if the first data write failed.
    // It contains no older committed snapshot and can be retried safely.
    if (!header && feof(f) && !ferror(f)) note.owned=true;
    if (note.owned && header==SNAPSHOT_HEADER) {
        const uint32_t size=be32(data+8);
        if (size>=SNAPSHOT_HEADER && size<=SNAPSHOT_MAX &&
            fread(data+SNAPSHOT_HEADER,1,size-SNAPSHOT_HEADER,f)==size-SNAPSHOT_HEADER) {
            note.size=size;
            note.valid=snapshot_validate(state,data,size,&note.generation);
            // Earlier cartridges stop reading at the length in the header.
            // Bind the optional cosmetic footer to this exact snapshot so a
            // stale footer in the final Pak page cannot select a different pose.
            if (note.valid && size+8<=SNAPSHOT_MAX) {
                uint8_t *tail=data+size;
                size_t available=SNAPSHOT_MAX-size;
                size_t extra=fread(tail,1,available<44 ? available : 44,f);
                size_t offset=0;
                if (extra>=8 && !memcmp(tail,"MRP",3) && tail[3]>=STRIKE_TURN_LEFT &&
                    tail[3]<=STRIKE_STOMP && be32(tail+4)==snapshot_crc(data,size+4)) {
                    note.strike_pose=tail[3];
                    offset=8;
                }
                tail+=offset;
                bool gait=extra>=offset+12 && !memcmp(tail,"MRW",3) && tail[3]<=GAIT_LEFT_REST;
                if (extra>=offset+12 && (!memcmp(tail,"MRJ",4) || gait) &&
                    be32(tail+8)==snapshot_crc(data,size+offset+8)) {
                    uint32_t bits=be32(tail+4);
                    if ((bits&0x7f800000u)!=0x7f800000u) {
                        float seconds;
                        memcpy(&seconds,&bits,4);
                        if (gait) {
                            if (seconds>=0 && seconds<gait_frame_limit(tail[3])) {
                                note.walk_variant=tail[3];
                                note.walking=tail[3]<GAIT_RIGHT_REST;
                                note.walk_frame=seconds;
                            }
                        } else if (seconds>0 && seconds<=JUMP_POSE_DURATION) note.jump_seconds=seconds;
                    }
                }
                // Pak files end on page boundaries. Only trust a load footer
                // bound to this generation's base CRC, even after a shorter write.
                const size_t load_offsets[]={0,8,12,20};
                for (size_t i=0;i<4;++i) {
                    offset=load_offsets[i];
                    if (extra<offset+8) continue;
                    tail=data+size+offset;
                    if (memcmp(tail,"MRF1",4) || memcmp(tail+4,data+12,4)) continue;
                    if (extra<offset+24 || be32(tail+20)!=snapshot_crc(data,size+offset+20)) {
                        note.valid=false;
                        break;
                    }
                    note.has_load=true;
                    for (int k=0;k<3;++k) {
                        uint32_t bits=be32(tail+8+4*k);
                        if ((bits&0x7f800000u)==0x7f800000u) note.valid=false;
                        memcpy(note.previous_load+k,&bits,4);
                    }
                    break;
                }
            }
        }
    }
    return finish_note_read(f,note);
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

// Opening a new note reserves a directory entry before the first page is allocated.
static pak_result_t check_space(const note_t *target,size_t pages) {
    cpakfs_stats_t stats;
    if (cpakfs_get_stats(JOYPAD_PORT_1,&stats)<0) return PAK_IO;
    const size_t available=(size_t)(stats.pages.total-stats.pages.used)+(target->allocation+255)/256;
    if (pages>available || (!target->exists && stats.notes.used>=stats.notes.total)) return PAK_FULL;
    return PAK_OK;
}

pak_result_t pak_save(snapshot_state_t *state,uint32_t *generation) {
    pak_result_t result=mount_pak();
    if (result!=PAK_OK) return result;
    uint8_t *data=malloc(SNAPSHOT_MAX),*verify=malloc(SNAPSHOT_MAX);
    if (!data || !verify) { result=PAK_IO; goto done; }
    note_t notes[2]={read_note(state,0,verify),read_note(state,1,verify)};
    if (notes[0].io_failed || notes[1].io_failed) { result=PAK_IO; goto done; }
    const int latest=newest(notes),target=latest==0 ? 1 : 0;
    if (notes[target].exists && !notes[target].owned) { result=PAK_BAD_SAVE; goto done; }
    const uint32_t next=latest<0 ? 1 : notes[latest].generation+1;
    size_t size;
    const unsigned pose=state->player->strike_pose;
    const float jump=state->player->jump_pose_seconds;
    if (!isfinite(jump) || jump<0 || jump>JUMP_POSE_DURATION) { result=PAK_BAD_SAVE; goto done; }
    bool walking=state->player->walking;
    float frame=state->player->walk_frame;
    unsigned variant=state->player->walk_variant;
    bool ground_pose=walking || variant>=GAIT_RIGHT_REST;
    if (variant && (variant>GAIT_LEFT_REST || walking!=(variant<GAIT_RIGHT_REST))) { result=PAK_BAD_SAVE; goto done; }
    if (ground_pose && (jump || !isfinite(frame) || frame<0 || frame>=gait_frame_limit(variant))) { result=PAK_BAD_SAVE; goto done; }
    const float zero_load[3]={0};
    const bool save_load=state->player->contact_count &&
        memcmp(state->player->previous_load,zero_load,sizeof zero_load);
    if (pose || jump || ground_pose || save_load) {
        if (pose && (pose>STRIKE_STOMP || !state->player->attack_phase ||
            !state->player->attack_kind || state->player->attack_kind>ATTACK_KICK ||
            (pose>=STRIKE_AIR_KICK && state->player->attack_kind!=ATTACK_KICK))) { result=PAK_BAD_SAVE; goto done; }
        player_t legacy=*state->player;
        snapshot_state_t compatible=*state;
        compatible.player=&legacy;
        memset(legacy.previous_load,0,sizeof legacy.previous_load);
        legacy.strike_pose=STRIKE_STRAIGHT;
        legacy.jump_pose_seconds=0;
        legacy.walking=false;
        legacy.walk_variant=GAIT_WALK;
        size=snapshot_write(&compatible,next,data,SNAPSHOT_MAX);
    } else size=snapshot_write(state,next,data,SNAPSHOT_MAX);
    if (!size || size>PAK_SNAPSHOT_MAX) { result=PAK_TOO_LARGE; goto done; }
    size_t stored=size;
    if (pose) {
        memcpy(data+stored,"MRP",3);
        data[stored+3]=pose;
        store_be32(data+stored+4,snapshot_crc(data,stored+4));
        stored+=8;
    }
    if (jump || ground_pose) {
        uint32_t bits;
        memcpy(&bits,ground_pose ? &frame : &jump,4);
        memcpy(data+stored,ground_pose ? "MRW" : "MRJ",4);
        if (ground_pose) data[stored+3]=variant;
        store_be32(data+stored+4,bits);
        store_be32(data+stored+8,snapshot_crc(data,stored+8));
        stored+=12;
    }
    if (save_load) {
        memcpy(data+stored,"MRF1",4);
        memcpy(data+stored+4,data+12,4);
        for (int k=0;k<3;++k) {
            uint32_t bits;
            memcpy(&bits,state->player->previous_load+k,4);
            if ((bits&0x7f800000u)==0x7f800000u) { result=PAK_BAD_SAVE; goto done; }
            store_be32(data+stored+8+4*k,bits);
        }
        store_be32(data+stored+20,snapshot_crc(data,stored+20));
        stored+=24;
    }
    const size_t pages=(stored+255)/256;
    result=check_space(&notes[target],pages);
    if (result!=PAK_OK) goto done;
    FILE *f=fopen(note_path(target),"wb");
    if (!f) { result=io_result(); goto done; }
    bool written=fwrite(data,1,stored,f)==stored;
    if (fflush(f)) written=false;
    if (fclose(f)) written=false;
    if (!written) { result=io_result(); goto done; }
    // Reopen through a fresh mount, not a cached file handle, before success.
    cpakfs_unmount(JOYPAD_PORT_1);
    result=mount_pak();
    if (result!=PAK_OK) goto done;
    const note_t checked=read_note(state,target,verify);
    if (!checked.valid || checked.has_load!=save_load || checked.size!=size || checked.strike_pose!=pose || checked.jump_seconds!=jump ||
        checked.walking!=walking || checked.walk_variant!=variant || (ground_pose && checked.walk_frame!=frame) || memcmp(data,verify,stored)) { result=PAK_IO; goto done; }
    if (generation) *generation=next;
    debugf("MR64 pak saved slot=%c generation=%lu bytes=%lu pages=%lu crc=%08lx\n",
           'A'+target,(unsigned long)next,(unsigned long)size,(unsigned long)pages,
           (unsigned long)snapshot_crc(data,size));
    if (state->player->walk_variant>=GAIT_RIGHT_REST) debugf("MR64 pak resting foot=%u frame=%.9f\n",state->player->walk_variant,state->player->walk_frame);
    else if (state->player->walk_variant) debugf("MR64 pak shuffle=%u\n",state->player->walk_variant);
    if (state->player->walking) debugf("MR64 pak walk frame=%.9f\n",state->player->walk_frame);
    if (state->player->jump_pose_seconds>0) debugf("MR64 pak jump seconds=%.9f\n",state->player->jump_pose_seconds);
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
    if (notes[0].io_failed || notes[1].io_failed) { result=PAK_IO; goto done; }
    const int latest=newest(notes);
    if (latest<0) { result=notes[0].exists || notes[1].exists ? PAK_BAD_SAVE : PAK_EMPTY; goto done; }
    const note_t selected=read_note(state,latest,data);
    if (selected.io_failed) { result=PAK_IO; goto done; }
    if (!selected.valid || !snapshot_read(state,data,selected.size,generation)) { result=PAK_BAD_SAVE; goto done; }
    if (selected.has_load)
        memcpy(state->player->previous_load,selected.previous_load,sizeof selected.previous_load);
    // A verified footer overrides the motion in the base snapshot. A note
    // written directly by the portable codec already contains its full pose.
    if (selected.jump_seconds>0 || selected.walking || selected.walk_variant>=GAIT_RIGHT_REST) {
        state->player->jump_pose_seconds=selected.jump_seconds;
        state->player->walk_variant=selected.walk_variant;
        state->player->walking=selected.walking;
        state->player->walk_frame=selected.walk_frame;
    }
    if (selected.strike_pose && state->player->attack_phase && state->player->attack_kind &&
        (selected.strike_pose<STRIKE_AIR_KICK || state->player->attack_kind==ATTACK_KICK))
        state->player->strike_pose=selected.strike_pose;
    debugf("MR64 pak loaded slot=%c generation=%lu bytes=%lu crc=%08lx\n",
           'A'+latest,(unsigned long)selected.generation,(unsigned long)selected.size,
           (unsigned long)snapshot_crc(data,selected.size));
    if (state->player->walk_variant>=GAIT_RIGHT_REST) debugf("MR64 pak resting foot=%u frame=%.9f\n",state->player->walk_variant,state->player->walk_frame);
    else if (state->player->walk_variant) debugf("MR64 pak shuffle=%u\n",state->player->walk_variant);
    if (state->player->walking) debugf("MR64 pak walk frame=%.9f\n",state->player->walk_frame);
    if (state->player->jump_pose_seconds>0) debugf("MR64 pak jump seconds=%.9f\n",state->player->jump_pose_seconds);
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

#ifdef MR64_ASSEMBLED
// Two single-page directory notes retain a committed selection if a write is interrupted.
typedef struct {
    uint8_t magic[8],generation[4];
    player_names_t players;
    uint8_t crc[4];
} player_directory_t;
_Static_assert(sizeof(player_directory_t)<=256,"player directory must fit one Pak page");

static const uint8_t directory_magic[8]={'M','R','6','4','N','M','0','1'};
static const char *directory_paths[]={"cpak1:/MR64.HB-PLAYERS.A","cpak1:/MR64.HB-PLAYERS.B"};


static bool valid_name(const char *name) {
    for (unsigned i=0;i<=PLAYER_NAME_LENGTH;++i) {
        const char c=name[i];
        if (!c) return i>0;
        if (!(c>='A' && c<='Z') && !(c>='0' && c<='9')) return false;
    }
    return false;
}
static bool valid_directory(const player_directory_t *dir) {
    const player_names_t *p=&dir->players;
    if (be32(dir->crc)!=snapshot_crc(dir,sizeof *dir-sizeof dir->crc) || p->count>PLAYER_NAME_COUNT ||
        p->selected>p->count) return false;
    for (unsigned i=0;i<p->count;++i) {
        if (!valid_name(p->names[i])) return false;
        for (unsigned j=0;j<i;++j) if (!strcmp(p->names[i],p->names[j])) return false;
    }
    return true;
}
static note_t read_directory(int slot,player_directory_t *dir) {
    note_t note={0};
    FILE *f=fopen(directory_paths[slot],"rb");
    if (!f) {note.io_failed=errno!=ENOENT; return note;}
    note.exists=true;
    struct stat st;
    if (fstat(fileno(f),&st)==0 && st.st_size>=0) note.allocation=(size_t)st.st_size;
    note.size=fread(dir,1,sizeof *dir,f);
    // An interrupted first write can leave the reserved note with zero bytes.
    note.owned=(!note.size && feof(f) && !ferror(f)) ||
               (note.size>=sizeof directory_magic && !memcmp(dir->magic,directory_magic,sizeof directory_magic));
    if (note.size==sizeof *dir && note.owned && valid_directory(dir)) {
        note.valid=true;note.generation=be32(dir->generation);
    }
    return finish_note_read(f,note);
}
static pak_result_t player_directory(const char *requested,player_names_t *players) {
    pak_result_t result=mount_pak();
    if (result!=PAK_OK) return result;
    player_directory_t dirs[2]={0},next={0};
    note_t notes[2]={read_directory(0,&dirs[0]),read_directory(1,&dirs[1])};
    if (notes[0].io_failed || notes[1].io_failed) { result=PAK_IO; goto done; }
    int last=newest(notes);
    if (last>=0) next=dirs[last];
    else for (int i=0;i<2;++i) {
        if (notes[i].exists && (!notes[i].owned || notes[i].size)) {result=PAK_BAD_SAVE;goto done;}
    }
    if (requested) {
        unsigned selected=0;
        if (*requested) {
            if (!valid_name(requested)) {result=PAK_BAD_SAVE;goto done;}
            for (selected=1;selected<=next.players.count;++selected)
                if (!strcmp(next.players.names[selected-1],requested)) break;
            if (selected>next.players.count) {
                if (next.players.count==PLAYER_NAME_COUNT) {result=PAK_FULL;goto done;}
                strcpy(next.players.names[next.players.count++],requested);
            }
        }
        if (selected!=next.players.selected) {
            const int target=last==0 ? 1 : 0;
            if (notes[target].exists && !notes[target].owned) {result=PAK_BAD_SAVE;goto done;}
            result=check_space(&notes[target],1);
            if (result!=PAK_OK) goto done;
            next.players.selected=(uint8_t)selected;
            memcpy(next.magic,directory_magic,sizeof next.magic);
            store_be32(next.generation,last<0 ? 1 : notes[last].generation+1);
            store_be32(next.crc,snapshot_crc(&next,sizeof next-sizeof next.crc));
            FILE *f=fopen(directory_paths[target],"wb");
            if (!f) {result=io_result();goto done;}
            bool ok=fwrite(&next,1,sizeof next,f)==sizeof next;
            if (fclose(f)) ok=false;
            if (!ok) {result=io_result();goto done;}
            result=mount_pak();
            if (result!=PAK_OK) goto done;
            if (!read_directory(target,&dirs[target]).valid || memcmp(&dirs[target],&next,sizeof next)) {
                result=PAK_IO;goto done;
            }
        }
    }
    *players=next.players;
done:
    cpakfs_unmount(JOYPAD_PORT_1);
    return result;
}
pak_result_t pak_players_read(player_names_t *players) {return player_directory(NULL,players);}
pak_result_t pak_player_select(const char *name,player_names_t *players) {return player_directory(name,players);}
#endif
