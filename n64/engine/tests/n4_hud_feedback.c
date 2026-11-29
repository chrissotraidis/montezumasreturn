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
    const float seconds[]={0,1,2.3f,3,3.1f,4,5.51f,0,1,0,.1f,.5f,1.76f,1.77f,2,0};
    for (unsigned frame=0; frame<sizeof seconds/sizeof seconds[0]; ++frame) {
        actors.treasure=frame>0;
        if (frame>=10) {
            const int totals[]={3,6,6,6,8,6};
            actors.treasure=totals[frame-10];
        }
        events.checkpoint=frame>=3 && frame!=7;
        campaign.seconds=seconds[frame];
        player.water_mode=frame==4;
        player.air=player.water_mode ? .3f : 1;
        if (frame==7 || frame==9 || frame==15) hud_reset_feedback();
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
        if (frame==10) memcpy(active,scene.buffer,bytes); // +2 in one draw
        if (frame==11) assert(memcmp(active,scene.buffer,bytes)!=0); // +5
        if (frame==12) memcpy(normal,scene.buffer,bytes); // 6/84 after expiry
        if (frame==13 || frame==15) assert(memcmp(normal,scene.buffer,bytes)==0);
        if (frame==14) assert(memcmp(active,scene.buffer,bytes)!=0); // +2 now has a different running total
        harness_dump_saved(&scene,frame);
    }
    // Verify partial-cell motion, both endpoints and recovery on the same
    // framebuffer so shrinking health cannot leave old gradient pixels.
    const float health[]={1,.68f,.15f,.14f,0,.14f,1};
    for(unsigned i=0;i<sizeof health/sizeof health[0];++i){
        player.health=health[i];
        campaign.seconds+=1;
        hud_reset_feedback();
        rdpq_attach(&scene,NULL);
        hud_draw(&player,&events,&actors,&campaign,"ROOM",false,true);
        rdpq_detach_wait();
        if(i==0)memcpy(normal,scene.buffer,bytes);
        if(i==2 || i==3){
            if(i==3)assert(memcmp(active,scene.buffer,bytes)!=0);
            memcpy(active,scene.buffer,bytes);
        }
        if(i==4)assert(memcmp(active,scene.buffer,bytes)!=0);
        if(i==5)assert(memcmp(active,scene.buffer,bytes)==0);
        if(i==6)assert(memcmp(normal,scene.buffer,bytes)==0);
        harness_dump_saved(&scene,16+i);
    }
    player.health=.4f;
    for(unsigned i=0;i<3;++i){
        campaign.seconds+=i==1 ? .5f : .25f;
        rdpq_attach(&scene,NULL);
        hud_draw(&player,&events,&actors,&campaign,"ROOM",false,true);
        rdpq_detach_wait();
        if(i>0)assert(memcmp(active,scene.buffer,bytes)!=0);
        memcpy(active,scene.buffer,bytes);
        harness_dump_saved(&scene,23+i);
    }
    // A boss-only stage has no treasure row. Its score still changes on a kill.
    actors.treasure=actors.treasure_total=0;
    events.checkpoint=false;
    hud_reset_feedback();
    for (unsigned i=0;i<2;++i) {
        events.points=i*5000;
        rdpq_attach(&scene,NULL);
        if (!i) rdpq_clear(RGBA32(75,63,49,255));
        hud_draw(&player,&events,&actors,&campaign,"BOSS",false,true);
        rdpq_detach_wait();
        if (!i) memcpy(active,scene.buffer,bytes);
        else assert(memcmp(active,scene.buffer,bytes)!=0);
        harness_dump_saved(&scene,26+i);
    }
    harness_done("ok retained HUD feedback");
}
