// Compare cached HUD commands with the frozen uncached renderer in hud_reference.c.
#include <libdragon.h>
#include "../hud.h"
#include "../harness.h"
void reference_hud_init(bool generic);
void reference_hud_notice(const char *message);
void reference_hud_draw(const player_t *,const events_t *,const actors_t *,const campaign_t *,const char *,bool,bool);
int main(void) {
    harness_init("HUD command equivalence");
    display_init(RESOLUTION_320x240,DEPTH_16_BPP,3,GAMMA_NONE,FILTERS_RESAMPLE);rdpq_init();
    hud_init(false);reference_hud_init(false);
    uint16_t *reference=malloc(320*240*sizeof(uint16_t));
    if(!reference) harness_done("fail HUD reference memory");
    unsigned failures=0;
    for(int sample=0;sample<36;++sample) {
        player_t p={.health=sample<8 ? 1 : sample<16 ? .2f : 0,.air=sample<12 ? 1 : .42f,.water_mode=sample%3==0};
        events_t e={.points=sample<8 ? 0 : 12700,.checkpoint=sample>=20,.complete=sample>=30};
        actors_t a={.treasure=sample<8 ? 0 : 8,.treasure_total=84};
        campaign_t c={.seconds=sample<6 ? 59 : sample<18 ? 60 : 601,.lives=sample<16 ? 3 : 0,.game_over=sample>=28};
        const char *room=sample<12 ? "NGCAVE" : sample<24 ? "EXIT" : "LONGNAME";
        const bool paused=sample>=22 && sample<28,live=sample%7!=0;
        hud_notice(sample%2 ? "SAVED TO PAK" : "PAK FULL");reference_hud_notice(sample%2 ? "SAVED TO PAK" : "PAK FULL");
        for(int cached=0;cached<2;++cached) {
            surface_t *fb=display_get();rdpq_attach(fb,NULL);
            rdpq_set_mode_fill(RGBA32(17+sample,29,53,255));rdpq_fill_rectangle(0,0,320,240);
            if(cached) hud_draw(&p,&e,&a,&c,room,paused,live);
            else reference_hud_draw(&p,&e,&a,&c,room,paused,live);
            // mode_push/pop must still restore the caller's fill mode.
            rdpq_fill_rectangle(2,40,8,46);rdpq_detach_wait();
            const uint16_t *pixels=fb->buffer;unsigned different=0;
            if(cached) for(int i=0;i<320*240;++i) different+=pixels[i]!=reference[i];
            else memcpy(reference,pixels,320*240*sizeof(uint16_t));
            failures+=different!=0;
            debugf("MR64 hud_block sample=%d cached=%d different_pixels=%u\n",sample,cached,different);
            if(cached && (sample==0 || sample==24 || sample==35)) harness_dump_saved(fb,harness_frame_number());
            harness_frame(NULL);display_show(fb);
        }
    }
    harness_done(failures ? "fail HUD command equivalence" : "ok HUD command equivalence");
}
