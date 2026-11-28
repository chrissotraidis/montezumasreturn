// Draw consecutive HUD states onto one retained scene, including a save restore.
#include <libdragon.h>
#include <string.h>
#include "../frontend.h"
#include "../harness.h"
#include "../hud.h"

static events_t events;
static player_t player;
static campaign_t campaign;
static actors_t actors;

int main(void) {
    harness_init("Temple HUD feedback");
    display_init(RESOLUTION_320x240,DEPTH_16_BPP,3,GAMMA_NONE,FILTERS_RESAMPLE);
    rdpq_init();
    dfs_init(DFS_DEFAULT_LOCATION);
    hud_init(false);
    frontend_art_init();
    surface_t scene=surface_alloc(FMT_RGBA16,320,240);
    size_t bytes=scene.stride*scene.height;
    // The reference includes the whole scene to catch stray glyph outlines.
    void *normal=malloc(bytes), *active=malloc(bytes);
    assert(normal && active);
    actors.treasure_total=84;
    player.health=1;
    const float seconds[]={0,1,2.3f,3,3.1f,4,5.51f,0,1,0};
    for (unsigned frame=0; frame<sizeof seconds/sizeof seconds[0]; ++frame) {
        actors.treasure=frame>0;
        events.checkpoint=frame>=3 && frame!=7;
        campaign.seconds=seconds[frame];
        player.water_mode=frame==4;
        player.air=player.water_mode ? .3f : 1;
        if (frame==7 || frame==9) hud_reset_feedback();
        rdpq_attach(&scene,NULL);
        if (frame==0) rdpq_clear(RGBA32(75,63,49,255));
        hud_draw(&player,&events,&actors,&campaign,"ROOM",false,true);
        rdpq_detach_wait();
        if (frame==1) memcpy(active,scene.buffer,bytes);
        if (frame==2) {
            assert(memcmp(active,scene.buffer,bytes)!=0);
            memcpy(normal,scene.buffer,bytes);
        }
        if (frame==3) {
            assert(memcmp(normal,scene.buffer,bytes)!=0);
            memcpy(active,scene.buffer,bytes);
        }
        if (frame==4) assert(memcmp(active,scene.buffer,bytes)!=0);
        if (frame==5 || frame==8) assert(memcmp(active,scene.buffer,bytes)==0);
        if (frame==6 || frame==7 || frame==9) assert(memcmp(normal,scene.buffer,bytes)==0);
        harness_dump_saved(&scene,frame);
    }
    harness_done("ok retained HUD feedback");
}
